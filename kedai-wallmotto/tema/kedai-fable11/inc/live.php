<?php
/**
 * Laman sebenar (wallmotto.com):
 * 1. Tetapan tema boleh diubah oleh pentadbir melalui REST /wp/v2/settings (tiada skrip PHP perlu dijalankan di pelayan).
 * 2. Semasa "Coming soon" WooCommerce hidup: noindex untuk semua halaman (hilang sendiri bila kedai dilancarkan).
 */
defined( 'ABSPATH' ) || exit;

add_action(
	'init',
	static function () {
		$days = array(
			'type'     => 'array',
			'items'    => array( 'type' => 'integer', 'minimum' => 0, 'maximum' => 120 ),
			'minItems' => 2,
			'maxItems' => 2,
		);
		register_setting(
			'general',
			'f11_eta_days',
			array(
				'type'         => 'object',
				'description'  => 'Hari bekerja dari pesanan hingga sampai: unframed, framed, intl.',
				'show_in_rest' => array(
					'schema' => array(
						'type'                 => 'object',
						'properties'           => array( 'unframed' => $days, 'framed' => $days, 'intl' => $days ),
						'additionalProperties' => false,
					),
				),
			)
		);
		register_setting( 'general', 'f11_hero_image', array( 'type' => 'integer', 'show_in_rest' => true, 'default' => 0 ) );
		register_setting( 'general', 'f11_per_page', array( 'type' => 'integer', 'show_in_rest' => true, 'default' => 24 ) );
		// Medan checkout WooCommerce (tiada dalam REST WooCommerce; asalnya Customizer).
		foreach ( array( 'phone', 'company', 'address_2' ) as $f ) {
			register_setting(
				'general',
				'woocommerce_checkout_' . $f . '_field',
				array( 'type' => 'string', 'show_in_rest' => array( 'schema' => array( 'enum' => array( 'hidden', 'optional', 'required' ) ) ) )
			);
		}
		register_setting( 'general', 'woocommerce_enable_order_comments', array( 'type' => 'string', 'show_in_rest' => array( 'schema' => array( 'enum' => array( 'yes', 'no' ) ) ) ) );
	}
);

/** Kedai belum dilancarkan: halang enjin carian. */
function f11_is_coming_soon() {
	return 'yes' === get_option( 'woocommerce_coming_soon' );
}

add_filter(
	'wp_robots',
	static function ( $robots ) {
		if ( f11_is_coming_soon() ) {
			$robots['noindex']  = true;
			$robots['nofollow'] = true;
			unset( $robots['max-image-preview'] );
		}
		return $robots;
	},
	99
);

add_action(
	'send_headers',
	static function () {
		if ( f11_is_coming_soon() ) {
			header( 'X-Robots-Tag: noindex, nofollow', true );
		}
	}
);

add_filter(
	'robots_txt',
	static function ( $out ) {
		return f11_is_coming_soon() ? "User-agent: *\nDisallow: /\n" : $out;
	},
	99
);

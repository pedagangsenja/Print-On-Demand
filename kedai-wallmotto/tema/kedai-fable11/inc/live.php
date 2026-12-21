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

/**
 * Kemas kini tema melalui REST (v0.11.17): POST /wp-json/f11/v1/tema dengan badan = fail zip tema (Content-Type: application/zip).
 * Hanya pentadbir yang boleh memasang tema. Zip mesti mengandungi folder tema ini sahaja. Tujuan: tiada upload manual setiap versi.
 */
add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'f11/v1',
			'/tema',
			array(
				'methods'             => 'POST',
				'permission_callback' => static fn() => current_user_can( 'install_themes' ) && current_user_can( 'update_themes' ),
				'callback'            => static function ( $req ) {
					$body = (string) $req->get_body();
					if ( strlen( $body ) < 1000 || 'PK' !== substr( $body, 0, 2 ) || ! class_exists( 'ZipArchive' ) ) {
						return new WP_Error( 'f11_zip', 'Badan permintaan bukan fail zip.', array( 'status' => 400 ) );
					}
					require_once ABSPATH . 'wp-admin/includes/file.php';
					require_once ABSPATH . 'wp-admin/includes/misc.php';
					require_once ABSPATH . 'wp-admin/includes/theme.php';
					require_once ABSPATH . 'wp-admin/includes/class-wp-upgrader.php';
					$tmp = wp_tempnam( 'f11-tema.zip' );
					file_put_contents( $tmp, $body );
					$slug = get_stylesheet();
					$ver  = '';
					$zip  = new ZipArchive();
					if ( true !== $zip->open( $tmp ) ) {
						wp_delete_file( $tmp );
						return new WP_Error( 'f11_zip', 'Zip tidak boleh dibuka.', array( 'status' => 400 ) );
					}
					for ( $i = 0; $i < $zip->numFiles; $i++ ) {
						$n = (string) $zip->getNameIndex( $i );
						if ( 0 !== strpos( $n, $slug . '/' ) || false !== strpos( $n, '..' ) ) {
							$zip->close();
							wp_delete_file( $tmp );
							return new WP_Error( 'f11_zip', 'Zip mengandungi fail di luar folder tema: ' . $n, array( 'status' => 400 ) );
						}
						if ( $slug . '/style.css' === $n && preg_match( '/^Version:\s*(\S+)/m', (string) $zip->getFromIndex( $i ), $m ) ) {
							$ver = $m[1];
						}
					}
					$zip->close();
					if ( '' === $ver ) {
						wp_delete_file( $tmp );
						return new WP_Error( 'f11_zip', 'style.css tema tiada dalam zip.', array( 'status' => 400 ) );
					}
					$lama = wp_get_theme( $slug )->get( 'Version' );
					$skin = new WP_Ajax_Upgrader_Skin();
					$up   = new Theme_Upgrader( $skin );
					$res  = $up->install( $tmp, array( 'overwrite_package' => true ) );
					if ( file_exists( $tmp ) ) {
						wp_delete_file( $tmp );
					}
					if ( is_wp_error( $res ) || ! $res || $skin->get_errors()->has_errors() ) {
						$msg = is_wp_error( $res ) ? $res->get_error_message() : implode( ' | ', $skin->get_errors()->get_error_messages() );
						return new WP_Error( 'f11_pasang', 'Pemasangan gagal: ' . $msg, array( 'status' => 500 ) );
					}
					wp_clean_themes_cache();
					do_action( 'litespeed_purge_all' );
					return array( 'dipasang' => true, 'versi_lama' => $lama, 'versi_zip' => $ver, 'versi_kini' => wp_get_theme( $slug )->get( 'Version' ) );
				},
			)
		);
	}
);

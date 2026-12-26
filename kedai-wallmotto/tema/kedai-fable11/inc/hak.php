<?php
/**
 * Hak batal 14 hari pembeli EU, UK dan Norway (v0.11.51, Audit Web 5 no. 2; pemilik "A ya" 25 Dis 2026).
 *  1. Borang "withdraw from order" sedia ada WooCommerce (sejak 11.1, tetapan woocommerce_feature_order_withdrawal_enabled) dibuka untuk tetamu:
 *     inc/pages.php mengalih My account ke Track your order, jadi endpoint ini dikecualikan. Pautan di kaki laman, emel dan halaman pesanan.
 *  2. Checkout: pembeli fail digital dari negara ini mesti menanda satu kotak (fail dihantar terus, hak batal tamat bila muat turun bermula).
 *     Pembeli negara lain (termasuk AS) tidak nampak kotak itu. Disimpan dalam pesanan: _wc_other/wallmotto/digital-now.
 * Sumber: Arahan 2011/83/EU perkara 9, 11a, 13, 14, 16(m); fungsi batal dalam talian wajib di EU sejak 19 Jun 2026 (Arahan 2023/2673).
 * Jika polisi berubah, ubah juga halaman Returns (186), Terms (192) dan f11_returns_html().
 */
defined( 'ABSPATH' ) || exit;

const F11_HAK_FIELD = 'wallmotto/digital-now';
const F11_HAK_LABEL = 'Deliver my digital files now. I agree that I lose my 14-day right to withdraw once the download starts.'; // Checkout dan halaman bayar pesanan (inc/bayar.php).

/** Negara dengan hak batal 14 hari: EU 27 + UK + Norway (senarai VAT) + Iceland + Liechtenstein (EEA). */
function f11_hak_countries() {
	return apply_filters( 'f11_hak_countries', array_merge( f11_vat_countries(), array( 'IS', 'LI' ) ) );
}

/** Alamat borang batal; kosong jika ciri WooCommerce itu dimatikan (semua pautan ikut hilang). */
function f11_hak_url() {
	if ( 'yes' !== get_option( 'woocommerce_feature_order_withdrawal_enabled' ) || ! function_exists( 'wc_get_endpoint_url' ) ) {
		return '';
	}
	return wc_get_endpoint_url( get_option( 'woocommerce_myaccount_order_withdrawal_endpoint', 'withdraw-order' ), '', wc_get_page_permalink( 'myaccount' ) );
}

/** Halaman semasa ialah borang batal? */
function f11_is_hak_view() {
	return function_exists( 'WC' ) && WC()->query && function_exists( 'is_account_page' ) && is_account_page() && 'order-withdrawal' === WC()->query->get_current_endpoint();
}

/** Pesanan ini ada hak batal 14 hari? (negara pos atau negara bil) */
function f11_hak_order( $order ) {
	return (bool) array_intersect( array( $order->get_shipping_country(), $order->get_billing_country() ), f11_hak_countries() );
}

/** Pembeli sudah menanda kotak fail digital? */
function f11_hak_digital_ok( $order ) {
	return (bool) $order->get_meta( '_wc_other/' . F11_HAK_FIELD );
}

/** Ayat hak batal bagi satu pesanan: array( tajuk, teks ) atau null. Dipakai oleh emel dan halaman pesanan. */
function f11_hak_text( $order ) {
	if ( ! f11_hak_order( $order ) ) {
		return null;
	}
	$parts = f11_order_parts( $order );
	$t     = array();
	if ( $parts['prints'] ) {
		$t[] = 'You can withdraw from your printed posters without giving a reason until 14 days after they arrive. We refund the posters and the standard shipping you paid.';
	}
	if ( $parts['digital'] ) {
		$t[] = f11_hak_digital_ok( $order )
			? 'You asked us to deliver your digital files right away and agreed that you lose the right to withdraw from them once the download starts.'
			: 'You can withdraw from your digital files within 14 days of ordering.';
	}
	return array( 'Your 14-day right to withdraw', implode( ' ', $t ) );
}

/* ---------- 1. Borang batal ---------- */

add_filter(
	'f11_footer_cols',
	static function ( $cols ) {
		$u = f11_hak_url();
		if ( $u && isset( $cols['Orders'] ) ) {
			$cols['Orders']['Withdraw from an order (EU, UK)'] = $u;
		}
		return $cols;
	}
);

/** Ayat di atas borang (page.php): bila 14 hari bermula, dan apa untuk pembeli negara lain. */
function f11_hak_intro() {
	return '<p>For printed posters, the 14 days start when your order arrives. You keep the poster, and we refund it together with the standard shipping you paid. For digital files, the right ends once you have agreed to it at checkout and the download has started.</p><p>In every other country, our <a class="f11-link" href="' . esc_url( f11_page_link( 'returns-and-replacements' ) ) . '">30-day promise</a> covers every printed poster.</p>';
}

add_filter(
	'document_title_parts',
	static function ( $p ) {
		if ( f11_is_hak_view() ) {
			$p['title'] = 'Withdraw from an order';
		}
		return $p;
	},
	30
);

// Ayat asal WooCommerce menyebut "personalized products", yang tidak dijual di sini (v0.11.61, Audit Web 6 no. 6).
add_action(
	'template_redirect',
	static function () {
		if ( ! f11_is_hak_view() ) {
			return;
		}
		add_filter(
			'gettext_woocommerce',
			static function ( $text, $original ) {
				return 'Some items, like personalized products, may not be eligible. We review every request and reply by email.' === $original ? 'We review every request and reply by email.' : $text;
			},
			10,
			2
		);
	}
);

/* ---------- 2. Kotak fail digital di checkout ---------- */

add_action(
	'woocommerce_init', // bukan woocommerce_blocks_loaded: hook itu jalan sebelum tema dimuat
	static function () {
		if ( ! function_exists( 'woocommerce_store_api_register_endpoint_data' ) ) {
			return;
		}
		woocommerce_store_api_register_endpoint_data(
			array(
				'endpoint'        => 'cart',
				'namespace'       => 'wallmotto',
				'schema_type'     => ARRAY_A,
				'data_callback'   => static function () {
					$dig = false;
					foreach ( WC()->cart ? WC()->cart->get_cart() : array() as $i ) {
						$dig = $dig || ( ! empty( $i['data'] ) && $i['data']->is_downloadable() );
					}
					return array( 'digital' => $dig );
				},
				'schema_callback' => static function () {
					return array( 'digital' => array( 'description' => 'Cart has a digital file.', 'type' => 'boolean', 'readonly' => true ) );
				},
			)
		);
	}
);

add_action(
	'woocommerce_init',
	static function () {
		if ( ! function_exists( 'woocommerce_register_additional_checkout_field' ) ) {
			return;
		}
		$cc   = array( 'properties' => array( 'country' => array( 'enum' => array_values( f11_hak_countries() ) ) ), 'required' => array( 'country' ) );
		$show = array(
			'type'       => 'object',
			'properties' => array(
				'cart'     => array( 'properties' => array( 'extensions' => array( 'properties' => array( 'wallmotto' => array( 'properties' => array( 'digital' => array( 'const' => true ) ), 'required' => array( 'digital' ) ) ), 'required' => array( 'wallmotto' ) ) ) ),
				'customer' => array( 'anyOf' => array( array( 'properties' => array( 'billing_address' => $cc ) ), array( 'properties' => array( 'shipping_address' => $cc ) ) ) ),
			),
		);
		woocommerce_register_additional_checkout_field(
			array(
				'id'            => F11_HAK_FIELD,
				'label'         => F11_HAK_LABEL,
				'location'      => 'order',
				'type'          => 'checkbox',
				'required'      => $show,
				'hidden'        => array( 'not' => $show ),
				'error_message' => 'Please tick this box so we can deliver your files right after payment.',
			)
		);
	}
);

<?php
/**
 * Halaman bayar pesanan, /checkout/order-pay/ (v0.11.61, Audit Web 6 no. 2; pemilik "buat A" 26 Dis 2026).
 * Pembeli sampai ke sini daripada pembantu AI, pautan bayar dalam emel, atau "Try payment again" selepas bayaran gagal.
 * Paparan borang: woocommerce/checkout/form-pay.php. Gaya: assets/css/f11-checkout.css (.f11-po). Kunci butang: assets/js/cart.js.
 *  1. Pesanan yang sudah dibayar terus ke halaman pesanan; pesanan yang tidak boleh dibayar mendapat ayat yang jelas dan pautan bantuan.
 *  2. Fail digital ke EU, UK dan Norway: kotak setuju yang sama dengan checkout (inc/hak.php). Tanpa tanda, pelayan tidak mengambil bayaran:
 *     butang PayPal menghantar borang ini selepas pembeli meluluskan, dan ralat di woocommerce_before_pay_action menghentikan process_payment.
 */
defined( 'ABSPATH' ) || exit;

/** Halaman semasa ialah halaman bayar pesanan? */
function f11_is_pay_view() {
	return function_exists( 'is_wc_endpoint_url' ) && is_checkout() && is_wc_endpoint_url( 'order-pay' );
}

/* ---------- 0. Checkout: apa berlaku selepas "Pay" (v0.11.64, Audit Web 7) ----------
 * "Debit & Credit Cards" terpilih dahulu tetapi tiada medan kad di bawahnya: kad dimasukkan di halaman PayPal selepas butang Pay.
 * Satu baris di bawah setiap pilihan memberitahu langkah itu. Halaman bayar pesanan tidak diubah, kerana di situ butang PayPal membuka borang terus.
 */
add_filter(
	'woocommerce_gateway_description',
	static function ( $text, $id ) {
		if ( is_admin() || ! function_exists( 'is_checkout' ) || ! is_checkout() || f11_is_pay_view() ) {
			return $text;
		}
		$say = array(
			'ppcp-card-button-gateway' => 'After you press Pay, you enter your card details on PayPal’s secure page.',
			'ppcp-gateway'             => 'After you press Pay, you confirm the payment in PayPal.',
		);
		return $say[ $id ] ?? $text;
	},
	10,
	2
);

/* ---------- 1. Pesanan yang tidak lagi perlu dibayar ---------- */

add_action(
	'template_redirect',
	static function () {
		if ( ! f11_is_pay_view() ) {
			return;
		}
		$order = wc_get_order( absint( get_query_var( 'order-pay' ) ) );
		$key   = isset( $_GET['key'] ) && is_string( $_GET['key'] ) ? wc_clean( wp_unslash( $_GET['key'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		if ( $order instanceof WC_Order && $order->is_paid() && hash_equals( $order->get_order_key(), $key ) ) {
			wp_safe_redirect( $order->get_checkout_order_received_url() );
			exit;
		}
	},
	5
);

add_action(
	'before_woocommerce_pay',
	static function () {
		$say = array(
			'This order&rsquo;s status is &ldquo;%s&rdquo;&mdash;it cannot be paid for. Please contact us if you need assistance.' => 'This order is marked &ldquo;%s&rdquo;, so it can&rsquo;t be paid for here. Write to us if you still want it and we will help.',
			'Sorry, this order is invalid and cannot be paid for.' => 'We can&rsquo;t find this order. The link may be incomplete, so open it again from your email, or write to us and we will help.',
		);
		add_filter(
			'gettext_woocommerce',
			static function ( $text, $original ) use ( $say ) {
				return isset( $say[ $original ] ) ? $say[ $original ] : $text;
			},
			10,
			2
		);
	}
);
add_action(
	'after_woocommerce_pay',
	static function () {
		if ( ! did_action( 'before_woocommerce_pay_form' ) ) {
			echo '<p class="f11-ty__end"><a class="f11-btn f11-btn--dark" href="' . esc_url( f11_page_link( 'contact' ) ) . '">Contact us</a><a class="f11-link" href="' . esc_url( wc_get_page_permalink( 'shop' ) ) . '">Browse all posters</a></p>';
		}
	}
);

// Nama kaedah bayar sudah tertulis di sebelah logonya: pembaca skrin tidak perlu membacanya dua kali.
add_filter(
	'woocommerce_gateway_icon',
	static function ( $icon ) {
		return f11_is_pay_view() ? preg_replace( '/\balt=(["\']).*?\1/', 'alt=""', (string) $icon ) : $icon;
	},
	20
);

/* ---------- 2. Kotak setuju fail digital ---------- */

/** Pesanan ini mesti mendapat persetujuan fail digital sebelum dibayar? (Pesanan dari checkout biasa sudah ada persetujuan.) */
function f11_pay_needs_ok( $order ) {
	return f11_order_parts( $order )['digital'] && f11_hak_order( $order ) && ! f11_hak_digital_ok( $order );
}

add_action(
	'woocommerce_before_pay_action', // Nonce sudah disemak oleh WC_Form_Handler::pay_action().
	static function ( $order ) {
		if ( ! f11_pay_needs_ok( $order ) ) {
			return;
		}
		if ( empty( $_POST['f11_digital_now'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Missing
			wc_add_notice( 'Please tick the box about your digital files, so we can deliver them right after payment.', 'error' );
			return;
		}
		$order->update_meta_data( '_wc_other/' . F11_HAK_FIELD, 1 ); // Medan yang sama dengan kotak di checkout.
		$order->save();
	}
);

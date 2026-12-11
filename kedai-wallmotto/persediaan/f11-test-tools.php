<?php
/**
 * Plugin Name: F11 test tools (LOCAL TEST SITE ONLY)
 * Description: Laman ujian tempatan sahaja. JANGAN salin ke laman sebenar.
 *   1. "Test payment" (kaedah cek WooCommerce) terus menandakan pesanan sebagai dibayar, seperti Stripe atau PayPal
 *      selepas bayaran berjaya, supaya emel pesanan dan akses muat turun boleh diuji tanpa akaun bayaran.
 *   2. Emel tidak dihantar keluar: setiap emel ditulis sebagai fail di wp-content/f11-mail/.
 * Pasang: salin ke wp-content/mu-plugins/.
 */
defined( 'ABSPATH' ) || exit;

add_filter(
	'woocommerce_cheque_process_payment_order_status',
	static function ( $status, $order ) {
		if ( $order instanceof WC_Order && ! $order->is_paid() ) {
			$order->payment_complete( 'TEST-' . $order->get_id() );
			return $order->get_status();
		}
		return $status;
	},
	10,
	2
);

add_filter(
	'pre_wp_mail',
	static function ( $ret, $atts ) {
		$dir = WP_CONTENT_DIR . '/f11-mail';
		if ( ! is_dir( $dir ) ) {
			wp_mkdir_p( $dir );
		}
		$to   = is_array( $atts['to'] ) ? implode( ',', $atts['to'] ) : (string) $atts['to'];
		$name = gmdate( 'Ymd-His' ) . '-' . substr( md5( $to . $atts['subject'] . microtime() ), 0, 6 );
		$meta = array( 'to' => $to, 'subject' => $atts['subject'], 'headers' => $atts['headers'], 'time' => gmdate( 'c' ) );
		file_put_contents( $dir . '/' . $name . '.json', wp_json_encode( $meta, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) );
		file_put_contents( $dir . '/' . $name . '.html', (string) $atts['message'] );
		return true;
	},
	10,
	2
);

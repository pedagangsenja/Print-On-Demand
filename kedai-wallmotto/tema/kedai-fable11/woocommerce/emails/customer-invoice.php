<?php
/**
 * Emel yang dihantar sendiri oleh kedai dari halaman pesanan: pautan bayar, atau butiran pesanan yang sudah dibayar (dengan pautan muat turun).
 * Ganti templat WooCommerce customer-invoice.php (versi 11.1.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
$f11_no   = $order->get_order_number();
$f11_date = $order->get_date_created() ? gmdate( 'M j, Y', $order->get_date_created()->getTimestamp() ) : '';

if ( $order->needs_payment() ) {
	$f11_fail = $order->has_status( 'failed' );
	f11_mail_pre( $f11_fail ? 'Nothing was charged. You can try again with another card or with PayPal.' : 'Check the details and pay by card or with PayPal.' );
	do_action( 'woocommerce_email_header', $email_heading, $email );
	echo f11_mail_hi( $order );
	if ( $f11_fail ) {
		echo f11_mail_pay_again( $order );
	} else {
		echo f11_mail_p( 'Your order #' . esc_html( $f11_no ) . ' is saved. Check the details below, then pay when you are ready.' );
		echo '<div style="margin:4px 0 22px;">' . f11_mail_button( 'Pay for this order', $order->get_checkout_payment_url() ) . '</div>';
		echo f11_mail_rows(
			array(
				array( 'How you can pay', f11_pay_line() . ' To keep your order private, the page may ask for this email address first.' ),
				array( 'Something to change?', 'Reply to this email before you pay and we will update the order.' ),
			)
		);
	}
} else {
	$f11_dl = f11_mail_downloads( $order );
	f11_mail_pre( 'Order #' . $f11_no . ( $f11_date ? ', placed ' . $f11_date . '.' : '.' ) );
	do_action( 'woocommerce_email_header', $email_heading, $email );
	echo f11_mail_hi( $order );
	echo f11_mail_p( 'Here are the details of your order #' . esc_html( $f11_no ) . ( $f11_date ? ', placed ' . esc_html( $f11_date ) : '' ) . '.' );
	if ( $f11_dl ) {
		echo f11_mail_h2( 'Your downloads' );
		echo $f11_dl;
		echo '<div style="margin:22px 0 10px;">' . f11_mail_button( 'Open your downloads page', f11_downloads_url( $order ) ) . '</div>';
	}
	echo f11_mail_address( $order );
}
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

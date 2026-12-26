<?php
/**
 * Emel bayar balik: penuh atau sebahagian.
 * Ganti templat WooCommerce customer-refunded-order.php (versi 10.4.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 * @var bool     $partial_refund
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
$f11_back = isset( $email->refund ) && $email->refund instanceof WC_Order_Refund ? (float) $email->refund->get_amount() : (float) $order->get_total_refunded();
$f11_why  = isset( $email->refund ) && $email->refund instanceof WC_Order_Refund ? trim( (string) $email->refund->get_reason() ) : '';
$f11_sum  = wp_strip_all_tags( wc_price( $f11_back, array( 'currency' => $order->get_currency() ) ) );
$f11_rows = array( array( 'Refunded ' . html_entity_decode( $f11_sum, ENT_QUOTES, 'UTF-8' ), 'It goes back to the card or PayPal account you paid with. How soon you see it depends on your bank or card company.' ) );
if ( '' !== $f11_why ) {
	$f11_rows[] = array( 'Reason', esc_html( $f11_why ) );
}
if ( ! $partial_refund && $order->get_date_completed() && f11_order_parts( $order )['prints'] ) {
	$f11_rows[] = array( 'Keep the poster', 'You don’t need to send anything back.' );
}
$f11_rows[] = array( 'Something not right?', 'Reply to this email and we will look into it.' );

f11_mail_pre( 'Order #' . $order->get_order_number() . ': we sent back ' . html_entity_decode( $f11_sum, ENT_QUOTES, 'UTF-8' ) . '.' );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_hi( $order );
echo f11_mail_p( $partial_refund ? 'We have refunded part of your order #' . esc_html( $order->get_order_number() ) . '. The rest of your order stays as it is.' : 'We have refunded your order #' . esc_html( $order->get_order_number() ) . ' in full.' );
echo f11_mail_rows( $f11_rows );
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

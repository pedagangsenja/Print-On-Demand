<?php
/**
 * Emel menunggu bayaran disahkan (cth. PayPal masih menyemak bayaran).
 * Ganti templat WooCommerce customer-on-hold-order.php (versi 10.4.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
$f11_parts = f11_order_parts( $order );
$f11_next  = $f11_parts['prints'] ? 'we start printing' . ( $f11_parts['digital'] ? ' and email your download links' : '' ) : 'we email your download links';

f11_mail_pre( 'There is nothing you need to do right now.' );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_hi( $order );
echo f11_mail_p( 'Thank you for your order #' . esc_html( $order->get_order_number() ) . '. Your payment has not been confirmed yet. This can happen when PayPal or your bank takes a little longer to check it.' );
echo f11_mail_rows(
	array(
		array( 'There is nothing you need to do', 'As soon as the payment is confirmed, ' . $f11_next . '. You get another email then.' ),
		array( 'Changed your mind, or still waiting tomorrow?', 'Reply to this email and we will help.' ),
	)
);
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

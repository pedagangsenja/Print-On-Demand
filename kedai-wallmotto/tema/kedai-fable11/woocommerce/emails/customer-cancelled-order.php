<?php
/**
 * Emel pesanan dibatalkan (dimatikan dalam tetapan WooCommerce buat masa ini).
 * Ganti templat WooCommerce customer-cancelled-order.php (versi 10.4.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
f11_mail_pre( 'Nothing more will be printed or shipped for this order.' );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_hi( $order );
echo f11_mail_p( 'Your order #' . esc_html( $order->get_order_number() ) . ' has been cancelled.' );
echo f11_mail_rows(
	array(
		array( 'If you already paid', 'We refund the card or PayPal account you used, and you get a separate email when we send the refund.' ),
		array( 'Didn’t ask for this?', 'Reply to this email and we will help.' ),
	)
);
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

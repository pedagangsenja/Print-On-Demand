<?php
/**
 * Emel bayaran gagal, dengan butang untuk cuba lagi.
 * Ganti templat WooCommerce customer-failed-order.php (versi 10.4.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
f11_mail_pre( 'Nothing was charged. You can try again with another card or with PayPal.' );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_hi( $order );
echo f11_mail_pay_again( $order );
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

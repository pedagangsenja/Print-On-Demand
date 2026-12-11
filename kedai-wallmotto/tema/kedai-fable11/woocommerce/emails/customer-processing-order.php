<?php
/**
 * Emel 1: pesanan disahkan (pesanan yang ada cetakan). Ganti templat WooCommerce customer-processing-order.php (versi 10.4.0).
 * Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

f11_mail_pre( f11_mail_order_pre( $order, 'confirmed' ) );
do_action( 'woocommerce_email_header', $email_heading, $email );
f11_mail_order_body( $order, 'confirmed', $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

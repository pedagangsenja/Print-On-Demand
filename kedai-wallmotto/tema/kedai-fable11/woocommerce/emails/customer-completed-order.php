<?php
/**
 * Emel 2 (fail sedia dimuat turun, pesanan digital sahaja) dan emel 3 (pesanan dihantar, ada nombor jejak).
 * Ganti templat WooCommerce customer-completed-order.php (versi 10.4.0).
 *
 * @var WC_Order $order
 */
defined( 'ABSPATH' ) || exit;

$f11_kind = f11_completed_kind( $order );
f11_mail_pre( f11_mail_order_pre( $order, $f11_kind ) );
do_action( 'woocommerce_email_header', $email_heading, $email );
f11_mail_order_body( $order, $f11_kind, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

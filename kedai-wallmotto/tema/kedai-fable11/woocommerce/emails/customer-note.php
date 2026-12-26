<?php
/**
 * Emel nota kepada pembeli (nota pesanan jenis "Note to customer").
 * Ganti templat WooCommerce customer-note.php (versi 10.4.0). Kandungan tambahan dalam tetapan emel WooCommerce tidak dicetak di sini.
 *
 * @var WC_Order $order
 * @var string   $customer_note
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
$f11_c = f11_mail_colors();

f11_mail_pre( wp_trim_words( wp_strip_all_tags( $customer_note ), 18, '…' ) );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_hi( $order );
echo f11_mail_p( 'We have a note about your order #' . esc_html( $order->get_order_number() ) . ':' );
echo '<div style="margin:0 0 16px;padding:14px 16px 2px;border-radius:6px;background:' . $f11_c['band'] . ';">' . str_replace( '<p>', '<p style="margin:0 0 12px;font-family:' . f11_mail_font() . ';font-size:16px;line-height:1.55;color:' . $f11_c['ink'] . ';">', wpautop( make_clickable( wc_wptexturize_order_note( $customer_note ) ) ) ) . '</div>';
echo f11_mail_p( 'Questions? Reply to this email.', true );
f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
do_action( 'woocommerce_email_footer', $email );

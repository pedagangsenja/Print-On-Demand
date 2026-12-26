<?php
/**
 * Emel pengesahan permintaan batal 14 hari (EU, UK, Norway): bukti bertulis dengan tarikh dan masa, wajib di EU.
 * Ganti templat WooCommerce customer-order-withdrawal-requested.php (versi 11.2.0). Tiada objek pesanan di sini, hanya butiran borang.
 *
 * @var array<string,string> $detail_rows
 */
defined( 'ABSPATH' ) || exit;

$f11_rows = array();
foreach ( $detail_rows as $f11_label => $f11_value ) {
	$f11_rows[] = array( $f11_label, nl2br( esc_html( $f11_value ) ) );
}

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
f11_mail_pre( 'Keep this email as proof of your request.' );
do_action( 'woocommerce_email_header', $email_heading, $email );
echo f11_mail_p( 'We have received your request to withdraw from the order below. Keep this email as proof.' );
echo f11_mail_rows( $f11_rows );
echo '<div style="margin-top:18px;">' . f11_mail_p( 'We review your request and reply by email about the next steps, including any refund due. If something here is wrong, reply to this email.' ) . '</div>';
do_action( 'woocommerce_email_footer', $email );

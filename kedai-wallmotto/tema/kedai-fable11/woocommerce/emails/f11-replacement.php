<?php
/**
 * Emel 4: permintaan ganti diterima. Dihantar selepas borang Contact dengan topik "My poster arrived damaged".
 * Borang tiada medan muat naik, jadi emel ini meminta pembeli membalas dengan gambar.
 *
 * @var string $first_name
 * @var string $order_no
 * @var string $email_heading
 */
defined( 'ABSPATH' ) || exit;

// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
f11_mail_pre( 'Reply to this email with a photo of the damage.' );
do_action( 'woocommerce_email_header', $email_heading, null );
echo f11_mail_p( $first_name ? 'Hi ' . esc_html( $first_name ) . ',' : 'Hi,' );
echo f11_mail_p( 'Thank you for telling us' . ( $order_no ? ' about order ' . esc_html( $order_no ) : '' ) . '. We are sorry your poster arrived damaged. Here is how we put it right.' );
echo f11_mail_rows(
	array(
		array( '1. Reply to this email with a photo', 'One clear photo of the damage is enough. If the tube is damaged too, add a photo of it.' . ( $order_no ? '' : ' Please include your order number.' ) ),
		array( '2. We check it and print your poster again', 'We aim to reply within 24 hours. The replacement ships to you at no cost.' ),
		array( '3. Keep or recycle the damaged poster', 'You don’t need to send it back.' ),
	)
);
echo '<div style="margin-top:18px;">' . f11_mail_p( 'The free replacement covers posters reported within 30 days of delivery. ' . f11_mail_link( 'Returns and replacements', f11_page_link( 'returns-and-replacements' ) ), true ) . '</div>';
do_action( 'woocommerce_email_footer', null );

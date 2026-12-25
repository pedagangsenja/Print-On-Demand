<?php
/**
 * Langkah 3: kandungan blok halaman troli dan checkout ikut papan Fable 11 versi 2, dan tetapan medan.
 * Guna: php setup_pages.php   (boleh diulang)
 */
require_once '/wordpress/wp-load.php';
if ( ! class_exists( 'WooCommerce' ) ) {
	echo ( "WooCommerce belum aktif\n" );
	exit( 1 );
}

function f11s_inner( $name, $attrs = array() ) {
	$a = $attrs ? ' ' . wp_json_encode( $attrs, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) : '';
	$c = empty( $attrs['className'] ) ? '' : ' ' . $attrs['className'];
	return "<!-- wp:woocommerce/$name$a -->\n<div class=\"wp-block-woocommerce-$name$c\"></div>\n<!-- /wp:woocommerce/$name -->";
}

$shop = esc_url( wc_get_page_permalink( 'shop' ) );

$empty = '<!-- wp:html -->' . "\n" .
	'<div class="f11-empty"><h2 class="f11-empty__h">Your cart is empty</h2>' .
	'<p class="f11-empty__p">Pick a poster and choose a format. Your choices are saved here.</p>' .
	'<a class="f11-btn f11-btn--dark" href="' . $shop . '">Shop all posters</a></div>' . "\n" .
	'<!-- /wp:html -->';

$cart = '<!-- wp:woocommerce/cart -->' . "\n" .
	'<div class="wp-block-woocommerce-cart alignwide is-loading"><!-- wp:woocommerce/filled-cart-block -->' . "\n" .
	'<div class="wp-block-woocommerce-filled-cart-block"><!-- wp:woocommerce/cart-items-block -->' . "\n" .
	'<div class="wp-block-woocommerce-cart-items-block">' . f11s_inner( 'cart-line-items-block' ) . "\n\n" .
	'<!-- wp:shortcode -->' . "\n" . '[f11_more]' . "\n" . '<!-- /wp:shortcode --></div>' . "\n" .
	'<!-- /wp:woocommerce/cart-items-block -->' . "\n\n" .
	'<!-- wp:woocommerce/cart-totals-block -->' . "\n" .
	'<div class="wp-block-woocommerce-cart-totals-block"><!-- wp:woocommerce/cart-order-summary-block -->' . "\n" .
	'<div class="wp-block-woocommerce-cart-order-summary-block">' .
	f11s_inner( 'cart-order-summary-heading-block', array( 'content' => 'Order summary' ) ) . "\n\n" .
	f11s_inner( 'cart-order-summary-subtotal-block' ) . "\n\n" .
	f11s_inner( 'cart-order-summary-fee-block' ) . "\n\n" .
	f11s_inner( 'cart-order-summary-discount-block' ) . "\n\n" .
	f11s_inner( 'cart-order-summary-shipping-block' ) . "\n\n" .
	f11s_inner( 'cart-order-summary-taxes-block' ) . '</div>' . "\n" .
	'<!-- /wp:woocommerce/cart-order-summary-block -->' . "\n\n" .
	'<!-- wp:shortcode -->' . "\n" . '[f11_shipto]' . "\n" . '<!-- /wp:shortcode -->' . "\n\n" .
	f11s_inner( 'cart-express-payment-block' ) . "\n\n" .
	f11s_inner( 'proceed-to-checkout-block', array( 'buttonLabel' => 'Checkout' ) ) . "\n\n" .
	'<!-- wp:paragraph {"className":"f11-cartnote"} -->' . "\n" . '<p class="f11-cartnote">You see the final total before you pay. No account needed.</p>' . "\n" . '<!-- /wp:paragraph -->' . "\n\n" .
	'<!-- wp:shortcode -->' . "\n" . '[f11_assure]' . "\n" . '<!-- /wp:shortcode --></div>' . "\n" .
	'<!-- /wp:woocommerce/cart-totals-block --></div>' . "\n" .
	'<!-- /wp:woocommerce/filled-cart-block -->' . "\n\n" .
	'<!-- wp:woocommerce/empty-cart-block -->' . "\n" .
	'<div class="wp-block-woocommerce-empty-cart-block">' . $empty . '</div>' . "\n" .
	'<!-- /wp:woocommerce/empty-cart-block --></div>' . "\n" .
	'<!-- /wp:woocommerce/cart -->';

$step = static function ( $name, $title, $desc = '' ) {
	return f11s_inner( $name, array_filter( array( 'title' => $title, 'description' => $desc, 'showStepNumber' => false ), static function ( $v ) {
		return '' !== $v;
	} ) );
};

$checkout = '<!-- wp:woocommerce/checkout {"showOrderNotes":false,"showReturnToCart":false} -->' . "\n" .
	'<div class="wp-block-woocommerce-checkout alignwide wc-block-checkout is-loading"><!-- wp:woocommerce/checkout-fields-block -->' . "\n" .
	'<div class="wp-block-woocommerce-checkout-fields-block">' .
	f11s_inner( 'checkout-express-payment-block' ) . "\n\n" .
	$step( 'checkout-contact-information-block', 'Contact', 'For your receipt, tracking and download link.' ) . "\n\n" .
	f11s_inner( 'checkout-shipping-method-block' ) . "\n\n" .
	f11s_inner( 'checkout-pickup-options-block' ) . "\n\n" .
	$step( 'checkout-shipping-address-block', 'Delivery', 'We ship to the US and most other countries. For the EU, the UK and Norway, shipping includes VAT. Other countries may charge import duties or taxes on delivery.' ) . "\n\n" .
	$step( 'checkout-billing-address-block', 'Billing details' ) . "\n\n" .
	$step( 'checkout-shipping-methods-block', 'Shipping' ) . "\n\n" .
	$step( 'checkout-payment-block', 'Payment' ) . "\n\n" .
	f11s_inner( 'checkout-additional-information-block', array( 'title' => 'Your digital files', 'showStepNumber' => false ) ) . "\n\n" .
	f11s_inner( 'checkout-terms-block', array( 'showSeparator' => false, 'text' => 'Prices are in US dollars. By paying you agree to our <a href="/terms/">Terms</a> and <a href="/privacy/">Privacy Policy</a>.' ) ) . "\n\n" .
	f11s_inner( 'checkout-actions-block', array( 'placeOrderButtonLabel' => 'Pay', 'className' => 'is-style-with-price', 'priceSeparator' => '' ) ) . '</div>' . "\n" .
	'<!-- /wp:woocommerce/checkout-fields-block -->' . "\n\n" .
	'<!-- wp:woocommerce/checkout-totals-block -->' . "\n" .
	'<div class="wp-block-woocommerce-checkout-totals-block"><!-- wp:woocommerce/checkout-order-summary-block -->' . "\n" .
	'<div class="wp-block-woocommerce-checkout-order-summary-block">' .
	f11s_inner( 'checkout-order-summary-cart-items-block' ) . "\n\n" .
	f11s_inner( 'checkout-order-summary-subtotal-block' ) . "\n\n" .
	f11s_inner( 'checkout-order-summary-fee-block' ) . "\n\n" .
	f11s_inner( 'checkout-order-summary-discount-block' ) . "\n\n" .
	f11s_inner( 'checkout-order-summary-shipping-block' ) . "\n\n" .
	f11s_inner( 'checkout-order-summary-taxes-block' ) . '</div>' . "\n" .
	'<!-- /wp:woocommerce/checkout-order-summary-block --></div>' . "\n" .
	'<!-- /wp:woocommerce/checkout-totals-block --></div>' . "\n" .
	'<!-- /wp:woocommerce/checkout -->';

wp_update_post( array( 'ID' => wc_get_page_id( 'cart' ), 'post_content' => wp_slash( $cart ), 'post_title' => 'Your cart' ) );
wp_update_post( array( 'ID' => wc_get_page_id( 'checkout' ), 'post_content' => wp_slash( $checkout ), 'post_title' => 'Checkout' ) );

// Medan: tiada telefon, tiada syarikat, baris alamat kedua pilihan (pautan "Add apartment"), tiada kupon semasa lancar.
update_option( 'woocommerce_checkout_phone_field', 'hidden' );
update_option( 'woocommerce_checkout_company_field', 'hidden' );
update_option( 'woocommerce_checkout_address_2_field', 'optional' );
update_option( 'woocommerce_enable_coupons', 'no' );
update_option( 'woocommerce_enable_order_comments', 'no' );

echo "Halaman troli dan checkout dikemas kini; kupon, telefon dan nota pesanan ditutup.\n";

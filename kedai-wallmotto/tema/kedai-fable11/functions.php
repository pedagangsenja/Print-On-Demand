<?php
/**
 * Kedai Fable 11: tema anak Kadence (gaya Fable 11 versi 2).
 * Kepala, kaki, halaman produk, senarai, laman utama, troli, checkout, "Order received", "Your downloads",
 * halaman maklumat (About hingga Accessibility), hasil carian dan 404 dilukis oleh tema anak ini.
 * Halaman akaun WooCommerce (tidak dipakai: kedai tanpa akaun) dan blog masih memakai templat dan CSS Kadence.
 */
defined( 'ABSPATH' ) || exit;

define( 'F11_VER', '0.11.89' );
define( 'F11_PINTEREST', 'https://www.pinterest.com/wallmotto/' );
// Audit Akaun 2 (N15): editor fail tema / plugin dalam wp-admin ditutup. Kemas kini tema (f11/v1/tema) dan plugin tidak terjejas.
if ( ! defined( 'DISALLOW_FILE_EDIT' ) ) {
	define( 'DISALLOW_FILE_EDIT', true );
}
// Lebar sebenar slaid galeri produk: telefon 80% skrin (bukan 100vw), supaya gambar utama memilih fail 1024, bukan 1536 (ukuran 19 Dis).
define( 'F11_GAL_SIZES', '(min-width: 1024px) 617px, 100vw' );

foreach ( array( 'data', 'chrome', 'product', 'shop', 'checkout', 'list', 'carian', 'orders', 'pages', 'emails', 'seo', 'live', 'printify', 'pf-jejak', 'pf-hantar', 'pp-jejak', 'ringkas', 'privasi', 'google', 'kukuh', 'hak', 'bayar', 'digital', 'semak', 'ai', 'tanda-ai', 'alih', 'koleksi', 'folder-seed', 'saiz', 'kod', 'tambah' ) as $f11_file ) {
	require get_stylesheet_directory() . '/inc/' . $f11_file . '.php';
}

add_action(
	'after_setup_theme',
	function () {
		register_nav_menus( array( 'f11_main' => 'Fable 11: kategori kedai' ) );
		add_image_size( 'f11_card', 580, 725, true );
		add_image_size( 'f11_main', 1234, 1542, true );
		add_post_type_support( 'page', 'excerpt' ); // Ayat pembuka halaman maklumat.
		// Kepala dan kaki Kadence diganti dengan kepala dan kaki Fable 11.
		remove_action( 'kadence_header', 'Kadence\header_markup' );
		remove_action( 'kadence_footer', 'Kadence\footer_markup' );
		add_action( 'kadence_header', 'f11_header' );
		add_action( 'kadence_footer', 'f11_footer' );
	},
	20
);

/** Paparan yang dilukis sepenuhnya oleh tema anak (tanpa CSS Kadence). */
function f11_is_own_view() {
	if ( ! function_exists( 'is_woocommerce' ) ) {
		return false;
	}
	return is_front_page() || is_woocommerce() || is_cart() || is_checkout() || is_404() || is_search() || ( is_page() && ( ! is_account_page() || f11_is_hak_view() ) );
}

/** Halaman "Order received" (selepas bayar): tiada blok Checkout, tiada skrip WooCommerce. */
function f11_is_done_view() {
	return function_exists( 'is_wc_endpoint_url' ) && is_checkout() && is_wc_endpoint_url( 'order-received' );
}

/** Troli atau checkout yang dilukis blok WooCommerce (bukan "Order received"). */
function f11_is_block_view() {
	return function_exists( 'is_cart' ) && ( is_cart() || is_checkout() ) && ! f11_is_done_view();
}

/**
 * Buang CSS dan skrip yang tidak dipakai. Dipanggil dua kali: semasa enqueue dan sebelum kaki laman dicetak
 * (untuk aset yang didaftar lewat). Halaman troli dan checkout mengekalkan skrip WooCommerce.
 */
function f11_trim_assets() {
	global $wp_styles, $wp_scripts;
	$own   = f11_is_own_view();
	$light = $own && ! f11_is_block_view();
	foreach ( (array) $wp_styles->queue as $h ) {
		$kad = 0 === strpos( $h, 'kadence' ) || 0 === strpos( $h, 'kad-' );
		if ( $kad && ( $own || in_array( $h, array( 'kadence-header', 'kadence-footer' ), true ) ) ) {
			wp_dequeue_style( $h );
		}
	}
	foreach ( (array) $wp_scripts->queue as $h ) {
		if ( 'kadence-navigation' === $h || ( $own && ( 0 === strpos( $h, 'kadence' ) || 0 === strpos( $h, 'kad-' ) ) ) ) {
			wp_dequeue_script( $h );
		}
	}
	if ( $own && ! $light && function_exists( 'is_wc_endpoint_url' ) && ! is_wc_endpoint_url() && ( has_block( 'woocommerce/cart' ) || has_block( 'woocommerce/checkout' ) ) ) {
		// Troli dan checkout dilukis oleh blok (React): skrip klasik jQuery WooCommerce tidak dipakai di sini.
		foreach ( array( 'select2', 'woocommerce-inline', 'wc-blocks-style-all-products' ) as $h ) {
			wp_dequeue_style( $h );
		}
		foreach ( array( 'wc-cart', 'wc-checkout', 'selectWoo', 'select2', 'wc-country-select', 'wc-address-i18n', 'wc-add-to-cart', 'woocommerce', 'wc-jquery-blockui', 'jquery-blockui', 'wc-js-cookie', 'js-cookie', 'wc-cart-fragments', 'wc-password-strength-meter' ) as $h ) {
			wp_dequeue_script( $h );
		}
		// WooCommerce PayPal Payments 4.2.3: skrip blok checkout memakai jQuery tanpa mengisytiharkannya (ralat "jQuery is not defined").
		wp_enqueue_script( 'jquery' );
	}
	if ( $light ) {
		// Halaman produk, senarai dan laman utama: tiada blok, tiada jQuery, tiada galeri lalai WooCommerce.
		foreach ( array( 'wp-block-library', 'global-styles', 'classic-theme-styles', 'wc-blocks-style', 'photoswipe', 'photoswipe-default-skin', 'woocommerce-inline' ) as $h ) {
			wp_dequeue_style( $h );
		}
		// PayPal Payments 4.2.3 SDK v6: skrip but di halaman produk perlu jQuery ("jQuery not present"); tema tiada butang PayPal di sini (v0.11.7).
		wp_dequeue_script( 'wc-ppcp-sdk-v6-boot' );
		foreach ( array( 'wc-add-to-cart', 'woocommerce', 'wc-jquery-blockui', 'jquery-blockui', 'wc-js-cookie', 'js-cookie', 'wc-cart-fragments', 'wc-single-product', 'wc-add-to-cart-variation', 'flexslider', 'wc-flexslider', 'zoom', 'wc-zoom', 'photoswipe', 'wc-photoswipe', 'photoswipe-ui-default', 'wc-photoswipe-ui-default', 'wc-cart', 'wc-checkout', 'selectWoo', 'select2', 'wc-country-select', 'wc-address-i18n', 'wc-password-strength-meter' ) as $h ) {
			wp_dequeue_script( $h );
		}
	}
}

add_action(
	'wp_enqueue_scripts',
	function () {
		$uri = get_stylesheet_directory_uri();
		f11_trim_assets();
		if ( f11_is_own_view() && ! f11_is_block_view() ) {
			remove_action( 'wp_footer', 'wp_enqueue_global_styles', 1 );
			remove_action( 'wp_footer', 'woocommerce_photoswipe' );
		}
		wp_enqueue_style( 'f11', $uri . '/assets/css/f11.css', array(), F11_VER );
		wp_enqueue_script( 'f11-site', $uri . '/assets/js/site.js', array(), F11_VER, array( 'strategy' => 'defer', 'in_footer' => true ) );
		if ( function_exists( 'WC' ) ) {
			$t   = f11_ship_table();
			$cfg = array(
				'api'      => esc_url_raw( rest_url( 'wc/store/v1/' ) ),
				'cart'     => wc_get_cart_url(),
				'checkout' => wc_get_checkout_url(),
				'extraNote' => f11_tambah_note(),
				'shipNote' => sprintf( 'US shipping is %1$s for the first print (%4$s for a 24×36) and %2$s for each extra print. EU, UK and Norway from %5$s with VAT, other countries from %3$s. Your cart shows the exact amount.', f11_money( min( $t['unframed'] ) ), f11_money( $t['extra'] ), f11_money( min( f11_ship_table( 'intl' )['unframed'] ) ), f11_money( max( $t['unframed'] ) ), f11_money( min( f11_ship_table( 'eu' )['unframed'] ) ) ),
			);
			// v0.11.56: kadar zon luar AS [cetakan pertama, 24×36, setiap cetakan tambahan dari] + senarai negara, supaya nota laci troli ditulis untuk negara pelawat.
			foreach ( array( 'eu', 'intl' ) as $z ) {
				$zt = f11_ship_table( $z );
				if ( ! empty( $zt['unframed'] ) ) {
					$cfg['shipZ'][ $z ] = array( (float) min( $zt['unframed'] ), (float) max( $zt['unframed'] ), (float) $zt['extra'] );
				}
			}
			$cfg['vat']    = f11_vat_countries();
			$cfg['noship'] = f11_no_ship_countries();
			wp_add_inline_script( 'f11-site', 'window.f11cfg=' . wp_json_encode( $cfg ) . ';', 'before' );
		}
		if ( is_404() || f11_is_done_view() || f11_is_pay_view() || f11_is_hak_view() || ( is_page() && ! is_front_page() && ! f11_is_block_view() && ! ( function_exists( 'is_account_page' ) && is_account_page() ) ) ) {
			wp_enqueue_style( 'f11-pages', $uri . '/assets/css/f11-pages.css', array( 'f11' ), F11_VER );
		}
		if ( is_page( 'contact' ) ) {
			wp_enqueue_script( 'f11-pages', $uri . '/assets/js/pages.js', array(), F11_VER, array( 'strategy' => 'defer', 'in_footer' => true ) );
		}
		if ( f11_is_block_view() ) {
			wp_enqueue_style( 'f11-checkout', $uri . '/assets/css/f11-checkout.css', array( 'f11' ), F11_VER );
			wp_enqueue_script( 'f11-cart', $uri . '/assets/js/cart.js', array( 'f11-site' ), F11_VER, array( 'strategy' => 'defer', 'in_footer' => true ) );
			if ( function_exists( 'is_cart' ) && is_cart() ) {
				wp_add_inline_script( 'f11-cart', 'window.f11ship=' . wp_json_encode( f11_shipto_data() ) . ';', 'before' );
			}
			// WooCommerce 11.3.1 memaparkan rangka kelabu sekurang-kurangnya 2 saat jika data troli belum sedia
			// pada render pertama. Data troli sudah dipramuat dalam HTML, jadi resolver dimulakan sebaik stor
			// dimuat: baris troli sebenar terus dipapar dan susun atur tidak melompat.
			if ( wp_script_is( 'wc-blocks-data-store', 'registered' ) ) {
				wp_add_inline_script( 'wc-blocks-data-store', 'try{wp.data.resolveSelect("wc/store/cart").getCartData()}catch(e){}', 'after' );
				if ( is_checkout() ) {
					// v0.11.63 (Audit Web 7): PayPal mendaftar selepas skripnya sampai. Sebelum itu WooCommerce menulis "There are no payment
					// methods available", iaitu salah. Dalam 15 saat pertama ayat itu menjadi "Loading payment options"; selepas itu ralat asal dipapar.
					wp_add_inline_script( 'wc-blocks-data-store', '(function(w,d){var T="There are no payment methods available",h=d.documentElement,late=false;if(!w.wp||!wp.hooks||!wp.i18n){return}h.classList.add("f11-pm-wait");wp.hooks.addFilter("i18n.gettext_woocommerce","f11/bayar",function(t,s){return !late&&typeof s==="string"&&s.indexOf(T)===0?"Loading payment options\u2026":t});setTimeout(function(){late=true;h.classList.remove("f11-pm-wait");var b=d.querySelector(".wc-block-checkout__no-payment-methods-notice .wc-block-components-notice-banner__content");if(b){b.textContent=wp.i18n.__("There are no payment methods available. Please contact us for help placing your order.","woocommerce");try{wp.a11y.speak(b.textContent,"assertive")}catch(e){}}},15000)})(window,document);', 'after' );
				}
			}
		}
		if ( function_exists( 'is_product' ) && is_product() ) {
			wp_enqueue_script( 'f11-product', $uri . '/assets/js/product.js', array( 'f11-site' ), F11_VER, array( 'strategy' => 'defer', 'in_footer' => true ) );
		}
	},
	100
);
add_action( 'wp_footer', 'f11_trim_assets', 5 );

// Font dihos sendiri (OFL): dua fail woff2, dimuat awal.
add_action(
	'wp_head',
	function () {
		$u = get_stylesheet_directory_uri() . '/assets/fonts/';
		echo '<link rel="preload" href="' . esc_url( $u . 'instrument-sans-latin.woff2' ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
		echo '<link rel="preload" href="' . esc_url( $u . 'jost-latin.woff2' ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
	},
	1
);

// Emoji WordPress tidak dipakai.
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
add_filter( 'body_class', function ( $c ) { if ( f11_is_own_view() ) { $c[] = 'f11-own'; } return $c; } );

/*
 * Kualiti WebP saiz kecil mockup bilik (fail ...-poster-framed...) = 75: 33-38% lebih kecil daripada lalai WordPress,
 * beza hampir tidak nampak (ujian 6 mockup, 19 Dis). Gambar lain (design rata, imej saiz) kekal lalai supaya tulisan kecil tajam.
 * Berkuat kuasa untuk gambar yang dimuat naik SELEPAS versi ini; gambar lama perlu dimuat naik semula.
 */
add_filter(
	'intermediate_image_sizes_advanced',
	function ( $sizes, $meta = array() ) {
		$GLOBALS['f11_q_file'] = is_array( $meta ) && isset( $meta['file'] ) ? (string) $meta['file'] : '';
		// Gambar pin (<slug>-poster-v2-pin-1.jpg) dibaca Pinterest dalam saiz penuh sahaja: simpan thumbnail untuk wp-admin, tiada salinan lain.
		if ( preg_match( '/-pin-\d+(-\d+)?\.[a-z]+$/', $GLOBALS['f11_q_file'] ) ) {
			return array_intersect_key( $sizes, array( 'thumbnail' => 1 ) );
		}
		return $sizes;
	},
	10,
	2
);
add_filter(
	'wp_editor_set_quality',
	function ( $quality, $mime = '' ) {
		$file = isset( $GLOBALS['f11_q_file'] ) ? (string) $GLOBALS['f11_q_file'] : '';
		return ( 'image/webp' === $mime && false !== strpos( $file, '-poster-framed' ) ) ? 75 : $quality;
	},
	10,
	2
);

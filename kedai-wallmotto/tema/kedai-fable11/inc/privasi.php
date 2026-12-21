<?php
/**
 * Privasi laman (v0.11.6, Test Drive Web 2):
 * 1. Alat ukuran (Google Analytics melalui Google Analytics for WooCommerce, Microsoft Clarity) dimuat HANYA selepas
 *    pelawat tekan "Allow measurement" (assets/js/site.js). Sama dengan halaman Privacy.
 *    Atribusi pesanan WooCommerce (kuki sbjs_*) juga ditahan sehingga setuju (v0.11.15).
 * 2. Halaman author, kategori blog, tag dan tarikh dialih ke laman utama; peta laman tanpa pengguna dan kategori blog;
 *    oEmbed tanpa nama pengguna. Kedai ini tiada blog.
 */
defined( 'ABSPATH' ) || exit;

// Clarity: buang skrip kepala dan kiriman pelayan (IP + pelayar setiap muatan) plugin; tema muat skrip selepas setuju.
add_action(
	'init',
	function () {
		remove_action( 'wp_head', 'clarity_add_script_to_header' );
		remove_action( 'shutdown', 'clarity_collect_event' );
	},
	20
);
add_action(
	'wp_head',
	function () {
		$id = get_option( 'clarity_project_id' );
		if ( $id && ! is_admin() ) {
			echo '<meta name="f11-clarity" content="' . esc_attr( $id ) . '">' . "\n";
		}
	},
	2
);

// Google Analytics: gtag.js tidak dimuat sehingga setuju. Skrip sebaris plugin hanya mengisi dataLayer (tiada rangkaian).
add_filter(
	'script_loader_tag',
	function ( $tag, $handle ) {
		if ( 'google-tag-manager' !== $handle || false !== strpos( $tag, 'data-f11-consent-src' ) ) {
			return $tag;
		}
		return preg_replace( '/<script\b([^>]*?)\ssrc=/', '<script type="text/plain"$1 data-f11-consent-src=', $tag, 1 );
	},
	20,
	2
);

// Atribusi pesanan WooCommerce (kuki sbjs_*: dari mana pelawat datang): mati sehingga setuju (v0.11.15).
// site.js panggil wc_order_attribution.setOrderTracking(true) selepas "Allow measurement".
add_filter( 'wc_order_attribution_allow_tracking', '__return_false' );

// Tiada blog: alih arkib author / kategori / tag / tarikh ke laman utama.
add_action(
	'template_redirect',
	function () {
		if ( is_author() || is_category() || is_tag() || is_date() ) {
			wp_safe_redirect( home_url( '/' ), 301 );
			exit;
		}
	},
	1
);
add_filter(
	'wp_sitemaps_add_provider',
	function ( $provider, $name ) {
		return 'users' === $name ? false : $provider;
	},
	10,
	2
);
add_filter(
	'wp_sitemaps_taxonomies',
	function ( $tax ) {
		unset( $tax['category'], $tax['post_tag'], $tax['post_format'] );
		return $tax;
	}
);
add_filter(
	'oembed_response_data',
	function ( $data ) {
		unset( $data['author_name'], $data['author_url'] );
		return $data;
	}
);

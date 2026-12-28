<?php
/**
 * Meta description, Open Graph dan ikon laman (Audit Web 3 no. 6). Tiada plugin SEO: tema menulis sendiri.
 * Halaman troli, checkout dan jejak pesanan tidak diberi huraian (bukan halaman untuk dikongsi).
 */
defined( 'ABSPATH' ) || exit;

/** Data kongsi bagi paparan semasa: array( title, desc, img (ID lampiran), type, url ) atau null. */
function f11_seo_data() {
	if ( is_404() || ( function_exists( 'is_cart' ) && ( is_cart() || is_checkout() || is_account_page() ) ) ) {
		return null;
	}
	$brand = get_bloginfo( 'name' );
	$d     = array( 'title' => '', 'desc' => '', 'img' => (int) get_option( 'f11_hero_image' ), 'type' => 'website', 'url' => '', 'price' => '' );
	if ( function_exists( 'is_product' ) && is_product() ) {
		$p = wc_get_product( get_queried_object_id() );
		if ( ! $p ) {
			return null;
		}
		$d['title'] = $p->get_name() . ' poster';
		$d['desc']  = wp_strip_all_tags( (string) $p->get_short_description() );
		$d['img']   = (int) $p->get_image_id();
		$d['type']  = 'product';
		$d['url']   = get_permalink( $p->get_id() );
		$d['price'] = $p->is_type( 'variable' ) ? (string) $p->get_variation_price( 'min' ) : (string) $p->get_price();
	} elseif ( is_front_page() ) {
		$d['title'] = $brand . ': motivational typography posters';
		$d['desc']  = 'Motivational typography posters for the room you work in. Buy an instant digital download or a matte print in five sizes, made to order and shipped to the US and most other countries.';
		$d['url']   = home_url( '/' );
	} elseif ( is_search() ) {
		return null;
	} elseif ( function_exists( 'is_product_category' ) && is_product_category() ) {
		$t          = get_queried_object();
		$d['title'] = $t->name . ' posters';
		$own        = function_exists( 'f11_koleksi_medan' ) ? f11_koleksi_medan( $t->slug, 'meta' ) : ''; // v0.11.70: huraian sendiri setiap koleksi
		$d['desc']  = '' !== $own ? $own : $t->name . ' typography posters from ' . $brand . '. Each design comes as an instant digital download or a matte print in five sizes, made to order.';
		$d['url']   = get_term_link( $t );
	} elseif ( function_exists( 'is_shop' ) && is_shop() ) {
		$d['title'] = 'All posters';
		$own        = function_exists( 'f11_koleksi_medan' ) ? f11_koleksi_medan( 'shop', 'meta' ) : '';
		$d['desc']  = '' !== $own ? $own : 'All typography posters from ' . $brand . '. Each design comes as an instant digital download or a matte print in five sizes, made to order and shipped to the US and most other countries.';
		$d['url']   = wc_get_page_permalink( 'shop' );
	} elseif ( is_page() ) {
		$d['title'] = get_the_title();
		if ( is_page( 'track-order' ) ) {
			// Audit Web 4 no. 9: halaman ini ada dalam sitemap, jadi diberi huraian sendiri.
			$d['desc'] = 'Check where your ' . $brand . ' order is. Enter your order number and the email you ordered with to see its status and tracking link.';
			$d['url']  = get_permalink();
			return $d;
		}
		$d['desc']  = has_excerpt() ? wp_strip_all_tags( do_shortcode( get_post_field( 'post_excerpt', get_queried_object_id() ) ) ) : '';
		$d['url']   = get_permalink();
	} else {
		return null;
	}
	$d['url'] = is_string( $d['url'] ) ? $d['url'] : '';
	return $d;
}

/**
 * Meta description paling panjang 158 aksara (Audit Web 4 no. 10): ayat penuh dikekalkan selagi muat,
 * jika ayat pertama pun terlalu panjang ia dipotong di hujung perkataan. og:description kekal penuh.
 */
function f11_seo_short( $text, $max = 158 ) {
	$text = trim( preg_replace( '/\s+/u', ' ', (string) $text ) );
	if ( mb_strlen( $text ) <= $max ) {
		return $text;
	}
	$out = '';
	foreach ( preg_split( '/(?<=[.!?])\s+/u', $text ) as $sentence ) {
		if ( mb_strlen( trim( $out . ' ' . $sentence ) ) > $max ) {
			break;
		}
		$out = trim( $out . ' ' . $sentence );
	}
	if ( mb_strlen( $out ) >= 110 ) {
		return $out;
	}
	$cut = mb_substr( $text, 0, $max - 1 );
	$sp  = mb_strrpos( $cut, ' ' );
	return rtrim( false !== $sp ? mb_substr( $cut, 0, $sp ) : $cut, ' ,;:' ) . '…';
}

add_action(
	'wp_head',
	function () {
		$u = get_stylesheet_directory_uri() . '/assets/img/';
		echo '<link rel="icon" href="' . esc_url( $u . 'favicon-32.png' ) . '" sizes="32x32" type="image/png">' . "\n";
		echo '<link rel="icon" href="' . esc_url( $u . 'favicon-192.png' ) . '" sizes="192x192" type="image/png">' . "\n";
		echo '<link rel="apple-touch-icon" href="' . esc_url( $u . 'apple-touch-icon.png' ) . '">' . "\n";
		$d = f11_seo_data();
		if ( ! $d ) {
			return;
		}
		if ( '' !== $d['desc'] ) {
			echo '<meta name="description" content="' . esc_attr( f11_seo_short( $d['desc'] ) ) . '">' . "\n";
			echo '<meta property="og:description" content="' . esc_attr( $d['desc'] ) . '">' . "\n";
		}
		echo '<meta property="og:site_name" content="' . esc_attr( get_bloginfo( 'name' ) ) . '">' . "\n";
		echo '<meta property="og:type" content="' . esc_attr( $d['type'] ) . '">' . "\n";
		echo '<meta property="og:title" content="' . esc_attr( $d['title'] ) . '">' . "\n";
		if ( '' !== $d['url'] ) {
			echo '<meta property="og:url" content="' . esc_url( $d['url'] ) . '">' . "\n";
		}
		$img = $d['img'] ? wp_get_attachment_image_src( $d['img'], 'full' ) : false;
		if ( $img ) {
			echo '<meta property="og:image" content="' . esc_url( $img[0] ) . '">' . "\n";
			echo '<meta property="og:image:width" content="' . (int) $img[1] . '">' . "\n";
			echo '<meta property="og:image:height" content="' . (int) $img[2] . '">' . "\n";
			$alt = (string) get_post_meta( $d['img'], '_wp_attachment_image_alt', true );
			if ( '' !== $alt ) {
				echo '<meta property="og:image:alt" content="' . esc_attr( $alt ) . '">' . "\n";
			}
			echo '<meta name="twitter:card" content="summary_large_image">' . "\n";
		}
		if ( '' !== $d['price'] ) {
			echo '<meta property="product:price:amount" content="' . esc_attr( $d['price'] ) . '">' . "\n";
			echo '<meta property="product:price:currency" content="' . esc_attr( get_woocommerce_currency() ) . '">' . "\n";
		}
	},
	2
);

// Carian kosong ("?s=") dahulu memaparkan Results for “”: hantar terus ke senarai semua poster.
add_action(
	'template_redirect',
	function () {
		if ( is_search() && '' === trim( (string) get_search_query( false ) ) && function_exists( 'wc_get_page_permalink' ) ) {
			wp_safe_redirect( wc_get_page_permalink( 'shop' ), 302 );
			exit;
		}
	}
);

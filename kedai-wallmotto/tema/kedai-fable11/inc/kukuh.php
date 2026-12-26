<?php
/**
 * Audit Web 4 (22 Dis 2026): pengukuhan keselamatan + SEO teknikal. Nombor dalam ulasan = nombor dapatan audit.
 *  1  REST /wp/v2/users* ditutup kepada pelawat (dahulu /users/1 memaparkan nama log masuk).
 *  4  Pengepala keselamatan; versi PHP, WordPress dan WooCommerce tidak lagi dipaparkan.
 *  7  Canonical pada senarai kedai dan kategori; URL susun / tapis = noindex.
 *  8  Kategori kosong (cth. Uncategorized) = noindex.
 *  9  Halaman noindex (downloads) keluar daripada sitemap.
 * 11  Schema BreadcrumbList (produk, kategori, halaman maklumat) + WebSite (laman utama).
 * 12  /favicon.ico disalin ke akar laman; pautan RSS dibuang (tiada blog).
 * 15  PayPal FraudNet hanya di troli dan checkout.
 * 16  Pemuat borang Hostinger Reach tidak dimuat (tiada borang Reach di laman).
 * Audit Web 6 no. 3 (v0.11.61): /page/2/, /page/3/ dan seterusnya (salinan laman utama) dialih ke laman utama.
 */
defined( 'ABSPATH' ) || exit;

/* ---------- 1. REST pengguna ---------- */

add_filter(
	'rest_pre_dispatch',
	static function ( $result, $server, $request ) {
		if ( null !== $result || is_user_logged_in() ) {
			return $result;
		}
		if ( 0 === strpos( untrailingslashit( $request->get_route() ), '/wp/v2/users' ) ) {
			return new WP_Error( 'rest_forbidden', 'Sorry, you are not allowed to do that.', array( 'status' => 401 ) );
		}
		return $result;
	},
	10,
	3
);

/* ---------- 4. Pengepala keselamatan ---------- */

/** Dihantar untuk halaman biasa dan jawapan REST. HSTS tanpa includeSubDomains: subdomain emel tidak disentuh. */
function f11_security_headers() {
	if ( headers_sent() ) {
		return;
	}
	if ( is_ssl() ) {
		header( 'Strict-Transport-Security: max-age=31536000' );
	}
	header( 'X-Content-Type-Options: nosniff' );
	header( 'X-Frame-Options: SAMEORIGIN' );
	header( 'Referrer-Policy: strict-origin-when-cross-origin' );
	header( 'Permissions-Policy: camera=(), microphone=(), geolocation=()' );
	header_remove( 'X-Powered-By' );
}
add_action( 'send_headers', 'f11_security_headers' );
add_filter(
	'rest_post_dispatch',
	static function ( $response ) {
		f11_security_headers();
		return $response;
	}
);

// Versi WordPress dan WooCommerce (meta generator) + pautan yang tidak dipakai.
remove_action( 'wp_head', 'wp_generator' );
add_filter( 'the_generator', '__return_empty_string' );
remove_action( 'wp_head', 'rsd_link' );
remove_action( 'wp_head', 'wp_shortlink_wp_head', 10 );
remove_action( 'template_redirect', 'wp_shortlink_header', 11 );
// 12. Tiada blog: pautan RSS dalam <head> tidak berguna kepada pelawat atau enjin carian.
remove_action( 'wp_head', 'feed_links', 2 );
remove_action( 'wp_head', 'feed_links_extra', 3 );
add_filter( 'feed_links_show_posts_feed', '__return_false' );
add_filter( 'feed_links_show_comments_feed', '__return_false' );

/* ---------- 7, 8. Canonical dan noindex senarai ---------- */

/** Senarai kedai atau kategori produk (bukan hasil carian). */
function f11_is_list_view() {
	return function_exists( 'is_shop' ) && ! is_search() && ( is_shop() || is_product_category() || is_product_tag() );
}

/** URL bersih senarai semasa (tanpa susun, tapis atau parameter jejak); halaman 2 dan seterusnya kekal sendiri. */
function f11_list_canonical() {
	$url = is_shop() ? wc_get_page_permalink( 'shop' ) : get_term_link( get_queried_object() );
	if ( ! is_string( $url ) || '' === $url ) {
		return '';
	}
	$paged = max( 1, (int) get_query_var( 'paged' ) );
	return $paged > 1 ? trailingslashit( $url ) . 'page/' . $paged . '/' : $url;
}

/** Senarai yang disusun atau ditapis: kandungan sama dengan senarai asas, jadi tidak diindeks. */
function f11_list_is_variant() {
	foreach ( array_keys( $_GET ) as $k ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		$k = (string) $k;
		if ( in_array( $k, array( 'orderby', 'show', 'min_price', 'max_price', 'rating_filter' ), true ) || 0 === strpos( $k, 'filter_' ) || 0 === strpos( $k, 'query_type_' ) ) {
			return true;
		}
	}
	return false;
}

add_action(
	'wp_head',
	static function () {
		if ( ! f11_is_list_view() ) {
			return;
		}
		$url = f11_list_canonical();
		if ( '' !== $url ) {
			echo '<link rel="canonical" href="' . esc_url( $url ) . '">' . "\n";
		}
	},
	3
);

add_filter(
	'wp_robots',
	static function ( $robots ) {
		$noindex = false;
		if ( f11_is_list_view() ) {
			$t       = get_queried_object();
			$noindex = f11_list_is_variant() || ( $t instanceof WP_Term && 0 === (int) $t->count );
		}
		if ( $noindex ) {
			unset( $robots['index'], $robots['max-image-preview'] );
			$robots['noindex'] = true;
			$robots['follow']  = true;
		}
		return $robots;
	},
	20
);

// Laman utama ialah satu halaman, tetapi WordPress memaparkannya semula (200) di /page/2/, /page/3/ dan seterusnya.
add_action(
	'template_redirect',
	static function () {
		if ( is_front_page() && is_page() && max( (int) get_query_var( 'page' ), (int) get_query_var( 'paged' ) ) > 1 ) {
			wp_safe_redirect( home_url( '/' ), 301 );
			exit;
		}
	},
	1
);

/* ---------- 9. Sitemap ---------- */

add_filter(
	'wp_sitemaps_posts_query_args',
	static function ( $args, $post_type ) {
		if ( 'page' !== $post_type ) {
			return $args;
		}
		$skip = array();
		foreach ( array( 'downloads', 'cart', 'checkout', 'my-account' ) as $slug ) {
			$p = get_page_by_path( $slug );
			if ( $p ) {
				$skip[] = (int) $p->ID;
			}
		}
		if ( $skip ) {
			$args['post__not_in'] = array_merge( isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array(), $skip );
		}
		return $args;
	},
	10,
	2
);

/* ---------- 11. Schema BreadcrumbList + WebSite ---------- */

add_action(
	'wp_head',
	static function () {
		if ( ! function_exists( 'is_product' ) ) {
			return;
		}
		$brand = get_bloginfo( 'name' );
		if ( is_front_page() ) {
			$ld = array( '@context' => 'https://schema.org', '@type' => 'WebSite', 'name' => $brand, 'url' => home_url( '/' ) );
			echo '<script type="application/ld+json">' . wp_json_encode( $ld, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . '</script>' . "\n";
			return;
		}
		$trail = array( array( 'Home', home_url( '/' ) ) );
		if ( is_product() ) {
			$cat = function_exists( 'f11_primary_cat' ) ? f11_primary_cat( get_queried_object_id() ) : null;
			if ( ! $cat ) {
				$terms = get_the_terms( get_queried_object_id(), 'product_cat' );
				$cat   = ( is_array( $terms ) && $terms ) ? reset( $terms ) : null;
			}
			if ( $cat instanceof WP_Term ) {
				$link = get_term_link( $cat );
				if ( is_string( $link ) ) {
					$trail[] = array( $cat->name, $link );
				}
			}
			$trail[] = array( get_the_title( get_queried_object_id() ), get_permalink( get_queried_object_id() ) );
		} elseif ( f11_is_list_view() ) {
			$trail[] = array( is_shop() ? 'All posters' : get_queried_object()->name . ' posters', f11_list_canonical() );
		} elseif ( is_page() && ! ( function_exists( 'is_cart' ) && ( is_cart() || is_checkout() || is_account_page() ) ) ) {
			$trail[] = array( get_the_title(), get_permalink() );
		} else {
			return;
		}
		$items = array();
		foreach ( $trail as $i => $row ) {
			$items[] = array( '@type' => 'ListItem', 'position' => $i + 1, 'name' => wp_strip_all_tags( $row[0] ), 'item' => $row[1] );
		}
		$ld = array( '@context' => 'https://schema.org', '@type' => 'BreadcrumbList', 'itemListElement' => $items );
		echo '<script type="application/ld+json">' . wp_json_encode( $ld, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . '</script>' . "\n";
	},
	4
);

/* ---------- 12. /favicon.ico ---------- */

/*
 * Pelayar membaca ikon daripada <link rel="icon">, tetapi sesetengah perayap dan alat meminta /favicon.ico terus (dahulu 404).
 * Fail ICO tema disalin ke akar laman sekali bagi setiap versi tema; gagal menyalin tidak menjejaskan apa-apa.
 */
add_action(
	'init',
	static function () {
		if ( get_option( 'f11_favicon_ver' ) === F11_VER ) {
			return;
		}
		$src = get_stylesheet_directory() . '/assets/img/favicon.ico';
		$dst = ABSPATH . 'favicon.ico';
		if ( is_readable( $src ) && ( ! file_exists( $dst ) || md5_file( $dst ) !== md5_file( $src ) ) ) {
			@copy( $src, $dst ); // phpcs:ignore WordPress.PHP.NoSilencedErrors.Discouraged
		}
		update_option( 'f11_favicon_ver', F11_VER, true );
	}
);

/* ---------- 15, 16. Skrip pihak ketiga ---------- */

/**
 * Di luar troli dan checkout: PayPal FraudNet (c.paypal.com, cap jari peranti) dan pemuat borang Hostinger Reach dibuang.
 * FraudNet masih dimuat di troli dan checkout, tempat bayaran dibuat. Jika borang Reach dipakai kelak, buang syarat 'hostinger-reach'.
 */
function f11_trim_third_party() {
	global $wp_scripts;
	if ( ! ( $wp_scripts instanceof WP_Scripts ) || ! function_exists( 'f11_is_own_view' ) || ! f11_is_own_view() ) {
		return;
	}
	$pay = function_exists( 'f11_is_block_view' ) && f11_is_block_view();
	foreach ( (array) $wp_scripts->queue as $h ) {
		$src = isset( $wp_scripts->registered[ $h ] ) ? (string) $wp_scripts->registered[ $h ]->src : '';
		if ( false !== strpos( $src, 'hostinger-reach' ) || ( ! $pay && false !== stripos( $src, 'fraudnet' ) ) ) {
			wp_dequeue_script( $h );
		}
	}
}
add_action( 'wp_enqueue_scripts', 'f11_trim_third_party', 1000 );
add_action( 'wp_footer', 'f11_trim_third_party', 6 );

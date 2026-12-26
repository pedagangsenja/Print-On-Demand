<?php
/**
 * Halaman senarai Fable 11: susun, penapis (parameter asal WooCommerce, tanpa blok dan tanpa skrip), pil tema, jubin promosi.
 */
defined( 'ABSPATH' ) || exit;

/** Atribut yang boleh ditapis. Kunci = taksonomi atribut produk. */
function f11_filter_attrs() {
	return apply_filters( 'f11_filter_attrs', array( 'pa_colour' => 'Poster color', 'pa_lettering' => 'Lettering' ) );
}

function f11_per_page() {
	return max( 1, (int) get_option( 'f11_per_page', 24 ) );
}
add_filter( 'loop_shop_per_page', 'f11_per_page', 50 );

/** Pilihan susunan: susunan kedai sendiri, terbaharu, abjad. Semua design berharga sama, jadi susun ikut harga tidak ditawarkan. */
add_filter(
	'woocommerce_catalog_orderby',
	static function () {
		return array( 'menu_order' => 'Our picks', 'date' => 'Newest', 'title' => 'A to Z' );
	}
);
add_filter(
	'woocommerce_default_catalog_orderby',
	static function () {
		return 'menu_order';
	}
);

/** ?show=picks = pilihan kedai (produk bertanda Featured). */
add_action(
	'woocommerce_product_query',
	static function ( $q ) {
		if ( isset( $_GET['show'] ) && 'picks' === $_GET['show'] ) { // phpcs:ignore
			$tax   = (array) $q->get( 'tax_query' );
			$tax[] = array( 'taxonomy' => 'product_visibility', 'field' => 'name', 'terms' => 'featured' );
			$q->set( 'tax_query', $tax );
		}
	}
);

/** Alamat asas senarai semasa (tanpa nombor halaman). */
function f11_list_base() {
	if ( is_product_taxonomy() ) {
		$u = get_term_link( get_queried_object() );
		return is_wp_error( $u ) ? wc_get_page_permalink( 'shop' ) : $u;
	}
	if ( is_search() ) {
		return add_query_arg( array( 's' => rawurlencode( get_search_query( false ) ), 'post_type' => 'product' ), home_url( '/' ) );
	}
	return wc_get_page_permalink( 'shop' );
}

/** Parameter yang dikekalkan antara pautan: susunan, show, penapis atribut. */
function f11_list_args() {
	$out = array();
	foreach ( array( 'orderby', 'show' ) as $k ) {
		if ( ! empty( $_GET[ $k ] ) ) { // phpcs:ignore
			$out[ $k ] = sanitize_title( wp_unslash( $_GET[ $k ] ) ); // phpcs:ignore
		}
	}
	foreach ( f11_filter_attrs() as $tax => $label ) {
		$key = 'filter_' . wc_attribute_taxonomy_slug( $tax );
		$on  = f11_filter_chosen( $tax );
		if ( $on ) {
			$out[ $key ]                                             = implode( ',', $on );
			$out[ 'query_type_' . wc_attribute_taxonomy_slug( $tax ) ] = 'or';
		}
	}
	return $out;
}

function f11_filter_chosen( $tax ) {
	$key = 'filter_' . wc_attribute_taxonomy_slug( $tax );
	if ( empty( $_GET[ $key ] ) ) { // phpcs:ignore
		return array();
	}
	return array_values( array_filter( array_map( 'sanitize_title', explode( ',', wp_unslash( $_GET[ $key ] ) ) ) ) ); // phpcs:ignore
}

function f11_list_url( $args, $base = '' ) {
	return esc_url( add_query_arg( array_map( 'rawurlencode', $args ), $base ? $base : f11_list_base() ) );
}

/** Pautan togol satu pilihan atribut. */
function f11_filter_toggle_url( $tax, $slug ) {
	$args = f11_list_args();
	$s    = wc_attribute_taxonomy_slug( $tax );
	$on   = f11_filter_chosen( $tax );
	$on   = in_array( $slug, $on, true ) ? array_values( array_diff( $on, array( $slug ) ) ) : array_merge( $on, array( $slug ) );
	unset( $args[ 'filter_' . $s ], $args[ 'query_type_' . $s ] );
	if ( $on ) {
		$args[ 'filter_' . $s ]     = implode( ',', $on );
		$args[ 'query_type_' . $s ] = 'or';
	}
	return f11_list_url( $args );
}

function f11_filter_active() {
	foreach ( f11_filter_attrs() as $tax => $label ) {
		if ( f11_filter_chosen( $tax ) ) {
			return true;
		}
	}
	return false;
}

function f11_theme_terms() {
	$t = get_terms( array( 'taxonomy' => 'product_cat', 'hide_empty' => true, 'exclude' => array( (int) get_option( 'default_product_cat' ) ), 'orderby' => 'name' ) );
	return is_wp_error( $t ) ? array() : $t;
}

/** Panel penapis: bar sisi pada desktop, laci pada telefon. */
function f11_filter_panel() {
	$args = f11_list_args();
	$cur  = is_tax( 'product_cat' ) ? (int) get_queried_object_id() : 0;
	$sw   = array( 'black' => '#17201C', 'cream' => '#E9E4D8', 'white' => '#FFFFFF' );
	$out  = '<div class="f11-filter" id="f11-filter" hidden><div class="f11-filter__panel" role="group" aria-label="Filter designs">';
	$out .= '<div class="f11-filter__head"><span>Filter</span><button type="button" class="f11-ib" aria-label="Close filters" data-f11-close>' . f11_icon( 'x', 23 ) . '</button></div><div class="f11-filter__body">';
	$out .= '<div class="f11-fg"><div class="f11-fg__h">Theme</div>';
	$out .= '<a class="f11-fopt' . ( $cur ? '' : ' is-on' ) . '" href="' . f11_list_url( $args, wc_get_page_permalink( 'shop' ) ) . '"' . ( $cur ? '' : ' aria-current="true"' ) . '><span class="f11-fopt__r"></span>All themes</a>';
	foreach ( f11_theme_terms() as $t ) {
		$on   = $cur === (int) $t->term_id;
		$out .= '<a class="f11-fopt' . ( $on ? ' is-on' : '' ) . '" href="' . f11_list_url( $args, get_term_link( $t ) ) . '"' . ( $on ? ' aria-current="true"' : '' ) . '><span class="f11-fopt__r"></span>' . esc_html( $t->name ) . '</a>';
	}
	$out .= '</div>';
	foreach ( f11_filter_attrs() as $tax => $label ) {
		if ( ! taxonomy_exists( $tax ) ) {
			continue;
		}
		$terms = get_terms( array( 'taxonomy' => $tax, 'hide_empty' => true, 'orderby' => 'meta_value_num', 'meta_key' => 'order' ) ); // phpcs:ignore
		if ( is_wp_error( $terms ) || ! $terms ) {
			continue;
		}
		$chosen = f11_filter_chosen( $tax );
		$out   .= '<div class="f11-fg"><div class="f11-fg__h">' . esc_html( $label ) . '</div>';
		foreach ( $terms as $t ) {
			$on   = in_array( $t->slug, $chosen, true );
			$dot  = ( 'pa_colour' === $tax && isset( $sw[ $t->slug ] ) ) ? '<span class="f11-fopt__sw" style="background:' . esc_attr( $sw[ $t->slug ] ) . '"></span>' : '';
			$out .= '<a class="f11-fopt' . ( $on ? ' is-on' : '' ) . '" rel="nofollow" href="' . f11_filter_toggle_url( $tax, $t->slug ) . '"' . ( $on ? ' aria-current="true"' : '' ) . '><span class="f11-fopt__b">' . ( $on ? f11_icon( 'check', 14, '2.6' ) : '' ) . '</span>' . $dot . esc_html( $t->name ) . ( $on ? '<span class="f11-sr"> (selected)</span>' : '' ) . '</a>';
		}
		$out .= '</div>';
	}
	if ( f11_filter_active() ) {
		$clear = array_intersect_key( $args, array( 'orderby' => 1, 'show' => 1 ) );
		$out  .= '<a class="f11-link f11-link--sm f11-filter__clear" href="' . f11_list_url( $clear ) . '">Clear filters</a>';
	}
	return $out . '</div><div class="f11-filter__foot"><button type="button" class="f11-btn f11-btn--dark f11-btn--full" data-f11-close data-f11-fshow>Show designs</button></div></div><div class="f11-filter__scrim" data-f11-close></div></div>';
}

function f11_sort_form() {
	$opts = apply_filters( 'woocommerce_catalog_orderby', array() );
	$cur  = isset( $_GET['orderby'] ) ? sanitize_title( wp_unslash( $_GET['orderby'] ) ) : 'menu_order'; // phpcs:ignore
	$out  = '<form class="f11-sort" method="get" action="' . esc_url( f11_list_base() ) . '"><label class="f11-sort__l" for="f11-orderby">Sort by</label><select id="f11-orderby" name="orderby" data-f11-autosubmit>';
	foreach ( $opts as $k => $t ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . selected( $cur, $k, false ) . '>' . esc_html( $t ) . '</option>';
	}
	$out .= '</select>' . f11_icon( 'chevd', 16, '1.8' );
	foreach ( f11_list_args() as $k => $v ) {
		if ( 'orderby' !== $k ) {
			$out .= '<input type="hidden" name="' . esc_attr( $k ) . '" value="' . esc_attr( $v ) . '">';
		}
	}
	if ( is_search() ) {
		$out .= '<input type="hidden" name="s" value="' . esc_attr( get_search_query() ) . '"><input type="hidden" name="post_type" value="product">';
	}
	return $out . '<noscript><button type="submit" class="f11-btn f11-btn--ghost f11-btn--sm">Apply</button></noscript></form>';
}

/** Pil tema (baris boleh leret pada telefon). */
function f11_theme_pills( $all = true ) {
	$cur = is_tax( 'product_cat' ) ? (int) get_queried_object_id() : 0;
	$out = '<nav class="f11-pills" aria-label="Themes">';
	if ( $all ) {
		$out .= '<a class="f11-pill' . ( $cur ? '' : ' is-on' ) . '" href="' . esc_url( wc_get_page_permalink( 'shop' ) ) . '"' . ( $cur ? '' : ' aria-current="page"' ) . '>All</a>';
	}
	foreach ( f11_theme_terms() as $t ) {
		$on   = $all && $cur === (int) $t->term_id;
		$out .= '<a class="f11-pill' . ( $on ? ' is-on' : '' ) . '" href="' . esc_url( get_term_link( $t ) ) . '"' . ( $on ? ' aria-current="page"' : '' ) . '>' . esc_html( $t->name ) . '</a>';
	}
	return $out . '</nav>';
}

/**
 * v0.11.59: tema sebagai kotak bergambar di laman utama. Gambar = gambar kategori WooCommerce (Products > Categories > Thumbnail).
 * Jika satu tema belum ada gambar, semua dipapar sebagai pil teks supaya barisan tidak pincang.
 */
function f11_theme_tiles() {
	$out = '';
	foreach ( f11_theme_terms() as $t ) {
		$id = (int) get_term_meta( $t->term_id, 'thumbnail_id', true );
		if ( ! $id || ! wp_attachment_is_image( $id ) ) {
			return f11_theme_pills( false );
		}
		$out .= '<a class="f11-tt__a" href="' . esc_url( get_term_link( $t ) ) . '">' . wp_get_attachment_image( $id, 'full', false, array( 'loading' => 'lazy', 'sizes' => '(min-width: 1280px) 384px, 31vw', 'alt' => '' ) ) . '<span>' . esc_html( $t->name ) . '</span></a>';
	}
	return $out ? '<nav class="f11-tt" aria-label="Themes">' . $out . '</nav>' : '';
}

/** Kos pos tiga cetakan (hingga 18×24) daripada jadual yang sama dengan checkout. */
function f11_three_ship() {
	$t     = f11_ship_table();
	$first = (float) $t['unframed']['11x14'];
	$sum   = $first + 2 * (float) $t['extra'];
	return array( 'sum' => $sum, 'each' => round( $sum / 3, 2 ), 'first' => $first );
}

function f11_tile_three() {
	$s = f11_three_ship();
	return '<div class="f11-tile f11-tile--band"><div class="f11-tile__h">Three prints ship for ' . esc_html( f11_money( $s['sum'] ) ) . ' in the US</div><p>That is ' . esc_html( f11_money( $s['each'] ) ) . ' each, instead of ' . esc_html( f11_money( $s['first'] ) ) . ' for one.</p><a class="f11-link f11-link--sm" href="' . esc_url( f11_page_link( 'shipping-and-delivery' ) ) . '">See shipping costs</a></div>';
}

function f11_tile_size() {
	return '<div class="f11-tile f11-tile--line"><div class="f11-tile__h">Not sure about size?</div>' . f11_sizechart( 170, '', false, 'ends' ) . '<p>Five sizes from 8×10 to 24×36 inches. Every product page shows them to scale next to a 7 ft sofa.</p><a class="f11-link f11-link--sm" href="' . esc_url( f11_page_link( 'size-guide' ) ) . '">Size guide</a></div>';
}

/**
 * Carian produk: padan MANA-MANA kata, juga nama tema (kategori, tag) dan ayat poster (v0.11.24, keputusan pemilik 22 Dis 2026).
 * Carian asal WordPress mahu SEMUA kata ada dalam tajuk atau huraian, jadi "funny office" atau "gym poster" kosong
 * walaupun ada tema Office dan Gym. Kata bawah 3 huruf diabaikan. Kata umum (poster, print, wall ...) diabaikan
 * bila ada kata lain, kerana ia padan hampir semua produk. Susunan: produk yang padan paling banyak kata di atas.
 */
function f11_search_any_word( $search, $q ) {
	global $wpdb, $f11_search_parts;
	$f11_search_parts = array();
	if ( is_admin() || ! $q->is_main_query() || ! $q->is_search() || '' === trim( (string) $search ) ) {
		return $search;
	}
	$terms = array();
	foreach ( (array) $q->get( 'search_terms' ) as $t ) {
		$t = trim( (string) $t );
		if ( function_exists( 'mb_strlen' ) ? mb_strlen( $t ) >= 3 : strlen( $t ) >= 3 ) {
			$terms[] = $t;
		}
	}
	$generic  = array( 'poster', 'posters', 'print', 'prints', 'printable', 'printables', 'wall', 'art', 'decor', 'sign', 'signs', 'quote', 'quotes', 'the', 'and', 'for', 'with' );
	$specific = array();
	foreach ( $terms as $t ) {
		if ( ! in_array( strtolower( $t ), $generic, true ) ) {
			$specific[] = $t;
		}
	}
	if ( $specific ) {
		$terms = $specific;
	}
	if ( ! $terms ) {
		return $search;
	}
	$or = array();
	foreach ( array_slice( $terms, 0, 6 ) as $t ) {
		$like = '%' . $wpdb->esc_like( $t ) . '%';
		$or[] = $wpdb->prepare(
			"({$wpdb->posts}.post_title LIKE %s OR {$wpdb->posts}.post_excerpt LIKE %s OR {$wpdb->posts}.post_content LIKE %s"
			. " OR EXISTS (SELECT 1 FROM {$wpdb->term_relationships} f11tr INNER JOIN {$wpdb->term_taxonomy} f11tt ON f11tt.term_taxonomy_id = f11tr.term_taxonomy_id INNER JOIN {$wpdb->terms} f11t ON f11t.term_id = f11tt.term_id WHERE f11tr.object_id = {$wpdb->posts}.ID AND f11tt.taxonomy IN ('product_cat','product_tag') AND f11t.name LIKE %s)"
			. " OR EXISTS (SELECT 1 FROM {$wpdb->postmeta} f11pm WHERE f11pm.post_id = {$wpdb->posts}.ID AND f11pm.meta_key = '_f11_words' AND f11pm.meta_value LIKE %s))",
			$like,
			$like,
			$like,
			$like,
			$like
		);
	}
	$f11_search_parts = $or;
	$out              = ' AND (' . implode( ' OR ', $or ) . ') ';
	if ( ! is_user_logged_in() ) {
		$out .= " AND ({$wpdb->posts}.post_password = '') ";
	}
	return $out;
}
add_filter( 'posts_search', 'f11_search_any_word', 20, 2 );

/** Susunan carian ikut kaitan: bilangan kata yang padan, kemudian susunan asal WordPress (tajuk dahulu). */
function f11_search_any_word_order( $orderby, $q ) {
	global $f11_search_parts;
	if ( is_admin() || ! $q->is_main_query() || ! $q->is_search() || empty( $f11_search_parts ) || count( $f11_search_parts ) < 2 ) {
		return $orderby;
	}
	$score = array();
	foreach ( $f11_search_parts as $part ) {
		$score[] = "(CASE WHEN $part THEN 1 ELSE 0 END)";
	}
	return '(' . implode( ' + ', $score ) . ') DESC' . ( '' !== trim( (string) $orderby ) ? ', ' . $orderby : '' );
}
add_filter( 'posts_search_orderby', 'f11_search_any_word_order', 20, 2 );

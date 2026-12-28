<?php
/**
 * Pembeli AI (v0.11.61, Audit Web 6 no. 2 dan 5; pemilik "buat A" 26 Dis 2026).
 * WooCommerce 11.4 membuka katalog dan troli kepada pembantu AI (UCP, WooCommerce > Settings > AI tools). Pembantu itu tidak nampak halaman
 * produk, hanya data produk, jadi maklumat yang pembeli mesti tahu ditambah di sini. Carian untuk pembantu AI: inc/carian.php.
 *  1. Huraian produk dan setiap pilihan menyebut bingkai tidak termasuk, isi pek digital dan cara hantar. Halaman kedai tidak berubah.
 *  2. Jenama WooCommerce = nama kedai bagi setiap produk (medan kosong = produk tidak boleh disenarai). Arkib jenama dialih ke senarai kedai.
 *  3. Tetapan WooCommerce "Shipping policy page" dan "FAQ page" diisi sekali jika kosong (tiada dalam REST settings).
 *  4. /llms.txt tema menggantikan versi plugin Hostinger Tools (menyenaraikan troli dan akaun, tiada harga atau kos pos).
 */
defined( 'ABSPATH' ) || exit;

/* ---------- 1. Huraian untuk pembantu AI ---------- */

/** Permintaan semasa membaca katalog dari luar laman (UCP atau Store API products)? $set menukar keadaan. */
function f11_ai_reader( $set = null ) {
	static $on = false;
	if ( null !== $set ) {
		$on = (bool) $set;
	}
	return $on;
}

add_filter(
	'rest_pre_dispatch',
	static function ( $result, $server, $request ) {
		// REST_REQUEST: panggilan REST dalaman semasa halaman biasa dilukis tidak dikira.
		if ( defined( 'REST_REQUEST' ) && REST_REQUEST && preg_match( '#^/wc/(ucp/|store/(v1/)?products(/|$))#', $request->get_route() ) ) {
			f11_ai_reader( true );
		}
		return $result;
	},
	5,
	3
);

/** Isi pek digital dalam satu baris. */
function f11_digital_note() {
	return count( f11_digital_files() ) . ' JPG files (300 DPI) that print at 26 sizes, from 4×5 to 24×36 in. Download right after payment. For personal use.';
}

/** Nota satu pilihan (format + saiz): apa yang pembeli terima. Kosong bagi format yang tidak dikenali. */
function f11_format_note( $format, $size = '' ) {
	if ( 'digital-download' === $format ) {
		return 'Digital file to print yourself, nothing is shipped. ' . f11_digital_note();
	}
	if ( 'unframed-print' !== $format ) {
		return '';
	}
	$z = f11_sizes();
	return 'Printed poster' . ( isset( $z[ $size ] ) ? ', ' . $z[ $size ]['label'] . ' in (' . f11_size_cm_round( $z[ $size ] ) . ' cm)' : '' ) . '. One matte poster without a frame, printed to order and shipped rolled in a protective tube. The room pictures are computer-generated and the frame is not included.';
}

add_filter(
	'woocommerce_product_get_short_description',
	static function ( $text, $product ) {
		if ( ! f11_ai_reader() || ! $product->is_type( 'variable' ) || f11_product_data( $product )['framed'] ) {
			return $text;
		}
		return trim( $text . "\n\nSold as a printed poster without a frame, or as a digital file to print yourself (nothing is shipped). The room pictures are computer-generated and the frame is not included." );
	},
	10,
	2
);
add_filter(
	'woocommerce_product_variation_get_short_description',
	static function ( $text, $variation ) {
		if ( ! f11_ai_reader() || '' !== trim( (string) $text ) ) {
			return $text;
		}
		$a = $variation->get_attributes();
		return f11_format_note( isset( $a['pa_format'] ) ? (string) $a['pa_format'] : '', isset( $a['pa_size'] ) ? (string) $a['pa_size'] : '' );
	},
	10,
	2
);

/* ---------- 2. Jenama ---------- */

/** Produk tanpa jenama diberi nama kedai. */
function f11_set_brand( $product_id ) {
	if ( taxonomy_exists( 'product_brand' ) && ! get_the_terms( $product_id, 'product_brand' ) ) {
		wp_set_object_terms( $product_id, get_bloginfo( 'name' ), 'product_brand' );
	}
}
add_action( 'woocommerce_new_product', 'f11_set_brand' );
add_action( 'woocommerce_update_product', 'f11_set_brand' );

// Satu jenama sahaja: arkibnya salinan senarai kedai, jadi dialih dan tidak masuk sitemap.
add_action(
	'template_redirect',
	static function () {
		if ( is_tax( 'product_brand' ) ) {
			wp_safe_redirect( wc_get_page_permalink( 'shop' ), 301 );
			exit;
		}
	},
	1
);
add_filter(
	'wp_sitemaps_taxonomies',
	static function ( $tax ) {
		unset( $tax['product_brand'] );
		return $tax;
	}
);

/* ---------- 3. Halaman polisi untuk pembantu AI ---------- */

add_action(
	'init',
	static function () {
		if ( get_option( 'f11_ai_pages' ) ) {
			return;
		}
		foreach ( array( 'woocommerce_shipping_policy_page_id' => 'shipping-and-delivery', 'woocommerce_faq_page_id' => 'faq' ) as $opt => $slug ) {
			$page = (int) get_option( $opt ) > 0 ? null : get_page_by_path( $slug );
			if ( $page ) {
				update_option( $opt, $page->ID );
			}
		}
		update_option( 'f11_ai_pages', 1, true );
	},
	20
);

/* ---------- 4. /llms.txt ---------- */

/** Teks satu baris tanpa HTML. */
function f11_ai_line( $text ) {
	return trim( preg_replace( '/\s+/u', ' ', html_entity_decode( wp_strip_all_tags( (string) $text ), ENT_QUOTES, 'UTF-8' ) ) );
}

/** "$27.90", atau "from $27.90" jika harga berbeza antara produk. */
function f11_ai_price( $prices ) {
	return ( min( $prices ) < max( $prices ) ? 'from ' : '' ) . f11_money( min( $prices ) );
}

/** Kandungan /llms.txt: apa yang dijual, harga, pos, pulangan, senarai poster, halaman bantuan, kemudian bahagian WooCommerce. */
function f11_llms_txt() {
	$posters = wc_get_products( array( 'status' => 'publish', 'visibility' => 'catalog', 'limit' => 100, 'orderby' => 'menu_order', 'order' => 'ASC' ) );
	$print   = array();
	$digital = array();
	foreach ( array_slice( $posters, 0, 12 ) as $p ) { // Harga ditetapkan ikut saiz, bukan ikut design: 12 produk cukup.
		$d = $p->is_type( 'variable' ) ? f11_product_data( $p ) : array();
		foreach ( empty( $d['unframed'] ) ? array() : $d['unframed'] as $size => $v ) {
			$print[ $size ][] = $v['price'];
		}
		if ( ! empty( $d['digital'] ) ) {
			$digital[] = $d['digital']['price'];
		}
	}
	$sizes = array();
	foreach ( f11_sizes() as $k => $z ) {
		if ( isset( $print[ $k ] ) ) {
			$sizes[] = $z['label'] . ' in ' . f11_ai_price( $print[ $k ] );
		}
	}
	$ship = static function ( $zone, $vat = '' ) {
		$t = f11_ship_table( $zone );
		$x = array_map( static function ( $s ) use ( $t ) { return f11_ship_extra( $t, $s ); }, array_keys( $t['unframed'] ) );
		return f11_money( min( $t['unframed'] ) ) . ' for the first print (' . f11_money( $t['unframed']['24x36'] ) . ' for 24×36 in)' . $vat . ', then ' . f11_ai_price( $x ) . ' for each extra print.';
	};

	$name = f11_ai_line( get_bloginfo( 'name' ) );
	$o    = array( '# ' . $name, '' );
	$o[]  = '> Typography posters with a few bold words, from an independent design studio. Each design is sold as a printed poster without a frame, or as a digital file to print yourself. Prices are in US dollars.';
	array_push( $o, '', '## What we sell', '' );
	if ( $sizes ) {
		$o[] = '- Printed poster: matte paper, no frame, printed to order. ' . implode( ', ', $sizes ) . '. Shipping is extra, see below.';
	}
	if ( $digital ) {
		$o[] = '- Digital file to print yourself: ' . f11_ai_price( $digital ) . ', nothing is shipped. ' . f11_digital_note();
	}
	$o[] = '- Room pictures are computer-generated to show the design in a frame on a wall. The frame is not included.';

	array_push( $o, '', '## Shipping, returns and payment', '' );
	$o[] = '- United States: ' . $ship( 'us' ) . ' Usually arrives in ' . f11_eta_days_text() . '.';
	$o[] = '- EU, UK and Norway: ' . $ship( 'eu', ', VAT included' ) . ' Usually arrives in ' . f11_eta_weeks_text( 'intl' ) . '.';
	$o[] = '- Most other countries: ' . $ship( 'intl' ) . ' Usually arrives in ' . f11_eta_weeks_text( 'intl' ) . '. Import duties or taxes may be charged on delivery.';
	$o[] = '- 30-day promise on every print: damaged, or not happy with it, we reprint it or refund it. Nothing to send back.';
	$o[] = '- Custom orders (by email quote): replaced or refunded only if damaged, misprinted or our mistake.';
	$o[] = '- Digital files are not refundable. If a file does not open or print properly, we fix it or send a new one.';
	$o[] = '- An order can be changed or cancelled within 12 hours.';
	$o[] = '- ' . f11_pay_line() . ' No account needed.';

	array_push( $o, '', '## Posters', '' );
	foreach ( $posters as $p ) {
		$o[] = '- [' . f11_ai_line( $p->get_name() ) . '](' . $p->get_permalink() . '): ' . f11_ai_line( $p->get_short_description() );
	}

	array_push( $o, '', '## Browse', '' );
	$o[] = '- [All posters](' . wc_get_page_permalink( 'shop' ) . ')';
	foreach ( f11_theme_terms() as $t ) {
		$o[] = '- [' . f11_ai_line( $t->name ) . ' posters](' . get_term_link( $t ) . ')';
	}

	$help = array();
	foreach ( array( 'shipping-and-delivery', 'returns-and-replacements', 'faq', 'size-guide', 'how-to-print', 'license', 'track-order', 'contact', 'about' ) as $slug ) {
		$page = get_page_by_path( $slug );
		if ( $page && 'publish' === $page->post_status ) {
			$help[] = '- [' . f11_ai_line( get_the_title( $page ) ) . '](' . get_permalink( $page ) . ')';
		}
	}
	if ( $help ) {
		array_push( $o, '', '## Help', '', ...$help );
	}

	// Bahagian WooCommerce (alamat API pembantu AI dan polisi): semakan kesediaan AI WooCommerce mencari bahagian ini dalam fail.
	try {
		$status = wc_get_container()->get( \Automattic\WooCommerce\Internal\LlmsTxt\LlmsTxt::class )->get_status();
		if ( ! empty( $status['section'] ) ) {
			array_push( $o, '', trim( $status['section'] ) );
		}
	} catch ( \Throwable $e ) {
		unset( $e ); // Kelas dalaman WooCommerce boleh berubah: fail tetap keluar tanpa bahagian ini.
	}
	return implode( "\n", $o ) . "\n";
}

add_action(
	'parse_request',
	static function ( $wp ) {
		if ( 'llms.txt' !== $wp->request || ! function_exists( 'WC' ) || 'yes' === get_option( 'woocommerce_coming_soon' ) ) {
			return;
		}
		$key  = 'f11_llms_' . md5( F11_VER . WC_Cache_Helper::get_transient_version( 'product' ) );
		$text = get_transient( $key );
		if ( ! is_string( $text ) || '' === $text ) {
			$text = f11_llms_txt();
			set_transient( $key, $text, HOUR_IN_SECONDS );
		}
		do_action( 'litespeed_control_set_nocache', 'llms.txt' );
		status_header( 200 );
		f11_security_headers();
		header( 'Content-Type: text/plain; charset=UTF-8' );
		header( 'Cache-Control: public, max-age=600' );
		header( 'X-Robots-Tag: noindex' ); // Untuk pembantu AI, bukan hasil carian.
		echo $text; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- text/plain
		exit;
	},
	1 // Sebelum plugin Hostinger Tools (10).
);

<?php
/**
 * Google (Carian + Imej). Keputusan pemilik 19 Dis 2026, thread Google 1. Tiada plugin SEO: tema menulis sendiri (lihat juga seo.php).
 *  1. <title>: produk = nama + "Poster" + jenis hiasan dinding; kategori dan senarai kedai disebut sebagai poster. Bahagian tajuk paling panjang 60 aksara.
 *  2. alt gambar produk: dijana daripada data produk (nama, warna, ayat pada poster) ikut jenis gambar, paling panjang 125 aksara.
 *     Jenis gambar dibaca daripada nama fail: -poster-framed (mockup), -poster-design (design rata), -poster-sizes (semua saiz).
 *  3. Schema: brand + semua gambar; di halaman produk, setiap variasi (format + saiz) jadi Product dengan Offer sendiri di bawah
 *     ProductGroup, kerana Google hanya membaca harga tepat dan kos pos pada Offer, bukan pada AggregateOffer (julat harga).
 *     Kos pos dibaca daripada f11_ship_table(), sumber yang sama dengan troli. Tempoh hantar + polisi pulangan sejak v0.11.44.
 *     Tiada polisi pulangan dalam schema (belum diputuskan pemilik).
 *     Suis: tetapan f11_schema_group (REST /wp/v2/settings) = false mengembalikan Product + AggregateOffer WooCommerce.
 *  4. Pautan variasi (?attribute_pa_format=...&attribute_pa_size=...) memilih format dan saiz itu (assets/js/variant.js).
 *  5. v0.11.69 (G3; pemilik "buat G3 dahulu" 28 Dis 2026, thread Naikkan Wallmotto di carian Google):
 *     a. Schema: design rata (-poster-design) jadi gambar PERTAMA dan gambar setiap variasi, kerana mockup ialah gambar bilik janaan AI
 *        dan bingkainya tidak dijual. og:image (seo.php) dan susunan galeri di halaman kekal mockup dahulu.
 *        Suis: tetapan f11_schema_rata (REST /wp/v2/settings) = false mengembalikan susunan galeri.
 *     b. Alt mockup kedua dan ketiga = alt tulisan tangan lampiran itu (bilik + bingkai, satu ayat setiap gambar), bukan lagi satu
 *        ayat umum yang sama. Tanda AI dalam fail gambar: inc/tanda-ai.php.
 *  6. v0.11.73 (pemilik "ya" 28 Dis 2026 3:00 PM, thread yang sama): variasi fail digital menyatakan kos pos 0 dan tempoh 0 hari
 *     (tiada pos, muat turun serta-merta selepas bayaran) untuk negara yang sama dengan variasi cetakan, supaya Offer digital
 *     lengkap bagi Google. Suis: tetapan f11_schema_pos_digital (REST /wp/v2/settings) = false membuangnya semula.
 */
defined( 'ABSPATH' ) || exit;

add_action(
	'init',
	static function () {
		register_setting( 'general', 'f11_schema_group', array( 'type' => 'boolean', 'show_in_rest' => true, 'default' => true ) );
		register_setting( 'general', 'f11_schema_rata', array( 'type' => 'boolean', 'show_in_rest' => true, 'default' => true ) );
		register_setting( 'general', 'f11_schema_pos_digital', array( 'type' => 'boolean', 'show_in_rest' => true, 'default' => true ) );
	}
);

/** Potong teks pada sempadan perkataan supaya muat $max aksara (termasuk "…"). */
function f11_google_cut( $text, $max ) {
	$text = trim( preg_replace( '/\s+/u', ' ', (string) $text ) );
	if ( mb_strlen( $text ) <= $max ) {
		return $text;
	}
	$cut = mb_substr( $text, 0, max( 0, $max - 1 ) );
	$sp  = mb_strrpos( $cut, ' ' );
	if ( false !== $sp && $sp > 0 ) {
		$cut = mb_substr( $cut, 0, $sp );
	}
	return rtrim( $cut, " ,;:.\u{2013}\u{2014}-" ) . "\u{2026}";
}

/** Kata sifat tema atau bilik untuk tajuk: kategori pertama selain "Motivation"; jika tiada, "Motivational". */
function f11_google_room( $product ) {
	$names = wp_get_post_terms( $product->get_id(), 'product_cat', array( 'fields' => 'names' ) );
	$names = is_wp_error( $names ) ? array() : array_values( array_diff( $names, array( 'Motivation', 'Uncategorized' ) ) );
	return $names ? $names[0] : 'Motivational';
}

/** Nama produk yang berakhir dengan "Poster" (tidak diulang jika nama sudah menyebut poster atau print). */
function f11_google_base_name( $product ) {
	$name = trim( wp_strip_all_tags( $product->get_name() ) );
	return preg_match( '/\b(poster|print)s?$/i', $name ) ? $name : $name . ' Poster';
}

/* ---------- 1. Tajuk halaman ---------- */

add_filter(
	'document_title_parts',
	static function ( $parts ) {
		if ( ! function_exists( 'is_product' ) || is_feed() ) {
			return $parts;
		}
		$room = 60; // Had bahagian tajuk sahaja; nama kedai di hujung boleh terpotong dalam hasil carian tanpa rugi.
		$c    = array();
		if ( is_product() ) {
			$p = wc_get_product( get_queried_object_id() );
			if ( ! $p ) {
				return $parts;
			}
			$own = trim( (string) get_post_meta( $p->get_id(), '_f11_seo_title', true ) );
			if ( '' !== $own ) {
				$parts['title'] = $own;
				return $parts;
			}
			$base = f11_google_base_name( $p );
			$c    = array( $base . ', ' . f11_google_room( $p ) . ' Wall Art Print', $base . ', Wall Art Print', $base );
		} elseif ( is_product_category() ) {
			$t   = get_queried_object();
			$adj = 'Motivation' === $t->name ? 'Motivational' : $t->name;
			$c   = array( $adj . ' Posters & Typography Wall Art Prints', $adj . ' Posters & Wall Art Prints', $adj . ' Posters' );
		} elseif ( is_shop() && ! is_search() ) {
			$c = array( 'All Posters: Typography Wall Art Prints', 'All Posters' );
		}
		foreach ( $c as $i => $t ) {
			if ( mb_strlen( $t ) <= $room || count( $c ) - 1 === $i ) {
				$parts['title'] = apply_filters( 'f11_google_title', $t, $parts );
				break;
			}
		}
		return $parts;
	},
	20
);

/* ---------- 2. Alt gambar produk ---------- */

/** Produk yang memiliki gambar ini: induk lampiran, atau produk halaman semasa jika gambar ada dalam galerinya. */
function f11_google_img_product( $att ) {
	static $map = null;
	if ( $att->post_parent && 'product' === get_post_type( $att->post_parent ) ) {
		return wc_get_product( $att->post_parent );
	}
	if ( null === $map ) {
		if ( ! did_action( 'wp' ) ) {
			return null;
		}
		$map = array();
		$p   = is_product() ? wc_get_product( get_queried_object_id() ) : null;
		if ( $p ) {
			foreach ( array_merge( array( $p->get_image_id() ), $p->get_gallery_image_ids() ) as $id ) {
				$map[ (int) $id ] = $p;
			}
		}
	}
	return isset( $map[ $att->ID ] ) ? $map[ $att->ID ] : null;
}

/** Alt text bagi satu gambar produk; rentetan kosong jika gambar bukan gambar produk yang dikenali. */
function f11_google_alt( $att ) {
	$file = basename( (string) get_post_meta( $att->ID, '_wp_attached_file', true ) );
	if ( ! preg_match( '/-poster-(framed|design|sizes)/', $file, $m ) ) {
		return '';
	}
	$p = f11_google_img_product( $att );
	if ( ! $p ) {
		return '';
	}
	$name  = trim( wp_strip_all_tags( $p->get_name() ) );
	$col   = trim( (string) $p->get_attribute( 'pa_colour' ) );
	$col   = ( '' === $col || false !== strpos( $col, ',' ) ) ? '' : ' in ' . strtolower( $col );
	$words = trim( preg_replace( '/\s+/u', ' ', (string) get_post_meta( $p->get_id(), '_f11_words', true ) ) );
	$read  = false;
	if ( 'sizes' === $m[1] ) {
		$d   = $p->is_type( 'variable' ) && function_exists( 'f11_product_data' ) ? f11_product_data( $p ) : array();
		$sz  = empty( $d['unframed'] ) ? array() : array_keys( $d['unframed'] );
		$alt = count( $sz ) > 1
			? $name . ' poster in ' . count( $sz ) . ' sizes, ' . str_replace( 'x', "\u{00D7}", $sz[0] ) . ' to ' . str_replace( 'x', "\u{00D7}", end( $sz ) ) . ' inches, shown to scale'
			: $name . ' poster sizes shown to scale';
	} elseif ( 'design' === $m[1] ) {
		$alt  = $name . ' poster' . $col . ', full design.';
		$read = true;
	} elseif ( (int) $p->get_image_id() === (int) $att->ID ) {
		$alt  = $name . ' poster' . $col . ( '' === $col ? '' : ',' ) . ' shown in a frame.';
		$read = true;
	} else {
		// v0.11.69: setiap mockup ada alt tulisan tangan sendiri (cth. "... in a light oak frame beside wooden stairs").
		$own = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( (string) get_post_meta( $att->ID, '_wp_attachment_image_alt', true ) ) ) );
		$alt = '' !== $own ? f11_google_cut( $own, 125 ) : $name . ' poster' . $col . ', framed on a wall in a room';
	}
	if ( $read ) {
		$left = 125 - mb_strlen( $alt ) - 11; // " It reads: "
		$alt  = ( '' !== $words && $left >= 30 ) ? $alt . ' It reads: ' . f11_google_cut( $words, $left ) : rtrim( $alt, '.' );
	}
	return apply_filters( 'f11_google_alt', $alt, $att, $p );
}

add_filter(
	'wp_get_attachment_image_attributes',
	static function ( $attr, $att ) {
		if ( is_admin() || ! function_exists( 'wc_get_product' ) || ! $att instanceof WP_Post ) {
			return $attr;
		}
		// Templat yang memberi alt sendiri (termasuk alt kosong bagi gambar hiasan) tidak diubah.
		$stored = trim( wp_strip_all_tags( (string) get_post_meta( $att->ID, '_wp_attachment_image_alt', true ) ) );
		if ( ( isset( $attr['alt'] ) ? (string) $attr['alt'] : '' ) !== $stored ) {
			return $attr;
		}
		$alt = f11_google_alt( $att );
		if ( '' !== $alt ) {
			$attr['alt'] = $alt;
		}
		return $attr;
	},
	10,
	2
);

/* ---------- 3. Schema ---------- */

/**
 * Tempoh hantar (hari bekerja) untuk schema (v0.11.44): masa cetak 2-7 hari + masa pos = tetapan f11_eta_days, jadi jumlahnya
 * sentiasa sama dengan tempoh pada halaman produk dan Shipping. Kosong jika tetapan tiada.
 */
function f11_google_delivery_time( $kind ) {
	$eta = get_option( 'f11_eta_days' );
	if ( empty( $eta[ $kind ][0] ) || empty( $eta[ $kind ][1] ) ) {
		return array();
	}
	$make = apply_filters( 'f11_google_handling_days', array( 2, 7 ) );
	$a    = array( min( (int) $make[0], (int) $eta[ $kind ][0] ), min( (int) $make[1], (int) $eta[ $kind ][1] ) );
	$q    = static function ( $min, $max ) {
		return array( '@type' => 'QuantitativeValue', 'minValue' => $min, 'maxValue' => $max, 'unitCode' => 'DAY' );
	};
	return array(
		'@type'        => 'ShippingDeliveryTime',
		'handlingTime' => $q( $a[0], $a[1] ),
		'transitTime'  => $q( (int) $eta[ $kind ][0] - $a[0], (int) $eta[ $kind ][1] - $a[1] ),
	);
}

/**
 * Polisi pulangan untuk schema (v0.11.44). MESTI sama dengan halaman Returns and replacements:
 * cetakan = 30 hari selepas sampai, wang poster dipulangkan, tiada yang perlu dihantar balik; fail digital = tidak dipulangkan.
 * returnMethod sengaja tiada: pembeli simpan poster, jadi "hantar melalui pos" tidak benar.
 */
function f11_google_return_policy( $digital ) {
	$p = array(
		'@type'              => 'MerchantReturnPolicy',
		'applicableCountry'  => array( 'US', 'CA', 'AU', 'GB' ),
		'merchantReturnLink' => f11_page_link( 'returns-and-replacements' ),
	);
	if ( $digital ) {
		$p['returnPolicyCategory'] = 'https://schema.org/MerchantReturnNotPermitted';
		return $p;
	}
	$p['returnPolicyCategory'] = 'https://schema.org/MerchantReturnFiniteReturnWindow';
	$p['merchantReturnDays']   = 30;
	$p['returnFees']           = 'https://schema.org/FreeReturn';
	$p['refundType']           = 'https://schema.org/FullRefund';
	return $p;
}

/** Negara yang disebut dalam schema kos pos, ikut zon f11_ship_table(). Satu sumber untuk variasi cetakan dan fail digital. */
function f11_google_ship_countries() {
	return (array) apply_filters( 'f11_google_ship_countries', array( 'us' => array( 'US' ), 'intl' => array( 'CA', 'AU' ), 'eu' => array( 'GB' ) ) );
}

/**
 * Fail digital (v0.11.73): tiada apa yang dipos dan fail boleh dimuat turun sejurus selepas bayaran, jadi kos pos 0 dan tempoh 0 hari.
 * MESTI sama dengan halaman produk ("Instant download right after payment", "Nothing is shipped"). Negara = senarai variasi cetakan.
 */
function f11_google_shipping_digital() {
	if ( ! get_option( 'f11_schema_pos_digital', true ) ) {
		return array();
	}
	$cur  = get_woocommerce_currency();
	$zero = array( '@type' => 'QuantitativeValue', 'minValue' => 0, 'maxValue' => 0, 'unitCode' => 'DAY' );
	$out  = array();
	foreach ( f11_google_ship_countries() as $ccs ) {
		foreach ( (array) $ccs as $cc ) {
			$out[] = array(
				'@type'               => 'OfferShippingDetails',
				'shippingRate'        => array( '@type' => 'MonetaryAmount', 'value' => wc_format_decimal( 0, 2 ), 'currency' => $cur ),
				'shippingDestination' => array( '@type' => 'DefinedRegion', 'addressCountry' => $cc ),
				'deliveryTime'        => array( '@type' => 'ShippingDeliveryTime', 'handlingTime' => $zero, 'transitTime' => $zero ),
			);
		}
	}
	return $out;
}

/** Kos pos satu variasi cetakan untuk schema: AS + beberapa negara utama zon luar AS. Kosong bagi fail digital. */
function f11_google_shipping( $format, $size ) {
	$kind = 'unframed-print' === $format ? 'unframed' : ( 0 === strpos( $format, 'framed-' ) ? 'framed' : '' );
	if ( '' === $kind ) {
		return array();
	}
	$ok  = array_keys( (array) WC()->countries->get_shipping_countries() );
	$cur = get_woocommerce_currency();
	$out = array();
	foreach ( f11_google_ship_countries() as $zone => $ccs ) {
		$t = f11_ship_table( $zone );
		if ( ! isset( $t[ $kind ][ $size ] ) ) {
			continue;
		}
		foreach ( $ccs as $cc ) {
			if ( ! in_array( $cc, $ok, true ) || in_array( $cc, f11_no_ship_countries(), true ) ) {
				continue;
			}
			$row = array(
				'@type'               => 'OfferShippingDetails',
				'shippingRate'        => array( '@type' => 'MonetaryAmount', 'value' => wc_format_decimal( $t[ $kind ][ $size ], 2 ), 'currency' => $cur ),
				'shippingDestination' => array( '@type' => 'DefinedRegion', 'addressCountry' => $cc ),
			);
			$time = f11_google_delivery_time( 'us' === $zone ? $kind : 'intl' );
			if ( $time ) {
				$row['deliveryTime'] = $time;
			}
			$out[] = $row;
		}
	}
	return $out;
}

add_filter(
	'woocommerce_structured_data_product',
	static function ( $markup, $product ) {
		if ( ! is_array( $markup ) || ! $product instanceof WC_Product ) {
			return $markup;
		}
		$markup['brand'] = array( '@type' => 'Brand', 'name' => get_bloginfo( 'name' ) );
		$imgs            = array();
		$rata            = array();
		$dahulu          = (bool) get_option( 'f11_schema_rata', true );
		foreach ( array_merge( array( $product->get_image_id() ), $product->get_gallery_image_ids() ) as $id ) {
			$u = $id ? wp_get_attachment_image_url( $id, 'full' ) : false;
			if ( ! $u || in_array( $u, $imgs, true ) || in_array( $u, $rata, true ) ) {
				continue;
			}
			// v0.11.69: design rata dahulu (gambar tepat barang yang dijual); mockup bilik dan gambar saiz selepasnya.
			if ( $dahulu && false !== strpos( basename( (string) get_post_meta( $id, '_wp_attached_file', true ) ), '-poster-design' ) ) {
				$rata[] = $u;
			} else {
				$imgs[] = $u;
			}
		}
		$imgs = array_merge( $rata, $imgs );
		if ( $imgs ) {
			$markup['image'] = $imgs;
		}
		if ( ! $product->is_type( 'variable' ) || ! is_product() || (int) get_queried_object_id() !== $product->get_id() || ! get_option( 'f11_schema_group', true ) ) {
			return $markup;
		}
		$old    = isset( $markup['offers'][0] ) && is_array( $markup['offers'][0] ) ? $markup['offers'][0] : array();
		$until  = isset( $old['priceValidUntil'] ) ? $old['priceValidUntil'] : gmdate( 'Y-12-31', time() + YEAR_IN_SECONDS );
		$base   = f11_google_base_name( $product );
		$vars   = array();
		$framed = false;
		foreach ( $product->get_children() as $vid ) {
			$v = wc_get_product( $vid );
			if ( ! $v || ! $v->is_purchasable() || '' === (string) $v->get_price() ) {
				continue;
			}
			$a = $v->get_attributes();
			$f = isset( $a['pa_format'] ) ? (string) $a['pa_format'] : '';
			$s = isset( $a['pa_size'] ) ? (string) $a['pa_size'] : '';
			if ( '' === $f || '' === $s ) {
				continue; // Variasi "Any" tiada harga dan pautan tunggal.
			}
			$ft    = get_term_by( 'slug', $f, 'pa_format' );
			$st    = get_term_by( 'slug', $s, 'pa_size' );
			$size  = $st ? $st->name : $s;
			$offer = array(
				'@type'           => 'Offer',
				'url'             => $v->get_permalink(),
				'price'           => wc_format_decimal( wc_get_price_to_display( $v ), wc_get_price_decimals() ),
				'priceCurrency'   => get_woocommerce_currency(),
				'priceValidUntil' => $until,
				'availability'    => 'https://schema.org/' . ( $v->is_in_stock() ? 'InStock' : 'OutOfStock' ),
				'itemCondition'   => 'https://schema.org/NewCondition',
			);
			if ( isset( $old['seller'] ) ) {
				$offer['seller'] = $old['seller'];
			}
			$ship = $v->needs_shipping() ? f11_google_shipping( $f, $s ) : ( 'digital-download' === $f ? f11_google_shipping_digital() : array() );
			if ( $ship ) {
				$offer['shippingDetails'] = $ship;
			}
			$offer['hasMerchantReturnPolicy'] = f11_google_return_policy( 'digital-download' === $f );
			$one = array(
				'@type' => 'Product',
				'name'  => $base . ', ' . ( 'digital-download' === $f ? 'Digital Download' : ( $ft ? $ft->name : $f ) . ' ' . $size ),
				'sku'   => $v->get_sku() ? $v->get_sku() : (string) $vid,
				'size'  => $size,
			);
			if ( 0 === strpos( $f, 'framed-' ) ) {
				$one['color'] = ucfirst( substr( $f, 7 ) ) . ' frame';
				$framed       = true;
			}
			if ( $imgs ) {
				$one['image'] = $imgs[0];
			}
			$about = trim( ( empty( $markup['description'] ) ? '' : $markup['description'] ) . ' ' . f11_format_note( $f, $s ) );
			if ( '' !== $about ) {
				$one['description'] = $about;
			}
			$one['offers'] = $offer;
			$vars[]        = $one;
		}
		if ( count( $vars ) < 2 ) {
			return $markup;
		}
		unset( $markup['offers'], $markup['sku'], $markup['gtin'], $markup['mpn'], $markup['potentialAction'], $markup['inProductGroupWithID'] );
		$markup['@type']          = 'ProductGroup';
		$markup['productGroupID'] = $product->get_sku() ? $product->get_sku() : (string) $product->get_id();
		$markup['variesBy']       = $framed ? array( 'https://schema.org/size', 'https://schema.org/color' ) : array( 'https://schema.org/size' );
		$markup['hasVariant']     = $vars;
		return $markup;
	},
	20,
	2
);

// WooCommerce hanya mencetak jenis schema yang disenaraikan untuk halaman itu.
add_filter(
	'woocommerce_structured_data_type_for_page',
	static function ( $types ) {
		if ( function_exists( 'is_product' ) && is_product() ) {
			$types[] = 'productgroup';
		}
		return $types;
	}
);

// Laman utama: siapa kedai ini (nama, alamat laman, logo).
add_action(
	'wp_head',
	static function () {
		if ( ! is_front_page() ) {
			return;
		}
		$org = array(
			'@context' => 'https://schema.org',
			'@type'    => 'Organization',
			'name'     => get_bloginfo( 'name' ),
			'url'      => home_url( '/' ),
			'logo'     => get_stylesheet_directory_uri() . '/assets/img/favicon-192.png',
			'sameAs'   => array( F11_PINTEREST ),
		);
		echo '<script type="application/ld+json">' . wp_json_encode( $org, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . '</script>' . "\n";
	},
	3
);

/* ---------- 4. Pautan variasi memilih format dan saiz ---------- */

add_action(
	'wp_enqueue_scripts',
	static function () {
		if ( function_exists( 'is_product' ) && is_product() && wp_script_is( 'f11-product', 'enqueued' ) ) {
			wp_enqueue_script( 'f11-variant', get_stylesheet_directory_uri() . '/assets/js/variant.js', array( 'f11-product' ), F11_VER, array( 'strategy' => 'defer', 'in_footer' => true ) );
		}
	},
	110
);

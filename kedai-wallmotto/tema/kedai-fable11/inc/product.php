<?php
/**
 * Halaman produk: data variasi, kotak beli, kad produk.
 * Model data: satu produk berubah-ubah bagi setiap design.
 *   pa_format: digital-download | unframed-print | framed-black | framed-white
 *   pa_size:   5-files | 8x10 | 11x14 | 16x20 | 18x24 | 24x36
 */
defined( 'ABSPATH' ) || exit;

function f11_product_data( $product ) {
	static $cache = array();
	$pid = $product->get_id();
	if ( isset( $cache[ $pid ] ) ) {
		return $cache[ $pid ];
	}
	$ship = f11_ship_table();
	$intl = f11_ship_table( 'intl' );
	$eu   = f11_ship_table( 'eu' );
	$d    = array(
		'id'       => $pid,
		'name'     => $product->get_name(),
		'digital'  => null,
		'unframed' => array(),
		'framed'   => array(),
		'extra'    => (float) $ship['extra'],
		'intl'     => array( 'ship' => array_map( 'floatval', $intl['unframed'] ), 'extra' => (float) $intl['extra'], 'extra_by' => (object) array_map( 'floatval', $intl['extra_by'] ), 'weeks' => f11_eta_weeks_text( 'intl' ) ),
		'eu'       => array( 'ship' => array_map( 'floatval', $eu['unframed'] ), 'extra' => (float) $eu['extra'], 'extra_by' => (object) array_map( 'floatval', $eu['extra_by'] ) ),
		// v0.11.56: negara pelawat dibaca di pelayar (halaman dicache); senarai ini menentukan zon kadar dan negara yang tidak dilayan.
		'vat'      => f11_vat_countries(),
		'noship'   => f11_no_ship_countries(),
		'eta'      => get_option( 'f11_eta_days' ) ? get_option( 'f11_eta_days' ) : null,
		'hol'      => f11_holidays(),
	);
	foreach ( $product->get_children() as $vid ) {
		$v = wc_get_product( $vid );
		if ( ! $v || ! $v->is_purchasable() || ! $v->is_in_stock() ) {
			continue;
		}
		$a     = $v->get_attributes();
		$f     = isset( $a['pa_format'] ) ? $a['pa_format'] : '';
		$s     = isset( $a['pa_size'] ) ? $a['pa_size'] : '';
		$price = (float) wc_get_price_to_display( $v );
		if ( 'digital-download' === $f ) {
			$d['digital'] = array( 'id' => $vid, 'price' => $price );
		} elseif ( 'unframed-print' === $f ) {
			$d['unframed'][ $s ] = array( 'id' => $vid, 'price' => $price, 'ship' => isset( $ship['unframed'][ $s ] ) ? (float) $ship['unframed'][ $s ] : null );
		} elseif ( 0 === strpos( $f, 'framed-' ) ) {
			$d['framed'][ substr( $f, 7 ) ][ $s ] = array( 'id' => $vid, 'price' => $price, 'ship' => isset( $ship['framed'][ $s ] ) ? (float) $ship['framed'][ $s ] : null );
		}
	}
	$from = array();
	if ( $d['digital'] ) {
		$from['digital'] = $d['digital']['price'];
	}
	if ( $d['unframed'] ) {
		$from['unframed'] = min( wp_list_pluck( $d['unframed'], 'price' ) );
	}
	if ( $d['framed'] ) {
		$all = array();
		foreach ( $d['framed'] as $by_size ) {
			$all = array_merge( $all, wp_list_pluck( $by_size, 'price' ) );
		}
		$from['framed'] = min( $all );
	}
	$d['from']     = $from;
	$cache[ $pid ] = $d;
	return $d;
}

/** ID gambar design rata (tanpa bingkai, tanpa bilik) dalam galeri produk; 0 jika tiada. */
function f11_flat_id( $p ) {
	foreach ( $p->get_gallery_image_ids() as $id ) {
		if ( false !== strpos( (string) get_post_meta( $id, '_wp_attached_file', true ), '-poster-design' ) ) {
			return (int) $id;
		}
	}
	return 0;
}

/** ID mockup bilik (fail "-poster-framed...") dalam galeri produk, ikut susunan; gambar utama tidak termasuk. */
function f11_room_ids( $p ) {
	$out = array();
	foreach ( $p->get_gallery_image_ids() as $id ) {
		if ( false !== strpos( (string) get_post_meta( $id, '_wp_attached_file', true ), '-poster-framed' ) ) {
			$out[] = (int) $id;
		}
	}
	return $out;
}

/**
 * Gambar kad grid (v0.11.76, pemilik 29 Dis 2026: "mockup betul yang cantik lawa dan gambar poster size besar"):
 * gambar utama produk = mockup dekat, poster besar memenuhi kad. Bila tetikus di atas kad (desktop sahaja; telefon tidak
 * memuatnya) muncul mockup terakhir = bilik pandangan jauh. Design rata kekal dalam galeri produk dan schema.
 * Fail petak dipakai (bukan potongan f11_card 580 px) supaya tajam pada tablet dan desktop 2x; CSS memotongnya ke 4:5, jadi
 * $sizes = lebar kad x 1.25. "auto," yang ditambah WordPress dibuang kerana ia mengira lebar kad, bukan lebar petak.
 */
function f11_card_media( $p, $sizes ) {
	$main = (int) $p->get_image_id();
	if ( ! $main ) {
		return $p->get_image( 'f11_card', array( 'class' => 'f11-card__img', 'loading' => 'lazy' ) );
	}
	// Audit Web 4 no. 13: kad baris pertama senarai dimuat terus (gambar terbesar skrin pertama); templat senarai menetapkan bilangannya.
	$eager = ! empty( $GLOBALS['f11_eager_cards'] ) ? (int) $GLOBALS['f11_eager_cards']-- : 0;
	$first = $eager > 0 && empty( $GLOBALS['f11_eager_done'] );
	if ( $first ) {
		$GLOBALS['f11_eager_done'] = true;
	}
	$out   = wp_get_attachment_image( $main, 'medium_large', false, array( 'class' => 'f11-card__img', 'loading' => $eager > 0 ? 'eager' : 'lazy', 'fetchpriority' => $first ? 'high' : 'auto', 'sizes' => $sizes ) );
	$rooms = f11_room_ids( $p );
	if ( $rooms ) {
		$out .= wp_get_attachment_image( end( $rooms ), 'medium_large', false, array( 'class' => 'f11-card__img f11-card__img--room', 'loading' => 'lazy', 'sizes' => $sizes, 'alt' => '', 'aria-hidden' => 'true' ) );
	}
	return str_replace( 'sizes="auto, ', 'sizes="', $out );
}

/**
 * v0.11.60 (pemilik 26 Dis 2026, 9:11 AM): butang unit in / cm juga untuk Digital file. Satu sumber untuk butang itu: pemilih saiz,
 * tajuk jadual "Which file prints which size" dan bahagian digital dialog Size guide (kotak "You get" Digital menyalinnya dalam product.js).
 * Semua butang [data-f11-u-set] pada halaman digerakkan oleh product.js; pilihan sama dengan poster cetak (sessionStorage f11unit).
 */
function f11_unit_pill() {
	return '<span class="f11-unit" role="group" aria-label="Size units" data-f11-unit>'
		. '<button type="button" class="f11-unit__b" data-f11-u-set="in" aria-label="in, inches" aria-pressed="true">in</button>'
		. '<button type="button" class="f11-unit__b" data-f11-u-set="cm" aria-label="cm, centimeters" aria-pressed="false">cm</button></span>';
}

/**
 * Dua tulisan untuk satu tempat: inci (ditunjuk) dan cm (disorok sehingga butang cm diketik; product.js menukar [data-f11-u]).
 * $box = kedua-duanya dalam satu petak selebar tulisan terpanjang (.f11-uw), supaya ayat patah baris di tempat yang sama dalam
 * dua-dua unit: dipakai bila ayat itu berada DI ATAS butang unit, supaya butang tidak beranjak bila diketik.
 */
function f11_u2( $in, $cm, $box = false ) {
	$h = '<span data-f11-u="in">' . esc_html( $in ) . '</span><span data-f11-u="cm" hidden>' . esc_html( $cm ) . '</span>';
	return $box ? '<span class="f11-uw">' . $h . '</span>' : $h;
}

/**
 * Senarai saiz inci fail digital ("4×6, 8×12 and 24×36 in") dalam cm bulat. Pembundaran sama dengan butang saiz poster cetak
 * (f11_size_cm_round: 18×24 in = 46×61). Saiz yang memang metrik (50×70 cm) dan saiz A kekal; nota dalam kurungan dibuang.
 * $unit = tambah " cm" di hujung (jadual dialog Size guide tidak perlu: kepala lajurnya sudah menyebut unit).
 */
function f11_dsize_cm( $t, $unit = true ) {
	$t = trim( preg_replace( '/\s*\([^)]*\)/u', '', $t ) );
	if ( false === strpos( $t, '×' ) ) {
		return $t;
	}
	$and = false !== strpos( $t, ' and ' );
	$out = array();
	foreach ( preg_split( '/\s*,\s*(?:and\s+)?|\s+and\s+/u', $t, -1, PREG_SPLIT_NO_EMPTY ) as $p ) {
		if ( preg_match( '/^(\d+(?:\.\d+)?)×(\d+(?:\.\d+)?)(\s*cm)?/u', trim( $p ), $m ) ) {
			$out[] = empty( $m[3] ) ? round( $m[1] * 2.54 ) . '×' . round( $m[2] * 2.54 ) : $m[1] . '×' . $m[2];
		}
	}
	$last = array_pop( $out );
	return ( $out ? implode( ', ', $out ) . ( $and ? ' and ' : ', ' ) : '' ) . $last . ( $unit ? ' cm' : '' );
}

/** Unit di hujung senarai saiz melekat pada saiz terakhir (ruang tak pecah), supaya "in" atau "cm" tidak tinggal seorang di baris baharu. */
function f11_nbu( $t ) {
	return preg_replace( '/ (in|cm)$/u', "\xC2\xA0$1", $t );
}

/** Julat saiz fail digital dalam dua unit, untuk ayat "26 sizes, from ...". Sama dengan DSZ dalam product.js. */
function f11_dsize_range( $box = false ) {
	return f11_u2( 'from 4×5 to 24×36 in', 'from ' . f11_dsize_cm( '4×5', false ) . ' to ' . f11_dsize_cm( '24×36' ), $box );
}

/**
 * Size guide dalam dialog (v0.11.29, keputusan pemilik 23 Dis 2026): belum pilih = poster + digital, sudah pilih = format itu sahaja
 * (CSS ikut data-f11-fmt pada .f11-pdp). Tanpa JS pautan membuka halaman /size-guide/.
 */
function f11_size_guide_dialog( $product, $d ) {
	$out = '<dialog class="f11-sg" data-f11-sgd aria-labelledby="f11-sg-t"><div class="f11-sg__h"><h2 id="f11-sg-t">Size guide</h2><button type="button" class="f11-sg__x" data-f11-sgx>Close</button></div><div class="f11-sg__s">';
	if ( ! empty( $d['unframed'] ) && ! empty( $d['digital'] ) ) {
		$out .= '<p class="f11-sg__both">You can buy this design as a <strong>printed poster</strong> or a <strong>digital file</strong>. Sizes for both are below.</p>';
	}
	if ( ! empty( $d['unframed'] ) ) {
		$img  = f11_attachment_by_file( $product->get_slug() . '-poster-sizes' );
		$out .= '<section class="f11-sg__p"><h3>Printed poster, ' . count( $d['unframed'] ) . ' sizes</h3><p>We print the size you choose. The frame is not included. Buying a frame outside the US? Go by the centimeters: 24×36 in is sold as 61×91 cm.</p>';
		$out .= $img ? wp_get_attachment_image( $img, 'full', false, array( 'class' => 'f11-sg__img', 'loading' => 'lazy', 'decoding' => 'async', 'sizes' => '(min-width: 600px) 560px, 100vw' ) ) : '';
		$out .= '<table><thead><tr><th scope="col">Inches</th><th scope="col">Centimeters</th><th scope="col">Price</th></tr></thead><tbody>';
		foreach ( f11_sizes() as $k => $z ) {
			if ( isset( $d['unframed'][ $k ] ) ) {
				$out .= '<tr data-size="' . esc_attr( $k ) . '"><th scope="row">' . esc_html( $z['label'] ) . '</th><td>' . esc_html( f11_size_cm( $z ) ) . '</td><td>' . esc_html( f11_money( $d['unframed'][ $k ]['price'] ) ) . '</td></tr>';
			}
		}
		$out .= '</tbody></table></section>';
	}
	if ( ! empty( $d['digital'] ) ) {
		// 26 saiz = 7 nisbah fail; mesti sama dengan pakej digital sebenar.
		$rows = array(
			'2:3'         => '4×6, 8×12, 12×18, 16×24, 20×30, 24×36',
			'3:4'         => '6×8, 9×12, 12×16, 18×24',
			'4:5'         => '4×5, 8×10, 16×20, 24×30',
			'5:7'         => '5×7, 10×14, 20×28, 50×70 cm',
			'11:14'       => '11×14, 22×28',
			'US Letter'   => '8.5×11',
			'A sizes'     => 'A5, A4, A3, A2, A1',
		);
		// v0.11.60: butang unit di sebelah tajuk; jadual ikut unit yang dipilih (saiz metrik 50×70 dan saiz A kekal).
		$out .= '<section class="f11-sg__d"><div class="f11-hu"><h3>Digital file, 26 sizes</h3>' . f11_unit_pill() . '</div><p>All sizes are included for ' . esc_html( f11_money( $d['digital']['price'] ) ) . '. Pick the file that matches your frame and print it yourself.</p>';
		$out .= '<table><thead><tr><th scope="col">File</th><th scope="col">' . f11_u2( 'Prints these sizes (inches)', 'Prints these sizes (centimeters)' ) . '</th></tr></thead><tbody>';
		foreach ( $rows as $k => $t ) {
			$out .= '<tr><th scope="row">' . esc_html( $k ) . '</th><td>' . f11_u2( $t, f11_dsize_cm( $t, false ) ) . '</td></tr>';
		}
		$out .= '</tbody></table></section>';
	}
	return $out . '</div></dialog>';
}

/** Nota ilustrasi bawah galeri (peraturan 11 Dis). v0.11.12: ayat ikut format; mod Digital tidak sebut bingkai/warna cetak.
 *  v0.11.74 (pemilik "3 ya" 28 Dis): bilik dalam gambar dijana komputer, jadi mockup tidak dipanggil "photos". */
function f11_photo_note() {
	$sg = ' See exact sizes in the <a class="f11-link" data-f11-sg href="' . esc_url( home_url( '/size-guide/' ) ) . '">size guide</a>.';
	return '<span class="f11-note--pr">Room scenes are computer-generated to show the design on a wall. The frame is not included and print colors can vary slightly.' . $sg . '</span>'
		. '<span class="f11-note--dg">Room scenes are computer-generated to show the design on a wall. You get the files only: no print, paper or frame.' . $sg . '</span>';
}

/** Kad produk untuk grid. $add = true: papar butang tambah cetakan 11x14 tanpa bingkai. */
function f11_card( $p, $add = false ) {
	$img  = f11_card_media( $p, '(min-width: 1024px) 363px, 58vw' );
	$url  = get_permalink( $p->get_id() );
	$name = esc_html( $p->get_name() );
	$d    = $p->is_type( 'variable' ) ? f11_product_data( $p ) : null;
	// v0.11.30: dalam senarai Digital downloads, harga digital dahulu dan halaman produk dibuka dengan Digital file dipilih.
	$dgl  = ! $add && $d && ! empty( $d['digital'] ) && ! is_product() && isset( $_GET['show'] ) && 'digital' === $_GET['show']; // phpcs:ignore
	if ( $dgl ) {
		$url .= '#digital';
	}
	$out  = '<div class="f11-card"><a class="f11-card__a" href="' . esc_url( $url ) . '"><span class="f11-card__frame">' . $img . '</span><span class="f11-card__t">' . $name . '</span>';
	if ( $add && $d && isset( $d['unframed']['11x14'] ) ) {
		$v    = $d['unframed']['11x14'];
		$out .= '<span class="f11-card__s f11-card__s--pr">Printed poster 11×14, ' . esc_html( f11_money( $v['price'] ) ) . '</span>';
		// v0.11.12: pembeli yang memilih Digital ditawar fail digital, bukan poster cetak (Audit Web 3).
		$dg   = ! empty( $d['digital'] ) ? $d['digital'] : null;
		$out .= $dg ? '<span class="f11-card__s f11-card__s--dg">Digital file, ' . esc_html( f11_money( $dg['price'] ) ) . '</span>' : '';
		$out .= '</a><button type="button" class="f11-btn f11-btn--ghost f11-btn--sm f11-card__add--pr" data-f11-add="' . (int) $v['id'] . '" aria-label="Add to cart: ' . esc_attr( $p->get_name() ) . ', printed poster 11×14">Add to cart</button>';
		$out .= $dg ? '<button type="button" class="f11-btn f11-btn--ghost f11-btn--sm f11-card__add--dg" data-f11-add="' . (int) $dg['id'] . '" aria-label="Add to cart: ' . esc_attr( $p->get_name() ) . ', digital file">Add to cart</button>' : '';
	} else {
		$min   = $d && $d['from'] ? min( $d['from'] ) : (float) $p->get_price();
		$kinds = array();
		if ( $d ) {
			foreach ( array( 'digital' => 'Digital file', 'unframed' => 'printed poster', 'framed' => 'framed' ) as $k => $t ) {
				if ( ! empty( $d[ $k ] ) ) {
					$kinds[] = $t;
				}
			}
		}
		$line = '';
		if ( $kinds ) {
			$last = array_pop( $kinds );
			$line = $kinds ? implode( ', ', $kinds ) . ' or ' . $last : $last;
		}
		// v0.11.12: harga cetak dahulu (pembeli Pinterest mahu poster); dahulu "From $9.90" = harga digital sahaja.
		if ( $dgl ) {
			$out .= '<span class="f11-card__p">Digital file ' . esc_html( f11_money( $d['digital']['price'] ) ) . '</span>';
			$out .= ! empty( $d['from']['unframed'] ) ? '<span class="f11-card__s">Printed poster from ' . esc_html( f11_money( $d['from']['unframed'] ) ) . '</span>' : '';
		} elseif ( $d && ! empty( $d['from']['unframed'] ) ) {
			$out .= '<span class="f11-card__p">Print from ' . esc_html( f11_money( $d['from']['unframed'] ) ) . '</span>';
			$out .= ! empty( $d['digital'] ) ? '<span class="f11-card__s">Digital file ' . esc_html( f11_money( $d['digital']['price'] ) ) . '</span>' : '';
		} else {
			$out .= '<span class="f11-card__p">From ' . esc_html( f11_money( $min ) ) . '</span>';
			$out .= $line ? '<span class="f11-card__s">' . esc_html( ucfirst( $line ) ) . '</span>' : '';
		}
		$out .= '</a>';
	}
	return $out . '</div>';
}

function f11_chip( $name, $value, $a, $b = '', $attr = '' ) {
	return sprintf(
		'<label class="f11-chip"><input type="radio" name="%s" value="%s"%s><span class="f11-chip__a">%s</span>%s</label>',
		esc_attr( $name ),
		esc_attr( $value ),
		$attr,
		$a,
		'' !== $b ? '<span class="f11-chip__b">' . $b . '</span>' : ''
	);
}

function f11_tb_row( $icon, $title, $desc, $show, $attr = '' ) {
	return '<div class="f11-tb__r" data-f11-show="' . esc_attr( $show ) . '"' . $attr . '>' . f11_icon( $icon, 20 ) . '<div><div class="f11-tb__t">' . esc_html( $title ) . '</div><div class="f11-tb__d">' . esc_html( $desc ) . '</div></div></div>';
}

/** Huraian unik + ayat penuh pada poster (Audit Web 3 no. 6). Kosong jika produk belum diberi huraian. */
function f11_product_about( $product ) {
	$desc  = trim( wp_strip_all_tags( (string) strtok( (string) $product->get_description(), "\n" ) ) ); // perenggan pertama = huraian
	$words = trim( (string) get_post_meta( $product->get_id(), '_f11_words', true ) );
	if ( '' === $desc && '' === $words ) {
		return '';
	}
	$out = '<section class="f11-about" aria-labelledby="f11-about-h"><h2 class="f11-about__h" id="f11-about-h">About this design</h2>';
	if ( '' !== $desc ) {
		$out .= '<p>' . esc_html( $desc ) . '</p>';
	}
	if ( '' !== $words ) {
		$out .= '<p class="f11-about__w"><span class="f11-about__k">The poster reads</span> “' . esc_html( $words ) . '”</p>';
	}
	return $out . '</section>';
}

/**
 * v0.11.75 (pemilik "2. ya" 28 Dis 2026): teks khusus setiap produk, dua bahagian [tajuk, perenggan] dalam meta _f11_tentang (JSON).
 * Sumber: produk/teks.json, dihantar dan disemak oleh produk/teks.py. Meta, bukan huraian Woo, supaya carian kedai tidak
 * memadankan perkataan dalam teks ini. Teks tidak menyebut cetakan atau fail, jadi ia betul bagi kedua-dua format.
 */
function f11_product_more( $product ) {
	$b = json_decode( (string) get_post_meta( $product->get_id(), '_f11_tentang', true ), true );
	if ( ! is_array( $b ) ) {
		return '';
	}
	$out = '';
	foreach ( $b as $x ) {
		if ( is_array( $x ) && 2 === count( $x ) && is_string( $x[0] ) && is_string( $x[1] ) ) {
			$out .= '<div><h2 class="f11-more__h">' . esc_html( $x[0] ) . '</h2><p>' . esc_html( $x[1] ) . '</p></div>';
		}
	}
	return '' === $out ? '' : '<section class="f11-con f11-more">' . $out . '</section>';
}

/**
 * v0.11.45: berat kertas (g/m²) ikut saiz, HANYA angka yang disahkan sumber rasmi pembekal (keputusan pemilik 24 Dis 2026: "make sure semua data accurate").
 * Sumber: katalog Printify, blueprint 282 "Matte Vertical Posters", dibaca 24 Dis 2026: Printify Choice = 189 g/m². 24×36 dicetak Printify Choice.
 * 8×10 hingga 18×24 dicetak Today's Graphics, yang beratnya TIDAK dinyatakan Printify: jangan isi sehingga disahkan. Saiz tanpa angka = baris berat tidak dipapar.
 */
function f11_paper_gsm() {
	return apply_filters( 'f11_paper_gsm', array( '24x36' => 189 ) );
}

/**
 * v0.11.45: isi "Paper and print" sebagai senarai boleh imbas + dua lukisan (bukan foto), ganti satu perenggan.
 * Setiap baris bersumber: katalog Printify bp282 (kertas, dakwat, kemasan matte, dalam rumah, saiz lari 1/16 in), bantuan Printify "How are the products packaged?" (tiub),
 * produk Printify kedai (fail cetak skala 1 di tengah = cetak penuh hingga tepi). Baris berat + lukisan banding berat dipapar product.js hanya bila saiz terpilih ada angka sah.
 */
function f11_paper_html() {
	$ic  = '<svg viewBox="0 0 64 64" width="56" height="56" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">';
	$row = function ( $k, $v, $attr = '' ) {
		return '<div class="f11-pk__r"' . $attr . '><dt>' . $k . '</dt><dd>' . $v . '</dd></div>';
	};
	return '<div class="f11-pk" data-f11-paper data-f11-gsm="' . esc_attr( wp_json_encode( f11_paper_gsm() ) ) . '">'
		. '<dl class="f11-pk__l">'
		. $row( 'Paper', '<strong>Matte</strong>, museum-grade archival paper' )
		. $row( 'Weight', '<strong><span data-f11-gsm-v></span> gsm</strong>, about <span data-f11-gsm-x></span> times the weight of office paper', ' data-f11-gsm-row hidden' )
		. $row( 'Finish', '<strong>No shine.</strong> Matte paper does not reflect light' )
		. $row( 'Ink', 'Archival pigment inks' )
		. $row( 'Edges', 'Printed <strong>edge to edge</strong>. No white border is added' )
		. $row( 'Size', 'Can vary by up to <strong>1/16 in</strong>' )
		. $row( 'Made', 'Printed to order. US orders are printed <strong>in the USA</strong>' )
		. '</dl>'
		. '<div data-f11-gsm-row hidden><h3 class="f11-pk__h">How heavy is the paper?</h3>'
		. '<figure class="f11-pk__f"><div class="f11-pk__w"><span>Office paper, 75 gsm</span><i style="height:4px"></i></div>'
		. '<div class="f11-pk__w f11-pk__w--us"><span>Your poster, <span data-f11-gsm-v></span> gsm</span><i data-f11-gsm-bar></i></div>'
		. '<div class="f11-pk__w"><span>Postcard, about 300 gsm</span><i style="height:16px"></i></div>'
		. '<figcaption>Drawing to compare paper weight. Not a photo.</figcaption></figure></div>'
		. '<h3 class="f11-pk__h">How it arrives</h3>'
		. '<figure class="f11-pk__f"><ol class="f11-pk__s">'
		. '<li>' . $ic . '<path d="M14 42 44 12a6 6 0 0 1 8.5 8.5L22.5 50.5"/><circle cx="18.2" cy="46.2" r="6"/><path d="M40 16l8.500 8.500"/></svg><span>Arrives <strong>rolled in a tube</strong></span></li>'
		. '<li>' . $ic . '<path d="M6 50h52"/><rect x="14" y="36" width="36" height="8" rx="1"/><rect x="18" y="27" width="30" height="8" rx="1"/><path d="M22 40h8M24 31h8"/></svg><span>Rest it under <strong>a few books for a day</strong></span></li>'
		. '<li>' . $ic . '<rect x="16" y="8" width="32" height="46" rx="1"/><rect x="21" y="13" width="22" height="36"/><path d="M26 24h12M26 30h12M26 36h8"/></svg><span>Frame it. <strong>Frame not included</strong></span></li>'
		. '</ol><figcaption>Drawing, not a photo.</figcaption></figure>'
		. '<p>For indoor use. Colors can look slightly different on a screen and on paper.</p>'
		. '</div>';
}

/**
 * v0.11.46: "Shipping and delivery" sebagai jadual kadar + senarai, ganti satu perenggan panjang. Semua angka daripada f11_ship_zones()
 * dan tetapan f11_eta_days (sumber tunggal yang sama dengan troli dan checkout), jadi jadual tidak boleh lari daripada caj sebenar.
 * $landing = belum pilih format: tambah baris bahawa fail digital tidak dihantar.
 */
function f11_ship_html( $framed = false, $landing = false ) {
	$sm   = array_keys( f11_sizes() );
	$big  = end( $sm );
	$rows = array(
		array( 'us', 'United States', '' ),
		array( 'eu', 'EU, UK and Norway', 'VAT included' ),
		array( 'intl', 'Other countries', '' ),
	);
	$out  = '<div class="f11-pk">';
	if ( $landing ) {
		$out .= '<p><strong>Digital file:</strong> nothing is shipped. You download it right after payment.</p><p><strong>Printed poster:</strong></p>';
	}
	$out .= '<table class="f11-pk__t"><caption class="f11-sr">Shipping cost for one printed poster, by destination</caption><thead><tr><th scope="col">Ship to</th><th scope="col">' . esc_html( f11_sizes()[ $sm[0] ]['label'] . ' to ' . f11_sizes()[ $sm[ count( $sm ) - 2 ] ]['label'] ) . '</th><th scope="col">' . esc_html( f11_sizes()[ $big ]['label'] ) . '</th><th scope="col">Each extra print</th></tr></thead><tbody>';
	foreach ( $rows as $r ) {
		$t     = f11_ship_table( $r[0] );
		$small = $t['unframed'];
		unset( $small[ $big ] );
		$ex    = array_merge( array( (float) $t['extra'] ), array_map( 'floatval', array_values( $t['extra_by'] ) ) );
		$out  .= '<tr><th scope="row">' . esc_html( $r[1] ) . ( $r[2] ? '<small>' . esc_html( $r[2] ) . '</small>' : '' ) . '</th>'
			. '<td>' . esc_html( ( min( $small ) < max( $small ) ? 'from ' : '' ) . f11_money( min( $small ) ) ) . '</td>'
			. '<td>' . esc_html( f11_money( $t['unframed'][ $big ] ) ) . '</td>'
			. '<td>' . esc_html( ( min( $ex ) < max( $ex ) ? 'from ' : '' ) . f11_money( min( $ex ) ) ) . '</td></tr>';
	}
	$out .= '</tbody></table>';
	$row  = function ( $k, $v ) {
		return '<div class="f11-pk__r"><dt>' . $k . '</dt><dd>' . $v . '</dd></div>';
	};
	$eta  = get_option( 'f11_eta_days' );
	$out .= '<dl class="f11-pk__l f11-pk__l--w">'
		. ( ! empty( $eta['unframed'] ) ? $row( 'In the US', 'Usually <strong>' . esc_html( f11_eta_days_text( 'unframed' ) ) . '</strong>, printing included' ) : '' )
		. $row( 'Elsewhere', 'Usually <strong>' . esc_html( f11_eta_weeks_text( 'intl' ) ) . '</strong>' )
		. $row( 'Taxes', 'EU, UK and Norway: <strong>VAT is included</strong> in the shipping price. Other countries may charge <strong>import duties or taxes</strong> on delivery' )
		. $row( 'Currency', 'All prices are in <strong>US dollars</strong>' )
		. $row( 'Your total', 'Your cart shows the <strong>exact shipping cost</strong> before you pay' )
		. '</dl>';
	if ( $framed ) {
		$out .= '<p>' . esc_html( sprintf( 'Framed prints ship from %s in the US.', f11_money( min( f11_ship_table()['framed'] ) ) ) ) . '</p>';
	}
	return $out . '</div>';
}

/**
 * v0.11.46: "What you get" bagi Digital file sebagai senarai + jadual fail, ganti satu perenggan. Jadual daripada f11_digital_files()
 * (sumber tunggal yang sama dengan halaman "How to print a download"); bilangan fail dan saiz DIKIRA daripada senarai itu.
 */
function f11_digital_get_html() {
	$files = f11_digital_files();
	$n     = 0;
	foreach ( $files as $f ) {
		$n += count( preg_split( '/,| and /', preg_replace( '/\s*\([^)]*\)/', '', $f[2] ), -1, PREG_SPLIT_NO_EMPTY ) );
	}
	$row = function ( $k, $v ) {
		return '<div class="f11-pk__r"><dt>' . $k . '</dt><dd>' . $v . '</dd></div>';
	};
	$out = '<div class="f11-pk"><dl class="f11-pk__l f11-pk__l--w">'
		. $row( 'Files', '<strong>' . count( $files ) . ' print-ready JPG files</strong> at 300 DPI' )
		. $row( 'Color', 'The <strong>color shown</strong> on this page' )
		. $row( 'Sizes', 'Prints <strong>' . $n . ' sizes</strong>, ' . f11_dsize_range( true ) ) // v0.11.60: ikut butang unit di bawah
		. $row( 'Guide', '<strong>Two-page PDF</strong> shows which file fits your frame' )
		. $row( 'Not included', 'Nothing is shipped: <strong>no paper, print or frame</strong>' )
		. '</dl><div class="f11-hu f11-hu--pk"><h3 class="f11-pk__h">Which file prints which size</h3>' . f11_unit_pill() . '</div>'
		. '<table class="f11-pk__t f11-pk__t--f"><caption class="f11-sr">The ' . count( $files ) . ' file shapes in every digital download and the sizes each one prints</caption><thead><tr><th scope="col">File</th><th scope="col">Prints at</th></tr></thead><tbody>';
	foreach ( $files as $f ) {
		$out .= '<tr><th scope="row">' . esc_html( $f[0] ) . '</th><td>' . f11_u2( f11_nbu( $f[2] ), f11_nbu( f11_dsize_cm( $f[2] ) ) ) . '</td></tr>';
	}
	return $out . '</tbody></table></div>';
}

/**
 * v0.11.47: "Returns and replacements" sebagai senarai, ganti satu perenggan. ISI POLISI TIDAK BERUBAH: janji 30 hari (keputusan pemilik 22 Dis 2026, v0.11.24):
 * rosak / salah cetak = cetak semula percuma dengan gambar; tidak puas hati dalam 30 hari dari penghantaran = cetak semula sekali (saiz / design lain) atau bayar balik;
 * tidak perlu pulangkan; fail digital tidak dibayar balik. Jika polisi berubah, ubah juga halaman Returns dan f11_google_return_policy (inc/google.php).
 * $landing = belum pilih format: tambah baris fail digital.
 */
function f11_returns_html( $landing = false ) {
	$row = function ( $k, $v ) {
		return '<div class="f11-pk__r"><dt>' . $k . '</dt><dd>' . $v . '</dd></div>';
	};
	return '<div class="f11-pk"><dl class="f11-pk__l f11-pk__l--w">'
		. $row( 'Promise', '<strong>30 days</strong> on every printed poster' )
		. $row( 'Damaged', 'Arrived damaged or misprinted? Email us a photo and <strong>we print it again for free</strong>' )
		. $row( 'Not happy', 'Tell us within 30 days of delivery. We <strong>reprint it once</strong> in another size or design, <strong>or refund</strong> the poster' )
		. $row( 'Send back', 'You <strong>don’t need</strong> to send it back' )
		. ( f11_hak_url() ? $row( 'EU and UK', 'You also have <strong>14 days to withdraw</strong> after delivery. See <a class="f11-link" href="' . esc_url( f11_page_link( 'returns-and-replacements' ) ) . '#withdraw">Returns and replacements</a>' ) : '' )
		. ( $landing ? $row( 'Digital file', 'Digital files <strong>can’t be refunded</strong>' ) : '' )
		. '</dl></div>';
}

/**
 * v0.11.48: empat bahagian Digital sebagai senarai, ganti perenggan. ISI TIDAK BERUBAH, susunan sahaja (keputusan penyelaras 24 Dis 2026, sambungan gaya v0.11.46-47).
 * $rows = senarai array( label, isi HTML ).
 */
function f11_pk_rows( $rows, $before = '', $x = false ) {
	$h = '';
	foreach ( $rows as $r ) {
		$h .= '<div class="f11-pk__r"><dt>' . $r[0] . '</dt><dd>' . $r[1] . '</dd></div>';
	}
	// $before = ayat pendek di atas senarai; $x = label lebih lebar (cth. "Printed poster" tidak patah baris).
	return array( 'html' => '<div class="f11-pk">' . ( $before ? '<p>' . $before . '</p>' : '' ) . '<dl class="f11-pk__l f11-pk__l--w' . ( $x ? ' f11-pk__l--x' : '' ) . '">' . $h . '</dl></div>' );
}

/**
 * v0.11.49: dua perenggan terakhir (belum pilih format) sebagai senarai. ISI TIDAK BERUBAH, susunan sahaja (pemilik 24 Dis 2026 10:26 AM "ya").
 */
function f11_landing_lists() {
	return array(
		'get'   => f11_pk_rows( array(
			array( 'Digital file', '<strong>7 print-ready JPG files</strong> that you print yourself, for 26 sizes' ),
			array( 'Printed poster', '<strong>One matte poster</strong>, printed to order and shipped rolled in a protective tube' ),
		), 'Choose above.', true ),
		'print' => f11_pk_rows( array(
			array( 'Files', '<strong>7 print-ready JPG files</strong>, in the color shown' ),
			array( 'Sizes', '<strong>26 sizes</strong>, ' . f11_dsize_range() ),
			array( 'Guide', 'A <strong>printing guide</strong> shows which file fits your frame' ),
			array( 'Where', 'Print <strong>at home</strong>, at a <strong>local print shop</strong> or with an <strong>online print service</strong>' ),
			array( 'Use', 'For <strong>personal use</strong>' ),
		) ),
	);
}

function f11_digital_lists() {
	return array(
		'print'    => f11_pk_rows( array(
			array( 'File', 'Pick the file that <strong>matches your frame size</strong>' ),
			array( 'Where', 'Print <strong>at home</strong>, at a <strong>local print shop</strong> or with an <strong>online print service</strong>' ),
			array( 'Paper', 'Use <strong>matte or heavyweight</strong> paper' ),
			array( 'Color', 'Colors can look slightly different on a screen and on paper' ),
		) ),
		'download' => f11_pk_rows( array(
			array( 'Download', '<strong>Instant download</strong> right after payment' ),
			array( 'Your link', 'On the <strong>confirmation page</strong> and <strong>in your email</strong>' ),
			array( 'Shipping', '<strong>Nothing is shipped</strong>, so there is no shipping cost' ),
		) ),
		'refund'   => f11_pk_rows( array(
			array( 'Refunds', 'Digital files <strong>can’t be refunded</strong>' ),
			array( 'File help', 'File damaged or won’t open? Email us and <strong>we fix it or send it again</strong>' ),
		) ),
		'use'      => f11_pk_rows( array(
			array( 'Allowed', 'Print the design <strong>as often as you like</strong> for your own home, office or classroom, or as a gift' ),
			array( 'Not allowed', 'You can’t <strong>share or resell the files</strong>, or <strong>sell prints</strong> of the design' ),
		) ),
	);
}

/**
 * Maklumat produk ikut format. Setiap item: array( tajuk, isi, keadaan ); isi = teks biasa, atau array( 'html' => ... ) untuk isi HTML tema sendiri (v0.11.45), keadaan = landing | digital | unframed | framed
 * (sama dengan data-f11-show kotak jaminan). Bila pembeli pilih Digital, item cetakan disorok, bukan ditambah.
 */
function f11_accordion_items( $d = array() ) {
	$framed = ! empty( $d['framed'] );
	$print  = 'unframed framed';
	$dl     = f11_digital_lists();
	$ll     = f11_landing_lists();
	$paper  = array( 'html' => f11_paper_html() ); // v0.11.45: senarai + lukisan, ganti perenggan
	return apply_filters(
		'f11_accordion_items',
		array(
			// Belum pilih format: terangkan kedua-dua pilihan.
			array( 'What you get', $ll['get'], 'landing' ),
			array( 'Paper and print', $paper, 'landing' ),
			array( 'Shipping and delivery', array( 'html' => f11_ship_html( $framed, true ) ), 'landing' ),
			array( 'Returns and replacements', array( 'html' => f11_returns_html( true ) ), 'landing' ),
			array( 'How to print a digital file', $ll['print'], 'landing' ),
			// Cetakan.
			array( 'What you get', 'One matte poster in the size you choose, printed to order and shipped rolled in a protective tube.' . ( $framed ? ' The frame is included only with Framed print.' : '' ), $print ),
			array( 'Paper and print', $paper, $print ),
			array( 'Shipping and delivery', array( 'html' => f11_ship_html( $framed ) ), $print ),
			array( 'Returns and replacements', array( 'html' => f11_returns_html() ), $print ),
			// Muat turun digital: tiada apa-apa dihantar.
			array( 'What you get', array( 'html' => f11_digital_get_html() ), 'digital' ),
			array( 'How to print your files', $dl['print'], 'digital' ),
			array( 'Download and delivery', $dl['download'], 'digital' ),
			array( 'Refunds and file help', $dl['refund'], 'digital' ),
			array( 'Personal use', $dl['use'], 'digital' ),
		),
		$d
	);
}

/** Kotak beli: tajuk, harga, cip format, saiz, warna bingkai, butang, kotak jaminan. */
function f11_buybox( $product, $d ) {
	$sizes = f11_sizes();
	$kind  = get_post_meta( $product->get_id(), '_f11_kind', true );
	$kind  = $kind ? $kind : 'Typography poster';
	$from  = $d['from'] ? min( $d['from'] ) : 0;
	$fl    = array(
		'digital'  => array( 'Digital file', 'Digital file', isset( $d['from']['digital'] ) ? f11_money( $d['from']['digital'] ) : '' ),
		'unframed' => array( 'Printed poster', 'Printed poster', isset( $d['from']['unframed'] ) ? 'from ' . f11_money( $d['from']['unframed'] ) : '' ),
		'framed'   => array( 'Framed print', 'Framed', isset( $d['from']['framed'] ) ? 'from ' . f11_money( $d['from']['framed'] ) : '' ),
	);
	$ship  = f11_ship_table();
	?>
	<form class="f11-buy" method="post" action="<?php echo esc_url( get_permalink( $product->get_id() ) ); ?>" data-f11-buy novalidate>
		<h1 class="f11-buy__h"><?php echo esc_html( $product->get_name() ); ?></h1>
		<p class="f11-buy__kind"><?php echo esc_html( $kind ); ?></p>
		<div class="f11-price"><?php $f11_two = isset( $d['from']['digital'], $d['from']['unframed'] ); // v0.11.27: dua harga dinamakan, supaya "From $9.90" tidak dibaca sebagai harga poster berbingkai dalam gambar ?><span class="f11-price__v" data-f11-price><?php echo esc_html( $f11_two ? 'Digital ' . f11_money( $d['from']['digital'] ) : 'From ' . f11_money( $from ) ); ?></span> <span class="f11-price__s" data-f11-sub><?php echo esc_html( $f11_two ? 'Printed poster from ' . f11_money( $d['from']['unframed'] ) : 'Choose below' ); ?></span></div>

		<div class="f11-fs" role="radiogroup" aria-labelledby="f11-l-format" data-f11-format>
			<div class="f11-lab" id="f11-l-format">Choose what you want</div>
			<div class="f11-chips f11-chips--fmt">
			<?php
			foreach ( $fl as $k => $t ) {
				if ( empty( $d[ $k ] ) ) {
					continue;
				}
				echo f11_chip( 'f11_format', $k, '<span class="f11-d">' . esc_html( $t[0] ) . '</span><span class="f11-m">' . esc_html( $t[1] ) . '</span>', esc_html( $t[2] ) ); // phpcs:ignore
			}
			?>
			</div>
		</div>
		<div class="f11-get" data-f11-note hidden></div>

		<?php if ( ! empty( $d['framed'] ) ) : ?>
		<div class="f11-fs" role="radiogroup" aria-labelledby="f11-l-frame" data-f11-frame hidden>
			<div class="f11-lab" id="f11-l-frame">Frame color</div>
			<div class="f11-chips f11-chips--sw">
			<?php
			$first = true;
			foreach ( array( 'black' => array( 'Black', '#1B1B1B' ), 'white' => array( 'White', '#FFFFFF' ) ) as $k => $t ) {
				if ( empty( $d['framed'][ $k ] ) ) {
					continue;
				}
				echo f11_chip( 'f11_frame', $k, '<span class="f11-sw" style="border-color:' . esc_attr( $t[1] ) . '"></span>' . esc_html( $t[0] ), '', $first ? ' checked' : '' ); // phpcs:ignore
				$first = false;
			}
			?>
			</div>
		</div>
		<?php endif; ?>

		<?php
		// v0.11.58 (pemilik 26 Dis 2026): saiz lalai INCI untuk semua pelawat; butang in / cm menukar unit pada butang saiz,
		// kotak "You get", baris harga dan bar beli (product.js). Menggantikan baris cm automatik ikut negara (v0.11.56).
		?>
		<div class="f11-fs" role="radiogroup" aria-label="Size, in inches" data-f11-size hidden>
			<div class="f11-lab f11-lab--row f11-lab--size"><span class="f11-lab__g"><span id="f11-l-size">Size</span><?php echo f11_unit_pill(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></span><a class="f11-link f11-link--sm" data-f11-sg href="<?php echo esc_url( home_url( '/size-guide/' ) ); ?>">Size guide</a></div>
			<div class="f11-chips f11-chips--size">
			<?php
			foreach ( $sizes as $k => $z ) {
				$p = isset( $d['unframed'][ $k ] ) ? f11_money( $d['unframed'][ $k ]['price'] ) : '';
				// v0.11.58: setiap butang membawa dua tulisan (inci, dan cm tersorok); product.js menunjukkan satu sahaja ikut butang unit.
				echo f11_chip( 'f11_size', $k, '<span data-f11-u="in">' . esc_html( $z['label'] ) . '</span><span data-f11-u="cm" hidden>' . esc_html( f11_size_cm_round( $z ) ) . '</span>', '<span data-f11-sp="' . esc_attr( $k ) . '">' . esc_html( $p ) . '</span>' ); // v0.11.33: tiada saiz dipilih awal; pembeli pilih sendiri (pemilik 23 Dis 2026). phpcs:ignore
			}
			?>
			</div>
			<p class="f11-hint" data-f11-hint></p>
			<?php
			// Pratonton saiz hidup (keputusan pemilik 14 Dis 2026): carta skala sofa diisi design sebenar setiap saiz,
			// saiz dipilih diserlahkan, kapsyen inci + cm, pautan zum ke imej semua saiz (dari 5 fail cetak Printify).
			// v0.11.83 (pemilik 31 Dis 2026): apabila satu saiz dipilih, carta diganti poster saiz itu sahaja (inc/saiz.php). Produk tanpa
			// 5 gambar kecil lama (semua produk sejak 28 Dis) mengisi carta dengan gambar yang sama; dimuat hanya selepas "Printed poster" dipilih.
			$f11_sv = f11_size_views( $product );
			$f11_si = $f11_sv ? wp_list_pluck( $f11_sv, 'url' ) : f11_size_images( $product );
			$f11_sz = f11_attachment_by_file( $product->get_slug() . '-poster-sizes' );
			if ( $f11_si ) :
				?>
			<div class="f11-sizeprev" data-f11-sizeprev>
				<?php
				$f11_sc = f11_sizechart( 400, '', true, true, $f11_si );
				echo $f11_sv ? str_replace( ' href="', ' data-href="', $f11_sc ) . f11_size_view_html() : $f11_sc; // phpcs:ignore
				?>
				<p class="f11-sizeprev__cap"><strong data-f11-sizecap>All five sizes, shown to scale</strong><?php if ( $f11_sv ) : ?><button type="button" class="f11-link f11-link--sm f11-sv__all" data-f11-sv-all hidden>Compare all five sizes</button><?php endif; ?><?php if ( $f11_sz ) : ?><span data-f11-sv-z> · <a class="f11-link f11-link--sm" href="<?php echo esc_url( wp_get_original_image_url( $f11_sz ) ); ?>" data-f11-zoom>See all five sizes with this design</a></span><?php endif; ?></p>
				<?php if ( $f11_sv ) : ?>
				<p class="f11-sizeprev__why" data-f11-sv-why hidden>Drawn from our print file for this size. The design is the same in every size. Only the blank space around it changes.</p>
				<?php endif; ?>
			</div>
			<?php endif; ?>
		</div>

		<input type="hidden" name="f11_add" value="<?php echo (int) $product->get_id(); ?>">
		<div class="f11-buy__cta">
			<p class="f11-buy__sum f11-buy__sum--t" data-f11-sum hidden><span class="f11-buy__sum-l" data-f11-sum-l>Total with shipping</span> <strong></strong> <span class="f11-buy__sum-a" data-f11-sum-a></span> <span class="f11-buy__sum-d" data-f11-sum-d hidden></span> <span class="f11-buy__sum-x" data-f11-sum-x>Outside the US? Your cart shows the shipping for your country.</span></p>
			<button type="submit" class="f11-btn f11-btn--buy f11-btn--full is-wait" data-f11-submit aria-describedby="f11-buy-msg"><span data-f11-submit-t>Choose a format</span></button>
			<p class="f11-buy__msg" id="f11-buy-msg" role="status" aria-live="polite" data-f11-msg></p>
			<p class="f11-buy__pr" data-f11-show="unframed" hidden><?php echo f11_icon( 'shield', 18 ); // phpcs:ignore ?><span><strong>30-day promise.</strong> Damaged, or not happy with it? We reprint it or refund it.</span></p>
		</div>
		<a class="f11-btn f11-btn--ghost f11-btn--full f11-buy__pin" href="<?php echo esc_url( f11_pin_url( $product ) ); ?>" target="_blank" rel="noopener"><?php echo f11_icon( 'save', 18, '1.8' ); // phpcs:ignore ?>Save to Pinterest</a>

		<div class="f11-tb">
			<?php
			// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
			$ship_i = f11_ship_table( 'intl' );
			echo f11_tb_row( 'truck', 'Printed poster: ships to most countries', sprintf( 'US shipping from %1$s, EU and UK from %3$s, other countries from %2$s. Prices in US dollars.', f11_money( min( $ship['unframed'] ) ), f11_money( min( $ship_i['unframed'] ) ), f11_money( min( f11_ship_table( 'eu' )['unframed'] ) ) ), 'landing', ' data-f11-landship' );
			echo f11_tb_row( 'download', 'Digital file: instant download', 'Nothing is shipped. You print it yourself.', 'landing' );
			echo f11_tb_row( 'download', 'Download right after payment', 'The link is on the confirmation page and in your email.', 'digital' );
			echo f11_tb_row( 'mail', 'Trouble with a file?', 'Email us and we send the link again.', 'digital' );
			echo f11_tb_row( 'truck', 'Printed to order', '', 'unframed framed', ' data-f11-shiprow hidden' );
			echo f11_tb_row( 'shield', '30-day promise on every printed poster', 'Damaged, or not happy with it? We reprint it or refund it.', 'landing framed' );
			echo '<div class="f11-tb__r" data-f11-show="landing digital unframed framed">' . f11_icon( 'pencil', 20 ) . '<div><div class="f11-tb__t">Independent studio, run by Azim</div><div class="f11-tb__d"><a class="f11-link" href="' . esc_url( home_url( '/about/' ) ) . '">About the studio</a></div></div></div>';
			echo f11_tb_row( 'lock', 'Secure checkout', f11_pay_line(), 'landing digital unframed framed' );
			// v0.11.71 (pemilik 28 Dis 2026): pesanan custom dan bulk melalui borang Contact.
			echo '<div class="f11-tb__r" data-f11-show="landing digital unframed framed">' . f11_icon( 'mail', 20 ) . '<div><div class="f11-tb__t">Need a custom order? <a class="f11-link" href="' . esc_url( f11_contact_url( 'custom' ) ) . '">Contact us</a></div><div class="f11-tb__t f11-tb__t--2">Ordering for a team? <a class="f11-link" href="' . esc_url( f11_contact_url( 'bulk' ) ) . '">Bulk order</a></div></div></div>';
			// phpcs:enable
			?>
		</div>
	</form>
	<?php
}

/**
 * v0.11.40: apa yang disimpan pembeli ke Pinterest. Gambar = imej pin 2:3 produk (meta `f11_pin_image`, ID lampiran);
 * jika belum ada, gambar utama produk. Huraian = ayat pertama produk + format yang dijual (tanpa bingkai).
 */
function f11_pin_data( $product ) {
	$aid = (int) $product->get_meta( 'f11_pin_image' );
	$img = $aid ? wp_get_attachment_image_url( $aid, 'full' ) : false;
	if ( ! $img ) {
		$img = wp_get_attachment_image_url( $product->get_image_id(), 'full' );
	}
	$ayat = trim( preg_replace( '/\s+/', ' ', wp_strip_all_tags( $product->get_short_description() ) ) );
	$ayat = preg_match( '/^.+?[.!?](?=\s|$)/u', $ayat, $m ) ? $m[0] . ' ' : '';
	return array(
		'url'         => get_permalink( $product->get_id() ),
		'media'       => (string) $img,
		'description' => html_entity_decode( $product->get_name(), ENT_QUOTES, 'UTF-8' ) . ' poster. ' . $ayat . 'Printed poster or digital download, frame not included.',
	);
}

function f11_pin_url( $product ) {
	return add_query_arg( array_map( 'rawurlencode', f11_pin_data( $product ) ), 'https://www.pinterest.com/pin/create/button/' );
}

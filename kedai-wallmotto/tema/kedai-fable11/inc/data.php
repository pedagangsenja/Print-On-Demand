<?php
/**
 * Data tetap: ikon, saiz, jadual kos pos, teks.
 */
defined( 'ABSPATH' ) || exit;

function f11_icon( $n, $s = 22, $w = '1.6' ) {
	static $p = array(
		'menu'     => '<path d="M3 6h18M3 12h18M3 18h18"/>',
		'search'   => '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
		'bag'      => '<path d="M6 8h12l1 12H5L6 8z"/><path d="M9 8a3 3 0 0 1 6 0"/>',
		'save'     => '<path d="M6 3h12v18l-6-4-6 4V3z"/>',
		'shield'   => '<path d="M12 3L4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3z"/><path d="M9 12l2 2 4-4"/>',
		'lock'     => '<rect x="5" y="11" width="14" height="9" rx="1.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
		'truck'    => '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/>',
		'plus'     => '<path d="M12 5v14M5 12h14"/>',
		'minus'    => '<path d="M5 12h14"/>',
		'mail'     => '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
		'chev'     => '<path d="m9 6 6 6-6 6"/>',
		'chevd'    => '<path d="m6 9 6 6 6-6"/>',
		'check'    => '<path d="m5 12 5 5 9-11"/>',
		'filter'   => '<path d="M4 7h9M19 7h1M4 17h3M13 17h7"/><circle cx="16" cy="7" r="2.5"/><circle cx="10" cy="17" r="2.5"/>',
		'download' => '<path d="M12 4v11"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>',
		'x'        => '<path d="M6 6l12 12M18 6L6 18"/>',
		'pencil'   => '<path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="m13.5 6.5 4 4"/>',
		'frame'    => '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M8 7h8v10H8z"/>',
		'file'     => '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/>',
		'printer'  => '<path d="M7 8V3h10v5"/><rect x="4" y="8" width="16" height="9" rx="1.5"/><path d="M7 14h10v7H7z"/>',
		'ruler'    => '<rect x="3" y="8" width="18" height="8" rx="1.5"/><path d="M7 8v3M11 8v4M15 8v3M19 8v0"/>',
		'help'     => '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.3a2.5 2.5 0 1 1 3.6 2.3c-.8.5-1.2 1-1.2 1.9"/><path d="M12 17v.01"/>',
		'clock'    => '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
		'pin'      => '<path d="M12 21s7-6.1 7-11a7 7 0 0 0-14 0c0 4.9 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
	);
	return sprintf( '<svg class="f11-ic" width="%1$d" height="%1$d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%2$s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%3$s</svg>', $s, $w, isset( $p[ $n ] ) ? $p[ $n ] : '' );
}

function f11_money( $n ) {
	return '$' . number_format( (float) $n, 2 );
}

/** Lima saiz jualan (inci) dan ayat panduan ringkas. */
function f11_sizes() {
	return array(
		'8x10'  => array( 'w' => 8, 'h' => 10, 'label' => '8×10', 'hint' => '8×10 fits a desk or a small shelf.' ),
		'11x14' => array( 'w' => 11, 'h' => 14, 'label' => '11×14', 'hint' => '11×14 suits a desk, a shelf or a narrow wall.' ),
		'16x20' => array( 'w' => 16, 'h' => 20, 'label' => '16×20', 'hint' => '16×20 works above a desk or a console table.' ),
		'18x24' => array( 'w' => 18, 'h' => 24, 'label' => '18×24', 'hint' => '18×24 fills the wall above a desk or a small sofa.' ),
		'24x36' => array( 'w' => 24, 'h' => 36, 'label' => '24×36', 'hint' => '24×36 is a statement piece above a sofa or a bed.' ),
	);
}

/**
 * Jadual kos pos (USD) ikut zon. Satu sumber sahaja: dipakai oleh kaedah penghantaran, halaman produk, troli dan halaman maklumat.
 * 'us'   = ke AS. Sumber: stor dashboard data/kos/harga, status "Belum semak".
 * 'intl' = semua negara lain (pos seluruh dunia, keputusan pemilik 13 Dis 2026). Sumber: API Printify 13 Dis 2026,
 *          blueprint 282, pembekal Printify Choice, profil REST_OF_THE_WORLD: item pertama 12.19 (24x36: 13.19),
 *          item tambahan 2.99 (24x36: 4.99). Kanada (12.09) disatukan ke kadar ini. Bingkai tidak dijual ke luar AS.
 * 'eu'   = EU, UK dan Norway (v0.11.17, keputusan pemilik 21 Dis 2026: kos pos dinaikkan untuk tampung VAT). Printify mengenakan
 *          VAT negara pembeli kepada kedai atas (kos cetak + pos): diuji 21 Dis 2026 melalui API pesanan (DE 19%, GB 20%, FR 20%,
 *          IE 23%, NO 25%, HU 27%; CH, AU, CA, NZ tiada cukai). Kadar = kadar 'intl' + 21% x (kos cetak Printify Choice + pos),
 *          dibundar; kos cetak 21 Dis: 8x10 8.25, 11x14 5.92, 16x20 10.77, 18x24 10.62, 24x36 15.79. Satu kadar untuk empat saiz kecil.
 * 'extra' = kadar setiap cetakan tambahan; 'extra_by' = kadar tambahan khas ikut saiz (jika ada).
 */
function f11_ship_zones() {
	return apply_filters(
		'f11_ship_zones',
		array(
			'us'   => array(
				'unframed' => array( '8x10' => 7.39, '11x14' => 7.39, '16x20' => 7.39, '18x24' => 7.39, '24x36' => 11.29 ),
				'framed'   => array( '8x10' => 12.49, '11x14' => 12.49, '16x20' => 17.49, '18x24' => 20.99, '24x36' => 20.99 ),
				'extra'    => 1.99,
				'extra_by' => array(),
			),
			'intl' => array(
				'unframed' => array( '8x10' => 12.19, '11x14' => 12.19, '16x20' => 12.19, '18x24' => 12.19, '24x36' => 13.19 ),
				'framed'   => array(),
				'extra'    => 2.99,
				'extra_by' => array( '24x36' => 4.99 ),
			),
			'eu'   => array(
				'unframed' => array( '8x10' => 16.99, '11x14' => 16.99, '16x20' => 16.99, '18x24' => 16.99, '24x36' => 19.29 ),
				'framed'   => array(),
				'extra'    => 5.89,
				'extra_by' => array( '24x36' => 9.39 ),
			),
		)
	);
}

/**
 * Ayat tempat cetak ikut zon (Audit Web 3 no. 5). AS: pembekal AS, jadi "in the USA" benar.
 * Luar AS: Printify Choice boleh mencetak di rantau pembeli, jadi tiada dakwaan negara.
 */
function f11_print_origin( $zone = 'us' ) {
	return 'us' === $zone ? 'Printed to order in the USA.' : 'Printed to order by our print partner.';
}

/** Zon kos pos bagi satu kod negara: 'us' untuk AS (atau kosong), 'intl' untuk negara lain. */
function f11_ship_zone( $country ) {
	$country = strtoupper( (string) $country );
	return ( '' === $country || 'US' === $country ) ? 'us' : 'intl';
}

/** Negara yang VAT-nya dikenakan Printify kepada kedai (EU 27 + UK + Norway). Kos pos ke sini sudah termasuk VAT. */
function f11_vat_countries() {
	return apply_filters( 'f11_vat_countries', array( 'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR', 'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK', 'SI', 'ES', 'SE', 'GB', 'NO' ) );
}

/**
 * Zon KADAR bagi satu kod negara: 'us', 'eu' (kos pos termasuk VAT) atau 'intl'.
 * f11_ship_zone() kekal dua zon ('us' / 'intl') untuk ayat tempoh hantar dan tempat cetak.
 */
function f11_rate_zone( $country ) {
	$country = strtoupper( (string) $country );
	if ( in_array( $country, f11_vat_countries(), true ) ) {
		return 'eu';
	}
	return f11_ship_zone( $country );
}

function f11_ship_table( $zone = 'us' ) {
	$z = f11_ship_zones();
	return apply_filters( 'f11_ship_table', isset( $z[ $zone ] ) ? $z[ $zone ] : $z['us'], $zone );
}

/** Kadar cetakan tambahan bagi satu saiz dalam satu jadual zon. */
function f11_ship_extra( $t, $size ) {
	return isset( $t['extra_by'][ $size ] ) ? (float) $t['extra_by'][ $size ] : (float) $t['extra'];
}

/** Negara yang tidak dilayan (pembekal cetak tidak menghantar ke sana). Sumber: Printify Help, senarai separa, sahkan sebelum lancar. */
function f11_no_ship_countries() {
	return array( 'CU', 'IR', 'KP', 'RU', 'UA' );
}

/** Pautan bahagian kedai: label => URL. Tema diambil daripada kategori produk yang ada isinya (paling banyak empat). */
function f11_shop_links() {
	$shop = function_exists( 'wc_get_page_permalink' ) ? wc_get_page_permalink( 'shop' ) : home_url( '/' );
	$out  = array(
		'New'       => add_query_arg( 'orderby', 'date', $shop ),
		'Our picks' => add_query_arg( 'show', 'picks', $shop ),
	);
	if ( function_exists( 'f11_theme_terms' ) ) {
		foreach ( array_slice( f11_theme_terms(), 0, 4 ) as $t ) {
			$l = get_term_link( $t );
			if ( ! is_wp_error( $l ) ) {
				$out[ $t->name ] = $l;
			}
		}
	}
	$out['Digital downloads'] = add_query_arg( 'show', 'digital', $shop );
	return $out;
}

/** Lajur kaki laman: label => URL. Pautan "Cookie settings" ada di bar bawah kaki laman (inc/chrome.php). */
function f11_footer_cols() {
	return apply_filters(
		'f11_footer_cols',
		array(
			'Shop'   => f11_shop_links(),
			'Orders' => array(
				'Track your order'          => f11_page_link( 'track-order' ),
				'Shipping and delivery'     => f11_page_link( 'shipping-and-delivery' ),
				'Returns and replacements'  => f11_page_link( 'returns-and-replacements' ),
				'Change or cancel an order' => f11_page_link( 'faq' ) . '#change',
				'Size guide'                => f11_page_link( 'size-guide' ),
			),
			'Help'   => array(
				'FAQ'                     => f11_page_link( 'faq' ),
				'How to print a download' => f11_page_link( 'how-to-print' ),
				'Paper and print'         => f11_page_link( 'faq' ) . '#paper',
				'Bulk orders'             => f11_contact_url( 'bulk' ), // v0.11.71
				'Custom orders'           => f11_contact_url( 'custom' ),
				'Contact us'              => f11_page_link( 'contact' ),
			),
			'About'  => array(
				'Our studio'           => f11_page_link( 'about' ),
				'Personal use license' => f11_page_link( 'license' ),
				'Privacy'              => f11_page_link( 'privacy' ),
				'Terms'                => f11_page_link( 'terms' ),
				'Accessibility'        => f11_page_link( 'accessibility' ),
			),
		)
	);
}

function f11_brand_email() {
	return apply_filters( 'f11_brand_email', 'hello@wallmotto.com' );
}

/**
 * Cara bayar yang BENAR-BENAR diterima kedai: semuanya melalui PayPal (keputusan pemilik 13 Dis 2026).
 * Checkout menawarkan "Debit & Credit Cards" (butang kad PayPal) dan PayPal, jadi logo Visa dan Mastercard dipaparkan
 * supaya pembeli tanpa akaun PayPal tahu mereka boleh bayar (Audit Web 4, 22 Dis 2026). Apple Pay hanya ditambah bila sudah disambung dan diuji.
 */
function f11_pay_methods() {
	return apply_filters( 'f11_pay_methods', array( 'visa' => 'Visa', 'mastercard' => 'Mastercard', 'paypal' => 'PayPal' ) );
}
function f11_pay_line() {
	return 'Pay by debit or credit card, or with PayPal.';
}

/** Empat baris jaminan (laman utama, senarai, troli). */
function f11_trust_rows( $digital = false ) {
	if ( $digital ) { // v0.11.42: senarai Digital downloads tidak menyebut cetakan atau pos
		return array(
			array( 'download', 'Download right after payment', 'The link is on the confirmation page and in your email.' ),
			array( 'mail', 'Trouble with a file?', 'Email us and we send the link again.' ),
			array( 'lock', 'Secure checkout', f11_pay_line() ),
		);
	}
	return array(
		array( 'truck', 'Printed to order', 'US orders are printed in the USA. Shipped rolled in a protective tube.' ),
		array( 'shield', '30-day promise on every print', 'Damaged, or not happy with it? We reprint it or refund it.' ),
		array( 'lock', 'Secure checkout', f11_pay_line() ),
		array( 'mail', 'Need help?', 'Write to us with the contact form. We aim to reply within 24 hours.' ),
	);
}

/** Bilangan reka bentuk minimum sebelum kiraan dipapar di senarai kedai. */
function f11_count_min() {
	return (int) apply_filters( 'f11_count_min', 48 );
}

/** ID lampiran media ikut nama fail (tanpa sambungan), cth. hope-is-a-small-light-poster-framed-5. 0 jika tiada. */
function f11_attachment_by_file( $stem ) {
	$q = get_posts( array( 'post_type' => 'attachment', 'post_status' => 'inherit', 'posts_per_page' => 1, 'fields' => 'ids', 'meta_query' => array( array( 'key' => '_wp_attached_file', 'value' => '/' . $stem . '.', 'compare' => 'LIKE' ) ) ) );
	return $q ? (int) $q[0] : 0;
}

/** Ukuran saiz dalam sentimeter, satu titik perpuluhan (sama dengan jadual size guide). */
function f11_size_cm( $z ) {
	return number_format( $z['w'] * 2.54, 1 ) . ' × ' . number_format( $z['h'] * 2.54, 1 );
}

/** v0.11.56: ukuran sentimeter dibundar ("46×61") untuk butang saiz pelawat luar AS; ukuran tepat kekal f11_size_cm(). */
function f11_size_cm_round( $z ) {
	return round( $z['w'] * 2.54 ) . '×' . round( $z['h'] * 2.54 );
}

/**
 * v0.11.56: nama bingkai metrik yang SAMA saiz dengan saiz inci, jika ada. Hanya 24×36 in (60.96 × 91.44 cm): dijual sebagai
 * "61×91 cm" di luar AS (IKEA, JYSK; disemak 26 Dis 2026). Saiz lain tiada padanan metrik tepat (40×50 cm lebih kecil daripada 16×20 in).
 */
function f11_size_frame_cm( $key ) {
	$m = apply_filters( 'f11_size_frame_cm', array( '24x36' => '61×91' ) );
	return isset( $m[ $key ] ) ? $m[ $key ] : '';
}

/**
 * Thumbnail design produk bagi setiap saiz jualan: <slug>-poster-size-<saiz>.webp (dari 5 fail cetak Printify,
 * didaftar oleh semak_gambar.py daftar-saiz-5). Pulangan: saiz => URL fail asal; kosong jika tidak lengkap 5.
 */
function f11_size_images( $product ) {
	static $cache = array();
	$pid = $product->get_id();
	if ( isset( $cache[ $pid ] ) ) {
		return $cache[ $pid ];
	}
	$slug = $product->get_slug();
	$out  = array();
	$ids  = get_posts( array( 'post_type' => 'attachment', 'post_status' => 'inherit', 'posts_per_page' => 10, 'fields' => 'ids', 'meta_query' => array( array( 'key' => '_wp_attached_file', 'value' => '/' . $slug . '-poster-size-', 'compare' => 'LIKE' ) ) ) );
	foreach ( $ids as $id ) {
		if ( preg_match( '/-poster-size-(\d+x\d+)(?:-\d+)?\.webp$/', (string) get_post_meta( $id, '_wp_attached_file', true ), $m ) ) { // WordPress boleh tambah -1 pada nama fail
			$out[ $m[1] ] = wp_get_original_image_url( $id );
		}
	}
	$cache[ $pid ] = count( $out ) === count( f11_sizes() ) ? $out : array();
	return $cache[ $pid ];
}

/**
 * Carta lima saiz ikut skala sebenar, dengan sofa 7 kaki sebagai rujukan.
 * $imgs (saiz => URL): setiap kotak diisi design sebenar saiz itu (pratonton saiz hidup, keputusan pemilik 14 Dis 2026);
 * kotak saiz yang dipilih diserlahkan oleh product.js melalui kelas is-on pada [data-size].
 */
function f11_sizechart( $w_px, $on = '', $sofa = true, $labels = true, $imgs = array() ) {
	$sizes = f11_sizes();
	$gap   = 5.0;
	$sum   = 0;
	foreach ( $sizes as $z ) {
		$sum += $z['w'];
	}
	$s    = $w_px / ( $sum + $gap * 4 );
	$top  = $labels ? 20 : 1;
	$base = $top + 36 * $s;
	$out  = '';
	$x    = 0.0;
	foreach ( $sizes as $k => $z ) {
		$pw  = $z['w'] * $s;
		$ph  = $z['h'] * $s;
		$sel = $k === $on ? ' is-on' : '';
		if ( ! empty( $imgs[ $k ] ) ) { // design sebenar saiz ini (nisbah fail = nisbah kotak, jadi tiada regangan)
			$out .= sprintf( '<image class="f11-sc__i%s" data-size="%s" href="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="xMidYMid slice"/>', $sel, esc_attr( $k ), esc_url( $imgs[ $k ] ), $x + 0.6, $base - $ph, $pw - 1.2, $ph );
		}
		$out .= sprintf( '<rect class="f11-sc__r%s" data-size="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>', $sel, esc_attr( $k ), $x + 0.6, $base - $ph, $pw - 1.2, $ph );
		// 'ends' = label saiz terkecil + terbesar sahaja (carta kecil: label kotak kecil bertindih/terpotong).
		$first = $k === array_key_first( $sizes );
		$last  = $k === array_key_last( $sizes );
		if ( true === $labels || ( 'ends' === $labels && ( $first || $last ) ) ) {
			$tx = $x + $pw / 2;
			$an = 'middle';
			if ( $first && $tx < 18 ) {
				$tx = 0.6;
				$an = 'start';
			}
			$out .= sprintf( '<text class="f11-sc__t%s" data-size="%s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>', $sel, esc_attr( $k ), $tx, 'ends' === $labels ? $top - 6 : $base - $ph - 6, $an, esc_html( $z['label'] ) ); // 'ends': kedua-dua label sebaris di atas, supaya label kotak kecil tidak bertindih kotak sebelah
		}
		$x += $pw + $gap * $s;
	}
	$h = $base + 1;
	if ( $sofa ) {
		$sw   = 84 * $s;
		$sh   = 34 * $s;
		$sx   = ( $w_px - $sw ) / 2;
		$sy   = $base + 8 * $s;
		$out .= sprintf( '<rect class="f11-sc__s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7"/>', $sx + 8, $sy, $sw - 16, $sh * 0.6 );
		$out .= sprintf( '<rect class="f11-sc__s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7"/>', $sx, $sy + $sh * 0.4, $sw, $sh * 0.48 );
		$out .= sprintf( '<rect class="f11-sc__l" x="%.1f" y="%.1f" width="6" height="%.1f"/><rect class="f11-sc__l" x="%.1f" y="%.1f" width="6" height="%.1f"/>', $sx + 10, $sy + $sh * 0.88, $sh * 0.12, $sx + $sw - 16, $sy + $sh * 0.88, $sh * 0.12 );
		$out .= sprintf( '<text class="f11-sc__st" x="%.1f" y="%.1f" text-anchor="middle">7 ft sofa</text>', $w_px / 2, $sy + $sh * 0.7 );
		$out .= sprintf( '<line class="f11-sc__f" x1="0" y1="%.1f" x2="%d" y2="%.1f"/>', $sy + $sh, $w_px, $sy + $sh );
		$h    = $sy + $sh + 2;
	}
	$aria = $labels ? ' role="img" aria-label="All five poster sizes drawn to scale' . ( $imgs ? ', each showing this design' : '' ) . ( $sofa ? ' above a 7 foot sofa' : '' ) . '"' : ' aria-hidden="true"';
	return sprintf( '<svg class="f11-sc%s" viewBox="0 0 %d %d" width="%d" height="%d"%s>%s</svg>', $imgs ? ' f11-sc--img' : '', $w_px, round( $h ), $w_px, round( $h ), $aria, $out );
}

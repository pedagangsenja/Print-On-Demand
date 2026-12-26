<?php
/**
 * Selepas bayar: halaman "Order received", halaman "Your downloads", tarikh sampai, nombor jejak.
 * Halaman muat turun dibuka daripada pautan dalam emel dengan kunci pesanan, tanpa akaun dan tanpa kata laluan.
 */
defined( 'ABSPATH' ) || exit;

/** Pautan halaman maklumat ikut slug; '#' jika halaman belum dicipta. */
function f11_page_link( $slug ) {
	$p = get_page_by_path( $slug );
	return $p ? get_permalink( $p ) : '#';
}

/**
 * Cuti pos AS (USPS, 11 hari) tahun ini dan dua tahun berikutnya: array( 'Y-m-d' ). Cuti hari Ahad diganti Isnin. v0.11.51 (Audit Web 5 no. 7).
 * Dikira, bukan senarai tetap, jadi tidak perlu dikemas kini setiap tahun. product.js membaca senarai yang sama (D.hol).
 */
function f11_holidays() {
	static $out = null;
	if ( null === $out ) {
		$out = array();
		$y0  = (int) gmdate( 'Y' );
		for ( $y = $y0; $y <= $y0 + 2; $y++ ) {
			foreach ( array( '01-01', '06-19', '07-04', '11-11', '12-25' ) as $d ) {
				$t     = strtotime( "$y-$d 12:00:00 UTC" );
				$out[] = gmdate( 'Y-m-d', 0 === (int) gmdate( 'w', $t ) ? $t + DAY_IN_SECONDS : $t );
			}
			foreach ( array( 'third monday of january', 'third monday of february', 'last monday of may', 'first monday of september', 'second monday of october', 'fourth thursday of november' ) as $d ) {
				$out[] = gmdate( 'Y-m-d', strtotime( "$d $y 12:00:00 UTC" ) );
			}
		}
		sort( $out );
	}
	return $out;
}

/** Tambah n hari bekerja (Isnin hingga Jumaat, tolak cuti pos AS) pada satu cap masa. Sama dengan kiraan dalam product.js. */
function f11_add_bdays( $ts, $n ) {
	$hol = f11_holidays();
	while ( $n > 0 ) {
		$ts += DAY_IN_SECONDS;
		$dow = (int) gmdate( 'w', $ts );
		if ( 0 !== $dow && 6 !== $dow && ! in_array( gmdate( 'Y-m-d', $ts ), $hol, true ) ) {
			--$n;
		}
	}
	return $ts;
}

/** Julat tarikh sampai, cth. "Dec 16–22" atau "Dec 30–Jan 5". Kosong jika tetapan f11_eta_days tiada. */
function f11_eta_text( $from_ts, $kind = 'unframed' ) {
	$eta = get_option( 'f11_eta_days' );
	if ( empty( $eta[ $kind ] ) ) {
		return '';
	}
	$a = f11_add_bdays( $from_ts, (int) $eta[ $kind ][0] );
	$b = f11_add_bdays( $from_ts, (int) $eta[ $kind ][1] );
	return gmdate( 'M j', $a ) . '–' . ( gmdate( 'n', $a ) === gmdate( 'n', $b ) ? gmdate( 'j', $b ) : gmdate( 'M j', $b ) );
}

/** Jenis anggaran tarikh sampai bagi satu pesanan: 'intl' jika alamat pos di luar AS, jika tidak 'unframed'. */
function f11_order_eta_kind( $order ) {
	$cc = $order && is_callable( array( $order, 'get_shipping_country' ) ) ? (string) $order->get_shipping_country() : '';
	return 'intl' === f11_ship_zone( $cc ) ? 'intl' : 'unframed';
}

/** "2 to 8 weeks" daripada tetapan f11_eta_days (hari bekerja dibundar kepada minggu). Nilai CONTOH sehingga disahkan. */
function f11_eta_weeks_text( $kind = 'intl' ) {
	$eta = get_option( 'f11_eta_days' );
	if ( empty( $eta[ $kind ] ) ) {
		return 'a few weeks';
	}
	return max( 1, (int) floor( $eta[ $kind ][0] / 5 ) ) . ' to ' . (int) ceil( $eta[ $kind ][1] / 5 ) . ' weeks';
}

/** Label variasi untuk pembeli: "Digital download, 26 sizes" atau "Unframed print, 11×14 in". */
function f11_item_variant( $item ) {
	$f = (string) $item->get_meta( 'pa_format' );
	$s = (string) $item->get_meta( 'pa_size' );
	if ( 'digital-download' === $f ) {
		return 'Digital file, 26 sizes';
	}
	$ft = $f ? get_term_by( 'slug', $f, 'pa_format' ) : null;
	$st = $s ? get_term_by( 'slug', $s, 'pa_size' ) : null;
	return trim( ( $ft ? $ft->name : 'Print' ) . ( $st ? ', ' . $st->name : '' ) );
}

/** Nama design (produk induk), tanpa nama variasi. */
function f11_item_title( $item ) {
	$pid = (int) $item->get_product_id();
	return $pid ? get_the_title( $pid ) : $item->get_name();
}

function f11_item_thumb( $item, $w = 56 ) {
	$p = $item->get_product();
	if ( ! $p ) {
		return '';
	}
	return $p->get_image( 'f11_card', array( 'class' => 'f11-oi__img', 'loading' => 'lazy', 'sizes' => $w . 'px', 'alt' => '' ) );
}

/** Pecahkan item pesanan: cetakan (perlu dipos) dan digital. */
function f11_order_parts( $order ) {
	$out = array( 'prints' => array(), 'digital' => array() );
	foreach ( $order->get_items() as $item ) {
		$p = $item->get_product();
		if ( $p && $p->is_downloadable() ) {
			$out['digital'][] = $item;
		} else {
			$out['prints'][] = $item;
		}
	}
	return $out;
}

/**
 * Fail muat turun ikut design. Kosong sehingga WooCommerce memberi akses (selepas bayaran diterima).
 * Setiap fail: name, url. ZIP diasingkan supaya boleh dipapar sebagai satu butang.
 */
function f11_order_downloads( $order ) {
	$out = array();
	foreach ( $order->get_items() as $item ) {
		$files = $item->get_item_downloads();
		if ( ! $files ) {
			continue;
		}
		$row = array( 'title' => f11_item_title( $item ), 'thumb' => f11_item_thumb( $item, 48 ), 'files' => array(), 'zip' => '', 'guide' => '' );
		foreach ( $files as $f ) {
			if ( preg_match( '/\.zip(\?|$)/i', (string) $f['file'] ) ) {
				$row['zip'] = $f['download_url'];
			} elseif ( preg_match( '/\.pdf(\?|$)/i', (string) $f['file'] ) ) {
				$row['guide'] = $f['download_url'];
			} else {
				$row['files'][] = array( 'name' => $f['name'], 'url' => $f['download_url'] );
			}
		}
		$out[] = $row;
	}
	return $out;
}

/** Kumpulkan "Light, 8×10 ..." + "Dark, 8×10 ..." menjadi satu baris: array( label => array( 'Light' => url, 'Dark' => url ) ). Kosong jika nama bukan corak itu (fail satu warna sejak v0.11.52 dipapar sebagai senarai biasa). */
function f11_download_pairs( $files ) {
	$out = array();
	foreach ( $files as $f ) {
		if ( ! preg_match( '/^(Light|Dark), (.+)$/u', $f['name'], $m ) ) {
			return array();
		}
		$label = preg_replace( '/ (in|cm)\b(?! )/u', "\u{00a0}$1", str_replace( ' in and ', "\u{00a0}in and ", $m[2] ) );
		$out[ $label ][ $m[1] ] = $f['url'];
	}
	return $out;
}

function f11_downloads_url( $order ) {
	return add_query_arg( array( 'order' => $order->get_id(), 'key' => $order->get_order_key() ), f11_page_link( 'downloads' ) );
}

/** Blok muat turun (dikongsi oleh halaman "Order received" dan "Your downloads"). */
function f11_downloads_html( $order ) {
	$out = '';
	foreach ( f11_order_downloads( $order ) as $d ) {
		$out .= '<div class="f11-dl"><div class="f11-dl__p">' . $d['thumb'] . '<div><div class="f11-dl__t">' . esc_html( $d['title'] ) . '</div><div class="f11-dl__s">' . count( $d['files'] ) . ' JPG files, 300 DPI</div></div></div><ul class="f11-dl__list">';
		$pairs = f11_download_pairs( $d['files'] );
		foreach ( $pairs as $label => $urls ) {
			$out .= '<li class="f11-dl__r"><span class="f11-dl__n">' . esc_html( $label ) . '</span><span class="f11-dl__c">';
			foreach ( $urls as $col => $url ) {
				$out .= '<a class="f11-dl__b" href="' . esc_url( $url ) . '" aria-label="' . esc_attr( 'Download ' . strtolower( $col ) . ' file, ' . $label ) . '">' . f11_icon( 'download', 16, '1.8' ) . esc_html( $col ) . '</a>';
			}
			$out .= '</span></li>';
		}
		foreach ( $pairs ? array() : $d['files'] as $f ) {
			$out .= '<li><a class="f11-dl__f" href="' . esc_url( $f['url'] ) . '"><span class="f11-dl__n">' . esc_html( $f['name'] ) . '</span><span class="f11-dl__a">' . f11_icon( 'download', 18, '1.8' ) . '<span>Download</span></span></a></li>';
		}
		$out .= '</ul>';
		if ( $d['zip'] ) {
			$out .= '<a class="f11-btn f11-btn--ghost f11-btn--full f11-dl__zip" href="' . esc_url( $d['zip'] ) . '">Download all ' . count( $d['files'] ) . ' files (ZIP)</a>';
		}
		if ( $d['guide'] ) {
			$out .= '<p class="f11-dl__g"><a class="f11-link" href="' . esc_url( $d['guide'] ) . '">Printing guide (PDF)</a> shows which file fits your frame.</p>';
		}
		$out .= '</div>';
	}
	return $out;
}

/** Nombor jejak (diisi oleh sambungan pesanan Printify bila bungkusan dihantar). */
function f11_order_tracking( $order ) {
	$n = (string) $order->get_meta( '_f11_tracking_number' );
	if ( '' === $n ) {
		return null;
	}
	$one = array(
		'number'  => $n,
		'url'     => (string) $order->get_meta( '_f11_tracking_url' ),
		'carrier' => (string) $order->get_meta( '_f11_tracking_carrier' ),
	);
	// v0.11.51 (Audit Web 5 no. 4): pesanan dua kilang (24×36 + saiz lain) = lebih satu bungkusan; 'all' = semuanya.
	$all = json_decode( (string) $order->get_meta( '_f11_tracking_all' ), true );
	$all = is_array( $all ) ? array_values( array_filter( $all, static fn( $s ) => is_array( $s ) && ! empty( $s['number'] ) ) ) : array();
	$all = array_map( static fn( $s ) => array( 'number' => (string) $s['number'], 'url' => (string) ( $s['url'] ?? '' ), 'carrier' => (string) ( $s['carrier'] ?? '' ) ), $all );
	return $one + array( 'all' => $all ? $all : array( $one ) );
}

/** Baris "Shipped with ..." untuk halaman pesanan dan Track your order: satu baris bagi setiap bungkusan. */
function f11_tracking_rows( $track ) {
	$out = '';
	$n   = count( $track['all'] );
	foreach ( $track['all'] as $i => $s ) {
		$num  = $s['url'] ? '<a class="f11-link" href="' . esc_url( $s['url'] ) . '">' . esc_html( $s['number'] ) . '</a>' : esc_html( $s['number'] );
		$out .= '<div class="f11-tb__r">' . f11_icon( 'truck', 20 ) . '<div><div class="f11-tb__t">' . ( $n > 1 ? 'Parcel ' . ( $i + 1 ) . ' of ' . $n . ', shipped' : 'Shipped' ) . ( $s['carrier'] ? ' with ' . esc_html( $s['carrier'] ) : '' ) . '</div><div class="f11-tb__d">Tracking number ' . $num . '</div></div></div>';
	}
	return $out;
}

/** Pesanan AS yang mencampur 24×36 dengan saiz lain dicetak di dua tempat, jadi sampai dalam dua bungkusan (peta pembekal: f11_pfj_route). */
function f11_order_two_parcels( $order ) {
	if ( 'us' !== f11_ship_zone( $order->get_shipping_country() ) ) {
		return false;
	}
	$pp = array();
	foreach ( f11_order_parts( $order )['prints'] as $i ) {
		$route = f11_pfj_route()['us']['by_size'];
		$s     = (string) $i->get_meta( 'pa_size' );
		if ( isset( $route[ $s ] ) ) {
			$pp[ $route[ $s ] ] = 1;
		}
	}
	return count( $pp ) > 1;
}
const F11_TWO_PARCELS = 'Your 24×36 poster is made at a different print shop, so it ships in its own tube and may arrive on a different day.';

/** Baris ringkasan pesanan (item + jumlah), dikongsi oleh halaman "Order received". */
function f11_order_summary_html( $order ) {
	$out = '<ul class="f11-oi">';
	foreach ( $order->get_items() as $item ) {
		$out .= '<li class="f11-oi__r">' . f11_item_thumb( $item ) . '<div class="f11-oi__m"><div class="f11-oi__t">' . esc_html( f11_item_title( $item ) ) . '</div><div class="f11-oi__s">' . esc_html( f11_item_variant( $item ) ) . ( $item->get_quantity() > 1 ? ' × ' . (int) $item->get_quantity() : '' ) . '</div></div><div class="f11-oi__p">' . wp_kses_post( $order->get_formatted_line_subtotal( $item ) ) . '</div></li>';
	}
	$out .= '</ul><dl class="f11-ot">';
	$out .= '<div><dt>Subtotal</dt><dd>' . wp_kses_post( wc_price( $order->get_subtotal(), array( 'currency' => $order->get_currency() ) ) ) . '</dd></div>';
	if ( $order->needs_shipping_address() || (float) $order->get_shipping_total() > 0 ) {
		$out .= '<div><dt>Shipping</dt><dd>' . wp_kses_post( wc_price( $order->get_shipping_total(), array( 'currency' => $order->get_currency() ) ) ) . '</dd></div>';
	}
	if ( (float) $order->get_total_tax() > 0 ) {
		$out .= '<div><dt>Tax</dt><dd>' . wp_kses_post( wc_price( $order->get_total_tax(), array( 'currency' => $order->get_currency() ) ) ) . '</dd></div>';
	}
	$out .= '<div class="f11-ot__total"><dt>Total</dt><dd>' . wp_kses_post( wc_price( $order->get_total(), array( 'currency' => $order->get_currency() ) ) ) . '</dd></div></dl>';
	return $out;
}

// Halaman dengan kunci pesanan dalam URL: jangan dicache, jangan diindeks, jangan bocor melalui Referer.
add_action(
	'template_redirect',
	static function () {
		$pay = f11_is_pay_view();
		if ( $pay || ( function_exists( 'is_wc_endpoint_url' ) && is_wc_endpoint_url( 'order-received' ) ) || is_page( 'downloads' ) ) {
			nocache_headers();
			// LiteSpeed mengabaikan pengepala di atas: tanpa ini halaman "almost ready" terus dipapar selepas bayaran masuk (diuji 25 Dis).
			if ( ! defined( 'DONOTCACHEPAGE' ) ) {
				define( 'DONOTCACHEPAGE', true );
			}
			do_action( 'litespeed_control_set_nocache', 'halaman pesanan' );
			if ( ! $pay ) { // Halaman bayar: PayPal perlu tahu asal laman; dasar biasa (inc/kukuh.php) sudah menyembunyikan kunci daripada laman lain.
				header( 'Referrer-Policy: no-referrer' );
			}
			add_filter( 'wp_robots', 'wp_robots_no_robots' );
		}
	}
);

// Halaman "Order received" dilukis sepenuhnya oleh templat checkout/thankyou.php tema ini.
add_action(
	'init',
	static function () {
		remove_action( 'woocommerce_thankyou', 'woocommerce_order_details_table', 10 );
	}
);

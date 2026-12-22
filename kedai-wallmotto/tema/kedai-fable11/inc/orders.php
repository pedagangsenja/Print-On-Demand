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

/** Tambah n hari bekerja (Isnin hingga Jumaat) pada satu cap masa. Sama dengan kiraan dalam product.js. */
function f11_add_bdays( $ts, $n ) {
	while ( $n > 0 ) {
		$ts += DAY_IN_SECONDS;
		$dow = (int) gmdate( 'w', $ts );
		if ( 0 !== $dow && 6 !== $dow ) {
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

/** Label variasi untuk pembeli: "Digital download, 26 sizes, 2 colors" atau "Unframed print, 11×14 in". */
function f11_item_variant( $item ) {
	$f = (string) $item->get_meta( 'pa_format' );
	$s = (string) $item->get_meta( 'pa_size' );
	if ( 'digital-download' === $f ) {
		return 'Digital file, 26 sizes, light and dark';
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

/** Kumpulkan "Light, 8×10 ..." + "Dark, 8×10 ..." menjadi satu baris: array( label => array( 'Light' => url, 'Dark' => url ) ). Kosong jika nama bukan corak itu. */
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
	return array(
		'number'  => $n,
		'url'     => (string) $order->get_meta( '_f11_tracking_url' ),
		'carrier' => (string) $order->get_meta( '_f11_tracking_carrier' ),
	);
}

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
		if ( ( function_exists( 'is_wc_endpoint_url' ) && is_wc_endpoint_url( 'order-received' ) ) || is_page( 'downloads' ) ) {
			nocache_headers();
			header( 'Referrer-Policy: no-referrer' );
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

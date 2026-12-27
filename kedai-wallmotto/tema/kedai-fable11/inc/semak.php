<?php
/**
 * Semakan berkala laman (v0.11.57): sehari sekali, semua halaman dalam kaki laman dan borang Contact.
 * Emel dihantar kepada pemilik HANYA bila masalah yang sama masih ada pada semakan kedua, 10 minit kemudian.
 * v0.11.66 (U4): juga setiap halaman produk (gambar, harga, SKU Printify), kedai, troli, aliran beli sebenar melalui Store API
 * (tambah ke troli, alamat AS, kadar pos, jumlah, kaedah bayaran; TIADA pesanan dibuat) dan penjanaan satu fail digital sehari.
 * REST f11/v1/semak (pentadbir): GET = hasil terakhir; POST = semak sekarang; POST emel=1 = hantar juga satu emel ujian melalui laluan borang Contact.
 */
defined( 'ABSPATH' ) || exit;

/** Alamat setiap pautan dalam kaki laman: URL => senarai anchor yang mesti wujud. */
function f11_semak_urls() {
	$urls = array( home_url( '/' ) => array() );
	foreach ( f11_footer_cols() as $links ) {
		foreach ( $links as $u ) {
			$part = explode( '#', $u, 2 );
			if ( '' === $part[0] ) {
				$urls[ 'pautan kaki tanpa halaman: ' . $u ] = array();
				continue;
			}
			$urls += array( $part[0] => array() );
			if ( ! empty( $part[1] ) ) {
				$urls[ $part[0] ][] = $part[1];
			}
		}
	}
	return $urls;
}

/** Semak satu halaman. $teks = potongan HTML yang wajib ada => ayat masalah. Pulangkan senarai masalah (kosong = OK). */
function f11_semak_page( $url, $anchors, $teks = array() ) {
	if ( 0 !== strpos( $url, 'http' ) ) {
		return array( $url );
	}
	$path = (string) preg_replace( '~^https?://[^/]+~', '', $url );
	$r    = wp_remote_get( $url, array( 'timeout' => 20, 'redirection' => 3, 'user-agent' => 'Mozilla/5.0 (compatible; WallmottoCheck/1.0)' ) );
	if ( is_wp_error( $r ) ) {
		return array( "$path: tidak terbuka (" . $r->get_error_message() . ')' );
	}
	$code = (int) wp_remote_retrieve_response_code( $r );
	$html = (string) wp_remote_retrieve_body( $r );
	if ( 200 !== $code ) {
		return array( "$path: kod $code" );
	}
	$bad = array();
	if ( false === strpos( $html, 'id="colophon"' ) || ! preg_match( '~<h1[ >]~', $html ) ) {
		$bad[] = "$path: halaman tidak lengkap";
	}
	if ( preg_match( '~\[f11_[a-z_]+~', $html, $m ) ) {
		$bad[] = "$path: kod {$m[0]}] terpapar kepada pembeli";
	}
	foreach ( $anchors as $a ) {
		if ( false === strpos( $html, 'id="' . $a . '"' ) ) {
			$bad[] = "$path: bahagian #$a tiada";
		}
	}
	foreach ( $teks as $cari => $ayat ) {
		if ( false === strpos( $html, $cari ) ) {
			$bad[] = "$path: $ayat";
		}
	}
	if ( f11_page_link( 'contact' ) === $url ) {
		if ( false === strpos( $html, 'data-f11-contact=' ) ) {
			$bad[] = "$path: borang tiada";
		}
		$key = f11_contact_ts_key();
		if ( '' !== $key && false === strpos( $html, 'data-sitekey="' . $key . '"' ) ) {
			$bad[] = "$path: semakan keselamatan (Turnstile) tiada dalam borang";
		}
	}
	return $bad;
}

/** Kunci rahsia Turnstile masih diterima Cloudflare? Token palsu: kunci betul = ralat token; kunci salah = ralat kunci. */
function f11_semak_turnstile() {
	if ( '' === f11_contact_ts_key() ) {
		return array( 'Borang Contact: Turnstile tidak aktif, borang terdedah kepada spam' );
	}
	$r = wp_remote_post(
		'https://challenges.cloudflare.com/turnstile/v0/siteverify',
		array( 'timeout' => 15, 'body' => array( 'secret' => (string) get_option( 'cfturnstile_secret' ), 'response' => 'semakan-berkala' ) )
	);
	if ( is_wp_error( $r ) ) {
		return array( 'Borang Contact: Cloudflare Turnstile tidak dapat dihubungi (' . $r->get_error_message() . ')' );
	}
	$b = json_decode( (string) wp_remote_retrieve_body( $r ), true );
	$e = isset( $b['error-codes'] ) ? (array) $b['error-codes'] : array();
	return in_array( 'invalid-input-response', $e, true ) ? array() : array( 'Borang Contact: kunci Turnstile ditolak (' . ( $e ? implode( ', ', array_map( 'sanitize_text_field', $e ) ) : 'jawapan tidak dikenali' ) . '), pembeli tidak boleh hantar mesej' );
}

/** Satu produk: halaman, borang beli, gambar utama dan variasi. */
function f11_semak_produk( $p ) {
	$nama = $p->get_name();
	$bad  = f11_semak_page( get_permalink( $p->get_id() ), array(), array( 'data-f11-buy' => 'borang beli tiada', 'data-f11-add' => 'butang Add to cart tiada' ) );
	$img  = $p->get_image_id() ? wp_get_attachment_image_url( $p->get_image_id(), 'f11_main' ) : '';
	$h    = $img ? wp_remote_head( $img, array( 'timeout' => 15, 'redirection' => 2 ) ) : null;
	if ( ! $img || 200 !== (int) wp_remote_retrieve_response_code( $h ) ) {
		$bad[] = "$nama: gambar utama tidak terbuka";
	}
	$cetak   = 0;
	$digital = 0;
	foreach ( $p->get_children() as $id ) {
		$v = wc_get_product( $id );
		if ( ! $v || ! $v->is_purchasable() || ! $v->is_in_stock() || (float) $v->get_price() <= 0 ) {
			$bad[] = "$nama: variasi #$id tidak boleh dibeli";
			continue;
		}
		$v->is_downloadable() ? ++$digital : ++$cetak;
	}
	if ( 5 !== $cetak || 1 !== $digital ) {
		$bad[] = "$nama: ada $cetak saiz cetak dan $digital fail digital (sepatutnya 5 dan 1)";
	}
	return $bad;
}

/** Satu panggilan Store API dengan token troli. Pulang array( badan, token ) atau ayat ralat. */
function f11_semak_store( $path, $token = '', $body = null ) {
	$a = array( 'timeout' => 25, 'user-agent' => 'Mozilla/5.0 (compatible; WallmottoCheck/1.0)', 'headers' => array_filter( array( 'Cart-Token' => $token, 'Content-Type' => null === $body ? '' : 'application/json' ) ) );
	$u = rest_url( 'wc/store/v1/' . $path );
	$r = null === $body ? wp_remote_get( add_query_arg( 'cb', wp_rand(), $u ), $a ) : wp_remote_post( $u, $a + array( 'body' => wp_json_encode( $body ) ) );
	if ( is_wp_error( $r ) ) {
		return $r->get_error_message();
	}
	$d = json_decode( (string) wp_remote_retrieve_body( $r ), true );
	$c = (int) wp_remote_retrieve_response_code( $r );
	if ( $c < 200 || $c > 299 || ! is_array( $d ) ) {
		return 'kod ' . $c . ( ! empty( $d['message'] ) ? ' (' . sanitize_text_field( $d['message'] ) . ')' : '' );
	}
	return array( $d, (string) wp_remote_retrieve_header( $r, 'cart-token' ) );
}

/** Aliran beli: satu cetakan 16x20 ke AS dan satu fail digital, produk bergilir setiap hari. Troli ujian sahaja, tiada pesanan. */
function f11_semak_beli( $pro ) {
	if ( ! $pro ) {
		return array( 'Kedai: tiada produk diterbitkan' );
	}
	$p   = $pro[ (int) gmdate( 'z' ) % count( $pro ) ];
	$ids = array();
	foreach ( $p->get_children() as $id ) {
		$v = wc_get_product( $id );
		$a = $v ? $v->get_attributes() : array();
		if ( $v && ( $v->is_downloadable() || '16x20' === ( $a['pa_size'] ?? '' ) ) ) {
			$ids[ $v->is_downloadable() ? 'digital' : 'cetak' ] = $v;
		}
	}
	$bad = array();
	foreach ( $ids as $jenis => $v ) {
		$nama = 'Aliran beli (' . $jenis . ', ' . $p->get_name() . ')';
		$r    = f11_semak_store( 'cart' );
		if ( is_array( $r ) && '' === $r[1] ) {
			$r = 'tiada token troli';
		}
		$tok = is_array( $r ) ? $r[1] : '';
		$r   = is_array( $r ) ? f11_semak_store( 'cart/add-item', $tok, array( 'id' => $v->get_id(), 'quantity' => 1 ) ) : $r;
		if ( is_array( $r ) ) {
			$al = array( 'country' => 'US', 'state' => 'CA', 'city' => 'Los Angeles', 'postcode' => '90001', 'address_1' => '1 Main St' );
			$r  = f11_semak_store( 'cart/update-customer', $tok, array( 'billing_address' => $al, 'shipping_address' => $al ) );
		}
		if ( ! is_array( $r ) ) {
			$bad[] = "$nama: $r";
			continue;
		}
		$c    = $r[0];
		$pos  = 'cetak' === $jenis ? (float) f11_ship_table( 'us' )['unframed']['16x20'] : 0.0;
		$mahu = (int) round( 100 * ( (float) $v->get_price() + $pos ) );
		if ( (int) ( $c['totals']['total_price'] ?? -1 ) !== $mahu ) {
			$bad[] = "$nama: jumlah " . number_format( (int) ( $c['totals']['total_price'] ?? 0 ) / 100, 2 ) . ', sepatutnya ' . number_format( $mahu / 100, 2 );
		}
		if ( ! empty( $c['errors'] ) ) {
			$bad[] = "$nama: " . sanitize_text_field( (string) ( $c['errors'][0]['message'] ?? 'ralat troli' ) );
		}
		if ( function_exists( 'WC' ) && class_exists( '\WooCommerce\PayPalCommerce\PPCP' ) && ! in_array( 'ppcp-gateway', (array) ( $c['payment_methods'] ?? array() ), true ) ) {
			$bad[] = "$nama: PayPal tidak ditawarkan di checkout";
		}
	}
	return $bad;
}

/** Fail digital: setiap produk mesti ada pautan ke design yang berrekod; satu design sehari benar-benar dijana. */
function f11_semak_digital( $pro ) {
	$bad  = array();
	$jana = array();
	foreach ( $pro as $p ) {
		foreach ( $p->get_children() as $id ) {
			$v = wc_get_product( $id );
			if ( ! $v || ! $v->is_downloadable() ) {
				continue;
			}
			$ada = null;
			foreach ( $v->get_downloads() as $f ) {
				$d = f11_dg_pecah( $f->get_file() );
				$r = $d ? f11_dg_rekod( $d[0] ) : null;
				if ( $d && ( ! $r || ( $d[1] !== $r['zip'] && empty( $r['fail'][ $d[1] ] ) ) ) ) {
					$bad[] = $p->get_name() . ': fail digital ' . $d[1] . ' tiada dalam rekod';
				} elseif ( $d && ! $ada && $d[1] !== $r['zip'] ) {
					$ada = $d;
				}
			}
			if ( $ada ) {
				$jana[] = $ada;
			} else {
				$bad[] = $p->get_name() . ': tiada fail digital untuk dimuat turun';
			}
		}
	}
	if ( $jana ) {
		$d = $jana[ (int) gmdate( 'z' ) % count( $jana ) ];
		try {
			$x = getimagesize( f11_dg_sedia( $d[0], $d[1] ) );
			if ( ! $x || $x[0] < 2000 ) {
				$bad[] = $d[0] . ': fail digital yang dijana rosak';
			}
		} catch ( Throwable $e ) {
			$bad[] = $d[0] . ': fail digital gagal dijana (' . $e->getMessage() . ')';
		}
	}
	return $bad;
}

/** Jalankan semua semakan dan simpan hasil. */
function f11_semak_run() {
	if ( function_exists( 'set_time_limit' ) ) {
		set_time_limit( 300 );
	}
	$urls = f11_semak_urls();
	$bad  = array();
	foreach ( $urls as $u => $a ) {
		$bad = array_merge( $bad, f11_semak_page( $u, $a ) );
	}
	$bad = array_merge( $bad, f11_semak_turnstile() );
	$pro = wc_get_products( array( 'status' => 'publish', 'limit' => -1 ) );
	foreach ( $pro as $p ) {
		$bad = array_merge( $bad, f11_semak_produk( $p ) );
	}
	$tambah = array(
		wc_get_page_permalink( 'shop' ) => array( 'class="f11-card"' => 'tiada produk dipapar' ),
		wc_get_cart_url()               => array( 'data-block-name="woocommerce/cart"' => 'troli tiada' ),
	);
	foreach ( $tambah as $u => $teks ) {
		$urls[ $u ] = array();
		$bad        = array_merge( $bad, f11_semak_page( $u, array(), $teks ) );
	}
	$bad = array_merge( $bad, f11_semak_beli( $pro ), f11_semak_digital( $pro ) );
	if ( get_option( 'f11_pf_hantar', 0 ) ) {
		$bad = array_merge( $bad, array_map( static fn( $s ) => 'Printify: ' . $s, f11_pf_semak_sku() ) );
	}
	$res = array( 'masa' => wp_date( 'Y-m-d H:i', null, new DateTimeZone( 'Asia/Kuala_Lumpur' ) ), 'halaman' => count( $urls ), 'produk' => count( $pro ), 'masalah' => $bad );
	update_option( 'f11_semak_last', $res, false );
	return $res;
}

/** Cron harian. $ulang = semakan kedua: hanya di sini emel amaran dihantar, maksimum sekali sehari. */
function f11_semak_cron( $ulang = false ) {
	$res = f11_semak_run();
	if ( ! $res['masalah'] ) {
		return;
	}
	if ( ! $ulang ) {
		wp_schedule_single_event( time() + 10 * MINUTE_IN_SECONDS, 'f11_semak_ulang' );
		return;
	}
	if ( get_transient( 'f11_semak_emel' ) ) {
		return;
	}
	set_transient( 'f11_semak_emel', 1, 20 * HOUR_IN_SECONDS );
	wp_mail( array_values( array_unique( array( f11_contact_to(), get_option( 'admin_email' ) ) ) ), 'Wallmotto: ' . count( $res['masalah'] ) . ' masalah di laman', "Semakan harian jumpa masalah ini dua kali berturut-turut:\n\n- " . implode( "\n- ", $res['masalah'] ) . "\n\nHantar emel ini kepada Claude untuk dibaiki.\nSemakan: " . $res['masa'] . ' (waktu Malaysia).' );
}
add_action( 'f11_semak_harian', 'f11_semak_cron' );
add_action( 'f11_semak_ulang', static function () { f11_semak_cron( true ); } );

/** Masa berikutnya bagi jam tertentu waktu Malaysia (cth. "07:20"). */
function f11_jam_my( $jam ) {
	$tz = new DateTimeZone( 'Asia/Kuala_Lumpur' );
	$t  = ( new DateTime( 'today ' . $jam, $tz ) )->getTimestamp();
	return $t > time() ? $t : ( new DateTime( 'tomorrow ' . $jam, $tz ) )->getTimestamp();
}

// 7:20 pagi waktu Malaysia, supaya semakan ulangan (10 minit kemudian) selesai sebelum ringkasan 8 pagi.
add_action(
	'init',
	static function () {
		if ( '07:20' !== get_option( 'f11_semak_jadual' ) ) {
			wp_clear_scheduled_hook( 'f11_semak_harian' );
			update_option( 'f11_semak_jadual', '07:20' );
		}
		if ( ! wp_next_scheduled( 'f11_semak_harian' ) ) {
			wp_schedule_event( f11_jam_my( '07:20' ), 'daily', 'f11_semak_harian' );
		}
	}
);
add_action( 'switch_theme', static function () { wp_clear_scheduled_hook( 'f11_semak_harian' ); } );

add_action(
	'rest_api_init',
	static function () {
		$admin = static function () { return current_user_can( 'manage_options' ); };
		register_rest_route(
			'f11/v1',
			'/semak',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						$n = wp_next_scheduled( 'f11_semak_harian' );
						return rest_ensure_response( array( 'terakhir' => get_option( 'f11_semak_last', null ), 'seterusnya' => $n ? gmdate( 'c', $n ) : null ) );
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'args'                => array( 'emel' => array( 'type' => 'boolean', 'default' => false ) ),
					'callback'            => static function ( WP_REST_Request $req ) {
						$res = f11_semak_run();
						if ( $req['emel'] ) {
							$kod         = 'WM-' . gmdate( 'ymd-His' );
							$res['kod']  = $kod;
							$res['emel'] = f11_contact_mail( 'Semakan Claude', f11_brand_email(), 'Semakan automatik (abaikan)', '', "Emel ujian borang Contact. Jika anda baca ini, borang boleh menghantar emel kepada anda. Tiada tindakan perlu.\nKod: $kod" );
						}
						return rest_ensure_response( $res );
					},
				),
			)
		);
	}
);

<?php
/**
 * Semakan berkala laman (v0.11.57): sehari sekali, semua halaman dalam kaki laman dan borang Contact.
 * Emel dihantar kepada pemilik HANYA bila masalah yang sama masih ada pada semakan kedua, 10 minit kemudian.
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

/** Semak satu halaman. Pulangkan senarai masalah (kosong = OK). */
function f11_semak_page( $url, $anchors ) {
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

/** Jalankan semua semakan dan simpan hasil. */
function f11_semak_run() {
	$urls = f11_semak_urls();
	$bad  = array();
	foreach ( $urls as $u => $a ) {
		$bad = array_merge( $bad, f11_semak_page( $u, $a ) );
	}
	$bad = array_merge( $bad, f11_semak_turnstile() );
	$res = array( 'masa' => wp_date( 'Y-m-d H:i', null, new DateTimeZone( 'Asia/Kuala_Lumpur' ) ), 'halaman' => count( $urls ), 'masalah' => $bad );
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

add_action(
	'init',
	static function () {
		if ( ! wp_next_scheduled( 'f11_semak_harian' ) ) {
			wp_schedule_event( time() + HOUR_IN_SECONDS, 'daily', 'f11_semak_harian' );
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

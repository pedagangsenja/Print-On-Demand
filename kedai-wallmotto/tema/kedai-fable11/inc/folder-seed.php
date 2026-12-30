<?php
/**
 * Gambar setiap seed dalam satu folder sendiri (pemilik 30 Dis 2026: "gambar mockup semua utk setiap satu seed, satu folder ya. jangan campur campur").
 * POST wp/v2/media?f11_seed=SD045 -> wp-content/uploads/seed/SD045/ (gambar asal + semua saiz kecilnya). Tanpa parameter itu, muat naik kekal ikut tahun/bulan.
 * Kod seed yang tidak sah ditolak, supaya gambar tidak tercampur dalam folder bulan secara senyap.
 */
defined( 'ABSPATH' ) || exit;

/** Kod seed untuk permintaan muat naik semasa; kosong = tiada. */
function f11_seed_semasa( $tetap = null ) {
	static $seed = '';
	if ( null !== $tetap ) {
		$seed = $tetap;
	}
	return $seed;
}

add_filter( 'rest_request_before_callbacks', function ( $jawab, $handler, $req ) {
	if ( is_wp_error( $jawab ) || 'POST' !== $req->get_method() || '/wp/v2/media' !== $req->get_route() ) {
		return $jawab;
	}
	$q = $req->get_query_params();
	if ( ! isset( $q['f11_seed'] ) ) {
		return $jawab;
	}
	if ( ! is_string( $q['f11_seed'] ) || ! preg_match( '/^SD\d{3}$/D', $q['f11_seed'] ) ) {
		return new WP_Error( 'f11_seed', 'f11_seed mesti SD + 3 nombor, cth SD045', array( 'status' => 400 ) );
	}
	f11_seed_semasa( $q['f11_seed'] );
	return $jawab;
}, 10, 3 );

add_filter( 'rest_request_after_callbacks', function ( $jawab ) {
	f11_seed_semasa( '' );
	return $jawab;
} );

add_filter( 'upload_dir', function ( $d ) {
	$seed = f11_seed_semasa();
	if ( '' !== $seed ) {
		$d['subdir'] = '/seed/' . $seed;
		$d['path']   = $d['basedir'] . $d['subdir'];
		$d['url']    = $d['baseurl'] . $d['subdir'];
	}
	return $d;
} );

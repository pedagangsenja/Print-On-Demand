<?php
/**
 * Gambar setiap seed dalam satu folder sendiri (pemilik 30 Dis 2026: "gambar mockup semua utk setiap satu seed, satu folder ya. jangan campur campur").
 * POST wp/v2/media?f11_seed=SD045A -> wp-content/uploads/seed/SD045A/ (gambar asal + semua saiz kecilnya). Tanpa parameter itu, muat naik kekal ikut tahun/bulan.
 * v0.11.88 (2 Jan 2027): kod seed = nombor + huruf warna. POST f11/v1/folder-seed {"dari":"SD045","ke":"SD045A"} menukar nama satu folder seed bersama
 * semua rujukannya (pentadbir; boleh diulang). Alamat gambar lama dialih 301 ke folder baharu.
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
	if ( ! is_string( $q['f11_seed'] ) || ! preg_match( '/^SD\d{3}[A-Z]$/D', $q['f11_seed'] ) ) {
		return new WP_Error( 'f11_seed', 'f11_seed mesti SD + 3 nombor + huruf warna, cth SD045A', array( 'status' => 400 ) );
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

/** Ganti teks dalam nilai bersarang (meta bersiri) tanpa merosakkan panjang siri. */
function f11_seed_ganti( $v, $dari, $ke ) {
	if ( is_string( $v ) ) {
		return str_replace( $dari, $ke, $v );
	}
	if ( is_array( $v ) ) {
		$out = array();
		foreach ( $v as $k => $x ) {
			$out[ $k ] = f11_seed_ganti( $x, $dari, $ke );
		}
		return $out;
	}
	return $v;
}

/** Tukar nama folder gambar satu seed dan semua rujukannya. Folder dahulu, kemudian rekod; panggilan kedua menyambung baki. */
function f11_seed_tukar( $dari, $ke ) {
	global $wpdb;
	$akar = wp_get_upload_dir()['basedir'] . '/seed/';
	if ( is_dir( $akar . $dari ) ) {
		if ( file_exists( $akar . $ke ) ) {
			return new WP_Error( 'f11_seed', "folder $dari dan $ke kedua-duanya wujud", array( 'status' => 409 ) );
		}
		if ( ! rename( $akar . $dari, $akar . $ke ) ) { // phpcs:ignore WordPress.WP.AlternativeFunctions
			return new WP_Error( 'f11_seed', "folder $dari tidak dapat ditukar", array( 'status' => 500 ) );
		}
	} elseif ( ! is_dir( $akar . $ke ) ) {
		return new WP_Error( 'f11_seed', "folder $dari tiada", array( 'status' => 404 ) );
	}
	ignore_user_abort( true );
	$a    = "seed/$dari/";
	$b    = "seed/$ke/";
	$cari = '%' . $wpdb->esc_like( $a ) . '%';
	$n    = array( 'meta' => 0, 'pos' => 0 );
	$pos  = array();
	foreach ( $wpdb->get_results( $wpdb->prepare( "SELECT meta_id, post_id, meta_value FROM {$wpdb->postmeta} WHERE meta_value LIKE %s", $cari ) ) as $m ) {
		$baharu = maybe_serialize( f11_seed_ganti( maybe_unserialize( $m->meta_value ), $a, $b ) );
		if ( $baharu !== $m->meta_value ) {
			$wpdb->update( $wpdb->postmeta, array( 'meta_value' => $baharu ), array( 'meta_id' => $m->meta_id ) );
			$pos[ (int) $m->post_id ] = 1;
			++$n['meta'];
		}
	}
	foreach ( $wpdb->get_col( $wpdb->prepare( "SELECT ID FROM {$wpdb->posts} WHERE guid LIKE %s OR post_content LIKE %s OR post_excerpt LIKE %s", $cari, $cari, $cari ) ) as $id ) {
		$wpdb->query( $wpdb->prepare( "UPDATE {$wpdb->posts} SET guid = REPLACE(guid,%s,%s), post_content = REPLACE(post_content,%s,%s), post_excerpt = REPLACE(post_excerpt,%s,%s) WHERE ID = %d", $a, $b, $a, $b, $a, $b, $id ) );
		$pos[ (int) $id ] = 1;
		++$n['pos'];
	}
	foreach ( array_keys( $pos ) as $id ) {
		clean_post_cache( $id );
	}
	$peta          = (array) get_option( 'f11_seed_alih', array() );
	$peta[ $dari ] = $ke;
	update_option( 'f11_seed_alih', $peta, false );
	do_action( 'litespeed_purge_all' );
	$n['fail'] = count( (array) glob( $akar . $ke . '/*' ) );
	$n['baki'] = (int) $wpdb->get_var( $wpdb->prepare( "SELECT (SELECT COUNT(*) FROM {$wpdb->postmeta} WHERE meta_value LIKE %s) + (SELECT COUNT(*) FROM {$wpdb->posts} WHERE guid LIKE %s OR post_content LIKE %s)", $cari, $cari, $cari ) );
	return $n;
}

add_action( 'rest_api_init', static function () {
	register_rest_route( 'f11/v1', '/folder-seed', array(
		'methods'             => 'POST',
		'permission_callback' => static fn() => current_user_can( 'manage_options' ),
		'callback'            => static function ( $req ) {
			$dari = (string) $req['dari'];
			$ke   = (string) $req['ke'];
			if ( ! preg_match( '/^SD\d{3}[A-Z]?$/D', $dari ) || ! preg_match( '/^SD\d{3}[A-Z]$/D', $ke ) || $dari === $ke ) {
				return new WP_Error( 'f11_seed', 'dari = SD045, ke = SD045A', array( 'status' => 400 ) );
			}
			return f11_seed_tukar( $dari, $ke );
		},
	) );
} );

/** Alamat gambar lama (/uploads/seed/SD018/x.webp) -> folder baharu, supaya pautan luar tidak mati. */
add_action( 'template_redirect', static function () {
	if ( is_404() && preg_match( '#/uploads/seed/(SD\d{3}[A-Z]?)/([A-Za-z0-9._-]+)$#D', (string) wp_parse_url( $_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH ), $m ) ) { // phpcs:ignore
		$peta = (array) get_option( 'f11_seed_alih', array() );
		$u    = wp_get_upload_dir();
		if ( isset( $peta[ $m[1] ] ) && is_file( $u['basedir'] . '/seed/' . $peta[ $m[1] ] . '/' . $m[2] ) ) {
			wp_safe_redirect( $u['baseurl'] . '/seed/' . $peta[ $m[1] ] . '/' . $m[2], 301 );
			exit;
		}
	}
}, 1 );

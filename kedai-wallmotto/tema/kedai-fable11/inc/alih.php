<?php
/**
 * Alih 301 bagi alamat yang sudah tiada (v0.11.70, G4: "URL kekal; produk yang diganti dialih 301").
 *
 * 1. Peta `f11_alih`: laluan lama => array( ke, jenis, masa, post ). Diurus melalui REST f11/v1/alih (pentadbir sahaja).
 * 2. Peta hanya dibaca apabila WordPress sendiri sudah memutuskan 404, jadi halaman yang hidup tidak pernah dialih.
 * 3. Produk terbit yang dibuang (tong sampah atau padam terus) tanpa pengganti direkod sendiri (jenis "auto") ke halaman
 *    kategorinya, supaya pautan lama dan pin tidak mati. Bila ada pengganti, tetapkan dengan POST (jenis "manual"):
 *    rekod manual tidak pernah ditulis ganti oleh rekod auto.
 * 4. Rantai dileraikan semasa menyimpan (A ke B, B ke C menjadi A ke C), jadi pelawat hanya dialih sekali.
 * Tukar slug tidak perlukan peta: WordPress simpan slug lama (_wp_old_slug) dan mengalih 301 sendiri.
 */
defined( 'ABSPATH' ) || exit;

/** Laluan seragam: tanpa domain, query dan #; huruf kecil; satu garis miring; berakhir "/" kecuali nama fail. '' jika tidak sah. */
function f11_alih_laluan( $url ) {
	$url = trim( (string) $url );
	if ( '' === $url || preg_match( '/[\x00-\x1f\x7f\s]/', $url ) ) {
		return '';
	}
	$host = wp_parse_url( $url, PHP_URL_HOST );
	if ( $host && strtolower( (string) $host ) !== strtolower( (string) wp_parse_url( home_url(), PHP_URL_HOST ) ) ) {
		return ''; // alamat laman lain
	}
	if ( ! $host && 0 === strpos( $url, '//' ) ) {
		return '';
	}
	$path = (string) wp_parse_url( $host ? $url : 'http://x' . ( '/' === $url[0] ? '' : '/' ) . $url, PHP_URL_PATH );
	$path = strtolower( preg_replace( '#/+#', '/', '/' . $path ) );
	if ( false !== strpos( $path, '/../' ) || '/..' === substr( $path, -3 ) ) {
		return '';
	}
	$akar = (string) wp_parse_url( home_url( '/' ), PHP_URL_PATH );
	if ( strlen( $akar ) > 1 && 0 === strpos( $path, strtolower( $akar ) ) ) {
		$path = '/' . substr( $path, strlen( $akar ) ); // WordPress dalam subfolder
	}
	if ( '/' !== substr( $path, -1 ) && false === strpos( basename( $path ), '.' ) ) {
		$path .= '/';
	}
	return strlen( $path ) > 400 ? '' : $path;
}

function f11_alih_peta() {
	$v = get_option( 'f11_alih', array() );
	return is_array( $v ) ? $v : array();
}

function f11_alih_simpan( $peta, $ubah = array() ) {
	ksort( $peta );
	update_option( 'f11_alih', $peta, false ); // tidak dimuat pada setiap halaman: hanya dibaca bila 404
	foreach ( array_unique( $ubah ) as $dari ) {
		do_action( 'litespeed_purge_url', home_url( $dari ) ); // halaman 404 lama disimpan LiteSpeed sehingga sejam
	}
}

/** Sasaran akhir selepas mengikut rantai dalam peta; '' jika berpusing. */
function f11_alih_akhir( $ke, $peta ) {
	$lalu = array();
	while ( isset( $peta[ $ke ]['ke'] ) ) {
		if ( isset( $lalu[ $ke ] ) || count( $lalu ) > 20 ) {
			return '';
		}
		$lalu[ $ke ] = 1;
		$ke          = (string) $peta[ $ke ]['ke'];
	}
	return $ke;
}

/** Adakah laluan ini halaman hidup yang dikenali (laman utama, kedai, kategori / tag produk, atau pos / halaman / produk terbit)? */
function f11_alih_hidup( $ke ) {
	if ( '/' === $ke ) {
		return true;
	}
	if ( function_exists( 'wc_get_page_permalink' ) && f11_alih_laluan( wc_get_page_permalink( 'shop' ) ) === $ke ) {
		return true;
	}
	$id = url_to_postid( home_url( $ke ) );
	if ( $id && 'publish' === get_post_status( $id ) && f11_alih_laluan( get_permalink( $id ) ) === $ke ) {
		return true;
	}
	foreach ( array( 'product_cat', 'product_tag' ) as $tax ) {
		if ( ! taxonomy_exists( $tax ) ) {
			continue;
		}
		$t = get_term_by( 'slug', basename( untrailingslashit( $ke ) ), $tax );
		if ( $t && $t->count > 0 ) {
			$l = get_term_link( $t );
			if ( is_string( $l ) && f11_alih_laluan( $l ) === $ke ) {
				return true;
			}
		}
	}
	return false;
}

/**
 * Tambah satu alihan. Pulang array( dari, ke, jenis ) atau WP_Error. Rantai dileraikan; rekod manual tidak ditimpa rekod auto.
 */
function f11_alih_tambah( &$peta, $dari, $ke, $jenis = 'manual', $post = 0, $paksa = false ) {
	$d = f11_alih_laluan( $dari );
	$k = f11_alih_laluan( $ke );
	if ( '' === $d || '' === $k ) {
		return new WP_Error( 'f11_alih', 'Laluan tidak sah (mesti laluan dalam laman ini): ' . ( '' === $d ? $dari : $ke ) );
	}
	if ( '/' === $d ) {
		return new WP_Error( 'f11_alih', 'Laman utama tidak boleh dialih.' );
	}
	if ( 'auto' === $jenis && isset( $peta[ $d ] ) && 'manual' === ( $peta[ $d ]['jenis'] ?? '' ) ) {
		return array( 'dari' => $d, 'ke' => $peta[ $d ]['ke'], 'jenis' => 'manual' );
	}
	$sementara = $peta;
	unset( $sementara[ $d ] );
	$k = f11_alih_akhir( $k, $sementara );
	if ( '' === $k || $k === $d ) {
		return new WP_Error( 'f11_alih', 'Alihan berpusing: ' . $d . ' akan kembali kepada dirinya sendiri.' );
	}
	if ( ! $paksa && ! f11_alih_hidup( $k ) ) {
		return new WP_Error( 'f11_alih', 'Sasaran bukan halaman hidup yang dikenali: ' . $k . ' (hantar "paksa": true jika pasti).' );
	}
	$peta[ $d ] = array( 'ke' => $k, 'jenis' => 'auto' === $jenis ? 'auto' : 'manual', 'masa' => time(), 'post' => (int) $post );
	foreach ( $peta as $x => $r ) {
		if ( $x !== $d && ( $r['ke'] ?? '' ) === $d ) {
			$peta[ $x ]['ke'] = $k; // yang dahulu menuju ke $d kini terus ke sasaran akhir
		}
	}
	return array( 'dari' => $d, 'ke' => $k, 'jenis' => $peta[ $d ]['jenis'] );
}

/* ---------- Alih bila 404 ---------- */

add_action(
	'template_redirect',
	static function () {
		if ( ! is_404() ) {
			return;
		}
		$peta = f11_alih_peta();
		if ( ! $peta ) {
			return;
		}
		$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) wp_unslash( $_SERVER['REQUEST_URI'] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		$dari = f11_alih_laluan( strtok( $uri, '?#' ) );
		if ( '' === $dari || empty( $peta[ $dari ]['ke'] ) ) {
			return;
		}
		$ke = f11_alih_laluan( f11_alih_akhir( (string) $peta[ $dari ]['ke'], $peta ) );
		if ( '' === $ke || $ke === $dari ) {
			return;
		}
		$url = home_url( $ke );
		// Parameter jejak kempen dibawa bersama supaya sumber lawatan (cth. pin) tidak hilang; yang lain dibuang.
		$bawa = array();
		foreach ( (array) $_GET as $n => $v ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
			$n = (string) $n;
			if ( is_string( $v ) && ( 0 === strpos( $n, 'utm_' ) || in_array( $n, array( 'gclid', 'gbraid', 'wbraid', 'fbclid', 'epik', 'msclkid' ), true ) ) ) {
				$bawa[ $n ] = sanitize_text_field( wp_unslash( $v ) );
			}
		}
		if ( $bawa ) {
			$url = add_query_arg( array_map( 'rawurlencode', $bawa ), $url );
		}
		wp_safe_redirect( $url, 301, 'Wallmotto' );
		exit;
	},
	5
);

/* ---------- Produk dibuang tanpa pengganti: ke halaman kategorinya ---------- */

function f11_alih_rekod_auto( $post ) {
	$post = get_post( $post );
	if ( ! $post || 'product' !== $post->post_type || 'publish' !== $post->post_status ) {
		return;
	}
	$dari = f11_alih_laluan( get_permalink( $post ) );
	if ( '' === $dari || false !== strpos( $dari, '?' ) ) {
		return;
	}
	$ke    = '';
	$lalai = (int) get_option( 'default_product_cat' );
	$terms = get_the_terms( $post->ID, 'product_cat' );
	if ( is_array( $terms ) ) {
		usort( $terms, static fn( $a, $b ) => ( $a->count <=> $b->count ) ?: strcmp( $a->slug, $b->slug ) ); // kategori paling khusus dahulu
		foreach ( $terms as $t ) {
			$l = get_term_link( $t );
			if ( (int) $t->term_id !== $lalai && $t->count > 1 && is_string( $l ) ) { // > 1: kategori tidak kosong selepas produk ini pergi
				$ke = f11_alih_laluan( $l );
				break;
			}
		}
	}
	if ( '' === $ke && function_exists( 'wc_get_page_permalink' ) ) {
		$ke = f11_alih_laluan( wc_get_page_permalink( 'shop' ) );
	}
	if ( '' === $ke ) {
		return;
	}
	$peta = f11_alih_peta();
	$res  = f11_alih_tambah( $peta, $dari, $ke, 'auto', $post->ID, true );
	if ( ! is_wp_error( $res ) ) {
		f11_alih_simpan( $peta, array( $dari ) );
	}
}
add_action( 'wp_trash_post', 'f11_alih_rekod_auto', 5 );
add_action( 'before_delete_post', 'f11_alih_rekod_auto', 5 );

/* ---------- REST f11/v1/alih ---------- */

add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'f11/v1',
			'/alih',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => static fn() => current_user_can( 'manage_options' ),
					'callback'            => static function () {
						$peta = f11_alih_peta();
						return array( 'jumlah' => count( $peta ), 'peta' => (object) $peta );
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => static fn() => current_user_can( 'manage_options' ),
					/*
					 * {"dari":"/product/lama/","ke":"/product/baharu/"} atau {"senarai":[{"dari":..,"ke":..},...]} = tambah / tukar;
					 * {"buang":["/product/lama/"]} = buang rekod; "paksa": true = terima sasaran yang tidak dikenali.
					 */
					'callback'            => static function ( $req ) {
						$b     = (array) $req->get_json_params();
						$peta  = f11_alih_peta();
						$paksa = ! empty( $b['paksa'] );
						$kerja = isset( $b['senarai'] ) && is_array( $b['senarai'] ) ? $b['senarai'] : array();
						if ( isset( $b['dari'], $b['ke'] ) ) {
							$kerja[] = array( 'dari' => $b['dari'], 'ke' => $b['ke'] );
						}
						$siap  = array();
						$ralat = array();
						$ubah  = array();
						foreach ( $kerja as $r ) {
							$res = is_array( $r ) && isset( $r['dari'], $r['ke'] ) && is_string( $r['dari'] ) && is_string( $r['ke'] )
								? f11_alih_tambah( $peta, $r['dari'], $r['ke'], 'manual', 0, $paksa )
								: new WP_Error( 'f11_alih', 'Setiap baris perlu "dari" dan "ke".' );
							if ( is_wp_error( $res ) ) {
								$ralat[] = $res->get_error_message();
							} else {
								$res['hidup_sekarang'] = f11_alih_hidup( $res['dari'] ); // true = alihan hanya berjalan selepas halaman lama dibuang
								$siap[]                = $res;
								$ubah[]                = $res['dari'];
							}
						}
						$buang = array();
						foreach ( (array) ( $b['buang'] ?? array() ) as $d ) {
							$d = f11_alih_laluan( is_string( $d ) ? $d : '' );
							if ( '' !== $d && isset( $peta[ $d ] ) ) {
								unset( $peta[ $d ] );
								$buang[] = $d;
								$ubah[]  = $d;
							}
						}
						if ( $ubah ) {
							f11_alih_simpan( $peta, $ubah );
						}
						return array( 'ditambah' => $siap, 'dibuang' => $buang, 'ralat' => $ralat, 'jumlah' => count( $peta ) );
					},
				),
			)
		);
	}
);

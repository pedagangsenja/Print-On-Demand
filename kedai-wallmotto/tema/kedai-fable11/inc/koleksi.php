<?php
/**
 * Teks halaman koleksi (v0.11.70, G2): satu ayat pengenalan di bawah tajuk, bahagian "About" di bawah grid dan meta
 * description sendiri bagi /shop/ dan setiap kategori produk. Dahulu halaman kategori tiada teks langsung.
 *
 * Simpanan: pilihan `f11_koleksi` = array( kunci => array( intro, tajuk, about, meta ) ); kunci = "shop" atau slug kategori.
 * Sumber teks: kedai-wallmotto/koleksi/koleksi.json dalam repo, dihantar oleh koleksi/koleksi.py melalui REST f11/v1/koleksi.
 * Teks hanya dipapar pada halaman pertama senarai asas (bukan hasil tapis, susun, carian atau halaman 2+), supaya tidak berulang.
 */
defined( 'ABSPATH' ) || exit;

/** Had panjang setiap medan (aksara). intro = satu ayat sahaja supaya grid tidak tertolak jauh pada telefon. */
function f11_koleksi_had() {
	return array( 'intro' => 140, 'tajuk' => 60, 'about' => 900, 'meta' => 158 );
}

function f11_koleksi_semua() {
	$v = get_option( 'f11_koleksi', array() );
	return is_array( $v ) ? $v : array();
}

function f11_koleksi_medan( $kunci, $medan ) {
	$s = f11_koleksi_semua();
	return isset( $s[ $kunci ][ $medan ] ) && is_string( $s[ $kunci ][ $medan ] ) ? $s[ $kunci ][ $medan ] : '';
}

/** Kunci senarai semasa: "shop", slug kategori, atau '' jika bukan senarai kedai / kategori. */
function f11_koleksi_kunci() {
	if ( ! function_exists( 'is_shop' ) || is_search() ) {
		return '';
	}
	if ( is_shop() ) {
		return 'shop';
	}
	if ( is_product_category() ) {
		$t = get_queried_object();
		return $t instanceof WP_Term ? $t->slug : '';
	}
	return '';
}

/** Teks dipapar hanya pada halaman 1 senarai asas. */
function f11_koleksi_papar() {
	return '' !== f11_koleksi_kunci() && (int) get_query_var( 'paged' ) < 2 && function_exists( 'f11_list_is_variant' ) && ! f11_list_is_variant();
}

function f11_koleksi_intro() {
	$t = f11_koleksi_papar() ? f11_koleksi_medan( f11_koleksi_kunci(), 'intro' ) : '';
	return '' !== $t ? '<p class="f11-list__note f11-list__intro">' . esc_html( $t ) . '</p>' : '';
}

function f11_koleksi_about() {
	if ( ! f11_koleksi_papar() ) {
		return '';
	}
	$k = f11_koleksi_kunci();
	$t = f11_koleksi_medan( $k, 'about' );
	if ( '' === $t ) {
		return '';
	}
	$h   = f11_koleksi_medan( $k, 'tajuk' );
	$out = '<section class="f11-kol"' . ( '' !== $h ? ' aria-labelledby="f11-kol-h"' : '' ) . '>'; // .f11-about sudah dipakai halaman produk
	if ( '' !== $h ) {
		$out .= '<h2 class="f11-h2" id="f11-kol-h">' . esc_html( $h ) . '</h2>';
	}
	foreach ( preg_split( '/\n\s*\n/', $t ) as $p ) {
		$p = trim( preg_replace( '/\s+/u', ' ', $p ) );
		if ( '' !== $p ) {
			$out .= '<p>' . esc_html( $p ) . '</p>';
		}
	}
	return $out . '</section>';
}

/** Bersihkan satu rekod; pulang array( rekod, amaran ). Teks biasa sahaja: tiada HTML. */
function f11_koleksi_bersih( $kunci, $r ) {
	$out    = array();
	$amaran = array();
	foreach ( f11_koleksi_had() as $m => $had ) {
		$v = isset( $r[ $m ] ) && is_string( $r[ $m ] ) ? $r[ $m ] : '';
		$v = 'about' === $m ? trim( sanitize_textarea_field( $v ) ) : trim( preg_replace( '/\s+/u', ' ', sanitize_text_field( $v ) ) );
		if ( mb_strlen( $v ) > $had ) {
			$amaran[] = $kunci . '.' . $m . ': ' . mb_strlen( $v ) . ' aksara, had ' . $had;
		}
		if ( '' !== $v ) {
			$out[ $m ] = $v;
		}
	}
	return array( $out, $amaran );
}

add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'f11/v1',
			'/koleksi',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => static fn() => current_user_can( 'manage_options' ),
					'callback'            => static fn() => array( 'had' => f11_koleksi_had(), 'koleksi' => (object) f11_koleksi_semua() ),
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => static fn() => current_user_can( 'manage_options' ),
					/* {"koleksi":{"shop":{intro,tajuk,about,meta},"gym":{...},"lama":null}}: kunci yang dihantar diganti, null = buang, yang lain kekal. */
					'callback'            => static function ( $req ) {
						$b = (array) $req->get_json_params();
						if ( ! isset( $b['koleksi'] ) || ! is_array( $b['koleksi'] ) ) {
							return new WP_Error( 'f11_koleksi', 'Badan perlu {"koleksi":{...}}.', array( 'status' => 400 ) );
						}
						$semua  = f11_koleksi_semua();
						$amaran = array();
						$ralat  = array();
						foreach ( $b['koleksi'] as $kunci => $r ) {
							$kunci = sanitize_title( (string) $kunci );
							if ( '' === $kunci ) {
								continue;
							}
							if ( null === $r ) {
								unset( $semua[ $kunci ] );
								continue;
							}
							if ( 'shop' !== $kunci && ! get_term_by( 'slug', $kunci, 'product_cat' ) ) {
								$ralat[] = $kunci . ': tiada kategori produk dengan slug ini';
								continue;
							}
							list( $bersih, $a ) = f11_koleksi_bersih( $kunci, (array) $r );
							$amaran             = array_merge( $amaran, $a );
							if ( $a ) {
								$ralat[] = $kunci . ': melebihi had, tidak disimpan';
								continue;
							}
							$semua[ $kunci ] = $bersih;
						}
						ksort( $semua );
						update_option( 'f11_koleksi', $semua, true );
						do_action( 'litespeed_purge_all' ); // halaman senarai disimpan LiteSpeed 7 hari
						return array( 'disimpan' => array_keys( $semua ), 'amaran' => $amaran, 'ralat' => $ralat );
					},
				),
			)
		);
	}
);

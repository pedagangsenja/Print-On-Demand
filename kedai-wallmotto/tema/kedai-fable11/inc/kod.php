<?php
/**
 * v0.11.87 (Azim 1 Jan 2027, "ya"): kod produk kita (SEED-BARIS, cth SD013A-0007) pada setiap produk, untuk dilihat dan dicari dalam wp-admin SAHAJA.
 *
 * v0.11.88 (Azim 2 Jan 2027, "seed yang sama tapi kaler lain as SD045A B C D ... SKU, semua nama make sure berubah"): kod seed = nombor design + huruf
 * warna (A = warna asal, B C D = warna lain), cth SD045B-0023. SKU kini dibina daripada kod itu dan SAMA dengan SKU varian di Printify:
 *   produk SD045B-0023 · cetakan SD045B-0023-PST-1824 · digital SD045B-0023-DIG.
 * Contoh awal tanpa nombor Excel memakai S + 2 nombor, cth SD045A-S01.
 * REST f11/v1/kod (pentadbir): GET = senarai produk + kod + cap jari semua SKU; GET ?sku=1 = semua SKU; GET ?imbas=1 = cari kod bentuk lama dalam
 * pangkalan data; POST {"baris":[{"id":1,"slug":"x","kod":"SD013A-0007"}],"sku":true} = isi kod (dan SKU) banyak produk dalam satu permintaan.
 * Satu baris salah = tiada apa-apa ditulis. Produk baharu mendapat kod dan SKU daripada produk/tambah_produk.py.
 */
defined( 'ABSPATH' ) || exit;

define( 'F11_KOD', '_f11_kod' );
define( 'F11_KOD_BENTUK', '/^SD\d{3}[A-Z]-(\d{4}|S\d{2})$/D' );

/** Senarai produk: kod di bawah nama (lajur nama sentiasa dipapar, juga di telefon). Kemudian daripada WooCommerce (10). */
add_action( 'manage_product_posts_custom_column', static function ( $lajur, $id ) {
	$kod = 'name' === $lajur ? (string) get_post_meta( $id, F11_KOD, true ) : '';
	if ( '' !== $kod ) {
		echo '<div class="f11-kod" style="margin-top:2px;color:#50575e">Kod: <code>' . esc_html( $kod ) . '</code></div>';
	}
}, 20, 2 );

/** Halaman edit produk: kod terus di bawah tajuk (baca sahaja, supaya tidak tertukar). */
add_action( 'edit_form_after_title', static function ( $post ) {
	if ( 'product' === $post->post_type ) {
		$kod = (string) get_post_meta( $post->ID, F11_KOD, true );
		echo '<p class="f11-kod" style="margin:8px 0 0">Kod produk: ' . ( '' === $kod ? 'tiada' : '<code>' . esc_html( $kod ) . '</code>' ) . '</p>';
	}
} );

/** Kotak carian produk wp-admin: SD045 (semua warna), SD045B (satu warna), SD045B-0007 (satu produk) atau SD045B-0007-M1707 (kod mockup produk itu). */
add_filter( 'woocommerce_product_pre_search_products', static function ( $hasil, $cari, $jenis = '', $variasi = false, $semua = false, $had = null ) {
	if ( is_array( $hasil ) || ! preg_match( '/^\s*(SD\d{3}[A-Z]?)(-S?\d{0,4})?(-M\d*)?\s*$/iD', (string) $cari, $m ) || ! current_user_can( 'edit_products' ) ) {
		return $hasil;
	}
	global $wpdb;
	$status = $semua ? '' : " AND p.post_status IN ('publish','private')";
	$ids    = $wpdb->get_col( $wpdb->prepare(
		"SELECT p.ID FROM {$wpdb->postmeta} m JOIN {$wpdb->posts} p ON p.ID = m.post_id AND p.post_type = 'product'
		WHERE m.meta_key = %s AND m.meta_value LIKE %s{$status} ORDER BY m.meta_value", // phpcs:ignore WordPress.DB.PreparedSQL
		F11_KOD,
		$wpdb->esc_like( strtoupper( $m[1] . ( $m[2] ?? '' ) ) ) . '%'
	) );
	if ( ! $ids ) {
		return $hasil; // Carian biasa WooCommerce.
	}
	if ( $variasi ) {
		$ids = array_merge( $ids, $wpdb->get_col( "SELECT ID FROM {$wpdb->posts} WHERE post_type = 'product_variation' AND post_parent IN (" . implode( ',', array_map( 'absint', $ids ) ) . ')' ) ); // phpcs:ignore WordPress.DB.PreparedSQL
	}
	$ids = array_map( 'absint', $ids );
	return $had ? array_slice( $ids, 0, (int) $had ) : $ids;
}, 10, 6 );

/** "Duplicate" dalam wp-admin tidak menyalin kod: satu kod satu produk. */
add_filter( 'woocommerce_duplicate_product_exclude_meta', static function ( $meta ) {
	$meta[] = F11_KOD;
	return $meta;
} );

/** Semua produk (bukan tong sampah) dengan kodnya, dan cap jari semua SKU variasi untuk membuktikan SKU tidak berubah. */
function f11_kod_senarai() {
	global $wpdb;
	$baris = $wpdb->get_results( $wpdb->prepare(
		"SELECT p.ID AS id, p.post_name AS slug, p.post_status AS status, COALESCE(m.meta_value,'') AS kod FROM {$wpdb->posts} p
		LEFT JOIN {$wpdb->postmeta} m ON m.post_id = p.ID AND m.meta_key = %s
		WHERE p.post_type = 'product' AND p.post_status NOT IN ('trash','auto-draft') ORDER BY p.ID",
		F11_KOD
	), ARRAY_A );
	$sku   = $wpdb->get_results( "SELECT p.ID, m.meta_value FROM {$wpdb->posts} p JOIN {$wpdb->postmeta} m ON m.post_id = p.ID AND m.meta_key = '_sku'
		WHERE p.post_type IN ('product','product_variation') AND m.meta_value <> '' ORDER BY p.ID, m.meta_id", ARRAY_N );
	foreach ( $baris as &$b ) {
		$b['id'] = (int) $b['id'];
	}
	return array( 'baris' => $baris, 'sku' => array( 'bilangan' => count( $sku ), 'sha256' => hash( 'sha256', wp_json_encode( $sku ) ) ) );
}

/** SKU bagi satu produk daripada kodnya: id => SKU (produk induk + setiap variasi). Pulang rentetan ralat jika ada saiz yang tidak dikenali. */
function f11_kod_sku( $id, $kod ) {
	$sku = array( $id => $kod );
	foreach ( get_children( array( 'post_parent' => $id, 'post_type' => 'product_variation', 'post_status' => 'any', 'fields' => 'ids' ) ) as $v ) {
		$f = (string) get_post_meta( $v, 'attribute_pa_format', true );
		$s = (string) get_post_meta( $v, 'attribute_pa_size', true );
		if ( 'digital-download' === $f ) {
			$sku[ $v ] = $kod . '-DIG';
		} elseif ( 'unframed-print' === $f && preg_match( '/^(\d{1,2})x(\d{1,2})$/D', $s, $m ) ) {
			$sku[ $v ] = sprintf( '%s-PST-%02d%02d', $kod, $m[1], $m[2] );
		} else {
			return "variasi $v: format '$f' saiz '$s' tidak dikenali";
		}
	}
	return count( array_unique( $sku ) ) === count( $sku ) ? $sku : 'dua variasi sama saiz';
}

/** Tulis SKU (id => SKU) terus pada meta dan jadual carian WooCommerce, tanpa menyimpan semula produk. Pulang bilangan yang berubah. */
function f11_kod_tulis_sku( $sku ) {
	global $wpdb;
	$n = 0;
	update_meta_cache( 'post', array_keys( $sku ) );
	foreach ( $sku as $id => $s ) {
		if ( (string) get_post_meta( $id, '_sku', true ) === $s ) {
			continue;
		}
		update_post_meta( $id, '_sku', $s );
		$wpdb->update( $wpdb->prefix . 'wc_product_meta_lookup', array( 'sku' => $s ), array( 'product_id' => $id ) );
		clean_post_cache( $id );
		++$n;
	}
	return $n;
}

/** Baki kod bentuk lama (SD + 3 nombor tanpa huruf) dalam pangkalan data: jadual => bilangan + contoh. Baca sahaja. */
function f11_kod_imbas() {
	global $wpdb;
	$out = array();
	$tempat = array(
		array( $wpdb->posts, 'ID', array( 'post_title', 'post_content', 'post_excerpt', 'post_name', 'guid' ), "post_type <> 'revision'" ),
		array( $wpdb->postmeta, 'meta_id', array( 'meta_value' ), '1=1' ),
		array( $wpdb->options, 'option_id', array( 'option_value' ), "option_name NOT LIKE '\\_transient%'" ),
		array( $wpdb->terms, 'term_id', array( 'name', 'slug' ), '1=1' ),
		array( $wpdb->prefix . 'wc_product_meta_lookup', 'product_id', array( 'sku' ), '1=1' ),
	);
	foreach ( $tempat as $t ) {
		foreach ( $t[2] as $k ) {
			$nama = "{$t[0]}.$k";
			$tambah = $wpdb->postmeta === $t[0] ? ', meta_key' : ( $wpdb->options === $t[0] ? ', option_name AS meta_key' : '' );
			foreach ( $wpdb->get_results( "SELECT {$t[1]} AS id, $k AS isi $tambah FROM {$t[0]} WHERE {$t[3]} AND $k LIKE '%SD0%'", ARRAY_A ) as $r ) { // phpcs:ignore WordPress.DB.PreparedSQL
				if ( preg_match( '/(?<![A-Za-z0-9])SD0\d\d(?![0-9A-Z])[^"<]{0,40}/', (string) $r['isi'], $m ) ) {
					$kunci = $nama . ( isset( $r['meta_key'] ) ? ':' . $r['meta_key'] : '' );
					$out[ $kunci ]['bilangan'] = ( $out[ $kunci ]['bilangan'] ?? 0 ) + 1;
					if ( count( $out[ $kunci ]['contoh'] ?? array() ) < 3 ) {
						$out[ $kunci ]['contoh'][] = $r['id'] . ': ' . $m[0];
					}
				}
			}
		}
	}
	return $out;
}

/** Semua SKU: id, induk, status, SKU. */
function f11_kod_semua_sku() {
	global $wpdb;
	return $wpdb->get_results( "SELECT p.ID AS id, p.post_parent AS induk, p.post_status AS status, COALESCE(m.meta_value,'') AS sku, COALESCE(l.sku,'') AS carian FROM {$wpdb->posts} p
		LEFT JOIN {$wpdb->postmeta} m ON m.post_id = p.ID AND m.meta_key = '_sku' LEFT JOIN {$wpdb->prefix}wc_product_meta_lookup l ON l.product_id = p.ID
		WHERE p.post_type IN ('product','product_variation') AND p.post_status NOT IN ('trash','auto-draft') ORDER BY p.ID", ARRAY_A );
}

add_action( 'rest_api_init', static function () {
	$boleh = static fn() => current_user_can( 'manage_woocommerce' );
	register_rest_route( 'f11/v1', '/kod', array(
		array(
			'methods'             => 'GET',
			'permission_callback' => $boleh,
			'callback'            => static fn( $req ) => $req['imbas'] ? f11_kod_imbas() : ( $req['sku'] ? f11_kod_semua_sku() : f11_kod_senarai() ),
		),
		array(
			'methods'             => 'POST',
			'permission_callback' => $boleh,
			'callback'            => static function ( $req ) {
				$masuk = $req->get_param( 'baris' );
				if ( ! is_array( $masuk ) || ! $masuk ) {
					return new WP_Error( 'f11_kod', 'baris kosong', array( 'status' => 400 ) );
				}
				$ada = array_column( f11_kod_senarai()['baris'], null, 'id' );
				$milik = array(); // kod => id, selepas perubahan ini.
				foreach ( $ada as $id => $b ) {
					if ( '' !== $b['kod'] ) {
						$milik[ $b['kod'] ] = $id;
					}
				}
				$tulis = array();
				$salah = array();
				foreach ( $masuk as $b ) {
					$id   = is_array( $b ) ? (int) ( $b['id'] ?? 0 ) : 0;
					$slug = is_array( $b ) && is_string( $b['slug'] ?? null ) ? $b['slug'] : '';
					$kod  = is_array( $b ) && is_string( $b['kod'] ?? null ) ? $b['kod'] : '';
					if ( ! isset( $ada[ $id ] ) || $ada[ $id ]['slug'] !== $slug ) {
						$salah[] = "$id $slug: id dan slug tidak sepadan";
					} elseif ( ! preg_match( F11_KOD_BENTUK, $kod ) ) {
						$salah[] = "$id $slug: kod mesti SD + 3 nombor + huruf warna + - + 4 nombor";
					} elseif ( isset( $tulis[ $id ] ) || ( $milik[ $kod ] ?? $id ) !== $id ) {
						$salah[] = "$id $slug: $kod sudah dipakai atau produk disebut dua kali";
					} else {
						$milik[ $kod ] = $id;
						$tulis[ $id ]  = $kod;
					}
				}
				if ( $salah ) {
					return new WP_Error( 'f11_kod', 'Tiada apa-apa ditulis. ' . implode( ' | ', array_slice( $salah, 0, 10 ) ), array( 'status' => 400, 'bilangan' => count( $salah ) ) );
				}
				$sku = array();
				foreach ( $req['sku'] ? $tulis : array() as $id => $kod ) {
					$s = f11_kod_sku( $id, $kod );
					if ( is_string( $s ) ) {
						$salah[] = "$id $kod: $s";
					} else {
						$sku += $s;
					}
				}
				if ( $sku ) {
					$pemilik = array_column( array_filter( f11_kod_semua_sku(), static fn( $b ) => '' !== $b['sku'] ), 'id', 'sku' );
					foreach ( $sku as $id => $s ) {
						if ( isset( $pemilik[ $s ] ) && (int) $pemilik[ $s ] !== $id ) {
							$salah[] = "$id: SKU $s sudah dipakai {$pemilik[ $s ]}";
						}
					}
				}
				if ( $salah ) {
					return new WP_Error( 'f11_kod', 'Tiada apa-apa ditulis. ' . implode( ' | ', array_slice( $salah, 0, 10 ) ), array( 'status' => 400, 'bilangan' => count( $salah ) ) );
				}
				$produk = array_keys( $tulis );
				$n_sku  = f11_kod_tulis_sku( $sku );
				if ( $n_sku ) {
					foreach ( $produk as $id ) {
						wc_delete_product_transients( $id );
						if ( 'publish' === $ada[ $id ]['status'] ) {
							do_action( 'litespeed_purge_post', $id );
						}
					}
				}
				$tulis = array_filter( $tulis, static fn( $kod, $id ) => $ada[ $id ]['kod'] !== $kod, ARRAY_FILTER_USE_BOTH );
				update_meta_cache( 'post', array_keys( $tulis ) );
				foreach ( $tulis as $id => $kod ) {
					update_post_meta( $id, F11_KOD, $kod );
				}
				return array( 'ditulis' => count( $tulis ), 'sama' => count( $masuk ) - count( $tulis ), 'sku' => $n_sku );
			},
		),
	) );
} );

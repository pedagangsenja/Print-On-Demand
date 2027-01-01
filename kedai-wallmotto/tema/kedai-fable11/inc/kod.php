<?php
/**
 * v0.11.87 (Azim 1 Jan 2027, "ya"): kod produk kita (SEED-BARIS, cth SD013-0007) pada setiap produk, untuk dilihat dan dicari dalam wp-admin SAHAJA.
 *
 * Disimpan sebagai meta tersorok `_f11_kod` pada produk induk. SKU variasi TIDAK disentuh: SKU itu milik Printify dan memadankan pesanan.
 * Kod tidak dicetak di mana-mana halaman kedai, schema atau Store API.
 * REST f11/v1/kod (pentadbir): GET = senarai produk + kod + cap jari semua SKU; POST {"baris":[{"id":1,"slug":"x","kod":"SD013-0007"}]} = isi
 * banyak produk dalam satu permintaan. Satu baris salah = tiada apa-apa ditulis. Produk baharu mendapat kod daripada produk/tambah_produk.py.
 */
defined( 'ABSPATH' ) || exit;

define( 'F11_KOD', '_f11_kod' );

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

/** Kotak carian produk wp-admin: SD013 (satu seed), SD013-0007 (satu produk) atau SD013-0007-M1707 (kod mockup produk itu). */
add_filter( 'woocommerce_product_pre_search_products', static function ( $hasil, $cari, $jenis = '', $variasi = false, $semua = false, $had = null ) {
	if ( is_array( $hasil ) || ! preg_match( '/^\s*(SD\d{3})(-\d{0,4})?(-M\d*)?\s*$/iD', (string) $cari, $m ) || ! current_user_can( 'edit_products' ) ) {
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

add_action( 'rest_api_init', static function () {
	$boleh = static fn() => current_user_can( 'manage_woocommerce' );
	register_rest_route( 'f11/v1', '/kod', array(
		array(
			'methods'             => 'GET',
			'permission_callback' => $boleh,
			'callback'            => 'f11_kod_senarai',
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
					} elseif ( ! preg_match( '/^SD\d{3}-\d{4}$/D', $kod ) ) {
						$salah[] = "$id $slug: kod mesti SD + 3 nombor + - + 4 nombor";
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
				$tulis = array_filter( $tulis, static fn( $kod, $id ) => $ada[ $id ]['kod'] !== $kod, ARRAY_FILTER_USE_BOTH );
				update_meta_cache( 'post', array_keys( $tulis ) );
				foreach ( $tulis as $id => $kod ) {
					update_post_meta( $id, F11_KOD, $kod );
				}
				return array( 'ditulis' => count( $tulis ), 'sama' => count( $masuk ) - count( $tulis ) );
			},
		),
	) );
} );

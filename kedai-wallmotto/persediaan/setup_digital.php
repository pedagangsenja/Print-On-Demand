<?php
/**
 * Langkah 5: fail digital CONTOH + tetapan muat turun WooCommerce + alat ujian (bayaran ujian, emel ke fail).
 * Guna: php setup_digital.php   (boleh diulang)
 *
 * Laman sebenar: fail jualan datang daripada Gudang dan disimpan di storan awan; skrip ini hanya untuk laman ujian.
 */
require_once '/wordpress/wp-load.php';
wp_set_current_user( 1 );
if ( ! class_exists( 'WooCommerce' ) ) {
	echo ( "WooCommerce belum aktif\n" );
	exit( 1 );
}

// 1. Alat ujian sebagai mu-plugin (bayaran ujian terus "dibayar"; emel ditulis ke fail).
$mu = WP_CONTENT_DIR . '/mu-plugins';
wp_mkdir_p( $mu );
copy( __DIR__ . '/f11-test-tools.php', $mu . '/f11-test-tools.php' );

// 2. Tetapan muat turun: tanpa log masuk, akses sebaik bayaran diterima, fail dihantar oleh PHP (bukan pautan terus).
foreach (
	array(
		'woocommerce_file_download_method'                => 'force',
		'woocommerce_downloads_require_login'             => 'no',
		'woocommerce_downloads_grant_access_after_payment' => 'yes',
		'woocommerce_downloads_add_hash_to_filename'      => 'no',
		'woocommerce_downloads_count_partial'             => 'no',
	) as $k => $v
) {
	update_option( $k, $v );
}

// 3. Lima fail + ZIP bagi setiap produk; dilampirkan pada variasi "Digital download".
$up    = wp_upload_dir();
$names = array(
	'2x3-ratio-up-to-24x36in' => '2:3 ratio, prints up to 24×36 in',
	'3x4-ratio-up-to-18x24in' => '3:4 ratio, prints up to 18×24 in',
	'4x5-ratio-up-to-16x20in' => '4:5 ratio, prints 8×10 and 16×20 in',
	'11x14in'                 => '11×14 in',
	'a-sizes-up-to-a1'        => 'A sizes, prints up to A1',
);
$n     = 0;
foreach ( wc_get_products( array( 'type' => 'variable', 'limit' => -1, 'status' => 'publish' ) ) as $p ) {
	$slug = $p->get_slug();
	$dir  = $up['basedir'] . '/woocommerce_uploads/f11-sample/' . $slug;
	$url  = $up['baseurl'] . '/woocommerce_uploads/f11-sample/' . $slug;
	// Fail contoh kecil sudah dijana (persediaan/digital/<slug>/); salin ke folder muat turun Woo yang dilindungi.
	wp_mkdir_p( $dir );
	foreach ( glob( __DIR__ . '/digital/' . $slug . '/*' ) as $src ) {
		copy( $src, $dir . '/' . basename( $src ) );
	}
	echo $slug, ': ', count( glob( $dir . '/*' ) ), " fail\n";
	foreach ( $p->get_children() as $vid ) {
		$v = wc_get_product( $vid );
		if ( ! $v || ! $v->is_downloadable() ) {
			continue;
		}
		$dl = array();
		foreach ( $names as $suffix => $label ) {
			$d = new WC_Product_Download();
			$d->set_id( md5( $slug . $suffix ) );
			$d->set_name( $label );
			$d->set_file( $url . '/' . $slug . '-' . $suffix . '.jpg' );
			$dl[ $d->get_id() ] = $d;
		}
		$z = new WC_Product_Download();
		$z->set_id( md5( $slug . 'zip' ) );
		$z->set_name( 'All 5 files (ZIP)' );
		$z->set_file( $url . '/' . $slug . '-all-5-files.zip' );
		$dl[ $z->get_id() ] = $z;
		try {
			$v->set_downloads( $dl );
			$v->set_download_limit( -1 );
			$v->set_download_expiry( -1 );
			$v->save();
			++$n;
		} catch ( Exception $e ) {
			echo 'RALAT ', $slug, ': ', $e->getMessage(), "\n";
		}
	}
}
echo "Variasi digital dengan fail: $n\n";

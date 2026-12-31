<?php
/**
 * Fail digital dijana selepas bayaran disahkan (Azim 25 Dis 2026), supaya kedai tidak menyimpan JPG dan ZIP penuh.
 *
 * Yang disimpan: fail induk (PNG tanpa kehilangan, ~2 MB setiap design) dalam woocommerce_uploads/wm-digital/<kod>/induk/<slug>/
 * bersama rekod.json (saiz + sha256 yang lulus QC). JPG dan ZIP dijana ke .../<kod>/jana/<slug>/:
 *   1. di latar belakang sejurus pesanan dibayar, dan
 *   2. semasa pautan muat turun diklik jika fail belum ada (WooCommerce sudah sahkan bayaran sebelum langkah ini).
 * Fail jana yang tidak diguna 30 hari dipadam setiap hari. Pautan pembeli kekal: klik seterusnya menjana semula.
 * Fail induk yang rosak atau hasil yang tidak sama dengan induk TIDAK dihantar; emel amaran dihantar kepada pentadbir.
 */
defined( 'ABSPATH' ) || exit;

define( 'F11_DG_HARI', 30 );

/** Folder asas. Kod rawak menjadikan alamat tidak boleh diteka walaupun .htaccess tidak dipatuhi pelayan. */
function f11_dg_asas() {
	$kod = (string) get_option( 'f11_dg_kod', '' );
	if ( '' === $kod ) {
		add_option( 'f11_dg_kod', strtolower( wp_generate_password( 16, false ) ), '', false );
		$kod = (string) get_option( 'f11_dg_kod' );
	}
	$up = wp_upload_dir( null, false );
	return array(
		'dir' => $up['basedir'] . '/woocommerce_uploads/wm-digital/' . $kod,
		'url' => $up['baseurl'] . '/woocommerce_uploads/wm-digital/' . $kod,
	);
}

/** Rekod design (fail induk, saiz, sha256), atau null jika design ini tiada fail induk. */
function f11_dg_rekod( $slug ) {
	$f = f11_dg_asas()['dir'] . '/induk/' . $slug . '/rekod.json';
	$r = is_file( $f ) ? json_decode( (string) file_get_contents( $f ), true ) : null;
	return is_array( $r ) && ! empty( $r['fail'] ) && ! empty( $r['zip'] ) ? $r : null;
}

/** Alamat muat turun -> array( slug, nama fail ), atau null jika bukan fail jana. */
function f11_dg_pecah( $url ) {
	$pre = '/woocommerce_uploads/wm-digital/' . basename( f11_dg_asas()['dir'] ) . '/jana/';
	$pos = strpos( (string) $url, $pre );
	if ( false === $pos || ! preg_match( '#^([a-z0-9-]+)/([a-z0-9-]+\.(?:jpg|zip))$#', substr( $url, $pos + strlen( $pre ) ), $m ) ) {
		return null;
	}
	return array( $m[1], $m[2] );
}

/** Buang ulasan GD dan masukkan profil warna sRGB selepas pengepala JFIF. */
function f11_dg_profil( $jpg, $icc ) {
	$n   = strlen( $jpg );
	$pos = 2;
	$out = "\xFF\xD8";
	$ada = false;
	while ( $pos + 4 <= $n && "\xFF" === $jpg[ $pos ] ) {
		$t = ord( $jpg[ $pos + 1 ] );
		if ( 0xE0 !== $t && 0xFE !== $t ) {
			break;
		}
		$len = unpack( 'n', substr( $jpg, $pos + 2, 2 ) )[1] + 2;
		if ( 0xE0 === $t ) {
			$out .= substr( $jpg, $pos, $len );
			$ada  = true;
		}
		$pos += $len;
	}
	if ( ! $ada ) {
		throw new RuntimeException( 'JPG tanpa pengepala JFIF' );
	}
	return $out . "\xFF\xE2" . pack( 'n', strlen( $icc ) + 16 ) . "ICC_PROFILE\0\x01\x01" . $icc . substr( $jpg, $pos );
}

/** Banding hasil dengan induk pada ~5,000 titik. Berhenti jika purata beza lebih 1.5 daripada 255. */
function f11_dg_banding( $im, $fail, $w, $h ) {
	$uk = getimagesize( $fail );
	if ( ! $uk || $uk[0] !== $w || $uk[1] !== $h ) {
		throw new RuntimeException( 'saiz JPG salah' );
	}
	$j = imagecreatefromjpeg( $fail );
	if ( ! $j ) {
		throw new RuntimeException( 'JPG tidak boleh dibuka' );
	}
	$beza = 0;
	$n    = 0;
	for ( $b = 0; $b < 90; $b++ ) {
		for ( $a = 0; $a < 60; $a++ ) {
			$x = (int) ( ( $a + .5 ) * $w / 60 );
			$y = (int) ( ( $b + .5 ) * $h / 90 );
			$p = imagecolorsforindex( $im, imagecolorat( $im, $x, $y ) );
			$q = imagecolorat( $j, $x, $y );
			$beza += abs( $p['red'] - ( ( $q >> 16 ) & 255 ) ) + abs( $p['green'] - ( ( $q >> 8 ) & 255 ) ) + abs( $p['blue'] - ( $q & 255 ) );
			$n    += 3;
		}
	}
	unset( $j );
	if ( $beza / $n > 1.5 ) {
		throw new RuntimeException( sprintf( 'JPG tidak sama dengan induk (beza %.2f)', $beza / $n ) );
	}
}

/** Jana satu JPG daripada fail induk. */
function f11_dg_jpg( $slug, $nama, $f, $ke ) {
	$induk = f11_dg_asas()['dir'] . '/induk/' . $slug . '/' . $f['induk'];
	if ( ! is_file( $induk ) || ! hash_equals( $f['sha256'], (string) hash_file( 'sha256', $induk ) ) ) {
		throw new RuntimeException( 'fail induk hilang atau berubah: ' . $f['induk'] );
	}
	if ( 'jpg' === pathinfo( $induk, PATHINFO_EXTENSION ) ) { // Design bertekstur: induk sudah JPG jualan.
		if ( ! copy( $induk, $ke ) ) {
			throw new RuntimeException( 'tidak boleh menyalin induk' );
		}
		return;
	}
	$im = imagecreatefrompng( $induk );
	if ( ! $im || imagesx( $im ) !== $f['w'] || imagesy( $im ) !== $f['h'] ) {
		throw new RuntimeException( 'fail induk tidak boleh dibuka: ' . $f['induk'] );
	}
	imageresolution( $im, 300, 300 );
	if ( ! imagejpeg( $im, $ke, 95 ) ) {
		throw new RuntimeException( 'JPG tidak boleh ditulis' );
	}
	$icc = (string) file_get_contents( get_stylesheet_directory() . '/assets/srgb.icc' );
	$jpg = f11_dg_profil( (string) file_get_contents( $ke ), $icc );
	if ( '' === $icc || strlen( $jpg ) !== file_put_contents( $ke, $jpg ) ) {
		throw new RuntimeException( 'JPG tidak lengkap ditulis (ruang penuh?)' );
	}
	unset( $jpg );
	f11_dg_banding( $im, $ke, $f['w'], $f['h'] );
}

/** Jana ZIP: semua JPG design + panduan cetak. */
function f11_dg_zip( $slug, $r, $ke ) {
	$panduan = wp_upload_dir( null, false )['basedir'] . '/' . ltrim( (string) $r['panduan'], '/' );
	if ( false !== strpos( $r['panduan'], '..' ) || ! is_file( $panduan ) ) {
		throw new RuntimeException( 'panduan cetak PDF hilang' );
	}
	$isi = array( 'Start-here-printing-guide.pdf' => $panduan );
	foreach ( array_keys( $r['fail'] ) as $nama ) {
		$isi[ $nama ] = f11_dg_sedia( $slug, $nama );
	}
	$z = new ZipArchive();
	if ( true !== $z->open( $ke, ZipArchive::CREATE | ZipArchive::OVERWRITE ) ) {
		throw new RuntimeException( 'ZIP tidak boleh dibuat' );
	}
	foreach ( $isi as $nama => $fail ) {
		$z->addFile( $fail, $slug . '/' . $nama );
		$z->setCompressionName( $slug . '/' . $nama, ZipArchive::CM_STORE );
	}
	if ( ! $z->close() ) {
		throw new RuntimeException( 'ZIP tidak lengkap ditulis (ruang penuh?)' );
	}
}

/**
 * Pastikan fail wujud; jana jika belum ada. Pulangkan laluan fail.
 * Kunci setiap fail: dua klik serentak tidak menjana dua kali, dan pembeli tidak pernah menerima fail separuh siap.
 */
function f11_dg_sedia( $slug, $nama ) {
	$r = f11_dg_rekod( $slug );
	if ( ! $r || ( $nama !== $r['zip'] && empty( $r['fail'][ $nama ] ) ) ) {
		throw new RuntimeException( 'tiada rekod untuk ' . $slug . '/' . $nama );
	}
	$dir  = f11_dg_asas()['dir'] . '/jana/' . $slug;
	$path = $dir . '/' . $nama;
	if ( ! wp_mkdir_p( $dir ) ) {
		throw new RuntimeException( 'folder jana tidak boleh dibuat' );
	}
	$kunci = fopen( $path . '.kunci', 'c' );
	if ( ! $kunci || ! flock( $kunci, LOCK_EX ) ) {
		throw new RuntimeException( 'kunci fail gagal' );
	}
	$tmp = $path . '.tmp';
	try {
		clearstatcache( true, $path );
		if ( ! is_file( $path ) ) {
			wp_raise_memory_limit( 'image' );
			if ( function_exists( 'set_time_limit' ) ) {
				set_time_limit( 300 );
			}
			if ( $nama === $r['zip'] ) {
				f11_dg_zip( $slug, $r, $tmp );
			} else {
				f11_dg_jpg( $slug, $nama, $r['fail'][ $nama ], $tmp );
			}
			if ( ! rename( $tmp, $path ) ) {
				throw new RuntimeException( 'fail siap tidak boleh dinamakan' );
			}
		}
		touch( $path ); // Tarikh guna terakhir, untuk pembersihan.
	} finally {
		if ( is_file( $tmp ) ) {
			wp_delete_file( $tmp );
		}
		flock( $kunci, LOCK_UN );
		fclose( $kunci );
	}
	return $path;
}

/** Catat kegagalan dan emel pentadbir (sekali sejam bagi setiap design). */
function f11_dg_amaran( $slug, $mesej, $order_id = 0 ) {
	wc_get_logger()->error( $slug . ': ' . $mesej . ( $order_id ? ' (pesanan ' . $order_id . ')' : '' ), array( 'source' => 'f11-digital' ) );
	$k = 'f11_dg_amaran_' . md5( $slug . '|' . $order_id );
	if ( get_transient( $k ) ) {
		return;
	}
	set_transient( $k, 1, HOUR_IN_SECONDS );
	wp_mail(
		get_option( 'admin_email' ),
		'Wallmotto: fail digital gagal dijana (' . $slug . ')',
		'Design: ' . $slug . "\n" . ( $order_id ? 'Pesanan: #' . $order_id . "\n" : '' ) . 'Sebab: ' . $mesej . "\n\n" . ( $order_id ? 'Pembeli ini sudah membayar tetapi belum dapat fail. ' : '' ) . 'Sistem akan cuba lagi bila pautan diklik semula.'
	);
}

/** Klik muat turun: WooCommerce sudah sahkan pesanan dibayar. Jana fail jika belum ada. */
add_action(
	'woocommerce_download_product',
	static function ( $email, $order_key, $product_id, $user_id, $download_id, $order_id ) {
		$p = wc_get_product( $product_id );
		$d = $p ? f11_dg_pecah( $p->get_file_download_path( $download_id ) ) : null;
		if ( ! $d ) {
			return;
		}
		try {
			f11_dg_sedia( $d[0], $d[1] );
		} catch ( Throwable $e ) {
			f11_dg_amaran( $d[0], $e->getMessage(), $order_id );
			wp_die(
				'<h1>Your file needs a few more minutes</h1><p>Your payment went through and your order is safe. Please try the same link again in a few minutes. If it still does not open, write to <a href="mailto:hello@wallmotto.com">hello@wallmotto.com</a> with order #' . absint( $order_id ) . ' and we will send your files.</p>',
				'Your file needs a few more minutes',
				array( 'response' => 503, 'back_link' => true )
			);
		}
	},
	10,
	6
);

/** Design (slug) yang ada fail jana dalam satu pesanan. */
function f11_dg_pesanan( $order ) {
	$out = array();
	foreach ( $order ? $order->get_items() : array() as $item ) {
		$p = $item->get_product();
		foreach ( $p && $p->is_downloadable() ? $p->get_downloads() : array() as $f ) {
			$d = f11_dg_pecah( $f->get_file() );
			if ( $d ) {
				$out[ $d[0] ] = $d[0];
			}
		}
	}
	return array_values( $out );
}

/** Pesanan dibayar: jana fail di latar belakang supaya klik pertama pembeli terus dapat fail. */
function f11_dg_jadual( $order_id ) {
	$order = wc_get_order( $order_id );
	if ( ! $order || ! $order->is_paid() || ! function_exists( 'as_enqueue_async_action' ) ) {
		return;
	}
	foreach ( f11_dg_pesanan( $order ) as $slug ) {
		if ( ! as_has_scheduled_action( 'f11_dg_jana', array( $slug, (int) $order_id ), 'f11-digital' ) ) {
			as_enqueue_async_action( 'f11_dg_jana', array( $slug, (int) $order_id ), 'f11-digital' );
		}
	}
}
add_action( 'woocommerce_payment_complete', 'f11_dg_jadual', 20 );
add_action( 'woocommerce_order_status_processing', 'f11_dg_jadual', 20 );
add_action( 'woocommerce_order_status_completed', 'f11_dg_jadual', 20 );

add_action(
	'f11_dg_jana',
	static function ( $slug, $order_id = 0 ) {
		try {
			$r = f11_dg_rekod( $slug );
			f11_dg_sedia( $slug, $r ? $r['zip'] : '' ); // ZIP memerlukan semua JPG, jadi semuanya dijana.
		} catch ( Throwable $e ) {
			f11_dg_amaran( $slug, $e->getMessage(), $order_id );
		}
	},
	10,
	2
);

/** Setiap hari: padam fail jana yang lama tidak diguna, dan semak fail induk masih sama dengan yang lulus QC. */
function f11_dg_harian() {
	$asas  = f11_dg_asas()['dir'];
	$padam = 0;
	foreach ( (array) glob( $asas . '/jana/*/*' ) as $f ) {
		if ( is_file( $f ) && filemtime( $f ) < time() - F11_DG_HARI * DAY_IN_SECONDS ) {
			wp_delete_file( $f );
			++$padam;
		}
	}
	foreach ( (array) glob( $asas . '/induk/*', GLOB_ONLYDIR ) as $d ) {
		$slug  = basename( $d );
		// sha256 penuh = baca semua fail (48-89 s bila 550 design); jadi sepertujuh design sehari, setiap design seminggu sekali. Penjana tetap menyemak sha256 sebelum menghantar.
		$rosak = f11_dg_semak( $slug, abs( crc32( $slug ) ) % 7 === (int) gmdate( 'w' ) );
		if ( $rosak ) {
			f11_dg_amaran( $slug, 'fail induk hilang atau berubah: ' . implode( ', ', $rosak ) );
		}
	}
	return $padam;
}
add_action( 'f11_dg_harian', 'f11_dg_harian' );
add_action(
	'init',
	static function () {
		if ( ! wp_next_scheduled( 'f11_dg_harian' ) ) {
			wp_schedule_event( time() + HOUR_IN_SECONDS, 'daily', 'f11_dg_harian' );
		}
	}
);

/** Senarai fail induk yang tidak sepadan dengan rekod. $penuh = false: fail wujud dan tidak kosong sahaja (tidak membaca isi fail). */
function f11_dg_semak( $slug, $penuh = true ) {
	$r = f11_dg_rekod( $slug );
	if ( ! $r ) {
		return array( 'rekod.json' );
	}
	$out = array();
	foreach ( $r['fail'] as $f ) {
		$p = f11_dg_asas()['dir'] . '/induk/' . $slug . '/' . $f['induk'];
		if ( ! is_file( $p ) || ! filesize( $p ) || ( $penuh && ! hash_equals( $f['sha256'], (string) hash_file( 'sha256', $p ) ) ) ) {
			$out[] = $f['induk'];
		}
	}
	return $out;
}

/**
 * REST pentadbir:
 * PUT  f11/v1/digital/<slug>/<fail>  badan = fail induk (png / jpg) atau rekod.json; pengepala X-Sha256 wajib.
 * GET  f11/v1/digital                senarai design, status induk (semakan ringan), fail jana, alamat muat turun.
 * GET  f11/v1/digital?slug=a,b       design itu sahaja (paling banyak 20), dengan semakan sha256 penuh.
 *      Jangan pulangkan sha256 penuh untuk SEMUA design: itu punca Hostinger menyekat laman 31 Dis 2026.
 * POST f11/v1/digital/<slug>         jana sekarang (ujian); pulangkan masa dan memori.
 * DELETE f11/v1/digital/<slug>       padam fail jana sahaja (induk kekal).
 */
add_action(
	'rest_api_init',
	static function () {
		$boleh = static fn() => current_user_can( 'manage_woocommerce' ) && current_user_can( 'upload_files' );
		register_rest_route(
			'f11/v1',
			'/digital',
			array(
				'methods'             => 'GET',
				'permission_callback' => $boleh,
				'callback'            => static function ( $req ) {
					$a     = f11_dg_asas();
					$out   = array();
					$pilih = array_slice( array_filter( explode( ',', (string) $req->get_param( 'slug' ) ) ), 0, 20 );
					foreach ( (array) glob( $a['dir'] . '/induk/*', GLOB_ONLYDIR ) as $d ) {
						$slug = basename( $d );
						if ( $pilih && ! in_array( $slug, $pilih, true ) ) {
							continue;
						}
						$r    = f11_dg_rekod( $slug );
						$jana = array();
						foreach ( (array) glob( $a['dir'] . '/jana/' . $slug . '/*.{jpg,zip}', GLOB_BRACE ) as $f ) {
							$jana[ basename( $f ) ] = filesize( $f );
						}
						$out[ $slug ] = array(
							'rosak' => f11_dg_semak( $slug, (bool) $pilih ),
							'induk' => array_sum( array_map( 'filesize', (array) glob( $d . '/*' ) ) ),
							'jana'  => (object) $jana,
							'url'   => $r ? array_map( static fn( $n ) => $a['url'] . '/jana/' . $slug . '/' . $n, array_merge( array_keys( $r['fail'] ), array( $r['zip'] ) ) ) : array(),
						);
					}
					return array( 'memori' => ini_get( 'memory_limit' ), 'gd' => function_exists( 'imagecreatefrompng' ), 'zip' => class_exists( 'ZipArchive' ), 'kerja_menunggu' => count( as_get_scheduled_actions( array( 'hook' => 'f11_dg_jana', 'status' => 'pending', 'per_page' => 50 ), 'ids' ) ), 'design' => (object) $out );
				},
			)
		);
		register_rest_route(
			'f11/v1',
			'/digital/(?P<slug>[a-z0-9-]+)',
			array(
				array(
					'methods'             => 'POST',
					'permission_callback' => $boleh,
					'callback'            => static function ( $req ) {
						$t = microtime( true );
						try {
							$r = f11_dg_rekod( $req['slug'] );
							$p = f11_dg_sedia( $req['slug'], $req['nama'] ? sanitize_file_name( $req['nama'] ) : ( $r ? $r['zip'] : '' ) );
						} catch ( Throwable $e ) {
							return new WP_Error( 'f11_digital', $e->getMessage(), array( 'status' => 500 ) );
						}
						return array( 'fail' => basename( $p ), 'bait' => filesize( $p ), 'saat' => round( microtime( true ) - $t, 1 ), 'memori_mb' => round( memory_get_peak_usage( true ) / 1048576 ) );
					},
				),
				array(
					'methods'             => 'DELETE',
					'permission_callback' => $boleh,
					'callback'            => static function ( $req ) {
						$n = 0;
						foreach ( (array) glob( f11_dg_asas()['dir'] . '/jana/' . $req['slug'] . '/*.{jpg,zip}', GLOB_BRACE ) as $f ) {
							wp_delete_file( $f );
							++$n;
						}
						return array( 'dipadam' => $n );
					},
				),
			)
		);
		register_rest_route(
			'f11/v1',
			'/digital/(?P<slug>[a-z0-9-]+)/(?P<fail>[a-z0-9-]+\.(?:png|jpg|json))',
			array(
				'methods'             => 'PUT',
				'permission_callback' => $boleh,
				'callback'            => static function ( $req ) {
					$b = (string) $req->get_body();
					if ( '' === $b || ! hash_equals( hash( 'sha256', $b ), strtolower( (string) $req->get_header( 'x_sha256' ) ) ) ) {
						return new WP_Error( 'f11_digital', 'sha256 tidak sepadan.', array( 'status' => 400 ) );
					}
					$asas = f11_dg_asas()['dir'];
					$dir  = $asas . '/induk/' . $req['slug'];
					wp_mkdir_p( $dir );
					foreach ( array( dirname( $asas ), $asas ) as $d ) {
						if ( ! is_file( $d . '/index.html' ) ) {
							file_put_contents( $d . '/index.html', '' );
						}
					}
					$ke = $dir . '/' . $req['fail'];
					if ( strlen( $b ) !== file_put_contents( $ke . '.tmp', $b ) || ! rename( $ke . '.tmp', $ke ) ) {
						return new WP_Error( 'f11_digital', 'Fail tidak boleh ditulis.', array( 'status' => 500 ) );
					}
					return array( 'fail' => $req['fail'], 'bait' => strlen( $b ) );
				},
			)
		);
	}
);

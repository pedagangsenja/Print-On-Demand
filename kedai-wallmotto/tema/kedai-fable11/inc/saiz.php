<?php
/**
 * v0.11.83 (Azim 31 Dis 2026): selepas pembeli pilih satu saiz, papar poster saiz ITU sahaja dengan bentuk dan ruang tepi sebenar.
 *
 * Gambar dibuat oleh kedai sendiri daripada fail induk (inc/digital.php; susunan yang sama dengan fail cetak), jadi tiada muat naik
 * dan tiada baris media baharu: 4 fail WebP kecil setiap design (tinggi 1200 px) dalam uploads/f11-saiz/<slug>/.
 * 8x10 dan 16x20 berkongsi satu bentuk (4:5). Nama fail membawa sha induk, jadi design yang ditukar mendapat alamat baharu
 * (Cloudflare menyimpan gambar 1 tahun).
 */
defined( 'ABSPATH' ) || exit;

define( 'F11_SZ_TINGGI', 1200 );

/** Saiz jualan -> fail induk nisbah itu (tanpa sambungan). */
function f11_sz_nisbah() {
	return array( '8x10' => '4x5', '11x14' => '11x14', '16x20' => '4x5', '18x24' => '3x4', '24x36' => '2x3' );
}

/** Fail induk yang diperlukan: nisbah -> array( fail, sha256 ). Kosong jika tidak lengkap 4. */
function f11_sz_induk( $slug ) {
	$r   = f11_dg_rekod( $slug );
	$out = array();
	foreach ( $r ? $r['fail'] : array() as $f ) {
		$n = pathinfo( $f['induk'], PATHINFO_FILENAME );
		if ( in_array( $n, f11_sz_nisbah(), true ) ) {
			$out[ $n ] = array( $f['induk'], $f['sha256'] );
		}
	}
	return 4 === count( $out ) ? $out : array();
}

/** Gambar setiap saiz untuk halaman produk: saiz => array( url, w, h ), atau kosong jika belum dijana. */
function f11_size_views( $product ) {
	$m = get_post_meta( $product->get_id(), '_f11_saiz', true );
	if ( ! is_array( $m ) || 4 !== count( $m ) ) {
		return array();
	}
	$url = wp_upload_dir( null, false )['baseurl'] . '/f11-saiz/' . $product->get_slug() . '/';
	$out = array();
	foreach ( f11_sz_nisbah() as $z => $n ) {
		if ( empty( $m[ $n ]['f'] ) ) {
			return array();
		}
		$out[ $z ] = array( 'url' => $url . $m[ $n ]['f'], 'w' => (int) $m[ $n ]['w'], 'h' => (int) $m[ $n ]['h'] );
	}
	return $out;
}

/** Gambar sudah sepadan dengan fail induk semasa? */
function f11_sz_segar( $pid, $slug ) {
	$m = get_post_meta( $pid, '_f11_saiz', true );
	foreach ( f11_sz_induk( $slug ) as $n => $f ) {
		if ( ! is_array( $m ) || empty( $m[ $n ]['s'] ) || $m[ $n ]['s'] !== $f[1] ) {
			return false;
		}
	}
	return is_array( $m );
}

/** Jana 4 gambar satu produk. Nisbah hasil disemak dengan saiz jualan (had 0.5%); gagal = tiada apa berubah. */
function f11_sz_jana( $pid ) {
	$slug  = (string) get_post_field( 'post_name', $pid );
	$induk = '' !== $slug ? f11_sz_induk( $slug ) : array();
	if ( ! $induk ) {
		throw new RuntimeException( 'tiada fail induk lengkap: ' . $slug );
	}
	wp_raise_memory_limit( 'image' );
	$dir = wp_upload_dir( null, false )['basedir'] . '/f11-saiz/' . $slug;
	wp_mkdir_p( $dir );
	$had = array();
	foreach ( f11_sz_nisbah() as $z => $n ) {
		$had[ $n ] = f11_sizes()[ $z ]['w'] / f11_sizes()[ $z ]['h'];
	}
	$m = array();
	foreach ( $induk as $n => $f ) {
		$p = f11_dg_asas()['dir'] . '/induk/' . $slug . '/' . $f[0];
		if ( ! is_file( $p ) || ! hash_equals( $f[1], (string) hash_file( 'sha256', $p ) ) ) {
			throw new RuntimeException( 'fail induk hilang atau berubah: ' . $f[0] );
		}
		$im = 'jpg' === pathinfo( $p, PATHINFO_EXTENSION ) ? imagecreatefromjpeg( $p ) : imagecreatefrompng( $p );
		if ( ! $im ) {
			throw new RuntimeException( 'fail induk tidak boleh dibuka: ' . $f[0] );
		}
		$w = imagesx( $im );
		$h = imagesy( $im );
		if ( abs( $w / $h / $had[ $n ] - 1 ) > .005 ) {
			throw new RuntimeException( 'nisbah fail induk salah: ' . $f[0] );
		}
		$tw = (int) round( F11_SZ_TINGGI * $had[ $n ] );
		$t  = imagecreatetruecolor( $tw, F11_SZ_TINGGI );
		imagecopyresampled( $t, $im, 0, 0, 0, 0, $tw, F11_SZ_TINGGI, $w, $h );
		unset( $im );
		$nama = $slug . '-' . $n . '-' . substr( $f[1], 0, 10 ) . '.webp';
		if ( ! imagewebp( $t, $dir . '/' . $nama, 86 ) || ! filesize( $dir . '/' . $nama ) ) {
			throw new RuntimeException( 'gambar tidak boleh ditulis: ' . $nama );
		}
		unset( $t );
		$m[ $n ] = array( 'f' => $nama, 'w' => $tw, 'h' => F11_SZ_TINGGI, 's' => $f[1] );
	}
	update_post_meta( $pid, '_f11_saiz', $m );
	$pakai = array_column( $m, 'f' );
	foreach ( (array) glob( $dir . '/*.webp' ) as $f ) { // gambar design lama; halaman dalam cache dibuang dahulu
		if ( ! in_array( basename( $f ), $pakai, true ) ) {
			wp_delete_file( $f );
		}
	}
	do_action( 'litespeed_purge_post', $pid );
	return $m;
}

add_action(
	'f11_sz_jana',
	static function ( $pid ) {
		try {
			f11_sz_jana( (int) $pid );
		} catch ( Throwable $e ) { // halaman kekal tanpa gambar saiz; cuba lagi esok
			error_log( 'f11_sz_jana ' . $pid . ': ' . $e->getMessage() ); // phpcs:ignore
		}
	}
);

/** Produk baharu diterbitkan: jana di latar, tidak dalam permintaan terbit itu sendiri. */
add_action(
	'transition_post_status',
	static function ( $baru, $lama, $post ) {
		if ( 'publish' === $baru && 'publish' !== $lama && 'product' === $post->post_type && function_exists( 'as_enqueue_async_action' ) ) {
			as_enqueue_async_action( 'f11_sz_jana', array( $post->ID ), 'f11', true );
		}
	},
	10,
	3
);

/** Harian: produk live yang belum ada gambar, atau induknya sudah ditukar. Paling banyak 20 sehari, selang 1 minit (beban Hostinger). */
add_action(
	'f11_dg_harian',
	static function () {
		$i = 0;
		foreach ( wc_get_products( array( 'status' => 'publish', 'type' => 'variable', 'limit' => -1, 'return' => 'ids' ) ) as $pid ) {
			$slug = (string) get_post_field( 'post_name', $pid );
			if ( $i < 20 && f11_sz_induk( $slug ) && ! f11_sz_segar( $pid, $slug ) ) {
				as_schedule_single_action( time() + 60 * ++$i, 'f11_sz_jana', array( $pid ), 'f11', true );
			}
		}
	},
	20
);

/** REST pentadbir: GET f11/v1/saiz = produk live + status; POST f11/v1/saiz/<slug> = jana satu produk sekarang. */
add_action(
	'rest_api_init',
	static function () {
		$boleh = static fn() => current_user_can( 'manage_woocommerce' ) && current_user_can( 'upload_files' );
		register_rest_route(
			'f11/v1',
			'/saiz',
			array(
				'methods'             => 'GET',
				'permission_callback' => $boleh,
				'callback'            => static function () {
					$out = array();
					foreach ( wc_get_products( array( 'status' => 'publish', 'type' => 'variable', 'limit' => -1, 'return' => 'ids' ) ) as $pid ) {
						$slug         = (string) get_post_field( 'post_name', $pid );
						$out[ $slug ] = array( 'induk' => (bool) f11_sz_induk( $slug ), 'segar' => f11_sz_segar( $pid, $slug ) );
					}
					return $out;
				},
			)
		);
		register_rest_route(
			'f11/v1',
			'/saiz/(?P<slug>[a-z0-9-]+)',
			array(
				'methods'             => 'POST',
				'permission_callback' => $boleh,
				'callback'            => static function ( $req ) {
					$t = microtime( true );
					$p = get_page_by_path( $req['slug'], OBJECT, 'product' );
					try {
						$m = $p ? f11_sz_jana( $p->ID ) : array();
					} catch ( Throwable $e ) {
						return new WP_Error( 'f11_saiz', $e->getMessage(), array( 'status' => 500 ) );
					}
					return $p ? array( 'gambar' => $m, 'saat' => round( microtime( true ) - $t, 1 ), 'memori_mb' => round( memory_get_peak_usage( true ) / 1048576 ) ) : new WP_Error( 'f11_saiz', 'Produk tidak dijumpai.', array( 'status' => 404 ) );
				},
			)
		);
	}
);

/**
 * Paparan satu saiz: poster besar dengan garis ukuran, dan poster yang sama ikut skala di atas sofa 7 kaki.
 * Kosong dari pelayan (tiada saiz dipilih awal); product.js mengisi gambar, ukuran dan skala apabila saiz dipilih.
 */
function f11_size_view_html() {
	$s = 130 / 88; // px setiap inci dalam lukisan bilik: lebar 88 in (sofa 84 in + tepi)
	ob_start();
	?>
	<div class="f11-sv" data-f11-sv data-s="<?php echo esc_attr( round( $s, 4 ) ); ?>" hidden>
		<div class="f11-sv__row">
			<div class="f11-sv__p">
				<div class="f11-sv__w"><span data-f11-sv-w></span></div>
				<div class="f11-sv__h"><span data-f11-sv-h></span></div>
				<a class="f11-sv__a" href="#" data-f11-zoom data-f11-sv-a><img alt="" decoding="async" data-f11-sv-i></a>
			</div>
			<div class="f11-sv__r">
				<svg viewBox="0 0 130 142" role="img" aria-label="Your poster drawn to scale above a 7 foot sofa" data-f11-sv-svg>
					<image data-f11-sv-m preserveAspectRatio="none"/><rect class="f11-sv__o" data-f11-sv-o/>
					<rect class="f11-sc__s" x="8" y="91" width="114" height="30" rx="4"/><rect class="f11-sc__s" x="3" y="108" width="124" height="25" rx="4"/>
					<rect class="f11-sc__l" x="10" y="133" width="4" height="7"/><rect class="f11-sc__l" x="116" y="133" width="4" height="7"/>
					<line class="f11-sc__f" x1="0" y1="140.5" x2="130" y2="140.5"/>
				</svg>
				<p class="f11-sv__rt">To scale above a <span data-f11-sv-sofa>7 ft</span> sofa</p>
			</div>
		</div>
	</div>
	<?php
	return ob_get_clean();
}

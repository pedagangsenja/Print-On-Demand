<?php
/**
 * Tanda AI pada gambar bilik (v0.11.69, G3; pemilik "buat G3 dahulu" 28 Dis 2026, thread Naikkan Wallmotto di carian Google).
 * Gambar bilik (mockup) = bilik janaan AI + design poster sendiri yang ditampal. Google (Images, Merchant Center) meminta gambar
 * begitu membawa metadata IPTC DigitalSourceType. Fail WebP ditambah satu ketulan XMP; piksel TIDAK disentuh (tiada mampat semula).
 *  1. Nilai: compositeSynthetic = gabungan yang mengandungi unsur sintetik (takrif IPTC); dikenali Google Images dan Merchant Center.
 *  2. Fail yang ditanda: lampiran bernama *-poster-framed-vN-N.webp (bilik My mockup) dan lampiran bermeta _f11_ai (ditetapkan
 *     melalui REST di bawah). Semua saiz kecil ikut ditanda. Muat naik baharu ditanda sendiri selepas saiz kecil dijana.
 *  3. REST f11/v1/tanda-ai (admin sahaja): GET atau POST {"uji":true} = keadaan tanpa menulis; POST {} = tanda semua;
 *     POST {"ids":[..]} = tandakan lampiran lain sebagai gambar AI (cth. gambar bilik laman utama), kemudian tanda semua.
 *     POST {"undur":true} = buang tanda daripada semua fail itu (fail kembali sama bait demi bait dengan sebelum ditanda).
 * Cloudflare menyimpan gambar sehingga setahun: selepas menanda fail lama, cache Cloudflare perlu dibuang supaya salinan baharu dihantar.
 */
defined( 'ABSPATH' ) || exit;

/** Paket XMP dengan satu sifat sahaja: Iptc4xmpExt:DigitalSourceType. */
function f11_tanda_xmp( $jenis = 'compositeSynthetic' ) {
	return '<?xpacket begin="' . "\xEF\xBB\xBF" . '" id="W5M0MpCehiHzreSzNTczkc9d"?>' . "\n"
		. '<x:xmpmeta xmlns:x="adobe:ns:meta/">' . "\n"
		. ' <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">' . "\n"
		. '  <rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/">' . "\n"
		. '   <Iptc4xmpExt:DigitalSourceType>http://cv.iptc.org/newscodes/digitalsourcetype/' . preg_replace( '/[^A-Za-z]/', '', (string) $jenis ) . '</Iptc4xmpExt:DigitalSourceType>' . "\n"
		. '  </rdf:Description>' . "\n"
		. ' </rdf:RDF>' . "\n"
		. '</x:xmpmeta>' . "\n"
		. '<?xpacket end="w"?>';
}

/** Pecah fail WebP kepada ketulan RIFF: array( array( kod 4 huruf, data ), ... ). null jika bukan WebP yang utuh. */
function f11_tanda_webp_ketulan( $bin ) {
	$n = strlen( $bin );
	if ( $n < 20 || 'RIFF' !== substr( $bin, 0, 4 ) || 'WEBP' !== substr( $bin, 8, 4 ) ) {
		return null;
	}
	$riff = unpack( 'V', substr( $bin, 4, 4 ) );
	if ( $riff[1] + 8 !== $n ) {
		return null;
	}
	$pos = 12;
	$out = array();
	while ( $pos + 8 <= $n ) {
		$len = unpack( 'V', substr( $bin, $pos + 4, 4 ) );
		$len = $len[1];
		if ( $pos + 8 + $len > $n ) {
			return null;
		}
		$out[] = array( substr( $bin, $pos, 4 ), (string) substr( $bin, $pos + 8, $len ) );
		$pos  += 8 + $len + ( $len & 1 );
	}
	return ( $out && $pos === $n ) ? $out : null;
}

/** Lebar, tinggi dan alfa (VP8L) daripada ketulan gambar. null jika tidak dapat dibaca. */
function f11_tanda_webp_ukuran( $ketulan ) {
	foreach ( $ketulan as $c ) {
		if ( 'VP8X' === $c[0] && strlen( $c[1] ) >= 10 ) {
			$w = unpack( 'V', substr( $c[1], 4, 3 ) . "\0" );
			$h = unpack( 'V', substr( $c[1], 7, 3 ) . "\0" );
			return array( $w[1] + 1, $h[1] + 1, false );
		}
		if ( 'VP8 ' === $c[0] && strlen( $c[1] ) >= 10 && "\x9d\x01\x2a" === substr( $c[1], 3, 3 ) ) {
			$d = unpack( 'vw/vh', substr( $c[1], 6, 4 ) );
			return array( $d['w'] & 0x3fff, $d['h'] & 0x3fff, false );
		}
		if ( 'VP8L' === $c[0] && strlen( $c[1] ) >= 5 && "\x2f" === $c[1][0] ) {
			$b = unpack( 'V', substr( $c[1], 1, 4 ) );
			return array( ( $b[1] & 0x3fff ) + 1, ( ( $b[1] >> 14 ) & 0x3fff ) + 1, (bool) ( ( $b[1] >> 28 ) & 1 ) );
		}
	}
	return null;
}

/** Cap jari data gambar sahaja (tanpa metadata), untuk membuktikan piksel tidak berubah. */
function f11_tanda_webp_cap( $ketulan ) {
	$h = hash_init( 'sha256' );
	foreach ( $ketulan as $c ) {
		if ( in_array( $c[0], array( 'VP8 ', 'VP8L', 'ALPH', 'ICCP' ), true ) ) {
			hash_update( $h, $c[0] . $c[1] );
		}
	}
	return hash_final( $h );
}

/**
 * Keadaan atau penandaan satu fail WebP.
 * Pulang: 'sudah' (sudah bertanda), 'belum' (hanya bila $tulis palsu), 'ditanda', atau WP_Error.
 */
function f11_tanda_webp( $path, $tulis = true, $jenis = 'compositeSynthetic' ) {
	if ( ! preg_match( '/\.webp$/i', $path ) ) {
		return new WP_Error( 'f11_tanda_jenis', 'bukan fail WebP' );
	}
	$bin = is_readable( $path ) ? file_get_contents( $path ) : false;
	if ( false === $bin ) {
		return new WP_Error( 'f11_tanda_baca', 'fail tidak dapat dibaca' );
	}
	$ketulan = f11_tanda_webp_ketulan( $bin );
	if ( null === $ketulan ) {
		return new WP_Error( 'f11_tanda_format', 'bukan WebP yang utuh' );
	}
	foreach ( $ketulan as $c ) {
		if ( 'XMP ' === $c[0] ) {
			return false !== strpos( $c[1], 'DigitalSourceType' ) ? 'sudah' : new WP_Error( 'f11_tanda_xmp', 'fail sudah ada XMP lain' );
		}
		if ( 'ANIM' === $c[0] ) {
			return new WP_Error( 'f11_tanda_anim', 'WebP beranimasi tidak disokong' );
		}
	}
	if ( ! $tulis ) {
		return 'belum';
	}
	$ukuran = f11_tanda_webp_ukuran( $ketulan );
	if ( ! $ukuran || $ukuran[0] < 1 || $ukuran[1] < 1 ) {
		return new WP_Error( 'f11_tanda_ukuran', 'ukuran gambar tidak dapat dibaca' );
	}
	$cap  = f11_tanda_webp_cap( $ketulan );
	$baru = $ketulan;
	if ( 'VP8X' === $baru[0][0] ) {
		$baru[0][1][0] = chr( ord( $baru[0][1][0] ) | 0x04 ); // bit XMP
	} else {
		$x = chr( 0x04 | ( $ukuran[2] ? 0x10 : 0 ) ) . "\0\0\0" . substr( pack( 'V', $ukuran[0] - 1 ), 0, 3 ) . substr( pack( 'V', $ukuran[1] - 1 ), 0, 3 );
		array_unshift( $baru, array( 'VP8X', $x ) );
	}
	$baru[] = array( 'XMP ', f11_tanda_xmp( $jenis ) );
	$isi    = 'WEBP';
	foreach ( $baru as $c ) {
		$isi .= $c[0] . pack( 'V', strlen( $c[1] ) ) . $c[1] . ( strlen( $c[1] ) & 1 ? "\0" : '' );
	}
	$out = 'RIFF' . pack( 'V', strlen( $isi ) ) . $isi;
	// Semak sebelum menulis: fail baharu mesti WebP utuh dengan data gambar yang sama bait demi bait.
	$semak = f11_tanda_webp_ketulan( $out );
	if ( null === $semak || f11_tanda_webp_cap( $semak ) !== $cap || f11_tanda_webp_ukuran( $semak ) !== array( $ukuran[0], $ukuran[1], false ) ) {
		return new WP_Error( 'f11_tanda_semak', 'fail baharu gagal semakan, fail asal tidak diubah' );
	}
	$r = f11_tanda_tulis( $path, $out );
	return is_wp_error( $r ) ? $r : 'ditanda';
}

/** Tulis fail baharu di sebelah fail asal, kemudian ganti sekali gus (fail asal tidak pernah separuh ditulis). */
function f11_tanda_tulis( $path, $out ) {
	$tmp  = $path . '.f11tmp';
	$mode = fileperms( $path );
	if ( strlen( $out ) !== file_put_contents( $tmp, $out ) ) {
		@unlink( $tmp ); // phpcs:ignore
		return new WP_Error( 'f11_tanda_tulis', 'fail tidak dapat ditulis' );
	}
	if ( $mode ) {
		@chmod( $tmp, $mode & 0777 ); // phpcs:ignore
	}
	if ( ! rename( $tmp, $path ) ) {
		@unlink( $tmp ); // phpcs:ignore
		return new WP_Error( 'f11_tanda_ganti', 'fail asal tidak dapat diganti' );
	}
	clearstatcache( true, $path );
	return true;
}

/**
 * Buang tanda yang ditambah f11_tanda_webp(). Fail yang asalnya ringkas (satu ketulan gambar) kembali sama bait demi bait.
 * Pulang: 'tiada' (tidak bertanda), 'dibuang', atau WP_Error. XMP yang bukan tulisan fungsi ini tidak disentuh.
 */
function f11_tanda_webp_buang( $path ) {
	$bin     = ( preg_match( '/\.webp$/i', $path ) && is_readable( $path ) ) ? file_get_contents( $path ) : false;
	$ketulan = false === $bin ? null : f11_tanda_webp_ketulan( $bin );
	if ( null === $ketulan ) {
		return new WP_Error( 'f11_tanda_format', 'bukan WebP yang utuh' );
	}
	$baru  = array();
	$jumpa = false;
	foreach ( $ketulan as $c ) {
		if ( 'XMP ' === $c[0] ) {
			if ( ! preg_match( '#digitalsourcetype/([A-Za-z]+)<#', $c[1], $m ) || f11_tanda_xmp( $m[1] ) !== $c[1] ) {
				return new WP_Error( 'f11_tanda_xmp', 'XMP fail ini bukan tanda kita' );
			}
			$jumpa = true;
			continue;
		}
		$baru[] = $c;
	}
	if ( ! $jumpa ) {
		return 'tiada';
	}
	if ( 'VP8X' === $baru[0][0] ) {
		$baru[0][1][0] = chr( ord( $baru[0][1][0] ) & ~0x04 & 0xff );
		// Tiada ciri lanjutan lain dan hanya satu ketulan gambar: kepala VP8X itu kita yang tambah, jadi dibuang juga.
		if ( 2 === count( $baru ) && in_array( $baru[1][0], array( 'VP8 ', 'VP8L' ), true ) && 0 === ( ord( $baru[0][1][0] ) & ~0x10 & 0xff ) ) {
			array_shift( $baru );
		}
	}
	$isi = 'WEBP';
	foreach ( $baru as $c ) {
		$isi .= $c[0] . pack( 'V', strlen( $c[1] ) ) . $c[1] . ( strlen( $c[1] ) & 1 ? "\0" : '' );
	}
	$out   = 'RIFF' . pack( 'V', strlen( $isi ) ) . $isi;
	$semak = f11_tanda_webp_ketulan( $out );
	if ( null === $semak || f11_tanda_webp_cap( $semak ) !== f11_tanda_webp_cap( $ketulan ) ) {
		return new WP_Error( 'f11_tanda_semak', 'fail baharu gagal semakan, fail tidak diubah' );
	}
	$r = f11_tanda_tulis( $path, $out );
	return is_wp_error( $r ) ? $r : 'dibuang';
}

/** Adakah lampiran ini gambar bilik AI? Meta _f11_ai, atau nama fail mockup My mockup. */
function f11_tanda_perlu( $id ) {
	if ( '' !== (string) get_post_meta( $id, '_f11_ai', true ) ) {
		return true;
	}
	$file = basename( (string) get_post_meta( $id, '_wp_attached_file', true ) );
	return (bool) preg_match( apply_filters( 'f11_tanda_corak', '/-poster-framed-v\d+-\d+\.webp$/' ), $file );
}

/** Semua fail satu lampiran: asal + setiap saiz kecil. $meta = metadata yang baru dijana (belum disimpan) jika ada. */
function f11_tanda_fail( $id, $meta = null ) {
	$asal = get_attached_file( $id );
	if ( ! $asal ) {
		return array();
	}
	$meta = is_array( $meta ) ? $meta : wp_get_attachment_metadata( $id );
	$dir  = dirname( $asal );
	$out  = array( $asal );
	foreach ( empty( $meta['sizes'] ) ? array() : (array) $meta['sizes'] as $s ) {
		if ( ! empty( $s['file'] ) ) {
			$out[] = $dir . '/' . basename( $s['file'] );
		}
	}
	if ( ! empty( $meta['original_image'] ) ) {
		$out[] = $dir . '/' . basename( $meta['original_image'] );
	}
	return array_values( array_unique( $out ) );
}

/** Tanda (atau semak, atau buang tanda: $tulis = 'undur') semua fail satu lampiran. Pulang array( nama fail => keadaan ). */
function f11_tanda_lampiran( $id, $tulis = true, $meta = null ) {
	$jenis = (string) get_post_meta( $id, '_f11_ai', true );
	$jenis = '' === $jenis ? 'compositeSynthetic' : $jenis;
	$out   = array();
	foreach ( f11_tanda_fail( $id, $meta ) as $path ) {
		if ( ! file_exists( $path ) ) {
			$r = new WP_Error( 'f11_tanda_tiada', 'fail tiada' );
		} else {
			$r = 'undur' === $tulis ? f11_tanda_webp_buang( $path ) : f11_tanda_webp( $path, (bool) $tulis, $jenis );
		}
		$out[ basename( $path ) ] = is_wp_error( $r ) ? 'ralat: ' . $r->get_error_message() : $r;
	}
	return $out;
}

// Muat naik baharu (dan saiz kecil yang dijana semula): tanda sejurus selepas WordPress menjana saiz kecil.
add_filter(
	'wp_generate_attachment_metadata',
	static function ( $meta, $id ) {
		try {
			if ( f11_tanda_perlu( $id ) ) {
				f11_tanda_lampiran( $id, true, $meta );
			}
		} catch ( \Throwable $e ) {
			error_log( 'f11 tanda-ai: ' . $e->getMessage() ); // phpcs:ignore
		}
		return $meta;
	},
	20,
	2
);

/** Jalankan ke atas semua lampiran gambar AI. $ids = lampiran tambahan untuk ditandakan sebagai gambar AI dahulu. */
function f11_tanda_jalan( $ids, $tulis ) {
	if ( true === $tulis ) {
		foreach ( $ids as $id ) {
			if ( 'attachment' === get_post_type( $id ) && wp_attachment_is_image( $id ) ) {
				update_post_meta( $id, '_f11_ai', 'compositeSynthetic' );
			}
		}
	}
	$semua = get_posts(
		array(
			'post_type'      => 'attachment',
			'post_status'    => 'inherit',
			'post_mime_type' => 'image/webp',
			'posts_per_page' => -1,
			'fields'         => 'ids',
			'orderby'        => 'ID',
			'order'          => 'ASC',
			'meta_query'     => array( // phpcs:ignore
				'relation' => 'OR',
				array( 'key' => '_wp_attached_file', 'value' => '-poster-framed-v', 'compare' => 'LIKE' ),
				array( 'key' => '_f11_ai', 'compare' => 'EXISTS' ),
			),
		)
	);
	$kira  = array();
	$ralat = array();
	$lamp  = 0;
	foreach ( $semua as $id ) {
		if ( ! f11_tanda_perlu( $id ) ) {
			continue;
		}
		++$lamp;
		foreach ( f11_tanda_lampiran( $id, $tulis ) as $nama => $k ) {
			$kunci          = 0 === strpos( $k, 'ralat' ) ? 'ralat' : $k;
			$kira[ $kunci ] = ( isset( $kira[ $kunci ] ) ? $kira[ $kunci ] : 0 ) + 1;
			if ( 'ralat' === $kunci ) {
				$ralat[] = $id . ' ' . $nama . ' ' . $k;
			}
		}
	}
	return array( 'tulis' => 'undur' === $tulis ? 'undur' : (bool) $tulis, 'lampiran' => $lamp, 'fail' => $kira, 'ralat' => $ralat );
}

add_action(
	'rest_api_init',
	static function () {
		$admin = static function () {
			return current_user_can( 'manage_options' );
		};
		register_rest_route(
			'f11/v1',
			'/tanda-ai',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						return rest_ensure_response( f11_tanda_jalan( array(), false ) );
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'callback'            => static function ( WP_REST_Request $r ) {
						$ids = array_values( array_filter( array_map( 'absint', (array) $r->get_param( 'ids' ) ) ) );
						if ( $r->get_param( 'undur' ) ) {
							return rest_ensure_response( f11_tanda_jalan( array(), 'undur' ) );
						}
						return rest_ensure_response( f11_tanda_jalan( $ids, ! $r->get_param( 'uji' ) ) );
					},
				),
			)
		);
	}
);

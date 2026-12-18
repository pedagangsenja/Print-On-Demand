<?php
/**
 * Penjejak kos, pos dan ketersediaan Printify (v0.11.4, thread Penjejak Printify 1, 18 Dis 2026).
 * Sehari sekali (WP-Cron): baca semua produk kedai Printify (kos + is_available setiap varian yang dihidupkan)
 * dan kadar pos standard v2 setiap pembekal yang dipakai, banding dengan semakan lepas dan dengan jadual pos laman
 * (f11_ship_zones). Emel ke f11_pfj_email (lalai hello@wallmotto.com) hanya bila ada perubahan, varian tidak tersedia,
 * pos Printify melebihi caj laman, atau ralat API bermula / pulih. Harga laman tetap (K5): penjejak tidak mengubah apa-apa
 * di kedai, ia hanya memberi amaran. Token sama dengan inc/printify.php (f11_printify_token).
 * REST (pentadbir): GET /f11/v1/printify-jejak = status; POST {semak, emel, paksa_emel} = jalan sekarang / tukar emel.
 */
defined( 'ABSPATH' ) || exit;

const F11_PFJ_HOOK = 'f11_printify_watch';

/** Pembekal yang melayan setiap zon jadual pos laman, ikut saiz (id pembekal Printify). Sumber: memori printify-sambungan. */
function f11_pfj_route() {
	return apply_filters(
		'f11_pfj_route',
		array(
			'us'   => array(
				'countries' => array( 'US' ),
				'by_size'   => array( '8x10' => 234, '11x14' => 234, '16x20' => 234, '18x24' => 234, '24x36' => 99 ),
			),
			'intl' => array(
				'countries' => array( 'REST_OF_THE_WORLD', 'CA' ),
				'by_size'   => array( '8x10' => 99, '11x14' => 99, '16x20' => 99, '18x24' => 99, '24x36' => 99 ),
			),
		)
	);
}

function f11_pfj_pp_name( $pp ) {
	$n = array( 234 => "Today's Graphics", 99 => 'Printify Choice', 2 => 'Sensaria', 26 => 'Roma' );
	return $n[ (int) $pp ] ?? 'Pembekal #' . (int) $pp;
}

/** "8″ x 10″ / Matte" -> "8x10". */
function f11_pfj_size( $title ) {
	return preg_match( '/(\d+)\D+?(\d+)/', (string) $title, $m ) ? $m[1] . 'x' . $m[2] : (string) $title;
}

function f11_pfj_usd( $cents ) {
	return null === $cents ? '-' : '$' . number_format( $cents / 100, 2 );
}

/** Tajuk pendek produk: buang "(US · ...)" dan "[SD...]". */
function f11_pfj_title( $t ) {
	return trim( preg_replace( array( '/\s*\(.*\)\s*$/u', '/\s*\[[^\]]*\]/u' ), '', (string) $t ) );
}

/** Ambil keadaan semasa daripada Printify. Pulang array( 'v' => ..., 'ship' => ..., 'ralat' => array ) atau WP_Error. */
function f11_pfj_fetch() {
	$shop  = (int) get_option( 'f11_printify_shop', 30179103 );
	$v     = array();
	$pairs = array(); // "bp:pp" => array( variant_id => 1 )
	for ( $page = 1; $page <= 20; $page++ ) {
		$d = f11_pf_get( 'shops/' . $shop . '/products.json?limit=50&page=' . $page );
		if ( is_wp_error( $d ) ) {
			return $d;
		}
		foreach ( (array) ( $d['data'] ?? array() ) as $p ) {
			if ( ! empty( $p['is_deleted'] ) ) {
				continue;
			}
			$bp = (int) ( $p['blueprint_id'] ?? 0 );
			$pp = (int) ( $p['print_provider_id'] ?? 0 );
			foreach ( (array) ( $p['variants'] ?? array() ) as $x ) {
				if ( empty( $x['is_enabled'] ) ) {
					continue;
				}
				$v[ $p['id'] . ':' . $x['id'] ] = array(
					't'   => f11_pfj_title( $p['title'] ?? '' ),
					'pp'  => $pp,
					'vid' => (int) $x['id'],
					's'   => f11_pfj_size( $x['title'] ?? '' ),
					'c'   => (int) ( $x['cost'] ?? 0 ),
					'a'   => ! empty( $x['is_available'] ),
					'sku' => (string) ( $x['sku'] ?? '' ),
				);
				$pairs[ $bp . ':' . $pp ][ (int) $x['id'] ] = 1;
			}
		}
		if ( empty( $d['next_page_url'] ) ) {
			break;
		}
	}
	if ( ! $v ) {
		return new WP_Error( 'f11_pfj_kosong', 'Printify memulangkan 0 produk.' );
	}
	$ship  = array();
	$ralat = array();
	foreach ( $pairs as $pair => $vids ) {
		list( $bp, $pp ) = array_map( 'intval', explode( ':', $pair ) );
		$d = f11_pf_get( 'v2/catalog/blueprints/' . $bp . '/print_providers/' . $pp . '/shipping/standard.json' );
		if ( is_wp_error( $d ) ) {
			$ralat[] = f11_pfj_pp_name( $pp ) . ': ' . $d->get_error_message();
			continue;
		}
		foreach ( (array) ( $d['data'] ?? array() ) as $row ) {
			$a   = $row['attributes'] ?? array();
			$vid = (int) ( $a['variantId'] ?? 0 );
			if ( empty( $vids[ $vid ] ) ) {
				continue;
			}
			$k     = $pp . ':' . $vid . ':' . ( $a['country']['code'] ?? '?' );
			$first = (int) ( $a['shippingCost']['firstItem']['amount'] ?? 0 );
			$add   = (int) ( $a['shippingCost']['additionalItems']['amount'] ?? 0 );
			// Printify kadang-kadang menyenaraikan baris sama dua kali: ambil yang tertinggi (paling selamat untuk untung).
			$ship[ $k ] = isset( $ship[ $k ] ) ? array( max( $ship[ $k ][0], $first ), max( $ship[ $k ][1], $add ) ) : array( $first, $add );
		}
	}
	return array( 'v' => $v, 'ship' => $ship, 'ralat' => $ralat, 'pp' => array_keys( $pairs ) );
}

/** Masalah semasa: pos Printify melebihi caj laman, atau tiada kadar. Pulang array kunci => ayat. */
function f11_pfj_ship_problems( $ship ) {
	$out = array();
	foreach ( f11_pfj_route() as $zone => $r ) {
		$t = f11_ship_table( $zone );
		foreach ( $r['by_size'] as $size => $pp ) {
			if ( ! isset( $t['unframed'][ $size ] ) ) {
				continue;
			}
			$site_first = (int) round( $t['unframed'][ $size ] * 100 );
			$site_add   = (int) round( f11_ship_extra( $t, $size ) * 100 );
			$vids       = array();
			foreach ( $ship as $k => $x ) {
				list( $kp, $kv ) = explode( ':', $k );
				if ( (int) $kp === (int) $pp ) {
					$vids[ $kv ] = 1;
				}
			}
			foreach ( $r['countries'] as $cc ) {
				$found = null;
				foreach ( array_keys( $vids ) as $kv ) {
					$k = $pp . ':' . $kv . ':' . $cc;
					if ( isset( $ship[ $k ] ) && f11_pfj_size_of_vid( (int) $kv ) === $size ) {
						$found = $ship[ $k ];
					}
				}
				$lbl = strtoupper( $zone ) . ' ' . $size . ' (' . f11_pfj_pp_name( $pp ) . ', ' . $cc . ')';
				if ( null === $found ) {
					$out[ 'tiada|' . $zone . '|' . $size . '|' . $cc ] = $lbl . ': Printify tiada kadar pos standard.';
					continue;
				}
				if ( $found[0] > $site_first ) {
					$out[ 'p1|' . $zone . '|' . $size . '|' . $cc ] = $lbl . ': item pertama Printify ' . f11_pfj_usd( $found[0] ) . ', laman caj ' . f11_pfj_usd( $site_first ) . ' (rugi ' . f11_pfj_usd( $found[0] - $site_first ) . ' setiap pesanan).';
				}
				if ( $found[1] > $site_add ) {
					$out[ 'p2|' . $zone . '|' . $size . '|' . $cc ] = $lbl . ': item tambahan Printify ' . f11_pfj_usd( $found[1] ) . ', laman caj ' . f11_pfj_usd( $site_add ) . '.';
				}
			}
		}
	}
	return $out;
}

/** Saiz bagi id varian, daripada semakan terakhir yang sedang dibina (diisi oleh f11_pfj_run). */
function f11_pfj_size_of_vid( $vid, $set = null ) {
	static $map = array();
	if ( null !== $set ) {
		$map = $set;
		return '';
	}
	return $map[ $vid ] ?? '';
}

/** Harga laman (Woo) bagi SKU varian Printify, jika SKU itu dipakai variasi Woo. */
function f11_pfj_woo_price( $sku ) {
	if ( '' === $sku || ! function_exists( 'wc_get_product_id_by_sku' ) ) {
		return '';
	}
	$id = wc_get_product_id_by_sku( $sku );
	$p  = $id ? wc_get_product( $id ) : null;
	return $p ? ' (harga laman $' . number_format( (float) $p->get_price(), 2 ) . ')' : '';
}

/** Satu pusingan semakan. $paksa = hantar emel walaupun tiada perubahan (ujian). */
function f11_pfj_run( $paksa = false ) {
	$prev = get_option( 'f11_pfj_snap', array() );
	$st   = get_option( 'f11_pfj_state', array() );
	$now  = wp_date( 'j M Y, g:i A' );
	$sum  = array( 'masa' => gmdate( 'c' ), 'varian' => 0, 'pos' => 0, 'perubahan' => 0, 'emel' => false, 'ralat' => '' );
	$cur  = f11_pfj_fetch();

	if ( is_wp_error( $cur ) ) {
		$sum['ralat'] = $cur->get_error_message();
		if ( empty( $st['ralat'] ) || $paksa ) {
			$sum['emel'] = f11_pfj_mail(
				'Wallmotto: penjejak Printify GAGAL membaca data',
				"Semakan $now gagal: {$sum['ralat']}\n\nKos, pos dan stok TIDAK dapat disemak sehingga ralat ini pulih. Punca biasa: token Printify luput (sah 1 tahun) atau Printify sedang gangguan. Emel seterusnya dihantar bila pulih."
			);
		}
		$st['ralat'] = $sum['ralat'];
		update_option( 'f11_pfj_state', $st, false );
		update_option( 'f11_pfj_last', $sum, false );
		return $sum;
	}

	$sizes = array();
	foreach ( $cur['v'] as $x ) {
		$sizes[ $x['vid'] ] = $x['s'];
	}
	f11_pfj_size_of_vid( 0, $sizes );
	// Pos pembekal yang gagal dibaca kali ini: kekalkan nilai lama supaya tidak dikira "hilang".
	if ( $cur['ralat'] && ! empty( $prev['ship'] ) ) {
		foreach ( $prev['ship'] as $k => $x ) {
			if ( ! isset( $cur['ship'][ $k ] ) ) {
				$cur['ship'][ $k ] = $x;
			}
		}
	}

	$first = empty( $prev['v'] );
	$lines = array( 'kos' => array(), 'stok' => array(), 'pulih' => array(), 'hilang' => array(), 'pos' => array() );
	if ( ! $first ) {
		foreach ( $cur['v'] as $k => $x ) {
			$name = $x['t'] . ' · ' . $x['s'] . ' · ' . f11_pfj_pp_name( $x['pp'] );
			$o    = $prev['v'][ $k ] ?? null;
			if ( $o && $o['c'] !== $x['c'] ) {
				$lines['kos'][] = $name . ': ' . f11_pfj_usd( $o['c'] ) . ' -> ' . f11_pfj_usd( $x['c'] ) . f11_pfj_woo_price( $x['sku'] );
			}
			if ( ! $x['a'] && ( ! $o || $o['a'] ) ) {
				$lines['stok'][] = $name . ': TIDAK TERSEDIA' . f11_pfj_woo_price( $x['sku'] );
			}
			if ( $x['a'] && $o && ! $o['a'] ) {
				$lines['pulih'][] = $name . ': tersedia semula';
			}
		}
		foreach ( $prev['v'] as $k => $o ) {
			if ( ! isset( $cur['v'][ $k ] ) ) {
				$lines['hilang'][] = $o['t'] . ' · ' . $o['s'] . ' · ' . f11_pfj_pp_name( $o['pp'] ) . ': varian/produk tiada lagi di Printify (dipadam atau dimatikan)';
			}
		}
		foreach ( $cur['ship'] as $k => $x ) {
			$o = $prev['ship'][ $k ] ?? null;
			if ( $o && $o !== $x ) {
				list( $pp, $vid, $cc ) = explode( ':', $k );
				$lines['pos'][] = f11_pfj_pp_name( $pp ) . ' ' . ( $sizes[ (int) $vid ] ?? $vid ) . ' ke ' . $cc . ': item pertama ' . f11_pfj_usd( $o[0] ) . ' -> ' . f11_pfj_usd( $x[0] ) . ', tambahan ' . f11_pfj_usd( $o[1] ) . ' -> ' . f11_pfj_usd( $x[1] );
			}
		}
	}
	$lines['pos'] = array_values( array_unique( $lines['pos'] ) );

	$prob     = f11_pfj_ship_problems( $cur['ship'] );
	$old_prob = $st['masalah'] ?? array();
	$new_prob = array_diff_key( $prob, $old_prob );
	$gone     = array_diff_key( $old_prob, $prob );
	$unavail  = array();
	foreach ( $cur['v'] as $x ) {
		if ( ! $x['a'] ) {
			$unavail[] = $x['t'] . ' · ' . $x['s'] . ' · ' . f11_pfj_pp_name( $x['pp'] );
		}
	}

	$n = 0;
	foreach ( $lines as $l ) {
		$n += count( $l );
	}
	$n += count( $new_prob ) + count( $gone );
	$sum['varian']    = count( $cur['v'] );
	$sum['pos']       = count( $cur['ship'] );
	$sum['perubahan'] = $n;
	$sum['tidak_tersedia'] = count( $unavail );
	$sum['masalah_pos']    = array_values( $prob );
	if ( $cur['ralat'] ) {
		$sum['ralat'] = 'Pos: ' . implode( '; ', $cur['ralat'] );
	}

	$body = array();
	$sec  = array(
		'kos'    => 'KOS PRODUK BERUBAH',
		'stok'   => 'VARIAN TIDAK TERSEDIA (pesanan baharu saiz ini tidak boleh dicetak)',
		'pulih'  => 'TERSEDIA SEMULA',
		'hilang' => 'HILANG DARI PRINTIFY',
		'pos'    => 'KADAR POS PRINTIFY BERUBAH',
	);
	foreach ( $sec as $k => $h ) {
		if ( $lines[ $k ] ) {
			$body[] = $h . "\n- " . implode( "\n- ", $lines[ $k ] );
		}
	}
	if ( $new_prob ) {
		$body[] = "POS LAMAN LEBIH RENDAH DARIPADA PRINTIFY (jadual pos dalam tema perlu dinaikkan)\n- " . implode( "\n- ", $new_prob );
	}
	if ( $gone ) {
		$body[] = "MASALAH POS SELESAI\n- " . implode( "\n- ", $gone );
	}
	if ( ! empty( $st['ralat'] ) ) {
		$body[] = 'Penjejak pulih selepas ralat: ' . $st['ralat'];
	}

	$send = $first || $paksa || $body;
	if ( $send ) {
		if ( $first ) {
			array_unshift( $body, 'Penjejak Printify mula berjalan. Asas disimpan: ' . $sum['varian'] . ' varian, ' . $sum['pos'] . ' kadar pos. Emel seterusnya hanya bila kos, pos atau stok berubah.' . ( $prob ? '' : "\nPos laman menampung kos pos Printify untuk semua saiz dan zon." ) );
			if ( $prob ) {
				$body[] = "POS LAMAN LEBIH RENDAH DARIPADA PRINTIFY\n- " . implode( "\n- ", $prob );
			}
		} elseif ( ! $body ) {
			$body[] = 'Tiada perubahan sejak semakan lepas (emel ujian).';
		}
		if ( $unavail && ! $lines['stok'] ) {
			$body[] = "Masih tidak tersedia\n- " . implode( "\n- ", $unavail );
		}
		$body[]      = "Harga laman tetap; penjejak tidak mengubah apa-apa di kedai. Kos asal (11 Dis) ada di tab Kos & harga dashboard.\nSemakan: $now (sehari sekali).";
		$sum['emel'] = f11_pfj_mail( 'Wallmotto: ' . ( $first ? 'penjejak Printify aktif' : ( $n ? "amaran Printify ($n perubahan)" : 'ujian penjejak Printify' ) ), implode( "\n\n", $body ) );
	}

	$log = get_option( 'f11_pfj_log', array() );
	if ( $n || $first ) {
		array_unshift( $log, array( 'masa' => $sum['masa'], 'perubahan' => $n, 'baris' => array_slice( array_merge( ...array_values( $lines ) ), 0, 40 ) ) );
		update_option( 'f11_pfj_log', array_slice( $log, 0, 30 ), false );
	}
	update_option( 'f11_pfj_snap', array( 'v' => $cur['v'], 'ship' => $cur['ship'] ), false );
	update_option( 'f11_pfj_state', array( 'ralat' => '', 'masalah' => $prob ), false );
	update_option( 'f11_pfj_last', $sum, false );
	return $sum;
}

function f11_pfj_mail( $subject, $text ) {
	$to = (string) get_option( 'f11_pfj_email', 'hello@wallmotto.com' );
	return is_email( $to ) ? (bool) wp_mail( $to, $subject, $text ) : false;
}

add_action( F11_PFJ_HOOK, 'f11_pfj_run' );

add_action(
	'init',
	static function () {
		if ( '' !== (string) get_option( 'f11_printify_token', '' ) && ! wp_next_scheduled( F11_PFJ_HOOK ) ) {
			wp_schedule_event( time() + 600, 'daily', F11_PFJ_HOOK );
		}
	}
);

add_action(
	'switch_theme',
	static function () {
		wp_clear_scheduled_hook( F11_PFJ_HOOK );
	}
);

add_action(
	'rest_api_init',
	static function () {
		$admin = static fn() => current_user_can( 'manage_options' );
		register_rest_route(
			'f11/v1',
			'/printify-jejak',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						$snap = get_option( 'f11_pfj_snap', array() );
						$next = wp_next_scheduled( F11_PFJ_HOOK );
						return array(
							'emel'              => get_option( 'f11_pfj_email', 'hello@wallmotto.com' ),
							'jadual_seterusnya' => $next ? gmdate( 'c', $next ) : null,
							'terakhir'          => get_option( 'f11_pfj_last', null ),
							'keadaan'           => get_option( 'f11_pfj_state', null ),
							'asas'              => $snap,
							'log'               => get_option( 'f11_pfj_log', array() ),
						);
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'args'                => array(
						'semak'      => array( 'type' => 'boolean' ),
						'paksa_emel' => array( 'type' => 'boolean' ),
						'emel'       => array( 'type' => 'string' ),
					),
					'callback'            => static function ( $req ) {
						if ( null !== $req['emel'] && is_email( $req['emel'] ) ) {
							update_option( 'f11_pfj_email', sanitize_email( $req['emel'] ), false );
						}
						$res = array( 'emel' => get_option( 'f11_pfj_email', 'hello@wallmotto.com' ) );
						if ( $req['semak'] || $req['paksa_emel'] ) {
							$res['semak'] = f11_pfj_run( (bool) $req['paksa_emel'] );
						}
						return $res;
					},
				),
			)
		);
	}
);

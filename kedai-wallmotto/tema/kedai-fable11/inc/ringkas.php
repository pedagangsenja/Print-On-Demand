<?php
/**
 * Ringkasan harian kepada pemilik (v0.11.66, U2): setiap hari 8 pagi waktu Malaysia ke hello@ (app Hostinger Mail berbunyi).
 * Isi: pesanan 24 jam lepas, yang boleh di-Submit di Printify, yang tersangkut, dan masalah laman. Dihantar juga bila tiada apa-apa,
 * supaya ketiadaan emel bermaksud sistem berhenti. Antara 9 pagi dan 10 malam, pesanan yang cukup 12 jam (tempoh ubah / batal, K27)
 * dapat satu emel "sedia untuk Submit" sendiri. Tiada token Claude dipakai.
 * REST (pentadbir) f11/v1/ringkasan: GET = pratonton teks; POST = hantar sekarang.
 */
defined( 'ABSPATH' ) || exit;

const F11_RG_HOOK  = 'f11_ringkasan_harian';
const F11_RG_TUNGGU = 12 * HOUR_IN_SECONDS;

function f11_rg_masa( $ts, $f = 'j M, g:i A' ) {
	return strtr( wp_date( $f, $ts, new DateTimeZone( 'Asia/Kuala_Lumpur' ) ), array( 'Mar' => 'Mac', 'May' => 'Mei', 'Aug' => 'Ogo', 'Oct' => 'Okt', 'Dec' => 'Dis' ) );
}

function f11_rg_wang( $o ) {
	return '$' . number_format( (float) $o->get_total(), 2 );
}

/** Masa pesanan dibayar (atau dibuat). */
function f11_rg_bayar( $o ) {
	$d = $o->get_date_paid() ? $o->get_date_paid() : $o->get_date_created();
	return $d ? $d->getTimestamp() : time();
}

/** Pesanan cetak "processing" yang menunggu Submit di Printify. */
function f11_rg_menunggu_submit( $o ) {
	return $o->get_meta( '_f11_printify_order' ) && in_array( (string) $o->get_meta( '_f11_pf_status' ), array( '', 'on-hold', 'pending', 'cost-calculation' ), true );
}

/** "Woo #123, 2 cetakan ke United States, kos Printify $14.64". */
function f11_rg_baris( $o ) {
	$n = f11_order_parts( $o )['prints'];
	$n = is_array( $n ) ? count( $n ) : (int) $n;
	$k = (int) $o->get_meta( '_f11_pf_kos' );
	$c = $o->get_shipping_country();
	return 'Woo #' . $o->get_order_number() . ( $n ? ', cetakan ke ' . ( WC()->countries->countries[ $c ] ?? $c ) : '' ) . ( $k ? ', kos Printify $' . number_format( $k / 100, 2 ) : '' );
}

/** Masalah setiap pesanan cetak yang belum siap. */
function f11_rg_sangkut( $o ) {
	$umur = time() - f11_rg_bayar( $o );
	$st   = (string) $o->get_meta( '_f11_pf_status' );
	$b    = 'Woo #' . $o->get_order_number() . ': ';
	if ( ! $o->get_meta( '_f11_printify_order' ) ) {
		$r = json_decode( (string) $o->get_meta( '_f11_pf_ralat' ), true );
		return $umur > 2 * HOUR_IN_SECONDS ? $b . 'belum masuk Printify' . ( ! empty( $r['sebab'] ) ? ' (' . $r['sebab'] . ')' : '' ) . '. Hantar kepada Claude.' : '';
	}
	if ( 'canceled' === $st ) {
		return $b . 'dibatalkan di Printify tetapi masih aktif di laman.';
	}
	if ( 'payment-not-received' === $st ) {
		return $b . 'Printify belum menerima bayaran. Tambah baki Printify.';
	}
	if ( 'has-issues' === $st ) {
		return $b . 'Printify melaporkan masalah pada pesanan ini. Buka Printify.';
	}
	if ( f11_rg_menunggu_submit( $o ) && $umur > 36 * HOUR_IN_SECONDS ) {
		return $b . 'sudah ' . (int) floor( $umur / DAY_IN_SECONDS ) . ' hari dibayar tetapi belum di-Submit.';
	}
	if ( ! f11_rg_menunggu_submit( $o ) && $umur > 10 * DAY_IN_SECONDS && ! $o->get_meta( '_f11_tracking_number' ) ) {
		return $b . (int) floor( $umur / DAY_IN_SECONDS ) . ' hari tanpa nombor jejak.';
	}
	$cap = (string) $o->get_meta( '_f11_pf_cap' );
	if ( $cap && f11_rg_menunggu_submit( $o ) ) {
		$badan = f11_pf_badan( $o );
		if ( ! is_wp_error( $badan ) && f11_pf_cap( $badan ) !== $cap ) {
			return $b . 'alamat atau barang diubah di laman selepas dihantar ke Printify. JANGAN Submit; hantar kepada Claude.';
		}
	}
	return '';
}

/** Kumpul semua data. */
function f11_rg_data() {
	$d = array( 'baru' => array(), 'jumlah' => 0.0, 'submit' => array(), 'tunggu' => array(), 'sangkut' => array(), 'laman' => array(), 'kos' => 0, 'ids' => array() );
	foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'processing', 'completed', 'on-hold' ), 'limit' => 200, 'date_created' => '>' . ( time() - DAY_IN_SECONDS ) ) ) as $o ) {
		$d['baru'][]  = 'Woo #' . $o->get_order_number() . ', ' . f11_rg_wang( $o ) . ', ' . ( f11_order_is_digital( $o ) ? 'fail digital' : 'cetakan ke ' . $o->get_shipping_country() );
		$d['jumlah'] += (float) $o->get_total();
	}
	foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'processing' ), 'limit' => 200 ) ) as $o ) {
		if ( f11_order_is_digital( $o ) ) {
			if ( time() - f11_rg_bayar( $o ) > 2 * HOUR_IN_SECONDS ) {
				$d['sangkut'][] = 'Woo #' . $o->get_order_number() . ': fail digital dibayar tetapi pesanan belum Completed. Hantar kepada Claude.';
			}
			continue;
		}
		$s = f11_rg_sangkut( $o );
		if ( $s ) {
			$d['sangkut'][] = $s;
		}
		if ( f11_rg_menunggu_submit( $o ) && false === strpos( $s, 'JANGAN Submit' ) ) {
			$sedia = f11_rg_bayar( $o ) + F11_RG_TUNGGU;
			if ( $sedia <= time() ) {
				$d['submit'][] = f11_rg_baris( $o );
				$d['ids'][]    = $o->get_id();
				$d['kos']     += (int) $o->get_meta( '_f11_pf_kos' );
			} else {
				$d['tunggu'][] = f11_rg_baris( $o ) . ', Submit selepas ' . f11_rg_masa( $sedia );
			}
		}
	}
	foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'on-hold' ), 'limit' => 50, 'date_created' => '<' . ( time() - DAY_IN_SECONDS ) ) ) as $o ) {
		$d['sangkut'][] = 'Woo #' . $o->get_order_number() . ': bayaran masih ditahan (On hold) lebih sehari. Semak PayPal.';
	}
	$gagal = count( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'failed' ), 'limit' => 50, 'return' => 'ids', 'date_created' => '>' . ( time() - DAY_IN_SECONDS ) ) ) );
	if ( $gagal ) {
		$d['sangkut'][] = $gagal . ' cubaan bayar gagal dalam 24 jam lepas.';
	}

	$semak = get_option( 'f11_semak_last', array() );
	foreach ( array_slice( (array) ( $semak['masalah'] ?? array() ), 0, 10 ) as $m ) {
		$d['laman'][] = $m;
	}
	foreach ( array(
		'f11_printify_last' => array( 'Penyegerakan Printify', 3 * HOUR_IN_SECONDS ),
		'f11_pfj_last'      => array( 'Penjejak kos Printify', 2 * DAY_IN_SECONDS ),
	) as $k => $x ) {
		$l = get_option( $k, array() );
		if ( ! empty( $l['ralat'] ) ) {
			$d['laman'][] = $x[0] . ': ' . $l['ralat'];
		} elseif ( empty( $l['masa'] ) || strtotime( $l['masa'] ) < time() - $x[1] ) {
			$d['laman'][] = $x[0] . ' tidak berjalan sejak ' . ( empty( $l['masa'] ) ? 'dipasang' : f11_rg_masa( strtotime( $l['masa'] ) ) ) . '.';
		}
	}
	$pp = get_option( 'f11_ppj_last', array() );
	if ( ! empty( $pp['ralat'] ) ) {
		$d['laman'][] = 'Nombor jejak ke PayPal: ' . $pp['ralat'];
	}
	return $d;
}

/** Subjek + badan emel. */
function f11_rg_teks( $d ) {
	$n    = count( $d['baru'] );
	$subj = array();
	if ( $d['submit'] ) {
		$subj[] = count( $d['submit'] ) . ' perlu Submit';
	}
	if ( $d['sangkut'] ) {
		$subj[] = count( $d['sangkut'] ) . ' tersangkut';
	}
	if ( $d['laman'] ) {
		$subj[] = count( $d['laman'] ) . ' masalah laman';
	}
	$subj[] = $n ? $n . ' pesanan baru' : 'tiada pesanan baru';
	$b      = array( $n ? $n . ' pesanan baru dalam 24 jam lepas, jumlah $' . number_format( $d['jumlah'], 2 ) . ":\n- " . implode( "\n- ", $d['baru'] ) : 'Tiada pesanan baru dalam 24 jam lepas.' );
	if ( $d['submit'] ) {
		$b[] = "SUBMIT DI PRINTIFY SEKARANG (12 jam sudah berlalu)\n- " . implode( "\n- ", $d['submit'] ) . ( $d['kos'] ? "\nBaki Printify yang diperlukan: $" . number_format( $d['kos'] / 100, 2 ) : '' );
	}
	if ( $d['tunggu'] ) {
		$b[] = "BELUM BOLEH SUBMIT (pembeli masih boleh ubah atau batal)\n- " . implode( "\n- ", $d['tunggu'] );
	}
	if ( $d['sangkut'] ) {
		$b[] = "TERSANGKUT\n- " . implode( "\n- ", $d['sangkut'] );
	}
	if ( $d['laman'] ) {
		$b[] = "MASALAH LAMAN (hantar kepada Claude)\n- " . implode( "\n- ", $d['laman'] );
	}
	if ( ! $d['submit'] && ! $d['tunggu'] && ! $d['sangkut'] && ! $d['laman'] ) {
		$b[] = 'Laman, checkout dan Printify berjalan baik. Tiada apa-apa perlu dibuat.';
	}
	return array( 'Wallmotto ' . f11_rg_masa( time(), 'j M' ) . ': ' . implode( ', ', $subj ), implode( "\n\n", $b ) );
}

function f11_rg_hantar() {
	$d = f11_rg_data();
	$t = f11_rg_teks( $d );
	$k = f11_pfj_mail( $t[0], $t[1] );
	if ( $k ) {
		foreach ( $d['ids'] as $id ) { // Sudah disebut di sini: tiada emel "sedia" berasingan.
			$o = wc_get_order( $id );
			$o->update_meta_data( '_f11_rg_sedia', 1 );
			$o->save();
		}
	}
	update_option( 'f11_rg_last', array( 'masa' => gmdate( 'c' ), 'subjek' => $t[0], 'emel' => $k ), false );
	return $k;
}
add_action( F11_RG_HOOK, 'f11_rg_hantar' );

/** Setiap jam (9 pagi hingga 10 malam): emel sekali bagi pesanan yang baru cukup 12 jam. */
add_action(
	F11_PF_HOOK,
	static function () {
		$jam = (int) f11_rg_masa( time(), 'G' );
		if ( $jam < 9 || $jam >= 22 ) {
			return;
		}
		$baru = array();
		foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'processing' ), 'limit' => 100 ) ) as $o ) {
			if ( ! f11_order_is_digital( $o ) && f11_rg_menunggu_submit( $o ) && ! $o->get_meta( '_f11_rg_sedia' ) && f11_rg_bayar( $o ) + F11_RG_TUNGGU <= time() && ! f11_rg_sangkut( $o ) ) {
				$baru[] = $o;
			}
		}
		if ( $baru && f11_pfj_mail( 'Wallmotto: ' . count( $baru ) . ' pesanan sedia untuk Submit', "12 jam sudah berlalu. Buka Printify, Orders, dan tekan Submit:\n- " . implode( "\n- ", array_map( 'f11_rg_baris', $baru ) ) ) ) {
			foreach ( $baru as $o ) {
				$o->update_meta_data( '_f11_rg_sedia', 1 );
				$o->save();
			}
		}
	},
	30
);

add_action(
	'init',
	static function () {
		$n = wp_next_scheduled( F11_RG_HOOK );
		if ( $n && $n > time() + DAY_IN_SECONDS ) {
			wp_clear_scheduled_hook( F11_RG_HOOK );
			$n = false;
		}
		if ( ! $n ) {
			wp_schedule_event( f11_jam_my( '08:00' ), 'daily', F11_RG_HOOK );
		}
	}
);
add_action( 'switch_theme', static function () { wp_clear_scheduled_hook( F11_RG_HOOK ); } );

add_action(
	'rest_api_init',
	static function () {
		$admin = static fn() => current_user_can( 'manage_options' );
		register_rest_route(
			'f11/v1',
			'/ringkasan',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						$t = f11_rg_teks( f11_rg_data() );
						$n = wp_next_scheduled( F11_RG_HOOK );
						return array( 'subjek' => $t[0], 'teks' => $t[1], 'seterusnya' => $n ? gmdate( 'c', $n ) : null, 'terakhir' => get_option( 'f11_rg_last', null ) );
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'callback'            => static fn() => array( 'emel' => f11_rg_hantar() ),
				),
			)
		);
	}
);

<?php
/**
 * Fail digital tambahan 20% lebih murah (kajian 2 Jan 2027; belum live sehingga pemilik kata ya).
 * Barang pertama dalam troli harga penuh. Setiap fail digital selepas itu dapat diskaun; poster cetak tidak didiskaun.
 * Harga diubah pada baris troli, bukan melalui kupon: kupon kekal tutup, jadi tiada kotak kod di troli dan checkout.
 * Troli dikira semula setiap kali berubah: bila poster dibuang, fail digital pertama kembali ke harga penuh.
 */
defined( 'ABSPATH' ) || exit;

const F11_TAMBAH_PCT = 20;

/** Harga fail digital bila ia barang tambahan. */
function f11_tambah_price( $regular ) {
	return round( (float) $regular * ( 100 - F11_TAMBAH_PCT ) / 100, 2 );
}

add_action(
	'woocommerce_before_calculate_totals',
	static function ( $cart ) {
		$items = $cart->get_cart();
		$first = true; // belum jumpa barang harga penuh
		foreach ( $items as $i ) {
			if ( ! $i['data']->is_virtual() ) {
				$first = false;
				break;
			}
		}
		foreach ( $items as $i ) {
			$p = $i['data'];
			if ( ! $p->is_virtual() ) {
				continue;
			}
			$full = (float) $p->get_regular_price();
			if ( $full <= 0 ) {
				continue;
			}
			$p->set_price( $first ? $full : f11_tambah_price( $full ) );
			$first = false;
		}
	},
	20
);

/** Ayat laci "Added to your cart" untuk troli digital. */
function f11_tambah_note() {
	$full = 9.90; // harga fail digital semua design (harga rasmi 15 Dis 2026)
	return sprintf( 'Add another digital file and it’s %1$s instead of %2$s.', f11_money( f11_tambah_price( $full ) ), f11_money( $full ) );
}

/** Bahagian troli "Add another digital file": fail digital design lain, harga tambahan sudah dipapar. */
function f11_tambah_cart( $list ) {
	$cards = '';
	$was   = 0;
	$now   = 0;
	foreach ( $list as $p ) {
		$d = f11_product_data( $p );
		if ( empty( $d['digital'] ) ) {
			continue;
		}
		$v      = wc_get_product( $d['digital']['id'] );
		$was    = (float) $v->get_regular_price();
		$now    = f11_tambah_price( $was );
		$cards .= '<div class="f11-card"><a class="f11-card__a" href="' . esc_url( get_permalink( $p->get_id() ) ) . '"><span class="f11-card__frame">' . f11_card_media( $p, '(min-width: 1024px) 250px, 38vw' );
		$cards .= '</span><span class="f11-card__t">' . esc_html( $p->get_name() ) . '</span><span class="f11-card__s">Digital file, ' . esc_html( f11_money( $now ) ) . '</span></a>';
		$cards .= '<button type="button" class="f11-btn f11-btn--ghost f11-btn--sm" data-f11-add="' . (int) $d['digital']['id'] . '" aria-label="Add: ' . esc_attr( $p->get_name() ) . ', digital file">Add</button></div>';
	}
	if ( ! $cards ) {
		return '';
	}
	return '<section class="f11-more" data-f11-more aria-labelledby="f11-tambah-h"><div class="f11-more__in"><div class="f11-more__h">' . f11_icon( 'download', 22 )
		. '<div><h2 id="f11-tambah-h">Add another digital file for ' . esc_html( f11_money( $now ) ) . '</h2><p>Each extra file is ' . (int) F11_TAMBAH_PCT . '% off the usual ' . esc_html( f11_money( $was ) ) . '. No code needed.</p></div></div><div class="f11-more__grid">' . $cards . '</div></div></section>';
}

<?php
/**
 * Nombor jejak -> PayPal (v0.11.66, U5). PayPal melepaskan bayaran yang ditahan lebih cepat dan menerima jejak sebagai bukti
 * penghantaran jika pembeli membuat aduan. Pemalam WooCommerce PayPal Payments hanya menyediakan kotak isian manual; fail ini
 * memanggil pengawal jejak pemalam itu sendiri (host, token dan API v1/v2 ditentukan oleh pemalam) untuk setiap nombor jejak Printify.
 * Akaun mesti ada kebenaran "shipping/trackers" pada token PayPal; jika tiada, tiada apa dihantar dan GET melaporkannya.
 * REST (pentadbir) f11/v1/paypal-jejak: GET = kebenaran + pesanan yang belum dihantar; POST {hantar:ID}.
 */
defined( 'ABSPATH' ) || exit;

/** Bekas servis pemalam PayPal, atau null. */
function f11_ppj_bekas() {
	try {
		return class_exists( '\WooCommerce\PayPalCommerce\PPCP' ) ? \WooCommerce\PayPalCommerce\PPCP::container() : null;
	} catch ( Throwable $e ) {
		return null;
	}
}

/** Akaun PayPal kedai dibenarkan menghantar jejak? true, false atau ayat ralat. Token tidak pernah dipulangkan. */
function f11_ppj_boleh() {
	$c = f11_ppj_bekas();
	if ( ! $c ) {
		return 'pemalam PayPal tidak aktif';
	}
	try {
		return (bool) $c->get( 'api.bearer' )->bearer()->is_tracking_available();
	} catch ( Throwable $e ) {
		return 'PayPal: ' . sanitize_text_field( mb_substr( $e->getMessage(), 0, 160 ) );
	}
}

/** Nama syarikat Printify -> kod PayPal. Tidak dikenali = OTHER + nama asal. */
function f11_ppj_kurier( $nama ) {
	$n = strtolower( preg_replace( '/[^a-z0-9]+/i', '', (string) $nama ) );
	$m = array(
		'uspsinternational' => 'USPS',
		'usps'              => 'USPS',
		'upsmailinnovations' => 'UPS_MAIL_INNOVATIONS',
		'upsmi'             => 'UPS_MAIL_INNOVATIONS',
		'ups'               => 'UPS',
		'fedex'             => 'FEDEX',
		'dhlecommerce'      => 'DHL_GLOBAL_MAIL',
		'dhl'               => 'DHL',
		'ontrac'            => 'ONTRAC',
		'royalmail'         => 'ROYAL_MAIL',
		'canadapost'        => 'CA_CANADA_POST',
		'asendia'           => 'ASENDIA',
		'uniuni'            => 'UNIUNI',
		'veho'              => 'VEHO',
	);
	return $m[ $n ] ?? 'OTHER';
}

/** Hantar semua nombor jejak pesanan ini yang belum dihantar. Pulang array( dihantar => n, ralat => '' ). */
function f11_ppj_hantar( $o ) {
	$out = array( 'dihantar' => 0, 'ralat' => '' );
	if ( ! $o instanceof WC_Order || 0 !== strpos( (string) $o->get_payment_method(), 'ppcp' ) || ! $o->get_transaction_id() ) {
		return $out;
	}
	$semua = json_decode( (string) $o->get_meta( '_f11_tracking_all' ), true );
	$sudah = array_filter( explode( ',', (string) $o->get_meta( '_f11_ppj_sudah' ) ) );
	$baru  = array_filter( is_array( $semua ) ? $semua : array(), static fn( $s ) => ! empty( $s['number'] ) && ! in_array( (string) $s['number'], $sudah, true ) );
	if ( ! $baru ) {
		return $out;
	}
	$c     = f11_ppj_bekas();
	$boleh = f11_ppj_boleh();
	if ( true !== $boleh ) {
		$out['ralat'] = false === $boleh ? 'akaun PayPal belum dibenarkan menghantar jejak' : $boleh;
		return $out;
	}
	foreach ( $baru as $s ) {
		$kod = f11_ppj_kurier( $s['carrier'] ?? '' );
		try {
			$sh = $c->get( 'order-tracking.shipment.factory' )->create_shipment( $o->get_id(), $o->get_transaction_id(), (string) $s['number'], 'SHIPPED', $kod, 'OTHER' === $kod ? ( trim( (string) ( $s['carrier'] ?? '' ) ) ?: 'Carrier' ) : '', array() );
			$c->get( 'order-tracking.endpoint.controller' )->add_tracking_information( $sh, $o->get_id() );
			$o->read_meta_data( true ); // Pemalam menyimpan metanya sendiri pada salinan pesanan yang lain.
			$sudah[] = (string) $s['number'];
			$o->update_meta_data( '_f11_ppj_sudah', implode( ',', $sudah ) );
			$o->add_order_note( 'PayPal: nombor jejak ' . $s['number'] . ' dihantar.' );
			$o->save();
			++$out['dihantar'];
		} catch ( Throwable $e ) {
			$out['ralat'] = sanitize_text_field( mb_substr( $e->getMessage(), 0, 200 ) );
			wc_get_logger()->error( 'Pesanan ' . $o->get_id() . ': ' . $out['ralat'], array( 'source' => 'f11-paypal-jejak' ) );
		}
	}
	return $out;
}

/** Pesanan berjejak 60 hari lepas yang jejaknya belum sampai ke PayPal. */
function f11_ppj_tunggu() {
	$out = array();
	foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'processing', 'completed' ), 'limit' => 100, 'date_created' => '>' . ( time() - 60 * DAY_IN_SECONDS ) ) ) as $o ) {
		$semua = json_decode( (string) $o->get_meta( '_f11_tracking_all' ), true );
		$sudah = array_filter( explode( ',', (string) $o->get_meta( '_f11_ppj_sudah' ) ) );
		if ( is_array( $semua ) && 0 === strpos( (string) $o->get_payment_method(), 'ppcp' ) && $o->get_transaction_id() && array_diff( array_map( 'strval', array_column( $semua, 'number' ) ), $sudah ) ) {
			$out[] = $o;
		}
	}
	return $out;
}

/** Setiap jam, selepas penyegerakan Printify. */
function f11_ppj_sync() {
	$tunggu = f11_ppj_tunggu();
	$boleh  = $tunggu ? f11_ppj_boleh() : null;
	$last   = array( 'masa' => gmdate( 'c' ), 'boleh' => $boleh, 'dihantar' => 0, 'ralat' => '' );
	if ( false === $boleh ) { // Keadaan akaun, bukan kerosakan: jangan ulang dalam ringkasan setiap hari.
		$tunggu = array();
	}
	foreach ( $tunggu as $o ) {
		$r                 = f11_ppj_hantar( $o );
		$last['dihantar'] += $r['dihantar'];
		$last['ralat']     = $r['ralat'] ? '#' . $o->get_order_number() . ': ' . $r['ralat'] : $last['ralat'];
	}
	update_option( 'f11_ppj_last', $last, false );
}
add_action( F11_PF_HOOK, 'f11_ppj_sync', 20 );

add_action(
	'rest_api_init',
	static function () {
		$admin = static fn() => current_user_can( 'manage_options' );
		register_rest_route(
			'f11/v1',
			'/paypal-jejak',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static fn() => array( 'boleh' => f11_ppj_boleh(), 'menunggu' => array_map( static fn( $o ) => $o->get_id(), f11_ppj_tunggu() ), 'terakhir' => get_option( 'f11_ppj_last', null ) ),
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'args'                => array( 'hantar' => array( 'type' => 'integer', 'required' => true ) ),
					'callback'            => static fn( $req ) => f11_ppj_hantar( wc_get_order( $req['hantar'] ) ),
				),
			)
		);
	}
);

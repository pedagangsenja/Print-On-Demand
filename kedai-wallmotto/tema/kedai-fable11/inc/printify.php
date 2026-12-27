<?php
/**
 * Penyambung jejak Printify -> WooCommerce (v0.11.3, Azim lulus 18 Dis 2026).
 * Setiap jam: baca pesanan Printify kedai (API v1), padankan dengan pesanan Woo "processing", salin
 * syarikat penghantar + nombor jejak + pautan ke meta _f11_tracking_* (dibaca Track your order dan emel "shipped"),
 * kemudian tukar status ke Completed bila Printify kata "fulfilled" (emel "shipped" keluar sendiri).
 * Token disimpan dalam pilihan f11_printify_token (autoload tidak). Ditulis melalui POST /f11/v1/printify
 * (pentadbir sahaja); REST tidak pernah memulangkan token.
 */
defined( 'ABSPATH' ) || exit;

const F11_PF_HOOK = 'f11_printify_sync';

/** Panggil API Printify (laluan tanpa versi = v1; 'v2/...' dibenarkan). Pulang array JSON atau WP_Error. */
function f11_pf_get( $path ) {
	$token = (string) get_option( 'f11_printify_token', '' );
	if ( '' === $token ) {
		return new WP_Error( 'f11_pf_token', 'Token Printify belum disimpan.' );
	}
	$r = wp_remote_get(
		'https://api.printify.com/' . ( preg_match( '#^v\d+/#', ltrim( $path, '/' ) ) ? '' : 'v1/' ) . ltrim( $path, '/' ),
		array(
			'timeout' => 30,
			'headers' => array( 'Authorization' => 'Bearer ' . $token ),
		)
	);
	if ( is_wp_error( $r ) ) {
		return $r;
	}
	$code = (int) wp_remote_retrieve_response_code( $r );
	if ( 200 !== $code ) {
		return new WP_Error( 'f11_pf_http', 'Printify HTTP ' . $code );
	}
	$d = json_decode( wp_remote_retrieve_body( $r ), true );
	return is_array( $d ) ? $d : new WP_Error( 'f11_pf_json', 'Jawapan Printify bukan JSON.' );
}

/** Kunci padanan pesanan Printify -> nombor pesanan Woo (pesanan import Woo menyimpan id Woo dalam metadata). */
function f11_pf_keys( $po ) {
	$m    = isset( $po['metadata'] ) && is_array( $po['metadata'] ) ? $po['metadata'] : array();
	$keys = array();
	foreach ( array( $m['shop_order_id'] ?? '', $m['shop_order_label'] ?? '', $po['external_id'] ?? '' ) as $k ) {
		$k = ltrim( trim( (string) $k ), '#' );
		if ( '' !== $k ) {
			$keys[] = $k;
		}
	}
	return array_unique( $keys );
}

/** Satu pusingan. Pulang ringkasan (juga disimpan dalam f11_printify_last). */
function f11_pf_sync() {
	$out    = array( 'masa' => gmdate( 'c' ), 'woo' => 0, 'printify' => 0, 'padan' => 0, 'jejak' => 0, 'siap' => 0, 'ralat' => '' );
	$orders = wc_get_orders(
		array(
			'type'         => 'shop_order',
			'status'       => array( 'processing' ),
			'limit'        => 100,
			'date_created' => '>' . ( time() - 90 * DAY_IN_SECONDS ),
		)
	);
	$want = array();
	foreach ( $orders as $o ) {
		if ( ! f11_order_is_digital( $o ) ) {
			$want[ (string) $o->get_id() ]         = $o;
			$want[ (string) $o->get_order_number() ] = $o;
		}
	}
	$out['woo'] = count( $orders );
	if ( $want ) {
		$shop   = (int) get_option( 'f11_printify_shop', 30179103 );
		$oldest = time();
		foreach ( $want as $o ) {
			$oldest = min( $oldest, $o->get_date_created() ? $o->get_date_created()->getTimestamp() : time() );
		}
		$done = array();
		for ( $page = 1; $page <= 20; $page++ ) {
			$d = f11_pf_get( 'shops/' . $shop . '/orders.json?limit=50&page=' . $page );
			if ( is_wp_error( $d ) ) {
				$out['ralat'] = $d->get_error_message();
				break;
			}
			$list = isset( $d['data'] ) && is_array( $d['data'] ) ? $d['data'] : array();
			$out['printify'] += count( $list );
			$stop = ! $list;
			foreach ( $list as $po ) {
				if ( isset( $po['created_at'] ) && strtotime( $po['created_at'] ) < $oldest - 2 * DAY_IN_SECONDS ) {
					$stop = true;
				}
				foreach ( f11_pf_keys( $po ) as $k ) {
					if ( isset( $want[ $k ] ) && empty( $done[ $want[ $k ]->get_id() ] ) ) {
						$done[ $want[ $k ]->get_id() ] = 1;
						++$out['padan'];
						$r = f11_pf_apply( $want[ $k ], $po );
						$out['jejak'] += $r[0];
						$out['siap']  += $r[1];
						break;
					}
				}
			}
			if ( $stop || empty( $d['next_page_url'] ) ) {
				break;
			}
		}
	}
	update_option( 'f11_printify_last', $out, false );
	return $out;
}

/** Salin jejak + tukar status. Pulang array( jejak_baharu 0|1, siap 0|1 ). */
function f11_pf_apply( $order, $po ) {
	$ship = array();
	foreach ( (array) ( $po['shipments'] ?? array() ) as $s ) {
		if ( ! empty( $s['number'] ) ) {
			$ship[] = array(
				'carrier' => sanitize_text_field( (string) ( $s['carrier'] ?? '' ) ),
				'number'  => sanitize_text_field( (string) $s['number'] ),
				'url'     => esc_url_raw( (string) ( $s['url'] ?? '' ) ),
			);
		}
	}
	$new = 0;
	f11_pf_catat( $order, $po ); // v0.11.66: nombor, status dan kos Printify.
	$old = json_decode( (string) $order->get_meta( '_f11_tracking_all' ), true );
	if ( $ship && wp_list_pluck( is_array( $old ) ? $old : array(), 'number' ) !== wp_list_pluck( $ship, 'number' ) ) { // v0.11.51: juga bila bungkusan kedua menyusul
		$order->update_meta_data( '_f11_tracking_number', $ship[0]['number'] );
		$order->update_meta_data( '_f11_tracking_url', $ship[0]['url'] );
		$order->update_meta_data( '_f11_tracking_carrier', $ship[0]['carrier'] );
		$order->update_meta_data( '_f11_tracking_all', wp_json_encode( $ship ) );
		$order->add_order_note( 'Printify: dihantar. ' . implode( '; ', array_map( static fn( $s ) => trim( $s['carrier'] . ' ' . $s['number'] ), $ship ) ) );
		$new = 1;
	}
	$order->save();
	$status = (string) ( $po['status'] ?? '' );
	if ( 'fulfilled' === $status && $order->has_status( 'processing' ) ) {
		$order->update_status( 'completed', 'Printify: status fulfilled.' );
		return array( $new, 1 );
	}
	return array( $new, 0 );
}

add_action( F11_PF_HOOK, 'f11_pf_sync' );

add_action(
	'init',
	static function () {
		if ( '' !== (string) get_option( 'f11_printify_token', '' ) && ! wp_next_scheduled( F11_PF_HOOK ) ) {
			wp_schedule_event( time() + 300, 'hourly', F11_PF_HOOK );
		}
	}
);

add_action(
	'switch_theme',
	static function () {
		wp_clear_scheduled_hook( F11_PF_HOOK );
	}
);

add_action(
	'rest_api_init',
	static function () {
		$admin = static fn() => current_user_can( 'manage_options' );
		register_rest_route(
			'f11/v1',
			'/printify',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						$t = (string) get_option( 'f11_printify_token', '' );
						return array(
							'token_ada'  => '' !== $t,
							'token_hujung' => '' !== $t ? substr( $t, -4 ) : '',
							'shop'       => (int) get_option( 'f11_printify_shop', 30179103 ),
							'jadual_seterusnya' => wp_next_scheduled( F11_PF_HOOK ) ? gmdate( 'c', wp_next_scheduled( F11_PF_HOOK ) ) : null,
							'terakhir'   => get_option( 'f11_printify_last', null ),
						);
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'args'                => array(
						'token' => array( 'type' => 'string' ),
						'shop'  => array( 'type' => 'integer' ),
						'sync'  => array( 'type' => 'boolean' ),
					),
					'callback'            => static function ( $req ) {
						if ( null !== $req['token'] ) {
							update_option( 'f11_printify_token', trim( (string) $req['token'] ), false );
						}
						if ( null !== $req['shop'] ) {
							update_option( 'f11_printify_shop', (int) $req['shop'], false );
						}
						$res = array( 'disimpan' => true );
						if ( $req['sync'] ) {
							$res['sync'] = f11_pf_sync();
						}
						return $res;
					},
				),
			)
		);
	}
);

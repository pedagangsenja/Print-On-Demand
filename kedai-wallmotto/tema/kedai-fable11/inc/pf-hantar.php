<?php
/**
 * Pesanan cetak -> Printify terus melalui API (v0.11.66, Azim lulus 28 Dis 2026: U1).
 * Bila pesanan dibayar ("processing"), cetakan dihantar sebagai SATU pesanan Printify dengan product_id + variant_id.
 * Pembekal dipilih ikut negara dan saiz (f11_pfj_route, keputusan K5c + K10b): AS = Today's Graphics, 24x36 dan luar AS = Printify Choice.
 * Pesanan Printify kekal "on-hold" sehingga pemilik tekan Submit di Printify: kod ini TIDAK memanggil send_to_production dan tidak membayar apa-apa.
 *
 * Produk baharu tidak perlu dipetakan: SKU variasi Woo = SKU Printify, dan dua produk Printify bagi satu design berkongsi kod [SD045A-0023] dalam tajuk (SKU = kod itu + saiz, v0.11.88).
 * Elak pendua: kunci setiap pesanan + semak senarai pesanan Printify (external_id = nombor pesanan Woo) sebelum mencipta.
 * Suis: pilihan f11_pf_hantar (masa mula, 0 = tutup). Bila hidup, webhook Woo "Printify order" MESTI dijeda.
 * REST (pentadbir) f11/v1/printify-hantar: GET = status; POST {hidup:bool} | {semak:ID} (kering) | {hantar:ID}.
 */
defined( 'ABSPATH' ) || exit;

/** Hantar JSON ke API Printify. Pulang array atau WP_Error (data: status + tetap = ralat yang tidak pulih sendiri). */
function f11_pf_post( $path, $body ) {
	$token = (string) get_option( 'f11_printify_token', '' );
	if ( '' === $token ) {
		return new WP_Error( 'f11_pf_token', 'Token Printify belum disimpan.', array( 'tetap' => true ) );
	}
	$r = wp_remote_post(
		'https://api.printify.com/v1/' . ltrim( $path, '/' ),
		array(
			'timeout' => 45,
			'headers' => array( 'Authorization' => 'Bearer ' . $token, 'Content-Type' => 'application/json' ),
			'body'    => wp_json_encode( $body ),
		)
	);
	if ( is_wp_error( $r ) ) {
		return $r;
	}
	$code = (int) wp_remote_retrieve_response_code( $r );
	$d    = json_decode( (string) wp_remote_retrieve_body( $r ), true );
	if ( $code < 200 || $code > 299 || ! is_array( $d ) ) {
		$sebab = is_array( $d ) ? trim( (string) ( $d['message'] ?? '' ) . ' ' . ( is_scalar( $d['errors']['reason'] ?? null ) ? $d['errors']['reason'] : wp_json_encode( $d['errors'] ?? '' ) ) ) : '';
		return new WP_Error( 'f11_pf_http', 'Printify HTTP ' . $code . ( $sebab ? ': ' . sanitize_text_field( mb_substr( $sebab, 0, 300 ) ) : '' ), array( 'status' => $code, 'tetap' => $code >= 400 && $code < 500 && ! in_array( $code, array( 408, 429 ), true ) ) );
	}
	return $d;
}

/**
 * Peta katalog Printify: 'sku' => [SKU => [kod, vid]], 'produk' => [kod => [pembekal => [id, vid => tersedia]]].
 * Disimpan 12 jam; $baru = baca semula jika lebih 2 minit (cth. SKU produk baharu belum ada dalam peta).
 */
function f11_pf_peta( $baru = false ) {
	$p = get_option( 'f11_pf_peta', array() );
	if ( ! empty( $p['sku'] ) && ( $p['masa'] ?? 0 ) > time() - ( $baru ? 2 * MINUTE_IN_SECONDS : 12 * HOUR_IN_SECONDS ) ) {
		return $p;
	}
	$shop = (int) get_option( 'f11_printify_shop', 30179103 );
	$out  = array( 'masa' => time(), 'sku' => array(), 'produk' => array() );
	for ( $page = 1; $page <= 200; $page++ ) {
		$d = f11_pf_get( 'shops/' . $shop . '/products.json?limit=50&page=' . $page );
		if ( is_wp_error( $d ) ) {
			return ! empty( $p['sku'] ) ? $p : $d; // Peta lama lebih baik daripada tiada.
		}
		foreach ( (array) ( $d['data'] ?? array() ) as $x ) {
			if ( ! empty( $x['is_deleted'] ) || ! preg_match( '/\[([A-Za-z0-9-]+)\]/', (string) ( $x['title'] ?? '' ), $m ) ) {
				continue;
			}
			$vid = array();
			foreach ( (array) ( $x['variants'] ?? array() ) as $v ) {
				if ( ! empty( $v['is_enabled'] ) ) {
					$vid[ (int) $v['id'] ] = ! empty( $v['is_available'] );
					if ( ! empty( $v['sku'] ) ) {
						$out['sku'][ (string) $v['sku'] ] = array( $m[1], (int) $v['id'] );
					}
				}
			}
			$out['produk'][ $m[1] ][ (int) $x['print_provider_id'] ] = array( 'id' => (string) $x['id'], 'vid' => $vid );
		}
		if ( empty( $d['next_page_url'] ) ) {
			break;
		}
	}
	update_option( 'f11_pf_peta', $out, false );
	return $out;
}

/** Pembekal bagi satu saiz ke satu negara. */
function f11_pf_pembekal( $country, $size ) {
	$r = f11_pfj_route();
	$z = 'US' === strtoupper( (string) $country ) ? 'us' : 'intl';
	return (int) ( $r[ $z ]['by_size'][ $size ] ?? 0 );
}

/** Baris Printify bagi satu SKU variasi Woo. Pulang array( product_id, variant_id ) atau WP_Error (tetap). */
function f11_pf_baris( $sku, $size, $country ) {
	$gagal = static fn( $s ) => new WP_Error( 'f11_pf_peta', $s, array( 'tetap' => true ) );
	if ( '' === (string) $sku ) {
		return $gagal( 'variasi tiada SKU Printify' );
	}
	$pp = f11_pf_pembekal( $country, $size );
	foreach ( array( false, true ) as $baru ) {
		$p = f11_pf_peta( $baru );
		if ( is_wp_error( $p ) ) {
			return $p;
		}
		$k   = $p['sku'][ (string) $sku ] ?? null;
		$prd = $k ? ( $p['produk'][ $k[0] ][ $pp ] ?? null ) : null;
		if ( $prd && isset( $prd['vid'][ $k[1] ] ) ) {
			return array( 'product_id' => $prd['id'], 'variant_id' => $k[1], 'ada' => $prd['vid'][ $k[1] ], 'pembekal' => $pp );
		}
	}
	return $gagal( $k ? 'design ' . $k[0] . ' saiz ' . $size . ' tiada pada ' . f11_pfj_pp_name( $pp ) : 'SKU ' . $sku . ' tidak dijumpai di Printify' );
}

/** Alamat penghantaran dalam bentuk Printify. AS, Kanada dan Australia guna kod negeri; negara lain guna nama wilayah. */
function f11_pf_alamat( $o ) {
	$c = $o->get_shipping_country();
	$s = $o->get_shipping_state();
	if ( ! in_array( $c, array( 'US', 'CA', 'AU' ), true ) ) {
		$n = WC()->countries->get_states( $c );
		$s = is_array( $n ) && isset( $n[ $s ] ) ? html_entity_decode( $n[ $s ], ENT_QUOTES, 'UTF-8' ) : $s;
	}
	return array(
		'first_name' => $o->get_shipping_first_name() ? $o->get_shipping_first_name() : $o->get_billing_first_name(),
		'last_name'  => $o->get_shipping_last_name() ? $o->get_shipping_last_name() : $o->get_billing_last_name(),
		'email'      => $o->get_billing_email(),
		'phone'      => (string) ( $o->get_shipping_phone() ? $o->get_shipping_phone() : $o->get_billing_phone() ),
		'country'    => $c,
		'region'     => (string) $s,
		'address1'   => $o->get_shipping_address_1(),
		'address2'   => $o->get_shipping_address_2(),
		'city'       => $o->get_shipping_city(),
		'zip'        => $o->get_shipping_postcode(),
	);
}

/** Badan pesanan Printify bagi satu pesanan Woo. Pulang array atau WP_Error. */
function f11_pf_badan( $o ) {
	$a = f11_pf_alamat( $o );
	if ( '' === $a['country'] || '' === $a['address1'] ) {
		return new WP_Error( 'f11_pf_alamat', 'pesanan tiada alamat penghantaran', array( 'tetap' => true ) );
	}
	$baris = array();
	foreach ( f11_order_parts( $o )['prints'] as $i ) {
		$p   = $i->get_product();
		$qty = (int) $i->get_quantity() + (int) $o->get_qty_refunded_for_item( $i->get_id() ); // Nilai dibayar balik adalah negatif.
		if ( $qty < 1 ) {
			continue;
		}
		$b = f11_pf_baris( $p ? $p->get_sku() : '', (string) $i->get_meta( 'pa_size' ), $a['country'] );
		if ( is_wp_error( $b ) ) {
			return new WP_Error( $b->get_error_code(), $i->get_name() . ': ' . $b->get_error_message(), $b->get_error_data() );
		}
		$k = $b['product_id'] . ':' . $b['variant_id'];
		if ( isset( $baris[ $k ] ) ) {
			$baris[ $k ]['quantity'] += $qty;
		} else {
			$baris[ $k ] = array( 'product_id' => $b['product_id'], 'variant_id' => $b['variant_id'], 'quantity' => $qty );
		}
	}
	if ( ! $baris ) {
		return new WP_Error( 'f11_pf_kosong', 'tiada cetakan untuk dihantar', array( 'tetap' => true ) );
	}
	return array(
		'external_id'                => (string) $o->get_id(),
		'label'                      => 'Woo #' . $o->get_order_number(),
		'line_items'                 => array_values( $baris ),
		'shipping_method'            => 1,
		'is_printify_express'        => false,
		'send_shipping_notification' => false,
		'address_to'                 => $a,
	);
}

/** Cap jari alamat + barang, untuk mengesan pesanan yang diubah selepas dihantar. */
function f11_pf_cap( $badan ) {
	unset( $badan['label'] );
	return md5( (string) wp_json_encode( $badan ) );
}

/** Cari pesanan Printify yang sudah wujud bagi pesanan ini (tidak dibatalkan). Pulang pesanan, null atau WP_Error. */
function f11_pf_cari( $o ) {
	$shop = (int) get_option( 'f11_printify_shop', 30179103 );
	$mula = $o->get_date_created() ? $o->get_date_created()->getTimestamp() - DAY_IN_SECONDS : 0;
	$mahu = array_unique( array( (string) $o->get_id(), (string) $o->get_order_number() ) );
	for ( $page = 1; $page <= 20; $page++ ) {
		$d = f11_pf_get( 'shops/' . $shop . '/orders.json?limit=50&page=' . $page );
		if ( is_wp_error( $d ) ) {
			return $d;
		}
		foreach ( (array) ( $d['data'] ?? array() ) as $po ) {
			if ( isset( $po['created_at'] ) && strtotime( $po['created_at'] ) < $mula ) {
				return null;
			}
			if ( 'canceled' !== ( $po['status'] ?? '' ) && array_intersect( $mahu, f11_pf_keys( $po ) ) ) {
				return $po;
			}
		}
		if ( empty( $d['next_page_url'] ) ) {
			break;
		}
	}
	return null;
}

/** Simpan status + kos semasa Printify pada pesanan (tanpa save). */
function f11_pf_catat( $o, $po ) {
	$o->update_meta_data( '_f11_printify_order', sanitize_text_field( (string) ( $po['id'] ?? '' ) ) );
	if ( ! empty( $po['status'] ) ) {
		$o->update_meta_data( '_f11_pf_status', sanitize_key( $po['status'] ) );
		$o->update_meta_data( '_f11_pf_kos', (int) ( $po['total_price'] ?? 0 ) + (int) ( $po['total_shipping'] ?? 0 ) + (int) ( $po['total_tax'] ?? 0 ) );
	}
}

/** Hantar satu pesanan. Pulang array( hasil, ... ); selamat dipanggil berulang kali. */
function f11_pf_hantar( $order_id ) {
	$mula = (int) get_option( 'f11_pf_hantar', 0 );
	$o    = wc_get_order( $order_id );
	if ( ! $mula || ! $o instanceof WC_Order || ! $o->has_status( 'processing' ) || f11_order_is_digital( $o ) ) {
		return array( 'hasil' => 'langkau' );
	}
	if ( $o->get_meta( '_f11_printify_order' ) ) {
		return array( 'hasil' => 'sudah', 'printify' => $o->get_meta( '_f11_printify_order' ) );
	}
	if ( $o->get_date_created() && $o->get_date_created()->getTimestamp() < $mula ) {
		return array( 'hasil' => 'langkau', 'sebab' => 'pesanan sebelum suis dihidupkan' );
	}
	$kunci = 'f11_pf_kunci_' . $o->get_id();
	if ( ! add_option( $kunci, time(), '', false ) ) {
		if ( (int) get_option( $kunci ) > time() - 10 * MINUTE_IN_SECONDS ) {
			return array( 'hasil' => 'sedang' );
		}
		update_option( $kunci, time(), false );
	}
	try {
		$badan = f11_pf_badan( $o );
		$ada   = is_wp_error( $badan ) ? $badan : f11_pf_cari( $o );
		if ( ! is_wp_error( $ada ) && ! $ada ) {
			$r = f11_pf_post( 'shops/' . (int) get_option( 'f11_printify_shop', 30179103 ) . '/orders.json', $badan );
			if ( is_wp_error( $r ) || empty( $r['id'] ) ) {
				$ada = is_wp_error( $r ) ? $r : new WP_Error( 'f11_pf_json', 'Printify tidak memulangkan nombor pesanan.' );
			} else {
				$ada = f11_pf_get( 'shops/' . (int) get_option( 'f11_printify_shop', 30179103 ) . '/orders/' . rawurlencode( $r['id'] ) . '.json' );
				$ada = is_wp_error( $ada ) ? array( 'id' => $r['id'] ) : $ada;
			}
		}
		if ( is_wp_error( $ada ) ) {
			return f11_pf_gagal( $o, $ada );
		}
		$o = wc_get_order( $order_id );
		f11_pf_catat( $o, $ada );
		$o->update_meta_data( '_f11_pf_cap', f11_pf_cap( $badan ) );
		$o->delete_meta_data( '_f11_pf_ralat' );
		$o->add_order_note( 'Printify: pesanan dihantar (' . $ada['id'] . '), menunggu Submit.' );
		$o->save();
		return array( 'hasil' => 'dihantar', 'printify' => $ada['id'], 'status' => $ada['status'] ?? '' );
	} finally {
		delete_option( $kunci );
	}
}

/** Rekod kegagalan. Emel sekali: terus jika ralat tetap, selepas cubaan kedua jika ralat sementara. Cuba semula setiap jam. */
function f11_pf_gagal( $o, $e ) {
	$lama = json_decode( (string) $o->get_meta( '_f11_pf_ralat' ), true );
	$n    = (int) ( $lama['n'] ?? 0 ) + 1;
	$t    = (array) $e->get_error_data();
	$emel = empty( $lama['emel'] ) && ( ! empty( $t['tetap'] ) || $n >= 2 );
	$o->update_meta_data( '_f11_pf_ralat', wp_json_encode( array( 'n' => $n, 'sebab' => $e->get_error_message(), 'emel' => $emel || ! empty( $lama['emel'] ) ) ) );
	$o->save();
	if ( $emel ) {
		f11_pfj_mail( 'Wallmotto: pesanan #' . $o->get_order_number() . ' BELUM masuk Printify', 'Pesanan cetak #' . $o->get_order_number() . " sudah dibayar tetapi tidak dapat dihantar ke Printify.\n\nSebab: " . $e->get_error_message() . "\n\nSistem mencuba semula setiap jam. Hantar emel ini kepada Claude untuk dibaiki." );
	}
	return array( 'hasil' => 'gagal', 'sebab' => $e->get_error_message(), 'cubaan' => $n );
}

// Selepas bayaran: di latar belakang, supaya checkout tidak menunggu Printify.
add_action(
	'woocommerce_order_status_processing',
	static function ( $id ) {
		if ( get_option( 'f11_pf_hantar', 0 ) && function_exists( 'as_enqueue_async_action' ) && ! as_has_scheduled_action( 'f11_pf_hantar_satu', array( (int) $id ), 'f11-printify' ) ) {
			as_enqueue_async_action( 'f11_pf_hantar_satu', array( (int) $id ), 'f11-printify' );
		}
	},
	30
);
add_action( 'f11_pf_hantar_satu', 'f11_pf_hantar' );

// Setiap jam, sebelum penyegerakan jejak: cuba semula pesanan yang belum masuk.
add_action(
	F11_PF_HOOK,
	static function () {
		if ( ! get_option( 'f11_pf_hantar', 0 ) ) {
			return;
		}
		foreach ( wc_get_orders( array( 'type' => 'shop_order', 'status' => array( 'processing' ), 'limit' => 50, 'date_created' => '>' . ( time() - 60 * DAY_IN_SECONDS ) ) ) as $o ) {
			if ( ! $o->get_meta( '_f11_printify_order' ) ) {
				f11_pf_hantar( $o->get_id() );
			}
		}
	},
	5
);

// Pesanan dibatalkan atau dibayar balik penuh selepas masuk Printify: ingatkan supaya tidak di-Submit.
foreach ( array( 'cancelled', 'refunded' ) as $f11_st ) {
	add_action(
		'woocommerce_order_status_' . $f11_st,
		static function ( $id, $o = null ) {
			$o = $o instanceof WC_Order ? $o : wc_get_order( $id );
			$s = $o ? (string) $o->get_meta( '_f11_pf_status' ) : '';
			if ( $o && $o->get_meta( '_f11_printify_order' ) && ! in_array( $s, array( 'canceled', 'fulfilled' ), true ) ) {
				f11_pfj_mail( 'Wallmotto: JANGAN Submit pesanan #' . $o->get_order_number(), 'Pesanan #' . $o->get_order_number() . " sudah dibatalkan atau dibayar balik di laman, tetapi masih ada di Printify.\n\nDi Printify, buka Orders, cari Woo #" . $o->get_order_number() . ' dan batalkan pesanan itu.' );
			}
		},
		20,
		2
	);
}

add_action(
	'rest_api_init',
	static function () {
		$admin = static fn() => current_user_can( 'manage_options' );
		register_rest_route(
			'f11/v1',
			'/printify-hantar',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => static function () {
						$p = f11_pf_peta();
						$m = (int) get_option( 'f11_pf_hantar', 0 );
						return array(
							'hidup_sejak' => $m ? gmdate( 'c', $m ) : null,
							'peta'        => is_wp_error( $p ) ? $p->get_error_message() : array( 'masa' => gmdate( 'c', $p['masa'] ), 'design' => count( $p['produk'] ), 'sku' => count( $p['sku'] ) ),
							'masalah'     => f11_pf_semak_sku(),
						);
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'args'                => array(
						'hidup'  => array( 'type' => 'boolean' ),
						'peta'   => array( 'type' => 'boolean' ),
						'semak'  => array( 'type' => 'integer' ),
						'hantar' => array( 'type' => 'integer' ),
					),
					'callback'            => static function ( $req ) {
						$res = array();
						if ( null !== $req['hidup'] ) {
							update_option( 'f11_pf_hantar', $req['hidup'] ? time() : 0, false );
							$res['hidup'] = (bool) $req['hidup'];
						}
						if ( $req['peta'] ) {
							$p           = f11_pf_peta( true );
							$res['peta'] = is_wp_error( $p ) ? $p->get_error_message() : count( $p['sku'] );
						}
						if ( $req['semak'] ) {
							$o            = wc_get_order( $req['semak'] );
							$b            = $o instanceof WC_Order ? f11_pf_badan( $o ) : new WP_Error( 'x', 'tiada pesanan' );
							$res['semak'] = is_wp_error( $b ) ? $b->get_error_message() : $b;
						}
						if ( $req['hantar'] ) {
							$res['hantar'] = f11_pf_hantar( $req['hantar'] );
						}
						return $res;
					},
				),
			)
		);
	}
);

/** Setiap variasi cetak yang dijual mesti boleh dihantar ke AS dan luar AS. Pulang senarai masalah. */
function f11_pf_semak_sku() {
	$bad = array();
	foreach ( wc_get_products( array( 'type' => 'variable', 'status' => 'publish', 'limit' => -1 ) ) as $p ) {
		foreach ( $p->get_children() as $id ) {
			$v = wc_get_product( $id );
			$a = $v ? $v->get_attributes() : array();
			if ( ! $v || 'publish' !== $v->get_status() || 'unframed-print' !== ( $a['pa_format'] ?? '' ) ) {
				continue;
			}
			foreach ( array( 'US', 'GB' ) as $c ) {
				$b = f11_pf_baris( $v->get_sku(), (string) ( $a['pa_size'] ?? '' ), $c );
				if ( is_wp_error( $b ) ) {
					$bad[] = $p->get_name() . ' ' . ( $a['pa_size'] ?? '' ) . ' (' . $c . '): ' . $b->get_error_message();
				}
			}
		}
	}
	return array_values( array_unique( $bad ) );
}

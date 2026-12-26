<?php
/**
 * WooCommerce: tambah ke troli (sandaran tanpa skrip), kaedah penghantaran ikut jadual, lokasi lalai AS.
 */
defined( 'ABSPATH' ) || exit;

// Gaya lalai WooCommerce tidak dipakai; galeri lalai (zum, lightbox, slider) diganti galeri sendiri.
add_filter( 'woocommerce_enqueue_styles', '__return_empty_array' );
add_action(
	'after_setup_theme',
	function () {
		remove_theme_support( 'wc-product-gallery-zoom' );
		remove_theme_support( 'wc-product-gallery-lightbox' );
		remove_theme_support( 'wc-product-gallery-slider' );
	},
	30
);

// Pos seluruh dunia; kebanyakan pembeli di AS: lokasi pelanggan lalai = AS supaya kos pos dipapar dalam troli tanpa menaip alamat.
// Pembeli luar AS menukar negara di troli ("Change address") atau di checkout, dan kos pos dikira semula.
add_filter(
	'woocommerce_customer_default_location_array',
	function () {
		return array( 'country' => 'US', 'state' => '' );
	}
);

/** Cari ID variasi daripada pilihan (format, saiz, warna bingkai). */
function f11_find_variation( $product, $fmt, $size, $frame ) {
	$d = f11_product_data( $product );
	if ( 'digital' === $fmt ) {
		return isset( $d['digital']['id'] ) ? (int) $d['digital']['id'] : 0;
	}
	if ( 'unframed' === $fmt ) {
		return isset( $d['unframed'][ $size ]['id'] ) ? (int) $d['unframed'][ $size ]['id'] : 0;
	}
	if ( 'framed' === $fmt ) {
		return isset( $d['framed'][ $frame ][ $size ]['id'] ) ? (int) $d['framed'][ $frame ][ $size ]['id'] : 0;
	}
	return 0;
}

// Sandaran tanpa skrip: borang kotak beli dihantar terus ke pelayan.
add_action(
	'wp_loaded',
	function () {
		if ( empty( $_POST['f11_add'] ) || ! function_exists( 'WC' ) || ! WC()->cart ) { // phpcs:ignore
			return;
		}
		$p = wc_get_product( absint( $_POST['f11_add'] ) ); // phpcs:ignore
		if ( ! $p || ! $p->is_type( 'variable' ) ) {
			return;
		}
		$fmt   = isset( $_POST['f11_format'] ) ? sanitize_key( wp_unslash( $_POST['f11_format'] ) ) : ''; // phpcs:ignore
		$size  = isset( $_POST['f11_size'] ) ? sanitize_key( wp_unslash( $_POST['f11_size'] ) ) : ''; // phpcs:ignore
		$frame = isset( $_POST['f11_frame'] ) ? sanitize_key( wp_unslash( $_POST['f11_frame'] ) ) : 'black'; // phpcs:ignore
		$vid   = f11_find_variation( $p, $fmt, $size, $frame );
		if ( ! $vid ) {
			wc_add_notice( 'Choose a format and a size first.', 'error' );
			return;
		}
		$v = wc_get_product( $vid );
		if ( false !== WC()->cart->add_to_cart( $p->get_id(), 1, $vid, $v->get_variation_attributes() ) ) {
			wp_safe_redirect( wc_get_cart_url() );
			exit;
		}
	},
	20
);

// Kaedah penghantaran ikut jadual kos pos (f11_ship_table).
add_action(
	'woocommerce_shipping_init',
	function () {
		class F11_Shipping_Table extends WC_Shipping_Method {
			public function __construct( $instance_id = 0 ) {
				$this->id                 = 'f11_table';
				$this->instance_id        = absint( $instance_id );
				$this->method_title       = 'Poster shipping (Fable 11 table)';
				$this->method_description = 'First unframed print at the table rate, each extra unframed print at the extra-print rate. Framed prints at their own rate.';
				$this->supports           = array( 'shipping-zones' );
				$this->title              = 'Poster shipping';
				$this->enabled            = 'yes';
			}

			public function calculate_shipping( $package = array() ) {
				$cc    = isset( $package['destination']['country'] ) ? (string) $package['destination']['country'] : '';
				$zone  = f11_ship_zone( $cc );
				$rz    = f11_rate_zone( $cc ); // 'eu' = kadar termasuk VAT
				$t     = f11_ship_table( $rz );
				$units = array(); // setiap cetakan tanpa bingkai: array( kadar pertama, kadar tambahan )
				$framed = 0.0;
				$n      = 0;
				foreach ( $package['contents'] as $item ) {
					$v = $item['data'];
					if ( ! $v->needs_shipping() ) {
						continue;
					}
					$a    = $v->get_attributes();
					$f    = isset( $a['pa_format'] ) ? $a['pa_format'] : '';
					$s    = isset( $a['pa_size'] ) ? $a['pa_size'] : '';
					$kind = 0 === strpos( $f, 'framed-' ) ? 'framed' : 'unframed';
					if ( ! isset( $t[ $kind ][ $s ] ) ) {
						return; // Tiada kadar untuk item ini di zon ini (cth. bingkai ke luar AS): tiada pilihan pos ditawarkan.
					}
					$rate = (float) $t[ $kind ][ $s ];
					for ( $i = 0; $i < $item['quantity']; $i++ ) {
						++$n;
						if ( 'framed' === $kind ) {
							$framed += $rate; // Kadar tambahan bingkai belum disahkan: caj penuh setiap satu.
						} else {
							$units[] = array( $rate, f11_ship_extra( $t, $s ) );
						}
					}
				}
				if ( ! $n ) {
					return;
				}
				$cost = $framed;
				if ( $units ) {
					// Cetakan dengan kadar pertama tertinggi dicaj penuh; yang lain pada kadar tambahan masing-masing.
					usort( $units, static function ( $x, $y ) { return $y[0] <=> $x[0]; } );
					$cost += $units[0][0];
					for ( $i = 1, $c = count( $units ); $i < $c; $i++ ) {
						$cost += $units[ $i ][1];
					}
				}
				$names = WC()->countries->get_countries();
				$where = 'us' === $zone ? 'the US' : ( isset( $names[ $cc ] ) ? preg_replace( '/\s*\(.*\)$/', '', $names[ $cc ] ) : 'your country' );
				$this->add_rate(
					array(
						'id'      => $this->get_rate_id(),
						'label'   => sprintf( 'eu' === $rz ? 'Shipping to %s with VAT, %d %s' : 'Shipping to %s, %d %s', $where, $n, 1 === $n ? 'print' : 'prints' ),
						'cost'    => round( $cost, 2 ),
						'package' => $package,
					)
				);
			}
		}
	}
);
add_filter(
	'woocommerce_shipping_methods',
	function ( $m ) {
		$m['f11_table'] = 'F11_Shipping_Table';
		return $m;
	}
);

/* Kadence mencetak jejak laluannya sendiri di atas produk; halaman produk Fable 11 melukis jejaknya sendiri (.f11-crumb). */
add_filter( 'theme_mod_product_above_layout', static function () {
	return 'none';
} );

/* Muat turun digital: satu sahaja setiap pesanan (tiada pemilih kuantiti dalam troli). */
add_filter(
	'woocommerce_is_sold_individually',
	static function ( $sold, $product ) {
		return ( $product && $product->is_virtual() ) ? true : $sold;
	},
	10,
	2
);

/*
 * v0.11.63 (Audit Web 7): checkout ringan. Sejak WordPress 7.2, skrip notis (wp-notices) menarik wp-components, pustaka editor
 * 1.8 MB yang menjadi lebih separuh JavaScript checkout. Blok Cart dan Checkout hanya memakai stor notis itu; dua komponen yang
 * datang daripada pustaka (Slot, SnackbarList) tidak pernah dilukis di kedai. Di bahagian awam pergantungan itu dibuang, dan dua
 * komponen kosong disediakan supaya halaman tidak ranap jika versi akan datang melukisnya. Skrip yang menyenaraikan
 * wp-components sendiri tetap mendapatnya. Admin dan editor tidak disentuh.
 */
function f11_light_notices() {
	$n = wp_scripts()->query( 'wp-notices', 'registered' );
	if ( ! $n || ! in_array( 'wp-components', $n->deps, true ) ) {
		return;
	}
	$n->deps = array_values( array_diff( $n->deps, array( 'wp-components' ) ) );
	wp_add_inline_script( 'wp-notices', 'window.wp=window.wp||{};wp.components=wp.components||{Slot:function(){return null},SnackbarList:function(){return null}};', 'before' );
}
add_action( 'wp_enqueue_scripts', 'f11_light_notices', 1 );

/* Senarai muat awal WooCommerce disimpan seminggu dan masih menyebut pustaka itu, jadi ia ditapis di sini juga. */
add_filter(
	'wp_resource_hints',
	static function ( $urls, $type ) {
		if ( 'prefetch' !== $type && 'prerender' !== $type ) {
			return $urls;
		}
		return array_values(
			array_filter(
				(array) $urls,
				static function ( $u ) {
					$href = is_array( $u ) ? ( isset( $u['href'] ) ? $u['href'] : '' ) : $u;
					return ! preg_match( '#/wp-includes/js/dist/(?:components|rich-text)\.#', (string) $href );
				}
			)
		);
	},
	20,
	2
);

/*
 * Panaskan troli dan checkout: selepas "Add to cart", halaman produk meminta senarai skrip blok Cart dan Checkout
 * (senarai yang sama WooCommerce cetak sebagai rel=prefetch bila troli berisi) dan memuatnya semasa pelayar melahu.
 * Tanpa ini, pembeli yang menambah item tanpa muat semula halaman sampai ke checkout dengan cache kosong.
 */
add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'f11/v1',
			'/warm',
			array(
				'methods'             => 'GET',
				'permission_callback' => '__return_true',
				'callback'            => static function () {
					/* v0.11.63: senarai ini kosong bagi pelawat tanpa troli, jadi jawapannya tidak boleh dicache dan dikongsi. */
					nocache_headers();
					do_action( 'litespeed_control_set_nocache', 'f11 warm ikut troli' );
					f11_light_notices();
					if ( function_exists( 'wc_load_cart' ) && ! WC()->cart ) {
						wc_load_cart();
					}
					$out = array();
					foreach ( (array) apply_filters( 'wp_resource_hints', array(), 'prefetch' ) as $u ) {
						$href = is_array( $u ) ? ( isset( $u['href'] ) ? $u['href'] : '' ) : $u;
						if ( $href && 0 === strpos( $href, home_url( '/' ) ) ) {
							$out[] = esc_url_raw( $href );
						}
					}
					return rest_ensure_response( array( 'urls' => array_values( array_unique( $out ) ) ) );
				},
			)
		);
	}
);

/** v0.11.32 (pemilik 23 Dis 2026): laci, troli dan checkout sebut "Frame not included" pada poster cetak, kerana gambarnya berbingkai. */
add_filter( 'woocommerce_get_item_data', function ( $data, $item ) {
	if ( isset( $item['variation']['attribute_pa_format'] ) && 'unframed-print' === $item['variation']['attribute_pa_format'] ) {
		$data[] = array( 'key' => '', 'value' => 'Frame not included' );
	}
	return $data;
}, 10, 2 );

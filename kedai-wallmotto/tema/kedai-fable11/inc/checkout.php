<?php
/**
 * Troli dan checkout Fable 11: kepala dan kaki ringkas untuk checkout, cadangan cetakan kedua, baris jaminan.
 * Kandungan troli dan borang checkout dilukis oleh blok Cart dan Checkout WooCommerce; fail ini hanya membingkainya.
 */
defined( 'ABSPATH' ) || exit;

/** Checkout sebenar dan halaman bayar pesanan (bukan halaman "Order received"): kepala dan kaki ringkas, tiada menu. */
function f11_is_slim() {
	return function_exists( 'is_checkout' ) && is_checkout() && ( ! is_wc_endpoint_url() || f11_is_pay_view() );
}

function f11_header_slim() {
	$back = f11_is_pay_view() ? array( wc_get_page_permalink( 'shop' ), 'Shop' ) : array( wc_get_cart_url(), 'Cart' );
	?>
	<header class="f11-head f11-head--slim" id="masthead">
		<div class="f11-con f11-slim">
			<a class="f11-slim__back" href="<?php echo esc_url( $back[0] ); ?>"><?php echo f11_icon( 'chev', 18, '1.8' ); // phpcs:ignore ?><span><?php echo esc_html( $back[1] ); ?></span></a>
			<a class="f11-logo" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php bloginfo( 'name' ); ?></a>
			<span class="f11-slim__safe"><?php echo f11_icon( 'lock', 17, '1.7' ); // phpcs:ignore ?><span>Secure</span></span>
		</div>
	</header>
	<?php
}

function f11_footer_slim() {
	$links = array( 'Shipping' => 'shipping-and-delivery', 'Returns' => 'returns-and-replacements', 'Privacy' => 'privacy', 'Terms' => 'terms', 'Contact' => 'contact' );
	echo '<footer class="f11-foot f11-foot--slim" id="colophon"><nav class="f11-con f11-foot__mini" aria-label="Help">';
	foreach ( $links as $t => $slug ) {
		$p = get_page_by_path( $slug );
		echo '<a href="' . esc_url( $p ? get_permalink( $p ) : '#' ) . '">' . esc_html( $t ) . '</a>';
	}
	echo '</nav></footer>';
}

/** Produk untuk "Add another print": jualan silang item dalam troli, kemudian pilihan kedai; yang sudah dalam troli ditinggalkan. */
function f11_cart_suggest( $n = 3 ) {
	if ( ! function_exists( 'WC' ) || ! WC()->cart ) {
		return array();
	}
	$in = array();
	foreach ( WC()->cart->get_cart() as $item ) {
		$in[] = (int) $item['product_id'];
	}
	$ids = array_merge( array_map( 'intval', WC()->cart->get_cross_sells() ), array_map( 'intval', wc_get_featured_product_ids() ) );
	$out = array();
	foreach ( array_unique( $ids ) as $id ) {
		if ( in_array( $id, $in, true ) ) {
			continue;
		}
		$p = wc_get_product( $id );
		if ( $p && $p->is_type( 'variable' ) && $p->is_visible() ) {
			$out[] = $p;
		}
		if ( count( $out ) >= $n ) {
			break;
		}
	}
	return $out;
}

function f11_cart_more() {
	if ( ! function_exists( 'WC' ) || ! WC()->cart || WC()->cart->is_empty() ) {
		return '';
	}
	$list = f11_cart_suggest( 4 );
	if ( ! $list ) {
		return '';
	}
	$print = WC()->cart->needs_shipping();
	$cc    = WC()->customer ? (string) WC()->customer->get_shipping_country() : '';
	$zone  = f11_rate_zone( $cc ); // kadar ikut negara pos semasa pembeli ('us', 'eu' atau 'intl')
	$txt   = array();
	$tu    = f11_ship_table( 'us' );
	$tx    = f11_ship_table( 'intl' );
	foreach ( array( 'us', 'intl', 'eu' ) as $z ) {
		$t         = f11_ship_table( $z );
		$txt[ $z ] = array(
			$print ? 'Add another print and it ships for ' . f11_money( $t['extra'] ) : 'Add a print to your order',
			$print ? 'Shipping is charged once per order, not once per poster.' : 'The first print ships for ' . f11_money( min( $tu['unframed'] ) ) . ' in the US (from ' . f11_money( min( $tx['unframed'] ) ) . ' elsewhere), each extra print from ' . f11_money( $tu['extra'] ) . '.', // troli digital: tiada pilihan negara
		);
	}
	// Semua zon ditulis sebagai data-*: cart.js menukar ayat bila pembeli menukar negara pos tanpa muat semula.
	$out   = '<section class="f11-more" data-f11-more aria-labelledby="f11-more-h"><div class="f11-more__in">';
	$out  .= '<div class="f11-more__h">' . f11_icon( 'truck', 22 ) . '<div><h2 id="f11-more-h" data-f11-z data-us="' . esc_attr( $txt['us'][0] ) . '" data-intl="' . esc_attr( $txt['intl'][0] ) . '" data-eu="' . esc_attr( $txt['eu'][0] ) . '">' . esc_html( $txt[ $zone ][0] ) . '</h2>';
	$out  .= '<p data-f11-z data-us="' . esc_attr( $txt['us'][1] ) . '" data-intl="' . esc_attr( $txt['intl'][1] ) . '" data-eu="' . esc_attr( $txt['eu'][1] ) . '">' . esc_html( $txt[ $zone ][1] ) . '</p></div></div><div class="f11-more__grid">';
	foreach ( $list as $p ) {
		$d = f11_product_data( $p );
		if ( empty( $d['unframed']['11x14'] ) ) {
			continue;
		}
		$v    = $d['unframed']['11x14'];
		$out .= '<div class="f11-card"><a class="f11-card__a" href="' . esc_url( get_permalink( $p->get_id() ) ) . '"><span class="f11-card__frame">' . f11_card_media( $p, '(min-width: 1024px) 250px, 38vw' );
		$out .= '</span><span class="f11-card__t">' . esc_html( $p->get_name() ) . '</span><span class="f11-card__s">11×14, ' . esc_html( f11_money( $v['price'] ) ) . '</span></a>';
		$out .= '<button type="button" class="f11-btn f11-btn--ghost f11-btn--sm" data-f11-add="' . (int) $v['id'] . '" aria-label="Add: ' . esc_attr( $p->get_name() ) . ', printed poster 11×14">Add</button></div>';
	}
	$out .= '</div></div></section>';
	$dig  = f11_tambah_cart( $list );
	return f11_digital_only() ? $dig . $out : $out . $dig; // digital sahaja: fail digital dahulu; ada cetakan: cetakan kedua dahulu
}

/**
 * v0.11.21 (Audit GUI 1, G9): troli kosong papar poster pilihan kedai (produk "featured" = Our picks), bukan halaman kosong.
 * Sentiasa ditulis dalam halaman troli; cart.js membuka bila troli kosong dan menutup bila berisi (troli berubah tanpa muat semula).
 */
function f11_cart_picks( $n = 4 ) {
	if ( ! function_exists( 'wc_get_products' ) ) {
		return '';
	}
	$cards = '';
	$count = 0;
	foreach ( wc_get_products( array( 'featured' => true, 'limit' => $n * 2, 'status' => 'publish', 'orderby' => 'menu_order', 'order' => 'ASC' ) ) as $p ) {
		if ( ! $p || ! $p->is_visible() ) {
			continue;
		}
		$cards .= f11_card( $p );
		if ( ++$count >= $n ) {
			break;
		}
	}
	if ( ! $cards ) {
		return '';
	}
	$empty = ! WC()->cart || WC()->cart->is_empty();
	return '<section class="f11-con f11-picks" data-f11-picks aria-labelledby="f11-picks-h"' . ( $empty ? '' : ' hidden' ) . '><h2 class="f11-h2" id="f11-picks-h">Start with our picks</h2><div class="f11-grid f11-grid--4">' . $cards . '</div></section>';
}

/**
 * Baris jaminan + lencana cara bayar.
 * Troli dengan cetakan: ayat ganti percuma (disahkan pemilik). Troli digital sahaja: ayat muat turun.
 * Kedua-dua baris ditulis; cart.js menukar ikut isi troli semasa (troli boleh berubah tanpa muat semula).
 */
function f11_cart_assure() {
	$r = null;
	foreach ( f11_trust_rows() as $row ) {
		if ( 'shield' === $row[0] ) {
			$r = $row;
		}
	}
	$digital = function_exists( 'f11_digital_only' ) && f11_digital_only();
	$out     = '<div class="f11-assure">';
	// Bila sampai: diulang di troli dan checkout (Audit Web 2). Dua versi ditulis; cart.js menukar ikut negara pos.
	$cc  = function_exists( 'WC' ) && WC()->customer ? (string) WC()->customer->get_shipping_country() : '';
	$us  = f11_eta_text( time(), 'unframed' );
	$in  = f11_eta_text( time(), 'intl' ); // v0.11.56: tarikh sebenar menggantikan "2 to 8 weeks" (keputusan pemilik 26 Dis 2026)
	$eta = array(
		'us'   => $us ? 'Estimated delivery ' . $us : 'Printed to order in the USA',
		'intl' => $in ? 'Estimated delivery ' . $in : 'Usually arrives in ' . f11_eta_weeks_text( 'intl' ),
	);
	$out .= '<div class="f11-assure__row" data-f11-as="ship"' . ( $digital ? ' hidden' : '' ) . '>' . f11_icon( 'truck', 22 ) . '<div><div class="f11-assure__t" data-f11-z data-us="' . esc_attr( $eta['us'] ) . '" data-intl="' . esc_attr( $eta['intl'] ) . '">' . esc_html( $eta[ f11_ship_zone( $cc ) ] ) . '</div><div class="f11-assure__d" data-f11-z data-us="' . esc_attr( f11_print_origin( 'us' ) . ' We email your tracking number when it ships.' ) . '" data-intl="' . esc_attr( f11_print_origin( 'intl' ) . ' We email your tracking number when it ships.' ) . '">' . esc_html( f11_print_origin( f11_ship_zone( $cc ) ) ) . ' We email your tracking number when it ships.</div></div></div>';
	if ( $r ) {
		$out .= '<div class="f11-assure__row" data-f11-as="ship"' . ( $digital ? ' hidden' : '' ) . '>' . f11_icon( 'shield', 22 ) . '<div><div class="f11-assure__t">' . esc_html( $r[1] ) . '</div><div class="f11-assure__d">' . esc_html( $r[2] ) . '</div></div></div>';
	}
	$out .= '<div class="f11-assure__row" data-f11-as="digital"' . ( $digital ? '' : ' hidden' ) . '>' . f11_icon( 'download', 22 ) . '<div><div class="f11-assure__t">Download right after payment</div><div class="f11-assure__d">The link is on the confirmation page and in your email.</div></div></div>';
	return $out . f11_paybadges() . '</div>';
}

/**
 * Pilih negara pos di halaman troli. Blok Cart WooCommerce tiada kalkulator pos, jadi pembeli luar AS
 * tidak dapat melihat kos pos sebenar sebelum checkout. Pilihan ini menukar negara pos dalam stor troli
 * (cart.js), lalu baris Shipping dan jumlah dikira semula. Disorok bila troli digital sahaja.
 */
function f11_shipto_data() {
	if ( ! function_exists( 'WC' ) || ! WC()->countries ) {
		return array( 'cur' => 'US', 'list' => array() );
	}
	$cur  = WC()->customer ? (string) WC()->customer->get_shipping_country() : '';
	$all  = WC()->countries->get_shipping_countries();
	$list = array();
	if ( isset( $all['US'] ) ) {
		$list[] = array( 'US', 'United States' );
	}
	foreach ( $all as $cc => $name ) {
		if ( 'US' !== $cc ) {
			$list[] = array( $cc, html_entity_decode( $name, ENT_QUOTES, 'UTF-8' ) );
		}
	}
	return array( 'cur' => '' === $cur ? 'US' : $cur, 'list' => $list, 'vat' => f11_vat_countries() );
}
function f11_cart_shipto() {
	if ( ! function_exists( 'WC' ) || ! WC()->countries ) {
		return '';
	}
	$cur = WC()->customer ? (string) WC()->customer->get_shipping_country() : '';
	$cur = '' === $cur ? 'US' : $cur;
	$all = WC()->countries->get_shipping_countries();
	if ( count( $all ) < 2 ) {
		return '';
	}
	$digital = function_exists( 'f11_digital_only' ) && f11_digital_only();
	$out     = '<div class="f11-shipto" data-f11-as="ship"' . ( $digital ? ' hidden' : '' ) . '><label for="f11-shipto">Shipping to</label>';
	// Blok Cart menapis atribut value/selected pada <option>, jadi senarai negara diisi oleh cart.js daripada window.f11ship.
	$out    .= '<div class="f11-shipto__f"><select id="f11-shipto" data-f11-shipto autocomplete="country"><option>' . esc_html( isset( $all[ $cur ] ) ? $all[ $cur ] : $all['US'] ) . '</option></select></div>';
	// v0.11.56: tarikh sebenar (hari bekerja yang sama dengan halaman produk dan emel) menggantikan "usually takes 2 to 8 weeks".
	$n_d  = f11_eta_text( time(), 'intl' );
	$n_d  = $n_d ? 'Estimated delivery ' . $n_d . '.' : 'Delivery outside the US usually takes ' . f11_eta_weeks_text( 'intl' ) . '.';
	$n_i  = $n_d . ' Your country may charge import duties or taxes on delivery. Prices are in US dollars.';
	$n_e  = $n_d . ' Shipping to the EU, the UK and Norway already includes VAT. Prices are in US dollars.';
	$out .= '<p class="f11-shipto__n" data-f11-shipto-note data-f11-z data-us="' . esc_attr( $n_i ) . '" data-intl="' . esc_attr( $n_i ) . '" data-eu="' . esc_attr( $n_e ) . '"' . ( 'US' === $cur ? ' hidden' : '' ) . '>' . esc_html( 'eu' === f11_rate_zone( $cur ) ? $n_e : $n_i ) . '</p>';
	return $out . '</div>';
}

// Dipakai dalam kandungan blok halaman troli: [f11_more] di bawah senarai item, [f11_shipto] di atas butang Checkout, [f11_assure] di bawahnya.
add_shortcode( 'f11_more', 'f11_cart_more' );
add_shortcode( 'f11_shipto', 'f11_cart_shipto' );
add_shortcode( 'f11_assure', 'f11_cart_assure' );

/*
 * Pesanan digital sahaja: tiada penghantaran, jadi alamat jalan, bandar, negeri dan poskod tidak diminta.
 * Tinggal emel, negara dan nama. Peraturan lokaliti dipakai oleh borang (blok Checkout)
 * dan oleh semakan pelayan (Store API), jadi kedua-duanya sentiasa sama.
 */
function f11_digital_only() {
	return function_exists( 'WC' ) && WC()->cart && ! WC()->cart->is_empty() && ! WC()->cart->needs_shipping();
}
function f11_locale_digital( $fields ) {
	foreach ( array( 'address_1', 'address_2', 'city', 'state', 'postcode' ) as $k ) {
		$cur          = isset( $fields[ $k ] ) && is_array( $fields[ $k ] ) ? $fields[ $k ] : array();
		$fields[ $k ] = array_merge( $cur, array( 'required' => false, 'hidden' => true ) );
	}
	return $fields;
}
add_filter(
	'woocommerce_get_country_locale',
	function ( $locale ) {
		if ( f11_digital_only() ) {
			foreach ( $locale as $cc => $fields ) {
				$locale[ $cc ] = f11_locale_digital( $fields );
			}
		}
		return $locale;
	},
	20
);
add_filter(
	'woocommerce_get_country_locale_base',
	function ( $fields ) {
		return f11_digital_only() ? f11_locale_digital( $fields ) : $fields;
	},
	20
);
// Lokaliti disimpan dalam ingatan sebaik dikira; kira semula selepas troli dimuat supaya peraturan di atas tahu isi troli.
add_action(
	'woocommerce_cart_loaded_from_session',
	function () {
		if ( function_exists( 'WC' ) && WC()->countries ) {
			WC()->countries->locale = array();
		}
	}
);

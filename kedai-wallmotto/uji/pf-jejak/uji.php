<?php
/**
 * Ujian stub penjejak Printify (inc/pf-jejak.php) dengan data API sebenar 18 Dis 2026 (fixture dipangkas).
 * Jalankan: php uji.php  (tanpa WordPress). Keluar 1 jika ada ujian gagal.
 */
define( 'ABSPATH', __DIR__ );
define( 'DAY_IN_SECONDS', 86400 );
$GLOBALS['opt']  = array( 'f11_printify_token' => 'dummy' );
$GLOBALS['mail'] = array();
$GLOBALS['fx']   = array(
	'products' => json_decode( file_get_contents( __DIR__ . '/plist.json' ), true ),
	'234'      => json_decode( file_get_contents( __DIR__ . '/s234v2.json' ), true ),
	'99'       => json_decode( file_get_contents( __DIR__ . '/s99v2.json' ), true ),
);
$GLOBALS['down'] = false;

class WP_Error {
	public function __construct( public $code = '', public $msg = '' ) {}
	public function get_error_message() { return $this->msg; }
}
function is_wp_error( $x ) { return $x instanceof WP_Error; }
function get_option( $k, $d = false ) { return $GLOBALS['opt'][ $k ] ?? $d; }
function update_option( $k, $v, $a = null ) { $GLOBALS['opt'][ $k ] = $v; return true; }
function apply_filters( $h, $v ) { return $v; }
function add_action() {}
function add_filter() {}
function wp_date( $f ) { return gmdate( $f ); }
function is_email( $e ) { return false !== strpos( $e, '@' ); }
function sanitize_email( $e ) { return $e; }
function sanitize_text_field( $e ) { return $e; }
function esc_url_raw( $e ) { return $e; }
function wp_json_encode( $x ) { return json_encode( $x ); }
function wp_mail( $to, $s, $b ) { $GLOBALS['mail'][] = array( $to, $s, $b ); return true; }
function wc_get_product_id_by_sku( $sku ) { return '10689011312322212962' === $sku ? 30 : 0; }
class P { public function get_price() { return '27.90'; } }
function wc_get_product( $id ) { return new P(); }
function wp_remote_get( $url, $a ) {
	if ( $GLOBALS['down'] ) {
		return array( 'code' => 401, 'body' => '{}' );
	}
	$body = str_contains( $url, 'products.json' ) ? $GLOBALS['fx']['products']
		: ( str_contains( $url, 'print_providers/234/' ) ? $GLOBALS['fx']['234'] : $GLOBALS['fx']['99'] );
	if ( ! str_contains( $url, '/v2/' ) && ! str_contains( $url, 'products.json' ) ) {
		$body = array();
	}
	return array( 'code' => 200, 'body' => json_encode( $body ) );
}
function wp_remote_retrieve_response_code( $r ) { return $r['code']; }
function wp_remote_retrieve_body( $r ) { return $r['body']; }

require dirname( __DIR__, 2 ) . '/tema/kedai-fable11/inc/data.php';
require dirname( __DIR__, 2 ) . '/tema/kedai-fable11/inc/printify.php';
require dirname( __DIR__, 2 ) . '/tema/kedai-fable11/inc/pf-jejak.php';

$fail = 0;
function ok( $c, $m ) {
	global $fail;
	echo ( $c ? 'LULUS ' : 'GAGAL ' ) . $m . "\n";
	$fail += $c ? 0 : 1;
}
function last_mail() { return end( $GLOBALS['mail'] ) ?: array( '', '', '' ); }

// 1. Larian pertama: asas disimpan, emel "aktif", tiada masalah pos (jadual laman = kadar Printify 18 Dis).
$r = f11_pfj_run();
ok( 80 === $r['varian'], "asas 80 varian (16 produk x 5): {$r['varian']}" );
ok( $r['pos'] > 0 && '' === $r['ralat'], "kadar pos dibaca: {$r['pos']}" );
ok( 1 === count( $GLOBALS['mail'] ) && str_contains( last_mail()[1], 'aktif' ), 'emel pertama "penjejak aktif"' );
ok( array() === $r['masalah_pos'], 'tiada masalah pos: ' . implode( ' | ', $r['masalah_pos'] ) );
ok( 'hello@wallmotto.com' === last_mail()[0], 'emel ke hello@wallmotto.com' );

// 2. Tiada perubahan: tiada emel.
$r = f11_pfj_run();
ok( 0 === $r['perubahan'] && 1 === count( $GLOBALS['mail'] ), 'larian sama: tiada emel' );

// 3. Ubah kos TG 8x10, matikan stok 24x36 Choice, naikkan pos TG ke US.
foreach ( $GLOBALS['fx']['products']['data'] as &$p ) {
	if ( str_contains( $p['title'], 'Luck' ) ) {
		foreach ( $p['variants'] as &$v ) {
			if ( 234 === $p['print_provider_id'] && 114557 === $v['id'] ) { $v['cost'] = 565; }
			if ( 99 === $p['print_provider_id'] && 43150 === $v['id'] ) { $v['is_available'] = false; }
		}
		unset( $v );
	}
}
unset( $p );
foreach ( $GLOBALS['fx']['234']['data'] as &$x ) {
	if ( 114557 === $x['attributes']['variantId'] ) { $x['attributes']['shippingCost']['firstItem']['amount'] = 799; }
}
unset( $x );
$r = f11_pfj_run();
$b = last_mail()[2];
ok( 2 === count( $GLOBALS['mail'] ), 'perubahan: emel amaran dihantar' );
ok( str_contains( $b, '$5.15 -> $5.65 (harga laman $27.90)' ), 'kos 8x10 TG + harga laman' );
ok( str_contains( $b, 'TIDAK TERSEDIA' ) && str_contains( $b, '24x36 · Printify Choice' ), 'stok 24x36 Choice' );
ok( str_contains( $b, "Today's Graphics 8x10 ke US: item pertama $7.39 -> $7.99" ), 'pos TG berubah' );
ok( str_contains( $b, 'POS LAMAN LEBIH RENDAH' ) && str_contains( $b, 'rugi $0.60' ), 'pos melebihi caj laman' );
echo "---- emel amaran ----\n" . last_mail()[1] . "\n" . $b . "\n--------------------\n";

// 4. Sama lagi: tiada emel baharu (masalah pos sama tidak diulang).
f11_pfj_run();
ok( 2 === count( $GLOBALS['mail'] ), 'masalah sama tidak diulang' );

// 5. API gagal: satu emel ralat, kemudian senyap, kemudian emel pulih.
$GLOBALS['down'] = true;
$r = f11_pfj_run();
ok( 3 === count( $GLOBALS['mail'] ) && str_contains( last_mail()[1], 'GAGAL' ), 'emel ralat: ' . $r['ralat'] );
f11_pfj_run();
ok( 3 === count( $GLOBALS['mail'] ), 'ralat berulang: senyap' );
ok( 80 === count( get_option( 'f11_pfj_snap' )['v'] ), 'asas tidak dipadam semasa ralat' );
$GLOBALS['down'] = false;
f11_pfj_run();
ok( 4 === count( $GLOBALS['mail'] ) && str_contains( last_mail()[2], 'pulih' ), 'emel pulih' );

// 6. Paksa emel (ujian) bila tiada perubahan.
f11_pfj_run( true );
ok( 5 === count( $GLOBALS['mail'] ) && str_contains( last_mail()[2], 'Tiada perubahan' ), 'paksa_emel' );

echo $fail ? "$fail GAGAL\n" : "SEMUA LULUS\n";
exit( $fail ? 1 : 0 );

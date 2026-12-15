<?php
/**
 * Tetapan kedai ujian + produk contoh (laman ujian tempatan). Boleh dijalankan semula.
 * Guna: php setup.php plugin   kemudian   php setup.php shop
 */
require_once '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/plugin.php';
require_once ABSPATH . 'wp-admin/includes/image.php';
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
wp_set_current_user( 1 );
$step = '';

if ( 'plugin' === $step ) {
	$r = activate_plugin( 'woocommerce/woocommerce.php' );
	echo is_wp_error( $r ) ? $r->get_error_message() : 'WooCommerce aktif', "\n";
	switch_theme( 'kedai-fable11' );
	echo 'Tema: ', wp_get_theme()->get( 'Name' ), ' (induk ', wp_get_theme()->parent()->get( 'Name' ), ' ', wp_get_theme()->parent()->get( 'Version' ), ")\n";
	exit;
}
if ( ! class_exists( 'WooCommerce' ) ) {
	die( "WooCommerce belum aktif\n" );
}
WC_Install::create_pages();

// 1. Tetapan kedai: jual ke seluruh dunia kecuali negara yang pembekal tidak layan (keputusan pemilik 13 Dis 2026), USD, tetamu boleh beli, tiada cukai, tiada ulasan.
$opts = array(
	'woocommerce_currency'                         => 'USD',
	'woocommerce_default_country'                  => 'MY',
	'woocommerce_allowed_countries'                => 'all_except',
	'woocommerce_all_except_countries'             => function_exists( 'f11_no_ship_countries' ) ? f11_no_ship_countries() : array( 'CU', 'IR', 'KP', 'RU', 'UA' ),
	'woocommerce_specific_allowed_countries'       => array(),
	'woocommerce_ship_to_countries'                => '',
	'woocommerce_default_customer_address'         => 'base',
	'woocommerce_calc_taxes'                       => 'no',
	'woocommerce_enable_guest_checkout'            => 'yes',
	'woocommerce_enable_checkout_login_reminder'   => 'no',
	'woocommerce_enable_signup_and_login_from_checkout' => 'no',
	'woocommerce_enable_reviews'                   => 'no',
	'woocommerce_coming_soon'                      => 'no',
	'woocommerce_allow_tracking'                   => 'no',
	'woocommerce_show_marketplace_suggestions'     => 'no',
	'woocommerce_shipping_cost_requires_address'   => 'no',
	'woocommerce_enable_shipping_calc'             => 'yes',
	'woocommerce_weight_unit'                      => 'oz',
	'woocommerce_dimension_unit'                   => 'in',
	'woocommerce_task_list_hidden'                 => 'yes',
	'woocommerce_cheque_settings'                  => array( 'enabled' => 'yes', 'title' => 'Test payment (demo site only)', 'description' => 'No money moves. This method exists only on the demo site.', 'instructions' => '' ),
	'blogdescription'                              => 'Typography posters, printed to order',
	'permalink_structure'                          => '/%postname%/',
	// CONTOH sahaja: hari bekerja dari pesanan hingga sampai. Ganti dengan masa sebenar pembekal sebelum lancar.
	// 'intl' = luar AS: pengeluaran 2-7 + pos antarabangsa 10-30 hari bekerja (Printify Help, 13 Dis 2026).
	'f11_eta_days'                                 => array( 'unframed' => array( 4, 8 ), 'framed' => array( 6, 11 ), 'intl' => array( 12, 37 ) ),
);
foreach ( $opts as $k => $v ) {
	update_option( $k, $v );
}

// 2. Atribut global + terma.
function f11s_attr( $label, $slug, $terms ) {
	if ( ! wc_attribute_taxonomy_id_by_name( $slug ) ) {
		wc_create_attribute( array( 'name' => $label, 'slug' => $slug, 'type' => 'select', 'order_by' => 'menu_order', 'has_archives' => false ) );
	}
	$tax = 'pa_' . $slug;
	if ( ! taxonomy_exists( $tax ) ) {
		register_taxonomy( $tax, array( 'product' ), array( 'hierarchical' => false, 'show_ui' => false, 'query_var' => true, 'rewrite' => false ) );
	}
	$i = 0;
	foreach ( $terms as $s => $n ) {
		$t = term_exists( $s, $tax );
		if ( ! $t ) {
			$t = wp_insert_term( $n, $tax, array( 'slug' => $s ) );
		}
		if ( ! is_wp_error( $t ) ) {
			update_term_meta( (int) $t['term_id'], 'order', $i++ );
		}
	}
	return wc_attribute_taxonomy_id_by_name( $slug );
}
$fid = f11s_attr( 'Format', 'format', array( 'digital-download' => 'Digital download', 'unframed-print' => 'Unframed print' ) );
$sid = f11s_attr( 'Size', 'size', array( '5-files' => '5 files, 8×10 to 24×36 in', '8x10' => '8×10 in', '11x14' => '11×14 in', '16x20' => '16×20 in', '18x24' => '18×24 in', '24x36' => '24×36 in' ) );

// 3. Kategori.
$cat = array();
foreach ( array( 'Motivation', 'Office', 'Gym' ) as $n ) {
	$t         = term_exists( $n, 'product_cat' );
	$t         = $t ? $t : wp_insert_term( $n, 'product_cat' );
	$cat[ $n ] = (int) $t['term_id'];
}

// 4. Gambar (mockup projek sendiri).
function f11s_media( $src, $name, $alt, $caption = '' ) {
	$have = get_posts( array( 'post_type' => 'attachment', 'meta_key' => '_f11_src', 'meta_value' => $src, 'fields' => 'ids', 'numberposts' => 1 ) );
	if ( $have ) {
		return (int) $have[0];
	}
	$tmp = wp_tempnam( $name );
	copy( __DIR__ . '/img/' . $src, $tmp );
	$id = media_handle_sideload( array( 'name' => $name, 'tmp_name' => $tmp ), 0, null, array( 'post_excerpt' => $caption, 'post_title' => $alt ) );
	if ( is_wp_error( $id ) ) {
		die( $id->get_error_message() . "\n" );
	}
	update_post_meta( $id, '_wp_attachment_image_alt', $alt );
	update_post_meta( $id, '_f11_src', $src );
	return (int) $id;
}
// Gambar: mockup yang LULUS QC 3 lapis (seed Lulus Azim, templat bersih ujian hitam) + design rata penuh.
// Sumber: /mnt/project-files/resipi/seed/sampel/ (lihat README). Jangan guna gambar pratonton gaya laman.
$prices = array( '8x10' => '27.90', '11x14' => '29.90', '16x20' => '34.90', '18x24' => '37.90', '24x36' => '49.90' );
$list   = array(
	array( 'its-not-luck', 'It’s Not Luck', array( 'Motivation', 'Gym' ), 'Motivational typography poster', true,
		'It’s not luck. It’s the work you do when no one is watching.',
		'White capital letters on a black background, with wide spacing between the letters. A reminder for a home gym, a desk or a locker room that results come from the quiet hours.' ),
	array( 'do-it-for-future-you', 'Do It for Future You', array( 'Motivation', 'Gym' ), 'Motivational typography poster', true,
		'Do it for future you. Every choice today is a gift or a bill for the person you will be next year. The early night, the saved dollar, the workout you did not feel like doing: they all add up quietly in the background. Your future self is counting on you. Make them proud, one choice at a time.',
		'A bold white headline on black, with a short paragraph underneath in a serif font. For the wall you look at before a workout, a study session or a savings goal.' ),
	array( 'courage-definition', 'Courage Definition', array( 'Motivation', 'Office' ), 'Definition typography poster', true,
		'Courage. [cour-age] noun. The quiet choice to move forward while your hands are still shaking. Courage is not the absence of fear; it is deciding that something else matters more, and taking the next step anyway.',
		'A dictionary-style poster on a warm cream background, with the word in serif capitals and a light script behind it. A calm piece for an office, a hallway or a bedroom.' ),
	array( 'hope-is-a-small-light', 'Hope Is a Small Light', array( 'Motivation' ), 'Script and capitals typography poster', true,
		'Hope is a small light you carry. On the darkest days it is enough to show you the next step. Hold on.',
		'Script lettering at the top and bottom with spaced capitals in between, black on white. A gentle poster for a bedroom, a reading corner or a friend who is having a hard season.' ),
	array( 'circle-back-never', 'I’ll Circle Back on That', array( 'Office' ), 'Funny office typography poster', true,
		'Sure. I’ll circle back on that never.',
		'One big word in heavy black letters on cream, with the punchline in small capitals underneath. A dry joke for the office wall, a home desk or a coworker’s leaving gift.' ),
	array( 'start-where-you-are', 'Start Where You Are', array( 'Motivation' ), 'Motivational typography poster', false,
		'Start where you are. You do not need better timing, more money or a clearer plan to take the first step. Use what you have. Do what you can. The path will become clearer as you walk it, and the right tools tend to show up once you are already on your way.',
		'A bold white headline on black, with a short paragraph in a serif font. For a desk, a studio or any room where a new project is waiting to begin.' ),
	array( 'ambition-definition', 'Ambition Definition', array( 'Motivation', 'Office' ), 'Definition typography poster', false,
		'Ambition. noun. Wanting more, and being willing to earn it.',
		'A minimal black poster: one word in the middle and a two-line definition near the bottom. It suits an office, a home desk or a gallery wall with other black prints.' ),
	array( 'show-up-early-manifesto', 'Show Up Early Manifesto', array( 'Motivation', 'Gym' ), 'Motivational manifesto poster', false,
		'Show up early. Work in silence. Learn something daily. Fall down. Get up. Own your mistakes and fix them fast. Protect your peace. Choose your circle. Respect your time. Be patient. Be bold. And whatever happens, never quit on you.',
		'Twelve short lines in tall black capitals on white, set as one tight block. A daily list of rules for a gym wall, a dorm room or an office.' ),
);
$ids = array();
foreach ( $list as $row ) {
	list( $slug, $name, $cats, $kind, $pick, $words, $about ) = $row;
	$old = get_page_by_path( $slug, OBJECT, 'product' );
	$p   = $old ? wc_get_product( $old->ID ) : new WC_Product_Variable();
	$p->set_name( $name );
	$p->set_slug( $slug );
	$p->set_status( 'publish' );
	$p->set_catalog_visibility( 'visible' );
	$p->set_featured( $pick );
	// Huraian unik setiap design (Audit Web 3 no. 6): dipakai halaman produk, meta description, og dan schema Product.
	$p->set_short_description( $about . ' Digital download or matte print, made to order.' );
	$p->set_description( $about . "\n\n" . $words ); // ayat poster turut dicari oleh carian laman
	$p->set_category_ids( array_map( function ( $c ) use ( $cat ) { return $cat[ $c ]; }, $cats ) );
	$p->set_image_id( f11s_media( $slug . '-mockup.webp', $slug . '-poster-framed.webp', $name . ' poster shown in a frame' ) );
	// Galeri: design rata (zum) dahulu, kemudian 6 mockup lain (2-4 dekat, 5-7 jauh). Gambar utama = Imej utama.
	$f11s_gal = array( f11s_media( $slug . '-flat.webp', $slug . '-poster-design.webp', 'Full view of the ' . $name . ' poster design' ) );
	for ( $f11s_n = 2; $f11s_n <= 7; $f11s_n++ ) {
		if ( file_exists( __DIR__ . '/img/' . $slug . '-mockup-' . $f11s_n . '.webp' ) ) {
			$f11s_gal[] = f11s_media( $slug . '-mockup-' . $f11s_n . '.webp', $slug . '-poster-framed-' . $f11s_n . '.webp', $name . ' poster in a frame, ' . ( $f11s_n <= 4 ? 'close view' : 'room view' ) . ' ' . ( $f11s_n <= 4 ? $f11s_n - 1 : $f11s_n - 4 ) );
		}
	}
	// Imej semua saiz (dari 5 fail cetak Printify, WAJIB setiap produk): slaid terakhir galeri.
	if ( file_exists( __DIR__ . '/img/' . $slug . '-saiz.webp' ) ) {
		$f11s_gal[] = f11s_media( $slug . '-saiz.webp', $slug . '-poster-sizes.webp', 'All five sizes of the ' . $name . ' poster, shown to scale' );
	}
	$p->set_gallery_image_ids( $f11s_gal );
	// 5 thumbnail saiz (dari fail cetak yang sama) untuk pratonton saiz hidup di bawah pemilih saiz; bukan slaid galeri.
	foreach ( array( '8x10', '11x14', '16x20', '18x24', '24x36' ) as $f11s_z ) {
		if ( file_exists( __DIR__ . '/img/' . $slug . '-saiz-' . $f11s_z . '.webp' ) ) {
			f11s_media( $slug . '-saiz-' . $f11s_z . '.webp', $slug . '-poster-size-' . $f11s_z . '.webp', $name . ' poster at ' . str_replace( 'x', '×', $f11s_z ) . ' inches' );
		}
	}
	$a1 = new WC_Product_Attribute();
	$a1->set_id( $fid ); $a1->set_name( 'pa_format' ); $a1->set_options( array( 'digital-download', 'unframed-print' ) ); $a1->set_visible( false ); $a1->set_variation( true ); $a1->set_position( 0 );
	$a2 = new WC_Product_Attribute();
	$a2->set_id( $sid ); $a2->set_name( 'pa_size' ); $a2->set_options( array( '5-files', '8x10', '11x14', '16x20', '18x24', '24x36' ) ); $a2->set_visible( false ); $a2->set_variation( true ); $a2->set_position( 1 );
	// set_options menerima ID terma untuk atribut taksonomi.
	$a1->set_options( array_map( function ( $s ) { return (int) get_term_by( 'slug', $s, 'pa_format' )->term_id; }, array( 'digital-download', 'unframed-print' ) ) );
	$a2->set_options( array_map( function ( $s ) { return (int) get_term_by( 'slug', $s, 'pa_size' )->term_id; }, array( '5-files', '8x10', '11x14', '16x20', '18x24', '24x36' ) ) );
	$p->set_attributes( array( $a1, $a2 ) );
	$pid = $p->save();
	update_post_meta( $pid, '_f11_kind', $kind );
	update_post_meta( $pid, '_f11_words', $words ); // ayat penuh pada poster, sebagai teks (carian, pembaca skrin)
	$ids[ $slug ] = $pid;
	if ( ! $old ) {
		$want = array( array( 'digital-download', '5-files', '9.90' ) );
		foreach ( $prices as $s => $pr ) {
			$want[] = array( 'unframed-print', $s, $pr );
		}
		foreach ( $want as $w ) {
			$v = new WC_Product_Variation();
			$v->set_parent_id( $pid );
			$v->set_attributes( array( 'pa_format' => $w[0], 'pa_size' => $w[1] ) );
			$v->set_regular_price( $w[2] );
			$v->set_status( 'publish' );
			if ( 'digital-download' === $w[0] ) {
				$v->set_virtual( true );
				$v->set_downloadable( true );
			}
			$v->save();
		}
		WC_Product_Variable::sync( $pid );
	}
}
$first = wc_get_product( $ids['its-not-luck'] );
$first->set_cross_sell_ids( array( $ids['do-it-for-future-you'], $ids['start-where-you-are'], $ids['show-up-early-manifesto'], $ids['courage-definition'] ) );
$first->save();

// 6. Zon penghantaran AS dengan kaedah jadual Fable 11.
$has = false;
foreach ( WC_Shipping_Zones::get_zones() as $z ) {
	if ( 'United States' === $z['zone_name'] ) {
		$has = true;
	}
}
if ( ! $has ) {
	$zone = new WC_Shipping_Zone();
	$zone->set_zone_name( 'United States' );
	$zone->add_location( 'US', 'country' );
	$zone->save();
	$zone->add_shipping_method( 'f11_table' );
}
// 6b. Semua negara lain (zon lalai "Locations not covered by your other zones"): kaedah jadual yang sama, kadar antarabangsa.
$f11s_rest = new WC_Shipping_Zone( 0 );
$f11s_has  = false;
foreach ( $f11s_rest->get_shipping_methods() as $f11s_m ) {
	if ( 'f11_table' === $f11s_m->id ) {
		$f11s_has = true;
	}
}
if ( ! $f11s_has ) {
	$f11s_rest->add_shipping_method( 'f11_table' );
}

// 7. Laman utama statik + menu kategori.
$home = get_page_by_path( 'home' );
$hid  = $home ? $home->ID : wp_insert_post( array( 'post_type' => 'page', 'post_title' => 'Home', 'post_name' => 'home', 'post_status' => 'publish', 'post_content' => '' ) );
update_option( 'show_on_front', 'page' );
update_option( 'page_on_front', $hid );
$shop = wc_get_page_permalink( 'shop' );
// Tiada menu WordPress dicipta: tema membina navigasi sendiri daripada kategori produk (f11_shop_links).
// Pemilik boleh menggantinya dengan menetapkan menu pada lokasi "f11_main".
flush_rewrite_rules();
wc_delete_product_transients();
echo 'Produk: ', count( $ids ), '; halaman: kedai ', wc_get_page_id( 'shop' ), ', troli ', wc_get_page_id( 'cart' ), ', checkout ', wc_get_page_id( 'checkout' ), "\n";
echo 'URL produk: ', get_permalink( $ids['its-not-luck'] ), "\n";

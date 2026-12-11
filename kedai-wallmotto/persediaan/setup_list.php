<?php
/**
 * Langkah 4: atribut penapis senarai (warna poster, gaya huruf) untuk 7 produk contoh, dan gambar hero laman utama.
 * Nilai di sini CONTOH untuk membuktikan penapis; katalog sebenar datang daripada daftar Gudang.
 * Guna: php setup_list.php   (boleh diulang)
 */
require_once '/wordpress/wp-load.php';

function f11s_tax( $label, $slug, $terms ) {
	$tax = wc_attribute_taxonomy_name( $slug );
	if ( ! wc_attribute_taxonomy_id_by_name( $slug ) ) {
		$id = wc_create_attribute( array( 'name' => $label, 'slug' => $slug, 'type' => 'select', 'order_by' => 'menu_order', 'has_archives' => false ) );
		if ( is_wp_error( $id ) ) {
			echo ( $id->get_error_message() . "\n" );
			exit( 1 );
		}
	}
	if ( ! taxonomy_exists( $tax ) ) {
		register_taxonomy( $tax, array( 'product' ), array( 'hierarchical' => false, 'show_ui' => false, 'query_var' => true, 'rewrite' => false ) );
	}
	$ids = array();
	$i   = 0;
	foreach ( $terms as $s => $name ) {
		$t = get_term_by( 'slug', $s, $tax );
		if ( ! $t ) {
			$r = wp_insert_term( $name, $tax, array( 'slug' => $s ) );
			$t = get_term( $r['term_id'], $tax );
		}
		update_term_meta( $t->term_id, 'order', $i++ );
		$ids[ $s ] = (int) $t->term_id;
	}
	return $ids;
}

$colour = f11s_tax( 'Poster colour', 'colour', array( 'black' => 'Black', 'cream' => 'Cream', 'white' => 'White' ) );
$letter = f11s_tax( 'Lettering', 'lettering', array( 'bold-capitals' => 'Bold capitals', 'definition' => 'Definition', 'script-and-capitals' => 'Script and capitals', 'typewriter' => 'Typewriter' ) );

$map = array(
	'its-not-luck'            => array( 'black', 'bold-capitals' ),
	'do-it-for-future-you'    => array( 'black', 'bold-capitals' ),
	'courage-definition'      => array( 'cream', 'definition' ),
	'hope-is-a-small-light'   => array( 'white', 'script-and-capitals' ),
	'circle-back-never'       => array( 'cream', 'bold-capitals' ),
	'start-where-you-are'     => array( 'black', 'bold-capitals' ),
	'ambition-definition'     => array( 'black', 'definition' ),
	'show-up-early-manifesto' => array( 'white', 'bold-capitals' ),
);
$n = 0;
foreach ( $map as $slug => $v ) {
	$post = get_page_by_path( $slug, OBJECT, 'product' );
	if ( ! $post ) {
		continue;
	}
	$p     = wc_get_product( $post->ID );
	$attrs = $p->get_attributes();
	foreach ( array( 'pa_colour' => $colour[ $v[0] ], 'pa_lettering' => $letter[ $v[1] ] ) as $tax => $term_id ) {
		$a = new WC_Product_Attribute();
		$a->set_id( wc_attribute_taxonomy_id_by_name( $tax ) );
		$a->set_name( $tax );
		$a->set_options( array( $term_id ) );
		$a->set_visible( false );
		$a->set_variation( false );
		$a->set_position( isset( $attrs[ $tax ] ) ? $attrs[ $tax ]->get_position() : count( $attrs ) );
		$attrs[ $tax ] = $a;
	}
	$p->set_attributes( $attrs );
	$p->save();
	$n++;
}
delete_transient( 'wc_attribute_taxonomies' );

// Penapis memakai pertanyaan taksonomi biasa (jadual carian atribut tidak dihidupkan di laman ujian).
update_option( 'woocommerce_attribute_lookup_enabled', 'no' );

// Gambar hero laman utama: mockup bilik (jauh) "Start Where You Are", lulus QC.
$hero = get_page_by_path( 'start-where-you-are', OBJECT, 'product' );
if ( $hero ) {
	$f11s_hero = get_posts( array( 'post_type' => 'attachment', 'numberposts' => 1, 'fields' => 'ids', 'meta_key' => '_f11_src', 'meta_value' => 'start-where-you-are-mockup-6.webp' ) );
	update_option( 'f11_hero_image', $f11s_hero ? (int) $f11s_hero[0] : (int) get_post_thumbnail_id( $hero->ID ) );
}
// Susunan "Our picks": ikut menu_order (boleh diseret dalam Products > Sorting).
$order = array_keys( $map );
foreach ( $order as $i => $slug ) {
	$post = get_page_by_path( $slug, OBJECT, 'product' );
	if ( $post ) {
		wp_update_post( array( 'ID' => $post->ID, 'menu_order' => $i ) );
	}
}
wc_delete_product_transients();
echo "Atribut penapis dipasang pada $n produk; hero = " . (int) get_option( 'f11_hero_image' ) . "\n";

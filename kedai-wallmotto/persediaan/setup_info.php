<?php
/**
 * Langkah 6: halaman maklumat (About hingga Accessibility) + halaman "Your downloads".
 * Teks dibaca daripada tema/kedai-fable11/content/<slug>.html (baris pertama: <!-- lead: ayat pembuka -->).
 * Guna: php setup_info.php   (boleh diulang; kandungan halaman ditulis semula daripada fail)
 */
require_once '/wordpress/wp-load.php';
wp_set_current_user( 1 );

$pages = array(
	'about'                    => 'Our studio',
	'contact'                  => 'Contact us',
	'track-order'              => 'Track your order',
	'shipping-and-delivery'    => 'Shipping and delivery',
	'returns-and-replacements' => 'Returns and replacements',
	'faq'                      => 'Frequently asked questions',
	'size-guide'               => 'Size guide',
	'how-to-print'             => 'How to print a download',
	'license'                  => 'Personal use license',
	'privacy'                  => 'Privacy policy',
	'terms'                    => 'Terms of sale',
	'accessibility'            => 'Accessibility',
);
$dir   = get_stylesheet_directory() . '/content/';
$n     = 0;
foreach ( $pages as $slug => $title ) {
	$file = $dir . $slug . '.html';
	if ( ! is_readable( $file ) ) {
		echo "TIADA fail kandungan: $slug\n";
		continue;
	}
	$html = file_get_contents( $file );
	$lead = '';
	if ( preg_match( '/^<!--\s*lead:\s*(.+?)\s*-->\s*/s', $html, $m ) ) {
		$lead = $m[1];
		$html = substr( $html, strlen( $m[0] ) );
	}
	// Satu blok HTML: WordPress tidak menambah <p> sendiri, shortcode masih dijalankan.
	$content = "<!-- wp:html -->\n" . trim( $html ) . "\n<!-- /wp:html -->";
	$old     = get_page_by_path( $slug );
	$args    = array(
		'post_type'      => 'page',
		'post_status'    => 'publish',
		'post_name'      => $slug,
		'post_title'     => $title,
		'post_excerpt'   => $lead,
		'post_content'   => wp_slash( $content ),
		'comment_status' => 'closed',
		'ping_status'    => 'closed',
	);
	if ( $old ) {
		$args['ID'] = $old->ID;
		wp_update_post( $args );
	} else {
		wp_insert_post( $args );
	}
	++$n;
}

// Halaman "Your downloads": kandungan dilukis oleh page-downloads.php.
if ( ! get_page_by_path( 'downloads' ) ) {
	wp_insert_post( array( 'post_type' => 'page', 'post_status' => 'publish', 'post_name' => 'downloads', 'post_title' => 'Your downloads', 'post_content' => '', 'comment_status' => 'closed', 'ping_status' => 'closed' ) );
}
// Halaman contoh WordPress dan halaman akaun tidak dipakai (kedai tanpa akaun).
$sample = get_page_by_path( 'sample-page' );
if ( $sample ) {
	wp_delete_post( $sample->ID, true );
}
// Polisi privasi WordPress menunjuk ke halaman Privacy; halaman Terms dipakai oleh checkout.
$pp = get_page_by_path( 'privacy' );
if ( $pp ) {
	update_option( 'wp_page_for_privacy_policy', $pp->ID );
}
$tp = get_page_by_path( 'terms' );
if ( $tp ) {
	update_option( 'woocommerce_terms_page_id', $tp->ID );
}
add_post_type_support( 'page', 'excerpt' );
flush_rewrite_rules();
echo "Halaman maklumat: $n; halaman muat turun: ", ( get_page_by_path( 'downloads' ) ? 'ada' : 'tiada' ), "\n";

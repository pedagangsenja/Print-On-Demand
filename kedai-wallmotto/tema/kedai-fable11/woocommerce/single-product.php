<?php
/**
 * Halaman produk tunggal: tanpa pembalut Kadence, terus ke templat Fable 11.
 */
defined( 'ABSPATH' ) || exit;

get_header( 'shop' );
echo '<div id="main">'; // satu <main> sahaja: Kadence sudah membuka <main id="inner-wrap">
while ( have_posts() ) {
	the_post();
	wc_get_template_part( 'content', 'single-product' );
}
echo '</div>';
get_footer( 'shop' );

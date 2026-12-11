<?php
/**
 * Halaman produk tunggal: tanpa pembalut Kadence, terus ke templat Fable 11.
 */
defined( 'ABSPATH' ) || exit;

get_header( 'shop' );
echo '<main id="main">';
while ( have_posts() ) {
	the_post();
	wc_get_template_part( 'content', 'single-product' );
}
echo '</main>';
get_footer( 'shop' );

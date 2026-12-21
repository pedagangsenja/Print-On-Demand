<?php
/**
 * Halaman troli Fable 11 versi 2: blok Cart WooCommerce + cadangan cetakan kedua + baris jaminan.
 * v0.11.21: troli kosong = poster pilihan (f11_cart_picks) dan tiada pautan "Continue shopping" kedua.
 */
defined( 'ABSPATH' ) || exit;

get_header();
$f11_n = ( function_exists( 'WC' ) && WC()->cart ) ? (int) WC()->cart->get_cart_contents_count() : 0;
?>
<div id="main" class="f11 f11-cartpage">
	<div class="f11-con f11-cartpage__in">
		<h1 class="f11-page-h">Your cart <span class="f11-page-h__n" data-f11-cartn><?php echo $f11_n ? esc_html( $f11_n . ( 1 === $f11_n ? ' item' : ' items' ) ) : ''; ?></span></h1>
		<?php
		while ( have_posts() ) {
			the_post();
			the_content();
		}
		?>
	</div>
	<?php echo function_exists( 'f11_cart_picks' ) ? f11_cart_picks( 4 ) : ''; // phpcs:ignore WordPress.Security.EscapeOutput ?>
	<div class="f11-con f11-cartpage__end"<?php echo $f11_n ? '' : ' hidden'; ?> data-f11-cartend>
		<p class="f11-cartpage__back"><a class="f11-link" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">Continue shopping</a></p>
	</div>
</div>
<?php
get_footer();

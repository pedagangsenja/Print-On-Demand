<?php
/**
 * Halaman checkout Fable 11 versi 2: blok Checkout WooCommerce dalam bingkai ringkas.
 * Halaman "Order received" memakai templat yang sama dengan kepala penuh.
 */
defined( 'ABSPATH' ) || exit;

get_header();
$f11_slim = f11_is_slim();
?>
<main id="main" class="f11 f11-checkoutpage<?php echo $f11_slim ? '' : ' f11-checkoutpage--done'; ?>">
	<div class="f11-con f11-checkoutpage__in">
		<?php if ( ! is_wc_endpoint_url( 'order-received' ) ) : // Halaman "Order received" mencetak tajuknya sendiri (checkout/thankyou.php). ?>
		<h1 class="<?php echo $f11_slim ? 'f11-sr' : 'f11-page-h'; ?>"><?php echo esc_html( get_the_title() ); ?></h1>
		<?php endif; ?>
		<?php
		while ( have_posts() ) {
			the_post();
			the_content();
		}
		?>
	</div>
	<?php if ( $f11_slim ) : ?>
	<div class="f11-con f11-checkoutpage__end"><?php echo f11_cart_assure(); // phpcs:ignore ?></div>
	<?php endif; ?>
</main>
<?php
get_footer();

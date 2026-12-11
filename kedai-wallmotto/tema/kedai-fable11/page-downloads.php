<?php
/**
 * Halaman "Your downloads": dibuka daripada pautan dalam emel pesanan (?order=ID&key=KUNCI), tanpa akaun.
 * Hanya memaparkan nombor pesanan dan fail; tiada nama, alamat atau butiran bayaran.
 */
defined( 'ABSPATH' ) || exit;

$f11_id    = isset( $_GET['order'] ) ? absint( $_GET['order'] ) : 0; // phpcs:ignore WordPress.Security.NonceVerification
$f11_key   = isset( $_GET['key'] ) ? wc_clean( wp_unslash( $_GET['key'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
$f11_order = ( $f11_id && $f11_key && function_exists( 'wc_get_order' ) ) ? wc_get_order( $f11_id ) : false;
if ( $f11_order && ! hash_equals( (string) $f11_order->get_order_key(), (string) $f11_key ) ) {
	$f11_order = false;
}
$f11_dl   = $f11_order ? f11_downloads_html( $f11_order ) : '';
$f11_has  = $f11_order ? (bool) f11_order_parts( $f11_order )['digital'] : false;
$f11_mail = f11_brand_email();

get_header();
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div class="f11 f11-doc f11-doc--narrow">
	<div class="f11-con f11-doc__in">
		<main class="f11-doc__main" id="main">
			<?php if ( $f11_dl ) : ?>
			<h1 class="f11-doc__h">Your downloads</h1>
			<p class="f11-doc__lead">Order #<?php echo esc_html( $f11_order->get_order_number() ); ?>. Pick the file that matches your frame. On a phone, download single files. The ZIP is easier on a computer.</p>
			<?php echo $f11_dl; ?>
			<div class="f11-tb f11-tb--open f11-doc__gap">
				<div class="f11-tb__r"><?php echo f11_icon( 'printer', 20 ); ?><div><div class="f11-tb__t">Ready to print?</div><div class="f11-tb__d"><a class="f11-link" href="<?php echo esc_url( f11_page_link( 'how-to-print' ) ); ?>">How to print your files</a> shows which file fits which frame and how to get a sharp print.</div></div></div>
				<div class="f11-tb__r"><?php echo f11_icon( 'file', 20 ); ?><div><div class="f11-tb__t">For personal use</div><div class="f11-tb__d">Print them for your own home or as a gift. Please don’t share or resell the files. <a class="f11-link" href="<?php echo esc_url( f11_page_link( 'license' ) ); ?>">Read the license</a>.</div></div></div>
			</div>
			<?php elseif ( $f11_order && $f11_has ) : ?>
			<h1 class="f11-doc__h">Your files are almost ready</h1>
			<p class="f11-doc__lead">We are waiting for the payment on order #<?php echo esc_html( $f11_order->get_order_number() ); ?> to confirm. Your files unlock as soon as it does, and we email you the links.</p>
			<p><a class="f11-btn f11-btn--dark" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact us</a></p>
			<?php elseif ( $f11_order ) : ?>
			<h1 class="f11-doc__h">No downloads in this order</h1>
			<p class="f11-doc__lead">Order #<?php echo esc_html( $f11_order->get_order_number() ); ?> has printed posters only. We email your tracking number as soon as it ships.</p>
			<p><a class="f11-btn f11-btn--dark" href="<?php echo esc_url( f11_page_link( 'shipping-and-delivery' ) ); ?>">Shipping and delivery</a></p>
			<?php else : ?>
			<h1 class="f11-doc__h">This download link isn’t complete</h1>
			<p class="f11-doc__lead">Use the “Open your downloads page” button in your order email again. If the email is gone, write to <?php echo esc_html( $f11_mail ); ?> with the email address you ordered with and we will send the links again.</p>
			<p><a class="f11-btn f11-btn--dark" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact us</a></p>
			<?php endif; ?>
		</main>
	</div>
</div>
<?php
get_footer();

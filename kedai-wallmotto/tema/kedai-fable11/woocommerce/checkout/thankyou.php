<?php
/**
 * Halaman "Order received" Fable 11: nombor pesanan, butang muat turun (digital), tarikh sampai (cetakan), ringkasan.
 * Menggantikan templates/checkout/thankyou.php WooCommerce (versi templat 11.2.0).
 *
 * @var WC_Order|false $order
 */
defined( 'ABSPATH' ) || exit;

$f11_mail = f11_brand_email();
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
if ( ! $order ) :
	?>
	<div class="f11-ty f11-ty--plain">
		<h1 class="f11-ty__h">We can’t find that order</h1>
		<p class="f11-ty__sub">The link may be incomplete. Open the link in your order email, or write to <?php echo esc_html( $f11_mail ); ?> and we will help.</p>
		<p class="f11-ty__end"><a class="f11-btn f11-btn--dark" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact us</a></p>
	</div>
	<?php
	return;
endif;

do_action( 'woocommerce_before_thankyou', $order->get_id() );

$f11_parts = f11_order_parts( $order );
$f11_paid  = $order->is_paid();
$f11_dl    = f11_downloads_html( $order );
$f11_date  = $order->get_date_created() ? $order->get_date_created()->getTimestamp() : time();
$f11_track = f11_order_tracking( $order );

if ( $order->has_status( 'failed' ) ) :
	?>
	<div class="f11-ty f11-ty--plain">
		<h1 class="f11-ty__h">Your payment didn’t go through</h1>
		<p class="f11-ty__sub">Nothing was charged for order #<?php echo esc_html( $order->get_order_number() ); ?>. You can try the payment again.</p>
		<p class="f11-ty__end"><a class="f11-btn f11-btn--buy" href="<?php echo esc_url( $order->get_checkout_payment_url() ); ?>">Try payment again</a></p>
	</div>
	<?php
else :
	?>
	<div class="f11-ty">
		<header class="f11-ty__top">
			<span class="f11-ty__ok"><?php echo f11_icon( 'check', 26, '2.2' ); ?></span>
			<h1 class="f11-ty__h"><?php echo $f11_paid ? 'Thank you. Your order is confirmed.' : 'Thank you. We have your order.'; ?></h1>
			<p class="f11-ty__sub">Order #<?php echo esc_html( $order->get_order_number() ); ?>, placed <?php echo esc_html( gmdate( 'M j, Y', $f11_date ) ); ?>. <?php echo $f11_paid ? 'Your receipt is on its way to your email.' : 'We are waiting for your payment to confirm, then we email your receipt.'; ?></p>
		</header>

		<div class="f11-ty__cols">
			<div class="f11-ty__main">
				<?php if ( $f11_parts['digital'] ) : ?>
				<section class="f11-ty__sec" aria-labelledby="f11-ty-dl">
					<h2 class="f11-ty__h2" id="f11-ty-dl">Your downloads</h2>
					<?php if ( $f11_dl ) : ?>
					<p class="f11-ty__lead">Pick the file that matches your frame. On a phone, download single files. The ZIP is easier on a computer.</p>
					<?php echo $f11_dl; ?>
					<p class="f11-ty__note"><?php echo f11_icon( 'printer', 20 ); ?><span>First time printing a download? <a class="f11-link" href="<?php echo esc_url( f11_page_link( 'how-to-print' ) ); ?>">How to print your files</a>. The same links are in your email, and <a class="f11-link" href="<?php echo esc_url( f11_downloads_url( $order ) ); ?>">your downloads page</a> stays open for this order.</span></p>
					<?php else : ?>
					<p class="f11-ty__lead">Your files unlock as soon as your payment is confirmed. We email the download links, and they will also show on this page.</p>
					<?php endif; ?>
				</section>
				<?php endif; ?>

				<?php if ( $f11_parts['prints'] ) : ?>
				<section class="f11-ty__sec" aria-labelledby="f11-ty-pr">
					<h2 class="f11-ty__h2" id="f11-ty-pr"><?php echo 1 === count( $f11_parts['prints'] ) && 1 === (int) $f11_parts['prints'][0]->get_quantity() ? 'Your print' : 'Your prints'; ?></h2>
					<div class="f11-tb f11-tb--open">
						<?php
						if ( $f11_track ) {
							echo f11_tracking_rows( $f11_track );
						} else {
							$f11_eta = f11_eta_text( $f11_date, f11_order_eta_kind( $order ) );
							echo '<div class="f11-tb__r">' . f11_icon( 'truck', 20 ) . '<div><div class="f11-tb__t">' . ( $f11_eta ? 'Estimated arrival ' . esc_html( $f11_eta ) : 'Printed to order' ) . '</div><div class="f11-tb__d">' . esc_html( f11_print_origin( f11_ship_zone( $order->get_shipping_country() ) ) ) . ' We email your tracking number as soon as it ships.</div></div></div>';
						}
						if ( f11_order_two_parcels( $order ) && ( ! $f11_track || count( $f11_track['all'] ) < 2 ) ) {
							echo '<div class="f11-tb__r">' . f11_icon( 'help', 20 ) . '<div><div class="f11-tb__t">Two parcels</div><div class="f11-tb__d">' . esc_html( F11_TWO_PARCELS ) . '</div></div></div>';
						}
						?>
						<div class="f11-tb__r"><?php echo f11_icon( 'pencil', 20 ); ?><div><div class="f11-tb__t">Need to change something?</div><div class="f11-tb__d">Write to <?php echo esc_html( $f11_mail ); ?> within 12 hours of ordering and we will change or cancel it. After that it may already be printing.</div></div></div>
						<div class="f11-tb__r"><?php echo f11_icon( 'shield', 20 ); ?><div><div class="f11-tb__t">30-day promise on every print</div><div class="f11-tb__d">Damaged, or not happy with it? Tell us within 30 days of delivery and we reprint it or refund it.</div></div></div>
					</div>
					<?php if ( $order->needs_shipping_address() && $order->get_formatted_shipping_address() ) : ?>
					<div class="f11-ty__addr"><div class="f11-ty__k">Shipping to</div><address><?php echo wp_kses_post( $order->get_formatted_shipping_address() ); ?></address></div>
					<?php endif; ?>
				</section>
				<?php endif; ?>
				<?php $f11_hak = f11_hak_url() ? f11_hak_text( $order ) : null; ?>
				<?php if ( $f11_hak ) : ?>
				<p class="f11-ty__note"><?php echo f11_icon( 'help', 20 ); ?><span><strong><?php echo esc_html( $f11_hak[0] ); ?>.</strong> <?php echo esc_html( $f11_hak[1] ); ?> <a class="f11-link" href="<?php echo esc_url( f11_hak_url() ); ?>">Withdraw from this order</a></span></p>
				<?php endif; ?>
			</div>

			<aside class="f11-ty__side" aria-labelledby="f11-ty-sum">
				<h2 class="f11-ty__h2" id="f11-ty-sum">Order summary</h2>
				<?php echo f11_order_summary_html( $order ); ?>
				<?php if ( $order->get_payment_method_title() ) : ?>
				<p class="f11-ty__pay"><?php echo $f11_paid ? 'Paid with ' : 'Payment method: '; ?><?php echo esc_html( wp_strip_all_tags( $order->get_payment_method_title() ) ); ?></p>
				<?php endif; ?>
			</aside>
		</div>

		<div class="f11-ty__end">
			<a class="f11-btn f11-btn--dark" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">Continue shopping</a>
			<a class="f11-link" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Question about this order? Contact us</a>
		</div>
	</div>
	<?php
endif;

do_action( 'woocommerce_thankyou_' . $order->get_payment_method(), $order->get_id() );
do_action( 'woocommerce_thankyou', $order->get_id() );

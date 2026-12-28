<?php
/**
 * Halaman bayar pesanan Fable 11: ringkasan pesanan, cara bayar, kotak fail digital (EU, UK, Norway), butang bayar.
 * Ganti templat WooCommerce checkout/form-pay.php (versi 11.4.0). Mesti kekal: form#order_review, #payment, ul.payment_methods dengan
 * data-preselected, medan woocommerce_pay, nonce, #place_order dan setiap do_action (butang PayPal dicetak oleh woocommerce_pay_order_after_submit).
 *
 * @var WC_Order             $order
 * @var WC_Payment_Gateway[] $available_gateways
 * @var bool                 $has_chosen_gateway
 * @var string               $order_button_text
 */
defined( 'ABSPATH' ) || exit;

$f11_parts = f11_order_parts( $order );
$f11_ask   = f11_pay_needs_ok( $order );
$f11_date  = $order->get_date_created() ? $order->get_date_created()->getTimestamp() : time();
$f11_eta   = f11_eta_text( time(), f11_order_eta_kind( $order ) );
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<form id="order_review" method="post" class="f11-po">
	<p class="f11-ty__sub">
		Order #<?php echo esc_html( $order->get_order_number() ); ?>, placed <?php echo esc_html( gmdate( 'M j, Y', $f11_date ) ); ?>.
		<?php echo $order->has_status( 'failed' ) ? 'The last payment didn’t go through and nothing was charged. You can try again here.' : 'Check the details, then pay by card or with PayPal.'; ?>
	</p>
	<div class="f11-ty__cols">
		<aside class="f11-ty__side" aria-labelledby="f11-po-sum">
			<h2 class="f11-ty__h2" id="f11-po-sum">Order summary</h2>
			<?php echo f11_order_summary_html( $order ); ?>
			<?php if ( $f11_parts['prints'] && $order->get_formatted_shipping_address() ) : ?>
			<div class="f11-ty__addr"><div class="f11-ty__k">Shipping to</div><address><?php echo wp_kses_post( $order->get_formatted_shipping_address() ); ?></address></div>
			<?php endif; ?>
		</aside>
		<div class="f11-po__main">
			<h2 class="f11-ty__h2">Payment</h2>
			<?php do_action( 'woocommerce_pay_order_before_payment' ); // phpcs:ignore WooCommerce.Commenting.CommentHooks.MissingHookComment ?>
			<div id="payment">
				<ul class="wc_payment_methods payment_methods methods" aria-label="Payment methods" data-preselected="<?php echo ( $has_chosen_gateway ?? true ) ? 'yes' : 'no'; ?>">
					<?php
					foreach ( $available_gateways as $f11_gateway ) {
						wc_get_template( 'checkout/payment-method.php', array( 'gateway' => $f11_gateway ) );
					}
					if ( ! $available_gateways ) {
						echo '<li class="f11-po__none">We can’t take payment for this order right now. Write to ' . esc_html( f11_brand_email() ) . ' and we will help.</li>';
					}
					?>
				</ul>
				<div class="form-row">
					<input type="hidden" name="woocommerce_pay" value="1">
					<?php if ( $f11_ask ) : ?>
					<label class="f11-po__ok" for="f11-digital-now"><input type="checkbox" id="f11-digital-now" name="f11_digital_now" value="1" aria-describedby="f11-po-wait"><span><?php echo esc_html( F11_HAK_LABEL ); ?></span></label>
					<?php endif; ?>
					<?php do_action( 'woocommerce_pay_order_before_submit' ); // phpcs:ignore WooCommerce.Commenting.CommentHooks.MissingHookComment ?>
					<div class="f11-po__go" data-f11-pogo>
						<?php if ( $f11_ask ) : ?>
						<p class="f11-po__wait" id="f11-po-wait" data-f11-powait hidden>Tick the box above to pay.</p>
						<?php endif; ?>
						<div class="f11-po__btns" data-f11-pobtns>
							<?php echo apply_filters( 'woocommerce_pay_order_button_html', '<button type="submit" class="f11-btn f11-btn--buy f11-btn--full" id="place_order" value="' . esc_attr( $order_button_text ) . '" data-value="' . esc_attr( $order_button_text ) . '">' . esc_html( $order_button_text ) . '</button>' ); // phpcs:ignore WooCommerce.Commenting.CommentHooks.MissingHookComment ?>
							<?php do_action( 'woocommerce_pay_order_after_submit' ); // phpcs:ignore WooCommerce.Commenting.CommentHooks.MissingHookComment ?>
						</div>
					</div>
					<p class="f11-po__terms">By paying you agree to our <a href="<?php echo esc_url( f11_page_link( 'terms' ) ); ?>">Terms of sale</a> and <a href="<?php echo esc_url( f11_page_link( 'privacy' ) ); ?>">Privacy policy</a>.</p>
					<?php wp_nonce_field( 'woocommerce-pay', 'woocommerce-pay-nonce' ); ?>
				</div>
			</div>
			<div class="f11-tb f11-tb--open f11-po__rows">
				<?php
				if ( $f11_parts['prints'] ) {
					echo '<div class="f11-tb__r">' . f11_icon( 'truck', 20 ) . '<div><div class="f11-tb__t">' . ( $f11_eta ? 'Estimated arrival ' . esc_html( $f11_eta ) : 'Printed to order' ) . '</div><div class="f11-tb__d">' . esc_html( f11_print_origin( f11_ship_zone( $order->get_shipping_country() ) ) ) . ' We email your tracking number when it ships.' . ( f11_order_two_parcels( $order ) ? ' ' . esc_html( F11_TWO_PARCELS ) : '' ) . '</div></div></div>';
					echo '<div class="f11-tb__r">' . f11_icon( 'frame', 20 ) . '<div><div class="f11-tb__t">Poster only, no frame</div><div class="f11-tb__d">The frame in the pictures shows how it can look. It is not included.</div></div></div>';
				}
				if ( $f11_parts['digital'] ) {
					echo '<div class="f11-tb__r">' . f11_icon( 'download', 20 ) . '<div><div class="f11-tb__t">Download right after payment</div><div class="f11-tb__d">Digital files to print yourself, nothing is shipped. The link is on the confirmation page and in your email.</div></div></div>';
				}
				if ( $f11_parts['prints'] ) {
					echo '<div class="f11-tb__r">' . f11_icon( 'shield', 20 ) . '<div><div class="f11-tb__t">30-day promise on every print</div><div class="f11-tb__d">Damaged, or not happy with it? We reprint it or refund it.</div></div></div>';
				}
				echo '<div class="f11-tb__r">' . f11_icon( 'mail', 20 ) . '<div><div class="f11-tb__t">Question about this order?</div><div class="f11-tb__d">Write to ' . esc_html( f11_brand_email() ) . ' before you pay.</div></div></div>';
				?>
			</div>
		</div>
	</div>
</form>

<?php
/**
 * Borang sahkan emel: WooCommerce memintanya bila pesanan tetamu dibuka dari pelayar lain selepas 10 minit.
 * Ganti templat WooCommerce checkout/form-verify-email.php (versi 7.9.0). Nama medan dan nonce mesti kekal.
 *
 * @var bool   $failed_submission
 * @var string $verify_url
 */
defined( 'ABSPATH' ) || exit;

$f11_pay = f11_is_pay_view(); // Pautan bayar pesanan: pembeli mungkin tidak pernah melalui checkout.
?>
<form method="post" class="f11-form f11-verify" action="<?php echo esc_url( $verify_url ); ?>">
	<?php wp_nonce_field( 'wc_verify_email', 'check_submission' ); ?>
	<p class="f11-ty__sub"><?php echo $f11_pay ? 'To keep this order private, enter the email address it was placed with.' : 'To keep your order private, enter the email address you used at checkout.'; ?></p>
	<?php if ( $failed_submission ) : ?>
	<p class="f11-form__err" role="alert">That email address doesn’t match this order. Check it for typos and try again.</p>
	<?php endif; ?>
	<div class="f11-form__row">
		<label for="email">Email address</label>
		<input type="email" name="email" id="email" autocomplete="email" inputmode="email" required<?php echo $failed_submission ? ' aria-invalid="true"' : ''; ?>>
	</div>
	<button type="submit" class="f11-btn f11-btn--dark" name="verify" value="1"><?php echo $f11_pay ? 'Continue to payment' : 'Show my order'; ?></button>
	<?php if ( ! $f11_pay ) : ?>
	<p class="f11-verify__alt">Only need your files? Use the download link in your order email.</p>
	<?php endif; ?>
</form>

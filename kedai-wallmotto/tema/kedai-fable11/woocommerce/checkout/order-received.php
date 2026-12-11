<?php
/**
 * Tajuk di atas borang sahkan emel (pesanan lama dibuka dari pelayar lain). Ganti templat WooCommerce checkout/order-received.php (versi 8.8.0).
 * Halaman pesanan penuh dilukis oleh thankyou.php tema ini, yang tidak memanggil templat ini.
 *
 * @var WC_Order|false $order
 */
defined( 'ABSPATH' ) || exit;
?>
<div class="f11-ty f11-ty--plain">
	<h1 class="f11-ty__h"><?php echo $order ? 'Thank you. Your order is confirmed.' : 'Confirm your email to see this order'; ?></h1>
</div>

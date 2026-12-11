<?php
/**
 * Kaki emel Fable 11 untuk SEMUA emel WooCommerce. Ganti templat email-footer.php (versi 10.0.0).
 * Tiada alamat kedai di sini: emel pesanan bukan emel pemasaran.
 */
defined( 'ABSPATH' ) || exit;

$f11_name = get_bloginfo( 'name', 'display' );
?>
							</td>
						</tr>
						<tr>
							<td id="f11_foot" class="f11-pad">
								<p>Questions? Reply to this email, or see <a href="<?php echo esc_url( f11_page_link( 'shipping-and-delivery' ) ); ?>">Shipping and delivery</a>, <a href="<?php echo esc_url( f11_page_link( 'returns-and-replacements' ) ); ?>">Returns and replacements</a> or <a href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact</a>.</p>
								<p>You are getting this email because of an order or a message at <a href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php echo esc_html( $f11_name ); ?></a>.</p>
							</td>
						</tr>
					</table>
				</td>
			</tr>
		</table>
	</body>
</html>

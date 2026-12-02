# Move formatPrice to src/lib/money.ts

`formatPrice` lived in `CartSummary.tsx`, so `ProductCard` and `OrderConfirmation`
were importing a helper from a cart component. Moved it to `src/lib/money.ts` and
moved its tests along with it.

Pure move, no behavior change: the function body is identical. All three importers
are updated, and nothing else imports it (the cart barrel only exports the
components). `tsc --noEmit`, lint and tests pass locally.

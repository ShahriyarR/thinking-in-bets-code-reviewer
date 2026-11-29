# Reserve stock at add-to-cart

Customers were adding items that sold out before checkout. Stock is now reserved as
soon as an item goes into the cart.

`reserveStock` is atomic: it checks availability before decrementing.
I load-tested it with k6 locally (100 virtual users, 2 minutes) and saw no overselling.

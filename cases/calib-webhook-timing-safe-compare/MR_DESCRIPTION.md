# Constant-time compare for fulfilment webhook signature

Swaps `===` for `crypto.timingSafeEqual` in `verifySignature`. Malformed headers are
rejected before the compare so it can't throw. Added tests.

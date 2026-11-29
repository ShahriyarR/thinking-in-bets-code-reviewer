# Prorated refunds for annual plans (PROD-881)

Finance asked for prorated refunds on annual plans: customers who cancel mid-year get
back the unused part of what they paid.

Product signed off in PROD-881. The math is simple: daily rate × remaining days.

Updated the test.

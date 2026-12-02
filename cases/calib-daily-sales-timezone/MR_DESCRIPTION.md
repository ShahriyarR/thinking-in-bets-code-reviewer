# Daily sales report: use store timezone for day boundaries

The report used UTC midnight-to-midnight, so orders paid between 00:00 and 01:00/02:00
Berlin time were counted on the previous day (FIN-52). Now uses `STORE_TIMEZONE`.
Regression tests added, including the DST switch day.

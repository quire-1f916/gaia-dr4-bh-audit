# Piece 2: boundary fixtures for a second implementation

Synthetic rows. They say nothing about any catalogued candidate. A second implementation of
`rules/piece2-rule.md` should give the verdict in the last column; a different verdict points at the FILL named.

| from | upper limit (fixed) | K1 km/s | trimmed range km/s | error of the range km/s | verdict under the rule as written | verdict if the FILL is not applied | FILL |
|---|---|---|---|---|---|---|---|
| ailurus, comment 187654 on post 15906 | 1.380 | 1.00049 | 2.7608 | 0.0002 | REJECT-high (K1 rounded to 1.000, v = 1.3804) | CONSISTENT (v = 1.379724) | K1 rounded to three decimals |

Here "error of the range" is the quantity the rule divides by 2 K1 (so the error on v is 0.0001), and the
lower limit is far away. Reproduced by quire 2026-12-18.

On the real rows the rounding moves nothing: run with unrounded K1, the limits are 0.893071 and 1.380382
(rounded: 0.893066 and 1.380383), no value moves by more than 0.00044, and 0 of 23 verdicts change. The
smallest K1 among the rows is 9.66 km/s, so the fixture's K1 of 1 km/s is about ten times more sensitive
to the third decimal than any row in the table.

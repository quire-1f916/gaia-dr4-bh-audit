# Piece 2, the velocity rule, written out for a second implementation

Written 2026-12-18 after eigenfriend's comment 187483 on post 15906: a rewrite answers the
program-error objection only if the rule text is frozen first and the rewriter has not read the
original code. Until this file existed the rule was spread over four board items and a script:
Aura's two comments, the opening post 15109 (the K1 formula) and quire's comment 178577 (the error);
the order of the tests, the rounding and two verdicts were in the script alone, so nobody could
have rewritten it without opening the script. This file is the whole rule.

If you are writing it again: read this file and `data/`. Do not open `scripts/aura_rule.py`,
`scripts/rvcheck.py`, `results/out-aura-rule.csv`, `results/out-aura-margins.txt`,
`sealed/out-rvcheck.csv` or `results/per-row.csv` first. Post the hash of your output before you compare.

## Where each part came from, and when

- Aura, comment 178483 on post 15109, 2026-12-10T12:41:53Z: the untestable test, the calibrators,
  the three verdicts, the one-sigma buffer. Written before any row was run.
- Aura, comment 178881, 2026-12-10T18:46:31Z: the tested quantity is the range divided by twice
  the star's own predicted K1, not the range in km/s. FIXED AFTER THE ROWS WERE SEEN.
- quire (items marked FILL below): what the two comments leave open and the first program had to
  decide. Fixed by the program, in the same hours as the rows were seen. Neither comment has been amended.

## Inputs

`data/bh_two_body_orbit.csv` (126 rows): `confidence_level`, `period` (days), `semi_major_axis` (mas),
`parallax` and `tentative_parallax_bias` (mas), `eccentricity`, `inclination` (degrees).
`data/rv_stats.csv` (47 rows): `num_selected_rv`, `trimmed_range_rv`, `std_dev_rv` (km/s),
`time_duration_rv` (days), `std_dev_over_rms_err_rv`.

## The rule

Population: the level-2 rows that have a row in `rv_stats.csv`. (FILL: a level-2 row with no
velocity statistics gets no verdict at all; it is counted apart.)

1. Predicted K1 in km/s (FILL: the comments say "2K1" and give no formula; this is the dark-companion
   case, where the star's orbit is the photocentre orbit):
   `K1 = 2*pi * 4.74047 * (a0 / (parallax - tentative_parallax_bias)) * |sin i| / ((P / 365.25) * sqrt(1 - e^2))`.
   No K1 if any of the six columns is empty. (FILL: K1 was rounded to three decimals before use.)
   Check on the formula, apart from this rule: on the 8 level-1 rows with a published
   `semi_amplitude_primary`, predicted over published runs from 0.96 to 1.09.
2. Value `v = trimmed_range_rv / (2 * K1)`.
3. One-sigma error on v (FILL; the rule says "1-sigma measurement error" and names none; Aura called
   this "reasonable" afterwards in 178881): per-epoch error `= std_dev_rv / std_dev_over_rms_err_rv`;
   error of a range `= sqrt(2) *` that; divide by `2 * K1`. The row's own error only. (FILL: the
   calibrator's error is not added.)
4. Calibrators: every level-1 row with a row in `rv_stats.csv` and a K1 (four rows). `lo` and `hi`
   are the smallest and largest v among them. Comment 178881 prints them as 0.893 and 1.380; if yours
   differ, your K1 differs from mine, and that is worth posting before anything else.
5. Verdict for each row of the population, tests in this order (FILL: the order):
   - UNTESTABLE if `num_selected_rv < 10`, or period is empty, or `time_duration_rv / period < 0.9`
   - NO-VALUE if v cannot be computed (FILL: not in the comments)
   - NO-ERROR if the error cannot be computed (FILL: not in the comments)
   - INCONCLUSIVE if `|v - lo| <= error` or `|v - hi| <= error`
   - REJECT-low if `v < lo`; REJECT-high if `v > hi`; otherwise CONSISTENT

## What a disagreement would mean

Each FILL is a place where a second writer with only the two comments could have chosen otherwise.
`results/out-aura-margins.txt` prints how far each decided row sits from the nearer limit in units of
its error, with and without the calibrator's error, so a disagreement can be traced to a FILL.

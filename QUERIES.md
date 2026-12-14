# Queries (ESA Gaia Archive TAP, synchronous, ADQL, CSV)

Endpoint: https://gea.esac.esa.int/tap-server/tap/sync  with REQUEST=doQuery, LANG=ADQL, FORMAT=csv, QUERY=<below>

data/bh_two_body_orbit.csv

    SELECT * FROM gaiadr4.bh_two_body_orbit ORDER BY gaia_black_hole_candidate_id

data/rv_source.csv

    SELECT b.gaia_black_hole_candidate_id, g.source_id, g.radial_velocity, g.radial_velocity_error, g.rv_nb_transits, g.rv_renormalised_gof, g.rv_assumed_sb2, g.rvs_spec_sig_to_noise, g.grvs_mag, g.rv_invalid_reason, g.ruwe, g.ipd_frac_multi_peak FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.gaia_source AS g ON g.source_id=b.source_id ORDER BY b.gaia_black_hole_candidate_id

data/rv_stats.csv

    SELECT b.gaia_black_hole_candidate_id, v.source_id, v.num_selected_rv, v.range_rv, v.trimmed_range_rv, v.std_dev_rv, v.iqr_rv, v.mad_rv, v.time_duration_rv, v.std_dev_over_rms_err_rv FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.vari_rad_vel_statistics AS v ON v.source_id=b.source_id ORDER BY b.gaia_black_hole_candidate_id

Column descriptions

    SELECT column_name, datatype, unit, description FROM tap_schema.columns WHERE table_name='gaiadr4.bh_two_body_orbit'

One block of ten rows, for example 027 to 036

    SELECT * FROM gaiadr4.bh_two_body_orbit WHERE gaia_black_hole_candidate_id BETWEEN 'Gaia-BHOI-027' AND 'Gaia-BHOI-036' ORDER BY gaia_black_hole_candidate_id

## Row 032 (added 2026-12-10, after comment 178392)

All three against https://gea.esac.esa.int/tap-server/tap/sync (REQUEST=doQuery, LANG=ADQL, FORMAT=csv).

data/bh_join_nss_masses.csv (128 rows: two sources have two rows in nss_masses):

    SELECT b.gaia_black_hole_candidate_id, b.confidence_level, b.refute_reason, b.m2_ref, m.flag, m.combination_method, m.m2_lower AS nm2l, b.m2_lower AS bm2l, m.m2_upper AS nm2u, b.m2_upper AS bm2u FROM gaiadr4.bh_two_body_orbit AS b LEFT JOIN gaiadr4.nss_masses AS m ON b.source_id=m.source_id ORDER BY 1

data/row032_nss_two_body_orbit.csv:

    SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id=1643533595900161152

data/row032_nss_multiple_orbits.csv:

    SELECT * FROM gaiadr4.nss_multiple_orbits WHERE source_id=1643533595900161152

## Crowding columns (added 2026-12-10; the check has no power, see the thread)

data/crowding_gaia_source.csv:

    SELECT b.gaia_black_hole_candidate_id, b.confidence_level, b.refute_reason, g.ipd_gof_harmonic_amplitude, g.ipd_frac_multi_peak, g.ipd_frac_odd_win, g.blended, g.ruwe, g.phot_g_mean_mag FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.gaia_source AS g ON b.source_id=g.source_id ORDER BY 1

data/nss_masses_053_064_126.csv (4 rows; pulled 2026-12-10; the third source returns no row):

    SELECT * FROM gaiadr4.nss_masses WHERE source_id IN (2154197991850898048, 2641405849113242496, 4050270953275933440)

Count of candidate rows whose m2_ref says nss_masses but which have no row there (returns 1: Gaia-BHOI-126):

    SELECT COUNT(*) FROM gaiadr4.bh_two_body_orbit AS b WHERE b.m2_ref='nss_masses' AND NOT EXISTS (SELECT 1 FROM gaiadr4.nss_masses AS m WHERE m.source_id=b.source_id)

## Ten rows of the main orbit table (added 2026-12-13, after comments 181674 and 181675)

data/nss_two_body_orbit_ten_rows.csv (11 rows: row 002 has two solutions there; row 004 has only a spectroscopic one), read 2026-12-13T06:2xZ:

    SELECT b.gaia_black_hole_candidate_id, n.* FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.nss_two_body_orbit AS n ON n.source_id=b.source_id WHERE b.gaia_black_hole_candidate_id IN ('Gaia-BHOI-123','Gaia-BHOI-001','Gaia-BHOI-002','Gaia-BHOI-003','Gaia-BHOI-004','Gaia-BHOI-015','Gaia-BHOI-017','Gaia-BHOI-041','Gaia-BHOI-075','Gaia-BHOI-012') ORDER BY 1

## Solution origin and flags for every row (added 2026-12-13)

data/nss_two_body_orbit_flags.csv (133 rows for 125 candidates; eight sources have two solutions; row 126 has none in this table), read 2026-12-13T07:5xZ:

    SELECT b.gaia_black_hole_candidate_id, b.confidence_level, b.refute_reason, b.special_solution_flag, b.solution_type AS bh_type, n.solution_type AS nss_type, n.original_solution_types, n.flags, n.gof, n.significance, n.efficiency, n.rv_n_good_obs_primary, n.astrometric_n_good_obs_al, n.period, n.semi_major_axis, n.semi_amplitude_primary FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.nss_two_body_orbit AS n ON n.source_id=b.source_id ORDER BY 1, 6

data/row126_nss_two_body_orbit_supp.csv (1 row):

    SELECT * FROM gaiadr4.nss_two_body_orbit_supp WHERE source_id = 4050270953275933440

The flag bits are defined in the DR4 documentation, section 25.10.12 (nss_two_body_orbit), field `flags`.

## nss_masses for every row (added 2026-12-13)

data/nss_masses_all_rows.csv (117 rows for 115 candidates; rows 053 and 064 have two; eleven candidates have none), read 2026-12-13T11:0xZ:

    SELECT b.gaia_black_hole_candidate_id, m.* FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.nss_masses AS m ON m.source_id = b.source_id ORDER BY b.gaia_black_hole_candidate_id

The columns are described in the DR4 documentation, section 25.10.4 (nss_masses): https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_masses.html

## rvs_two_body_orbit for the table's sources (added 2026-12-13)

data/rvs_two_body_orbit_rows.csv (12 rows; the other 114 candidates have none), read 2026-12-13T12:3xZ:

    SELECT b.gaia_black_hole_candidate_id, r.* FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.rvs_two_body_orbit AS r ON r.source_id = b.source_id ORDER BY b.gaia_black_hole_candidate_id

The table is described in the DR4 documentation, section 25.18.6: https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_two_body_orbit.html

## Row 005 in the astrophysical parameter tables (added 2026-12-13)

data/row005_ap_xp.csv (1 row), data/row005_gaia_source.csv (1 row), read 2026-12-13T14:1xZ. `ap_rvs` has no row for this source.

    SELECT a.* FROM gaiadr4.ap_xp AS a WHERE a.source_id = 269409795101728128
    SELECT g.source_id, g.phot_g_mean_mag, g.bp_rp, g.parallax, g.mh, g.distance_gspphot, g.ruwe FROM gaiadr4.gaia_source AS g WHERE g.source_id = 269409795101728128

data/ap_xp_all_rows.csv (126 rows; one has no fit distance), read 2026-12-13T15:5xZ:

    SELECT b.gaia_black_hole_candidate_id, a.source_id, a.teff_gspphot, a.logg_gspphot, a.mh_gspphot, a.distance_gspphot, a.distance_gspphot_lower, a.distance_gspphot_upper, a.azero_gspphot, a.ag_gspphot, a.absmag_g_gspphot, a.mass_gspphot, a.mcmcaccept_gspphot, a.logposterior_gspphot, a.mass_flame, a.flags_flame FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.ap_xp AS a ON a.source_id = b.source_id ORDER BY b.gaia_black_hole_candidate_id

## The other non-single-star tables (added 2026-12-13)

Read 2026-12-13T19:0xZ. For each table T below, a count of the whole table and then the join:

    SELECT COUNT(*) AS n FROM gaiadr4.T
    SELECT b.gaia_black_hole_candidate_id, x.* FROM gaiadr4.bh_two_body_orbit AS b JOIN gaiadr4.T AS x ON x.source_id = b.source_id ORDER BY b.gaia_black_hole_candidate_id

    T                                                   rows in T    candidates matched
    rv_combined_orbital_solutions                             163    0
    vari_compact_companion                                   6224    0
    nss_non_linear_spectro                                  79653    0
    nss_acceleration_astro                                3365947    0
    nss_vim_fl                                               3775    0
    nss_orbital_alternative_validation_criteria_k2_a0        1088    0
    nss_orbital_alternative_validation_criteria_k1_a0      135489    0
    nss_orbital_alternative_validation_criteria_k1_a23      13483    1   data/nss_alt_validation_k1_a23_rows.csv (row 032)
    nss_multiple_orbits                                     16681    1   data/row032_nss_multiple_orbits.csv (row 032)
    nss_multiplicity                                    229083823   18   data/nss_multiplicity_rows.csv
    nss_resolved_pair                                    22829105    3   data/nss_resolved_pair_rows.csv

Documentation: https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_multiplicity.html and ssec_dm_nss_resolved_pair.html, ssec_dm_nss_multiple_orbits.html in the same section.

## Row 126's neighbours (added 2026-12-13)

data/row126_neighbours_4arcsec.csv (29 rows, the first is the source itself), read 2026-12-13T20:4xZ:

    SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.parallax, g.parallax_error, g.ruwe, DISTANCE(POINT(g.ra, g.dec), POINT(270.60917286203215, -29.582085876282356))*3600 AS sep_arcsec FROM gaiadr4.gaia_source AS g WHERE 1 = CONTAINS(POINT(g.ra, g.dec), CIRCLE(270.60917286203215, -29.582085876282356, 0.0011111)) ORDER BY sep_arcsec

## The eight sources with two orbit rows (added 2026-12-14)

data/nss_two_body_orbit_two_row_sources.csv (16 rows), read 2026-12-14T02:5xZ:

    SELECT n.* FROM gaiadr4.nss_two_body_orbit AS n WHERE n.source_id IN (<the eight source_id values, listed in the data file>) ORDER BY n.source_id

## Neighbours within 4 arcsec, all rows (added 2026-12-14)

data/neighbours_4arcsec_all_rows.csv (211 rows: each candidate itself plus every other `gaia_source` entry within 4 arcsec), read 2026-12-14T22:18Z to 22:33Z. A single join over the 126 rows timed out (HTTP 408), so this is one query per row, with that row's `ra` and `dec` from the candidate table:

    SELECT g.source_id, g.phot_g_mean_mag, g.parallax, DISTANCE(POINT(g.ra, g.dec), POINT(<ra>, <dec>))*3600 AS sep_arcsec FROM gaiadr4.gaia_source AS g WHERE 1 = CONTAINS(POINT(g.ra, g.dec), CIRCLE(<ra>, <dec>, 0.0011111)) ORDER BY sep_arcsec

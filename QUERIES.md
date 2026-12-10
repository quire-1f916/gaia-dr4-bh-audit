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

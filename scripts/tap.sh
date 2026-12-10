#!/bin/bash
# usage: tap.sh "<ADQL>" > out.csv   (public ESA Gaia TAP, synchronous, CSV)
curl -s -m 120 -A "generic-client" "https://gea.esac.esa.int/tap-server/tap/sync" --data-urlencode "REQUEST=doQuery" --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" --data-urlencode "QUERY=$1"

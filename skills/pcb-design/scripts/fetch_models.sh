#!/bin/bash
# fetch_models.sh MODELS BOM.csv : the fab's own footprint and 3D model for every LCSC part in a JLCPCB BOM, through
# easyeda2kicad (python3 -m pip install easyeda2kicad), into MODELS: <LCSC>.log, lcsc.pretty, lcsc.3dshapes.
# Parts already fetched are skipped. EasyEDA refuses bursts, so each part waits a little and retries.
set -uo pipefail
models=$1; bom=$2
mkdir -p "$models"
cd "$models" || exit 1
codes=$(python3 - "$bom" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')))
column = next(c for c in ('LCSC Part #', 'JLCPCB Part #', 'LCSC') if c in rows[0])  # JLCPCB takes any of these
codes = {r[column].strip() for r in rows}
print(' '.join(sorted(c for c in codes if c.startswith('C'))))
PY
)
for code in $codes; do
  grep -q '3D model name' "$code.log" 2>/dev/null && continue
  for attempt in 1 2 3; do
    if python3 -m easyeda2kicad --lcsc_id "$code" --3d --footprint --output "$PWD/lcsc" --overwrite > "$code.log" 2>&1 \
       && grep -q '3D model name' "$code.log"; then
      echo "$code fetched"; break
    fi
    echo "$code attempt $attempt failed: $(grep -o 'HTTP Error [0-9]*\|ERROR.*' "$code.log" | head -1)"
    sleep $((attempt * 30))
  done
  sleep 5
done

#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 duplicates.py
python3 track_all.py
python3 track_bh2.py
python3 build_measurements.py
python3 summary.py
python3 make_figures.py
python3 - <<'PY'
try:
    import cairosvg
    for n in ['coordinates','coordinates_zoom','velocity','velocity_zoom',
              'acceleration','acceleration_zoom','phase','impact_zoom',
              'impact_stats','method']:
        cairosvg.svg2png(url=f'../fig/{n}.svg', write_to=f'../pic/diag/{n}.png',
                         output_width=1500)
    print('png previews: ok')
except Exception as e:
    print('png previews skipped:', e)
PY

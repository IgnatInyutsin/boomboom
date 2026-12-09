#!/usr/bin/env python3
"""Перенос калибровки, снятой по короткому окну, на окно полного трекинга.

Автокалибровка movie03 считает параметры сцены по первым секундам
(по умолчанию 0..15 с).  Здесь тот же calib переписывается на полный
интервал видео (или на указанный в config.json), а исходное окно
сохраняется как calib_t0/calib_t1.

Заодно создаётся calib.json для валидационного прогона (окно калибровки).
"""
import argparse
import json
import os


def load(path):
    with open(path) as f:
        return json.load(f)


def save(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('calib_in')
    ap.add_argument('--config', required=True)
    ap.add_argument('--out', required=True, help='calib.json для полного окна')
    ap.add_argument('--out-validate', default=None, help='calib.json для окна калибровки')
    args = ap.parse_args()

    cfg = load(args.config)
    calib = load(args.calib_in)
    duration = float(calib['n_frames']) / float(calib['fps'])

    calib_t0 = float(cfg.get('calib', {}).get('t0', calib.get('t0', 0.0)))
    calib_t1 = float(cfg.get('calib', {}).get('t1', calib.get('t1', 15.0)))
    calib_t1 = min(calib_t1, duration)
    track_t0 = float(cfg.get('track', {}).get('t0', 0.0))
    track_t1 = cfg.get('track', {}).get('t1', None)
    track_t1 = duration if track_t1 is None else min(float(track_t1), duration)

    # ручные уточнения калибровки для сложных сцен (config.json)
    over = cfg.get('calib', {}).get('overrides', {})
    for key in ('table_edge_y', 'table_polarity', 'table_edge_y_min', 'table_edge_y_max',
                'table_y_min', 'table_y_max',
                'table_period_s', 'table_freq_hz', 'ball_x', 'ball_r_px',
                's_px_per_mm', 'ball_diameter_mm'):
        if key in over:
            calib[key] = over[key]

    val_t0 = float(cfg.get('validate', {}).get('t0', calib_t0))
    val_t1 = float(cfg.get('validate', {}).get('t1', calib_t1))
    val_t1 = min(val_t1, duration)
    calib['calib_t0'] = calib_t0
    calib['calib_t1'] = calib_t1
    calib['validate_t0'] = val_t0
    calib['validate_t1'] = val_t1
    calib['track_t0'] = track_t0
    calib['track_t1'] = track_t1
    calib['duration_s'] = duration
    calib['slow_motion_k'] = float(cfg.get('k', 16.0))

    full = dict(calib)
    full['t0'] = track_t0
    full['t1'] = track_t1
    save(args.out, full)

    if args.out_validate:
        val = dict(calib)
        val['t0'] = val_t0
        val['t1'] = val_t1
        save(args.out_validate, val)

    print(f'калибровка: {calib_t0:.2f}..{calib_t1:.2f} с; '
          f'валидация: {val_t0:.2f}..{val_t1:.2f} с; '
          f'трекинг: {track_t0:.2f}..{track_t1:.2f} с из {duration:.2f} с')
    print('записано', args.out)
    if args.out_validate:
        print('записано', args.out_validate)


if __name__ == '__main__':
    main()

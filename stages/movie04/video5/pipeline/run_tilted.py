#!/usr/bin/env python3
"""Полный прогон видео с ректификацией наклона стола.

Шаги: трек кромки одной линией (edge_line.py) -> ректифицированный клип ->
калибровка для ректифицированных координат -> полный трек шарика,
измерения, удары, серии, адекватность -> валидация 15 с и активный
15-секундный образец -> отчёты.

Пример:
  python3 run_tilted.py ../video3
  python3 run_tilted.py ../video3 --only full,reports --skip-tilt
"""
import argparse
import csv
import datetime
import json
import os
import shutil
import subprocess
import sys

import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ['tilt', 'full', 'validate', 'active', 'reports']
CORE = ['table.csv', 'ball.csv', 'measurements.csv', 'impacts.csv',
        'summary.json', 'analysis.json', 'e_vs_impact.csv',
        'adequacy.json', 'adequacy.md', 'series.csv', 'series_impacts.csv',
        'series_candidates.csv', 'series_summary.json', 'near_miss.csv',
        'series_validate.csv', 'series_impacts_validate.csv',
        'series_candidates_validate.csv', 'series_summary_validate.json',
        'near_miss_validate.csv', 'series_active.csv',
        'series_impacts_active.csv', 'series_candidates_active.csv',
        'series_summary_active.json', 'near_miss_active.csv', 'log.txt']


class Log:
    def __init__(self, path):
        self.f = open(path, 'a')
        self.f.write('\n' + '=' * 78 + '\n')
        self.f.write(f'запуск {datetime.datetime.now().isoformat(timespec="seconds")}\n')
        self.f.flush()

    def line(self, s):
        print(s, flush=True)
        self.f.write(s + '\n')
        self.f.flush()

    def close(self):
        self.f.close()


def run(log, cmd):
    log.line('$ ' + ' '.join(cmd))
    p = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert p.stdout is not None
    for line in p.stdout:
        log.line(line.rstrip('\n'))
    rc = p.wait()
    if rc != 0:
        log.line(f'[ОШИБКА] код {rc}')
        raise SystemExit(rc)
    log.line('[ok]')


def load(path):
    with open(path) as f:
        return json.load(f)


def save(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def write_table(rows, t0, t1, path):
    sel = [r for r in rows if t0 <= float(r['t']) <= t1]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['frame', 't', 'y', 'strength',
                                          'valid', 'interpolated'])
        w.writeheader()
        for r in sel:
            w.writerow(dict(frame=r['frame'], t=r['t'], y=r['y'],
                            strength=r['strength'], valid=r['valid'],
                            interpolated=r['interpolated']))
    return sel


def archive_unrectified(cad):
    arch = os.path.join(cad, 'archive', 'unrectified')
    marker = os.path.join(arch, 'calib_unrectified.json')
    if os.path.exists(marker):
        return
    os.makedirs(arch, exist_ok=True)
    for name in CORE:
        src = os.path.join(cad, name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(arch, name))
    src = os.path.join(cad, 'calib.json')
    if os.path.exists(src):
        shutil.copy2(src, marker)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir', help='папка видео (stages/movie04/<name>)')
    ap.add_argument('--only', default=None,
                    help='шаги через запятую: ' + ','.join(STEPS))
    ap.add_argument('--skip-tilt', action='store_true',
                    help='не пересчитывать кромку/ректификацию')
    ap.add_argument('--force-report', action='store_true')
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    cfg = load(os.path.join(root, 'config.json'))
    cad = os.path.join(root, 'cad')
    vcad = os.path.join(cad, 'validate')
    acad = os.path.join(cad, 'active')
    for p in (cad, vcad, acad, os.path.join(root, 'fig'), os.path.join(root, 'pic')):
        os.makedirs(p, exist_ok=True)
    log = Log(os.path.join(cad, 'log_tilted.txt'))

    steps = [s.strip() for s in (args.only.split(',') if args.only else STEPS)
             if s.strip()]
    bad = [s for s in steps if s not in STEPS]
    if bad:
        sys.exit(f'неизвестные шаги: {bad}')

    video = cfg['video_path']
    ai = cfg.get('active_interval') or [float(cfg.get('track', {}).get('t0', 0)),
                                        float(cfg.get('track', {}).get('t1', 240))]
    t0, t1 = float(ai[0]), float(ai[1])
    tcfg = cfg.get('tilt', {})
    x_ref = float(tcfg.get('x_ref', 420.0))
    ball_x = int(tcfg.get('ball_x', 410))
    u_max = int(tcfg.get('u_max', 220))
    u_min = int(tcfg.get('u_min', 50))
    x_tol = int(tcfg.get('x_tol', 35))
    period = float(tcfg.get('period_s', cfg.get('calib', {}).get(
        'overrides', {}).get('table_period_s', 1.7125)))
    k = float(cfg.get('k', 16.0))
    prior_path = os.path.join(cad, 'prior_core.csv')
    prior_args = ['--prior', prior_path] if os.path.exists(prior_path) else []
    sc = cfg.get('series', {})
    series_args = ['--min-impacts', str(int(sc.get('min_impacts', 3))),
                   '--period-tol', str(float(sc.get('period_tol', 0.10))),
                   '--phase-tol', str(float(sc.get('phase_tol', 20.0))),
                   '--near-phase-max', str(float(sc.get('near_phase_max', 25.0)))]

    log.line(f'видео {cfg.get("video")}: {video}')
    log.line(f'активный интервал {t0:.1f}…{t1:.1f} с; шаги: {steps}')
    if 'tilt' in steps and not args.skip_tilt:
        archive_unrectified(cad)
        run(log, ['python3', 'edge_line.py', video,
                  '--t0', '0', '--t1', str(t1),
                  '--x-ref', str(x_ref), '--period', str(period),
                  '--outdir', cad])
    edge_path = os.path.join(cad, 'edge_line.csv')
    if not os.path.exists(edge_path):
        sys.exit(f'нет {edge_path}; запустите шаг tilt')
    with open(edge_path) as f:
        edge_rows = list(csv.DictReader(f))
    tilt = load(os.path.join(cad, 'tilt.json'))
    rect_video = os.path.abspath(tilt['rectified']['path'])
    rect_n = int(tilt['rectified']['frames'])
    fps = float(tilt['rectified']['fps'])

    # ---------------------------------------------------------------- full
    if 'full' in steps:
        table = write_table(edge_rows, t0, t1, os.path.join(cad, 'table.csv'))
        if not table:
            sys.exit('в edge_line.csv нет строк для активного интервала')
        base_path = os.path.join(cad, 'archive', 'unrectified',
                                 'calib_unrectified.json')
        base = load(base_path if os.path.exists(base_path) else
                    os.path.join(cad, 'calib.json'))
        calib = dict(base)
        vwin = cfg.get('validate') or {}
        calib.update(video=os.path.basename(rect_video),
                     video_path=os.path.abspath(rect_video),
                     t0=t0, t1=t1, track_t0=t0, track_t1=t1,
                     validate_t0=float(vwin.get('t0', t0)),
                     validate_t1=float(vwin.get('t1', min(t0 + 15.0, t1))),
                     n_frames=rect_n, duration_s=t1, fps=fps,
                     table_edge_y=float(table[0]['y']),
                     table_polarity=-1,
                     table_period_s=period, table_freq_hz=1.0 / period,
                     ball_x=ball_x,
                     ball_r_px=float(tcfg.get('ball_r_px', 10)),
                     s_px_per_mm=float(tcfg.get('s_px_per_mm', 2.0)),
                     slow_motion_k=k, time_offset_s=0.0,
                     tilt=tilt)
        save(os.path.join(cad, 'calib.json'), calib)
        run(log, ['python3', 'track_ball_v6.py', rect_video,
                  os.path.join(cad, 'calib.json'),
                  os.path.join(cad, 'table.csv'),
                  '--out', os.path.join(cad, 'ball.csv'),
                  '--r', str(tcfg.get('ball_r_px', 20)),
                  '--u-min', str(u_min), '--u-max', str(u_max),
                  '--x-tol', str(x_tol),
                  '--x-shift', str(tcfg.get('x_shift', 0.0)),
                  '--seed-t', str(t0), '--seed-x', str(ball_x)] + prior_args)
        run(log, ['python3', 'build_measurements.py',
                  os.path.join(cad, 'calib.json'),
                  '--table', os.path.join(cad, 'table.csv'),
                  '--ball', os.path.join(cad, 'ball.csv'),
                  '--out', os.path.join(cad, 'measurements.csv'),
                  '--k', str(k)])
        run(log, ['python3', 'analyze.py', os.path.join(cad, 'calib.json'),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--summary', os.path.join(cad, 'summary.json'),
                  '--out', os.path.join(cad, 'analysis.json')])
        run(log, ['python3', 'figures.py', os.path.join(cad, 'calib.json'),
                  '--outdir', root, '--tag', '', '--k', str(k),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--ball', os.path.join(cad, 'ball.csv')])
        run(log, ['python3', 'figures_extra.py', os.path.join(cad, 'calib.json'),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--outdir', root, '--tag', '', '--k', str(k)])
        run(log, ['python3', 'series_check.py',
                  '--calib', os.path.join(cad, 'calib.json'),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--outdir', root, '--tag', '',
                  '--slow-motion', str(k)] + series_args)
        run(log, ['python3', 'check_adequacy.py', '--dir', root])
        run(log, ['python3', 'interval_summary.py',
                  '--calib', os.path.join(cad, 'calib.json'),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--summary', os.path.join(cad, 'summary.json'),
                  '--t0', str(t0), '--t1', str(t1),
                  '--out', os.path.join(cad, f'interval_{int(t0)}_{int(t1)}.json')])
        # архив min=4
        run(log, ['python3', 'series_check.py',
                  '--calib', os.path.join(cad, 'calib.json'),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--outdir', root, '--tag', 'min4',
                  '--slow-motion', str(k),
                  '--min-impacts', '4',
                  '--period-tol', str(float(sc.get('period_tol', 0.10))),
                  '--phase-tol', str(float(sc.get('phase_tol', 20.0))),
                  '--near-phase-max', str(float(sc.get('near_phase_max', 25.0)))])
        arch = os.path.join(cad, 'archive')
        os.makedirs(arch, exist_ok=True)
        for name in ('series_min4.csv', 'series_impacts_min4.csv',
                     'series_candidates_min4.csv', 'near_miss_min4.csv',
                     'series_summary_min4.json'):
            src = os.path.join(cad, name)
            if os.path.exists(src):
                shutil.move(src, os.path.join(arch, name))

    def run_window(name, wt0, wt1, wdir, prefix):
        wdir = os.path.abspath(wdir)
        os.makedirs(wdir, exist_ok=True)
        table = write_table(edge_rows, wt0, wt1, os.path.join(wdir, 'table.csv'))
        if not table:
            log.line(f'[WARN] нет строк для {name} {wt0}..{wt1}')
            return
        calib = load(os.path.join(cad, 'calib.json'))
        calib['t0'] = wt0
        calib['t1'] = wt1
        save(os.path.join(wdir, 'calib.json'), calib)
        wu_min = int(tcfg.get('validate_u_min', 30)) if name == 'validate' else u_min
        run(log, ['python3', 'track_ball_v6.py', rect_video,
                  os.path.join(wdir, 'calib.json'),
                  os.path.join(wdir, 'table.csv'),
                  '--out', os.path.join(wdir, 'ball.csv'),
                  '--r', str(tcfg.get('ball_r_px', 20)),
                  '--u-min', str(wu_min), '--u-max', str(u_max),
                  '--x-tol', str(x_tol),
                  '--x-shift', str(tcfg.get('x_shift', 0.0)),
                  '--seed-t', str(wt0), '--seed-x', str(ball_x)] + prior_args)
        run(log, ['python3', 'build_measurements.py',
                  os.path.join(wdir, 'calib.json'),
                  '--table', os.path.join(wdir, 'table.csv'),
                  '--ball', os.path.join(wdir, 'ball.csv'),
                  '--out', os.path.join(wdir, 'measurements.csv'),
                  '--k', str(k)])
        run(log, ['python3', 'analyze.py', os.path.join(wdir, 'calib.json'),
                  '--measurements', os.path.join(wdir, 'measurements.csv'),
                  '--impacts', os.path.join(wdir, 'impacts.csv'),
                  '--summary', os.path.join(wdir, 'summary.json'),
                  '--out', os.path.join(wdir, 'analysis.json')])
        run(log, ['python3', 'figures.py', os.path.join(wdir, 'calib.json'),
                  '--outdir', root, '--tag', name, '--k', str(k),
                  '--measurements', os.path.join(wdir, 'measurements.csv'),
                  '--impacts', os.path.join(wdir, 'impacts.csv'),
                  '--ball', os.path.join(wdir, 'ball.csv')])
        run(log, ['python3', 'figures_extra.py', os.path.join(wdir, 'calib.json'),
                  '--measurements', os.path.join(wdir, 'measurements.csv'),
                  '--impacts', os.path.join(wdir, 'impacts.csv'),
                  '--outdir', root, '--tag', name, '--k', str(k)])
        run(log, ['python3', 'series_check.py',
                  '--calib', os.path.join(wdir, 'calib.json'),
                  '--measurements', os.path.join(wdir, 'measurements.csv'),
                  '--outdir', root, '--tag', prefix,
                  '--slow-motion', str(k)] + series_args)
        run(log, ['python3', 'check_adequacy.py', '--dir', root,
                  '--prefix', prefix])

    if 'validate' in steps:
        v = cfg.get('validate') or {}
        vt0 = float(v.get('t0', t0))
        vt1 = float(v.get('t1', min(t0 + 15.0, t1)))
        run_window('validate', vt0, vt1, vcad, 'validate')

    if 'active' in steps:
        smp = (cfg.get('samples') or [{'name': 'active', 't0': 120.0, 't1': 135.0}])[0]
        wt0, wt1 = float(smp['t0']), float(smp['t1'])
        run_window('active', wt0, wt1, acad, 'active')

    if 'reports' in steps:
        cmd = ['python3', 'make_report.py', '--dir', root]
        if args.force_report:
            cmd.append('--force')
        run(log, cmd)

    log.line('готово: ' + root)
    log.close()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Полный прогон одного видео этапа movie04.

Порядок: автокалибровка -> подготовка окон -> кандидаты -> (выбор) ->
валидация первых 15 с с проверкой адекватности -> полный прогон ->
отчёты.  Валидация останавливает работу при FAIL, чтобы трекинг можно
было поправить до дорогого полного прохода.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ALL_STEPS = ['calib', 'candidates', 'select', 'validate', 'full', 'samples', 'reports']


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
    t0 = datetime.datetime.now()
    p = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert p.stdout is not None
    for line in p.stdout:
        log.line(line.rstrip('\n'))
    rc = p.wait()
    dt = (datetime.datetime.now() - t0).total_seconds()
    if rc != 0:
        log.line(f'[ОШИБКА] код {rc}; {dt:.1f} с')
        raise SystemExit(rc)
    log.line(f'[ok] {dt:.1f} с')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir', help='папка видео (stages/movie04/<name>)')
    ap.add_argument('--only', default=None,
                    help='шаги через запятую: ' + ','.join(ALL_STEPS))
    ap.add_argument('--skip-validate', action='store_true')
    ap.add_argument('--allow-fail', action='store_true',
                    help='продолжить полный прогон при FAIL валидации')
    ap.add_argument('--force-report', action='store_true')
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    cfg_path = os.path.join(root, 'config.json')
    if not os.path.exists(cfg_path):
        sys.exit(f'нет config.json: {cfg_path}; сначала new_video.py')
    with open(cfg_path) as f:
        cfg = json.load(f)
    video = cfg['video_path']
    k = float(cfg.get('k', 16.0))
    u_max = int(cfg.get('track', {}).get('u_max', 200))
    x_tol = int(cfg.get('track', {}).get('x_tol', 14))
    cad = os.path.join(root, 'cad')
    vcad = os.path.join(cad, 'validate')
    for p in (cad, vcad, os.path.join(root, 'fig'), os.path.join(root, 'pic')):
        os.makedirs(p, exist_ok=True)
    log = Log(os.path.join(cad, 'log.txt'))
    def series_args():
        sc = cfg.get('series', {})
        return ['--min-impacts', str(int(sc.get('min_impacts', 4))),
                '--period-tol', str(float(sc.get('period_tol', 0.10))),
                '--phase-tol', str(float(sc.get('phase_tol', 20.0))),
                '--near-phase-max', str(float(sc.get('near_phase_max', 25.0)))]

    steps = [s.strip() for s in (args.only.split(',') if args.only else ALL_STEPS) if s.strip()]
    if args.skip_validate and 'validate' in steps:
        steps.remove('validate')
    bad = [s for s in steps if s not in ALL_STEPS]
    if bad:
        sys.exit(f'неизвестные шаги: {bad}')

    calib = os.path.join(cad, 'calib.json')
    vcalib = os.path.join(vcad, 'calib.json')
    calib0 = os.path.join(cad, 'calib_calib.json')

    def need(*paths):
        for p in paths:
            if not os.path.exists(p):
                sys.exit(f'нет файла {p}; запустите предыдущие шаги')

    log.line(f'видео {cfg.get("video")} ({video})')
    log.line(f'шаги: {steps}')

    if 'calib' in steps:
        c = cfg['calib']
        cmd = ['python3', 'autocalib.py', video,
               '--t0', str(c.get('t0', 0.0)), '--t1', str(c.get('t1', 15.0)),
               '--step', str(c.get('step', 3)),
               '--radius-min', str(c.get('radius_min', 6)),
               '--radius-max', str(c.get('radius_max', 32))]
        ey = c.get('edge_y')
        if ey:
            cmd += ['--edge-y-min', str(int(ey[0])), '--edge-y-max', str(int(ey[1]))]
        cmd += ['--out', calib0]
        run(log, cmd)
        run(log, ['python3', 'prepare_run.py', calib0,
                  '--config', cfg_path, '--out', calib, '--out-validate', vcalib])

    if 'candidates' in steps:
        need(calib, vcalib)
        c = cfg['calib']
        run(log, ['python3', 'candidates.py', video, calib,
                  '--tag', 'validate', '--outdir', root,
                  '--t0', str(c.get('t0', 0.0)), '--t1', str(c.get('t1', 15.0)),
                  '--step', str(c.get('step', 3))])

    if 'select' in steps:
        need(calib, vcalib)
        idx = cfg.get('select')
        if idx:
            for cpath in (calib, vcalib):
                run(log, ['python3', 'choose_candidate.py', cpath,
                          '--index', str(int(idx))])
        else:
            log.line('кандидат не задан — используется авто-выбор автокалибровки')

    if 'validate' in steps:
        need(vcalib)
        run(log, ['python3', 'track_table.py', video, vcalib,
                  '--out', os.path.join(vcad, 'table.csv')])
        run(log, ['python3', 'track_ball.py', video, vcalib,
                  os.path.join(vcad, 'table.csv'),
                  '--out', os.path.join(vcad, 'ball.csv'),
                  '--u-max', str(u_max), '--x-tol', str(x_tol)])
        run(log, ['python3', 'build_measurements.py', vcalib,
                  '--table', os.path.join(vcad, 'table.csv'),
                  '--ball', os.path.join(vcad, 'ball.csv'),
                  '--out', os.path.join(vcad, 'measurements.csv'),
                  '--k', str(k)])
        run(log, ['python3', 'analyze.py', vcalib,
                  '--measurements', os.path.join(vcad, 'measurements.csv'),
                  '--impacts', os.path.join(vcad, 'impacts.csv'),
                  '--summary', os.path.join(vcad, 'summary.json'),
                  '--out', os.path.join(vcad, 'analysis.json')])
        run(log, ['python3', 'figures.py', vcalib, '--outdir', root, '--tag', 'validate',
                  '--k', str(k),
                  '--measurements', os.path.join(vcad, 'measurements.csv'),
                  '--impacts', os.path.join(vcad, 'impacts.csv'),
                  '--ball', os.path.join(vcad, 'ball.csv')])
        run(log, ['python3', 'figures_extra.py', vcalib,
                  '--measurements', os.path.join(vcad, 'measurements.csv'),
                  '--impacts', os.path.join(vcad, 'impacts.csv'),
                  '--outdir', root, '--tag', 'validate', '--k', str(k)])
        run(log, ['python3', 'series_check.py', '--calib', vcalib,
                  '--measurements', os.path.join(vcad, 'measurements.csv'),
                  '--outdir', root, '--tag', 'validate',
                  '--slow-motion', str(k)] + series_args())
        run(log, ['python3', 'check_adequacy.py', '--dir', root,
                  '--prefix', 'validate', '--check-duplicates'])
        with open(os.path.join(vcad, 'adequacy.json')) as f:
            verdict = json.load(f)['overall']
        vwin = cfg.get('validate') or cfg['calib']
        log.line(f'валидация ({vwin.get("t0", 0)}..{vwin.get("t1", 15)} с): {verdict}')
        if verdict == 'FAIL' and not args.allow_fail:
            log.line('полный прогон остановлен: исправьте трекинг/кандидата '
                     'и повторите, либо --allow-fail')
            log.close()
            sys.exit(3)

    if 'full' in steps:
        need(calib)
        run(log, ['python3', 'track_table.py', video, calib,
                  '--out', os.path.join(cad, 'table.csv')])
        run(log, ['python3', 'track_ball.py', video, calib,
                  os.path.join(cad, 'table.csv'),
                  '--out', os.path.join(cad, 'ball.csv'),
                  '--u-max', str(u_max), '--x-tol', str(x_tol)])
        run(log, ['python3', 'build_measurements.py', calib,
                  '--table', os.path.join(cad, 'table.csv'),
                  '--ball', os.path.join(cad, 'ball.csv'),
                  '--out', os.path.join(cad, 'measurements.csv'),
                  '--k', str(k)])
        run(log, ['python3', 'analyze.py', calib,
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--summary', os.path.join(cad, 'summary.json'),
                  '--out', os.path.join(cad, 'analysis.json')])
        run(log, ['python3', 'figures.py', calib, '--outdir', root, '--tag', '',
                  '--k', str(k),
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--ball', os.path.join(cad, 'ball.csv')])
        run(log, ['python3', 'figures_extra.py', calib,
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--impacts', os.path.join(cad, 'impacts.csv'),
                  '--outdir', root, '--tag', '', '--k', str(k)])
        run(log, ['python3', 'series_check.py', '--calib', calib,
                  '--measurements', os.path.join(cad, 'measurements.csv'),
                  '--outdir', root, '--tag', '', '--slow-motion', str(k)] + series_args())
        run(log, ['python3', 'check_adequacy.py', '--dir', root])
        with open(os.path.join(cad, 'adequacy.json')) as f:
            log.line('полное видео: ' + json.load(f)['overall'])

    if 'samples' in steps:
        need(calib)
        for smp in cfg.get('samples', []):
            name = smp['name']
            sdir = os.path.join(cad, name)
            os.makedirs(sdir, exist_ok=True)
            with open(calib) as f:
                sc = json.load(f)
            sc['t0'] = float(smp['t0'])
            sc['t1'] = float(smp['t1'])
            scpath = os.path.join(sdir, 'calib.json')
            with open(scpath, 'w') as f:
                json.dump(sc, f, indent=1, ensure_ascii=False)
            log.line(f'--- образец {name}: {smp["t0"]}..{smp["t1"]} с ---')
            run(log, ['python3', 'track_table.py', video, scpath,
                      '--out', os.path.join(sdir, 'table.csv')])
            run(log, ['python3', 'track_ball.py', video, scpath,
                      os.path.join(sdir, 'table.csv'),
                      '--out', os.path.join(sdir, 'ball.csv'),
                      '--u-max', str(u_max), '--x-tol', str(x_tol)])
            run(log, ['python3', 'build_measurements.py', scpath,
                      '--table', os.path.join(sdir, 'table.csv'),
                      '--ball', os.path.join(sdir, 'ball.csv'),
                      '--out', os.path.join(sdir, 'measurements.csv'),
                      '--k', str(k)])
            run(log, ['python3', 'analyze.py', scpath,
                      '--measurements', os.path.join(sdir, 'measurements.csv'),
                      '--impacts', os.path.join(sdir, 'impacts.csv'),
                      '--summary', os.path.join(sdir, 'summary.json'),
                      '--out', os.path.join(sdir, 'analysis.json')])
            run(log, ['python3', 'figures.py', scpath, '--outdir', root, '--tag', name,
                      '--k', str(k),
                      '--measurements', os.path.join(sdir, 'measurements.csv'),
                      '--impacts', os.path.join(sdir, 'impacts.csv'),
                      '--ball', os.path.join(sdir, 'ball.csv')])
            run(log, ['python3', 'figures_extra.py', scpath,
                      '--measurements', os.path.join(sdir, 'measurements.csv'),
                      '--impacts', os.path.join(sdir, 'impacts.csv'),
                      '--outdir', root, '--tag', name, '--k', str(k)])
            run(log, ['python3', 'series_check.py', '--calib', scpath,
                      '--measurements', os.path.join(sdir, 'measurements.csv'),
                      '--outdir', root, '--tag', name, '--slow-motion', str(k)] + series_args())
            run(log, ['python3', 'check_adequacy.py', '--dir', root, '--prefix', name])

    if 'reports' in steps:
        need(os.path.join(cad, 'summary.json'), os.path.join(vcad, 'summary.json'))
        ai = cfg.get('active_interval')
        if ai:
            run(log, ['python3', 'interval_summary.py', '--calib', calib,
                      '--measurements', os.path.join(cad, 'measurements.csv'),
                      '--impacts', os.path.join(cad, 'impacts.csv'),
                      '--summary', os.path.join(cad, 'summary.json'),
                      '--t0', str(ai[0]), '--t1', str(ai[1]),
                      '--out', os.path.join(cad, f'interval_{int(ai[0])}_{int(ai[1])}.json')])
        cmd = ['python3', 'make_report.py', '--dir', root]
        if args.force_report:
            cmd.append('--force')
        run(log, cmd)

    log.line('готово: ' + root)
    log.close()


if __name__ == '__main__':
    main()

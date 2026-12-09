#!/usr/bin/env python3
"""Отчёт по конкретному видео: params.csv, README.md, Report.md.

Все числа берутся из cad/ и cad/validate/; раздел стоимости оставлен
заполняемым вручную (данные сессии OpenCode не относятся к самому видео).
"""
import argparse
import csv
import json
import os


def load_json(path):
    with open(path) as f:
        return json.load(f)


def fmt(v, nd=3):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return '—'
    return f'{x:.{nd}f}' if __import__('math').isfinite(x) else '—'


def row(summary, key, nd=2):
    return fmt(summary.get(key), nd) if summary else '—'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True, help='папка видео')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    cfg = load_json(os.path.join(root, 'config.json'))
    cad = os.path.join(root, 'cad')
    vcad = os.path.join(cad, 'validate')
    full = load_json(os.path.join(cad, 'summary.json'))
    full_an = load_json(os.path.join(cad, 'analysis.json'))
    full_ok = load_json(os.path.join(cad, 'adequacy.json'))
    val = load_json(os.path.join(vcad, 'summary.json'))
    val_an = load_json(os.path.join(vcad, 'analysis.json'))
    val_ok = load_json(os.path.join(vcad, 'adequacy.json'))
    calib = load_json(os.path.join(cad, 'calib.json'))
    tilt_path = os.path.join(cad, 'tilt.json')
    tilt = load_json(tilt_path) if os.path.exists(tilt_path) else {}
    series = load_json(os.path.join(cad, 'series_summary.json')) if os.path.exists(
        os.path.join(cad, 'series_summary.json')) else {}
    min4_path = os.path.join(cad, 'archive', 'series_summary_min4.json')
    min4 = load_json(min4_path) if os.path.exists(min4_path) else {}
    vseries_path = os.path.join(vcad, 'series_summary.json')
    if not os.path.exists(vseries_path) and os.path.exists(
            os.path.join(cad, 'series_summary_validate.json')):
        vseries_path = os.path.join(cad, 'series_summary_validate.json')
    vseries = load_json(vseries_path) if os.path.exists(vseries_path) else {}
    ai = cfg.get('active_interval')
    ipath = (os.path.join(cad, f'interval_{int(ai[0])}_{int(ai[1])}.json')
             if ai else None)
    interval = load_json(ipath) if ipath and os.path.exists(ipath) else None
    acad = os.path.join(cad, 'active')
    active = load_json(os.path.join(acad, 'summary.json')) if os.path.exists(
        os.path.join(acad, 'summary.json')) else None
    active_ok = load_json(os.path.join(acad, 'adequacy.json')) if os.path.exists(
        os.path.join(acad, 'adequacy.json')) else None
    k = full.get('slow_motion_k', 16.0)

    # ------------------------------------------------------------- params.csv
    params = [
        ('video', cfg.get('video_path', ''), '—', 'config.json', 'исходный файл'),
        ('folder', os.path.basename(root), '—', 'basename', 'папка видео'),
        ('fps', row(full, 'fps', 3), 'кадр/с', 'calib', ''),
        ('duration', fmt(cfg.get('duration_s', calib.get('duration_s')), 2), 'с', 'видео', 'всё видео'),
        ('processed_interval', (f'{fmt(ai[0], 1)}…{fmt(ai[1], 1)}' if ai else '—'),
         'с', 'config.json', 'ректифицированный клип'),
        ('tilt_angle', fmt(tilt.get('angle_median_deg'), 3), '°', 'edge_line',
         'медиана наклона кромки'),
        ('tilt_std', fmt(tilt.get('angle_std_deg'), 3), '°', 'edge_line',
         'разброс по кадрам'),
        ('table_edge_valid', fmt(tilt.get('n_valid'), 0), 'кадров', 'edge_line',
         'валидных кадров кромки'),
        ('table_edge_interp', fmt(tilt.get('n_interp'), 0), 'кадров', 'edge_line',
         'заполнено провалов'),
        ('frames_source', fmt(cfg.get('n_frames'), 0), 'шт', 'config.json', 'исходный файл'),
        ('frames_active', row(full, 'n_frames', 0), 'шт', 'videocap', 'активный интервал'),
        ('k_slow_motion', fmt(k, 2), '×', 'movie03', 'официальное замедление'),
        ('scale', row(full, 's_px_per_mm', 3), 'px/мм', 'шарик Ø10 мм', 'видимый радиус'),
        ('ball_r', row(full, 'ball_r_px', 0), 'px', 'автокалибровка', ''),
        ('table_period', row(full, 'table_period_s', 4), 'с видео', 'config/track', 'принят по треку кромки'),
        ('table_freq_real', fmt(full.get('table_freq_hz', float('nan')) * k, 3), 'Гц', '×k', 'требование 5…15 Гц'),
        ('table_stroke', row(full, 'table_stroke_mm', 2), 'мм', 'трекинг', 'ход дна выемки'),
        ('impacts_full', row(full, 'n_impacts', 0), 'шт', 'анализ', 'весь файл'),
        ('e_median_full', row(full, 'e_median', 3), '—', 'удары', 'валидных ' + row(full, 'n_e_valid', 0)),
        ('impacts_15s', row(val, 'n_impacts', 0), 'шт', 'анализ', 'валидационное окно'),
        ('e_median_15s', row(val, 'e_median', 3), '—', 'удары', 'валидных ' + row(val, 'n_e_valid', 0)),
        ('acc_real_15s', fmt((val.get('acc_video_median_mm_s2') or float('nan')) * k * k / 1000.0, 3), 'м/с²', 'полёт', ''),
        ('k_traj_15s', row(val, 'k_trajectory', 2), '—', 'полёт', 'диагностика'),
        ('valid_frac_full', row(full, 'valid_frac', 3), '—', 'трекинг', 'доля кадров с шариком'),
        ('series_min_impacts', fmt(series.get('min_impacts'), 0), 'шт', 'config', 'порог серии'),
        ('series_full', fmt(series.get('selected_series', 0), 0), 'шт', 'movie02_exp', 'серии через 1T'),
        ('series_min4', fmt(min4.get('selected_series', 0), 0), 'шт', 'movie02_exp', 'серии при пороге 4'),
        ('near_miss_full', fmt(series.get('near_miss_series', 0), 0), 'шт', 'movie02_exp', 'фаза 20…25°'),
        ('series_15s', fmt(vseries.get('selected_series', 0), 0), 'шт', 'movie02_exp', 'валидационное окно'),
        ('validate_verdict', val_ok.get('overall', '—'), '—', 'check_adequacy',
         'окно ' + fmt(val.get('t0'), 0) + '…' + fmt(val.get('t1'), 0) + ' с'),
        ('full_verdict', full_ok.get('overall', '—'), '—', 'check_adequacy', 'полное видео'),
    ]
    if interval is not None:
        iv = interval.get('interval', [None, None])
        params += [
            ('active_interval', f'{fmt(iv[0], 1)}…{fmt(iv[1], 1)}', 'с', 'config.json', 'активная часть'),
            ('impacts_active', fmt(interval.get('n_impacts'), 0), 'шт', 'анализ', 'активная часть'),
            ('e_median_active', fmt(interval.get('e_median'), 3), '—', 'удары',
             'валидных ' + fmt(interval.get('n_e_valid'), 0)),
            ('k_traj_active', fmt(interval.get('k_traj'), 2), '—', 'полёт', 'диагностика'),
            ('acc_real_active', fmt(interval.get('acc_real_m_s2'), 2), 'м/с²', 'полёт', ''),
            ('ratio_g_active', fmt(interval.get('ratio_to_g'), 2), '—', 'полёт', '1 = g'),
            ('rms_flight_active', fmt(interval.get('flight_rms_median_mm'), 2), 'мм', 'полёт',
             'параболы свободного полёта'),
            ('table_period_active', fmt(interval.get('table_period_video_s'), 3), 'с видео',
             'фаза стола', 'по переходам'),
            ('table_freq_active', fmt(interval.get('table_freq_real_hz'), 2), 'Гц', '×k', ''),
            ('table_stroke_active', fmt(interval.get('table_stroke_median_mm'), 1), 'мм',
             'активная часть', 'медиана локальных ходов'),
        ]
    if active is not None:
        params += [
            ('sample_impacts', fmt(active.get('n_impacts'), 0), 'шт', 'образец',
             f"{fmt(active.get('t0'), 0)}…{fmt(active.get('t1'), 0)} с"),
            ('sample_e_median', fmt(active.get('e_median'), 3), '—', 'образец',
             'валидных ' + fmt(active.get('n_e_valid'), 0)),
            ('sample_k_traj', fmt(active.get('k_trajectory'), 2), '—', 'образец', ''),
            ('sample_acc_real', fmt((active.get('acc_video_median_mm_s2') or float('nan')) * k * k / 1000.0, 2),
             'м/с²', 'образец', ''),
        ]

    with open(os.path.join(root, 'params.csv'), 'w', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Параметр', 'Значение', 'Ед.', 'Источник', 'Примечание'])
        w.writerows(params)

    def _val(vv):
        if vv is None:
            return '—'
        if isinstance(vv, float) and not __import__('math').isfinite(vv):
            return '—'
        return vv

    def series_table(sr):
        rows = sr.get('series') or []
        if not rows:
            return 'Серий, удовлетворяющих критериям, нет.'
        lines = ['| Серия | Удары | Время, с | Период, с | Реально, Гц | Фаза: средняя / макс. |',
                 '|---|---:|---|---:|---:|---:|']
        for r in rows:
            lines.append(
                f"| S{r['series_id']} | #{r['impact_from']}–#{r['impact_to']} | "
                f"{fmt(r['t0_video'], 2)}…{fmt(r['t1_video'], 2)} | "
                f"{fmt(r['period_video_s'], 3)} | {fmt(r['freq_real_hz'], 2)} | "
                f"{fmt(r['phase_mean_deg'], 1)}° / {fmt(r['phase_max_dev_deg'], 1)}° |")
        return '\n'.join(lines)

    def checks_table(ok):
        lines = ['| Проверка | Статус | Значение | Критерий |', '|---|---|---|---|']
        for c in ok.get('checks', []):
            v = c.get('value')
            if isinstance(v, dict):
                v = '; '.join(f'{kk}={_val(vv)}' for kk, vv in v.items() if vv is not None)
            else:
                v = _val(v)
            lines.append(f"| {c.get('name')} | {c.get('status')} | {v} | {c.get('criterion')} |")
        lines.append(f"\n**Итог: {ok.get('overall', '—')}**")
        return '\n'.join(lines)

    # ------------------------------------------------------------- README.md
    readme = f"""# {os.path.basename(root)}

Обработка `{cfg.get('video_path', '')}` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: {fmt(cfg.get('duration_s', calib.get('duration_s')), 2)} с,
  {fmt(cfg.get('n_frames'), 0)} кадров, {fmt(cfg.get('fps'), 2)} fps, k={fmt(k, 1)}.
- Обработано кадров: {row(full, 'n_frames', 0)}.
- Обработано: {fmt(ai[0], 1) if ai else '—'}…{fmt(ai[1], 1) if ai else '—'} с
  (ректифицированный клип `cad/rectified.mp4`, генерируется `run.sh`).
- Калибровка: {fmt(calib.get('calib_t0'), 0)}…{fmt(calib.get('calib_t1'), 0)} с;
  валидация: {fmt(calib.get('validate_t0', calib.get('t0')), 0)}…{fmt(calib.get('validate_t1', calib.get('t1')), 0)} с;
  активный образец: {fmt((cfg.get('samples') or [{}])[0].get('t0'), 0)}…{fmt((cfg.get('samples') or [{}])[0].get('t1'), 0)} с.
- Наклон кромки: **{fmt(tilt.get('angle_median_deg'), 3)}°**
  (std {fmt(tilt.get('angle_std_deg'), 3)}°); валидных кадров кромки
  {fmt(tilt.get('n_valid'), 0)} / {fmt(tilt.get('n_frames'), 0)}.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh` (с ректификацией) или `./run_unrectified.sh`.

## Быстрый просмотр

- Наклон и ректификация: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [cad/edge_line.csv](./cad/edge_line.csv), [cad/tilt.json](./cad/tilt.json).
- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары и e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Скорости/ускорения/фаза: [fig/velocity.svg](./fig/velocity.svg),
  [fig/acceleration.svg](./fig/acceleration.svg), [fig/phase.svg](./fig/phase.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg)
  ({fmt(calib.get('validate_t0'), 0)}–{fmt(calib.get('validate_t1'), 0)} с, валидация)
  и [fig/adequacy_active.svg](./fig/adequacy_active.svg)
  (активный участок).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
"""
    with open(os.path.join(root, 'README.md'), 'w') as f:
        f.write(readme)

    interval_section = ''
    if interval is not None:
        interval_section = f"""| Параметр | Значение |
|---|---|
| Интервал | {fmt(interval.get('interval', [None, None])[0], 1)}…{fmt(interval.get('interval', [None, None])[1], 1)} с |
| Кадров | {row(interval, 'n_frames', 0)} |
| Покрытие шарика | {fmt(interval.get('valid_frac'), 3)} |
| Удары | {row(interval, 'n_impacts', 0)} |
| e: медиана (валидных) | {fmt(interval.get('e_median'), 3)} ({row(interval, 'n_e_valid', 0)}) |
| k_traj | {fmt(interval.get('k_traj'), 2)} |
| Ускорение полёта реально | {fmt(interval.get('acc_real_m_s2'), 2)} м/с² |
| Отношение к g | {fmt(interval.get('ratio_to_g'), 2)} |
| RMS парабол полёта | {fmt(interval.get('flight_rms_median_mm'), 2)} мм |
| Период стола | {fmt(interval.get('table_period_video_s'), 3)} с |
| Частота реально | {fmt(interval.get('table_freq_real_hz'), 2)} Гц |
| Ход стола (медиана/макс) | {fmt(interval.get('table_stroke_median_mm'), 1)} / {fmt(interval.get('table_stroke_max_mm'), 1)} мм |
"""

    active_section = ''
    if active is not None:
        active_section = f"""### Активный участок (физика)

Физические проверки дополнительно выполнены на активном 15-секундном участке
{fmt(active.get('t0'), 1)}…{fmt(active.get('t1'), 1)} с.

| Параметр | Значение |
|---|---|
| Кадров | {row(active, 'n_frames', 0)} |
| Удары | {row(active, 'n_impacts', 0)} |
| e: медиана (валидных) | {row(active, 'e_median', 3)} ({row(active, 'n_e_valid', 0)}) |
| k_traj | {row(active, 'k_trajectory', 2)} |
| Ускорение полёта реально | {fmt((active.get('acc_video_median_mm_s2') or float('nan')) * k * k / 1000.0, 3)} м/с² |
| Ход дна выемки | {row(active, 'table_stroke_mm', 2)} мм |

{checks_table(active_ok) if active_ok else ''}
"""

    # ------------------------------------------------------------- Report.md
    report_path = os.path.join(root, 'Report.md')
    if os.path.exists(report_path) and not args.force:
        print('Report.md уже есть, не перезаписываю (--force для перезаписи)')
    else:
        report = f"""# Отчёт по видео `{os.path.basename(root)}`

Дата: {__import__('datetime').date.today().isoformat()}  
Этап: `stages/movie04`  
Видео: `{cfg.get('video_path', '')}`  
Задача: [PROMPT.md](../PROMPT.md), решения: [Interview.md](./Interview.md)

## 1. Исходные данные

| Параметр | Значение |
|---|---|
| Кадров в исходнике / fps | {fmt(cfg.get('n_frames'), 0)} / {fmt(cfg.get('fps'), 2)} |
| Обработано кадров | {row(full, 'n_frames', 0)} ({fmt(ai[0], 1) if ai else '—'}…{fmt(ai[1], 1) if ai else '—'} с) |
| Длительность исходника | {fmt(cfg.get('duration_s'), 2)} с |
| Активный интервал | {fmt(ai[0], 1) if ai else '—'}…{fmt(ai[1], 1) if ai else '—'} с |
| Окно калибровки | {fmt(calib.get('calib_t0'), 2)}…{fmt(calib.get('calib_t1'), 2)} с |
| Окно трекинга | {fmt(calib.get('t0'), 2)}…{fmt(calib.get('t1'), 2)} с |
| Принятое замедление | k = {fmt(k, 1)} |

## 2. Метод

1. Автокалибровка сцены по окну {fmt(calib.get('calib_t0'), 0)}…{fmt(calib.get('calib_t1'), 0)} с:
   кромка стола, период, коридор шарика, масштаб по чёрному шарику Ø10 мм.
2. Валидация трекинга и проверок адекватности на окне
   {fmt(calib.get('validate_t0', calib.get('t0')), 0)}…{fmt(calib.get('validate_t1', calib.get('t1')), 0)} с
   (методы movie02/movie03) до полного прогона.
3. Полный прогон: трек кромки и центра шарика, измерения, удары с субкадровым
   временем, скорости/ускорения, фаза.
4. Серии ударов через один период стола — метод movie02_exp.

### Наклон и ректификация

Кромка стола ведётся **одной линией** по нескольким узким x-полосам
([pipeline/edge_line.py](./pipeline/edge_line.py)); наклон оценивается по медианам
левой и правой групп полос.  Клип повёрнут вокруг точки кромки, поэтому
кромка стала горизонтальной, а её высота сохранена.

| Параметр | Значение |
|---|---|
| Наклон кромки (медиана) | {fmt(tilt.get('angle_median_deg'), 3)}° |
| Разброс / MAD | {fmt(tilt.get('angle_std_deg'), 3)}° / {fmt(tilt.get('angle_mad_deg'), 3)}° |
| Валидных кадров кромки | {fmt(tilt.get('n_valid'), 0)} / {fmt(tilt.get('n_frames'), 0)} |
| Заполнено провалов | {fmt(tilt.get('n_interp'), 0)} |
| Диапазон y кромки | {fmt(tilt.get('edge_y_min'), 1)}…{fmt(tilt.get('edge_y_max'), 1)} px |

Артефакты: [cad/edge_line.csv](./cad/edge_line.csv), [cad/tilt.json](./cad/tilt.json),
[fig/tilt_track.svg](./fig/tilt_track.svg),
[pic/tilt_full_compare.png](./pic/tilt_full_compare.png).
Базовая (неректифицированная) калибровка: [`cad/archive/unrectified/`](./cad/archive/unrectified/).

### Замедление и период

Период стола принят **{fmt(calib.get('table_period_s'), 3)} с**;
`k = {fmt(k, 1)}`, `k_traj = {fmt(full.get('k_trajectory'), 2)}`,
частота реально {fmt((calib.get('table_freq_hz') or float('nan')) * k, 2)} Гц.
`k_traj` — диагностика свободного полёта; при заметном расхождении с `k`
проверяются масштаб и трек.

## 3. Валидационный прогон ({fmt(calib.get('validate_t0', 0), 0)}…{fmt(calib.get('validate_t1', 0), 0)} с)

| Параметр | Значение |
|---|---|
| Кадров | {row(val, 'n_frames', 0)} |
| Масштаб / радиус | {row(val, 's_px_per_mm', 3)} px/мм / {row(val, 'ball_r_px', 0)} px |
| Период стола | {row(val, 'table_period_s', 4)} с |
| Частота реально | {fmt((val.get('table_freq_hz') or float('nan')) * k, 3)} Гц |
| Ход дна выемки | {row(val, 'table_stroke_mm', 2)} мм |
| Шарик подтверждён | {row(val, 'valid_frac', 3)} кадров |
| Удары | {row(val, 'n_impacts', 0)} |
| e: медиана (валидных) | {row(val, 'e_median', 3)} ({row(val, 'n_e_valid', 0)}) |
| k_traj | {row(val, 'k_trajectory', 2)} |
| Ускорение полёта реально | {fmt((val.get('acc_video_median_mm_s2') or float('nan')) * k * k / 1000.0, 3)} м/с² |
| Серии 1T / near-miss | {fmt(vseries.get('selected_series', 0), 0)} / {fmt(vseries.get('near_miss_series', 0), 0)} |

### Проверки адекватности

{checks_table(val_ok)}

{active_section}

### Активная часть эксперимента (после подготовки)

{interval_section}

## 4. Полный прогон

Активная часть — {fmt(ai[0], 1) if ai else '—'}…{fmt(ai[1], 1) if ai else '—'} с.
Валидационное окно — {fmt(calib.get('validate_t0'), 0)}…{fmt(calib.get('validate_t1'), 0)} с; ключевые числа
эксперимента — в разделе активной части выше.

| Параметр | Значение |
|---|---|
| Кадров | {row(full, 'n_frames', 0)} |
| Масштаб / радиус | {row(full, 's_px_per_mm', 3)} px/мм / {row(full, 'ball_r_px', 0)} px |
| Период стола | {row(full, 'table_period_s', 4)} с |
| Частота реально | {fmt((full.get('table_freq_hz') or float('nan')) * k, 3)} Гц |
| Ход дна выемки | {row(full, 'table_stroke_mm', 2)} мм |
| Шарик подтверждён | {row(full, 'valid_frac', 3)} ({row(full, 'n_valid_ball', 0)} кадров,
  absent {row(full, 'n_absent', 0)}, interp {row(full, 'n_interp', 0)}) |
| Первый/последний кадр шарика | {row(full, 'first_valid_s', 2)}…{row(full, 'last_valid_s', 2)} с |
| Удары | {row(full, 'n_impacts', 0)} |
| e: медиана (валидных) | {row(full, 'e_median', 3)} ({row(full, 'n_e_valid', 0)}) |
| k_traj | {row(full, 'k_trajectory', 2)} |
| Ускорение полёта реально | {fmt((full.get('acc_video_median_mm_s2') or float('nan')) * k * k / 1000.0, 3)} м/с² |
| Scan max/p95 | {row(full_an, 'max_jump_px', 1)} / {row(full_an, 'jump_p95_px', 1)} px |

Ход стола «по полному файлу» — глобальный max−min; он включает дрейф камеры
и подготовку. Локальный ход — в разделе активной части.

### Информационные проверки полного видео

{checks_table(full_ok)}

Если полный вердикт ниже вердикта активного участка, это относится к
подготовке сцены/ручным перестановкам в начале или конце файла; адекватность
эксперимента оценивается по `cad/active/` и активному интервалу.

### Серии через 1T (полное видео)

Порог: ≥{fmt(series.get('min_impacts'), 0)} ударов, `dt/T_local`
±{fmt(series.get('period_tol', 0.10) * 100, 0)} %, фаза
±{fmt(series.get('phase_tol', 20.0), 0)}° (near-miss до
{fmt(series.get('near_phase_max', 25.0), 0)}°).

- Серий: **{fmt(series.get('selected_series', 0), 0)}**, near-miss:
  {fmt(series.get('near_miss_series', 0), 0)}.
- Интервалов в допуске ±{fmt(series.get('period_tol', 0.10) * 100, 0)} %:
  {fmt(series.get('period_valid_intervals', 0), 0)} из {fmt(series.get('interval_count', 0), 0)};
  непрерывных 1T-цепочек: {fmt(series.get('period_runs', 0), 0)}.

{series_table(series)}

При пороге ≥4 ударов найдено серий: **{fmt(min4.get('selected_series'), 0)}**;
результат сохранён в
[`cad/archive/series_summary_min4.json`](./cad/archive/series_summary_min4.json).

## 5. Файлы

- Измерения: [cad/measurements.csv](./cad/measurements.csv),
  удары: [cad/impacts.csv](./cad/impacts.csv),
  e: [cad/e_vs_impact.csv](./cad/e_vs_impact.csv),
  сводка: [cad/summary.json](./cad/summary.json),
  анализ: [cad/analysis.json](./cad/analysis.json),
  проверки: [cad/adequacy.json](./cad/adequacy.json).
- Валидация 15 с: [cad/validate/](./cad/validate/).
- Графики: [fig/](./fig/), кадры: [pic/](./pic/).
- Серии: [cad/series.csv](./cad/series.csv),
  [cad/series_impacts.csv](./cad/series_impacts.csv).

## 6. Ограничения

- Абсолютный масштаб мм — по видимому диаметру шарика; при перекрытии кромкой
  он может быть занижен. Самосогласованность с g проверена в
  [cad/validate/adequacy.json](./cad/validate/adequacy.json).
- `absent` — шарика нет в кадре; такие кадры не попадают в таблицу и на графики.
- `interp` — короткие провалы, заполненные по соседним видимым кадрам.
- k={fmt(k, 1)} принято для этого видео по свободному полёту; `k_traj` — диагностика.
- Серии 1T зависят от допусков ±{fmt(series.get('period_tol', 0.10) * 100, 0)} %
  и ±{fmt(series.get('phase_tol', 20.0), 0)}°.

## 7. Стоимость генерации

Раздел заполняется в конце работ по этапу — см. [../Report.md](../Report.md).
"""
        with open(report_path, 'w') as f:
            f.write(report)

    print('записано', os.path.join(root, 'params.csv'))
    print('записано', os.path.join(root, 'README.md'))
    print('записано', report_path)


if __name__ == '__main__':
    main()

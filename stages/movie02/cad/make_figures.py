"""Графики SVG и диагностические изображения этапа movie02."""
import csv, json, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.dirname(HERE)
FIG = os.path.join(STAGE, 'fig')
PIC = os.path.join(STAGE, 'pic')
DIAG = os.path.join(PIC, 'diag')
IMP = os.path.join(PIC, 'impacts')
OV = os.path.join(PIC, 'overview')
for p in (FIG, DIAG, IMP, OV):
    os.makedirs(p, exist_ok=True)

CAL = json.load(open(os.path.join(HERE, 'calib.json')))
rows = list(csv.DictReader(open(os.path.join(HERE, 'measurements.csv'))))
frames = [r for r in rows if r['row_type'] == 'frame']
impacts = list(csv.DictReader(open(os.path.join(HERE, 'impacts.csv'))))

t = np.array([float(r['t_real']) for r in frames])
tv = np.array([float(r['t_video']) for r in frames])
zt = np.array([float(r['z_table_mm']) for r in frames])
zb = np.array([float(r['z_ball_bottom_mm']) if r['z_ball_bottom_mm'] else np.nan for r in frames])
gap = np.array([float(r['gap_mm']) if r['gap_mm'] else np.nan for r in frames])
vt = np.array([float(r['v_table_real_mm_s']) if r['v_table_real_mm_s'] else np.nan for r in frames])
vb = np.array([float(r['v_ball_real_mm_s']) if r['v_ball_real_mm_s'] else np.nan for r in frames])
at = np.array([float(r['a_table_real_mm_s2']) if r['a_table_real_mm_s2'] else np.nan for r in frames]) / 1000.0
ab = np.array([float(r['a_ball_real_mm_s2']) if r['a_ball_real_mm_s2'] else np.nan for r in frames]) / 1000.0
ph = np.array([float(r['phase_cycles']) for r in frames])
fr = np.array([float(r['f_inst_real_hz']) for r in frames])
fv_inst = np.array([float(r['f_inst_video_hz']) for r in frames])
ti = np.array([float(r['t_real']) for r in impacts])
zi = np.array([float(r['z_table']) for r in impacts])

TITLE = 'movie02: результаты измерений вибростола'


def fmt(v, n=1):
    return f'{v:.{n}f}'


def axis_stub(x0, y0, x1, y1, xmin, xmax, ymin, ymax, title, xlab, ylab,
              xticks=None, yticks=None, xfmt='{:.1f}', yfmt='{:.0f}'):
    """Возвращает (svg, X, Y)."""
    out = []
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
    Y = lambda v: y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)
    out.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#fff" stroke="#333"/>')
    if xticks is None:
        xticks = np.linspace(xmin, xmax, 9)
    if yticks is None:
        yticks = np.linspace(ymin, ymax, 7)
    for v in xticks:
        x = X(v)
        out.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="#e8e8e8"/>')
        out.append(f'<text x="{x:.1f}" y="{y1+16}" font-size="11" text-anchor="middle">{xfmt.format(v)}</text>')
    for v in yticks:
        y = Y(v)
        out.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="#e8e8e8"/>')
        out.append(f'<text x="{x0-6}" y="{y+4:.1f}" font-size="11" text-anchor="end">{yfmt.format(v)}</text>')
    out.append(f'<text x="{(x0+x1)/2:.1f}" y="{y1+34}" font-size="12" text-anchor="middle">{xlab}</text>')
    out.append(f'<text x="{x0-45}" y="{(y0+y1)/2:.1f}" font-size="12" text-anchor="middle" transform="rotate(-90 {x0-45} {(y0+y1)/2:.1f})">{ylab}</text>')
    out.append(f'<text x="{x0}" y="{y0-8}" font-size="13" font-weight="bold">{title}</text>')
    return '\n'.join(out), X, Y


def polyline(x, y, X, Y, color, width=1.4, clip=None):
    pts = []
    for i in range(len(x)):
        if not np.isfinite(y[i]):
            continue
        if clip is not None and not (clip[0] <= x[i] <= clip[1]):
            continue
        pts.append(f'{X(x[i]):.2f},{Y(y[i]):.2f}')
    if not pts:
        return ''
    return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def impact_ticks(xlim, X, Y0, Y1, color='#d62728', labels=False, alpha=0.65, width=1.0):
    out = []
    for k, (a, b) in enumerate(zip(ti, zi)):
        if xlim[0] <= a <= xlim[1]:
            out.append(f'<line x1="{X(a):.1f}" y1="{Y0}" x2="{X(a):.1f}" y2="{Y1}" stroke="{color}" stroke-width="{width}" opacity="{alpha}"/>')
            if labels:
                out.append(f'<text x="{X(a):.1f}" y="{Y0-3}" font-size="9" text-anchor="middle" fill="{color}">{k+1}</text>')
    return '\n'.join(out)


def impact_dots(xlim, X, Y, values, color='#d62728', r=1.8):
    out = []
    for a, b in zip(ti, values):
        if xlim[0] <= a <= xlim[1] and np.isfinite(b):
            out.append(f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="{r}" fill="{color}"/>')
    return '\n'.join(out)


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<style>text{font-family:"DejaVu Sans",Arial,sans-serif;fill:#222} .bg{fill:#fff}</style>',
            f'<rect width="100%" height="100%" class="bg"/>']


def save(name, out):
    with open(os.path.join(FIG, name), 'w') as f:
        f.write('\n'.join(out))


def fig_coordinates():
    W, H = 1500, 720
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE}</text>')
    out.append(f'<text x="40" y="48" font-size="12">ось Z — вдоль движения стола; ноль — среднее дно выемки; время реальное (замедление {CAL["slow_motion"]:.2f}×)</text>')
    s, X, Y = axis_stub(100, 90, 1460, 400, 0, 12, -20, 40,
                        'Координаты нижней точки шарика и дна выемки',
                        't, с (реальное)', 'Z, мм')
    out.append(s)
    out.append(polyline(t, zt, X, Y, '#2ca02c', 1.3))
    out.append(polyline(t, zb, X, Y, '#1f77b4', 1.1))
    out.append(impact_dots((0, 12), X, Y, zi))
    out.append('<line x1="1180" y1="80" x2="1220" y2="80" stroke="#2ca02c" stroke-width="2"/><text x="1226" y="84" font-size="12">стол (дно выемки)</text>')
    out.append('<line x1="1180" y1="64" x2="1220" y2="64" stroke="#1f77b4" stroke-width="2"/><text x="1226" y="68" font-size="12">шарик (низ)</text>')
    out.append('<line x1="1180" y1="96" x2="1220" y2="96" stroke="#d62728" stroke-width="2"/><text x="1226" y="100" font-size="12">удары</text>')
    s2, X2, Y2 = axis_stub(100, 470, 1460, 660, 0, 12, -5, 50,
                           'Зазор шарик — дно выемки', 't, с (реальное)', 'gap, мм')
    out.append(s2)
    out.append(polyline(t, gap, X2, Y2, '#8c564b', 1.1))
    out.append(impact_dots((0, 12), X2, Y2, np.zeros(len(ti))))
    out.append('</svg>')
    save('coordinates.svg', out)


def fig_zoom():
    x0, x1 = 0.0, 1.25
    W, H = 1500, 720
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — увеличение 0…1,25 с</text>')
    out.append('<text x="40" y="48" font-size="12">видео 0…18,2 с; красные штрихи — вставленные между кадрами моменты ударов</text>')
    m = (t >= x0) & (t <= x1)
    s, X, Y = axis_stub(100, 90, 1460, 400, x0, x1, -20, 40,
                        'Координаты', 't, с (реальное)', 'Z, мм',
                        xticks=np.arange(x0, x1 + 1e-9, 0.25), yticks=np.arange(-20, 41, 10))
    out.append(s)
    out.append(polyline(t[m], zt[m], X, Y, '#2ca02c', 1.8))
    out.append(polyline(t[m], zb[m], X, Y, '#1f77b4', 1.5))
    out.append(impact_ticks((x0, x1), X, Y(-20), Y(40), labels=True))
    out.append('<line x1="1150" y1="80" x2="1190" y2="80" stroke="#2ca02c" stroke-width="2"/><text x="1196" y="84" font-size="12">стол</text>')
    out.append('<line x1="1150" y1="64" x2="1190" y2="64" stroke="#1f77b4" stroke-width="2"/><text x="1196" y="68" font-size="12">шарик</text>')
    out.append('<line x1="1150" y1="96" x2="1190" y2="96" stroke="#d62728" stroke-width="2"/><text x="1196" y="100" font-size="12">удар</text>')
    s2, X2, Y2 = axis_stub(100, 470, 1460, 660, x0, x1, -5, 50,
                           'Зазор', 't, с (реальное)', 'gap, мм',
                           xticks=np.arange(x0, x1 + 1e-9, 0.25), yticks=np.arange(-5, 51, 5))
    out.append(s2)
    out.append(polyline(t[m], gap[m], X2, Y2, '#8c564b', 1.6))
    out.append(impact_ticks((x0, x1), X2, Y2(-5), Y2(50), labels=True))
    out.append('</svg>')
    save('coordinates_zoom.svg', out)


def fig_velocity():
    W, H = 1500, 760
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — скорости</text>')
    out.append('<text x="40" y="48" font-size="12">проекция на ось Z, реальное время; красные штрихи — удары</text>')
    s, X, Y = axis_stub(100, 90, 1460, 660, 0, 12, -1500, 1500,
                        'Мгновенные скорости (реальное время)', 't, с', 'v, мм/с')
    out.append(s)
    out.append(polyline(t, vt, X, Y, '#2ca02c', 1.0))
    out.append(polyline(t, vb, X, Y, '#1f77b4', 0.9))
    out.append(impact_ticks((0, 12), X, Y(-1500), Y(1500), alpha=0.22, width=0.7))
    out.append('<line x1="1150" y1="80" x2="1190" y2="80" stroke="#2ca02c" stroke-width="2"/><text x="1196" y="84" font-size="12">стол</text>')
    out.append('<line x1="1150" y1="64" x2="1190" y2="64" stroke="#1f77b4" stroke-width="2"/><text x="1196" y="68" font-size="12">шарик</text>')
    out.append('<text x="1150" y="120" font-size="11">значения за пределами графика обрезаны</text>')
    out.append('</svg>')
    save('velocity.svg', out)


def fig_acceleration():
    W, H = 1500, 820
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — ускорения</text>')
    out.append('<text x="40" y="48" font-size="12">реальное время; ускорение шарика вблизи удара не показано (импульс короче кадра)</text>')
    s, X, Y = axis_stub(100, 90, 1460, 390, 0, 12, -50, 50,
                        'Ускорение стола', 't, с', 'a, м/с²')
    out.append(s)
    out.append(polyline(t, at, X, Y, '#2ca02c', 0.9))
    out.append(impact_ticks((0, 12), X, Y(-50), Y(50), alpha=0.22, width=0.7))
    s2, X2, Y2 = axis_stub(100, 460, 1460, 760, 0, 12, -25, 25,
                           'Ускорение шарика (свободный полёт)', 't, с', 'a, м/с²')
    out.append(s2)
    out.append(polyline(t, ab, X2, Y2, '#1f77b4', 1.1))
    out.append(impact_ticks((0, 12), X2, Y2(-25), Y2(25), alpha=0.22, width=0.7))
    out.append('<line x1="1150" y1="80" x2="1190" y2="80" stroke="#2ca02c" stroke-width="2"/><text x="1196" y="84" font-size="12">стол</text>')
    out.append('<line x1="1150" y1="450" x2="1190" y2="450" stroke="#1f77b4" stroke-width="2"/><text x="1196" y="454" font-size="12">шарик</text>')
    out.append('</svg>')
    save('acceleration.svg', out)


def fig_phase():
    W, H = 1500, 760
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — фаза стола</text>')
    out.append('<text x="40" y="48" font-size="12">фаза в циклах (ноль — первый переход снизу вверх); нижний график — мгновенная частота</text>')
    s, X, Y = axis_stub(100, 90, 1460, 430, 0, 12, 0, 105,
                        'Развёрнутая фаза', 't, с', 'циклы')
    out.append(s)
    out.append(polyline(t, ph, X, Y, '#9467bd', 1.6))
    s2, X2, Y2 = axis_stub(100, 500, 1460, 700, 0, 12, 0, 12,
                           'Мгновенная частота', 't, с', 'f, Гц')
    out.append(s2)
    out.append(polyline(t, fr, X2, Y2, '#e377c2', 1.4))
    out.append('</svg>')
    save('phase.svg', out)


def fig_velocity_zoom():
    x0, x1 = 0.0, 1.25
    m = (t >= x0) & (t <= x1)
    W, H = 1500, 620
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — скорости, увеличение</text>')
    out.append('<text x="40" y="48" font-size="12">0…1,25 с реального времени; видео 0…18,2 с</text>')
    s, X, Y = axis_stub(100, 90, 1460, 550, x0, x1, -1500, 1500,
                        'Мгновенные скорости', 't, с (реальное)', 'v, мм/с',
                        xticks=np.arange(x0, x1 + 1e-9, 0.25), yticks=np.arange(-1500, 1501, 300))
    out.append(s)
    out.append(polyline(t[m], vt[m], X, Y, '#2ca02c', 1.8))
    out.append(polyline(t[m], vb[m], X, Y, '#1f77b4', 1.5))
    out.append(impact_ticks((x0, x1), X, Y(-1500), Y(1500), labels=True))
    out.append('<line x1="1150" y1="80" x2="1190" y2="80" stroke="#2ca02c" stroke-width="2"/><text x="1196" y="84" font-size="12">стол</text>')
    out.append('<line x1="1150" y1="64" x2="1190" y2="64" stroke="#1f77b4" stroke-width="2"/><text x="1196" y="68" font-size="12">шарик</text>')
    out.append('</svg>')
    save('velocity_zoom.svg', out)


def fig_acceleration_zoom():
    x0, x1 = 0.0, 1.25
    m = (t >= x0) & (t <= x1)
    W, H = 1500, 760
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — ускорения, увеличение</text>')
    out.append('<text x="40" y="48" font-size="12">0…1,25 с реального времени; ударные импульсы не показаны</text>')
    s, X, Y = axis_stub(100, 90, 1460, 390, x0, x1, -50, 50,
                        'Ускорение стола', 't, с (реальное)', 'a, м/с²',
                        xticks=np.arange(x0, x1 + 1e-9, 0.25), yticks=np.arange(-50, 51, 10))
    out.append(s)
    out.append(polyline(t[m], at[m], X, Y, '#2ca02c', 1.6))
    out.append(impact_ticks((x0, x1), X, Y(-50), Y(50), labels=True))
    s2, X2, Y2 = axis_stub(100, 460, 1460, 700, x0, x1, -25, 5,
                           'Ускорение шарика (свободный полёт)', 't, с (реальное)', 'a, м/с²',
                           xticks=np.arange(x0, x1 + 1e-9, 0.25), yticks=np.arange(-25, 6, 5))
    out.append(s2)
    out.append(polyline(t[m], ab[m], X2, Y2, '#1f77b4', 1.8))
    out.append(impact_ticks((x0, x1), X2, Y2(-25), Y2(5), labels=True))
    out.append('</svg>')
    save('acceleration_zoom.svg', out)


def fig_impact_stats():
    ids = np.arange(1, len(impacts) + 1)
    t_imp = np.array([float(r['t_real']) for r in impacts])
    dt = np.diff(t_imp)
    e = np.array([float(r['e']) if r['e'] not in ('', 'nan') else np.nan for r in impacts])
    W, H = 1500, 620
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">{TITLE} — статистика ударов</text>')
    out.append(f'<text x="40" y="48" font-size="12">всего {len(impacts)}; валидных оценок e: {np.sum(np.isfinite(e))}</text>')
    s, X, Y = axis_stub(100, 90, 1460, 330, 0, len(impacts), 0, 0.4,
                        'Интервал между ударами', 'номер удара', 'Δt, с (реальное)',
                        xticks=np.arange(0, len(impacts) + 1, 10), yticks=np.arange(0, 0.41, 0.05), xfmt='{:.0f}', yfmt='{:.2f}')
    out.append(s)
    for k in range(1, len(impacts)):
        out.append(f'<circle cx="{X(k):.1f}" cy="{Y(dt[k-1]):.1f}" r="2.2" fill="#1f77b4"/>')
    s2, X2, Y2 = axis_stub(100, 400, 1460, 590, 0, len(impacts), -0.2, 1.4,
                           'Коэффициент восстановления', 'номер удара', 'e',
                           xticks=np.arange(0, len(impacts) + 1, 10), yticks=np.arange(-0.2, 1.5, 0.2), xfmt='{:.0f}', yfmt='{:.1f}')
    out.append(s2)
    for k, v in enumerate(e):
        if np.isfinite(v):
            out.append(f'<circle cx="{X2(k+1):.1f}" cy="{Y2(v):.1f}" r="2.2" fill="#d62728"/>')
    if np.isfinite(e).any():
        med = np.nanmedian(e)
        out.append(f'<line x1="{X2(0)}" y1="{Y2(med):.1f}" x2="{X2(len(impacts))}" y2="{Y2(med):.1f}" stroke="#333" stroke-dasharray="4 3"/>')
        out.append(f'<text x="{X2(0)+6}" y="{Y2(med)-6:.1f}" font-size="11">медиана e = {med:.3f}</text>')
    out.append('</svg>')
    save('impact_stats.svg', out)


def fig_impact_zoom():
    # выбрать чистый удар
    cand = [r for r in impacts if r['note'] == 'crossing' and r['e'] not in ('', 'nan')
            and 20 < float(r['t_video']) < 130 and float(r['gap_peak']) < 0.6]
    im = cand[len(cand) // 2] if cand else impacts[len(impacts) // 2]
    tc = float(im['t_real'])
    x0, x1 = tc - 0.12, tc + 0.12
    m = (t >= x0) & (t <= x1)
    W, H = 1500, 720
    out = head(W, H)
    out.append(f'<text x="40" y="28" font-size="18" font-weight="bold">Удар №{im["id"]}: вставленная подкадровая точка</text>')
    out.append(f'<text x="40" y="48" font-size="12">t = {float(im["t_video"]):.4f} с видео ({tc:.4f} с реального); кадры — синие точки, удар — красный ромб</text>')
    s, X, Y = axis_stub(100, 90, 1460, 390, x0, x1, -5, 40,
                        'Координаты вблизи удара', 't, с (реальное)', 'Z, мм',
                        xticks=np.linspace(x0, x1, 7), yticks=np.arange(-5, 41, 5), xfmt='{:.3f}')
    out.append(s)
    out.append(polyline(t[m], zt[m], X, Y, '#2ca02c', 1.8))
    out.append(polyline(t[m], zb[m], X, Y, '#1f77b4', 1.5))
    # кадровые точки
    for xx, yy in zip(t[m], zb[m]):
        if np.isfinite(yy):
            out.append(f'<circle cx="{X(xx):.1f}" cy="{Y(yy):.1f}" r="2.5" fill="#1f77b4"/>')
    out.append(f'<line x1="{X(tc):.1f}" y1="{Y(-5)}" x2="{X(tc):.1f}" y2="{Y(40)}" stroke="#d62728" stroke-width="1" stroke-dasharray="4 3"/>')
    out.append(f'<polygon points="{X(tc):.1f},{Y(float(im["z_table"]))-6} {X(tc)+6:.1f},{Y(float(im["z_table"]))} {X(tc):.1f},{Y(float(im["z_table"]))+6} {X(tc)-6:.1f},{Y(float(im["z_table"]))}" fill="#d62728"/>')
    s2, X2, Y2 = axis_stub(100, 460, 1460, 660, x0, x1, -3, 12,
                           'Зазор', 't, с (реальное)', 'gap, мм',
                           xticks=np.linspace(x0, x1, 7), yticks=np.arange(-3, 13, 3), xfmt='{:.3f}')
    out.append(s2)
    out.append(polyline(t[m], gap[m], X2, Y2, '#8c564b', 1.8))
    for xx, yy in zip(t[m], gap[m]):
        if np.isfinite(yy):
            out.append(f'<circle cx="{X2(xx):.1f}" cy="{Y2(yy):.1f}" r="2.5" fill="#8c564b"/>')
    out.append(f'<line x1="{X2(tc):.1f}" y1="{Y2(-3)}" x2="{X2(tc):.1f}" y2="{Y2(12)}" stroke="#d62728" stroke-width="1" stroke-dasharray="4 3"/>')
    out.append(f'<circle cx="{X2(tc):.1f}" cy="{Y2(0):.1f}" r="5" fill="#d62728"/>')
    out.append('</svg>')
    save('impact_zoom.svg', out)


def fig_method():
    W, H = 1000, 620
    out = head(W, H)
    out.append('<text x="30" y="30" font-size="18" font-weight="bold">Схема координат и перспективы</text>')
    out.append('<text x="30" y="52" font-size="12">камера смотрит низко спереди: передняя кромка стола ближе к объективу, выемка — дальше</text>')
    # simple side view
    out.append('<rect x="120" y="420" width="620" height="26" fill="#333"/>')
    out.append('<text x="590" y="410" font-size="12">передняя кромка (Y_front)</text>')
    out.append('<path d="M300 420 Q380 360 460 420" fill="none" stroke="#2ca02c" stroke-width="2"/>')
    out.append('<text x="230" y="395" font-size="12">дно выемки (Y_rec)</text>')
    out.append('<circle cx="380" cy="330" r="22" fill="#222"/>')
    out.append('<text x="410" y="330" font-size="12">шарик Ø10</text>')
    out.append('<line x1="60" y1="250" x2="60" y2="470" stroke="#d62728" stroke-width="2" marker-end="url(#a)"/>')
    out.append('<defs><marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#d62728"/></marker></defs>')
    out.append('<text x="30" y="270" font-size="12" fill="#d62728">Z</text>')
    out.append('<text x="30" y="290" font-size="12" fill="#d62728">0 — среднее</text>')
    out.append('<text x="30" y="308" font-size="12" fill="#d62728">положение дна</text>')
    out.append('<line x1="120" y1="540" x2="740" y2="540" stroke="#333"/>')
    out.append('<text x="360" y="560" font-size="12">движение стола вдоль Z</text>')
    out.append('<text x="120" y="590" font-size="12">Y_rec = r·Y_front + b; r — коэффициент перспективы (по контактам шарика)</text>')
    out.append('</svg>')
    save('method.svg', out)


def load_frame(fr):
    cap = cv2.VideoCapture(os.path.join(os.path.dirname(STAGE), 'movie01', 'movie01.mp4'))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(fr) - 1)
    ok, im = cap.read(); cap.release()
    return im if ok else None


def diagnostics():
    # наложения трека
    picks = []
    def add_pick(tv_target, label):
        i = int(np.argmin(np.abs(tv - tv_target)))
        picks.append((i, label))
    add_pick(0.0, 'start')
    for im in impacts[:1] + impacts[len(impacts)//2:len(impacts)//2+1] + impacts[-1:]:
        add_pick(float(im['t_video']), 'impact')
    add_pick(100.0, 'mid')
    add_pick(160.0, 'end')
    for i, label in picks:
        r = frames[i]
        fr_idx = i + 1
        im = load_frame(fr_idx)
        if im is None:
            continue
        yt = float(r['table_top_px']); yr = float(r['table_recess_px'])
        yb = float(r['ball_center_px']) if r['ball_center_px'] else None
        c = im.copy()
        cv2.line(c, (60, int(round(yt))), (660, int(round(yt))), (0, 165, 255), 1)
        cv2.line(c, (60, int(round(yr))), (660, int(round(yr))), (0, 200, 0), 1)
        if yb is not None:
            cv2.circle(c, (368, int(round(yb))), 20, (255, 0, 0), 2)
            cv2.drawMarker(c, (368, int(round(yb))), (0, 0, 255), cv2.MARKER_CROSS, 12, 1)
        txt = f"f{fr}  t={float(r['t_video']):.2f}s  table={float(r['z_table_mm']):+.1f}mm"
        if r['z_ball_bottom_mm']:
            txt += f"  ball={float(r['z_ball_bottom_mm']):+.1f}mm  gap={float(r['gap_mm']):.1f}mm"
        cv2.putText(c, txt, (20, 740), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 2)
        cv2.putText(c, label, (20, 770), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2)
        cv2.imwrite(os.path.join(DIAG, f'track_{label}_{fr_idx:05d}.png'), c)
    # контактный лист с подписями (каждые 5 с)
    thumbs = sorted([x for x in os.listdir(OV) if x.startswith('thumb_') and x.endswith('.jpg')])
    sel = thumbs[::5]
    cols, rowsn = 6, 6
    tw, th = 180, 320
    canvas = Image.new('RGB', (cols * tw, rowsn * (th + 18)), 'white')
    dr = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except Exception:
        font = ImageFont.load_default()
    for k, fn in enumerate(sel[:cols * rowsn]):
        src = Image.open(os.path.join(OV, fn)).convert('RGB').resize((tw, th))
        x = (k % cols) * tw; y = (k // cols) * (th + 18)
        canvas.paste(src, (x, y))
        sec = int(fn.split('_')[-1].split('.')[0]) - 1
        dr.text((x + 4, y + th + 2), f'{sec} s', fill=(0, 0, 0), font=font)
    canvas.save(os.path.join(OV, 'contact_labeled.png'))
    # зум удара: несколько кадров вокруг
    for im in (impacts[0], impacts[len(impacts)//2], impacts[-1]):
        tc = float(im['t_video']); k0 = int(round(tc * 30))
        strips = []
        for dk in (-3, -2, -1, 0, 1, 2, 3):
            fidx = max(1, min(5191, k0 + dk))
            imf = load_frame(fidx)
            if imf is None: continue
            crop = imf[380:680, 280:460].copy()
            crop = cv2.resize(crop, (360, 600))
            cv2.putText(crop, f'{fidx}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2)
            strips.append(crop)
        if strips:
            cv2.imwrite(os.path.join(IMP, f'impact_{int(im["id"]):03d}_strip.png'), cv2.hconcat(strips))
    # таблица параметров
    with open(os.path.join(STAGE, 'params.csv'), 'w') as f:
        f.write('Параметр;Значение;Ед.;Источник;Примечание\n')
        items = [
            ('fps', '30', 'кадр/с', 'ffprobe', 'нативное видео'),
            ('frames', str(CAL['n_frames']), 'шт', 'ffprobe', 'всё видео'),
            ('duration', '173.03', 'с', 'ffprobe', 'видео'),
            ('s_movie', f"{CAL['s_px_per_mm']:.2f}", 'px/мм', 'movie01: шарик Ø10 = 40 px', 'унаследовано'),
            ('ball_d', '10', 'мм', 'пользователь', 'резиновый шарик'),
            ('ball_visible_px', '50…52', 'px', 'внешний контур на видео', 'с бликами/смазом; альтернатива s≈5 px/мм'),
            ('ball_r_px', f"{CAL['ball_r_px']:.1f}", 'px', '5 мм × s', 'радиус в расчёте'),
            ('s_alt', '5.0', 'px/мм', 'если Ø10 = 50 px', 'мм-значения ×0,8'),
            ('persp_r', f"{CAL['fit_r']:.4f}", '—', 'контакты шарика', 'Y_rec=r·Y_front+b'),
            ('persp_b', f"{CAL['fit_b']:.2f}", 'px', 'контакты шарика', ''),
            ('persp_rms', f"{CAL['fit_rms_px']:.2f}", 'px', 'контакты', 'остаток'),
            ('zero_y', f"{CAL['y_zero_px']:.2f}", 'px', 'среднее по 0…160,6 с', 'дно выемки'),
            ('table_stroke_front', f"{CAL['table_stroke_front_px']:.1f}", 'px', 'передняя кромка', ''),
            ('table_stroke_recess', f"{CAL['table_stroke_recess_px']:.1f}", 'px', 'перспективная реконструкция', ''),
            ('table_stroke_mm', f"{CAL['table_stroke_mm']:.2f}", 'мм', 's=4 px/мм', 'ход дна выемки'),
            ('slow_motion', f"{CAL['slow_motion']:.2f}", '×', 'свободный полёт шарика', 'g=9,81 м/с²'),
            ('impacts', str(CAL['n_impacts']), 'шт', 'анализ траектории', 'порог gap<1,5 мм'),
            ('valid_ball', str(CAL['n_valid_ball']), 'кадр', 'трекинг', ''),
            ('interp_ball', str(CAL['n_interp']), 'кадр', 'линейная интерполяция', 'включая заморозки'),
            ('duplicate_frames', str(CAL.get('duplicate_frames', '')), 'кадр', 'повтор кадров', 'замирания видео'),
            ('e_median', f"{np.nanmedian([float(r['e']) for r in impacts if r['e'] not in ('', 'nan')]):.3f}", '—', 'удары', 'валидные оценки'),
            ('table_freq_video', f"{np.nanmedian(fv_inst):.3f}", 'Гц', 'фаза стола', 'медиана'),
            ('table_freq_real', f"{np.nanmedian(fr):.2f}", 'Гц', '× замедление', 'в диапазоне 5…15 Гц'),
        ]
        for it in items:
            f.write(';'.join(it) + '\n')


def main():
    fig_coordinates(); fig_zoom(); fig_velocity(); fig_velocity_zoom(); fig_acceleration(); fig_acceleration_zoom(); fig_phase()
    fig_impact_zoom(); fig_impact_stats(); fig_method(); diagnostics(); print('ok')


if __name__ == '__main__':
    main()

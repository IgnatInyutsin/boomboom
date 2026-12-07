"""Построение результатов измерений по всему видео.

Вход:  cad/table_top.csv, cad/ball_bh2.csv
Выход: cad/measurements.csv, cad/impacts.csv, cad/segments.csv,
       cad/summary.json, cad/calib.json
"""
import csv, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30.0
DT = 1.0 / FPS
S = 4.0          # px/mm (movie01: шарик Ø10 = 40 px)
R_PX = 20.0      # радиус шарика, px (5 мм)
T_END = 160.6    # конец видимости шарика
G = 9810.0       # мм/с^2


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return list(csv.DictReader(f))


def read_arrays():
    T = load('table_top.csv')
    B = load('ball_bh2.csv')
    D = load('duplicates.csv')
    n = len(T)
    yt = np.array([float(r['table_top']) for r in T])
    yb = np.array([float(r['y_sub']) for r in B])
    sc = np.array([float(r['score']) for r in B])
    t = np.arange(n) / FPS
    dup = np.array([bool(int(r['duplicate'])) for r in D])
    dup[0] = False
    return yt, yb, sc, t, dup


def hampel_med(y, k=2):
    z = y.copy()
    for i in range(len(y)):
        a = max(0, i - k); b = min(len(y), i + k + 1)
        z[i] = np.median(y[a:b])
    return z


def local_maxima(y, valid, dist=8, prom=2.0, ymin=-1e9):
    peaks = []
    for i in range(2, len(y) - 2):
        if not valid[i] or y[i] < ymin:
            continue
        if y[i] >= y[i - 1] and y[i] >= y[i + 1]:
            a = max(0, i - 10); b = min(len(y), i + 11)
            if y[i] - np.min(y[a:b]) < prom:
                continue
            if not peaks or i - peaks[-1] > dist:
                peaks.append(i)
            elif y[i] > y[peaks[-1]]:
                peaks[-1] = i
    return peaks


def robust_affine(x, y, iters=8):
    keep = np.ones(len(x), bool)
    r = b = 0.0
    for _ in range(iters):
        if keep.sum() < 3:
            break
        A = np.vstack([x[keep], np.ones(keep.sum())]).T
        (r, b), _, _, _ = np.linalg.lstsq(A, y[keep], rcond=None)
        res = y - (r * x + b)
        med = np.median(res[keep])
        mad = np.median(np.abs(res[keep] - med))
        keep = np.abs(res - med) < max(6.0, 2.5 * mad)
    rms = float(np.sqrt(np.mean((y[keep] - (r * x[keep] + b)) ** 2))) if keep.any() else float('nan')
    return float(r), float(b), rms, int(keep.sum()), res


def fill_short_gaps(y, valid, maxgap=5):
    out = y.copy()
    interp = np.zeros(len(y), bool)
    i = 0
    while i < len(y):
        if valid[i]:
            i += 1
            continue
        j = i
        while j < len(y) and not valid[j]:
            j += 1
        if i > 0 and j < len(y) and (j - i) <= maxgap:
            for k in range(i, j):
                out[k] = np.interp(k, [i - 1, j], [y[i - 1], y[j]])
            interp[i:j] = True
            valid[i:j] = True
        i = j
    return out, interp


def sg_value(y, idx, i, window, order, deriv):
    """Локальный полином по точкам idx вокруг i; производная deriv."""
    if len(idx) < order + 1:
        return np.nan
    half = window // 2
    sel = idx[np.abs(idx - i) <= half]
    if len(sel) < order + 1:
        sel = idx
        if len(sel) < order + 1:
            return np.nan
    x = (sel - i) * DT
    A = np.vander(x, order + 1, increasing=True)
    try:
        coef, _, _, _ = np.linalg.lstsq(A, y[sel], rcond=None)
    except np.linalg.LinAlgError:
        return np.nan
    return float(coef[deriv] * math.factorial(deriv))


def deriv_series(y, valid, breaks=(), window=9, order=3):
    n = len(y)
    v = np.full(n, np.nan); a = np.full(n, np.nan); ys = np.full(n, np.nan)
    br = set(int(b) for b in breaks)
    idx_all = np.where(valid)[0]
    # contiguous segments separated by invalid or breaks
    segs = []
    cur = []
    for i in idx_all:
        if cur and (i != cur[-1] + 1 or i in br or cur[-1] in br):
            segs.append(np.array(cur)); cur = []
        cur.append(i)
    if cur:
        segs.append(np.array(cur))
    for seg in segs:
        if len(seg) < 3:
            continue
        w = min(window, len(seg) if len(seg) % 2 == 1 else len(seg) - 1)
        w = max(w, order + 1 if (order + 1) % 2 == 1 else order + 2)
        if w % 2 == 0:
            w += 1
        for i in seg:
            ys[i] = sg_value(y, seg, i, w, order, 0)
            v[i] = sg_value(y, seg, i, w, order, 1)
            a[i] = sg_value(y, seg, i, w, order, 2)
    return ys, v, a


def fft_hilbert_phase(z, t, band=(0.25, 2.5)):
    n = len(z)
    z = np.asarray(z, float)
    # fill nan
    if np.isnan(z).any():
        good = np.where(~np.isnan(z))[0]
        z = np.interp(np.arange(n), good, z[good])
    z = z - np.mean(z)
    Z = np.fft.fft(z)
    f = np.fft.fftfreq(n, d=float(t[1] - t[0]))
    Z[(np.abs(f) < band[0]) | (np.abs(f) > band[1])] = 0
    # analytic signal
    H = np.zeros(n)
    H[0] = 1
    if n % 2 == 0:
        H[1:n // 2] = 2
        H[n // 2] = 1
        H[n // 2 + 1:] = 0
    else:
        H[1:(n + 1) // 2] = 2
        H[(n + 1) // 2:] = 0
    an = np.fft.ifft(Z * H)
    ph = np.unwrap(np.angle(an))
    phc = (ph - ph[0]) / (2 * np.pi)
    # сдвиг: ноль в первом переходе z снизу вверх
    zz = np.real(np.fft.ifft(Z))
    cross = None
    for i in range(1, n):
        if zz[i - 1] < 0 <= zz[i]:
            cross = i - 1 + (-zz[i - 1]) / (zz[i] - zz[i - 1])
            break
    if cross is not None:
        phc = phc - np.interp(cross, np.arange(n), phc)
    return phc, np.real(an)


def main():
    yt, yb, sc, t, dup = read_arrays()
    n = len(t)

    # грубые одиночные выбросы кромки стола (76 px и т.п.) -> медиана
    yt_raw = yt.copy()
    yt_clean = yt.copy()
    table_glitch = 0
    for i in range(n):
        a = max(0, i - 2); b = min(n, i + 3)
        med = float(np.median(yt_raw[a:b]))
        if abs(yt_raw[i] - med) > 15.0:
            yt_clean[i] = med
            table_glitch += 1
    yt = yt_clean
    # склеить блоки дублей, разделённые одним «тихим» кадром
    for i in range(1, n - 1):
        if not dup[i] and (dup[i - 1] or dup[i + 1]):
            if abs(yt[i] - yt[i - 1]) < 0.4 and abs(yb[i] - yb[i - 1]) < 0.4:
                dup[i] = True
    # таблица: линейная интерполяция через замершие кадры
    table_interp = np.zeros(n, bool)
    yt_orig = yt.copy()
    i = 0
    while i < n:
        if not dup[i]:
            i += 1; continue
        j = i
        while j < n and dup[j]:
            j += 1
        if i > 0 and j < n:
            for k in range(i, j):
                yt[k] = np.interp(k, [i - 1, j], [yt_orig[i - 1], yt_orig[j]])
                table_interp[k] = True
        i = j

    # ---------- 1. калибровка рецессии по контактам ----------
    # Контакты: локальные максимумы низа шарика у стола. Начальное приближение
    # перспективной связи y_rec = r*y_front + b, затем отбор |gap|<2.5 мм.
    yb_med = hampel_med(yb, 1)
    peak_v = (sc > 60) & (t < T_END + 0.2) & (yb_med > 530)
    peaks0 = local_maxima(yb_med, peak_v, dist=10, prom=3.0, ymin=530)
    x = np.array([yt[p] for p in peaks0])
    yy = np.array([yb_med[p] + R_PX for p in peaks0])
    r, b0 = 0.80, 101.0
    for _ in range(12):
        gap0 = (r * x + b0 - yy) / S
        keep = np.abs(gap0) < 2.5
        if keep.sum() < 5:
            break
        A = np.vstack([x[keep], np.ones(keep.sum())]).T
        (r, b0), _, _, _ = np.linalg.lstsq(A, yy[keep], rcond=None)
    gap0 = (r * x + b0 - yy) / S
    keep = np.abs(gap0) < 2.5
    rms = float(np.sqrt(np.mean((yy[keep] - (r * x[keep] + b0)) ** 2))) if keep.any() else float('nan')
    nfit = int(keep.sum())
    yrec = r * yt + b0

    # ---------- 2. очистка шарика ----------
    med = hampel_med(yb, 2)
    raw_valid = (sc > 15) & (t <= T_END) & (np.abs(yb - med) < 12) & (yb < yrec - 4) & (~dup)
    ybf = yb.copy()
    interp = np.zeros(n, bool)
    freeze = np.zeros(n, bool)
    # заполнить замершие блоки, если шарик виден до и после
    i = 0
    while i < n:
        if not dup[i]:
            i += 1; continue
        j = i
        while j < n and dup[j]:
            j += 1
        if i > 0 and j < n and raw_valid[i - 1] and raw_valid[j]:
            for k in range(i, j):
                ybf[k] = np.interp(k, [i - 1, j], [yb[i - 1], yb[j]])
                interp[k] = True; freeze[k] = True
        i = j
    raw_valid |= freeze
    ybf, interp2 = fill_short_gaps(ybf, raw_valid.copy(), 5)
    interp |= interp2
    valid = raw_valid | interp

    # ---------- 3. координаты ----------
    active = t <= T_END
    y0 = float(np.mean(yrec[active]))
    y0_full = float(np.mean(yrec))
    ztab = -(yrec - y0) / S
    zball_c = np.where(valid, -(ybf - y0) / S, np.nan)
    zball_b = np.where(valid, -(ybf + R_PX - y0) / S, np.nan)
    gap = np.where(valid, (yrec - (ybf + R_PX)) / S, np.nan)

    # производные стола (нужны для скоростей в точках удара)
    ztab_s, vtab, atab = deriv_series(ztab, np.ones(n, bool), (), 17, 3)

    # ---------- 4. удары: локальные максимумы низа шарика ----------
    ysm = hampel_med(ybf, 1)
    cand = local_maxima(ysm, valid & (sc > 18), dist=8, prom=2.0, ymin=450)
    cand = [i for i in cand if gap[i] < 1.5 and not freeze[max(0, i - 1):i + 2].any()]
    # точное время и скорости
    if os.environ.get('M02_DEBUG'):
        print('CAND', [(int(i+1), round(float(t[i]),3), round(float(gap[i]),3), int(ysm[i])) for i in cand])
    impacts = []
    used = []
    for i in cand:
        if used and i - used[-1] < 8:
            continue
        # ищем переход gap>0 -> <=0 перед вершиной
        j = None
        for k in range(i, max(i - 9, 0), -1):
            if np.isfinite(gap[k - 1]) and np.isfinite(gap[k]) and gap[k - 1] > 0 >= gap[k]:
                j = k
                break
        note = 'crossing'
        if j is not None:
            # парабола по 5 точкам вокруг перехода
            lo = max(0, j - 2); hi = min(n, j + 3)
            idx = np.array([k for k in range(lo, hi) if np.isfinite(gap[k])])
            ts = None
            if len(idx) >= 3:
                A = np.vstack([t[idx] ** 2, t[idx], np.ones(len(idx))]).T
                coef, _, _, _ = np.linalg.lstsq(A, gap[idx], rcond=None)
                roots = np.roots(coef)
                for rr in roots:
                    if np.isreal(rr):
                        rr = float(np.real(rr))
                        if t[j - 1] - DT <= rr <= t[j] + 2 * DT:
                            ts = rr
                            break
            if ts is None:
                ts = t[j - 1] + DT * gap[j - 1] / (gap[j - 1] - gap[j])
            k0 = j
        else:
            # вершина параболы gap(t) около локального максимума
            lo = max(0, i - 3); hi = min(n, i + 4)
            idx = np.array([k for k in range(lo, hi) if np.isfinite(gap[k])])
            ts = t[i]
            if len(idx) >= 3:
                A = np.vstack([t[idx] ** 2, t[idx], np.ones(len(idx))]).T
                coef, _, _, _ = np.linalg.lstsq(A, gap[idx], rcond=None)
                if abs(coef[0]) > 1e-9:
                    tv = -coef[1] / (2 * coef[0])
                    if t[i] - 3 * DT <= tv <= t[i] + 3 * DT:
                        ts = float(tv)
            k0 = i
            note = 'vertex'
        # таблица в момент t*
        zt = float(np.interp(ts, t, ztab))
        zb = zt
        # скорости до/после по локальным параболам (только свободный полёт)
        def fit_vel(a, bb, tstar, before):
            idx = np.array([k for k in range(a, bb)
                            if valid[k] and np.isfinite(gap[k]) and gap[k] > 0.8
                            and ((k < tstar * FPS) if before else (k > tstar * FPS))])
            if len(idx) < 3:
                idx = np.array([k for k in range(a, bb) if valid[k]
                                and ((k < tstar * FPS) if before else (k > tstar * FPS))])
            if len(idx) < 3:
                return np.nan
            A = np.vstack([t[idx] ** 2, t[idx], np.ones(len(idx))]).T
            coef, _, _, _ = np.linalg.lstsq(A, zball_b[idx], rcond=None)
            vv = float(2 * coef[0] * tstar + coef[1])
            rmsf = float(np.sqrt(np.mean((zball_b[idx] - A @ coef) ** 2)))
            if rmsf > 2.0 or abs(vv) > 150:
                return np.nan
            return vv
        pre0 = max(0, k0 - 11); pre1 = max(0, k0 - 1)
        post0 = min(n, k0 + 1); post1 = min(n, k0 + 11)
        vb_pre = fit_vel(pre0, pre1, ts, True)
        vb_post = fit_vel(post0, post1, ts, False)
        vt = float(np.interp(ts, t, vtab))
        e = np.nan
        if np.isfinite(vb_pre) and np.isfinite(vb_post) and (vt - vb_pre) > 2.0:
            ee = (vb_post - vt) / (vt - vb_pre)
            if -0.05 <= ee <= 1.3:
                e = ee
        impacts.append(dict(id=len(impacts) + 1, frame=ts * FPS, t_video=ts,
                            t_real=np.nan, z_table=zt, z_ball=zb, z_ball_center=zb + R_PX / S,
                            v_table=vt, v_ball_pre=vb_pre, v_ball_post=vb_post,
                            e=e, note=note, gap_peak=float(gap[i])))
        used.append(i)

    # слить дубли одного контакта (ближе 0.25 с)
    impacts.sort(key=lambda x: x['t_video'])
    merged = []
    for im in impacts:
        if merged and im['t_video'] - merged[-1]['t_video'] < 0.25:
            a = merged[-1]
            # оставить удар с более ясным подходом мяча
            sa = abs(a['v_ball_pre']) if np.isfinite(a['v_ball_pre']) else -1
            sb = abs(im['v_ball_pre']) if np.isfinite(im['v_ball_pre']) else -1
            if sb > sa:
                merged[-1] = im
        else:
            merged.append(im)
    if os.environ.get('M02_DEBUG'):
        print('MERGED', [(im['id'], round(im['t_video'],3), round(im['gap_peak'],3), round(im['v_ball_pre'],2) if np.isfinite(im['v_ball_pre']) else None, round(im['v_table'],2)) for im in merged])
    impacts = merged
    for k, im in enumerate(impacts):
        im['id'] = k + 1

    # ---------- 5. производные ----------
    # шарик: разрывы в кадрах удара
    breaks = set()
    for im in impacts:
        k = int(round(im['frame']))
        breaks.add(max(0, min(n - 1, k)))
    # Свободный полёт между ударами: квадратичная подгонка z(t).
    # Так получаются физически осмысленные скорость и постоянное ускорение.
    zb_s = np.full(n, np.nan); vball = np.full(n, np.nan); aball = np.full(n, np.nan)
    br = sorted(set(int(round(im['frame'])) for im in impacts))
    bounds = [0] + [b for b in br if 0 < b < n] + [n]
    ball_fit = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        idx = np.array([k for k in range(a, b) if valid[k] and np.isfinite(zball_b[k])])
        if len(idx) < 5:
            continue
        A = np.vstack([t[idx] ** 2, t[idx], np.ones(len(idx))]).T
        coef, _, _, _ = np.linalg.lstsq(A, zball_b[idx], rcond=None)
        pred = A @ coef
        rmsf = float(np.sqrt(np.mean((zball_b[idx] - pred) ** 2)))
        acc = float(2 * coef[0])
        if rmsf > 2.5 or acc >= 0:
            continue
        zb_s[idx] = pred
        vball[idx] = 2 * coef[0] * t[idx] + coef[1]
        aball[idx] = acc
        ball_fit.append(dict(frame0=a + 1, frame1=b, t0=t[a] if a < n else np.nan,
                             t1=t[b - 1] if b > 0 else np.nan, n=len(idx),
                             acc=acc, rms=rmsf))
    # ускорение в окрестности удара не измеряется (импульс короче кадра)
    for im in impacts:
        k = int(round(im['frame']))
        aball[max(0, k - 1):min(n, k + 2)] = np.nan

    # ---------- 6. масштаб времени по свободному полёту ----------
    flight = valid & np.isfinite(gap) & (gap > 2.5)
    # исключить 2 кадра вокруг ударов
    near = np.zeros(n, bool)
    for im in impacts:
        k = int(round(im['frame']))
        near[max(0, k - 2):min(n, k + 3)] = True
    flight &= ~near
    segs = []
    i = 0
    while i < n:
        if not flight[i]:
            i += 1; continue
        j = i
        while j < n and flight[j]:
            j += 1
        if j - i >= 15:
            segs.append((i, j))
        i = j
    accs = []
    for a, b in segs:
        idx = np.arange(a, b)
        A = np.vstack([t[idx] ** 2, t[idx], np.ones(len(idx))]).T
        coef, _, _, _ = np.linalg.lstsq(A, zball_b[idx], rcond=None)
        pred = A @ coef
        rmsf = float(np.sqrt(np.mean((zball_b[idx] - pred) ** 2)))
        if 2 * coef[0] < 0 and rmsf < 1.0:
            accs.append((2 * coef[0], b - a, rmsf, t[a], t[b]))
    accs_arr = np.array([x[0] for x in accs]) if accs else np.array([np.nan])
    a_med = float(np.nanmedian(accs_arr))
    k_time = float(np.sqrt(G / abs(a_med))) if a_med < 0 else float('nan')
    a_mad = float(np.nanmedian(np.abs(accs_arr - a_med)))
    # реальное время
    for im in impacts:
        im['t_real'] = im['t_video'] / k_time
    treal = t / k_time
    vtab_r = vtab * k_time; atab_r = atab * k_time ** 2
    vball_r = vball * k_time; aball_r = aball * k_time ** 2

    # ---------- 7. фаза по переходам через ноль (монотонно) ----------
    zc = ztab - np.mean(ztab[active])
    crossings = []
    for i in range(1, n):
        if zc[i - 1] < 0 <= zc[i]:
            crossings.append(i - 1 + (-zc[i - 1]) / (zc[i] - zc[i - 1]))
    phase_cycles = np.zeros(n)
    if len(crossings) >= 2:
        for i in range(n):
            if i <= crossings[0]:
                phase_cycles[i] = 0.0
            elif i >= crossings[-1]:
                phase_cycles[i] = len(crossings) - 1
            else:
                k = np.searchsorted(crossings, i) - 1
                t0, t1 = crossings[k], crossings[k + 1]
                phase_cycles[i] = k + (i - t0) / (t1 - t0)
    phase_deg = np.degrees(phase_cycles * 2 * np.pi) % 360.0
    # мгновенная частота: по интервалам между переходами, затем сглаживание
    f_video = np.zeros(n)
    for k in range(len(crossings) - 1):
        a = int(np.ceil(crossings[k])); b = int(np.floor(crossings[k + 1]))
        if b >= a:
            f_video[a:b + 1] = 1.0 / ((crossings[k + 1] - crossings[k]) * DT)
    ker = np.ones(31) / 31.0
    f_video = np.convolve(f_video, ker, mode='same')
    f_real = f_video * k_time

    # ---------- 8. сегменты ----------
    seg_rows = []
    def add_seg(kind, i0, i1, note=''):
        if i1 <= i0: return
        seg_rows.append(dict(kind=kind, frame0=i0 + 1, frame1=i1,
                             t0_video=round(t[i0], 3), t1_video=round(t[i1 - 1], 3),
                             t0_real=round(t[i0] / k_time, 3), t1_real=round(t[i1 - 1] / k_time, 3),
                             note=note))
    add_seg('ball_present', 0, int(T_END * FPS), 'шарик виден')
    add_seg('ball_absent', int(T_END * FPS), n, 'шарик потерян; стол ещё движется')
    # активная вибрация: сглаженный |v|
    av = np.abs(vtab)
    ker = np.ones(31) / 31.0
    envv = np.convolve(av, ker, mode='same')
    vib = envv > 0.15
    i = 0
    while i < n:
        if not vib[i]: i += 1; continue
        j = i
        while j < n and vib[j]: j += 1
        add_seg('vibration', i, j, 'активная вибрация')
        i = j

    # ---------- 9. записи ----------
    impact_ids = {}
    for im in impacts:
        k = int(np.clip(round(im['frame']), 0, n - 1))
        impact_ids.setdefault(k, []).append(im['id'])
    rows = []
    for i in range(n):
        rows.append(dict(row_type='frame', frame=i + 1, t_video=round(t[i], 5), t_real=round(treal[i], 5),
                         table_top_px=round(float(yt[i]), 3), table_recess_px=round(float(yrec[i]), 3),
                         ball_center_px=round(float(ybf[i]), 3) if valid[i] else '',
                         ball_bottom_px=round(float(ybf[i] + R_PX), 3) if valid[i] else '',
                         z_table_mm=round(float(ztab[i]), 3),
                         z_ball_center_mm=round(float(zball_c[i]), 3) if valid[i] else '',
                         z_ball_bottom_mm=round(float(zball_b[i]), 3) if valid[i] else '',
                         gap_mm=round(float(gap[i]), 3) if valid[i] else '',
                         v_table_mm_s=round(float(vtab[i]), 2) if np.isfinite(vtab[i]) else '',
                         a_table_mm_s2=round(float(atab[i]), 2) if np.isfinite(atab[i]) else '',
                         v_ball_mm_s=round(float(vball[i]), 2) if valid[i] and np.isfinite(vball[i]) else '',
                         a_ball_mm_s2=round(float(aball[i]), 2) if valid[i] and np.isfinite(aball[i]) else '',
                         v_table_real_mm_s=round(float(vtab_r[i]), 2) if np.isfinite(vtab_r[i]) else '',
                         a_table_real_mm_s2=round(float(atab_r[i]), 2) if np.isfinite(atab_r[i]) else '',
                         v_ball_real_mm_s=round(float(vball_r[i]), 2) if valid[i] and np.isfinite(vball_r[i]) else '',
                         a_ball_real_mm_s2=round(float(aball_r[i]), 2) if valid[i] and np.isfinite(aball_r[i]) else '',
                         phase_deg=round(float(phase_deg[i]), 3), phase_cycles=round(float(phase_cycles[i]), 5),
                         f_inst_video_hz=round(float(f_video[i]), 4), f_inst_real_hz=round(float(f_real[i]), 3),
                         valid_ball=int(valid[i]), interpolated=int(interp[i]), duplicate=int(dup[i]), table_interp=int(table_interp[i]),
                         impact_id=';'.join(map(str, impact_ids.get(i, []))),
                         note='freeze_interp' if freeze[i] else ('interp' if interp[i] else '')))
        # вставка точек ударов после кадра
        if i in impact_ids:
            for iid in impact_ids[i]:
                im = next(x for x in impacts if x['id'] == iid)
                rows.append(dict(row_type='impact', frame=round(im['frame'], 4), t_video=round(im['t_video'], 5),
                                 t_real=round(im['t_real'], 5),
                                 table_top_px=round(float(np.interp(im['t_video'], t, yt)), 3),
                                 table_recess_px=round(float(np.interp(im['t_video'], t, yrec)), 3),
                                 ball_center_px=round((np.interp(im['t_video'], t, yrec) - R_PX), 3),
                                 ball_bottom_px=round(float(np.interp(im['t_video'], t, yrec)), 3),
                                 z_table_mm=round(im['z_table'], 3), z_ball_center_mm=round(im['z_ball_center'], 3),
                                 z_ball_bottom_mm=round(im['z_ball'], 3), gap_mm=0.0,
                                 v_table_mm_s=round(im['v_table'], 2), a_table_mm_s2='',
                                 v_ball_mm_s='', a_ball_mm_s2='',
                                 v_table_real_mm_s=round(im['v_table'] * k_time, 2), a_table_real_mm_s2='',
                                 v_ball_real_mm_s='', a_ball_real_mm_s2='',
                                 phase_deg=round(float(np.interp(im['t_video'], t, phase_deg)), 3),
                                 phase_cycles=round(float(np.interp(im['t_video'], t, phase_cycles)), 5),
                                 f_inst_video_hz=round(float(np.interp(im['t_video'], t, f_video)), 4),
                                 f_inst_real_hz=round(float(np.interp(im['t_video'], t, f_real)), 3),
                                 valid_ball=1, interpolated=0, duplicate=0, table_interp=0, impact_id=str(iid),
                                 note='impact+' + im['note']))
    # сортировка по t_video
    rows.sort(key=lambda r: float(r['t_video']))

    fields = list(rows[0].keys())
    with open(os.path.join(HERE, 'measurements.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    with open(os.path.join(HERE, 'impacts.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'frame', 't_video', 't_real', 'z_table', 'z_ball', 'z_ball_center',
                                          'v_table', 'v_ball_pre', 'v_ball_post', 'e', 'gap_peak', 'note'])
        w.writeheader()
        for im in impacts:
            w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in im.items()})
    with open(os.path.join(HERE, 'segments.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(seg_rows[0].keys())); w.writeheader(); w.writerows(seg_rows)
    calib = dict(s_px_per_mm=S, ball_r_px=R_PX, fps=FPS, n_frames=n,
                 fit_r=r, fit_b=b0, fit_rms_px=rms, fit_points=nfit,
                 y_zero_px=y0, y_zero_full_px=y0_full, t_end_ball=T_END,
                 slow_motion=k_time, acc_video_median_mm_s2=a_med, acc_video_mad=a_mad,
                 n_flight_fits=len(accs), table_stroke_mm=float(np.nanmax(ztab) - np.nanmin(ztab)),
                 table_stroke_recess_px=float(np.nanmax(yrec) - np.nanmin(yrec)),
                 table_stroke_front_px=float(np.nanmax(yt) - np.nanmin(yt)),
                 n_impacts=len(impacts), n_valid_ball=int(valid.sum()), n_interp=int(interp.sum()),
                 table_glitches=table_glitch, duplicate_frames=int(dup.sum()), freeze_blocks=int((np.diff(dup.astype(int))==1).sum()))
    with open(os.path.join(HERE, 'calib.json'), 'w') as f:
        json.dump(calib, f, indent=1, ensure_ascii=False)
    print(json.dumps(calib, indent=1, ensure_ascii=False))
    print('impacts', len(impacts), 'e median', np.nanmedian([im['e'] for im in impacts]))


if __name__ == '__main__':
    main()

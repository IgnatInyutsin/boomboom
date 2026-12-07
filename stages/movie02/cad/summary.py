import csv,json,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); STAGE=os.path.dirname(HERE)
cal=json.load(open(os.path.join(HERE,'calib.json')))
R=[r for r in csv.DictReader(open(os.path.join(HERE,'measurements.csv'))) if r['row_type']=='frame']
I=list(csv.DictReader(open(os.path.join(HERE,'impacts.csv'))))
def arr(k):
    return np.array([float(r[k]) for r in R if r[k] not in ('','nan')])
out=dict(video=dict(fps=30,n_frames=len(R),duration_s=len(R)/30),)
out['calibration']=cal
out['coordinates']={k:dict(min=float(np.min(arr(k))),max=float(np.max(arr(k))),p5=float(np.percentile(arr(k),5)),p95=float(np.percentile(arr(k),95)),mean=float(np.mean(arr(k)))) for k in ['z_table_mm','z_ball_bottom_mm','gap_mm']}
out['velocities']={k:dict(min=float(np.min(arr(k))),max=float(np.max(arr(k))),p5=float(np.percentile(arr(k),5)),p95=float(np.percentile(arr(k),95))) for k in ['v_table_real_mm_s','v_ball_real_mm_s']}
out['accelerations']={k:dict(min=float(np.min(arr(k))),max=float(np.max(arr(k))),p5=float(np.percentile(arr(k),5)),p95=float(np.percentile(arr(k),95))) for k in ['a_table_real_mm_s2','a_ball_real_mm_s2']}
t=np.array([float(r['t_video']) for r in I]); tr=np.array([float(r['t_real']) for r in I]); dt=np.diff(t)
e=np.array([float(r['e']) for r in I if r['e'] not in ('','nan')])
out['impacts']=dict(n=len(I),n_e=len(e),e_median=float(np.median(e)),e_p25=float(np.percentile(e,25)),e_p75=float(np.percentile(e,75)),
                    interval_video_median=float(np.median(dt)),interval_real_median=float(np.median(np.diff(tr))),
                    interval_video_min=float(dt.min()),interval_video_max=float(dt.max()),
                    rate_video_hz=float(len(I)/(t[-1]-t[0])),rate_real_hz=float(len(I)/(tr[-1]-tr[0])))
out['phase']=dict(cycles=float(arr('phase_cycles').max()-arr('phase_cycles').min()),
                  f_video_median=float(np.median(arr('f_inst_video_hz'))),
                  f_real_median=float(np.median(arr('f_inst_real_hz'))))
out['quality']=dict(valid_ball=int(cal['n_valid_ball']),interp_ball=int(cal['n_interp']),
                    duplicate_frames=int(cal.get('duplicate_frames',0)),freeze_blocks=int(cal.get('freeze_blocks',0)),
                    persp_rms_mm=float(cal['fit_rms_px']/cal['s_px_per_mm']),
                    note='s=4.0 px/mm унаследован из movie01; альтернатива s≈5.0 px/mm')
with open(os.path.join(HERE,'summary.json'),'w') as f: json.dump(out,f,indent=1,ensure_ascii=False)
print(json.dumps(out,indent=1,ensure_ascii=False))

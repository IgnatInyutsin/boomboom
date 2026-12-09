import argparse,csv,json,os,subprocess,sys
import numpy as np
from scipy.signal import butter,filtfilt
ap=argparse.ArgumentParser(); ap.add_argument('N',type=int); ap.add_argument('t1',type=float); ap.add_argument('ball_x',type=int); ap.add_argument('r',type=int); ap.add_argument('s',type=float); ap.add_argument('period',type=float); ap.add_argument('umax',type=int,default=260); ap.add_argument('xtol',type=int,default=30)
a=ap.parse_args(); N=a.N; root=f'/home/ignat/projects/boomboom/stages/movie04/video{N}'; cad=f'{root}/cad'; pipe=f'{root}/pipeline'
rows=list(csv.DictReader(open(cad+'/edge_line.csv')))
t=np.array([float(r['t']) for r in rows]); y=np.array([float(r['y']) for r in rows]); fps=1/np.median(np.diff(t))
m=t>=20; t=t[m]; y=y[m]; f0=1.0/a.period
b,aa=butter(3,[max(0.2,f0*0.5),min(fps/2-1,f0*1.5)],btype='band',fs=fps); yb=filtfilt(b,aa,y)
b2,a2=butter(2,0.1,btype='low',fs=fps); yl=filtfilt(b2,a2,y); ys=yb+yl
cfg=json.load(open(root+'/config.json'))
tilt=json.load(open(cad+'/tilt.json')) if os.path.exists(cad+'/tilt.json') else {}
calib={'video':f'video{N}.mp4','video_path':f'/home/ignat/projects/boomboom/measurement/video{N}.mp4','t0':20.0,'t1':a.t1,
 'width':cfg['width'],'height':cfg['height'],'fps':cfg['fps'],'n_frames':cfg['n_frames'],
 'table_edge_y':float(ys[0]),'table_polarity':1,'table_period_s':a.period,'table_freq_hz':1.0/a.period,
 'ball_x':a.ball_x,'ball_r_px':a.r,'s_px_per_mm':a.s,'ball_diameter_mm':10.0,'slow_motion_k':16.0,'tilt':tilt,
 'validate_t0':20.0,'validate_t1':35.0,'calib_t0':cfg.get('calib',{}).get('t0'),'calib_t1':cfg.get('calib',{}).get('t1')}
json.dump(calib,open(cad+'/calib.json','w'),indent=1,ensure_ascii=False)
def write_table(sel,path):
    with open(path,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['frame','t','y','strength','valid','interpolated'])
        for tt,yy in sel: w.writerow([int(round(tt*cfg['fps'])),round(float(tt),5),round(float(yy),3),100.0,1,0])
write_table(list(zip(t,ys)),cad+'/table.csv')
def run(cmd):
    print('$',' '.join(cmd),flush=True); subprocess.run(cmd,cwd=pipe,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
vid=calib['video_path']
run(['python3','track_ball.py',vid,cad+'/calib.json',cad+'/table.csv','--out',cad+'/ball.csv','--u-max',str(a.umax),'--u-min','10','--x-tol',str(a.xtol)])
run(['python3','build_measurements.py',cad+'/calib.json','--table',cad+'/table.csv','--ball',cad+'/ball.csv','--out',cad+'/measurements.csv','--k','16'])
run(['python3','analyze.py',cad+'/calib.json','--measurements',cad+'/measurements.csv','--impacts',cad+'/impacts.csv','--summary',cad+'/summary.json','--out',cad+'/analysis.json'])
run(['python3','figures.py',cad+'/calib.json','--outdir',root,'--tag','','--k','16','--measurements',cad+'/measurements.csv','--impacts',cad+'/impacts.csv','--ball',cad+'/ball.csv'])
run(['python3','figures_extra.py',cad+'/calib.json','--measurements',cad+'/measurements.csv','--impacts',cad+'/impacts.csv','--outdir',root,'--tag','','--k','16'])
run(['python3','series_check.py','--calib',cad+'/calib.json','--measurements',cad+'/measurements.csv','--outdir',root,'--tag','','--slow-motion','16','--min-impacts','3','--period-tol','0.1','--phase-tol','20','--near-phase-max','25'])
run(['python3','check_adequacy.py','--dir',root])
run(['python3','interval_summary.py','--calib',cad+'/calib.json','--measurements',cad+'/measurements.csv','--impacts',cad+'/impacts.csv','--summary',cad+'/summary.json','--t0','20','--t1',str(a.t1),'--out',cad+f'/interval_20_{int(a.t1)}.json'])
def window(name,t0,t1):
    wdir=f'{cad}/{name}'; os.makedirs(wdir,exist_ok=True)
    c=dict(calib); c['t0']=t0; c['t1']=t1; json.dump(c,open(wdir+'/calib.json','w'),indent=1,ensure_ascii=False)
    sel=[(tt,yy) for tt,yy in zip(t,ys) if t0<=tt<=t1]; write_table(sel,wdir+'/table.csv')
    run(['python3','track_ball.py',vid,wdir+'/calib.json',wdir+'/table.csv','--out',wdir+'/ball.csv','--u-max',str(a.umax),'--u-min','10','--x-tol',str(a.xtol)])
    run(['python3','build_measurements.py',wdir+'/calib.json','--table',wdir+'/table.csv','--ball',wdir+'/ball.csv','--out',wdir+'/measurements.csv','--k','16'])
    run(['python3','analyze.py',wdir+'/calib.json','--measurements',wdir+'/measurements.csv','--impacts',wdir+'/impacts.csv','--summary',wdir+'/summary.json','--out',wdir+'/analysis.json'])
    run(['python3','figures.py',wdir+'/calib.json','--outdir',root,'--tag',name,'--k','16','--measurements',wdir+'/measurements.csv','--impacts',wdir+'/impacts.csv','--ball',wdir+'/ball.csv'])
    run(['python3','figures_extra.py',wdir+'/calib.json','--measurements',wdir+'/measurements.csv','--impacts',wdir+'/impacts.csv','--outdir',root,'--tag',name,'--k','16'])
    run(['python3','series_check.py','--calib',wdir+'/calib.json','--measurements',wdir+'/measurements.csv','--outdir',root,'--tag',name,'--slow-motion','16','--min-impacts','3','--period-tol','0.1','--phase-tol','20','--near-phase-max','25'])
    run(['python3','check_adequacy.py','--dir',root,'--prefix',name])
window('validate',20.0,35.0)
smp=(cfg.get('samples') or [{'t0':100,'t1':115}])[0]; window('active',float(smp['t0']),float(smp['t1']))
run(['python3','series_check.py','--calib',cad+'/calib.json','--measurements',cad+'/measurements.csv','--outdir',root,'--tag','min4','--slow-motion','16','--min-impacts','4','--period-tol','0.1','--phase-tol','20','--near-phase-max','25'])
for f in ('series_min4.csv','series_impacts_min4.csv','series_candidates_min4.csv','near_miss_min4.csv','series_summary_min4.json'):
    src=cad+'/'+f
    if os.path.exists(src): os.replace(src,cad+'/archive/'+f)
run(['python3','make_report.py','--dir',root,'--force'])
print('DONE',N)

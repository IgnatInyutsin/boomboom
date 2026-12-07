"""Полный проход по видео: кромка стола и кандидаты шарика.

Выход:
  cad/table_top.csv     -- Y верхней кромки чёрной плиты стола (пиксели)
  cad/ball_cands.csv    -- до 8 кандидатов шарика на кадр
"""
import cv2, numpy as np, csv, os, json, time
HERE=os.path.dirname(os.path.abspath(__file__)); STAGE=os.path.dirname(HERE)
VID=os.path.join(os.path.dirname(STAGE),'movie01','movie01.mp4')
cap=cv2.VideoCapture(VID); FPS=cap.get(cv2.CAP_PROP_FPS); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print('N',N,'fps',FPS,flush=True)

# ---- templates ----
spec=[(0,368,497,23),(20,368,500,23),(50,368,530,23),(60,369,461,23),
      (100,366,496,23),(130,368,488,23),(155,370,536,28),(160,369,565,26)]
grays={}
for t,cx,cy,h in spec:
    cap.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*FPS))); ok,im=cap.read()
    grays[t]=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
tpls=[]
for t,cx,cy,h in spec:
    g=grays[t]; tpl=g[cy-h:cy+h+1,cx-h:cx+h+1]
    for sc in (0.9,1.0,1.12):
        tt=cv2.resize(tpl,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        tpls.append((t,sc,tt,tt.shape[0]//2))
print('templates',len(tpls),flush=True)

# ---- table top ----
COLS=np.r_[150:310,430:580]
ROW0,ROW1=460,710
def table_top(g):
    p=g[ROW0:ROW1][:,COLS].astype(np.float32).mean(axis=1)
    p=np.convolve(p,np.ones(3)/3,'same')
    runs=[]; st=None
    for i,v in enumerate(p):
        if v<65 and st is None: st=i
        elif v>=65 and st is not None:
            runs.append((st,i-1,i-st,float(p[st:i].mean()))); st=None
    if st is not None: runs.append((st,len(p)-1,len(p)-st,float(p[st:].mean())))
    runs=[r for r in runs if 25<=r[2]<=95 and r[3]<45]
    if not runs: return None
    # lowest dark run = table plate
    st,en,h,mn=max(runs,key=lambda r:r[0])
    bg=float(np.median(p[max(0,st-25):max(1,st-5)]))
    dk=float(np.median(p[st+10:st+30]))
    th=0.5*(bg+dk)
    j=st
    for k in range(max(0,st-25),st+1):
        if p[k]<th:
            j=k; break
    # linear crossing between j-1,j
    if j>0 and p[j-1]!=p[j]:
        off=(p[j-1]-th)/(p[j-1]-p[j])
    else: off=0.0
    return float(ROW0+j-1+off), float(bg), float(dk), float(mn)

# ---- ball candidates ----
X0,X1,Y0,Y1=330,408,395,665
rows_t=[]; rows_b=[]
cap.set(cv2.CAP_PROP_POS_FRAMES,0)
t0=time.time(); last_top=None
for i in range(N):
    ok,im=cap.read()
    if not ok: break
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    tt=table_top(g)
    if tt is None:
        top=last_top
        info=(None,None,None)
    else:
        top,bg,dk,mn=tt; last_top=top; info=(round(bg,1),round(dk,1),round(mn,1))
    rows_t.append(dict(frame=i+1,t=round(i/FPS,4),table_top=None if top is None else round(float(top),3),
                       bg=info[0],dark=info[1],mean_dark=info[2]))
    roi=g[Y0:Y1,X0:X1]
    cands=[]
    for ts,sc,tpl,hh in tpls:
        res=cv2.matchTemplate(roi,tpl,cv2.TM_CCOEFF_NORMED)
        r=res.copy()
        for k in range(3):
            _,mx,_,ml=cv2.minMaxLoc(r)
            cx=ml[0]+X0+hh; cy=ml[1]+Y0+hh
            if 345<=cx<=398:
                # table penalty: center must be above table top
                pen=0.0
                if top is not None:
                    if cy>top-4: pen=1.0
                    elif cy>top-12: pen=0.25
                # x penalty
                pen+=0.02*abs(cx-368)
                cands.append((mx-pen,mx,ts,sc,cx,cy))
            y0=max(0,ml[1]-6); x0=max(0,ml[0]-6)
            r[y0:ml[1]+7,x0:ml[0]+7]=-1
    cands.sort(reverse=True)
    # dedup by y proximity
    out=[]
    for c in cands:
        if all(abs(c[5]-o[5])>10 or abs(c[4]-o[4])>12 for o in out):
            out.append(c)
        if len(out)>=8: break
    for rank,c in enumerate(out):
        rows_b.append(dict(frame=i+1,t=round(i/FPS,4),rank=rank,
                           score=round(float(c[1]),4),adj=round(float(c[0]),4),
                           src=c[2],scale=c[3],x=round(float(c[4]),2),y=round(float(c[5]),2)))
    if (i+1)%500==0: print(i+1,'%.1fs'%(time.time()-t0),flush=True)
cap.release()
with open(os.path.join(HERE,'table_top.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows_t[0].keys())); w.writeheader(); w.writerows(rows_t)
with open(os.path.join(HERE,'ball_cands.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows_b[0].keys())); w.writeheader(); w.writerows(rows_b)
print('done',len(rows_t),'table rows',len(rows_b),'cands','%.1fs'%(time.time()-t0))

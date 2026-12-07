"""Шарик: blackhat + диск/кольцо, субпиксель по параболе."""
import cv2,numpy as np,csv,os,time
HERE=os.path.dirname(os.path.abspath(__file__)); STAGE=os.path.dirname(HERE)
VID=os.path.join(os.path.dirname(STAGE),'movie01','movie01.mp4')
cap=cv2.VideoCapture(VID); FPS=cap.get(cv2.CAP_PROP_FPS); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
X0,X1,Y0,Y1=320,416,380,675; CX=368
yy,xx=np.mgrid[Y0:Y1,X0:X1]
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51))
rows=[]; t0=time.time()
for i in range(N):
    ok,im=cap.read()
    if not ok: break
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,K)
    roi=bh[Y0:Y1,X0:X1]
    scores={}
    for y in range(Y0+26,Y1-26):
        d=(xx-CX)**2+(yy-y)**2
        inner=float(roi[d<=17*17].mean())
        ann=float(roi[(d>=24*24)&(d<=33*33)].mean())
        scores[y]=inner-0.7*ann
    yb=max(scores,key=scores.get); s1=scores[yb]
    s0=scores.get(yb-1,s1); s2=scores.get(yb+1,s1)
    den=s0-2*s1+s2
    off=0.5*(s0-s2)/den if abs(den)>1e-9 else 0.0
    off=float(np.clip(off,-0.5,0.5))
    rows.append(dict(frame=i+1,t=round(i/FPS,4),score=round(s1,3),y=float(yb),
                     y_sub=round(yb+off,3),inner=round(float(roi[((xx-CX)**2+(yy-yb)**2)<=17*17].mean()),2),
                     ann=round(float(roi[((xx-CX)**2+(yy-yb)**2>=24*24)&((xx-CX)**2+(yy-yb)**2<=33*33)].mean()),2)))
    if (i+1)%1000==0: print(i+1,'%.1fs'%(time.time()-t0),flush=True)
cap.release()
with open(os.path.join(HERE,'ball_bh2.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('done',len(rows),'%.1fs'%(time.time()-t0))

"""Поиск повторяющихся кадров (замирание/пропуск в видео)."""
import cv2, numpy as np, csv, os
HERE=os.path.dirname(os.path.abspath(__file__)); STAGE=os.path.dirname(HERE)
cap=cv2.VideoCapture(os.path.join(os.path.dirname(STAGE),'movie01','movie01.mp4'))
prev=None; rows=[]; n=0
while True:
    ok,im=cap.read()
    if not ok: break
    n+=1
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    if prev is None:
        diff=0.0
    else:
        diff=float(np.mean(np.abs(g.astype(np.int16)-prev.astype(np.int16))))
    rows.append(dict(frame=n,t=round((n-1)/30,4),diff=round(diff,5),duplicate=int(diff<0.5)))
    prev=g
cap.release()
with open(os.path.join(HERE,'duplicates.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
blocks=[]; s=None
for r in rows:
    if r['duplicate']:
        if s is None: s=r['frame']
        p=r['frame']
    elif s is not None:
        blocks.append((s,p)); s=None
if s is not None: blocks.append((s,p))
print('frames',n,'duplicates',sum(r['duplicate'] for r in rows),'blocks',blocks)

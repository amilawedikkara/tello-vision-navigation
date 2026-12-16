"""Original visual detection functions. M25 fallback belongs to the older P mode; M24 is disabled in final PD."""
import cv2
import numpy as np
from .control import visual_home_velocity, visual_home_pd_rc

PAD1_MIN_SCORE = 0.85

def visual_pad1(image,template,min_score=PAD1_MIN_SCORE):
    if isinstance(template,tuple):
        matches=[visual_pad1(image,t,min_score) for t in template]
        return max((m for m in matches if m is not None),key=lambda m:m[0],default=None)
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    best=None
    for scale in np.arange(0.65,1.41,0.05):
        t=cv2.resize(template,None,fx=scale,fy=scale)
        h,w=t.shape
        if h>gray.shape[0] or w>gray.shape[1]: continue
        result=cv2.matchTemplate(gray,t,cv2.TM_CCOEFF_NORMED)
        _,score,_,loc=cv2.minMaxLoc(result)
        x,y=loc
        if best is None or score>best[0]:
            best=(score,x+w/2,y+h/2,x,y,w,h)
    if best is None or best[0]<min_score:
        return None
    return best

HOME_OFFSET=np.float32([-1.5501511,0.91578335])

def visual_home_position(im,template,detector):
    match=visual_pad1(im,template)
    if match is not None:
        return "DIRECT",match[1],match[2]
    corners,ids,_=detector.detectMarkers(im)
    if ids is None: return None
    hits=[c.reshape(4,2) for c,i in zip(corners,ids.flatten()) if i==25]
    if len(hits)!=1: return None
    unit=np.float32([[0,0],[1,0],[1,1],[0,1]])
    H=cv2.getPerspectiveTransform(unit,np.float32(hits[0]))
    x,y=cv2.perspectiveTransform(np.float32([[HOME_OFFSET]]),H)[0,0]
    if not np.isfinite([x,y]).all(): return None
    return "M25_FALLBACK",float(x),float(y)

HOME_M24_OFFSET=np.float32([2.236703,0.8200085])

def combined_pd_tracker(im,template,detector,stamp,histories):
    allow_m24=False
    sources=("DIRECT","M24") if allow_m24 else ("DIRECT",)
    if not allow_m24: histories.pop("M24",None)
    positions={}
    match=visual_pad1(im,template)
    if match is not None:
        positions["DIRECT"]=np.array(match[1:3])
    if allow_m24:
        corners,ids,_=detector.detectMarkers(im)
        hits=[] if ids is None else [c.reshape(4,2) for c,i in zip(corners,ids.flatten()) if i==24]
        if len(hits)==1:
            unit=np.float32([[0,0],[1,0],[1,1],[0,1]])
            H=cv2.getPerspectiveTransform(unit,np.float32(hits[0]))
            if np.isfinite(H).all() and abs(np.linalg.det(H))>=1e-9:
                pos=cv2.perspectiveTransform(HOME_M24_OFFSET.reshape(1,1,2),H)[0,0]
                if np.isfinite(pos).all(): positions["M24"]=pos
    ready={}
    for source in sources:
        h=histories.setdefault(source,[])
        if source not in positions:
            h.clear()
            continue
        if h and not 0<stamp-h[-1][0]<=0.4: h.clear()
        h.append((stamp,("DIRECT",*positions[source])))
        del h[:-3]
        velocity=visual_home_velocity(h)
        if velocity is not None: ready[source]=velocity
    for source in sources:
        if source in ready:
            position=(source,*positions[source])
            velocity=ready[source]
            command=visual_home_pd_rc(position,velocity)
            return source,position,velocity,command
    return "UNAVAILABLE",None,None,(0,0)

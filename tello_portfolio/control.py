"""Original P/PD calculations, extracted from the final experiment. No drone API."""
import numpy as np

HOME_REF=(116.25,134.75)

HOME_MATRIX=np.array([[-7.6,1.1],[-1.2,8.8]],dtype=float)

PD_HOME_REF = (117.5, 137.0)

PD_HOME_MATRIX = np.array([[-3.15,-0.15],[-0.15,3.15]],dtype=float)

HOME_GAIN=2.0

HOME_DEADBAND=1.5

HOME_MAX_RC=12

def visual_home_rc(pos):
    if pos is None: return 0,0
    source,x,y=pos
    error=np.array([x,y])-np.array(HOME_REF)
    displacement=np.linalg.solve(HOME_MATRIX,error)
    def correction(cm):
        if abs(cm)<=HOME_DEADBAND: return 0
        return int(np.clip(round(-HOME_GAIN*cm),-HOME_MAX_RC,HOME_MAX_RC))
    return correction(displacement[0]),correction(displacement[1])

HOME_PD_KP=0.8

HOME_PD_KD=1.0

def visual_home_velocity(samples):
    if len(samples)<3: return None
    recent=samples[-3:]
    if any(pos is None or pos[0]!="DIRECT" for t,pos in recent): return None
    t=np.array([stamp for stamp,pos in recent],dtype=float)
    xy=np.array([pos[1:] for stamp,pos in recent],dtype=float)
    if not np.isfinite(t).all() or not np.isfinite(xy).all(): return None
    dt=np.diff(t)
    if np.any(dt<=0) or np.any(dt>0.4): return None
    t=t-t.mean()
    pixel_velocity=(t@xy)/(t@t)
    velocity=np.linalg.solve(PD_HOME_MATRIX,pixel_velocity)
    return velocity

def visual_home_pd_rc(pos,velocity):
    if pos is None or velocity is None: return 0,0
    error=np.linalg.solve(PD_HOME_MATRIX,np.array(pos[1:])-np.array(PD_HOME_REF))
    v=np.asarray(velocity,dtype=float)
    if v.shape!=(2,) or not np.isfinite(v).all() or not np.isfinite(error).all(): return 0,0
    proportional=np.where(np.abs(error)<=HOME_DEADBAND,0,-HOME_PD_KP*error)
    derivative=np.where(np.abs(v)<=1.0,0.0,-HOME_PD_KD*v)
    result=np.clip(np.rint(proportional+derivative),-HOME_MAX_RC,HOME_MAX_RC)
    return int(result[0]),int(result[1])

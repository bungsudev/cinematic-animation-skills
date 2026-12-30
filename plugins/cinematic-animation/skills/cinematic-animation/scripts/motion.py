"""Time-based motion helpers for 2D, 3D and the native Blender adapter."""
from math import sin, tau

def path(a,b,u,via=None,ease=False):
    if not len(a)==len(b) or (via is not None and len(via)!=len(a)):
        raise ValueError("coordinate size mismatch")
    t=u*u*(3-2*u) if ease else u
    if via is None:return tuple(x+(y-x)*t for x,y in zip(a,b))
    return tuple((1-t)**2*x+2*t*(1-t)*c+t*t*y for x,c,y in zip(a,via,b))

def cycle(position,amplitude,frame,total,cycles=1,phase=0):
    """Add a periodic offset. Sample frame 0..total-1. Phase measured in turns."""
    if total<=0 or len(position)!=len(amplitude):raise ValueError("invalid cycle")
    scale=sin(tau*(cycles*frame/total+phase))
    return tuple(x+dx*scale for x,dx in zip(position,amplitude))

def camera(spec,u):
    eye=path(spec['from'],spec['to'],u,spec.get('via'),spec.get('ease',False))
    aim=path(spec['target'],spec.get('targetEnd',spec['target']),u,ease=spec.get('ease',False))
    return eye,aim

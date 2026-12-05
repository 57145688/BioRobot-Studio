"""Sagittal two-link leg IK and FK; millimetres, radians internally. No dynamics."""
import math

def fk(lengths, angles):
    l1,l2=lengths
    a,b=angles
    return (l1*math.sin(a),-l1*math.cos(a)),(l1*math.sin(a)+l2*math.sin(a+b),-l1*math.cos(a)-l2*math.cos(a+b))

def ik(lengths, target, bend):
    l1,l2=lengths
    x,z=target
    if not all(math.isfinite(v) for v in (l1,l2,x,z)) or min(l1,l2)<=0 or bend not in (-1,1):
        raise ValueError("invalid leg input")
    c=(x*x+z*z-l1*l1-l2*l2)/(2*l1*l2)
    if c < -1-1e-10 or c > 1+1e-10:
        raise ValueError("unreachable foot target")
    b=bend*math.acos(max(-1,min(1,c)))
    a=math.atan2(x,-z)-math.atan2(l2*math.sin(b),l1+l2*math.cos(b))
    return a,b

def pose(p, height_mm, stride_mm=0, phase=0):
    if not all(math.isfinite(v) for v in (height_mm,stride_mm,phase)) or height_mm<=0:
        raise ValueError("invalid pose")
    legs={}
    for front in (True,False):
        for left in (True,False):
            name=("F" if front else "H")+("L" if left else "R")
            x=p["axle_mm"]/2*(1 if front else -1)
            y=p["track_mm"]/2*(1 if left else -1)
            lengths=p["front_links_mm" if front else "rear_links_mm"]
            offset=phase+(0 if front==left else math.pi)
            dx=stride_mm*math.cos(offset)
            lift=max(0,math.sin(offset))*abs(stride_mm)*.4
            angles=ik(lengths,(dx,-height_mm+lift),1 if front else -1)
            knee,foot=fk(lengths,angles)
            legs[name]={"hip":[x,y,height_mm],"knee":[x+knee[0],y,height_mm+knee[1]],"foot":[x+foot[0],y,height_mm+foot[1]],"angles_rad":list(angles)}
    return {"units":"mm","scope":"kinematic pose only; no stability or collision check","legs":legs}

"""Central tactics for preset-only scrimmages. Positions expressed in metres, Y left."""
from math import atan2, sin, cos, hypot, pi

def clip(x,m):
    return min(m,max(-m,x))

def angle(a):
    return atan2(sin(a),cos(a))

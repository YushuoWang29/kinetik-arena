"""Compact single-ball ground for Webots R2025a. NUE, metres, Y up."""
from math import cos, pi, sin


HALF_X, HALF_Z = 2.7, 1.75
MOUTH, CLEARANCE = 0.78, 0.93
POST, DEPTH = 0.031, 0.46
LINE = 0.029
GRASS = "appearances/protos/textures/grass/grass_artificial_base_color.jpg"
NET = "default/worlds/textures/net.png"


def _vector(p):
    return " ".join(f"{x:.5f}".rstrip("0").rstrip(".") for x in p)


def _mesh(faces, color, texture="", uv=None):
    """One static mesh per finish. UVs share vertex ordering."""
    points, indices = [], []
    for face in faces:
        i = len(points)
        points.extend(_vector(p) for p in face)
        indices.append(" ".join(map(str, range(i, i + len(face)))) + " -1")
    surface = mapping = ""
    if texture:
        surface = f'baseColorMap ImageTexture {{ url ["../vendor/projects/{texture}"] filtering {0 if texture == NET else 3} }}'
        mapping = "texCoord TextureCoordinate { point [ " + ", ".join(map(_vector, uv)) + " ] }"
    return f"""Shape {{
  castShadows FALSE
  appearance PBRAppearance {{ baseColor {color} roughness 1 metalness 0 {surface} }}
  geometry IndexedFaceSet {{
    coord Coordinate {{ point [ {', '.join(points)} ] }}
    coordIndex [ {', '.join(indices)} ]
    {mapping}
  }}
}}"""


def _rect(x0, x1, z0, z1, y=0):
    return [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]


def _turf():
    # The same UV phase across cuts keeps individual grass fibres continuous.
    sx, sz = HALF_X + 0.13, HALF_Z + 0.12
    apron = [_rect(-4.8, -sx, -3.3, 3.3), _rect(sx, 4.8, -3.3, 3.3),
             _rect(-sx, sx, -3.3, -sz), _rect(-sx, sx, sz, 3.3)]
    strips = [[], []]
    for i in range(-5, 5):
        a, b = i * HALF_X / 5, (i + 1) * HALF_X / 5
        strips[i % 2].append(_rect(-sx if i == -5 else a, sx if i == 4 else b, -sz, sz))
    for faces, tint in zip([apron, *strips], ["0.42 0.67 0.78", "0.58 0.88 0.65", "0.71 0.99 0.74"]):
        yield _mesh(faces, tint, GRASS, [(x * 1.7, -z * 1.7) for f in faces for x, _, z in f])


def _paint():
    faces = []
    d, y = LINE / 2, 0.002

    def arc(x, z, r, start=0, sweep=2*pi, count=72, dot=False):
        def at(i, radius):
            angle = start - sweep * i / count
            return x + radius*cos(angle), y, z + radius*sin(angle)
        for i in range(count):
            inner = [(x, y, z)] if dot else [at(i+1, r-d), at(i, r-d)]
            faces.append([at(i, r+d), at(i+1, r+d), *inner])

    faces.append(_rect(-d, d, -HALF_Z, HALF_Z, y))
    arc(0, 0, 0.505)
    arc(0, 0, 0.03, count=20, dot=True)
    for side in (-1, 1):
        x, z = side * HALF_X, side * HALF_Z
        faces.append(_rect(-HALF_X-d, HALF_X+d, z-d, z+d, y))
        faces.append(_rect(x-d, x+d, -HALF_Z, HALF_Z, y))
        for depth, width in ((0.74, 1.19), (0.31, 0.92)):
            edge = x - side * depth
            faces.append(_rect(edge-d, edge+d, -width, width, y))
            for w in (-width, width):
                faces.append(_rect(min(edge, x), max(edge, x), w-d, w+d, y))
        arc(x - side*0.94, 0, 0.025, count=20, dot=True)
        for sign in (-1, 1):
            angle = (pi if side > 0 else 0) + side*sign*pi/4
            arc(x, sign*HALF_Z, 0.145, angle+pi/4, pi/2, 14)
    return _mesh(faces, "0.96 0.99 0.95")


def _goal(side):
    x, end = side*HALF_X, side*(HALF_X + DEPTH)
    z, h = MOUTH + POST, CLEARANCE + POST
    bodies, hitboxes, nets, uv = [], [], [], []

    def frame(pos, geometry, rotation="0 1 0 0", color="0.96 0.98 1", collision=True):
        pose = f"translation {_vector(pos)} rotation {rotation}"
        bodies.append(f"""Pose {{ {pose} children [
          Shape {{ appearance PBRAppearance {{ baseColor {color} metalness 0 roughness 0.47 }}
                   geometry {geometry} }}
        ] }}""")
        if collision:
            hitboxes.append(f"Pose {{ {pose} children [ {geometry} ] }}")

    def net(points, u, v, pos, size):
        # Use both windings, as in the built-in RobocupGoal mesh.
        coords = [(0, 0), (u, 0), (u, v), (0, v)]
        nets.extend((points, points[::-1]))
        uv.extend(coords + coords[::-1])
        hitboxes.append(f"Pose {{ translation {_vector(pos)} children [ Box {{ size {_vector(size)} }} ] }}")

    frame((x, h, 0), f"Capsule {{ radius {POST} height {2*z} }}")
    for p in (-z, z):
        frame((x, h/2, p), f"Cylinder {{ radius {POST} height {h} }}", "1 0 0 -1.57079633")
        frame((end, h/2, p), f"Box {{ size 0.018 {h} 0.018 }}", color="0.54 0.63 0.69", collision=False)
        for top in (0.015, h):
            frame(((x+end)/2, top, p), f"Box {{ size {DEPTH} 0.018 0.018 }}", collision=False)
        net([(x, 0, p), (end, 0, p), (end, h, p), (x, h, p)],
            6, 13, ((x+end)/2, h/2, p), (DEPTH, h, 0.018))
    net([(end, 0, -z), (end, 0, z), (end, h, z), (end, h, -z)],
        22, 13, (end, h/2, 0), (0.018, h, 2*z))
    net([(x, h, -z), (x, h, z), (end, h, z), (end, h, -z)],
        22, 6, ((x+end)/2, h, 0), (DEPTH, 0.018, 2*z))
    bodies.append(_mesh(nets, "0.78 0.88 0.95", NET, uv))
    return f"""Solid {{
  name "goal {'west' if side < 0 else 'east'}"
  children [ {' '.join(bodies)} ]
  boundingObject Group {{ children [ {' '.join(hitboxes)} ] }}
}}"""


def pitch():
    """Insert into the staged worlds/ directory. Only the plane and goals collide."""
    return f"""DEF PITCH Solid {{
  name "KINETIK pitch"
  contactMaterial "grass"
  children [
    {chr(10).join(_turf())}
    {_paint()}
  ]
  boundingObject Pose {{
    rotation 1 0 0 -1.570796326795
    children [ Plane {{ size 9.6 6.6 }} ]
  }}
}}
{_goal(-1)}
{_goal(1)}
"""

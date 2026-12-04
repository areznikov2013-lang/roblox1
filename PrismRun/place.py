"""Small Roblox XML writer. All geometry is made of editable Studio objects."""
from itertools import count
from math import cos, sin, sqrt
from xml.etree import ElementTree as ET

ids = count(1)
I = (1, 0, 0, 0, 1, 0, 0, 0, 1)
UP = (0, 1, 0)
MATERIAL = dict(stone=816, marble=784, slate=800, sandstone=912, metal=1088,
                wood=512, grass=1280, leafy=1284, basalt=788, ice=1536,
                smooth=272, neon=288, sand=1296, concrete=816, cobble=880)


def property_(obj, kind, name, value):
    element = ET.SubElement(obj.find("Properties"), kind, name=name)
    element.text = str(value).lower() if isinstance(value, bool) else str(value)
    return element


def item(parent, cls, name):
    node = ET.SubElement(parent, "Item", {"class": cls, "referent": f"RBX{next(ids)}"})
    ET.SubElement(node, "Properties")
    property_(node, "string", "Name", name)
    return node


def vector_property(obj, kind, name, keys, values):
    el = ET.SubElement(obj.find("Properties"), kind, name=name)
    for k, v in zip(keys, values):
        ET.SubElement(el, k).text = f"{v:.8g}"


def channels(color):
    return tuple(int(color[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb(obj, name, color):
    vector_property(obj, "Color3", name, "RGB", channels(color))


def cframe(obj, name, pos, rot=I):
    keys = ["X", "Y", "Z"] + [f"R{i}{j}" for i in range(3) for j in range(3)]
    vector_property(obj, "CoordinateFrame", name, keys, (*pos, *rot))


def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def scale(a, k): return tuple(x * k for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def unit(a): return scale(a, 1 / sqrt(dot(a, a)))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def middle(a, b): return scale(add(a, b), .5)
def basis(x, y, z): return tuple(v for row in zip(x, y, z) for v in row)


def axis_frame(direction):
    x = unit(direction)
    other = UP if abs(x[1]) < .90 else (0, 0, 1)
    z = unit(cross(x, other))
    return basis(x, cross(z, x), z)


def part(g, name, pos, size, color, mat="stone", rot=I, shape="box", solid=False, alpha=0):
    cls = {"wedge": "WedgePart", "spawn": "SpawnLocation"}.get(shape, "Part")
    node = item(g, cls, name)
    cframe(node, "CFrame", pos, rot)
    vector_property(node, "Vector3", "size", "XYZ", size)
    property_(node, "Color3uint8", "Color3uint8", 0xff000000 | int(color, 16))
    property_(node, "token", "Material", MATERIAL[mat])
    property_(node, "bool", "Anchored", True)
    property_(node, "bool", "CanCollide", solid)
    property_(node, "bool", "CanTouch", False)
    property_(node, "bool", "CanQuery", solid)
    property_(node, "bool", "CastShadow", alpha < 1 and mat != "neon")
    property_(node, "token", "TopSurface", 0)
    property_(node, "token", "BottomSurface", 0)
    if alpha:
        property_(node, "float", "Transparency", alpha)
    if cls == "Part":
        property_(node, "token", "shape", {"box": 1, "ball": 0, "round": 2}[shape])
    return node


class Frame:
    """A horizontal frame with local z pointing out of the plaza or toward a wall."""
    def __init__(self, x=0, z=0, angle=0):
        self.x, self.z, self.angle = x, z, angle
        self.c, self.s = cos(angle), sin(angle)

    def at(self, x, y, z):
        return self.x + self.c*x + self.s*z, y, self.z - self.s*x + self.c*z

    def offset(self, x, z, angle=0):
        px, _, pz = self.at(x, 0, z)
        return Frame(px, pz, self.angle + angle)

    def box(self, g, name, x, y, z, w, h, d, col, mat="stone", solid=False, alpha=0):
        rot = (self.c, 0, self.s, 0, 1, 0, -self.s, 0, self.c)
        return part(g, name, self.at(x, y, z), (w, h, d), col, mat, rot, solid=solid, alpha=alpha)

    def disc(self, g, name, x, y, z, r, h, col, mat="stone", solid=False):
        return part(g, name, self.at(x, y, z), (h, 2*r, 2*r), col, mat,
                    axis_frame(UP), "round", solid)

    def oval(self, g, name, x, y, z, w, h, d, col, mat="smooth", solid=False):
        rot = (self.c, 0, self.s, 0, 1, 0, -self.s, 0, self.c)
        return part(g, name, self.at(x, y, z), (w, h, d), col, mat, rot, "ball", solid)

    def rod(self, g, name, a, b, diameter, color, mat="wood", solid=False):
        p, q = self.at(*a), self.at(*b)
        line = sub(q, p)
        return part(g, name, middle(p, q), (sqrt(dot(line, line)), diameter, diameter),
                    color, mat, axis_frame(line), "round", solid)


def triangle(g, name, a, b, c, color, mat):
    """Split a triangular face at the altitude of its longest edge."""
    a, b, c = max(((a,b,c), (b,c,a), (c,a,b)), key=lambda t: dot(sub(t[2],t[1]), sub(t[2],t[1])))
    ab, ac, bc = sub(b,a), sub(c,a), sub(c,b)
    right = unit(cross(ac, ab))
    back = unit(bc)
    up = cross(back, right)
    height = abs(dot(ab, up))
    for endpoint, edge, sign in ((b, ab, 1), (c, ac, -1)):
        width = abs(dot(edge, back))
        if width > .045 and height > .045:
            part(g, name, middle(a, endpoint), (.05, height, width), color, mat,
                 basis(scale(right,sign), up, scale(back,sign)), "wedge")


def attachment(parent, name, local_pos, tangent):
    a = item(parent, "Attachment", name)
    cframe(a, "CFrame", local_pos, axis_frame(tangent))
    return a


def beam(g, name, a, b, palette, widths, curves, opacity, glitter=False):
    obj = item(g, "Beam", name)
    for key, target in (("Attachment0", a), ("Attachment1", b)):
        property_(obj, "Ref", key, target.get("referent"))
    for key, val in zip(("Width0","Width1","CurveSize0","CurveSize1"), (*widths,*curves)):
        property_(obj, "float", key, val)
    property_(obj, "bool", "FaceCamera", True)
    property_(obj, "int", "Segments", 20)
    property_(obj, "float", "LightEmission", .69 if glitter else .30)
    stops = []
    for t, color in zip((0, .48, 1), palette):
        stops.extend((t, *channels(color), 0))
    property_(obj, "ColorSequence", "Color", " ".join(f"{n:.5g}" for n in stops))
    property_(obj, "NumberSequence", "Transparency", f"0 {opacity} 0 1 {opacity + .07} 0")
    if glitter:
        tex = ET.SubElement(obj.find("Properties"), "Content", name="Texture")
        ET.SubElement(tex, "url").text = "rbxasset://textures/particles/sparkles_main.dds"
        property_(obj, "float", "TextureLength", 1.8)
        property_(obj, "float", "TextureSpeed", 1.7)
        property_(obj, "float", "ZOffset", .055)
    return obj

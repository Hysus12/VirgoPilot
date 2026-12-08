"""Geometry model over a raw KiCad .kicad_pcb parsed with sexp."""
import math
import sys

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexp
from sexp import Sym, tag, child, children, val


def load(path):
    return sexp.parse(open(path, encoding='utf-8').read())


def save(node, path):
    open(path, 'w', encoding='utf-8', newline='\n').write(sexp.dump(node))


def rot(x, y, deg):
    if deg == 0:
        return x, y
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    # KiCad footprint rotation: counter-clockwise in screen coords => y inverted
    return x * c + y * s, -x * s + y * c


class Pad:
    __slots__ = ('fp', 'num', 'ptype', 'shape', 'x', 'y', 'ang', 'w', 'h',
                 'layers', 'net', 'drill', 'drill_h', 'roundrect_r', 'node',
                 'primitives')

    def copper_layers(self, layer_names):
        out = []
        for l in self.layers:
            if l == '*.Cu':
                out.extend(layer_names)
            elif l.endswith('.Cu'):
                out.append(l)
        return out

    def local(self, px, py):
        """world point -> pad local frame"""
        dx, dy = px - self.x, py - self.y
        return rot(dx, dy, -self.ang)

    def dist_to_edge(self, px, py):
        """Signed distance from world point to pad copper outline.
        Negative = inside. Approximate for custom shapes (uses bbox of size)."""
        lx, ly = self.local(px, py)
        hw, hh = self.w / 2.0, self.h / 2.0
        if self.shape in ('circle',):
            return math.hypot(lx, ly) - hw
        if self.shape == 'oval':
            # stadium
            if hw >= hh:
                a = max(0.0, abs(lx) - (hw - hh))
                return math.hypot(a, ly) - hh
            b = max(0.0, abs(ly) - (hh - hw))
            return math.hypot(lx, b) - hw
        # rect / roundrect / trapezoid / custom -> rounded rect
        r = 0.0
        if self.shape == 'roundrect' and self.roundrect_r:
            r = self.roundrect_r * min(self.w, self.h)
        ax = abs(lx) - (hw - r)
        ay = abs(ly) - (hh - r)
        if ax <= 0 and ay <= 0:
            return max(ax, ay) - r
        ax = max(ax, 0.0)
        ay = max(ay, 0.0)
        return math.hypot(ax, ay) - r


class Via:
    __slots__ = ('x', 'y', 'size', 'drill', 'layers', 'net', 'node', 'uuid', 'vtype')


class Seg:
    __slots__ = ('x1', 'y1', 'x2', 'y2', 'width', 'layer', 'net', 'node', 'uuid')

    def length(self):
        return math.hypot(self.x2 - self.x1, self.y2 - self.y1)


class Board:
    def __init__(self, path):
        self.path = path
        self.root = load(path)
        self.layer_names = []
        ln = child(self.root, 'layers')
        for c in ln:
            if isinstance(c, list) and len(c) >= 2 and str(c[1]).endswith('.Cu'):
                self.layer_names.append(str(c[1]))
        self.nets = {}
        for n in children(self.root, 'net'):
            self.nets[int(n[1])] = str(n[2]) if len(n) > 2 else ''
        self.footprints = []
        self.pads = []
        self.vias = []
        self.segs = []
        self._index()

    def _index(self):
        for fp in children(self.root, 'footprint'):
            at = child(fp, 'at')
            fx, fy = float(at[1]), float(at[2])
            fang = float(at[3]) if len(at) > 3 else 0.0
            ref = ''
            for p in children(fp, 'property'):
                if len(p) > 2 and str(p[1]) == 'Reference':
                    ref = str(p[2])
            self.footprints.append((ref, fx, fy, fang, fp))
            for pad in children(fp, 'pad'):
                P = Pad()
                P.node = pad
                P.fp = ref
                P.num = str(pad[1])
                P.ptype = str(pad[2])
                P.shape = str(pad[3])
                pat = child(pad, 'at')
                px, py = float(pat[1]), float(pat[2])
                # KiCad stores the pad angle ABSOLUTE (already includes the
                # footprint orientation); do not add fang a second time.
                pang = float(pat[3]) if len(pat) > 3 else fang
                wx, wy = rot(px, py, fang)
                P.x, P.y = fx + wx, fy + wy
                P.ang = pang
                sz = child(pad, 'size')
                P.w, P.h = float(sz[1]), float(sz[2])
                dr = child(pad, 'drill')
                P.drill = None
                P.drill_h = None
                if dr is not None:
                    nums = [c for c in dr[1:] if not isinstance(c, list)
                            and str(c) not in ('oval', 'offset')]
                    if str(dr[1]) == 'oval':
                        P.drill = float(nums[0])
                        P.drill_h = float(nums[1])
                    elif nums:
                        P.drill = float(nums[0])
                        P.drill_h = float(nums[0])
                ly = child(pad, 'layers')
                P.layers = [str(x) for x in ly[1:]] if ly else []
                nn = child(pad, 'net')
                P.net = int(nn[1]) if nn else 0
                rr = child(pad, 'roundrect_rratio')
                P.roundrect_r = float(rr[1]) if rr else 0.0
                P.primitives = child(pad, 'primitives')
                self.pads.append(P)
        for v in children(self.root, 'via'):
            V = Via()
            V.node = v
            at = child(v, 'at')
            V.x, V.y = float(at[1]), float(at[2])
            V.size = float(val(v, 'size', 1, 0.6))
            V.drill = float(val(v, 'drill', 1, 0.3))
            ly = child(v, 'layers')
            V.layers = [str(x) for x in ly[1:]] if ly else []
            V.net = int(val(v, 'net', 1, 0))
            V.uuid = str(val(v, 'uuid', 1, ''))
            V.vtype = 'through'
            for c in v[1:]:
                if isinstance(c, Sym) and str(c) in ('blind', 'micro'):
                    V.vtype = str(c)
            self.vias.append(V)
        for s in children(self.root, 'segment'):
            S = Seg()
            S.node = s
            a = child(s, 'start')
            b = child(s, 'end')
            S.x1, S.y1 = float(a[1]), float(a[2])
            S.x2, S.y2 = float(b[1]), float(b[2])
            S.width = float(val(s, 'width', 1, 0.15))
            S.layer = str(val(s, 'layer', 1, ''))
            S.net = int(val(s, 'net', 1, 0))
            S.uuid = str(val(s, 'uuid', 1, ''))
            self.segs.append(S)

    def netname(self, n):
        return self.nets.get(n, '?')


def seg_point_dist(x1, y1, x2, y2, px, py):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - x1, py - y1), 0.0
    t = ((px - x1) * dx + (py - y1) * dy) / L2
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy)), t

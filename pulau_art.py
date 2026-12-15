"""Art for Semesta Sejengkal: a low-poly miniature island and chibi villagers.

Pure Pillow. The island is drawn once, supersampled, as a faceted heightfield lit from the upper
left, sitting on a wooden board like a tabletop model. Villagers are small sprites drawn at 4x and
cached, so a frame only pastes them.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

import pulau_sim as ps

TW, TH, HZ = 120, 60, 38          # final px: tile width, tile height, px per elevation unit
SS = 2                            # supersampling for the base image
PAD_X, PAD_Y = 300, 520
BOARD = 1.3                       # board depth below the water surface
CREAM = (246, 241, 230)
WOOD = (182, 132, 88)

LIGHT = (-0.55, -0.35, 0.76)      # grid i, grid j, up


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mixc(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def _norm(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / n for x in v)


L = _norm(LIGHT)


class Iso:
    """Grid (i, j, elevation) -> base image px (final scale)."""

    def __init__(self, st):
        self.e = st["world"]["elev"]
        self.k = st["world"]["kind"]
        self.ox = PAD_X + ps.N * TW / 2
        self.oy = PAD_Y

    def elev(self, x, y, water=True):
        x = max(0.0, min(ps.N - 1e-6, x))
        y = max(0.0, min(ps.N - 1e-6, y))
        i, j = int(x), int(y)
        fx, fy = x - i, y - j
        e = self.e
        v = (e[i][j] * (1 - fx) * (1 - fy) + e[i + 1][j] * fx * (1 - fy) + e[i][j + 1] * (1 - fx) * fy
             + e[i + 1][j + 1] * fx * fy)
        return max(0.0, v) if water else v

    def lvl(self, i, j):          # kept for older callers: ground height under tile coords
        return self.elev(i + 0.5, j + 0.5)

    def p(self, i, j, z=None):
        if z is None:
            z = self.elev(i, j)
        return self.ox + (i - j) * TW / 2, self.oy + (i + j) * TH / 2 - z * HZ

    def size(self):
        return int(PAD_X * 2 + ps.N * TW), int(PAD_Y * 2 + ps.N * TH)


# ----------------------------------------------------------------------------- colours
GRASS = (132, 196, 96)
GRASS_DK = (108, 176, 82)
FOREST = (96, 164, 78)
SAND = (240, 220, 168)
SAND_WET = (214, 196, 150)
ROCK = (196, 186, 160)
HILL = (128, 188, 98)
PADDY = (186, 220, 84)
PADDY_DRY = (196, 200, 110)
SHALLOW = (120, 214, 222)
DEEP = (58, 146, 206)


def ground_colour(kind, z, rnd):
    if z < 0.22:
        c = mixc(SAND_WET, SAND, (z - 0.02) / 0.15)
    elif kind == "sawah":
        c = PADDY
    elif kind == "hutan":
        c = FOREST
    elif kind in ("bukit", "mata_air") or z > 1.0:
        c = mixc(HILL, ROCK, (z - 1.2) / 1.6)
    elif z < 0.32:
        c = mixc(SAND, GRASS, (z - 0.22) / 0.1)
    else:
        c = GRASS
    j = rnd.uniform(-0.035, 0.035)
    return shade(c, 1 + j)


def _lit(c, n):
    d = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
    return shade(c, 0.74 + 0.36 * max(0.0, d))


def _clip(tri, keep_above):
    """Clip a 3D polygon against z = 0."""
    out = []
    for k in range(len(tri)):
        a, b = tri[k], tri[(k + 1) % len(tri)]
        ina = a[2] >= 0 if keep_above else a[2] < 0
        inb = b[2] >= 0 if keep_above else b[2] < 0
        if ina:
            out.append(a)
        if ina != inb:
            t = a[2] / (a[2] - b[2])
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0))
    return out


# ----------------------------------------------------------------------------- objects (drawn supersampled)
class Canvas:
    def __init__(self, iso, img):
        self.iso, self.img = iso, img
        self.d = ImageDraw.Draw(img, "RGBA")

    def P(self, i, j, z):
        x, y = self.iso.p(i, j, z)
        return x * SS, y * SS

    def poly(self, pts3, fill):
        self.d.polygon([self.P(*p) for p in pts3], fill=fill)

    def shadow(self, i, j, z, rx, ry, a=60):
        cx, cy = self.P(i + rx * 0.35, j + rx * 0.1, z)
        w, h = rx * TW * SS * 0.75, ry * TH * SS * 0.75
        self.d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(40, 60, 20, a))


def _box(cv, i, j, w, dd, h, col, z0, top=True):
    a0, a1, b0, b1 = i - w / 2, i + w / 2, j - dd / 2, j + dd / 2
    cv.poly([(a1, b0, z0 + h), (a1, b1, z0 + h), (a1, b1, z0), (a1, b0, z0)], shade(col, 0.72))
    cv.poly([(a0, b1, z0 + h), (a1, b1, z0 + h), (a1, b1, z0), (a0, b1, z0)], shade(col, 0.9))
    if top:
        cv.poly([(a0, b0, z0 + h), (a1, b0, z0 + h), (a1, b1, z0 + h), (a0, b1, z0 + h)], shade(col, 1.06))


def tree_round(cv, i, j, s, col, rnd):
    z = cv.iso.elev(i, j)
    cv.shadow(i, j, z, 0.42 * s, 0.42 * s, 55)
    _box(cv, i, j, 0.09 * s, 0.09 * s, 0.55 * s, (122, 86, 56), z)
    for k, (dz, r, dx) in enumerate(((0.95, 0.34, 0.0), (1.35, 0.27, 0.06), (1.68, 0.18, -0.03))):
        cx, cy = cv.P(i + dx * s, j - dx * s, z + dz * s)
        R = r * s * TW * SS * 0.62
        pts = [(cx + R * math.cos(a * math.tau / 7 + 0.3), cy + R * 0.92 * math.sin(a * math.tau / 7 + 0.3))
               for a in range(7)]
        cv.d.polygon(pts, fill=shade(col, 0.78))
        lit = [p for p in pts if p[0] <= cx + R * 0.25] + [(cx + R * 0.15, cy + R * 0.1)]
        cv.d.polygon([pts[3], pts[4], pts[5], pts[6], (cx + R * 0.1, cy + R * 0.05)], fill=shade(col, 1.0))
        cv.d.polygon([pts[4], pts[5], (cx - R * 0.1, cy - R * 0.3)], fill=shade(col, 1.16))


def tree_pine(cv, i, j, s, col):
    z = cv.iso.elev(i, j)
    cv.shadow(i, j, z, 0.3 * s, 0.3 * s, 55)
    _box(cv, i, j, 0.08 * s, 0.08 * s, 0.4 * s, (110, 78, 50), z)
    for k, (z0, z1, r) in enumerate(((0.35, 1.5, 0.3), (0.95, 2.05, 0.22))):
        top = cv.P(i, j, z + z1 * s)
        l, f, r_ = cv.P(i - r * s, j + r * s, z + z0 * s), cv.P(i + r * s, j + r * s, z + z0 * s), cv.P(i + r * s, j - r * s, z + z0 * s)
        cv.d.polygon([top, l, f], fill=shade(col, 1.05))
        cv.d.polygon([top, f, r_], fill=shade(col, 0.74))


def palm(cv, i, j, rnd):
    z = cv.iso.elev(i, j)
    cv.shadow(i, j, z, 0.4, 0.3, 45)
    lean = rnd.uniform(-0.25, 0.25)
    pts = [cv.P(i + lean * t * t, j - lean * 0.3 * t * t, z + 2.4 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    cv.d.line(pts, fill=(150, 110, 70), width=int(5 * SS), joint="curve")
    top = pts[-1]
    for a in range(7):
        ang = a / 7 * math.tau + 0.2
        L_ = 0.55 * TW * SS
        tip = (top[0] + math.cos(ang) * L_ * 0.5, top[1] + math.sin(ang) * L_ * 0.22 + L_ * 0.12)
        mid = (top[0] + math.cos(ang) * L_ * 0.28, top[1] + math.sin(ang) * L_ * 0.12 - L_ * 0.04)
        cv.d.polygon([top, mid, tip, (mid[0], mid[1] + L_ * 0.07)], fill=(64, 156, 76) if a % 2 else (48, 132, 62))


def house(cv, i, j, wall, roof, rnd, stilt=False, big=1.0):
    z = cv.iso.elev(i, j)
    w, dd = 0.62 * big, 0.5 * big
    cv.shadow(i + 0.1, j + 0.05, z, 0.55 * big, 0.4 * big, 60)
    z0 = z
    if stilt:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            _box(cv, i + a * w * 0.4, j + b * dd * 0.4, 0.05, 0.05, 0.35, (120, 90, 60), z, top=False)
        z0 = z + 0.35
    h = 0.62 * big
    _box(cv, i, j, w, dd, h, wall, z0, top=False)
    a0, a1, b0, b1 = i - w / 2, i + w / 2, j - dd / 2, j + dd / 2
    # door and window on the two visible walls
    cv.poly([(a1, j - 0.08, z0 + 0.36 * big), (a1, j + 0.08, z0 + 0.36 * big), (a1, j + 0.08, z0), (a1, j - 0.08, z0)],
            (110, 72, 46))
    cv.poly([(i - 0.12, b1, z0 + 0.45 * big), (i + 0.08, b1, z0 + 0.45 * big), (i + 0.08, b1, z0 + 0.27 * big),
             (i - 0.12, b1, z0 + 0.27 * big)], (90, 120, 150))
    o = 0.1
    top = z0 + h
    rh = 0.42 * big
    r0, r1 = (a0 - o, (b0 + b1) / 2, top + rh), (a1 + o, (b0 + b1) / 2, top + rh)
    cv.poly([(a0 - o, b0 - o, top - 0.04), (a1 + o, b0 - o, top - 0.04), r1, r0], shade(roof, 1.12))
    cv.poly([(a0 - o, b1 + o, top - 0.04), (a1 + o, b1 + o, top - 0.04), r1, r0], shade(roof, 0.88))
    cv.poly([(a1 + o, b0 - o, top - 0.04), (a1 + o, b1 + o, top - 0.04), r1], shade(roof, 0.7))
    cv.d.line([cv.P(*r0), cv.P(*r1)], fill=shade(roof, 0.6), width=SS * 2)


def lumbung(cv, i, j):
    z = cv.iso.elev(i, j)
    cv.shadow(i, j, z, 0.6, 0.5, 60)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        _box(cv, i + a * 0.22, j + b * 0.22, 0.06, 0.06, 0.45, (110, 80, 50), z, top=False)
    _box(cv, i, j, 0.56, 0.56, 0.45, (196, 150, 96), z + 0.45, top=False)
    top = z + 0.9
    apex = (i, j, top + 0.95)
    for (p, q, f) in (((i - 0.4, j + 0.4), (i + 0.4, j + 0.4), 0.9), ((i + 0.4, j - 0.4), (i + 0.4, j + 0.4), 0.72),
                      ((i - 0.4, j - 0.4), (i + 0.4, j - 0.4), 1.1)):
        cv.poly([(p[0], p[1], top - 0.05), (q[0], q[1], top - 0.05), apex], shade((176, 120, 70), f))


def boat(cv, i, j, rnd):
    z = 0.02
    col = rnd.choice([(214, 96, 70), (240, 190, 60), (70, 150, 210)])
    cv.d.ellipse([*cv.P(i - 0.45, j - 0.05, 0), *cv.P(i + 0.5, j + 0.12, 0)], fill=(255, 255, 255, 70))
    cv.poly([(i - 0.38, j + 0.12, z), (i + 0.38, j + 0.12, z), (i + 0.5, j, z + 0.2), (i + 0.38, j + 0.12, z + 0.2),
             (i - 0.38, j + 0.12, z + 0.2)], shade(col, 0.8))
    cv.poly([(i - 0.38, j - 0.12, z + 0.2), (i + 0.38, j - 0.12, z + 0.2), (i + 0.5, j, z + 0.22),
             (i + 0.38, j + 0.12, z + 0.2), (i - 0.38, j + 0.12, z + 0.2)], shade(col, 1.05))
    cv.d.line([cv.P(i, j, z + 0.2), cv.P(i, j, z + 1.5)], fill=(90, 70, 50), width=SS * 3)
    cv.poly([(i, j, z + 1.45), (i, j, z + 0.4), (i + 0.32, j, z + 0.5)], (252, 250, 242))


def market(cv, i, j):
    z = cv.iso.elev(i, j)
    for k, (di, dj, col) in enumerate(((-0.35, -0.2, (232, 110, 80)), (0.3, -0.25, (240, 190, 60)),
                                        (0.0, 0.35, (90, 170, 220)))):
        a, b = i + di, j + dj
        cv.shadow(a, b, z, 0.35, 0.3, 50)
        for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            _box(cv, a + p * 0.17, b + q * 0.17, 0.04, 0.04, 0.5, (120, 90, 60), z, top=False)
        _box(cv, a, b, 0.32, 0.32, 0.12, (196, 160, 110), z + 0.2)
        apex = (a, b, z + 0.85)
        cv.poly([(a - 0.24, b + 0.24, z + 0.5), (a + 0.24, b + 0.24, z + 0.5), apex], shade(col, 0.92))
        cv.poly([(a + 0.24, b - 0.24, z + 0.5), (a + 0.24, b + 0.24, z + 0.5), apex], shade(col, 0.74))
        cv.poly([(a - 0.24, b - 0.24, z + 0.5), (a + 0.24, b - 0.24, z + 0.5), apex], shade(col, 1.1))


def rock(cv, i, j, s):
    z = cv.iso.elev(i, j)
    _box(cv, i, j, 0.22 * s, 0.2 * s, 0.14 * s, (150, 148, 140), z)


def spring_pond(cv, i, j):
    z = cv.iso.elev(i, j) + 0.02
    def ring(r, zz, n=24, sq=1.0):
        return [cv.P(i + r * math.cos(k * math.tau / n), j + r * sq * math.sin(k * math.tau / n), zz) for k in range(n)]
    cv.d.polygon(ring(1.45, z), fill=(150, 146, 136))
    cv.d.polygon(ring(1.25, z + 0.01), fill=(64, 150, 214))
    cv.d.polygon(ring(1.0, z + 0.02), fill=(96, 186, 236))
    cv.d.polygon(ring(0.55, z + 0.03), fill=(130, 206, 244))
    hx, hy = cv.P(i - 0.35, j - 0.3, z + 0.04)
    cv.d.ellipse((hx - 22 * SS, hy - 6 * SS, hx + 22 * SS, hy + 6 * SS), fill=(230, 248, 255, 200))
    rnd = random.Random(5)
    for k in range(13):
        a = k * math.tau / 13 + 0.2
        r = 1.45 + rnd.uniform(-0.05, 0.08)
        rock(cv, i + r * math.cos(a), j + r * math.sin(a), rnd.uniform(1.0, 1.6))


# ----------------------------------------------------------------------------- island
def build_island(st):
    iso = Iso(st)
    w, h = iso.size()
    img = Image.new("RGB", (w * SS, h * SS), CREAM)
    cv = Canvas(iso, img)
    N = ps.N
    E = st["world"]["elev"]
    K = st["world"]["kind"]
    rnd = random.Random(st["seed"] * 3 + 1)
    # table shadow under the board
    sh = Image.new("L", (w // 4, h // 4), 0)
    corners = [iso.p(0, 0, -BOARD), iso.p(N, 0, -BOARD), iso.p(N, N, -BOARD), iso.p(0, N, -BOARD)]
    ImageDraw.Draw(sh).polygon([(x / 4 + 10, y / 4 + 22) for x, y in corners], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(14)).resize(img.size)
    img.paste(Image.new("RGB", img.size, (150, 128, 96)), (0, 0), sh)
    # board sides (wood) and the sea's glass edge
    cv.poly([(N, 0, -BOARD), (N, N, -BOARD), (N, N, -0.25), (N, 0, -0.25)], shade(WOOD, 0.72))
    cv.poly([(0, N, -BOARD), (N, N, -BOARD), (N, N, -0.25), (0, N, -0.25)], shade(WOOD, 0.9))
    cv.poly([(N, 0, -0.25), (N, N, -0.25), (N, N, 0), (N, 0, 0)], (70, 150, 196))
    cv.poly([(0, N, -0.25), (N, N, -0.25), (N, N, 0), (0, N, 0)], (92, 172, 214))
    # water: depth tint per cell on its own layer, blurred so the shallows fade smoothly
    wl = Image.new("RGB", img.size, DEEP)
    wc = Canvas(iso, wl)
    for s in range(2 * N - 1):
        for i in range(max(0, s - N + 1), min(N, s + 1)):
            j = s - i
            c4 = [(i, j, E[i][j]), (i + 1, j, E[i + 1][j]), (i + 1, j + 1, E[i + 1][j + 1]), (i, j + 1, E[i][j + 1])]
            depth = -sum(p[2] for p in c4) / 4
            col = mixc(SHALLOW, DEEP, (depth + 0.1) / 0.9) if min(p[2] for p in c4) < 0 else SHALLOW
            wc.poly([(p[0], p[1], 0) for p in c4], col)
    wl = wl.resize((w // 4, h // 4)).filter(ImageFilter.GaussianBlur(TW / 16)).resize(img.size, Image.BILINEAR)
    sea = Image.new("L", img.size, 0)
    ImageDraw.Draw(sea).polygon([cv.P(0, 0, 0), cv.P(N, 0, 0), cv.P(N, N, 0), cv.P(0, N, 0)], fill=255)
    img.paste(wl, (0, 0), sea)
    for s in range(2 * N - 1):
        for i in range(max(0, s - N + 1), min(N, s + 1)):
            j = s - i
            a, b, c, d = (i, j, E[i][j]), (i + 1, j, E[i + 1][j]), (i + 1, j + 1, E[i + 1][j + 1]), (i, j + 1, E[i][j + 1])
            if max(a[2], b[2], c[2], d[2]) < 0:
                continue
            kind = K[i][j]
            for tri in ((a, b, c), (a, c, d)) if (i + j) % 2 == 0 else ((a, b, d), (b, c, d)):
                part = _clip(list(tri), True)
                if len(part) < 3:
                    continue
                u = [tri[1][q] - tri[0][q] for q in range(3)]
                v = [tri[2][q] - tri[0][q] for q in range(3)]
                u[2] *= 1.6
                v[2] *= 1.6
                n = _norm((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]))
                if n[2] < 0:
                    n = (-n[0], -n[1], -n[2])
                zc = sum(p[2] for p in tri) / 3
                col = _lit(ground_colour(kind, zc, rnd), n)
                cv.poly(part, col)
                if min(p[2] for p in tri) < 0 <= max(p[2] for p in tri):
                    # foam where the land meets the sea
                    edge = [p for p in part if abs(p[2]) < 1e-6]
                    if len(edge) >= 2:
                        cv.d.line([cv.P(*edge[0]), cv.P(*edge[1])], fill=(255, 255, 255, 170), width=SS * 3)
            if kind == "sawah":
                z = (a[2] + b[2] + c[2] + d[2]) / 4 + 0.01
                for t in (0.2, 0.4, 0.6, 0.8):
                    cv.d.line([cv.P(i + t, j + 0.06, z), cv.P(i + t, j + 0.94, z)], fill=(120, 178, 60, 230), width=SS * 3)
                cv.d.line([cv.P(i, j + 1, z), cv.P(i + 1, j + 1, z)], fill=(186, 168, 112, 220), width=SS * 3)
                cv.d.line([cv.P(i + 1, j, z), cv.P(i + 1, j + 1, z)], fill=(186, 168, 112, 220), width=SS * 3)
    # objects, sorted back to front
    objs = []
    for i in range(N):
        for j in range(N):
            k = K[i][j]
            ci, cj = i + 0.5 + rnd.uniform(-0.2, 0.2), j + 0.5 + rnd.uniform(-0.2, 0.2)
            if k == "hutan":
                objs.append((ci + cj, "tree", ci, cj))
                if rnd.random() < 0.5:
                    a, b = i + rnd.uniform(0.1, 0.9), j + rnd.uniform(0.1, 0.9)
                    objs.append((a + b, "tree", a, b))
            elif k == "bukit" and rnd.random() < 0.3:
                objs.append((ci + cj, "pine", ci, cj))
            elif k == "rumput" and rnd.random() < 0.06:
                objs.append((ci + cj, "tree", ci, cj))
            elif k == "bukit" and rnd.random() < 0.08:
                objs.append((ci + cj, "rock", ci, cj))
    for kk, info in ps.KAMPUNG.items():
        hi, hj = info["home"]
        rr = random.Random(len(kk) * 17)
        n = 11
        for m in range(n):
            a = m / n * math.tau + rr.uniform(-0.15, 0.15)
            r = 2.3 + rr.uniform(-0.4, 0.9)
            x, y = hi + 0.5 + r * math.cos(a), hj + 0.5 + r * math.sin(a)
            objs.append((x + y, "house_" + kk, x, y))
    hi, hj = ps.KAMPUNG["sawah"]["home"]
    objs.append((hi + hj + 1, "lumbung", hi + 0.5, hj + 0.5))
    for t in ps.coast_tiles(st["world"], ps.KAMPUNG["pantai"]["home"], 9)[::3]:
        objs.append((t[0] + t[1] + 1, "palm", t[0] + 0.5, t[1] + 0.5))
    pi, pj = ps.KAMPUNG["pantai"]["home"]
    for a in range(N):
        for b in range(N):
            if K[a][b] == "laut" and E[a][b] > -0.6 and 4 < math.hypot(a - pi, b - pj) < 8 and rnd.random() < 0.12:
                objs.append((a + b, "boat", a + 0.5, b + 0.5))
    mi, mj = ps.MARKET
    objs.append((mi + mj + 1, "pasar", mi + 0.5, mj + 0.5))
    si, sj = ps.SPRING
    spring_pond(cv, si + 0.5, sj + 0.5)
    for _, kind, i, j in sorted(objs, key=lambda o: o[0]):
        if math.hypot(i - si - 0.5, j - sj - 0.5) < 1.9 and kind in ("tree", "pine", "rock"):
            continue
        if kind == "tree":
            tree_round(cv, i, j, rnd.uniform(0.85, 1.15), rnd.choice([(76, 160, 78), (92, 174, 84), (64, 146, 72)]), rnd)
        elif kind == "pine":
            tree_pine(cv, i, j, rnd.uniform(0.8, 1.1), rnd.choice([(52, 128, 76), (64, 140, 84)]))
        elif kind == "rock":
            rock(cv, i, j, rnd.uniform(1.2, 2.2))
        elif kind == "house_sawah":
            house(cv, i, j, (240, 222, 188), rnd.choice([(204, 84, 58), (186, 74, 52), (214, 104, 64)]), rnd)
        elif kind == "house_pantai":
            house(cv, i, j, (244, 240, 230), rnd.choice([(52, 120, 196), (40, 150, 170), (70, 110, 180)]), rnd,
                  stilt=True)
        elif kind == "lumbung":
            lumbung(cv, i, j)
        elif kind == "palm":
            palm(cv, i, j, rnd)
        elif kind == "boat":
            boat(cv, i, j, rnd)
        elif kind == "pasar":
            market(cv, i, j)
    img = img.resize((w, h), Image.LANCZOS)
    return iso, img


# ----------------------------------------------------------------------------- villagers
SKIN = [(246, 208, 172), (226, 180, 140), (196, 148, 108)]
HAIR = [(40, 32, 30), (62, 44, 36), (30, 30, 34)]
SHIRTS = {"sawah": [(232, 92, 72), (240, 128, 64), (220, 70, 90), (244, 160, 60)],
          "pantai": [(46, 112, 230), (36, 160, 190), (70, 96, 210), (40, 140, 220)]}


def look(agent):
    """Stable appearance for a villager."""
    r = random.Random(agent["id"] * 101 + 7)
    k = agent["k"]
    hat = None
    if k == "sawah" and r.random() < 0.35:
        hat = "caping"
    elif k == "pantai" and r.random() < 0.3:
        hat = "kupluk"
    elif r.random() < 0.15:
        hat = "peci"
    if agent.get("g") == "p":
        style = r.choice(["kerudung", "kerudung", "long", "long", "ponytail", "bun"])
        if hat in ("peci", "kupluk") or style == "kerudung" or agent.get("bayi"):
            hat = None
        if agent.get("bayi"):
            style = r.choice(["ponytail", "bun"])
        skirt = r.choice([(150, 74, 60), (96, 70, 120), (60, 104, 96), (176, 120, 60), (70, 80, 128)])
        veil = r.choice([(236, 196, 210), (240, 226, 196), (170, 206, 226), (196, 226, 196), (232, 232, 236)])
        return {"skin": r.choice(SKIN), "hair": r.choice(HAIR), "style": style, "shirt": r.choice(SHIRTS[k]),
                "pants": skirt, "hat": hat, "f": 1, "veil": veil}
    if agent.get("bayi"):
        hat = None
    return {"skin": r.choice(SKIN), "hair": r.choice(HAIR), "style": r.choice(["short", "short", "spiky"]),
            "shirt": r.choice(SHIRTS[k]), "pants": r.choice([(60, 66, 90), (80, 70, 60), (50, 50, 60)]), "hat": hat}


_sprite_cache = {}


def sprite(lk, size, frame=0, pose="idle", mood="", carry=None, leader=False, flip=False, big=False):
    """Chibi villager, feet at the bottom centre. size = px height of the figure."""
    size = max(8, int(size))
    key = (tuple(sorted((k, str(v)) for k, v in lk.items())), size, frame % 4, pose, mood, carry, leader, flip, big)
    if key in _sprite_cache:
        return _sprite_cache[key]
    S = 4
    H = size * S
    Wd = int(H * 0.95)
    im = Image.new("RGBA", (Wd, int(H * 1.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = Wd / 2
    base = im.height - H * 0.04
    u = H / 100.0
    walk = pose == "walk"
    ph = frame % 4
    swing = (0, 1, 0, -1)[ph] if walk else 0
    bob = (0, 1.5, 0, 1.5)[ph] * u if walk else 0
    # legs (women: a long skirt with the feet peeking out)
    if lk.get("f"):
        for side in (-1, 1):
            lx = cx + side * 6 * u + (swing * side * 3 * u)
            d.ellipse((lx - 6 * u, base - 5 * u, lx + 6 * u, base + 1 * u), fill=(60, 44, 36))
        sk = lk["pants"]
        d.polygon([(cx - 14 * u, base - 26 * u - bob), (cx + 14 * u, base - 26 * u - bob), (cx + 18 * u + swing * 2 * u, base - 3 * u),
                   (cx - 18 * u + swing * 2 * u, base - 3 * u)], fill=sk)
        d.polygon([(cx + 2 * u, base - 26 * u - bob), (cx + 14 * u, base - 26 * u - bob), (cx + 18 * u + swing * 2 * u, base - 3 * u),
                   (cx + 4 * u + swing * 2 * u, base - 3 * u)], fill=shade(sk, 0.84))
    for side in ((-1, 1) if not lk.get("f") else ()):
        lx = cx + side * 7 * u + (swing * side * 4 * u)
        d.rounded_rectangle((lx - 5 * u, base - 24 * u - bob * 0.3, lx + 5 * u, base - 1 * u), radius=4 * u, fill=lk["pants"])
        d.ellipse((lx - 6 * u, base - 5 * u, lx + 6 * u, base + 1 * u), fill=(60, 44, 36))
    # body
    top = base - 52 * u - bob
    shirt = lk["shirt"]
    d.rounded_rectangle((cx - 15 * u, top, cx + 15 * u, base - 20 * u - bob), radius=10 * u, fill=shirt)
    d.rounded_rectangle((cx + 3 * u, top + 2 * u, cx + 15 * u, base - 20 * u - bob), radius=9 * u, fill=shade(shirt, 0.82))
    # arms
    arm_up = pose == "angry" or mood == "angry"
    for side in (-1, 1):
        ax = cx + side * 16 * u
        if arm_up and side == 1:
            pass  # drawn after the head, as a raised fist
        else:
            sw = -swing * side * 3 * u
            d.rounded_rectangle((ax - 4 * u + sw, top + 3 * u, ax + 4 * u + sw, top + 26 * u), radius=4 * u, fill=shade(shirt, 0.9))
            d.ellipse((ax - 4.5 * u + sw, top + 22 * u, ax + 4.5 * u + sw, top + 31 * u), fill=lk["skin"])
    # carried things, in the front hand
    hx, hy = cx - 18 * u, top + 30 * u
    if carry == "air":
        d.polygon([(hx - 8 * u, hy), (hx + 8 * u, hy), (hx + 6 * u, hy + 14 * u), (hx - 6 * u, hy + 14 * u)], fill=(120, 150, 170))
        d.ellipse((hx - 8 * u, hy - 3 * u, hx + 8 * u, hy + 3 * u), fill=(110, 190, 240))
        d.arc((hx - 8 * u, hy - 10 * u, hx + 8 * u, hy + 4 * u), 180, 360, fill=(80, 90, 100), width=int(1.5 * u))
    elif carry == "kosong":
        d.polygon([(hx - 8 * u, hy), (hx + 8 * u, hy), (hx + 6 * u, hy + 14 * u), (hx - 6 * u, hy + 14 * u)], fill=(120, 150, 170))
        d.ellipse((hx - 8 * u, hy - 3 * u, hx + 8 * u, hy + 3 * u), fill=(70, 86, 96))
    elif carry == "beras":
        d.rounded_rectangle((hx - 9 * u, hy - 4 * u, hx + 9 * u, hy + 15 * u), radius=5 * u, fill=(232, 220, 190))
        d.line((hx - 6 * u, hy, hx + 6 * u, hy), fill=(180, 160, 120), width=int(2 * u))
    elif carry == "cangkul" or pose == "work":
        d.line((hx + 2 * u, hy + 6 * u, hx - 12 * u, hy - 40 * u), fill=(140, 96, 56), width=int(3 * u))
        d.polygon([(hx - 12 * u, hy - 42 * u), (hx - 28 * u, hy - 36 * u), (hx - 26 * u, hy - 28 * u), (hx - 12 * u, hy - 34 * u)],
                  fill=(150, 160, 170))
    elif carry == "ikan":
        d.ellipse((hx - 11 * u, hy + 2 * u, hx + 7 * u, hy + 10 * u), fill=(150, 180, 200))
        d.polygon([(hx + 6 * u, hy + 6 * u), (hx + 13 * u, hy + 1 * u), (hx + 13 * u, hy + 11 * u)], fill=(130, 160, 185))
    # head
    hr = 21 * u
    hcy = top - 15 * u
    skin = lk["skin"]
    if mood == "angry":
        skin = mixc(skin, (236, 110, 90), 0.35)
    hair = lk["hair"]
    if lk["style"] == "kerudung":
        veil = lk["veil"]
        d.rounded_rectangle((cx - hr * 1.12, hcy - hr * 1.1, cx + hr * 1.12, hcy + hr * 1.45), radius=hr * 0.9, fill=veil)
        d.rounded_rectangle((cx + hr * 0.2, hcy - hr * 0.9, cx + hr * 1.12, hcy + hr * 1.45), radius=hr * 0.8, fill=shade(veil, 0.88))
        d.ellipse((cx - hr * 0.78, hcy - hr * 0.72, cx + hr * 0.7, hcy + hr * 0.92), fill=skin)
    else:
        if lk["style"] == "long":
            d.rounded_rectangle((cx - hr * 1.06, hcy - hr * 0.6, cx + hr * 1.06, hcy + hr * 1.3), radius=hr * 0.6, fill=hair)
        if lk["style"] == "ponytail":
            d.ellipse((cx + hr * 0.7, hcy - hr * 0.5, cx + hr * 1.35, hcy + hr * 0.9), fill=hair)
        d.ellipse((cx - hr, hcy - hr, cx + hr, hcy + hr), fill=skin)
        d.chord((cx - hr * 1.04, hcy - hr * 1.06, cx + hr * 1.04, hcy + hr * 0.7), 180, 360, fill=hair)
        if lk.get("f"):
            # side-swept fringe and longer sides frame a girl's face
            d.chord((cx - hr * 1.04, hcy - hr * 1.06, cx + hr * 0.3, hcy + hr * 0.2), 160, 360, fill=hair)
            for side in (-1, 1):
                d.rounded_rectangle((cx + side * hr * 0.98 - 4 * u, hcy - hr * 0.3, cx + side * hr * 0.98 + 4 * u, hcy + hr * 0.75),
                                    radius=4 * u, fill=hair)
    if lk["style"] == "bun" and not lk["hat"]:
        d.ellipse((cx - 8 * u, hcy - hr - 12 * u, cx + 8 * u, hcy - hr + 3 * u), fill=hair)
    if lk["style"] == "spiky" and not lk["hat"]:
        for k in range(5):
            x = cx - hr * 0.8 + k * hr * 0.4
            d.polygon([(x - 5 * u, hcy - hr * 0.7), (x + 5 * u, hcy - hr * 0.7), (x + 2 * u, hcy - hr * 1.25)], fill=hair)
    # face (looks slightly to the viewer's left)
    fx = cx - 3 * u
    ey = hcy + 3 * u
    for ex in (-8 * u, 6 * u):
        d.ellipse((fx + ex - 3.6 * u, ey - 5 * u, fx + ex + 3.6 * u, ey + 5 * u), fill=(34, 30, 34))
        d.ellipse((fx + ex - 1.9 * u, ey - 3.8 * u, fx + ex + 0.5 * u, ey - 1.3 * u), fill=(255, 255, 255))
    if lk.get("f"):
        for ex, dx in ((-8 * u, -1), (6 * u, 1)):
            d.line((fx + ex + dx * 2.5 * u, ey - 4 * u, fx + ex + dx * 6 * u, ey - 7 * u), fill=(34, 30, 34), width=int(1.6 * u))
    if mood == "angry":
        d.line((fx - 13 * u, ey - 10 * u, fx - 4 * u, ey - 6 * u), fill=(40, 30, 30), width=int(2.6 * u))
        d.line((fx + 11 * u, ey - 10 * u, fx + 2 * u, ey - 6 * u), fill=(40, 30, 30), width=int(2.6 * u))
        d.chord((fx - 6 * u, ey + 8 * u, fx + 5 * u, ey + 18 * u), 180, 360, fill=(120, 40, 40))
    elif mood == "sad":
        d.line((fx - 12 * u, ey - 7 * u, fx - 4 * u, ey - 10 * u), fill=(40, 30, 30), width=int(2.2 * u))
        d.line((fx + 10 * u, ey - 7 * u, fx + 2 * u, ey - 10 * u), fill=(40, 30, 30), width=int(2.2 * u))
        d.arc((fx - 5 * u, ey + 9 * u, fx + 4 * u, ey + 16 * u), 200, 340, fill=(90, 40, 40), width=int(2 * u))
    else:
        d.arc((fx - 5 * u, ey + 5 * u, fx + 4 * u, ey + 12 * u), 20, 160,
              fill=(200, 70, 90) if lk.get("f") else (90, 40, 40), width=int(2.2 * u if lk.get("f") else 2 * u))
    d.ellipse((fx - 15 * u, ey + 4 * u, fx - 9 * u, ey + 8 * u), fill=(244, 150, 140, 160))
    d.ellipse((fx + 9 * u, ey + 4 * u, fx + 15 * u, ey + 8 * u), fill=(244, 150, 140, 160))
    # hats
    if lk["hat"] == "caping":
        d.polygon([(cx - hr * 1.55, hcy - hr * 0.45), (cx + hr * 1.55, hcy - hr * 0.45), (cx, hcy - hr * 1.55)],
                  fill=(222, 196, 128))
        d.polygon([(cx, hcy - hr * 1.55), (cx + hr * 1.55, hcy - hr * 0.45), (cx + hr * 0.2, hcy - hr * 0.45)],
                  fill=(198, 170, 104))
    elif lk["hat"] == "peci":
        d.rounded_rectangle((cx - hr * 0.8, hcy - hr * 1.25, cx + hr * 0.8, hcy - hr * 0.55), radius=4 * u, fill=(30, 30, 36))
    elif lk["hat"] == "kupluk":
        d.chord((cx - hr * 1.02, hcy - hr * 1.15, cx + hr * 1.02, hcy + hr * 0.3), 180, 360, fill=(230, 230, 236))
        d.rectangle((cx - hr * 1.0, hcy - hr * 0.5, cx + hr * 1.0, hcy - hr * 0.38), fill=(200, 60, 60))
    if leader:
        cy = hcy - hr * (1.7 if lk["hat"] == "caping" else 1.25)
        cw = hr * 0.75
        d.polygon([(cx - cw, cy), (cx - cw, cy - hr * 0.55), (cx - cw * 0.5, cy - hr * 0.22), (cx, cy - hr * 0.7),
                   (cx + cw * 0.5, cy - hr * 0.22), (cx + cw, cy - hr * 0.55), (cx + cw, cy)], fill=(250, 196, 40))
        d.line((cx - cw, cy, cx + cw, cy), fill=(214, 150, 20), width=int(2 * u))
    if arm_up:
        sx, sy = cx + 13 * u, top + 6 * u
        hx2, hy2 = cx + 30 * u, top - 16 * u
        d.line((sx, sy, hx2, hy2), fill=shade(shirt, 0.9), width=int(8 * u))
        d.ellipse((hx2 - 6 * u, hy2 - 6 * u, hx2 + 6 * u, hy2 + 6 * u), fill=lk["skin"])
    if big:
        # white outline makes the hero read at a glance
        a = im.split()[3].filter(ImageFilter.MaxFilter(int(S * 3) * 2 + 1))
        ol = Image.new("RGBA", im.size, (255, 255, 255, 0))
        ol.putalpha(a.point(lambda x: 255 if x > 60 else 0))
        ol.alpha_composite(im)
        im = ol
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - 22 * u, base - 5 * u, cx + 22 * u, base + 4 * u), fill=(30, 40, 20, 70))
    sh.alpha_composite(im)
    im = sh
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = im.resize((max(1, im.width // S), max(1, im.height // S)), Image.LANCZOS)
    if len(_sprite_cache) > 4000:
        _sprite_cache.clear()
    _sprite_cache[key] = out
    return out

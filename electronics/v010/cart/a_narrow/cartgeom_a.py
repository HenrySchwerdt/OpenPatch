"""Geometry of the NARROW cart pump A board (TEST PROJECT, bench only, water only). Plain python, no other file needed.

One source for the board AND the housing: mechanical/cart_a_narrow/narrow_layout.py loads OUTLINE_P and HOLE from here.
Pump coordinates in mm (x = length, 0 rear; y = width, USB side high; z = height); board frame bx = x - X0, by = Y1 - y.
The edge from the body to the lock switch is one 45 degree line with round corners (owner request: no steps; sharp inner corners crack and
squeeze the tracks)."""
import math

X0, Y1, BOARD_T, PCB_Z = 4.0, 41.0, 0.8, (9.5, 10.3)
FAR = 32.5                                       # far board edge of the body
TOP_LIMIT, BOTTOM_LIMIT = 1.46, 2.6              # parts: 1.46 under the lid; 3.0 from the underside to the sheet over the cell
USB_X, USB_MOUTH_Y = 11.5, FAR + 0.5
SW1_XY, LED_XY, SOUNDER_XY = (46.5, 22.05), (39.0, 22.05), (43.5, 27.0)
LOCK_LINE_Y, LEVER_X = 37.46, 63.96
SW2_LEVER_EDGE_X = LEVER_X - 0.02
TMAG_XY = (30.25, 20.05)
HOLE = (37.5, 28.3, 5.0)                         # closing screw: x, y, diameter
U1_C = (55.1, 25.7)                              # BMD-340: 15.0 along x, antenna end toward the head
ANT_X = U1_C[0] + 7.5 - 4.4                      # RF keep-out = the last 4.4 mm of the module


def b(x: float, y: float) -> tuple:
    return (round(x - X0, 4), round(Y1 - y, 4))


def p(bx: float, by: float) -> tuple:
    return (round(bx + X0, 4), round(Y1 - by, 4))


def rect_b(x0: float, x1: float, y0: float, y1: float) -> list:
    return [round(x0 - X0, 4), round(Y1 - y1, 4), round(x1 - X0, 4), round(Y1 - y0, 4)]


def fillet(corners: list, n: int = 10) -> list:
    """corners = [((x, y), radius)] of a closed polygon -> points with round corners (radius cut to 48 % of the shorter side)"""
    out = []
    for i, (c, r) in enumerate(corners):
        a, d = corners[i - 1][0], corners[(i + 1) % len(corners)][0]
        l1, l2 = math.dist(a, c), math.dist(d, c)
        u, v = ((a[0] - c[0]) / l1, (a[1] - c[1]) / l1), ((d[0] - c[0]) / l2, (d[1] - c[1]) / l2)
        half = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))) / 2
        t = min(r / math.tan(half), 0.48 * l1, 0.48 * l2)
        q, w = (c[0] + u[0] * t, c[1] + u[1] * t), (c[0] + v[0] * t, c[1] + v[1] * t)
        r = t * math.tan(half)
        bis = (u[0] + v[0], u[1] + v[1])
        k = r / math.sin(half) / math.hypot(*bis)
        cen = (c[0] + bis[0] * k, c[1] + bis[1] * k)
        a0 = math.atan2(q[1] - cen[1], q[0] - cen[0])
        da = (math.atan2(w[1] - cen[1], w[0] - cen[0]) - a0 + math.pi) % (2 * math.pi) - math.pi
        m = max(2, round((4 if r >= 1.5 and n > 2 else 1) * n * abs(da) / (math.pi / 2)))      # the long curve to the lock switch is drawn finer
        out += [(round(cen[0] + r * math.cos(a0 + da * j / m), 4), round(cen[1] + r * math.sin(a0 + da * j / m), 4)) for j in range(m + 1)]
    return out


def outline_pump(n: int = 4) -> list:
    u, m = USB_X, USB_MOUTH_Y
    usb = [((u + 4.57, FAR), 0.5), ((u + 4.57, m - 6.22), 0.4), ((u + 3.15, m - 6.22), 0.3), ((u + 3.15, m - 7.0), 0.3),
           ((u - 3.15, m - 7.0), 0.3), ((u - 3.15, m - 6.22), 0.3), ((u - 4.57, m - 6.22), 0.4), ((u - 4.57, FAR), 0.5)]
    return fillet([((4.8, 23.1), 1.0), ((28.75, 23.1), 0.8), ((28.75, 18.05), 0.3), ((33.4, 18.05), 1.0), ((34.7, 19.35), 1.0),
                   ((62.8, 19.35), 0.5), ((62.8, 33.3), 1.0), ((LEVER_X, 34.5), 1.0), ((LEVER_X, 39.96), 0.25), ((58.4, 39.96), 2.0),
                   ((50.94, FAR), 4.0), *usb, ((4.8, FAR), 1.4)], n)


OUTLINE_P = outline_pump()
OUTLINE = [b(x, y) for x, y in OUTLINE_P]
HOLE_B = [(round(b(*HOLE[:2])[0] + HOLE[2] / 2 * math.cos(k * math.pi / 18), 4), round(b(*HOLE[:2])[1] + HOLE[2] / 2 * math.sin(k * math.pi / 18), 4)) for k in range(36)]


def pip(x: float, y: float, poly: list) -> bool:
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            c = not c
    return c


def seg_dist(px: float, py: float, a: tuple, c: tuple) -> float:
    dx, dy = c[0] - a[0], c[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / n))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def edge_dist(x: float, y: float, poly: list = None) -> float:
    poly = poly or OUTLINE
    return min(seg_dist(x, y, a, c) for a, c in zip(poly, poly[1:] + poly[:1]))


def inside(bb: list, poly: list = None, m: float = 0.3) -> bool:
    """box [x0, y0, x1, y1] (board frame) on the board with margin m to the outline and to the screw hole"""
    poly = poly or OUTLINE
    x0, y0, x1, y1 = bb
    hx, hy = b(*HOLE[:2])
    if math.hypot(max(x0 - hx, 0, hx - x1), max(y0 - hy, 0, hy - y1)) < HOLE[2] / 2 + m:
        return False
    if any(x0 - m < ax < x1 + m and y0 - m < ay < y1 + m for ax, ay in poly):
        return False
    pts = [(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    return all(pip(x, y, poly) and edge_dist(x, y, poly) >= m for x, y in pts)


# no copper on any layer beside and under the antenna, from the near edge up to the lane for the lock switch
ANT = rect_b(ANT_X, 66.0, 17.0, 33.6)
TOP_KEEPOUT_CIRCLES = [(*b(*SW1_XY), 4.4), (*b(*LED_XY), 2.4)]
# part-free strips (board frame): housing ledges below, clamps above
_BOTH = [rect_b(33.4, 62.8, 19.0, 20.35), rect_b(4.0, 28.75, 23.0, 24.1)]
STRIPS = {"F": _BOTH + [rect_b(x0, x1, FAR - 1.1, FAR + 1) for x0, x1 in ((17.6, 19.6), (33.6, 35.0), (46.4, 50.4))],
          "B": _BOTH + [rect_b(x0, x1, FAR - 1.1, FAR + 1) for x0, x1 in ((17.6, 19.6), (33.0, 34.8), (41.0, 43.0))] + [rect_b(59.0, 60.3, 37.0, 40.0)]}
JU1_SLOTS = [rect_b(USB_X + s * 5.58 - 0.4, USB_X + s * 5.58 + 0.4, USB_MOUTH_Y - yy - 0.95, USB_MOUTH_Y - yy + 0.95) for s in (-1, 1) for yy in (2.14, 6.74)]
JU1_BOX = rect_b(USB_X - 4.89, USB_X + 4.89, USB_MOUTH_Y - 8.82, USB_MOUTH_Y + 0.3)


def off_board(m: float = 0.32, g: float = 0.2) -> list:
    """boxes (board frame) that cover everything nearer than m to an edge or off the board: the search's walls"""
    nx, ny = int(62 / g), int(24 / g)
    bad = [[not inside([i * g, j * g, i * g + 1e-6, j * g + 1e-6], OUTLINE, m) for j in range(ny)] for i in range(nx)]
    out = [[-50, -50, 0, 80], [nx * g, -50, 120, 80], [-50, -50, 120, 0], [-50, ny * g, 120, 80]]
    for j in range(ny):
        for i in range(nx):
            if not bad[i][j]:
                continue
            a = i
            while a < nx and bad[a][j]:
                a += 1
            c = j
            while c < ny and all(bad[k][c] for k in range(i, a)):
                c += 1
            for k in range(i, a):
                for q in range(j, c):
                    bad[k][q] = False
            out.append([(i - 0.5) * g, (j - 0.5) * g, (a - 0.5) * g, (c - 0.5) * g])
    return out


if __name__ == "__main__":
    area = abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(OUTLINE_P, OUTLINE_P[1:] + OUTLINE_P[:1]))) / 2
    print("outline", len(OUTLINE_P), "points, area %.0f mm2," % area, len(off_board()), "wall boxes, antenna keep-out", ANT)

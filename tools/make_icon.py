"""Generate the HyperClean app icon (PNG + ICO) with no third-party deps."""
import math
import os
import struct
import zlib

N = 256
SS = 4
W = N * SS

OUT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lerp(a, b, t):
    return a + (b - a) * t


def gradient_color(t):
    stops = [(0.0, (47, 107, 255)), (0.55, (106, 92, 255)), (1.0, (163, 92, 246))]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(lerp(c0[k], c1[k], f) for k in range(3))
    return stops[-1][1]


def rounded_rect_alpha(x, y, w, h, r):
    cx = min(max(x, r), w - r)
    cy = min(max(y, r), h - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def star_polygon(cx, cy, outer, inner, points=4, rotation=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        ang = rotation + i * math.pi / points
        rad = outer if i % 2 == 0 else inner
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    return pts


def point_in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


big = star_polygon(112, 108, 86, 24)
small = star_polygon(188, 178, 34, 10)
highlight = (0.30, 0.28)

buf = bytearray(W * W * 4)
radius = 58 * SS
for y in range(W):
    for x in range(W):
        i = (y * W + x) * 4
        if not rounded_rect_alpha(x + 0.5, y + 0.5, W, W, radius):
            continue
        t = (x / W) * 0.55 + (y / W) * 0.45
        r, g, b = gradient_color(min(1.0, max(0.0, t)))
        # soft light from the top-left
        dx = (x / W - highlight[0])
        dy = (y / W - highlight[1])
        glow = max(0.0, 0.32 - math.sqrt(dx * dx + dy * dy) * 0.55)
        r, g, b = r + (255 - r) * glow, g + (255 - g) * glow, b + (255 - b) * glow
        a = 255
        if point_in_poly(x / SS, y / SS, big):
            r = g = b = 255
        elif point_in_poly(x / SS, y / SS, small):
            r = g = b = 255
            a = 235
        buf[i] = int(r)
        buf[i + 1] = int(g)
        buf[i + 2] = int(b)
        buf[i + 3] = a

# downsample with premultiplied alpha
out = bytearray(N * N * 4)
for y in range(N):
    for x in range(N):
        rs = gs = bs = asum = 0
        for sy in range(SS):
            for sx in range(SS):
                i = ((y * SS + sy) * W + (x * SS + sx)) * 4
                a = buf[i + 3]
                rs += buf[i] * a
                gs += buf[i + 1] * a
                bs += buf[i + 2] * a
                asum += a
        o = (y * N + x) * 4
        if asum:
            out[o] = rs // asum
            out[o + 1] = gs // asum
            out[o + 2] = bs // asum
            out[o + 3] = asum // (SS * SS)
        else:
            out[o + 3] = 0


def png_bytes(pixels, width, height):
    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


png = png_bytes(out, N, N)
with open(os.path.join(OUT_DIR, "web", "icon.png"), "wb") as fh:
    fh.write(png)

# ICO container with a single PNG-compressed 256x256 entry
ico_header = struct.pack("<HHH", 0, 1, 1)
entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22)
with open(os.path.join(OUT_DIR, "app.ico"), "wb") as fh:
    fh.write(ico_header + entry + png)

print("wrote", os.path.join(OUT_DIR, "app.ico"), len(png), "bytes")

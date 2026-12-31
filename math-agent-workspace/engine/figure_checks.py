def warn_close_points(points, scale=1.0):
    import math
    import sys
    from itertools import combinations
    dense = set()
    for a, b in combinations(points, 2):
        distance = math.dist(points[a], points[b]) * abs(scale)
        if distance < 0.25:
            dense.update((a, b))
            print(f"[WARN] {a}/{b}: {distance:.3f} cm < 0.25 cm, adjust labels", file=sys.stderr)
    return dense


def label_position(name, text, points, edges):
    """Bisect the largest free angular interval between visible straight rays."""
    import math
    x, y = points[name]
    rays = set()
    for a, b in edges:
        if name not in (a, b):
            continue
        u, v = points[b if a == name else a]
        if math.hypot(u-x, v-y) > 1e-10:
            rays.add(round(math.degrees(math.atan2(v-y, u-x)) % 360, 7))
    angles = sorted(rays)
    angle = 90
    if angles:
        gaps = [(b-a, (a+b)/2 % 360) for a, b in zip(angles, angles[1:]+[angles[0]+360])]
        angle = max(gaps)[1]
    offset = 4.5 if len(text.strip("$")) > 1 else 1.8
    return f"anchor={(angle+180)%360:.3f},outer sep=0pt,shift={{({angle:.3f}:{offset}pt)}}"

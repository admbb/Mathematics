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

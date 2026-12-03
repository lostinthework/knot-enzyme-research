import numpy as np


def _circ_dist(a, b, n):
    """Shortest number of steps between two vertices around a loop of length n."""
    d = abs(a - b)
    return min(d, n - d)

def find_crossings(curve, eps=1e-9):
    """Find all crossings in the flat (xy) shadow of a closed 3D knot."""
    n = len(curve)
    xy = curve[:, :2]          # the shadow: drop z, keep only x and y
    crossings = []

    for s in range(n):                      # for each edge s (from point s to s+1)...
        p1, p2 = xy[s], xy[(s + 1) % n]
        d1 = p2 - p1                         # direction of edge s
        for t in range(s + 1, n):           # ...check it against every later edge t
            if _circ_dist(s, t, n) <= 1:
                continue                     # skip neighbor edges (they share a point)
            p3, p4 = xy[t], xy[(t + 1) % n]
            d2 = p4 - p3                     # direction of edge t

            denom = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(denom) < eps:
                continue                     # edges are parallel -> never cross
            diff = p3 - p1
            u = (diff[0] * d2[1] - diff[1] * d2[0]) / denom
            v = (diff[0] * d1[1] - diff[1] * d1[0]) / denom
            if not (0.0 < u < 1.0 and 0.0 < v < 1.0):
                continue                     # they'd only cross if extended -> not a real crossing

            # they DO cross in the shadow. Now find each strand's height there:
            z_u = curve[s, 2] + u * (curve[(s + 1) % n, 2] - curve[s, 2])
            z_v = curve[t, 2] + v * (curve[(t + 1) % n, 2] - curve[t, 2])
            crossings.append({
                "seg_u": s, "seg_v": t,
                "z_u": float(z_u), "z_v": float(z_v),
                "under": "u" if z_u < z_v else "v",   # lower one is underneath
            })
    return crossings

def _segment_distance(p1, p2, p3, p4):
    """Closest distance between two 3D line segments."""
    d1, d2, r = p2 - p1, p4 - p3, p1 - p3
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    c, b = d1 @ r, d1 @ d2
    denom = a * e - b * b
    s = np.clip((b * f - c * e) / denom, 0, 1) if denom > 1e-12 else 0.0
    tt = np.clip((b * s + f) / e, 0, 1) if e > 1e-12 else 0.0
    s = np.clip((b * tt - c) / a, 0, 1) if a > 1e-12 else 0.0
    return np.linalg.norm((p1 + s * d1) - (p3 + tt * d2))

def self_intersects(curve, eps=1e-6):
    """True if any two non-adjacent edges touch in 3D (an illegal move)."""
    n = len(curve)
    for s in range(n):
        p1, p2 = curve[s], curve[(s + 1) % n]
        for t in range(s + 1, n):
            if _circ_dist(s, t, n) <= 1:
                continue
            if _segment_distance(p1, p2, curve[t], curve[(t + 1) % n]) < eps:
                return True
    return False

class CrossingChanger:

    def __init__(self, method = "vertical life", gap = .15, window = 12):
        self.method = method
        self.gap = gap
        self.window = window
        self.methods = {}

    def _along_separation(self, curve, crossing):
        n = len(curve)
        out = curve.copy()

        s_u = crossing["seg_u"]
        s_v = crossing["seg_v"]

        p_u = 0.5 * (curve[s_u] + curve[(s_u + 1) % n])
        p_v = 0.5 * (curve[s_v] + curve[(s_v + 1) % n])

        if crossing["under"] == "u":
            under_seg, p_under, p_over = s_u, p_u, p_v
        else:
            under_seg, p_under, p_over = s_v, p_v, p_u

        sep = p_over - p_under                     # the vector between the strands
        direction = sep / (np.linalg.norm(sep) + 1e-12)
        move = sep + self.gap * direction          # along the vector, then a bit past

        a, b = under_seg, (under_seg + 1) % n
        for k in range(n):
            dist = min(_circ_dist(k, a, n), _circ_dist(k, b, n))
            if dist <= self.window:
                w = 0.5 * (1.0 + np.cos(np.pi * dist / self.window))
                out[k] += move * w
        return out

    def _find_partner(self, curve, point_index):
        """
        Given one point on the curve (by its index), find the nearest OTHER
        strand -- close in 3D space but far away along the loop -- and return a
        crossing-style dict so a crossing-change method can use it.
        """
        n  = len(curve)
        p = curve[point_index]              # the 3D point the agent chose

        best_j = None
        best_dist = np.inf
        for j in range(n):
            # skip points that are close ALONG the loop (same strand, not a crossing)
            if _circ_dist(point_index, j, n) < n * 0.1:
                continue
            d = np.linalg.norm(curve[j] - p)   # distance in 3D space
            if d < best_dist:
                best_dist = d
                best_j = j

        # the two strands: the chosen point's edge, and the partner's edge
        seg_u = point_index
        seg_v = best_j

        # decide which is under (lower z) so the move knows which to lift
        under = "u" if curve[seg_u, 2] < curve[seg_v, 2] else "v"

        return {
            "seg_u": seg_u,
            "seg_v": seg_v,
            "z_u": float(curve[seg_u, 2]),
            "z_v": float(curve[seg_v, 2]),
            "under": under,
        }

    def _triangle(self, curve, crossing):
        n = len(curve)
        s_u = crossing["seg_u"]
        s_v = crossing["seg_v"]
        p_u = 0.5 * (curve[s_u] + curve[(s_u + 1) % n])
        p_v = 0.5 * (curve[s_v] + curve[(s_v + 1) % n])

        # pick the under-strand (the one we reroute) and the over-strand
        if crossing["under"] == "u":
            under_seg, p_under, p_over = s_u, p_u, p_v
        else:
            under_seg, p_under, p_over = s_v, p_v, p_u

        # apex: a new point just past the over-strand, along the line between them
        sep = p_over - p_under
        direction = sep / (np.linalg.norm(sep) + 1e-12)
        apex = p_over + self.gap * direction

        # splice the apex into the curve, so the strand detours up to it
        insert_at = under_seg + 1
        out = np.insert(curve, insert_at, apex, axis=0)
        return out
    
    def triangle_at_point(self, curve, point_index):
        """
        Do a triangle crossing change at any point the agent picks.
        Finds the nearest partner strand, then performs the triangle move.
        """
        crossing_like = self._find_partner(curve, point_index)
        new_curve = self._triangle(curve, crossing_like)
        return new_curve

            





        

 
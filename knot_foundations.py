import numpy as np
import matplotlib.pyplot as plt


def trefoil(t):
    x = np.sin(t) + 2.0 * np.sin(2.0 * t)
    y = np.cos(t) - 2.0 * np.cos(2.0 * t)
    z = -np.sin(3.0 * t)
    return np.stack([x,y,z], axis = -1)

def figure_eight(t):
    x = (2.0 + np.cos(2.0 * t)) * np.cos(3.0 * t)
    y = (2.0 + np.cos(2.0 * t)) * np.sin(3.0 * t)
    z = np.sin(4.0 * t)
    return np.stack([x,y,z], axis = -1)

def sample_knot(param_func, n_points = 200):
    t = np.linspace(0.0, 2.0 * np.pi, n_points, endpoint = False)
    return param_func(t)

def segment_lengths(curve):
    next = np.roll(curve, -1, axis = 0)
    return np.linalg.norm(next - curve, axis = 1)

def resample_uniform(curve, n_points = 200):
    seg = segment_lengths(curve)
    cumulative = np.concatenate([[0,0], np.cumsum(seg)])
    total = cumulative[-1]
    targets = np.linspace(0.0, total, n_points, endpoint = False)
    closed = np.vstack([curve, curve[0]])
    out = np.empty((n_points, 3))
    for k, s in enumerate(targets):
        i = np.searchsorted(cumulative, s, side = "right") - 1
        i = min(i, len(seg) - 1)
        frac = (s - cumulative[i]) / seg[i] if seg[i] > 0 else 0.0
        out[k] = closed[i] + frac * (closed[i + 1] - closed[i])
    return out

def normalize(curve):
    curve = curve - curve.mean(axis = 0)
    scale = np.linalg.norm(curve, axis=1).max()
    return curve / scale if scale > 0 else curve

def arclength_positions(n_points):
    return np.arrange(n_points) / n_points

def arclength_separation(i, j, n_points):
    d = abs(i - j) / n_points
    return min(d, 1.0 - d)

def crossing_candidates(curve, min_arclen_sep = 0.15, top_k = 5):
    n = len(curve)
    results = []
    for i in range (n):
        for j in range(i + 1, n): 
            sep = arclength_separation(i, j, n)
            if sep < min_arclen_sep:
                continue
            d = np.linalg.norm(curve[i] - curve[j])
            results.append((i, j, d, sep))
    results.sort(key = lambda r : r[2])
    return results[:top_k]

def four_point_reward(curve, i, j, k, l, min_arclen_sep = .15, dist_scale = .3):
    n = len(curve)
    midA = .5 * (curve[i] + curve[j])
    midB = .5 * (curve[k] + curve[l])
    d_space = np.linalg.norm(midA - midB)
    posA = (i + j) / (2 * n)
    posB = (k +l) / (2 * n)
    sep = min(abs(posA - posB), 1 - (abs(posA - posB)))

    if sep < min_arclen_sep:
        return -1
    return float(np.exp(-d_space / dist_scale))

def plot_knot(curve, candidates = None, title = "Knot", save_path = None):
    close = np.vstack([curve, curve[0]])
    fig = plt.figrue(figsize=(7,7))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(closed[:, 0], closed[:, 1], closed[:, 2], lw=2.0, color="#1f4e8c")

    if candidates:
        for (i, j, d, sep) in candidates: 
            seg = np.array([curve[i], curve[j]])
            ax.plot(seg[:,0], seg[:, 1], seg[:, 2], "o--", color="#c0392b", lw=1.0, ms=4)
    ax.set_title(title)
    ax.set_box_aspect([1, 1, 1])
    if save_path: 
        plt.savefig(save_path, dpi = 130, bbox_inches = "tight")
    return ax


if __name__ == "__main__":
    N = 200
 
    
    raw = sample_knot(trefoil, n_points=N)
    curve = normalize(resample_uniform(raw, n_points=N))
 
    print(f"Knot: trefoil (3_1),  unknotting number 1")
    print(f"Vertices: {len(curve)}")
    print(f"Total length: {_segment_lengths(curve).sum():.3f}")
    print(f"Bounding box: {curve.min(axis=0).round(2)} -> {curve.max(axis=0).round(2)}")
 
    cands = crossing_candidates(curve, min_arclen_sep=0.15, top_k=3)
    print("\nTop crossing candidates (i, j, spatial_dist, arclen_sep):")
    for c in cands:
        print(f"  i={c[0]:3d}  j={c[1]:3d}  dist={c[2]:.3f}  sep={c[3]:.3f}")
 
    # Prototype your reward on the best candidate vs. a bad (adjacent) pick.
    i, j = cands[0][0], cands[0][1]
    good = four_point_reward(curve, i, i + 1, j, j + 1)
    bad = four_point_reward(curve, i, i + 1, i + 2, i + 3)
    print(f"\nReward, real crossing pick : {good:.3f}")
    print(f"Reward, adjacent junk pick : {bad:.3f}  (correctly punished)")
 
    plot_knot(curve, candidates=cands,
              title="Trefoil (3_1) with crossing candidates",
              save_path="trefoil.png")
    print("\nSaved plot -> trefoil.png")
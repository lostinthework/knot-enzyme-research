import numpy as np
import matplotlib.pyplot as plt
from knot_foundations import sample_knot, trefoil, figure_eight, resample_uniform, normalize
from crossing_change import CrossingChanger, find_crossings

# build the knot
curve = normalize(resample_uniform(sample_knot(trefoil, 100), 100))

# find the real crossings, pick one
crossings = find_crossings(curve)
chosen = crossings[0]

# do the triangle move directly on that crossing
changer = CrossingChanger()
new_curve = changer._triangle(curve, chosen)

# draw before and after
fig = plt.figure(figsize=(12, 5))
for i, (c, title) in enumerate([(curve, "Before"), (new_curve, "After (triangle)")]):
    ax = fig.add_subplot(1, 2, i + 1, projection="3d")
    closed = np.vstack([c, c[0]])
    ax.plot(closed[:, 0], closed[:, 1], closed[:, 2], lw=2, color="#1f4e8c")
    ax.set_title(title)
    ax.set_box_aspect([1, 1, 1])

plt.tight_layout()
plt.savefig("triangle_crossing.png", dpi=130)
plt.show()
print("saved triangle_crossing.png")
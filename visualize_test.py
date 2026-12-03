import numpy as np
import matplotlib.pyplot as plt
from knot_foundations import sample_knot, trefoil, figure_eight, resample_uniform, normalize
from crossing_change import CrossingChanger, find_crossings

# build the knot
curve = normalize(resample_uniform(sample_knot(trefoil, 100), 100))
changer = CrossingChanger()

# do a crossing change at a chosen point
point = 37
new_curve = changer.triangle_at_point(curve, point)

# draw before and after, side by side
fig = plt.figure(figsize=(12, 5))
for i, (c, title) in enumerate([(curve, "Before"), (new_curve, "After")]):
    ax = fig.add_subplot(1, 2, i + 1, projection="3d")
    closed = np.vstack([c, c[0]])                     # re-close the loop for drawing
    ax.plot(closed[:, 0], closed[:, 1], closed[:, 2], lw=2, color="#1f4e8c")
    ax.scatter(*c[point], color="red", s=50)          # mark the chosen point
    ax.set_title(title)
    ax.set_box_aspect([1, 1, 1])

plt.tight_layout()
plt.savefig("crossing_change.png", dpi=130)           # save an image to show your group
plt.show()                                            # also pop up a window
print("saved crossing_change.png")
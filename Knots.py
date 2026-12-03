import random
from typing import List, Tuple
import matplotlib.pyplot as plt
import math
import sys

def project_to_xy(points: List[Tuple[float, float, float]]) -> List[Tuple[float, float]]:
    """Project 3-dimensional points to 2-dimensions"""
    return [(x, y) for x, y, z in points]

def orientation(p, q, r):
    """Return the orientation of the triplet (p, q, r)."""
    val = (q[1] - p[1]) * (r[0] - q[0]) - \
          (q[0] - p[0]) * (r[1] - q[1])
    if val == 0:
        return 0  # colinear
    return 1 if val > 0 else 2  # clock or counterclock wise

def on_segment(p, q, r):
    """Check if point q lies on segment pr"""
    if min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and \
       min(p[1], r[1]) <= q[1] <= max(p[1], r[1]):
        return True
    return False

def distance(p1, p2) -> float:
    """Calculate the Euclidean distance between two points (p1 and p2)."""
    return math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)

def segments_intersect(p1, q1, p2, q2) -> Tuple[float, float]:
    """Return the point of intersection if two segments intersect, else None."""
    intersection = None

    # Orientation checks
    o1 = orientation(p1, q1, p2)
    o2 = orientation(p1, q1, q2)
    o3 = orientation(p2, q2, p1)
    o4 = orientation(p2, q2, q1)

    # General case
    if o1 != o2 and o3 != o4:
        # Line-line intersection
        x1, y1 = p1
        x2, y2 = q1
        x3, y3 = p2
        x4, y4 = q2

        denominator = (x1 - x2)*(y3 - y4) - (y1 - y2)*(x3 - x4)
        if denominator == 0:
            return None  # parallel

        x = ((x1*y2 - y1*x2)*(x3 - x4) - (x1 - x2)*(x3*y4 - y3*x4)) / denominator
        y = ((x1*y2 - y1*x2)*(y3 - y4) - (y1 - y2)*(x3*y4 - y3*x4)) / denominator
        intersection = (x, y)


        # Exclude intersection if it's within the threshold distance from any endpoint
        if (distance(intersection, p1) < 0.000000001 or distance(intersection, q1) < 0.000000001 or
            distance(intersection, p2) < 0.000000001 or distance(intersection, q2) < 0.000000001):
            return None

    # colinear
    if o1 == 0 and on_segment(p1, p2, q1):
        return p2
    if o2 == 0 and on_segment(p1, q2, q1):
        return q2
    if o3 == 0 and on_segment(p2, p1, q2):
        return p1
    if o4 == 0 and on_segment(p2, q1, q2):
        return q1

    return intersection

def find_intersections(points: List[Tuple[float, float, float]]) -> List[Tuple[Tuple[float, float], Tuple[int, int]]]:
    points2d = project_to_xy(points)
    points2d = points2d + [points2d[0]]

    intersections = []
    for i in range(len(points2d) - 1):
        for j in range(i + 1, len(points2d) - 1):
            intersect = segments_intersect(points2d[i], points2d[i + 1], points2d[j], points2d[j + 1])
            if intersect is not None:
                intersections.append((intersect, (i + 1, j + 1)))
    return intersections

def generate_random_points(n: int) -> List[Tuple[float, float, float]]:
    """Generate n random 3D points with random floats."""
    return [(random.uniform(-10, 10), random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(n)]


def plot_3d_points_and_segments(points: List[Tuple[float, float, float]], intersections) -> None:
    """Plot a 3D scatter plot of the given points and line segments, and intersection points."""
    # Extract x, y, z coordinates from the points
    x_coords = [point[0] for point in points]
    y_coords = [point[1] for point in points]
    z_coords = [point[2] for point in points]

    # Create a figure and a 3D axis
    fig = plt.figure(figsize=(14, 7))

    # 3D axis
    ax1 = fig.add_subplot(121, projection='3d')

    # Plot the points as scatter points
    ax1.scatter(x_coords, y_coords, z_coords, c='r', marker='o')

    # Connect the loop
    points = points + [points[0]]

    # Plot line segments by connecting consecutive points
    for i in range(len(points) - 1):
        ax1.plot([points[i][0], points[i + 1][0]],
                 [points[i][1], points[i + 1][1]],
                 [points[i][2], points[i + 1][2]], color='b')

        # Find the midpoint of the segment to place the segment number
        mid_x = (points[i][0] + points[i + 1][0]) / 2
        mid_y = (points[i][1] + points[i + 1][1]) / 2
        mid_z = (points[i][2] + points[i + 1][2]) / 2

        # Add segment number at the midpoint
        ax1.text(mid_x, mid_y, mid_z, str(i + 1), color='black', fontsize=12, ha='center')


    # Set labels and title
    ax1.set_xlabel('x')
    ax1.set_ylabel('y')
    ax1.set_zlabel('z')
    ax1.set_title("3d plot")

    # 2D axis (XY plane)
    ax2 = fig.add_subplot(122)

    # Plot the points in 2D (xy-plane projection)
    ax2.scatter(x_coords, y_coords, c='r', marker='o')

    # Plot the line segments in 2D
    for i in range(len(points) - 1):
        ax2.plot([points[i][0], points[i + 1][0]],
                 [points[i][1], points[i + 1][1]], color='b')

        # Find the midpoint of the segment to place the segment number
        mid_x = (points[i][0] + points[i + 1][0]) / 2
        mid_y = (points[i][1] + points[i + 1][1]) / 2

        # Add segment number at the midpoint
        ax2.text(mid_x, mid_y, str(i + 1), color='black', fontsize=12, ha='center')


    # Plot the intersection points in 2D
    for intersect in intersections:
        #print(intersect)
        ax2.scatter(intersect[0][0], intersect[0][1], color='g', s=100, label=str(intersect[1][0]) + ", " + str(intersect[1][1]))

    # Set labels and title for 2D plot
    ax2.set_xlabel('x')
    ax2.set_ylabel('y')
    ax2.set_title("xy plane")
    ax2.legend()

    # Show both plots
    plt.tight_layout()
    plt.show()

def find_intersections_ordered(points):
    points2d = project_to_xy(points)
    points2d = points2d + [points2d[0]]
    points3d = points + [points[0]]

    # precompute cumulative distances
    cumulative_lengths = [0.0]
    for i in range(1, len(points2d)):
        cumulative_lengths.append(cumulative_lengths[-1] + distance(points2d[i-1], points2d[i]))

    intersections = []
    for i in range(len(points2d) - 1):
        for j in range(i + 1, len(points2d) - 1):
            intersect = segments_intersect(points2d[i], points2d[i+1], points2d[j], points2d[j+1])
            if intersect:
                # position along segment i
                t_i = distance(points2d[i], intersect) / distance(points2d[i], points2d[i+1])
                pos_i = cumulative_lengths[i] + t_i * distance(points2d[i], points2d[i+1])
                # position along segment j
                t_j = distance(points2d[j], intersect) / distance(points2d[j], points2d[j+1])
                pos_j = cumulative_lengths[j] + t_j * distance(points2d[j], points2d[j+1])

                # use the earlier position along the path
                path_position = min(pos_i, pos_j)
                # intersections.append((intersect, (i+1, j+1), path_position))

                # compute z at intersection for segment i
                t_i = distance(points2d[i], intersect) / distance(points2d[i], points2d[i+1])
                z_i = points3d[i][2] + t_i * (points3d[i+1][2] - points3d[i][2])

                # compute z at intersection for segment j
                t_j = distance(points2d[j], intersect) / distance(points2d[j], points2d[j+1])
                z_j = points3d[j][2] + t_j * (points3d[j+1][2] - points3d[j][2])

                # order the pair so higher segment comes first
                if z_i >= z_j:
                    seg_pair = (i+1, j+1)
                else:
                    seg_pair = (j+1, i+1)

                intersections.append((intersect, seg_pair, path_position))


    # sort intersections by order along path
    intersections.sort(key=lambda x: x[2])
    return intersections


def split_segments(points):
    """Split 3D path segments at intersections, renumbering so each sub-segment has its own ID.
    Also updates intersection labels to reflect only the two subsegments adjacent to each intersection.
    """
    points2d = project_to_xy(points)
    points2d = points2d + [points2d[0]]  # close loop
    points3d = points + [points[0]]

    # Step 1: get intersections (pos, (i, j))
    intersections = [(pos, pair) for (pos, pair, _) in find_intersections_ordered(points)]
    # print(intersections)

    # Step 2: assign intersections to parent segments (indexed 0..n-1)
    segment_splits = {i: [] for i in range(len(points2d) - 1)}
    for inter, (i, j) in intersections:
        # i and j are 1-based in your original data; convert to 0-based
        segment_splits[i - 1].append(inter)
        segment_splits[j - 1].append(inter)

    # Step 3: rebuild new sub-segments
    new_segments = []
    label = 1
    segment_id_to_labels = {i: [] for i in range(len(points2d) - 1)}

    for i in range(len(points2d) - 1):
        p1_2d, p2_2d = points2d[i], points2d[i + 1]
        p1_3d, p2_3d = points3d[i], points3d[i + 1]
        splits = segment_splits[i]

        splits_sorted = sorted(splits, key=lambda s: distance(p1_2d, s))

        last2d, last3d = p1_2d, p1_3d
        for s in splits_sorted:
            # t is the fraction along the segment where the split happens
            seg_len = distance(p1_2d, p2_2d)
            # guard against degenerate zero-length segment
            t = distance(p1_2d, s) / seg_len if seg_len != 0 else 0.0
            s3d = (s[0], s[1], p1_3d[2] + t * (p2_3d[2] - p1_3d[2]))

            new_segments.append((last3d, s3d, label))
            segment_id_to_labels[i].append(label)
            last2d, last3d = s, s3d
            label += 1

        # final piece to the segment endpoint
        new_segments.append((last3d, p2_3d, label))
        segment_id_to_labels[i].append(label)
        label += 1

    # Step 4: Recombine labels across non-intersection joins (keeps behavior same)
    intersection_points = [inter for inter, _ in intersections]
    for k in range(len(new_segments) - 1):
        end_curr = new_segments[k][1][:2]
        if not any(end_curr == inter for inter in intersection_points):
            p1, p2, _ = new_segments[k + 1]
            _, _, curr_label = new_segments[k]
            new_segments[k + 1] = (p1, p2, curr_label)
        else:
            p1, p2, _ = new_segments[k + 1]
            _, _, curr_label = new_segments[k]
            new_segments[k + 1] = (p1, p2, curr_label + 1)

    # Wrap final label (keep same logic)
    p1, p2, _ = new_segments[-1]
    new_segments[-1] = (p1, p2, 1)
    if len(intersection_points) != 0:
        index = 0
        while not any(new_segments[-1 - index][0][:2] == inter for inter in intersection_points):
            p1, p2, _ = new_segments[-2 - index]
            new_segments[-2 - index] = (p1, p2, 1)
            index += 1

    # ===== NEW: smart intersection labeling =====
    updated_intersections = []

    def find_adjacent_labels(segment_index, inter_point):
        """
        Return up to two labels adjacent to inter_point along the given original segment_index (0-based).
        Uses segment_id_to_labels and segment_splits to determine which subsegment interval contains inter_point.
        """
        # use points2d (closed) so segment_index+1 is valid (handles last/closing segment)
        p1_2d = points2d[segment_index]
        p2_2d = points2d[segment_index + 1]

        # splits along this segment in order (may be empty)
        splits_sorted = sorted(segment_splits.get(segment_index, []), key=lambda s: distance(p1_2d, s))

        labels = segment_id_to_labels.get(segment_index, [])

        # if there were no splits, the segment wasn't divided: return its current label(s)
        if not splits_sorted:
            return labels[:]  # copy

        seg_len = distance(p1_2d, p2_2d)
        # parametric t for intersection (guard degenerate)
        t_inter = distance(p1_2d, inter_point) / seg_len if seg_len != 0 else 0.0

        # compute t values for each split location
        t_splits = []
        for s in splits_sorted:
            t_splits.append(distance(p1_2d, s) / seg_len if seg_len != 0 else 0.0)

        # labels correspond to intervals between splits.
        # there are len(t_splits)+1 labels; label indices: 0 .. m
        m = len(t_splits)

        # find first split index where t_inter <= t_splits[idx]
        found_idx = None
        for idx in range(m):
            if t_inter < t_splits[idx]:
                found_idx = idx
                break

        if found_idx is None:
            # intersection is beyond last split -> adjacent are last two labels
            if len(labels) >= 2:
                return labels[-2:]
            else:
                return labels[:]
        else:
            # intersection is in interval:
            # if found_idx == 0 -> interval 0 (before first split): adjacent labels [labels[0], labels[1]] if possible
            # else interval k -> adjacent labels are labels[k-1], labels[k]
            if found_idx == 0:
                if len(labels) >= 2:
                    return labels[0:2]
                else:
                    return labels[:]
            else:
                # k = found_idx
                k = found_idx
                # ensure we don't exceed bounds
                start = max(0, k - 1)
                end = min(len(labels), k + 1)
                return labels[start:end]

    # Build updated intersections: each item is (pos, (labels_over..., labels_under...)) flattened
    for pos, (i, j) in intersections:
        # i, j were 1-based; convert to 0-based
        labels_i = find_adjacent_labels(i - 1, pos)
        labels_j = find_adjacent_labels(j - 1, pos)
        # flatten into a single tuple (over_labels..., under_labels...)
        updated_intersections.append((pos, tuple(labels_i + labels_j)))

    # Determine crossing direction
    more_updated_intersections = []
    pd_code = []
    for i in range(len(updated_intersections)):
      label = updated_intersections[i][1]
      idxa, idxb, idxc, idxd = label[0] - 1, label[1] - 1, label[2] - 1, label[3] - 1
      a = new_segments[idxa][0][:2]
      b = new_segments[idxb][1][:2]
      c = new_segments[idxc][0][:2]
      d = new_segments[idxd][1][:2]
      ab = (b[1] - a[1], b[0] - a[0])
      ac = (c[1] - a[1], c[0] - a[0])
      cross = ab[0] * ac[1] - ab[1] * ac[0]
      if cross > 0:
        label = (label[2], label[1], label[3], label[0])
      else:
        label = (label[2], label[0], label[3], label[1])
      label = (new_segments[label[0] - 1][2], new_segments[label[1] - 1][2], new_segments[label[2] - 1][2], new_segments[label[3] - 1][2])
      pd_code.append(label)
      more_updated_intersections.append((updated_intersections[i][0], label))

    pd_code = sorted(pd_code, key=lambda t: t[0])

    return new_segments, pd_code, more_updated_intersections


def plot_3d_points_and_segments2(points):
    """Plot segments with renumbered labels and intersections using 4-label tuples."""
    new_segments, pd_code, updated_intersections = split_segments(points)
    print("PD code:")
    print(pd_code)

    # Create figure
    fig = plt.figure(figsize=(14, 7))

    # === 3D plot ===
    ax1 = fig.add_subplot(121, projection='3d')
    for p1, p2, label in new_segments:
        ax1.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color='b')
        mid_x, mid_y, mid_z = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2, (p1[2]+p2[2])/2
        ax1.text(mid_x, mid_y, mid_z, str(label), color='black', fontsize=10, ha='center')
    ax1.set_title("3D plot of knot")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax1.set_zlabel("$z$")

    # === 2D projection ===
    ax2 = fig.add_subplot(122)
    for p1, p2, label in new_segments:
        ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color='b')
        mid_x, mid_y = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax2.text(mid_x, mid_y, str(label), color='black', fontsize=10, ha='center')

    # === Draw updated intersections ===
    if updated_intersections:
        for inter, label_tuple in updated_intersections:
            # label_tuple looks like (7, 8, 4, 5)
            ax2.scatter(inter[0], inter[1], color='g', s=80)
            ax2.text(inter[0], inter[1], str(label_tuple),
                     color='green', fontsize=9, ha='left')

    ax2.set_title("2D projection of knot")
    plt.xlabel("$x$")
    plt.ylabel("$y$")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    points = []

    with open(input_file, "r") as f:
        for line in f:
            parts = line.strip().split()
            x, y, z = map(float, parts)
            points.append((x, y, z))

    _, pd_code, __ = split_segments(points)

    with open(output_file, "w") as f:
        f.write(str(pd_code))

    if len(sys.argv) > 3 and sys.argv[3] == "plot":
        plot_3d_points_and_segments2(points)

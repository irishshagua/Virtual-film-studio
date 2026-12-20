"""Read the 22 joint ZXY BVH in Bandai Namco Research motion dataset 1."""

from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

assets = Path(__file__).resolve().parents[2]


def read_walk(path):
    head, body = path.read_text().split("MOTION")
    names, parents, stack = [], [], []
    for line in head.splitlines():
        words = line.split()
        if not words:
            continue
        if words[0] in ("JOINT", "ROOT"):
            names.append(words[1])
            parents.append(stack[-1] if stack else -1)
        elif words[0] == "{":
            stack.append(len(names) - 1)
        elif words[0] == "}":
            stack.pop()
    rows = body.strip().splitlines()
    data = np.fromstring(" ".join(rows[2:]), sep=" ").reshape(-1, len(names), 6)
    pos = data[:, :, :3].copy()
    rot = Rotation.from_euler(
        "ZXY", data[:, :, 3:].reshape(-1, 3), degrees=True
    ).as_matrix()
    rot = rot.reshape(len(pos), len(names), 3, 3)
    for i, j in enumerate(parents[1:], 1):
        pos[:, i] = pos[:, j] + np.einsum("ijk,ik->ij", rot[:, j], pos[:, i])
        rot[:, i] = rot[:, j] @ rot[:, i]
    return names, pos[:, :, [2, 0, 1]] * 0.01


names, walk = read_walk(assets / "walk.bvh")

# Four complete strides. Remove forward travel before closing the seam.
start, period = 16, 130
travel = walk[start + period, 1, 0] - walk[start, 1, 0]
rate = travel / period
local = walk.copy()
local[:, :, 0] -= (walk[start, 1, 0] + (np.arange(len(walk)) - start) * rate)[:, None]
loop = local[start : start + period + 1].copy()
for i in range(-6, 7):
    alpha = 0.5 + 0.5 * np.sin(i * np.pi / 12)
    loop[i % period] = (
        alpha * local[start + i] + (1 - alpha) * local[start + period + i]
    )
loop[-1] = loop[0]
sample = CubicSpline(np.arange(period + 1), loop, bc_type="periodic")
scale = 1.134


def ease(a, b, x):
    v = min(1, max(0, (x - a) / (b - a)))
    return v * v * (3 - 2 * v)


def ramp(v, d=0.5):
    return 0 if v < 0 else v * v / (2 * d) if v < d else v - d / 2


def performance(t, rear):
    # Decelerate to double support, check the radio, then accelerate.
    hold = ease(3.2, 3.8, t) * (1 - ease(5.5, 6.1, t)) if rear else 0
    radio = ease(3.4, 4.14, t) * (1 - ease(5.18, 5.91, t)) if rear else 0
    clock = 26 * (t - ramp(t - 3.1) + ramp(t - 5.62)) + 2 if rear else 24.7 * t
    p = sample(clock % period)
    p[:, 0] += clock * rate
    p *= scale
    p[:, 0] += -2.96 if rear else 0
    p[:, 1] += 0.56 if rear else 0
    if rear:
        p[:14, 2] += hold * (0.022 + 0.006 * np.sin(t * 5))
        p[:14, 0] -= hold * 0.052
    # Counter the weight of the pack with a small, whole-spine lean.
    p[2:14, 0] += 0.126 * (p[2:14, 2] - p[1, 2])
    if rear:
        # Extend the two contacts around the stop, while keeping the planted
        # boots at fixed world coordinates throughout the radio exchange.
        for leg, xy, on, off in [
            (14, [1.55, 0.65], 3.42, 6.42),
            (18, [0.98, 0.49], 2.82, 5.86),
        ]:
            weight = ease(on - 0.15, on, t) * (1 - ease(off, off + 0.21, t))
            shift = weight * (xy - p[leg + 2, :2])
            p[leg + 2, :2] += shift
            p[leg + 1, :2] += 0.5 * shift
    for side, arm, leg in [(1, 7, 14), (-1, 11, 18)]:
        # Keep the gloves clear of the utility belt.
        p[arm : arm + 3, 1] += side * np.array([0.094, 0.088, 0.074])
        p[arm + 2, 2] -= 0.046
        p[arm + 2, 0] += 0.048
        p[leg : leg + 4, 1] += side * 0.031
        if rear:
            for j, offset in [
                (1, [0.035, side * 0.262, 0.15]),
                (2, [0.088, side * 0.266, -0.10]),
            ]:
                p[arm + j] += hold * (p[1] + offset - p[arm + j])
            if side < 0:
                p[arm + 1] += radio * (p[1] + [0.241, -0.26, 0.20] - p[arm + 1])
                p[arm + 2] += radio * (p[1] + [0.171, -0.144, 0.456] - p[arm + 2])
    return p, radio, hold


def pose(t, lock=True):
    from geometry import X, Z, basis, pitch, yaw

    bones = np.tile(np.eye(4), (31, 1, 1))
    feet = []

    def put(n, p, r):
        bones[n, :3, :3] = r
        bones[n, :3, 3] = p

    def limb(n, a, b, length):
        orient = basis(a - b)
        orient[:, 2] *= np.linalg.norm(b - a) / length
        put(n, a, orient)

    for j in range(2):
        p, radio, hold = performance(t, j)
        off = j * 15
        put(off, p[1], yaw(0.12 * np.sin(4.78 * t + j)))
        chest = basis(p[4] - p[1], np.cross(p[7] - p[11], Z))
        put(off + 1, p[1], chest)
        turn = 0.15 * np.sin(2 * t + j)
        if j:
            turn += 1.35 * ease(2.3, 3.5, t) * (1 - ease(4.3, 5.9, t)) - 0.54 * radio
        else:
            turn += 1.24 * ease(4.35, 5.3, t) * (1 - ease(5.96, 6.8, t))
        put(
            off + 2,
            p[5] + Z * 0.086 + X * 0.042,
            yaw(turn) @ pitch(-0.108 + 0.04 * np.sin(t * 5) - 0.14 * radio),
        )
        for i, (side, a, l) in enumerate([(1, 7, 14), (-1, 11, 18)]):
            n = off + 3 + i * 6
            limb(n, p[a], p[a + 1], 0.314)
            limb(n + 1, p[a + 1], p[a + 2], 0.281)
            hand = basis(p[a + 1] - p[a + 2])
            put(n + 2, p[a + 2], hand)
            # Map toe pitch to the boot sole and constrain the lowest corner.
            foot = p[l + 2].copy()
            if lock:
                shift = offsets(t)[2 * j + i]
                foot[:2] += shift
                p[l + 1, :2] += 0.5 * shift
            delta = p[l + 3] - p[l + 2]
            angle = (
                0.78
                * np.clip(np.arctan2(delta[2], delta[0]) + 0.59, -1.02, 0.52)
                * (1.0 - hold)
            )
            if abs(angle) < 0.11:
                angle *= ease(0.015, 0.11, abs(angle))
            low = 0.143 * np.cos(angle) + max(
                -0.218 * np.sin(angle), 0.096 * np.sin(angle)
            )
            lift = (1 - hold) * max(0.0, min(foot[2] - 0.147, p[l + 3, 2] - 0.056))
            foot[2] = low + lift
            feet.append([foot[0], foot[1], lift, angle])
            limb(n + 3, p[l], p[l + 1], 0.444)
            limb(n + 4, p[l + 1], foot, 0.44)
            put(n + 5, foot, yaw(0.076 * side) @ pitch(angle))
    return bones, feet


def contact_offsets():
    """Keep the stance foot at its median contact point, fading through swing."""
    ts = np.arange(-12, 260) / 24
    feet = np.array([pose(t, lock=False)[1] for t in ts])
    corrections = np.zeros((len(ts), 4, 2))
    for j in range(4):
        f = feet[:, j]
        flat = (f[:, 2] < 0.005) & (np.abs(f[:, 3]) < 0.12)
        changes = np.diff(np.r_[0, flat, 0])
        for a, b in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)):
            if b - a < 2:
                continue
            anchor = np.median(f[a:b, :2], axis=0)
            corrections[a:b, j] = anchor - f[a:b, :2]
            for i in range(1, 4):
                if a >= i:
                    corrections[a - i, j] += corrections[a, j] * ease(4, 0, i)
                if b + i <= len(ts):
                    corrections[b + i - 1, j] += corrections[b - 1, j] * ease(4, 0, i)
    return CubicSpline(ts, corrections)


offsets = contact_offsets()

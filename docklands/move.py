"""Camera paths in metres. The distance cue follows the lead scout's mean speed."""

from math import cos, sin

from motion import ease, rate, scale


def approach(t):
    # The first move is a high, wide view along the river. Bring the camera
    # down to chest level as the rear scout radios, then arc round the lead.
    slide = ease(-0.65, 7.8, t)
    settle = ease(3.9, 10, t)
    depth = 3.49 + 14.5 * (1 - slide) ** 2 + 0.88 * (1 - settle)
    pan = 0.724 - 0.193 * ease(0.1, 5.15, t) + 0.145 * ease(5.15, 10, t)
    lens = 0.685 + 0.086 * settle
    # Compose in screen space, independent of the vertical bob of the stride.
    screen_x = 0.388 + 0.312 * ease(0.25, 5.1, t) - 0.063 * settle
    side = (screen_x - 0.5) * depth / lens
    height = 0.93 + 0.257 * (depth - 3.49) + 0.015 * sin(1.7 * t)
    eye = (
        t * 24.7 * rate * scale + depth * sin(pan) - side * cos(pan),
        -depth * cos(pan) - side * sin(pan),
        height,
    )
    horizon = (
        0.49
        - 0.147 * (1 - ease(0.5, 5.8, t))
        + (height - 0.96) * lens * 16 / (9 * depth)
    )
    return eye, pan, lens, horizon


def tracking(t):
    pan = 0.668 + 0.029 * sin(0.54 * t) - 0.059 * ease(5, 9, t)
    eye = (1.76 + 1.106 * t, -3.48 + 0.165 * sin(0.66 * t), 1.04 + 0.029 * cos(1.7 * t))
    return eye, pan, 0.654 + 0.025 * sin(0.83 * t), 0.47 + 0.005 * sin(1.2 * t)

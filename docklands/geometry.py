"""Generate skinned hard surfaces. Local +X is forward and +Z is up."""

from math import cos, pi, sin

import numpy as np

# material IDs shared with surface.frag
CLOTH, PLATE, EDGE, GLASS, ORANGE, EMIT, STEEL, BLACK, LIGHT, STONE = range(10)
X, Y, Z = np.eye(3)


def unit(v):
    return v / max(1e-8, np.linalg.norm(v))


def basis(up=Z, forward=X):
    z = unit(up)
    y = unit(np.cross(z, forward))
    return np.column_stack((np.cross(y, z), y, z))


def yaw(angle):
    return np.array(
        [[cos(angle), -sin(angle), 0], [sin(angle), cos(angle), 0], [0, 0, 1]]
    )


def pitch(angle):
    return np.array(
        [[cos(angle), 0, -sin(angle)], [0, 1, 0], [sin(angle), 0, cos(angle)]]
    )


class Mesh:
    def __init__(self):
        self.vertices = []
        self.bone = 0

    def profile(
        self, centre, rows, mat, segments=12, shape=0.68, rotation=None, soft=0.77
    ):
        """Loft superellipses with changing radii and centre offset."""
        if rotation is None:
            rotation = np.eye(3)
        rings = []
        for z, rx, ry, dx in rows:
            a = (np.arange(segments) + 0.5) * 2 * pi / segments
            co, si = np.cos(a), np.sin(a)
            x = dx + rx * np.sign(co) * abs(co) ** shape
            y = ry * np.sign(si) * abs(si) ** shape
            rings.append(np.array(centre) + np.stack([x, y, x * 0 + z], 1) @ rotation.T)
        rings = np.array(rings)
        faces = []
        for j in range(len(rings) - 1):
            for i in range(segments):
                k = (i + 1) % segments
                faces.extend(
                    [[(j, i), (j, k), (j + 1, k)], [(j, i), (j + 1, k), (j + 1, i)]]
                )
        for i in range(1, segments - 1):
            faces.extend(
                [[(0, 0), (0, i + 1), (0, i)], [(-1, 0), (-1, i), (-1, i + 1)]]
            )
        f = np.array(faces)
        pts = rings[f[:, :, 0], f[:, :, 1]]
        norm = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
        norm /= np.maximum(1e-10, np.linalg.norm(norm, axis=1, keepdims=True))
        smooth = np.zeros_like(rings)
        for t in range(3):
            np.add.at(smooth, (f[:, t, 0], f[:, t, 1]), norm)
        smooth /= np.maximum(1e-10, np.linalg.norm(smooth, axis=2, keepdims=True))
        ns = soft * smooth[f[:, :, 0], f[:, :, 1]] + (1 - soft) * norm[:, None, :]
        ids = np.broadcast_to([mat, self.bone], (*pts.shape[:2], 2))
        self.vertices.append(np.concatenate([pts, ns, ids], axis=2).reshape(-1, 8))

    def block(self, p, size, m, rot=None, roundness=0.16):
        a, b, h = np.array(size) * 0.5
        r = min(a, b, h) * roundness
        self.profile(
            p,
            [
                (-h, a - r, b - r, 0),
                (-h + r, a, b, 0),
                (h - r, a, b, 0),
                (h, a - r, b - r, 0),
            ],
            m,
            8,
            0.16,
            rot,
            0.18,
        )

    def wire(self, a, b, r, m):
        delta = np.subtract(b, a)
        length = np.linalg.norm(delta)
        self.profile(
            a,
            [(0, r, r, 0), (length, r, r, 0)],
            m,
            8,
            1,
            basis(delta, Y if abs(unit(delta)[0]) > 0.95 else X),
            0.65,
        )

    def pack(self):
        return np.concatenate(self.vertices).astype("f")


def armour(m, base):
    m.bone = base
    m.profile(
        [0, 0, 0],
        [(-0.10, 0.10, 0.14, 0), (-0.035, 0.133, 0.18, 0), (0.09, 0.124, 0.164, 0)],
        CLOTH,
    )
    m.block([0, 0, 0.057], [0.289, 0.37, 0.09], BLACK)
    for k in (-1, 1):
        for i in range(3):
            x = 0.133 - i * 0.082
            m.block([x, k * 0.17, 0.028], [0.076, 0.071, 0.138], CLOTH)
            m.block([x, k * 0.204, 0.061], [0.068, 0.011, 0.054], EDGE)
            m.block([x, k * 0.21, 0.04], [0.018, 0.012, 0.026], BLACK)
        m.block([0.145, k * 0.083, 0.046], [0.055, 0.084, 0.085], EDGE)
    m.block([0.15, 0, 0.063], [0.04, 0.087, 0.055], STEEL)
    # Torso, articulated abdominal plates, ballistic collar and field pack.
    m.bone = base + 1
    m.profile(
        [0, 0, 0],
        [
            (0.008, 0.114, 0.157, 0),
            (0.18, 0.115, 0.151, 0),
            (0.32, 0.147, 0.206, 0),
            (0.42, 0.109, 0.213, 0),
            (0.477, 0.081, 0.099, 0),
            (0.555, 0.076, 0.084, 0),
        ],
        CLOTH,
    )
    for i in range(3):
        m.block(
            [0.113, 0, 0.137 + 0.058 * i],
            [0.064, 0.239 + i * 0.018, 0.060],
            EDGE,
            pitch(-0.13),
        )
    m.block([-0.16, 0, 0.302], [0.116, 0.31, 0.324], BLACK)
    m.block([-0.21, 0, 0.321], [0.066, 0.26, 0.263], EDGE)
    for j in range(6):
        m.block([-0.245, 0, 0.344 + j * 0.013], [0.009, 0.193, 0.007], BLACK)
    m.wire([-0.189, 0.125, 0.437], [-0.213, 0.125, 0.708], 0.004, BLACK)
    for k in (-1, 1):
        m.profile(
            [0, k * 0.089, 0],
            [
                (0.231, 0.027, 0.059, 0.127),
                (0.277, 0.035, 0.092, 0.146),
                (0.351, 0.038, 0.106, 0.148),
                (0.418, 0.03, 0.096, 0.113),
                (0.444, 0.019, 0.045, 0.089),
            ],
            PLATE,
            8,
            0.34,
            yaw(-k * 0.18),
            0.12,
        )
        m.block([0.114, k * 0.153, 0.398], [0.062, 0.056, 0.132], BLACK, pitch(-0.49))
        m.block([0.147, k * 0.153, 0.399], [0.039, 0.061, 0.041], STEEL, pitch(-0.49))
        m.block([0.186, k * 0.081, 0.334], [0.012, 0.07, 0.017], EDGE)
        m.block([0.193, k * 0.081, 0.336], [0.009, 0.046, 0.006], ORANGE)
    m.block([0.188, 0, 0.32], [0.062, 0.084, 0.116], BLACK)
    m.block([0.217, 0, 0.33], [0.01, 0.058, 0.065], EDGE)
    m.block([0.225, 0, 0.341], [0.008, 0.034, 0.006], EMIT)
    for i in range(5):
        m.profile(
            [0, 0, 0.46 + 0.014 * i],
            [(-0.006, 0.103, 0.119, 0), (0.005, 0.103, 0.119, 0)],
            BLACK,
        )
    # Helmet with brow, shaped external visor, comms and chin seal.
    m.bone = base + 2
    m.profile(
        [0, 0, 0],
        [
            (-0.126, 0.081, 0.086, 0.02),
            (-0.073, 0.129, 0.117, 0.012),
            (0.036, 0.146, 0.126, 0),
            (0.103, 0.111, 0.105, -0.017),
            (0.142, 0.072, 0.077, -0.015),
            (0.155, 0.032, 0.048, -0.017),
        ],
        EDGE,
        16,
        0.78,
    )
    m.profile(
        [0, 0, 0],
        [
            (0.026, 0.155, 0.137, 0.004),
            (0.082, 0.138, 0.136, -0.005),
            (0.142, 0.083, 0.093, -0.012),
            (0.16, 0.041, 0.048, -0.014),
        ],
        PLATE,
        16,
        0.68,
    )
    m.profile(
        [0, 0, 0],
        [
            (-0.069, 0.05, 0.083, 0.113),
            (-0.036, 0.088, 0.123, 0.094),
            (0.048, 0.092, 0.128, 0.088),
            (0.071, 0.061, 0.104, 0.096),
        ],
        GLASS,
        24,
        0.82,
        soft=0.86,
    )
    m.block([0.123, 0, 0.067], [0.111, 0.221, 0.019], EDGE, pitch(-0.074))
    m.block([0.112, 0, -0.093], [0.087, 0.148, 0.066], BLACK, pitch(-0.28))
    for j in range(3):
        m.block([0.159, 0, -0.116 + 0.013 * j], [0.014, 0.078, 0.005], STEEL)
    for k in (-1, 1):
        m.block(
            [0.078, k * 0.094, -0.067], [0.124, 0.045, 0.066], PLATE, yaw(-k * 0.53)
        )
        m.block([-0.033, k * 0.125, -0.027], [0.115, 0.046, 0.154], BLACK)
        m.block([-0.027, k * 0.15, -0.021], [0.079, 0.022, 0.111], PLATE)
        m.block([-0.021, k * 0.164, -0.003], [0.055, 0.009, 0.012], ORANGE)
        m.block([0.086, k * 0.117, -0.027], [0.033, 0.013, 0.012], EMIT)
    for i, k in enumerate([1, -1]):
        m.bone = base + 3 + 6 * i
        # The joints carry local -Z along each limb.
        m.profile(
            [0, 0, 0],
            [
                (-0.344, 0.068, 0.07, 0),
                (-0.246, 0.093, 0.083, 0),
                (-0.125, 0.089, 0.092, 0),
                (0.035, 0.081, 0.084, 0),
            ],
            CLOTH,
        )
        m.profile(
            [0, k * 0.021, 0],
            [
                (-0.14, 0.111, 0.096, 0),
                (-0.12, 0.116, 0.107, 0),
                (0.011, 0.108, 0.103, 0),
                (0.065, 0.064, 0.061, 0),
            ],
            PLATE,
            10,
            0.64,
            soft=0.32,
        )
        m.profile(
            [0, k * 0.021, 0],
            [(-0.115, 0.116, 0.11, 0), (-0.087, 0.115, 0.11, 0)],
            ORANGE,
        )
        m.block([0, k * 0.129, -0.058], [0.076, 0.007, 0.012], BLACK)
        for q in range(3):
            m.block(
                [-0.023 + q * 0.018, k * 0.132, -0.058], [0.01, 0.006, 0.007], STEEL
            )
        m.block([0, k * 0.124, -0.03], [0.058, 0.01, 0.025], EDGE)
        for z in (-0.166, -0.226, -0.255, -0.278):
            m.profile(
                [0, 0, z],
                [
                    (-0.012, 0.086, 0.084, 0.0),
                    (0, 0.095, 0.086, 0.0),
                    (0.015, 0.086, 0.08, 0.0),
                ],
                CLOTH,
                12,
                0.87,
                pitch(z * 0.8),
            )
        m.block([0, 0, -0.197], [0.192, 0.18, 0.045], BLACK)
        m.bone += 1
        m.profile(
            [0, 0, 0],
            [
                (-0.304, 0.05, 0.048, 0),
                (-0.119, 0.081, 0.071, 0),
                (0.042, 0.073, 0.068, 0),
            ],
            CLOTH,
        )
        m.profile(
            [0, k * 0.036, 0],
            [
                (-0.231, 0.057, 0.032, 0),
                (-0.105, 0.084, 0.054, 0),
                (-0.049, 0.077, 0.055, 0),
            ],
            PLATE,
            8,
            0.47,
            soft=0.22,
        )
        m.block([0, 0, -0.247], [0.128, 0.128, 0.045], BLACK)
        m.block([-0.065, 0, 0.003], [0.054, 0.129, 0.113], EDGE)
        m.block([0.01, k * 0.086, -0.113], [0.089, 0.019, 0.086], EDGE)
        for q in range(3):
            m.block(
                [0.018, k * 0.098, -0.101 - q * 0.015], [0.058, 0.008, 0.006], BLACK
            )
        m.bone += 1
        m.block([0, 0, -0.041], [0.107, 0.072, 0.117], BLACK)
        m.block([0, k * 0.033, -0.027], [0.085, 0.024, 0.072], EDGE)
        for f in range(4):
            x = -0.039 + 0.026 * f
            m.wire(
                [x, 0, -0.08],
                [x + 0.004, -k * 0.016, -0.14 + 0.006 * abs(f - 2)],
                0.014,
                BLACK,
            )
            m.wire(
                [x + 0.004, -k * 0.016, -0.14 + 0.006 * abs(f - 2)],
                [x + 0.008, -k * 0.046, -0.145],
                0.013,
                CLOTH,
            )
        m.wire([0.044, -k * 0.01, -0.02], [0.068, -k * 0.046, -0.097], 0.022, BLACK)
        m.bone += 1
        m.profile(
            [0, 0, 0],
            [
                (-0.468, 0.081, 0.078, 0),
                (-0.369, 0.102, 0.091, 0),
                (-0.188, 0.119, 0.099, 0),
                (0.04, 0.113, 0.103, 0),
            ],
            CLOTH,
        )
        m.profile(
            [0.034, 0, 0],
            [
                (-0.343, 0.068, 0.083, 0),
                (-0.267, 0.083, 0.102, 0),
                (-0.146, 0.089, 0.114, 0),
                (-0.108, 0.071, 0.092, 0),
            ],
            PLATE,
            10,
            0.42,
            soft=0.26,
        )
        m.block([0, 0, -0.203], [0.251, 0.229, 0.042], BLACK)
        m.block([0, k * 0.108, -0.232], [0.144, 0.079, 0.186], EDGE)
        m.block([0, k * 0.153, -0.261], [0.031, 0.021, 0.071], BLACK)
        m.block([0, k * 0.167, -0.262], [0.037, 0.012, 0.035], STEEL)
        m.block([0, k * 0.152, -0.197], [0.134, 0.014, 0.066], CLOTH)
        m.bone += 1
        m.profile(
            [0, 0, 0],
            [
                (-0.425, 0.065, 0.067, 0),
                (-0.306, 0.078, 0.073, 0),
                (-0.147, 0.094, 0.084, -0.014),
                (0.052, 0.09, 0.08, 0),
            ],
            CLOTH,
        )
        m.block([0.068, 0, 0], [0.084, 0.156, 0.132], EDGE, pitch(0.13))
        m.block([0.103, 0, 0], [0.035, 0.118, 0.089], PLATE, pitch(0.13))
        m.profile(
            [0.037, 0, 0],
            [
                (-0.334, 0.041, 0.058, 0),
                (-0.163, 0.066, 0.089, 0),
                (-0.093, 0.052, 0.082, 0),
            ],
            PLATE,
            8,
            0.42,
            soft=0.17,
        )
        m.block([0.039, k * 0.077, -0.192], [0.049, 0.021, 0.125], EDGE)
        m.block([0.044, k * 0.089, -0.175], [0.02, 0.007, 0.056], ORANGE)
        m.block([0, 0, -0.31], [0.161, 0.161, 0.038], EDGE)
        m.bone += 1
        m.block([0, 0, -0.008], [0.147, 0.145, 0.194], BLACK)
        m.profile(
            [0.063, 0, 0],
            [
                (-0.112, 0.161, 0.086, 0),
                (-0.058, 0.156, 0.085, 0),
                (-0.011, 0.095, 0.073, -0.044),
            ],
            CLOTH,
            16,
            0.56,
        )
        m.profile(
            [0.061, 0, 0],
            [
                (-0.143, 0.151, 0.078, 0),
                (-0.115, 0.161, 0.086, 0),
                (-0.10, 0.158, 0.085, 0),
            ],
            BLACK,
            16,
            0.39,
        )
        for a in range(7):
            m.block([a * 0.04 - 0.069, 0, -0.129], [0.022, 0.162, 0.024], CLOTH)
        m.block([-0.072, 0, -0.041], [0.04, 0.141, 0.116], EDGE)
        for j in range(5):
            m.block([0.087, 0, 0.035 - j * 0.019], [0.016, 0.107, 0.009], EDGE)


def set_dressing(m, push=False):
    m.bone = 30
    left = -108 if push else -27
    m.block([(35 + left) / 2, 3.54, 0.09], [35 - left, 0.38, 0.18], STONE)
    for i in range(-46 if push else -13, 15):
        x = i * 2.35
        m.block([x, 3.5, 0.619], [0.068, 0.068, 1.08], EDGE)
        m.block([x, 3.5, 0.241], [0.133, 0.135, 0.13], BLACK)
        m.block([x, 3.5, 1.126], [0.091, 0.091, 0.058], STEEL)
    for h in [0.431, 0.753, 1.116]:
        m.wire([left + 1, 3.5, h], [34, 3.5, h], 0.034 if h > 1 else 0.018, EDGE)
    for x in [-86, -68.5, -51, -33.5, -16, 1.5, 19] if push else [-16, 1.5, 19]:
        m.profile(
            [x, 3.24, 0],
            [
                (0, 0.149, 0.149, 0),
                (0.18, 0.149, 0.149, 0),
                (0.23, 0.095, 0.095, 0),
                (0.94, 0.09, 0.09, 0),
                (1, 0.061, 0.061, 0),
                (3.1, 0.045, 0.045, 0),
            ],
            BLACK,
        )
        m.profile(
            [x, 3.24, 0], [(3.04, 0.156, 0.156, 0), (3.48, 0.24, 0.24, 0)], LIGHT, 6
        )
        for i in range(6):
            a = (i + 0.5) * pi / 3
            m.wire(
                [x + 0.16 * cos(a), 3.24 + 0.16 * sin(a), 3.03],
                [x + 0.245 * cos(a), 3.24 + 0.245 * sin(a), 3.5],
                0.015,
                BLACK,
            )
        m.profile(
            [x, 3.24, 0],
            [(3.47, 0.31, 0.31, 0), (3.53, 0.31, 0.31, 0), (3.7, 0.063, 0.063, 0)],
            EDGE,
            6,
        )

    if push:
        # The wide angle sees the street side of the promenade.
        for i in range(-19, 12):
            x = i * 2.85
            m.profile(
                [x, -4.45, 0],
                [
                    (0, 0.124, 0.124, 0),
                    (0.07, 0.124, 0.124, 0),
                    (0.13, 0.088, 0.088, 0),
                    (0.71, 0.073, 0.073, 0),
                    (0.78, 0.088, 0.088, 0),
                    (0.83, 0.076, 0.076, 0),
                    (0.855, 0.035, 0.035, 0),
                ],
                BLACK,
                16,
                1.0,
            )
            for z in [0.63, 0.695]:
                m.profile(
                    [x, -4.45, z],
                    [(0, 0.081, 0.081, 0), (0.034, 0.081, 0.081, 0)],
                    PLATE,
                    16,
                    1.0,
                )

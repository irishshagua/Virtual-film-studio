"""Check the pose constraints, decode both streams and check picture and sound."""

import json
import subprocess
import sys

import numpy as np

from geometry import Mesh, armour
from motion import assets, pose
from move import approach


def stance():
    feet = np.array([pose(i / 24)[1] for i in range(240)])
    for leg in range(4):
        f = feet[:, leg]
        flat = (f[:, 2] < 0.005) & (abs(f[:, 3]) < 0.11)
        speed = np.linalg.norm(np.diff(f[:, :2], axis=0), axis=1)
        contact = flat[1:] & flat[:-1]
        assert contact.sum() > 40
        assert speed[contact].max() < 0.002, (leg, speed[contact].max())
    for i in [0, 2]:
        assert feet[:, i : i + 2, 2].min(axis=1).max() < 0.005
    print("240 poses passed, no planted boot moves more than 2 mm between frames")


def check_approach():
    """Project the animated vertices using the same basis as camera.glsl."""
    mesh = Mesh()
    armour(mesh, 0)
    vertices = np.unique(mesh.pack()[:, [0, 1, 2, 7]], axis=0)
    joints = vertices[:, 3].astype(int)
    points = np.column_stack([vertices[:, :3], np.ones(len(vertices))])
    lead_height = []
    for frame in range(240):
        t = frame / 24
        eye, pan, lens, horizon = approach(t)
        transforms, _ = pose(t)
        for base in (0, 15):
            world = np.einsum("ijk,ik->ij", transforms[base + joints, :3], points)
            x, y, z = (world - eye).T
            depth = -x * np.sin(pan) + y * np.cos(pan)
            assert depth.min() > 0.06, frame
            u = 0.5 + lens * (x * np.cos(pan) + y * np.sin(pan)) / depth
            v = horizon + lens * 16 / 9 * z / depth
            assert min(u.min(), v.min()) > 0.04 and max(u.max(), v.max()) < 0.96, frame
            if base == 0:
                lead_height.append(np.ptp(v))
    assert lead_height[0] < 0.16 and lead_height[-1] > 0.69
    print(
        f"Lead scout fills {lead_height[0]:.1%} to {lead_height[-1]:.1%} of frame height"
    )


def verify(h, push=False):
    title = "Quayside-Approach" if push else "Quayside"
    name = str(assets / f"{title}-{h}.mp4")
    secs, w = (10, 1280) if h == 720 else (2, 854)
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                name,
            ]
        )
    )
    v, a = data["streams"]
    assert v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p"
    assert (v["width"], v["height"]) == (w, h)
    assert v["avg_frame_rate"] == "24/1" and float(v["duration"]) == secs
    assert a["channels"] == 2 and a["codec_name"] == "aac"
    for text in ["Bandai Namco Research", "Smart Dublin", "CC BY-NC"]:
        assert text in data["format"]["tags"]["comment"]
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-i", name]
    pictures = subprocess.check_output(
        cmd + ["-vf", "scale=160:90", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    )
    frames = np.frombuffer(pictures, np.uint8).reshape(secs * 24, 90, 160)
    assert frames.std(axis=(1, 2)).min() > 12
    assert abs(np.diff(frames.astype(float), axis=0)).mean(axis=(1, 2)).min() > 0.3
    pcm = np.frombuffer(subprocess.check_output(cmd + ["-f", "f32le", "-"]), "<f4")
    assert abs(len(pcm) - secs * 96000) < 2048
    assert 0.001 < pcm.std() < 0.18 and abs(pcm).max() < 1
    print(name, len(frames), "frames, stereo peak", round(float(abs(pcm).max()), 3))


if __name__ == "__main__":
    stance()
    if "--push" in sys.argv:
        check_approach()
    for height in sys.argv[1:]:
        if height != "--push":
            verify(int(height), "--push" in sys.argv)

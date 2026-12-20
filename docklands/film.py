"""Generate Quayside from the baked far bank, walking performance and live 3D set."""

import subprocess
import sys
import wave
from random import Random

import numpy as np
from PIL import ImageDraw
from scipy.signal import butter, sosfilt

from camera import Camera
from motion import assets, pose
from move import approach

fps = 24
credit = (
    "Smart Dublin / Dublin City Council, Docklands SDZ, modified geometry, lighting, "
    "texture sizes and skyline, https://data.smartdublin.ie/dataset/3d-data-hack-dublin-resources ; "
    "Bandai Namco Research Motiondataset 1, walk_normal_001, retargeted and edited, "
    "https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset ; "
    "CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/ ; "
    "Poly Haven CC0. Private non-commercial study."
)


def audio(seconds, push=False):
    rng = np.random.default_rng(2026)
    rate = 48000
    mix = np.zeros((seconds * rate, 2))

    def noise(samples, low, high):
        sos = butter(2, [low, high], fs=rate, btype="bandpass", output="sos")
        a = sosfilt(sos, rng.normal(size=samples))
        return a / a.std()

    def event(t, track, pan):
        i = int(t * rate)
        count = min(len(mix) - i, len(track))
        if count > 0:
            mix[i : i + count] += track[:count, None] * [1 - pan, 1 + pan]

    for ch in range(2):
        mix[:, ch] = (
            noise(len(mix), 310, 8400) * 0.011 + noise(len(mix), 52, 440) * 0.015
        )
    # Distant traffic passing behind the camera.
    t = np.arange(len(mix)) / rate
    for at in [1.4, 8.5]:
        v = t - at
        mix += (noise(len(t), 83, 1200) * 0.026 / (1 + v * v))[
            :, None
        ] * np.column_stack((1 - 0.76 * np.tanh(v), 1 + 0.76 * np.tanh(v)))
    for i in range(seconds * 52):
        x = np.arange(1700) / rate
        event(
            rng.uniform(0, seconds),
            np.sin(x * rng.uniform(7700, 31000))
            * np.exp(-x * 175)
            * rng.uniform(0.005, 0.047),
            rng.uniform(-0.75, 0.75),
        )
    # Time each boot sound to the end of the swing using the actual retargeted ankle.
    air = [False] * 4
    for i in range(fps * seconds * 2):
        now = i / (2 * fps)
        _, feet = pose(now)
        for k, (wx, wy, lift, angle) in enumerate(feet):
            if lift > 0.05:
                air[k] = True
            if air[k] and lift < 0.024 and angle > 0.06:
                air[k] = False
                x = np.arange(15600) / rate
                thud = noise(len(x), 50, 174) * np.exp(-x * 24)
                splash = noise(len(x), 520, 5900) * np.exp(-x * 20)
                roll = noise(len(x), 140, 670) * np.exp(-abs(x - 0.077) * 47)
                track = (thud * 0.118 + splash * 0.055 + roll * 0.064) * np.minimum(
                    1, x * 930
                )
                gain, pan = (1, 0.29) if k < 2 else (0.53, -0.26)
                if push:
                    (cx, cy, cz), yaw, _, _ = approach(now)
                    dx, dy = wx - cx, wy - cy
                    distance = np.sqrt(dx * dx + dy * dy + cz * cz)
                    gain = min(1.0, 4.0 / distance)
                    pan = (dx * np.cos(yaw) + dy * np.sin(yaw)) / distance
                event(now + 0.042, track * gain, pan)
    for at, pitch in [(3.97, 920), (4.13, 1220), (5.24, 710)]:
        x = np.arange(9600) / rate
        event(
            at,
            np.sin(2 * np.pi * x * pitch)
            * 0.066
            * np.exp(-x * 25)
            * np.minimum(1, x * 480),
            -0.25,
        )
    fade = np.linspace(0, 1, 8600)[:, None]
    mix[: len(fade)] *= fade
    mix[-len(fade) :] *= fade[::-1]
    with wave.open(str(assets / "quayside.wav"), "wb") as sound:
        sound.setparams((2, 2, rate, 0, "NONE", "NONE"))
        sound.writeframes((np.tanh(mix) * 32767).astype("<i2").tobytes())


def render(full, push=False):
    title = "Quayside-Approach" if push else "Quayside"
    h, seconds = (720, 10) if full else (480, 2)
    width = 1792 if full else 960
    camera = Camera(width, width * 9 // 16, push)
    audio(seconds, push)
    rng = Random(23)
    drops = [(rng.random(), rng.random(), rng.uniform(0.4, 1.3)) for _ in range(890)]
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(assets / "quayside.wav"),
        "-vf",
        f"scale=-2:{h}:flags=lanczos",
        "-metadata",
        "comment=" + credit,
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        str(assets / f"{title}-{h}.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(fps * seconds):
            t = i / fps
            frame = camera.render(t)
            rain = ImageDraw.Draw(frame, "RGBA")
            for x, y, speed in drops:
                u = (x - 0.218 * t * speed) % 1 * width
                v = ((y + 1.55 * t * speed) % 1.08 - 0.06) * frame.height
                length = width * 0.011 * speed
                rain.line(
                    (u, v, u - 0.25 * length, v + length),
                    (207, 219, 232, int(29 * speed)),
                )
            proc.stdin.write(frame.tobytes())
            if i % 24 == 0:
                print(i, "of", fps * seconds, flush=True)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(render("--full" in sys.argv, "--push" in sys.argv))

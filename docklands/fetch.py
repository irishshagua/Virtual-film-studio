"""Prepare the external, non-commercial evaluation assets outside the checkout."""

import hashlib
import io
import tempfile
import urllib.request
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

root = Path(__file__).resolve().parents[2]
sdz = (
    "https://data.smartdublin.ie/dataset/2194d38a-46a9-4e5c-8184-3e87ed1bff68/resource/"
)
poly = "https://dl.polyhaven.org/file/ph-assets/"
stone = poly + "Textures/jpg/2k/precast_stone_paving/precast_stone_paving_"
motion = (
    "https://raw.githubusercontent.com/BandaiNamcoResearchInc/"
    "Bandai-Namco-Research-Motiondataset/master/dataset/"
    "Bandai-Namco-Research-Motiondataset-1/data/dataset-1_walk_normal_001.bvh"
)
sources = {
    "dock/scene.fbx": (
        sdz
        + "7b93b9f4-adc7-47ac-971e-c201e8a27fe7/download/sdz_model_itm_20190429.fbx",
        "4c068f0241d0648ac7a6408dc0a3a99e56af542cd43a6c0f860b88806e7dd7c4",
    ),
    "sdz.zip": (
        sdz
        + "3606fe10-fc29-4fc2-91cd-7c7af437f0c6/download/sdz_model_itm_textures_20190429.zip",
        "25c44cfb749bb59a4fa877a713d18e3aa0a286a32e7ff5069a92446df9f18054",
    ),
    "walk.bvh": (
        motion,
        "5764cebc2fedabf287880a7f25cb06753e1679675a02a6f033998de041ba8032",
    ),
    "sky.hdr": (
        poly + "HDRIs/hdr/2k/kloofendal_48d_partly_cloudy_puresky_2k.hdr",
        "5244534e9cf5b606f2ff513aa00ddb161b0a4826ffd88a0d3bd03ac29247d198",
    ),
    "diff.jpg": (
        stone + "diff_2k.jpg",
        "85279cf14266da8d4e4bacd2caa33236d10c7f4a2a34eee155584e80289894ef",
    ),
    "nor_gl.jpg": (
        stone + "nor_gl_2k.jpg",
        "b318a0769b23385f4609299683ce68210e428c02dac1c8c1f4c96da08fdae99f",
    ),
    "rough.jpg": (
        stone + "rough_2k.jpg",
        "d6784447435791034b080cb0e64774d10ce93ad0a2698249967b6f22f49785e7",
    ),
}


def prepare():
    (root / "dock").mkdir(exist_ok=True)
    for name, (url, digest) in sources.items():
        path = root / name
        if not path.exists():
            with tempfile.TemporaryDirectory(dir=root) as temp:
                src = Path(temp) / "download"
                urllib.request.urlretrieve(url, src)
                with src.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                        raise ValueError(f"Unexpected download for {name}")
                src.rename(path)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected existing file {path}")
    with ZipFile(root / "sdz.zip") as z:
        for name in z.namelist():
            dst = root / "dock" / Path(name).name
            if dst.exists():
                continue
            with Image.open(io.BytesIO(z.read(name))) as im:
                im.draft("RGB", (512, 512))
                im.thumbnail((768, 768))
                im.save(dst)


if __name__ == "__main__":
    prepare()

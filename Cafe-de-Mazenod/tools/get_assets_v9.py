"""Cache openly licensed V9 texture maps and glTF models for Blender."""
import argparse
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

AMBIENT = {"Tiles143": "EvFni1Zs", "Plaster003": "Vb1DXcRS", "Fabric030": "Pu23GKtr"}
MODELS = ("mid_century_lounge_chair", "potted_plant_02", "potted_plant_04")
OAK = "oak_veneer_01"
MAPS = ("Diffuse", "Rough", "nor_gl", "Displacement")


def curl(url, *args):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "90", url, *args]
    )


def fetch(path, entry):
    if path.exists() and hashlib.md5(path.read_bytes()).hexdigest() == entry["md5"]:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    content = curl(entry["url"])
    if hashlib.md5(content).hexdigest() != entry["md5"]:
        raise ValueError(f"Hash mismatch for {path.name}")
    path.write_bytes(content)


def get_poly(root, asset, *, model):
    directory = root / asset
    if (directory / ".ready").exists():
        return
    files = json.loads(curl(f"https://api.polyhaven.com/files/{asset}"))
    if model:
        entry = files["gltf"]["1k"]["gltf"]
        fetch(directory / "model.gltf", entry)
        for name, dependency in entry.get("include", {}).items():
            path = (directory / name).resolve()
            if not path.is_relative_to(directory.resolve()):
                raise ValueError(f"Invalid asset path {name}")
            fetch(path, dependency)
    else:
        for name in MAPS:
            fetch(directory / f"{name}.jpg", files[name]["2k"]["jpg"])
    (directory / ".ready").touch()


def get_ambient(root, asset):
    directory = root / asset
    if (directory / ".ready").exists():
        return
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{asset}_2K-JPG.zip"
    archive = root / filename
    try:
        url = "https://acg-download.struffelproductions.com/file/ambientCG-Web/download"
        curl(f"{url}/{asset}_{AMBIENT[asset]}/{filename}", "-o", str(archive))
    except subprocess.CalledProcessError:
        curl(f"https://ambientcg.com/get?file={filename}", "-o", str(archive))
    with zipfile.ZipFile(archive) as source:
        for name in ("Color", "Roughness", "NormalGL", "Displacement"):
            member = f"{asset}_2K-JPG_{name}.jpg"
            (directory / f"{name}.jpg").write_bytes(source.read(member))
    (directory / ".ready").touch()
    archive.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory.resolve()
    root.mkdir(parents=True, exist_ok=True)
    get_poly(root, OAK, model=False)
    for asset in MODELS:
        get_poly(root, asset, model=True)
    for asset in AMBIENT:
        get_ambient(root, asset)


if __name__ == "__main__":
    main()

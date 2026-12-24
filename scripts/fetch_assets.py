#!/usr/bin/env python3
"""Fetch the project's pinned CC0 hero model and studio HDRI from Poly Haven."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT / "public" / "models" / "pocket-watch"
ENV_DIR = ROOT / "public" / "environments"
USER_AGENT = (
    "3DVid/0.2.1 "
    "(https://github.com/HakimDev-tech/3DVid; local Remotion 3D video production)"
)
ASSETS = (
    {
        "id": "pocket_watch",
        "kind": "gltf",
        "asset_type": "model",
        "resolution": "1k",
        "folder": MODELS_DIR,
        "preferred_format": "gltf",
        "output_name": "pocket_watch",
    },
    {
        "id": "studio_small_03",
        "kind": "hdri",
        "asset_type": "hdri",
        "resolution": "1k",
        "folder": ENV_DIR,
        "preferred_format": "hdr",
        "output_name": "studio_small_03",
    },
)


def request_bytes(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=90) as response:
        return response.read()


def download_file(file_info: dict, folder: Path, forced_name: str | None = None) -> Path:
    url = file_info["url"]
    filename = forced_name or unquote(Path(urlparse(url).path).name)
    if not filename:
        raise ValueError(f"Could not determine filename for {url}")
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / filename
    payload = request_bytes(url)
    expected_size = file_info.get("size")
    if expected_size is not None and len(payload) != expected_size:
        raise ValueError(
            f"Size mismatch for {filename}: expected {expected_size}, received {len(payload)}"
        )
    expected_md5 = file_info.get("md5")
    if expected_md5 and hashlib.md5(payload).hexdigest() != expected_md5:
        raise ValueError(f"MD5 verification failed for {filename}")
    destination.write_bytes(payload)
    print(f"Downloaded {destination.relative_to(ROOT)} ({len(payload) / 1024:.0f} KiB)")
    return destination


def install_asset(spec: dict) -> dict:
    asset_id = spec["id"]
    print(f"Resolving Poly Haven asset: {asset_id}")
    metadata = json.loads(request_bytes(f"https://api.polyhaven.com/files/{asset_id}"))
    variants = metadata[spec["kind"]][spec["resolution"]]

    if spec["asset_type"] == "model":
        model_info = variants.get(spec["preferred_format"])
        if not model_info:
            raise ValueError(f"{asset_id} has no {spec['preferred_format']} file at {spec['resolution']}")
        extension = Path(urlparse(model_info["url"]).path).suffix or ".gltf"
        main_path = download_file(
            model_info,
            spec["folder"],
            f"{spec['output_name']}{extension}",
        )
        dependencies = model_info.get("include") or {}
        for relative_name, dependency in dependencies.items():
            safe_name = Path(relative_name)
            if safe_name.is_absolute() or ".." in safe_name.parts:
                raise ValueError(f"Unsafe asset dependency path: {relative_name}")
            download_file(dependency, spec["folder"] / safe_name.parent, safe_name.name)
        return {
            "id": asset_id,
            "source": f"https://polyhaven.com/a/{asset_id}",
            "license": "CC0 1.0",
            "resolution": spec["resolution"],
            "entry": str(main_path.relative_to(ROOT)).replace("\\", "/"),
            "dependencies": sorted(dependencies.keys()),
        }

    file_info = variants[spec["preferred_format"]]
    destination = download_file(
        file_info,
        spec["folder"],
        f"{spec['output_name']}.{spec['preferred_format']}",
    )
    return {
        "id": asset_id,
        "source": f"https://polyhaven.com/a/{asset_id}",
        "license": "CC0 1.0",
        "resolution": spec["resolution"],
        "entry": str(destination.relative_to(ROOT)).replace("\\", "/"),
    }


def main() -> int:
    try:
        installed = [install_asset(spec) for spec in ASSETS]
        manifest_path = ROOT / "public" / "asset-manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps(
                {
                    "provider": "Poly Haven",
                    "providerUrl": "https://polyhaven.com",
                    "license": "CC0 1.0",
                    "assets": installed,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"Wrote {manifest_path.relative_to(ROOT)}")
        print("Poly Haven assets installed and verified.")
        return 0
    except Exception as error:
        print(f"Asset installation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

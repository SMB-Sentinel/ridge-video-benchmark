"""Fetch the licensed originals locally, without replacing any user files."""

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(
                f"Checksum mismatch for {path}. Check the master against rights.json."
            )


out = Path("src")
out.mkdir(exist_ok=True)
for item in json.loads(Path("rights.json").read_text())["sources"]:
    url = item["file"]
    parsed = urlparse(url)
    number = parsed.path.split("/")[-2]
    if (
        not number.isdigit()
        or parsed.scheme != "https"
        or parsed.hostname != "videos.pexels.com"
    ):
        raise ValueError("Expected a Pexels video URL")
    path = out / (number + ".mp4")
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=out) as folder:
            temp = Path(folder) / path.name
            subprocess.run(
                [
                    "curl",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "-fsSL",
                    "--retry",
                    "2",
                    "--max-time",
                    "180",
                    "-o",
                    temp,
                    url,
                ],
                check=True,
            )
            verify(temp, item["sha256"])
            os.link(temp, path)
    verify(path, item["sha256"])
    print("Verified", path)

"""Full frame verification. Supply --reference-dir to compare with prior exports instead."""

import argparse, csv, json, subprocess as sp, statistics as st
from pathlib import Path


def timestamps(p):
    info = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "json",
                p,
            ]
        )
    )
    ts = sorted(float(x["pts_time"]) for x in info["packets"])
    assert len(ts) == 900 and max(abs(i / 30 - t) for i, t in enumerate(ts)) < 0.000001
    return ts


parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
parser.add_argument("--reference-dir", type=Path)
args = parser.parse_args()
folder = args.directory.resolve()
with (folder / "quality.csv").open("w") as file:
    w = csv.writer(file)
    w.writerow(
        [
            "trial",
            "reference",
            "decoded_frames",
            "mean_SSIM",
            "min_SSIM",
            "min_frame_index",
        ]
    )
    rows = list(csv.DictReader((folder / "trials.csv").read_text().splitlines()))
    assert len(rows) == 6
    for row in rows:
        engine = row["engine"]
        name = row["pair"] + "-" + engine
        p = folder / (name + ".mp4")
        src = (
            args.reference_dir / (engine + ".mp4")
            if args.reference_dir
            else folder / (row["pair"] + "-Ridge.mp4")
        )
        if not args.reference_dir and engine == "Ridge":
            continue
        assert timestamps(p) == timestamps(src)
        log = name + ".ssim"
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-threads",
                "2",
                "-i",
                p,
                "-threads",
                "2",
                "-i",
                src.resolve(),
                "-filter_complex",
                "ssim=stats_file=" + log,
                "-f",
                "null",
                "-",
            ],
            cwd=folder,
            check=True,
        )
        vals = [
            float(s.split("All:")[1].split()[0])
            for s in (folder / log).read_text().splitlines()
        ]
        assert len(vals) == 900
        result = [
            name,
            src.name,
            len(vals),
            round(st.mean(vals), 7),
            min(vals),
            vals.index(min(vals)),
        ]
        w.writerow(result)
        file.flush()
        print(result, flush=True)

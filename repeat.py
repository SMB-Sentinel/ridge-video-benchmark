"""Run from jobfilm with a fresh output directory name. Requires psutil."""

import csv, hashlib, json, os, shutil, subprocess as sp, sys, time
from pathlib import Path
import psutil

root = Path(__file__).resolve().parent
if len(sys.argv) != 2 or not sys.argv[1].isalnum():
    raise SystemExit("Usage: python repeat.py run1   (choose a new alphanumeric name)")
work = root / "review" / sys.argv[1]
work.parent.mkdir(exist_ok=True)
reference = json.loads((root / "results/hashes.json").read_text())
work.mkdir()
os.chdir(work)
for f in "shots.py layout.py play.py native.py ridge.so export.py run.cjs film.jsx package.json".split():
    shutil.copy2(root / f, f)
Path("src").symlink_to(root / "src")
Path("node_modules").symlink_to(root / "node_modules")
Path("review").mkdir()


def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


for r in json.loads((root / "rights.json").read_text())["sources"]:
    assert checksum(Path("src") / (r["file"].split("/")[-2] + ".mp4")) == r["sha256"]


def trial(script, *args):
    print(script, *args, flush=True)
    start = time.monotonic()
    p = sp.Popen([sys.executable, script, *args])
    proc = psutil.Process(p.pid)
    peak = count = 0
    while p.poll() is None:
        rss = 0
        try:
            for sub in [proc] + proc.children(recursive=True):
                try:
                    rss += sub.memory_info().rss
                except psutil.NoSuchProcess:
                    pass
        except psutil.NoSuchProcess:
            pass
        peak = max(peak, rss)
        count += 1
        try:
            p.wait(timeout=0.08)
        except sp.TimeoutExpired:
            pass
    elapsed = time.monotonic() - start
    assert p.returncode == 0 and peak > 0
    print(
        "wall, RSS MiB, samples",
        round(elapsed, 3),
        round(peak / 1048576, 2),
        count,
        flush=True,
    )
    return elapsed, peak / 1048576


def verify(p):
    s = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", p])
    )["streams"]
    assert len(s) == 1
    v = s[0]
    assert [
        v[k]
        for k in (
            "width",
            "height",
            "avg_frame_rate",
            "codec_name",
            "pix_fmt",
            "nb_frames",
            "duration",
        )
    ] == [1920, 1080, "30/1", "h264", "yuv420p", "900", "30.000000"]
    assert p.stat().st_size < 19 * 1024**2


def run():
    with open("trials.csv", "x") as f:
        writer = csv.writer(f)
        writer.writerow(
            "pair engine footage_s layout_s prep_s render_s end_to_end_s prep_peak_MiB render_peak_MiB overall_peak_MiB output_bytes matches_original_mp4".split()
        )
        for pair, order in enumerate(
            [("Ridge", "Remotion"), ("Remotion", "Ridge"), ("Ridge", "Remotion")], 1
        ):
            for engine in order:
                tag = f"{pair}-{engine}"
                print(tag, flush=True)
                Path("public").mkdir()
                begin = time.monotonic()
                ft, fmem = trial("shots.py")
                lt, lmem = trial("layout.py")
                _, rmem = trial("export.py", engine)
                total = time.monotonic() - begin
                rt = float(Path(f"review/{engine}.time").read_text())
                video = Path(f"{tag}.mp4")
                Path(f"review/{engine}.mp4").rename(video)
                verify(video)
                assert checksum(Path("timeline.json")) == checksum(
                    root / "timeline.json"
                )
                files = sorted(Path("public").rglob("*.jpg"))
                assert len(files) == 900
                assets = files + sorted(Path("public").glob("*.png"))
                hashes = {str(a): checksum(a) for a in assets}
                if pair == 1 and engine == "Ridge":
                    baseline = hashes
                    if hashes != reference["inputs"]:
                        print(
                            "WARNING: prepared files differ from published input hashes. Check fonts, FFmpeg and Pillow."
                        )
                assert hashes == baseline, (
                    "Trials used different input frames or textures"
                )
                Path("public").rename("frames-" + tag)
                row = [
                    pair,
                    engine,
                    ft,
                    lt,
                    ft + lt,
                    rt,
                    total,
                    max(fmem, lmem),
                    rmem,
                    max(fmem, lmem, rmem),
                    video.stat().st_size,
                    checksum(video) == reference["originals"][engine],
                ]
                writer.writerow(row)
                f.flush()
                print("verified", row, flush=True)


run()

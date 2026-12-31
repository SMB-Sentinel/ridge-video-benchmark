"""Check the recorded tables or a fresh run with standard Python alone."""
import csv
import math
import sys
from pathlib import Path
from statistics import mean, median

if not __debug__:
    raise SystemExit("Enable Python assertions")
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results"


def read(name, count):
    with (root / (name + ".csv")).open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == count, name
    return rows


trials = read("trials", 18)
medians = read("medians", 6)
frames = read("frames", 1620)
pairs = read("fidelity", 9)
streams = read("streams", 24)
sync = read("sync", 30)
repeat = read("repeat", 12)
hashes = root / "exports.sha256"
digests = {}
if hashes.exists():
    for line in hashes.read_text().splitlines():
        digest, name = line.split()
        digests[name] = digest
    assert set(digests) == {t["id"] + ".mp4" for t in trials}

print("Remotion / Ridge medians and average cross-engine SSIM")
for case in ("cuts", "type", "vertical"):
    group = [t for t in trials if t["workload"] == case]
    assert len({t["input_sha256"] for t in group}) == 1
    engines = ("Ridge", "Remotion")
    a, b = [next(m for m in medians if (m["workload"], m["engine"]) == (case, e))
            for e in engines]
    for m in (a, b):
        rows = [t for t in group if t["engine"] == m["engine"]]
        assert sorted(t["pair"] for t in rows) == ["1", "2", "3"]
        for field in ("prep_s", "render_s", "total_s", "prep_peak_MiB",
                      "render_peak_MiB", "peak_MiB"):
            values = [float(t[field]) for t in rows]
            for prefix, fn in (("", median), ("min_", min), ("max_", max)):
                assert fn(values) == float(m[prefix + field])
    scores = []
    for i in range(1, 4):
        key = f"{case}-{i}"
        p = next(p for p in pairs if p["pair"] == key)
        data = [r for r in frames if r["pair"] == key]
        assert [int(r["frame"]) for r in data] == list(range(180))
        vals = [float(r["ssim"]) for r in data]
        scores.extend(vals)
        assert mean(vals) == float(p["mean_ssim"])
        assert min(vals) == float(p["min_ssim"])
        assert vals.index(min(vals)) == int(p["min_frame"])
        mse = mean(float(r["mse"]) for r in data)
        assert math.isclose(10 * math.log10(255**2 / mse) if mse else math.inf,
                            float(p["psnr_db"]))
    ratios = [float(b[k]) / float(a[k]) for k in ("render_s", "total_s", "peak_MiB")]
    print(case, "render %.2fx, total %.2fx, peak %.2fx" % tuple(ratios),
          f"SSIM {mean(scores):.5f}")

for t in trials:
    tag = t["id"]
    assert tag == f"{t['workload']}-{t['pair']}-{t['engine']}"
    tracks = [s for s in streams if s["trial"] == tag]
    vertical = t["workload"] == "vertical"
    assert [s["codec"] for s in tracks] == (["h264", "aac"] if vertical else ["h264"])
    assert int(tracks[0]["packets"]) == 180
    assert all(float(s["end_s"]) == 6 and float(s["presentation_start_s"]) == 0
               and s["gaps"] == s["duplicate_pts"] == "0" for s in tracks)
    if vertical:
        cues = [r for r in sync if r["trial"] == tag]
        assert [int(r["visual_frame"]) for r in cues] == [12, 48, 87, 127, 166]
        for r in cues:
            assert int(r["audio_sample"]) - 1600 * int(r["visual_frame"]) == int(r["lag_samples"])
    if t["pair"] != "1":
        r = next(r for r in repeat if r["repeat"] == tag + ".mp4")
        assert r["reference"] == f"{t['workload']}-1-{t['engine']}.mp4"
        if digests:
            assert str(digests[r["reference"]] == digests[r["repeat"]]) == r["same_bytes"]
print("Largest absolute cue offset (samples)", max(abs(int(r["lag_samples"])) for r in sync))
print("Byte-identical repeats", sum(r["same_bytes"] == "True" for r in repeat), "of 12")

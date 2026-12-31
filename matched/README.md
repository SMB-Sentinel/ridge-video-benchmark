# Three matched workloads

On one host, Ridge took less time and used less sampled peak memory in all nine pairs. The end-to-end ratios ranged from **3.69× to 4.06×**. Each workload lasted six seconds at 30 fps. These results describe the configurations below. The [original appointment story](../README.md) lasts 30 seconds and uses a different Remotion transport. Keep its 2.68× median render ratio separate.

## Reference measurements

Each cell shows Ridge / Remotion in that order. Ratios divide the Remotion median by the Ridge median. Each metric has three observations per engine and its own median.

| Workload | Render (s) | Render ratio | End to end (s) | Total ratio | Peak RSS (MiB) |
|---|---:|---:|---:|---:|---:|
| Cuts | 20.47 / 113.37 | 5.54× | 30.44 / 123.58 | 4.06× | 530 / 2,018 |
| Type | 21.75 / 82.77 | 3.81× | 22.63 / 83.44 | 3.69× | 500 / 1,768 |
| Vertical | 22.55 / 108.12 | 4.79× | 29.01 / 114.46 | 3.95× | 416 / 1,995 |

[All 18 trials in execution order](results/trials.csv) · [Medians and ranges](results/medians.csv) · [Reference MP4 hashes](results/exports.sha256)

- **Cuts, 1920 × 1080.** Four moving shots with a hard cut at frame 36, a smooth dissolve on 72–89 and a slide on 120–138. Each renderer composites the overlaps.
- **Type, 1920 × 1080.** A workshop schedule has 78 layers including 48 moving text textures, 12 translucent tiles and three moving circles. Shared Pillow rasterization isolates subsequent placement, scaling, opacity and blending. Font shaping by each engine remains untested.
- **Vertical, 1080 × 1920.** Three reframed clips with two dissolves and a counter. A seeded noise click coincides with each three-frame flash at frames 12, 48, 87, 127 and 166. Both pipelines use the same FFmpeg audio path, mono 48 kHz AAC at 128 kb/s.

## Picture and sound

All 18 measured exports passed. FFprobe found 180 frames per file, 3,240 overall. Presentation timestamps run from 0 through 179/30 seconds in 1/30-second steps with no gaps or duplicates. Each stream presents for exactly six seconds. The AAC priming packet starts at −1,024/48,000 seconds. Decoding returned 768 extra tail samples. Across all six vertical exports, **all 30 clicks aligned to the nearest sample**. The check detects flash onset by brightness and locates each click by waveform correlation within ±100 ms. This covers muxed file alignment only. It cannot establish independent mixer performance, playback latency or long-term drift.

| Workload | Mean SSIM | PSNR range (dB) | Lowest SSIM | Frame (zero-based) |
|---|---:|---:|---:|---:|
| Cuts | 0.99537 | 48.73–50.53 | 0.988959 | 73 |
| Type | 0.99416 | 39.72 | 0.992133 | 131 |
| Vertical | 0.99426 | 48.54–48.58 | 0.990447 | 57 |

FFmpeg compared 1,620 paired frames after decoding. Mean SSIM averages the per-frame All scores. Each pair's PSNR uses the mean of FFmpeg's rounded 8-bit YUV frame MSE values. The outputs are similar. Neither serves as a ground-truth master, and the scores cannot establish viewer preference.

In the reference review, the cut matched at frames 35–36 and the slide boundary matched at 129. The weakest video scores were near the start of dissolves. At full resolution, the edges of “Measure” and its orange bar showed slight differences at frame 131. The vertical flash appeared at frame 12 in both versions.

[Streams](results/streams.csv) · [Cue offsets](results/sync.csv) · [Pair scores](results/fidelity.csv) · [Every frame](results/frames.csv)

## Repeatability

[Runs two and three compared with run one](results/repeat.csv) yielded six byte-identical repeats out of twelve. Both engines repeated Type exactly, as did Remotion on Cuts. Ridge on Cuts averaged 0.99609–0.99628 SSIM against its first run. Both vertical pipelines varied, with means of 0.99634–0.99638 for Ridge and 0.99673–0.99679 for Remotion. The input hashes matched within each workload. Decoded pictures differed in those six comparisons. The cause remains unresolved because pre-encode frames were not retained. For identical files the checker assigns SSIM 1 directly.

## Reproduce from the repository root

Check the reference arithmetic, tables and repeat flags with standard Python alone.

```sh
python3 matched/check.py
```

For a new series, follow the [original setup and prerequisites](../README.md#reproduce-the-six-runs) through the build and footage download. Use a trusted Linux checkout with Python assertions enabled and local sockets available to Chromium. The commands below include those setup steps for a fresh checkout. NumPy 2.3.5 is an additional analysis dependency.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt numpy==2.3.5
npm ci --ignore-scripts --no-audit --no-fund
./build
python footage.py
./matched/run series1
```

Review the [Pexels license](https://www.pexels.com/license/) and [five-master manifest](../rights.json) first. The helper checks the SHA-256 digests. For manual retrieval use the credited pages and save matching files as `src/VIDEO_ID.mp4`. The harness verifies all five even though only four are used. Credit goes to Carlos Arribas and Tima Miroshnichenko. Source audio is discarded. Check [Remotion's terms](https://www.remotion.dev/license) before use.

Choose a new alphanumeric name per series. Allow several GiB for setup and temporary files. The measured export series took about 21 minutes before analysis. The [launcher](run) copies the scripts into a fresh ignored directory with links to the built library and local masters. It uses the repository's Node dependencies and [native binding](../native.py). Keep the default working directory structure. No reference MP4s are needed.

- Inspect `review/series1/output/` for exports, prepared inputs, scene JSON, input hash manifests and times.csv. Each trials.csv input digest covers the sorted JSON mapping of relative prepared paths to SHA-256 hashes, including timeline.json. Compare those digests with the reference when investigating differences between machines.
- Open `review/series1/results/` for new CSVs and locally generated contact sheets. Each pair has Ridge on the left and Remotion on the right. [Frame selections](sheets.sh) use the first pair. To recheck a completed series run `python matched/check.py review/series1/results`. No output hash equality with the reference is required.
- If rendering fails, inspect the partial series and use a fresh name after correcting the problem. The reference CSV files are separate and remain unchanged.

## Measurement boundaries

The host used Debian x86-64, Xeon Platinum 8573C, four-CPU quota and 16 GiB RAM. Versions were Python 3.12.14, Pillow 13.0.0, psutil 7.2.2, Open Sans, Cairo 1.18.4, Blood 0.0.28, FFmpeg and FFprobe 7.1.5, Node 24.22.3, Remotion 4.0.553 and Chromium 156.0.8078.79. The measured Ridge library SHA-256 was `2613109cac3d21e2054f5ababe19479b02fe08bab63d62330221828df4a493c8`.

[The runner](bench.py) rotates workloads each round and alternates which engine starts each pair. Runs are serial with fresh processes and newly prepared assets. OS and bundler caches persist. Three pairs on one host give limited precision. For example, Remotion's vertical renders ranged from 102.61 to 131.42 seconds.

[Preparation](prepare.py) includes Python startup, 30 fps JPEG sequence extraction at quality 2, crops, text and panel rasterization, optional cue synthesis, timeline generation and writes. Render time includes launch through encoder exit. End-to-end time spans both stages directly. Setup, hash checks, analysis and archiving are excluded. Peak RSS sums the observed stage process and descendants about every 80 ms plus polling overhead, taking the larger stage peak. Shared pages can be counted twice and brief or detached processes missed.

[Ridge](ridge.py) uses Pillow, Blood and Cairo with raw BGRA output. [Remotion](film.jsx) includes bundling, Chromium startup and [three workers sending lossless PNG frames](run.cjs). Transfer and startup costs may be substantial for short clips. [Both encoders](render.py) use FFmpeg with BGRA conversion, limited-range BT.709 yuv420p, libx264 veryfast, four threads, CRF 19, maximum 4,350 kb/s, 5,200 kb buffer and faststart. These pipeline timings cannot isolate compositor or language speed. Direct video seeking, GPU rendering, 3D and HDR are outside this suite.

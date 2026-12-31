# Ridge vs Remotion on real footage

How long does it take to turn five local clips into a 30-second appointment story? On one four-CPU Cloud machine, **Ridge rendered in 102.02 seconds and Remotion in 273.13 seconds** (medians of three fresh exports each). Including footage and UI preparation, the medians were **130.09 and 304.21 seconds**.

The test uses a fictional missed call, an automatic reply, a customer booking and a calendar update. Each renderer independently composites the same 11 shots and animated overlays at 1920 × 1080, 30 fps. The deliverable is a silent H.264 MP4 with 900 frames.

See the separate [matched workload report](matched/README.md) for cuts, animated text and vertical audio. Those six-second tests use PNG transport for Remotion. The 30-second results below use JPEG quality 95.

## Measured results

| Median per trial | Ridge | Remotion | Remotion / Ridge |
|---|---:|---:|---:|
| Footage extraction | 28.67 s | 29.16 s | 1.02× |
| UI textures and timeline | 1.86 s | 1.66 s | 0.89× |
| Combined preparation | 30.47 s | 30.94 s | 1.02× |
| Render through encoder exit | 102.02 s | 273.13 s | **2.68×** |
| End to end from local footage | 130.09 s | 304.21 s | **2.34×** |
| Sampled peak process-tree RSS | 432.39 MiB | 2,002.70 MiB | **4.63×** |

All six videos passed full decoding with 900 matching timestamps. Mean cross-engine SSIM was **0.99373** in each pair. Against the earlier exports, Remotion matched byte for byte and Ridge averaged 0.99876–0.99877 SSIM.

Each row takes its own median. Total time was timed directly for each trial. Adding component medians can give a different number.

| Pair | Order | Ridge render | Remotion render | Ridge total | Remotion total | Ridge peak | Remotion peak |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Ridge first | 105.29 s | 277.61 s | 136.78 s | 308.83 s | 422 MiB | 2,590 MiB |
| 2 | Remotion first | 98.71 s | 249.07 s | 129.34 s | 279.95 s | 432 MiB | 1,995 MiB |
| 3 | Ridge first | 102.02 s | 273.13 s | 130.09 s | 304.21 s | 511 MiB | 2,003 MiB |

[Measurements](results/trials.csv) · [Run log](results/run.log) · [Frame comparisons](results/cross-engine.csv) · [Input checksums](results/hashes.json) · [Footage credits](rights.json)

### Check the arithmetic

Only Python is needed for this step.

```sh
python3 report.py results/trials.csv
```

### Reproduce the six runs

The tested platform was Debian 13 x86-64, Intel Xeon Platinum 8573C, four-CPU quota, 16 GiB RAM. Allow several GiB of free space. The reference run took about 22 minutes including preparation. Speed varies with hardware and load.

1. Install prerequisites appropriate for your machine. The reference host had Python 3.12.14 with venv support, Node 24.22.3, npm, FFmpeg and FFprobe 7.1.5 with libx264, Chromium 156.0.8078.79 at /usr/bin/chromium, fonts-open-sans 1.11-2, libcairo2 1.18.4, gcc, libc6-dev, binutils, libLLVM19, dpkg-deb, curl, tar and standard GNU tools. Run as a regular user in a trusted checkout. Chromium needs working local sockets.
2. Review the [Pexels license](https://www.pexels.com/license/) and [source manifest](rights.json). The download helper retrieves those five masters directly from Pexels and checks their SHA-256 values. It leaves existing files alone and fails on changed content. If a link expires, obtain the matching master from the credited page and save it as src/VIDEO_ID.mp4. Original media is excluded from Git.
3. Run the following from the repository root with ordinary Python assertions enabled.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
./build
python footage.py
python repeat.py run1
python report.py review/run1/trials.csv
python verify.py review/run1
```

The reference machine already had a populated Node dependency cache from earlier runs. A clean install may spend extra time compiling the first bundle. For a warm-start series, optionally run the following after downloading the footage and before running repeat.py. The measured trials always prepare their own fresh frames.

```sh
mkdir -p public review
python shots.py
python layout.py
python play.py check
node run.cjs still > review/still.png
```

Use a new alphanumeric name for each series. The script creates the output directory exclusively. Files such as review/run1/1-Ridge.mp4 and review/run1/1-Remotion.mp4 are available for inspection. The quality script checks timestamps, decodes the six movies, compares corresponding frames and writes quality.csv. Normal verification compares each Remotion trial with the paired Ridge trial. All downloads occur outside the timed section.

The build takes Blood 0.0.28 from [the upstream release](https://github.com/anomalyco/blood/releases/tag/v0.0.28) and Debian Clang 19.1.7-3+b1 from Debian's package pool. [bootstrap](bootstrap) verifies pinned digests before unpacking locally. The compiler needs a writable sibling .ridge-cache outside the checkout. Python packages are pinned in requirements.txt. npm ci uses the lockfile for Remotion 4.0.553 and React 19.3.1.

## What the numbers measure

- Each trial starts a new process with an empty frame directory. [shots.py](shots.py) uses FFmpeg for shot trimming, fixed crops, phone-screen softening and cadence conversion to 30 fps. The original workshop footage is 25 fps. [layout.py](layout.py) creates transparent UI assets and a JSON timeline. These steps are repeated and charged once per export. Both engines receive the same 900 JPEG frames and 20 PNG components.
- [Ridge](engine/main.blood) is a native Blood library. The [Python adapter](play.py) decodes the next JPEG using Pillow and updates a Cairo surface. Blood selects active layers and computes interpolation, transforms and alpha, then directs Cairo to draw. Frames stream as BGRA.
- [Remotion](film.jsx) uses a separate React implementation, [three Chromium workers](run.cjs), a new bundle invocation per run and JPEG quality 95 screenshot transport in frame order. FFmpeg converts full-range JPEG input to limited-range video. Browser and bundling time count toward render time. The browser uses the supplied predecoded source sequence. This is one specific configuration of Remotion.
- [Encoding](export.py) uses libx264 veryfast, four threads, CRF 19, 4,350 kb/s maximum rate, 5,200 kb buffer, yuv420p and faststart. Both include encoding. The timing comparison covers whole pipelines, including their different frame transports and startup costs. It cannot isolate programming language speed or establish a universal winner.
- [repeat.py](repeat.py) runs serially, reversing order in pair two. The original render timer runs from immediately before launching each renderer through encoder exit. End-to-end time starts before footage extraction and includes Python launch and monitoring overhead. Installation, downloads, compilation, post-run checks and file archiving are excluded. OS and dependency caches were left intact. This shared host also handled light administrative work and a browser startup during the final Remotion trial. Three pairs describe this workload, with limited statistical precision.
- Peak memory is the largest simultaneous sum of resident memory across the stage process and its observed descendants, including FFmpeg, Node and Chromium where present. psutil polls about every 80 ms plus traversal overhead. The monitor itself is excluded. Shared pages can be counted multiple times, short peaks can be missed and detached processes can escape tracking. This is an estimate of process-tree RSS.
- The original harness compared each trial with locally retained source textures and earlier MP4s. The public runner uses the recorded hashes for those checks and requires consistent inputs across the new trials. The reference MP4s are not needed. See [prior-run comparisons](results/original-comparison.csv) for separate, full-decode checks against earlier outputs from the same renderer. File hashes can change even when decoded frames remain very similar. SSIM measures structural similarity on a scale where 1 indicates identical samples. It cannot decide aesthetic preference.

## Credits and scope

Footage by Tima Miroshnichenko and Carlos Arribas via Pexels. No endorsement is implied. All events and bookings are fictional. No calls, messages or appointments are sent. Source audio is discarded. Text uses the locally installed Open Sans font. Check the applicable terms for [Remotion](https://www.remotion.dev/license), the footage and other dependencies before reuse. No third-party binaries, footage, account credentials or private blind-test keys are included.

#!/bin/bash
set -eu
mkdir -p results
sample() {
 local kind="$1" size="$2" grid="$3" frames="$4"
 ffmpeg -v error -y -threads 2 -i "output/$kind-1-Ridge.mp4" -threads 2 -i "output/$kind-1-Remotion.mp4" -filter_complex "[0:v]select='$frames',scale=$size[a];[1:v]select='$frames',scale=$size[b];[a][b]hstack,tile=$grid" -frames:v 1 -q:v 2 results/"$kind".jpg
}
sample cuts 320:180 2x4 'eq(n,35)+eq(n,36)+eq(n,72)+eq(n,81)+eq(n,89)+eq(n,124)+eq(n,129)+eq(n,138)'
sample type 480:270 1x4 'eq(n,18)+eq(n,56)+eq(n,108)+eq(n,161)'
sample vertical 180:320 3x2 'eq(n,11)+eq(n,12)+eq(n,62)+eq(n,87)+eq(n,120)+eq(n,166)'

#!/bin/bash
# bash tools/tests.sh : builds and runs the game's own checks side by side (no browser). Output in raw/test-*.log
cd "$(dirname "$0")/.."; b() { ./node_modules/.bin/esbuild $1 --bundle --platform=node --format=esm --outfile=raw/$2.mjs --log-level=error --define:RB_BUILD=1; }
b src/bodytest.js bodytest; b src/cinetest.js cinetest; b src/simtest.js simtest; b raw/fintest.src.mjs fintest; b raw/sweep.src.mjs sweep; b src/phystest.js phystest
node raw/fintest.mjs > raw/test-fin.log 2>&1 & node raw/sweep.mjs > raw/test-sweep.log 2>&1 & node raw/phystest.mjs > raw/test-phys.log 2>&1 & node raw/bodytest.mjs sinha,thadi,vega,mohini 25 > raw/test-body.log 2>&1 &
for i in 0 1 2 3; do node raw/cinetest.mjs $i/4 > raw/test-cine$i.log 2>&1 & done; wait; tail -n 12 raw/test-fin.log raw/test-sweep.log raw/test-phys.log raw/test-body.log | cut -c1-900; grep -h ERR raw/test-cine*.log | head

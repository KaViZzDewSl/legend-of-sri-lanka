#!/bin/bash
# bash dev/strips.sh : builds the two picture tools into dist/_moves.html and dist/_scenes.html (names with _ are never packed)
cd "$(dirname "$0")/.."; for n in moves scenes; do ./node_modules/.bin/esbuild dev/$n.js --bundle --minify --define:RB_BUILD=1 --outfile=dist/_$n.js --log-level=warning; echo "<!doctype html><meta charset=utf-8><body><script src=_$n.js></script>" > dist/_$n.html; done

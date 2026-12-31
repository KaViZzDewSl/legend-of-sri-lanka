#!/bin/bash
# bash dev/finals.sh <outdir> <prefix x|s1|s2|s3|ent> id... : one row of ten frames per fighter, seen by the scene's own camera
cd "$(dirname "$0")/.."; O=$1; K=$2; shift 2; A=(); for i in "$@"; do case $K in ent) W="'ent'";; s3) W=3;; *) W="['${K}_$i']";; esac; A+=("$K-$i=scenes('$i',${COLS:-10},$W)"); done; H=${H:-175} node dev/pics.mjs "$O" "${A[@]}"

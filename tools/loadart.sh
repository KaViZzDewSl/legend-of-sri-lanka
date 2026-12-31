#!/bin/bash
# Draws the loading picture (wide and upright) again. The dev server on 5211 must be running.
cd "$(dirname "$0")/.."; python tools/loadart.py && python tools/loadart.py tall && cp raw/load/load*.html dev/
echo '[{"tab":"l","raw":1,"w":1600,"h":900,"dpr":2,"name":"load","wait":400,"url":"load.html"},{"tab":"m","raw":1,"w":640,"h":1387,"dpr":2,"name":"load-tall","wait":400,"url":"load-tall.html"}]' > raw/load/shot.json
node dev/shot.mjs 9461 raw/load raw/load/shot.json http://localhost:5211/; rm -f dev/load.html dev/load-tall.html; python tools/loadart.py out

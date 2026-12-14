#!/bin/bash
set -eu
mkdir -p cache EXPORT
g++ -Ofast -march=native -shared -fPIC speed.cpp -o speed.so
./run prep.py
./run score.py
for orientation in h v
do
  ./run render.py "$orientation" .35
done
if [ "${1:-}" = preview ]; then exit; fi
for orientation in h v
do
  ./run render.py "$orientation" 1
done
./run finish.py
./run verify.py

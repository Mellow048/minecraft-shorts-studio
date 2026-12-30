#!/bin/bash
set -eu
log=camera/engine/run/scene-engine/game.log
export XDG_RUNTIME_DIR="$(mktemp -d)"
export SDL_VIDEODRIVER=x11
export LP_NUM_THREADS=3
python3 camera/engine/tools/scene.py run "plans/$SCENE.json" --out "$PWD/out" &
pid=$!
for tick in {1..60}; do
  sleep 10
  if ! kill -0 "$pid" 2>/dev/null; then break; fi
  if [ -f "$log" ]; then
    tail -4 "$log"
    if grep -q 'SceneEngine: watching' "$log"; then
      break
    fi
  fi
done
wait "$pid"

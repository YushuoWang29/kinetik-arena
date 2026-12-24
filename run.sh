#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/runtime/env.sh"
cmd=(/usr/bin/python3 "$KIT/runtime/trio/play.py" "$@")
for flag in "$@"; do
    if [[ "$flag" == --headless ]]; then
        exec xvfb-run -a -s '-screen 0 1280x720x24' "${cmd[@]}"
    fi
done
exec "${cmd[@]}"

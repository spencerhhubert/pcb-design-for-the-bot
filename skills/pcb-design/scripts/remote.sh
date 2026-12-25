#!/bin/bash
# remote.sh: run a command for a board on another computer that has KiCad, and bring back what it made. Copies the
# folder PROJECT and this scripts/ folder there, runs COMMAND in PROJECT's copy with boardgen importable, then copies
# the KiCad files and exports/ back. BOARDS_HOST is user@host; BOARDS_REMOTE a working folder there of its own
# (default boardgen-work): what is in it is overwritten.
# usage: remote.sh PROJECT 'python3 build.py && python3 -m boardgen.checks . NAME erc drc plot'
set -euo pipefail
scripts=$(cd "$(dirname "$0")" && pwd)
host=${BOARDS_HOST:?set BOARDS_HOST to user@host, the computer with KiCad}
remote=${BOARDS_REMOTE:-boardgen-work}
project=$(cd "${1:?usage: remote.sh PROJECT COMMAND}" && pwd)
name=$(basename "$project")
shift
ssh -o BatchMode=yes "$host" "mkdir -p '$remote/scripts' '$remote/$name'"
rsync -a --exclude __pycache__ "$scripts/" "$host:$remote/scripts/"
rsync -a --exclude exports --exclude __pycache__ --exclude '*.kicad_prl' "$project/" "$host:$remote/$name/"
status=0
ssh -o BatchMode=yes "$host" "export PYTHONPATH=\$(cd '$remote/scripts' && pwd); cd '$remote/$name' && $*" || status=$?
rsync -a --exclude __pycache__ --exclude 'exports/fab-work' --exclude 'exports/render' "$host:$remote/$name/" "$project/"
exit $status

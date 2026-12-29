#!/bin/zsh
set -eu
export PATH="/opt/homebrew/bin:$PATH"
exec python3 "${0:A:h}/rebuild.py" "$@"

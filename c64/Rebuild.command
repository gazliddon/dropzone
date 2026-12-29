#!/bin/zsh
set -eu
export PATH="/opt/homebrew/bin:$PATH"
cd "${0:A:h}"
gazm="${GAZM:-$HOME/development/gazm-next/target/debug/gazm}"
if [[ ${1:-} == --edited && -f gfx/.raw-assets ]]; then
    echo 'Regenerate with ImageMagick 7 before building edited graphics.' >&2
    exit 1
fi
row_args=()
if [[ ${GAZM_ARITHMETIC:-0} != 1 ]] && "$gazm" explain functions --cpu 6502 --json | grep -q 'Expression functions'; then
    row_args=(--row-function SPRITE_ROW_BYTES spr_row)
fi
analysis="${ANALYSIS:-$HOME/development/gazm-reverse/target/debug/gazm-analysis}"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/gazm-verify.XXXXXX")
"$analysis" "${row_args[@]}" project.toml game.bin 0820 >"$tmp/game.gazm" 2>"$tmp/references.txt" || { cat "$tmp/references.txt"; exit 1; }
cp "$tmp/game.gazm" "$tmp/listing.src"
python3 ui_text.py "$tmp/game.gazm"
python3 -B gfx/sprites.py build "$tmp"
chunks=("$tmp"/*.bin)
cp main.gazm gazm.toml launch.gazm launch.toml "$tmp/"
split_listing() {
    "$analysis" --split modules.toml "$1/game.gazm" "$1/src" >"$1/modules.gazm"
    python3 source_index.py "$1"
}
if [[ ${1:-} == --edited ]]; then
    split_listing "$tmp"
    (cd "$tmp" && "$gazm" build launch.toml)
    mv "$tmp/Dropzone.prg" Edited.prg
    echo 'Built Edited.prg with the edited graphics and UI text. Original files preserved.'
    exit 0
fi
variant="$tmp/Archer-Maclean"
mkdir "$variant"
cp "$tmp"/{game.gazm,main.gazm,gazm.toml,launch.gazm,launch.toml} "${chunks[@]}" pack.py runs.txt tail.bin loader.gazm loader.toml "$variant/"
split_listing "$variant"
(cd "$variant" && "$gazm" build && "$gazm" build launch.toml && python3 pack.py && "$gazm" build loader.toml)
cp "$tmp/listing.src" "$tmp/game.gazm"
python3 ui_text.py "$tmp/game.gazm" --original-credit
split_listing "$tmp"
(cd "$tmp" && "$gazm" build && "$gazm" build launch.toml)
tail -c +34 "$tmp/Dropzone.prg" | cmp - game.bin
python3 credit_build.py "$variant"
cmp game.bin "$tmp/rebuilt.bin"
cp pack.py runs.txt tail.bin loader.gazm loader.toml "$tmp/"
(cd "$tmp" && python3 pack.py && "$gazm" build loader.toml)
cmp disk.prg "$tmp/rebuilt-disk.prg"
# Publish only after both builds and the reference comparisons have passed.
publish_source() {
    mkdir -p "$2/src"
    cp "$1"/src/*.gazm "$2/src/"
    cp "$1"/{modules.gazm,Source.md} "$2/"
}
publish_source "$tmp" .
publish_source "$variant" Archer-Maclean
mv "${chunks[@]}" "$tmp"/{game.gazm,rebuilt.bin,references.txt,rebuilt-disk.prg} .
echo 'Verified 46,816 bytes of game RAM and all 44,916 bytes of the original PRG.'
mkdir -p Archer-Maclean
cp "$variant"/{Dropzone.d64,Dropzone.prg,rebuilt-disk.prg,rebuilt.bin,game.gazm,SHA256SUMS,main.gazm,gazm.toml,launch.gazm,launch.toml} Archer-Maclean/
cp "${chunks[@]:t}" Archer-Maclean/
echo 'Verified Archer-Maclean/Dropzone.d64 and both PRGs against the credit-only change.'

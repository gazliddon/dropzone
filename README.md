# Dropzone · C64 and Atari 8-bit

This repository contains the project metadata, loader and build recipes, research and tests. Supply the two local disk images. Their SHA-256 digests are checked before extraction in [build.py](build.py). The C64 recipe targets the TDB release. The Atari recipe uses the 720-sector UK ATR. Unzip the ATR first.

## Build from a fresh checkout

Keep dropzone beside gazm-reverse, gazm-next and crates. Use Rust stable, Python 3.11 or later, zsh, ImageMagick 7 and Gazm with 6502 expression support. Build Gazm and the workbench first. Cargo needs access to dependencies or a populated cache.

```sh
(cd ../gazm-next && cargo build --release -p gazm)
(cd ../gazm-reverse && cargo build --locked -p reverse-cli)
python3 build.py /path/to/original.d64 /path/to/original.atr
```

Override GAZM and ANALYSIS with executable paths for a different tool checkout. Use --out with a new directory for each run. The build refuses to overwrite a previous project. Set GAZM_ARITHMETIC=1 for the arithmetic listing.

Open build/c64/game.gazm and build/atari/game.gazm after verification. Generated files and source disks stay out of Git. Preserve research edits in the corresponding platform directory. The C64 build exports editable graphics from the disk. The credit variant changes only the documented attribution. The Atari reconstruction preserves the disk outside the two loaded regions.

[Common dispatch](common/dispatch.gazm) is assembled into both images during the shared-source check. [Comparison notes](atari/Comparison.md) explain which other blocks have evidence for matching names. [C64 notebook](c64/Notebook.md) explains the underlying techniques. Some research links point to optional local captures and HTML viewers outside this source repository.

## Reproduce the comparison

After the build, set GAZM_REPO to the Gazm checkout and run the following from this directory. Use the matching IR compiler worktree for the live exporter.

```sh
live=../gazm-reverse/reverse-gazm/live
for port in atari c64; do
    python3 "$live/export.py" "build/$port/gazm.toml"
done
python3 "$live/match6502.py" build/atari/source-index.json build/atari/game.bin 3000 build/c64/source-index.json build/c64/game.bin 0820 >build/matches.json
```

For the renderer checks, build gazm-mcp in release mode and run `GAZM_MCP="$PWD/../gazm-reverse/target/release/gazm-mcp" python3 build/atari/evidence/check_tiles.py`. These are isolated CPU probes. A live Atari trace is still outstanding.

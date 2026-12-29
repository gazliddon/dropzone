# Dropzone · C64 and Atari 8-bit

This repository contains the project metadata, loader and build recipes, research and tests. Supply the two local disk images. Their SHA-256 digests are checked before extraction in [build.py](build.py). The C64 recipe targets the TDB release. The Atari recipe uses the 720-sector UK ATR. Unzip the ATR first.

## Quick start on macOS

Start in an empty directory. Install the Xcode command line tools, stable Rust including Cargo, Python 3.11+ and GitHub CLI. Sign in with `gh auth login` using an account with access to both private repositories. Supply both original disks as files outside the checkout.

```sh
gh repo clone gazliddon/dropzone
cd dropzone
python3 setup.py "/path/to/Drop Zone.d64" "/path/to/Dropzone.atr"
```

This fetches [Gazm Reverse](https://github.com/gazliddon/gazm-reverse), which manages [Gazm v0.13.0](https://github.com/gazliddon/gazm/tree/v0.13.0) and the matching emulator crates. The assembler is built from the release tag because the workbench also needs the Rust library. No separate binary download, PATH edits or emulator launch are required. The first build needs network access for Cargo dependencies. The source tag is sufficient even while release binaries are being packaged.

```text
workspace/
  dropzone/       build/c64/game.gazm and build/atari/game.gazm
  gazm-reverse/   target/debug/gazm-analysis
  gazm-next/      target/release/gazm
  crates/         Rust emulator and support libraries
```

Run `python3 setup.py` without disks to install only the tools. Add `--mcp` for the optional agent server. Use `--local` to reuse existing sibling checkouts without checking GitHub. Setup never changes branches in existing repositories. The C64 build uses zsh, included with macOS.

For later builds, run `python3 build.py "/path/to/Drop Zone.d64" "/path/to/Dropzone.atr" --out build/next`. Install ImageMagick 7 before building if you want editable PNGs. Without it, the original graphics are extracted directly as binary chunks. Use `--raw-assets` with build.py to force this mode. VICE and an Atari emulator are only needed for live gameplay checks.

Override GAZM and ANALYSIS with executable paths for a different tool checkout. Use --out with a new directory for each run. The build refuses to overwrite a previous project. Set GAZM_ARITHMETIC=1 for the arithmetic listing.

Open build/c64/game.gazm and build/atari/game.gazm after verification. Generated files and source disks stay out of Git. Preserve research edits in the corresponding platform directory. The credit variant changes only the documented attribution. The Atari reconstruction preserves the disk outside the two loaded regions.

[Common dispatch](common/dispatch.gazm) is assembled into both images during the shared-source check. [Comparison notes](atari/Comparison.md) explain which other blocks have evidence for matching names. [C64 notebook](c64/Notebook.md) explains the underlying techniques. Some research links point to optional local captures and HTML viewers outside this source repository.

## Reproduce the comparison

After the build, set GAZM_REPO to the Gazm checkout and run the following from this directory. For the standard layout use `export GAZM_REPO="$(cd ../gazm-next && pwd)"`.

```sh
live=../gazm-reverse/reverse-gazm/live
for port in atari c64; do
    python3 "$live/export.py" "build/$port/gazm.toml"
done
python3 "$live/match6502.py" build/atari/source-index.json build/atari/game.bin 3000 build/c64/source-index.json build/c64/game.bin 0820 >build/matches.json
```

For the renderer checks, build gazm-mcp in release mode and run `GAZM_MCP="$PWD/../gazm-reverse/target/release/gazm-mcp" python3 build/atari/evidence/check_tiles.py`. These are isolated CPU probes. A live Atari trace is still outstanding.

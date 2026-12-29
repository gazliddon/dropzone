# dropzone setup

This repository contains the project metadata, loader and build recipes, research and tests. Supply the two local disk images. Their SHA-256 digests are checked before extraction in [build.py](build.py). The C64 recipe targets the TDB release. The Atari recipe uses the 720-sector UK ATR. Unzip the ATR first.

## Quick start on Windows, Linux and macOS

Use Python 3.11 or newer. If you have the checkout, skip straight to the setup command. It downloads both public releases without signing in.

You can [download the ZIP](https://github.com/gazliddon/dropzone/archive/refs/heads/main.zip), extract it and run the setup command from the extracted folder. If you prefer Git, use the full commands below.

Supported builds cover Windows x64, Linux x64 (glibc, tested on Ubuntu) and Apple Silicon macOS.

### Windows PowerShell

```powershell
git clone https://github.com/gazliddon/dropzone.git
cd dropzone
py -3 setup.py "C:\games\Drop Zone.d64" "C:\games\Dropzone.atr"
```

### Linux and macOS

```sh
git clone https://github.com/gazliddon/dropzone.git
cd dropzone
python3 setup.py "/path/to/Drop Zone.d64" "/path/to/Dropzone.atr"
```

On Windows use `py -3` in place of `python3` in later examples. No WSL, Bash or zsh is needed. The [portable tests](https://github.com/gazliddon/dropzone/actions/workflows/portable.yml) use synthetic disk sectors and graphics. The full reconstruction runs locally with your disks.

Setup fetches [Gazm 0.13.0](https://github.com/gazliddon/gazm/releases/tag/v0.13.0) and [Gazm Reverse 0.1.0](https://github.com/gazliddon/gazm-reverse/releases/tag/v0.1.0). It checks each archive and executable against [pinned SHA-256 values](common/releases.json). The tools stay under `.tools/` in this checkout. Later runs verify and reuse them offline. No PATH changes, sibling checkouts or compiler required.

For an offline install, copy the matching Gazm archive and Gazm Reverse ZIP into one folder and pass `--archives "path/to/folder"` to setup. If a checksum fails, move the affected cache folder aside and rerun setup with trusted archives.

Run `python3 setup.py` without disks to install just the tools. The MCP server is included. The C64 disk reader is part of Gazm Reverse. [Dropzone’s loader recipe](loader/unpack.toml) supplies its entry points and checks.

For later builds, run `python3 build.py "/path/to/Drop Zone.d64" "/path/to/Dropzone.atr" --out build/next`. Install ImageMagick 7 before building if you want editable PNGs. Without it, the original graphics are extracted directly as binary chunks. Use `--raw-assets` with build.py to force this mode. VICE and an Atari emulator are only needed for live gameplay checks.

Override GAZM and ANALYSIS with executable paths for a different tool checkout. Use --out with a new directory for each run. The build refuses to overwrite a previous project. Set GAZM_ARITHMETIC=1 for the arithmetic listing.

Open build/c64/game.gazm and build/atari/game.gazm after verification. Generated files and source disks stay out of Git. Preserve research edits in the corresponding platform directory. The credit variant changes only the documented attribution. The Atari reconstruction preserves the disk outside the two loaded regions.

[Common dispatch](common/dispatch.gazm) is assembled into both images during the shared-source check. [Comparison notes](atari/Comparison.md) explain which other blocks have evidence for matching names. [C64 notebook](c64/Notebook.md) explains the underlying techniques. Some research links point to optional local captures and HTML viewers outside this source repository.

## Optional development tools

For work on the toolchain, put `gazm-reverse`, `gazm-next` and `crates` beside this checkout. Follow the [source setup](https://github.com/gazliddon/gazm-reverse/blob/main/SETUP.md#build-from-source) and use `python3 setup.py --local --mcp` with your disks. Local sources must support `--d64` and `--unpack-prg`. The cycle benchmark and source index comparison below use developer sources. The normal two-port rebuild and CPU probes work with the packaged tools alone.

## Reproduce the comparison

After the build, set GAZM_REPO to the Gazm checkout and run the following from this directory. For the standard layout use `export GAZM_REPO="$(cd ../gazm-next && pwd)"`.

```sh
live=../gazm-reverse/reverse-gazm/live
for port in atari c64; do
    python3 "$live/export.py" "build/$port/gazm.toml"
done
python3 "$live/match6502.py" build/atari/source-index.json build/atari/game.bin 3000 build/c64/source-index.json build/c64/game.bin 0820 >build/matches.json
```

In Windows PowerShell the comparison commands are

```powershell
$env:GAZM_REPO = (Resolve-Path ../gazm-next).Path
$live = "../gazm-reverse/reverse-gazm/live"
foreach ($port in "atari", "c64") {
    py -3 "$live/export.py" "build/$port/gazm.toml"
}
py -3 "$live/match6502.py" build/atari/source-index.json build/atari/game.bin 3000 build/c64/source-index.json build/c64/game.bin 0820 | Set-Content -Encoding ascii build/matches.json
```

Use `python3 build/c64/rebuild.py` to regenerate the C64 listing. The Mac Rebuild.command is a shortcut to that same script. For renderer checks run `python3 build/atari/evidence/check_tiles.py`. Set GAZM_MCP to an absolute path for another server build. These are isolated CPU probes. A live Atari trace is still outstanding.

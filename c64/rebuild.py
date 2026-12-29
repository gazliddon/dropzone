"""Generate and verify both C64 editions in isolation before publishing any output."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ASSEMBLY = ("main.gazm", "gazm.toml", "launch.gazm", "launch.toml")
PACKER = ("pack.py", "runs.txt", "tail.bin", "loader.gazm", "loader.toml")


def tool(variable, name):
    override = os.environ.get(variable)
    if override:
        return str(Path(override).resolve(strict=True))
    binary = name + (".exe" if os.name == "nt" else "")
    project, profile = ("gazm-next", "release") if name == "gazm" else ("gazm-reverse", "debug")
    for parent in ROOT.parents:
        path = parent / project / "target" / profile / binary
        if path.is_file():
            return str(path)
    found = shutil.which(binary)
    if not found:
        raise SystemExit(f"Cannot find {name}. Set {variable} to its executable path.")
    return found


def run(*cmd, cwd=ROOT, **options):
    subprocess.run(cmd, cwd=cwd, check=True, **options)


def python(script, *args, cwd=ROOT):
    run(sys.executable, "-X", "utf8", "-B", script, *args, cwd=cwd)


def copy_files(src, dest, files):
    dest.mkdir(parents=True, exist_ok=True)
    for name in files:
        shutil.copyfile(src / name, dest / name)


def split(analysis, folder):
    with (folder/"modules.gazm").open("wb") as output:
        run(analysis, "--split", "modules.toml", folder/"game.gazm", folder/"src", stdout=output)
    python("source_index.py", folder)


def assemble(gazm, folder):
    run(gazm, "build", cwd=folder)
    run(gazm, "build", "launch.toml", cwd=folder)
    python("pack.py", cwd=folder)
    run(gazm, "build", "loader.toml", cwd=folder)


def require_bytes(name, actual, reference):
    if actual != reference:
        raise SystemExit(f"{name} differs from the reference. No outputs published.")


def rebuild(tmp, edited):
    if edited and (ROOT/"gfx/.raw-assets").exists():
        raise SystemExit("Regenerate with ImageMagick 7 before building edited graphics.")
    gazm = tool("GAZM", "gazm")
    analysis = tool("ANALYSIS", "gazm-analysis")
    rows = []
    if os.environ.get("GAZM_ARITHMETIC") != "1":
        help_result = subprocess.run([gazm, "explain", "functions", "--cpu", "6502", "--json"],
                                     cwd=ROOT, capture_output=True)
        if help_result.returncode == 0 and b"Expression functions" in help_result.stdout:
            rows = ["--row-function", "SPRITE_ROW_BYTES", "spr_row"]
    listing = tmp/"game.gazm"
    result = subprocess.run([analysis, *rows, "project.toml", "game.bin", "0820"],
                            cwd=ROOT, capture_output=True)
    if result.returncode:
        raise SystemExit(result.stderr.decode("utf-8", errors="replace"))
    (tmp/"references.txt").write_bytes(result.stderr)
    listing.write_bytes(result.stdout)
    python("ui_text.py", listing)
    python("gfx/sprites.py", "build", tmp)
    chunks = [f.name for f in tmp.glob("*.bin")]
    copy_files(ROOT, tmp, ASSEMBLY + PACKER)
    if edited:
        split(analysis, tmp)
        run(gazm, "build", "launch.toml", cwd=tmp)
        shutil.copyfile(tmp/"Dropzone.prg", ROOT/"Edited.prg")
        return

    variant = tmp/"Archer-Maclean"
    copy_files(tmp, variant, [*ASSEMBLY, *PACKER, *chunks, "game.gazm"])
    split(analysis, variant)
    assemble(gazm, variant)
    listing.write_bytes(result.stdout)
    python("ui_text.py", listing, "--original-credit")
    split(analysis, tmp)
    assemble(gazm, tmp)

    image = (ROOT/"game.bin").read_bytes()
    require_bytes("Launch PRG", (tmp/"Dropzone.prg").read_bytes()[33:], image)
    require_bytes("Game RAM", (tmp/"rebuilt.bin").read_bytes(), image)
    require_bytes("Packed PRG", (tmp/"rebuilt-disk.prg").read_bytes(), (ROOT/"disk.prg").read_bytes())
    python("credit_build.py", variant)
    for src, dest in ((tmp, ROOT), (variant, ROOT/variant.name)):
        copy_files(src/"src", dest/"src", [p.name for p in (src/"src").glob("*.gazm")])
        copy_files(src, dest, [*chunks, "modules.gazm", "Source.md", "game.gazm",
                               "Dropzone.prg", "rebuilt.bin", "rebuilt-disk.prg"])
    copy_files(tmp, ROOT, ["references.txt"])
    copy_files(variant, ROOT/variant.name, [*ASSEMBLY, "Dropzone.d64", "SHA256SUMS"])
    print("Verified both C64 editions, including the RAM, launch PRG and packed disk program.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edited", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="gazm-verify-") as folder:
        rebuild(Path(folder), args.edited)

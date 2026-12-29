"""Install verified prebuilt tools and optionally generate both ports."""
import argparse
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parent
workbench = root.parent/"gazm-reverse"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--local", action="store_true", help="Use existing sibling checkouts")
parser.add_argument("--mcp", action="store_true", help="Included by default. Build MCP too with --local")
parser.add_argument("disks", nargs="*", type=Path, metavar="DISK")
parser.add_argument("--out", type=Path, help="Fresh output folder for the two ports")
parser.add_argument("--archives", type=Path, help="Read downloaded release archives from this directory instead of GitHub")
args = parser.parse_args()
if args.archives and args.local:
    parser.error("Use --archives or --local, not both")
if len(args.disks) not in (0, 2) or (args.out and not args.disks):
    parser.error("Supply both the C64 D64 and Atari ATR, or neither for tools only.")
if sys.version_info < (3,11):
    sys.exit("Dropzone requires Python 3.11+.")
for path in args.disks:
    if not path.is_file():
        sys.exit(f"Missing disk image: {path}")
if args.disks and (args.out or root/"build").exists():
    sys.exit("Output already exists. Use --out with a fresh folder.")

def run(*cmd):
    result = subprocess.run(cmd)
    if result.returncode:
        sys.exit(result.returncode)

if args.local:
    if not (workbench/"setup.py").is_file():
        sys.exit(f"Missing {workbench}. See SETUP.md for source builds.")
    run(sys.executable, workbench/"setup.py", "--local", *(["--mcp"] if args.mcp else []))
    suffix = ".exe" if os.name == "nt" else ""
    os.environ["GAZM"] = str(root.parent/"gazm-next/target/release"/("gazm"+suffix))
    os.environ["ANALYSIS"] = str(workbench/"target/debug"/("gazm-6502"+suffix))
else:
    from common.release import install
    paths = install(args.archives)
    suffix = ".exe" if os.name == "nt" else ""
    os.environ.setdefault("GAZM", str(paths["gazm"+suffix]))
    os.environ.setdefault("ANALYSIS", str(paths["gazm-6502"+suffix]))

if args.disks:
    run(sys.executable, root/"build.py", *args.disks, *(["--out",args.out] if args.out else []))
else:
    print("Tools ready. Run python build.py path/to/c64.d64 path/to/atari.atr")

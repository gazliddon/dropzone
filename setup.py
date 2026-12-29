"""Fetch Gazm Reverse, build the toolchain and optionally generate both ports."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
workbench = root.parent/"gazm-reverse"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--local", action="store_true", help="Use existing sibling checkouts")
parser.add_argument("--mcp", action="store_true", help="Also build the optional MCP server")
parser.add_argument("disks", nargs="*", type=Path, metavar="DISK")
parser.add_argument("--out", type=Path, help="Fresh output folder for the two ports")
args = parser.parse_args()
if len(args.disks) not in (0, 2) or (args.out and not args.disks):
    parser.error("Supply both the C64 D64 and Atari ATR, or neither for tools only.")
if sys.version_info < (3,11) or not shutil.which("zsh"):
    sys.exit("Dropzone requires Python 3.11+ and zsh.")
for path in args.disks:
    if not path.is_file():
        sys.exit(f"Missing disk image: {path}")
if args.disks and (args.out or root/"build").exists():
    sys.exit("Output already exists. Use --out with a fresh folder.")

def run(*cmd):
    result = subprocess.run(cmd)
    if result.returncode:
        sys.exit(result.returncode)

if not workbench.exists():
    if args.local or not shutil.which("gh"):
        sys.exit(f"Missing {workbench}. Install GitHub CLI and run gh auth login to fetch it.")
    run("gh", "repo", "clone", "gazliddon/gazm-reverse", workbench)
if not (workbench/"setup.py").is_file():
    sys.exit(f"Existing {workbench} lacks setup.py. Update the checkout or use a fresh parent directory.")
run(sys.executable, workbench/"setup.py", *(["--local"] if args.local else []),
    *(["--mcp"] if args.mcp else []))
if args.disks:
    run(sys.executable, root/"build.py", *args.disks, *(["--out",args.out] if args.out else []))
else:
    print("Tools ready. Run python3 build.py path/to/c64.d64 path/to/atari.atr")

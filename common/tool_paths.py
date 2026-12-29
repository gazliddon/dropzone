"""Resolve the toolchain beside a generated project, with explicit path overrides."""
import os
from pathlib import Path
import shutil


def sibling(relative):
    for parent in Path(__file__).resolve().parents:
        candidate = parent / relative
        if candidate.exists():
            return candidate
    raise SystemExit(f"Missing {relative}. Run setup.py from the project checkout.")


def executable(variable, relative):
    if os.environ.get(variable):
        return Path(os.environ[variable]).resolve(strict=True)
    name = relative + (".exe" if os.name == "nt" else "")
    if __package__:
        from .release import installed
    else:
        from release import installed
    cached = installed(Path(name).name)
    if cached:
        return cached
    for parent in Path(__file__).resolve().parents:
        candidate = parent/name
        if candidate.is_file():
            return candidate
    found = shutil.which(Path(name).name)
    if not found:
        raise SystemExit(f"Missing {name}. Set {variable} or rerun setup.py with --mcp.")
    return Path(found)

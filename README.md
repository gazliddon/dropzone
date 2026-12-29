# Dropzone · C64 and Atari 8-bit

Rebuild both versions of Dropzone as readable assembly from your own disks. You’ll need the C64 TDB release (`.d64`) and the unzipped 720-sector UK Atari disk (`.atr`).

## Start with an agent

Open this repository in your coding agent and paste this.

```text
Follow AGENTS.md, ask for my disk paths if needed, rebuild both versions and show me the verified assembly files.
```

You need Python 3.11+ and GitHub CLI signed in with access to both private repositories. [Setup](SETUP.md) downloads verified tools for Windows x64, Linux x64 or Apple Silicon. No Rust installation required.

## Explore the game

The default build writes [C64 and Atari listings](SETUP.md) to `build/c64/game.gazm` and `build/atari/game.gazm`. Try asking your agent this next.

```text
Run the Atari tile probes and show me how one enemy becomes four chars at the scrolling seam on each machine.
```

Read [the comparison](atari/Comparison.md), [the C64 notebook](c64/Notebook.md) or [the agent instructions](AGENTS.md).

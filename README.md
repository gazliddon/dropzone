# Dropzone · C64 and Atari 8-bit

Rebuild both versions of Dropzone as readable assembly from your own disks. You’ll need the C64 TDB release (`.d64`) and the unzipped 720-sector UK Atari disk (`.atr`).

## Start with an agent

Open this repository in your coding agent and paste this.

```text
Follow AGENTS.md, ask for my disk paths if needed, rebuild both versions and show me the verified assembly files.
```

Setup gets Gazm Reverse and Gazm 0.13.0 for you. The first build needs Rust and native build tools. See [manual setup](SETUP.md) for Windows, Linux and macOS.

## Explore the game

The default build writes [C64 and Atari listings](SETUP.md) to `build/c64/game.gazm` and `build/atari/game.gazm`. Try asking your agent this next.

```text
Run the Atari tile probes and show me how one enemy becomes four chars at the scrolling seam on each machine.
```

Read [the comparison](atari/Comparison.md), [the C64 notebook](c64/Notebook.md) or [the agent instructions](AGENTS.md).

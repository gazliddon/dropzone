# Build and run Dropzone

## Rebuild on this Mac

Run these commands from the folder containing game.bin. The first step regenerates the [source modules](Source.md) and game.gazm. The build uses modules.gazm and src/*.gazm. The flat game.gazm is a reading copy. Preserve manual changes elsewhere before running it.

```sh
./Rebuild.command
~/development/gazm-next/target/debug/gazm build launch.toml
tail -c +34 Dropzone.prg | cmp - game.bin
```

For hand-edited src/*.gazm files, run just the second command. If the binaries are missing, build `cargo build -p gazm` in ~/development/gazm-next and `cargo build -p reverse-cli` in ~/development/gazm-reverse first.

The original disk is the reference. Dropzone.prg is an experimental direct launch built from the supplied game. The 33-byte prefix comprises the load address, BASIC SYS 2061 and startup code through $081F. The stub disables interrupts, clears decimal mode, selects $36 at $01 and jumps to $0820. The payload matches game.bin. This bypasses the original unpacker and monitor. The CPU probe verified the jump and port value. Both launches reached $0820 with identical game bytes in VICE. The disk had A=$10 X=$F0 Y=$02 SP=$F0 and the direct launch had A=$36 X=$00 Y=$00 SP=$F6. Both set port $01 to $36.

## Recreate the disk program

Rebuild.command also checks rebuilt-disk.prg against disk.prg. This is the 44,916-byte program extracted from the supplied disk, including its two load address bytes. For hand-edited modules run these commands in order.

```sh
~/development/gazm-next/target/debug/gazm build
python3 pack.py
~/development/gazm-next/target/debug/gazm build loader.toml
cmp disk.prg rebuilt-disk.prg
```

The TDB loader expands backwards from $B6AF. pack.py uses runs.txt to preserve the original 1,019 run boundaries and tail.bin for $BF00–$D000 outside the analysed game. It rejects incompatible changes to runs and escape bytes. loader.gazm uses org for execution addresses and put for storage addresses. The stub at $B6D1 moves via $0334 to $0801. The unpacker at $B6F0 moves to $0353 and starts at $0384. This layout is specific to this disk release.

## Fast debugging with gazm-dropzone

The registered MCP server uses [VICE 3.11](https://vice-emu.sourceforge.io/) on this Mac with PAL timing, ReSID 6581 and silent dummy output. Keep the [binary monitor](https://vice-emu.sourceforge.io/vice_13.html) on loopback. Use one client at a time.

- Start with `vice_launch({})` for a fresh emulator or `vice_restore({})` to discard the current run. Both load entry.vsf paused at $0820 and check every game byte. The snapshot includes the disk and uses the installed ROMs.
- Check `vice_compare({})`, then `vice_control({"action":"resume"})`. Inspection tools pause VICE. Use vice_screen to see the display and vice_joystick to queue input.
- To regenerate the snapshot close VICE after disconnecting and call `vice_launch({"image":"disk","save_entry":true})`. This boots original.d64 read-only. For a direct boot use `vice_launch({"image":"rebuilt","stop_at_entry":true})`.
- See [disk trace](evidence/disk-run.log), [direct launch](evidence/rebuilt-run.log) and [snapshot test](evidence/installed.out).

## Confirm the character identities

Use the [VICE monitor](https://vice-emu.sourceforge.io/vice_12.html) during a wave with humans. Start with `break exec $22e9` and continue with `x`. At the stop, inspect registers with `r`. X should be the new object index, Y the parent and A the chosen human or $7C. Step past the store and check $FB80+X. Compare with the on-screen drop and break at $2619 for the landing. See [targeting notes](notes/planter-targeting.md) for the separate retarget test at $2894. Record which image was running when reporting results.

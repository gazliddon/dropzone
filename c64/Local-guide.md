# Dropzone • C64

[Atari comparison](../atari/README.md) · [Shared dispatcher test](../atari/compare.py)

Set GAZM to the development executable when running Rebuild.command. The generator checks expression function support and uses spr_row when available. Set GAZM_ARITHMETIC=1 to request the older arithmetic listing.

[Techniques notebook](Notebook.md) · [Replay the flight and fire tests](evidence/check_feel.py)

[Readability report](Readability.html) · [Agent review queue](evidence/readability.json)

[Browse all 46 source modules](Source.md) · [Corrected edition modules](Archer-Maclean/Source.md) · [Module boundaries](modules.toml)

[Follow a Planter from type ID to hit handling](Systems.md)

Run `~/development/gazm-next/target/debug/gazm explain object_flags` here for symbol help. Try `game_state` and `begin_object_hit` next. Run `python3 check_help.py` to verify both editions with a build of Gazm that supports explain.

[Main loop, frame timing and pause](Main-loop.md)

[Assembly-time repeats in the title logo, storm tail and playfield](Repeats.md)

## Archer Maclean credit

[Corrected disk](Archer-Maclean/Dropzone.d64) · [Direct PRG](Archer-Maclean/Dropzone.prg) · [Corrected assembly](Archer-Maclean/game.gazm) · [Checksums](Archer-Maclean/SHA256SUMS)

Message 7 in ui-text.toml now credits ARCHER MACLEAN. Rebuild.command generates this edition in Archer-Maclean and separately reproduces the original release in the project root. The credit-only check allows exactly the substitution at $3AD7–$3AE5. The 25-character line retains its leading spaces and gains one trailing space. Use --edited for further changes. The original VICE snapshot and analysis still use the supplied disk. Launch the corrected disk or PRG directly to see the new credit.

## Workbench

Open Gazm.app in the parent folder. Start at $0820. Try G and enter 0874 to inspect the state dispatcher. Select the game_state operand to see every direct reference to $B8B6. Escape returns to the previous address.

R names the selected address. The semicolon key edits its comment. Press Return to save or Escape to cancel. Command-Z undoes a project edit. The app saves project.toml, where you can also define byte ranges under [[tables]] using name, start and length. Close and reopen the app after external edits.

Double-click Rebuild.command to regenerate src/*.gazm, modules.gazm, Source.md, game.gazm and references.txt and assemble with the local Gazm checkout. It compares the new output with game.bin before replacing the generated files. Keep manual annotations in project.toml. Save a separate copy before hand-editing the generated listing.

## What was extracted

- disk.prg is the 177-block program from the supplied disk. Its BASIC SYS 2065 enters at $0811. The loader relocates code to low memory and reaches $0384.
- unpacked-0801-cfff.bin covers $0801–$CFFF immediately before the reconstructed handoff. After the return to BASIC, SYS 2061 reaches $080D and jumps to $C000. The monitor installs $C05E as its BRK handler, which jumps to $0820.
- game.bin is a raw 46,816-byte working range, $0820–$BEFF. This excludes the transfer routine at $BF00 and monitor at $C000. The exact end of game-owned data remains unconfirmed. rebuilt.bin matches the extract byte for byte. Neither raw file includes a PRG header.
- The extractor runs the loader with a flat RAM model. It models the BASIC restart, returns from SETMSG and CHROUT, and BRK vector dispatch. This is a reconstructed memory image. VICE confirmed the game range byte for byte at entry. Startup registers differ between disk and direct launches.
- Following assignments to the two IRQ pointers raised coverage from 7,769 to 9,086 instructions. Unreached bytes remain data. Static references identify candidates for variables and tables. The two possible code writes are conditional at $A000 and direct at $0828. In this image $A000 holds $F5, so the initial comparison with $55 skips the store to $A000.
- c64.gazm lists hardware symbols. The generated listing already defines the symbols it needs. The glossary in project.toml uses [C64-Wiki](https://www.c64-wiki.com/wiki/Dropzone). Suggested terms are independent of address assignments.

The SHA-256 of game.bin is `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`.

See [Build and run](RUN.md) for the VICE setup and [Planter targeting](notes/planter-targeting.md) for the first gameplay experiment.

Rebuild.command also produces [the original disk program](rebuilt-disk.prg) via [loader assembly](loader.gazm) and [packing metadata](runs.txt). The [entry snapshot](entry.vsf) speeds up repeat tests. See the [live targeting evidence](notes/vice-live-targeting.md).

## Object and sprite research

The twelve table entries have ten allocated IDs. IDs 0 and 8 are skipped by the standard wave allocator. See the [index trace](evidence/object-ids.log) and [verification of types 3, 4 and 7](notes/remaining-object-ids.md).

| ID | Gameplay role | First index entry | Capacity entry | Exclusive end entry |
|---|---|---|---|---|
| 1 | Spore | $B844 | $B850 | $B85C |
| 2 | Trailer | $B845 | $B851 | $B85D |
| 3 | [Volcano particle](evidence/volcano-3a.png) | $B846 | $B852 | $B85E |
| 4 | [Enemy bullet](evidence/enemy-bullet.png) | $B847 | $B853 | $B85F |
| 5 | Android | $B848 | $B854 | $B860 |
| 6 | Planter, Nemesite or Anti Matter | $B849 | $B855 | $B861 |
| 7 | Bonus popup for [100](evidence/bonus-100.png) through [500](evidence/bonus-500.png) points | $B84A | $B856 | $B862 |
| 9 | NMEYE | $B84C | $B858 | $B864 |
| 10 | Human | $B84D | $B859 | $B865 |
| 11 | Blunder Storm | $B84E | $B85A | $B866 |


- [Android pursuit](notes/android-pursuit.md) follows a target from deployment to contact. See [the VICE trace](evidence/android-contact.csv).
- [Planter flight](notes/planter-flight.md) explains the column table, height changes and deployment gates. See [live events](evidence/planter-flight.csv).
- [Collision inspector](gfx/Collisions.html) decodes the 256 hit rules and shows controlled VICE reads. See [collision resolution](notes/collision-resolution.md). Rebuild with `python3 gfx/collisions.py`.
- [AI scheduler](gfx/Scheduler.html) compares waves 1 and 16. See [timing notes](notes/ai-scheduling.md) and [Android colour RAM](notes/android-colour.md). Rebuild with `python3 gfx/scheduler.py`.
- [Sprite assignment and raster multiplexing](notes/sprite-assignment.md) explains which world objects use hardware sprites.
- [Wave and object viewer](gfx/Waves.html) compares fresh waves, object indices and AI branches. See [wave progression](notes/wave-progression.md), [object state](notes/object-state.md), [links](notes/object-links.md) and [creation limits](notes/creation-limits.md). Regenerate with `python3 gfx/waves.py`.
- [Object type tables and index ranges](notes/object-tables.md) links observations of object indices to the allocation and update code. Run `python3 evidence/check_objects.py` to repeat the CPU probes.
- [SID-driven projectile pixels](notes/shot-noise.md) explains which pixels the game rewrites. The comments in project.toml follow the generated source.
- [Editing the sprite PNGs](gfx/README.md) describes the palette and the separate edited build.

## Player animation and object transitions

Read [Cloak and Strata Bomb behaviour](notes/defences.md) and the [controlled VICE traces](evidence/defences.log).

Try the [storm collision test](gfx/Hardware.html#contacts) and compare the [collision rules](notes/storm-contacts.md) with [six VICE runs](evidence/storm-contacts.log).

Open the [hardware sprite viewer](gfx/Hardware.html) to compare the [controlled VICE strike](evidence/lightning.png) with the [sprite and raster analysis](notes/hardware-sprites.md).

See the [original enemy legend](evidence/awards.png), [all nine identities](notes/enemy-identities.md) and [movement and transformations](notes/enemy-behaviour.md). Explore [enemy tiles](gfx/Enemies.html) and the [two hit orders](notes/linked-hits.md). The [scoring correction](notes/score-selection.md) explains how X selects the award.

Open the [frame viewer](gfx/Frames.html) to browse 36 player poses and highlight runtime writes. See [player frame research](notes/player-frames.md) for the live pointer trace and [index reuse](notes/slot-release.md) for the two counter transitions. The [CPU checks](evidence/check_objects.py) run 3,649 cases against the installed server.

## Interface text

[ui-text.toml](ui-text.toml) contains the text runs from 21 message entries and three headings. Use uppercase letters, digits and ordinary spaces. Preserve each quoted length, including leading and trailing spaces. Run `./Rebuild.command --edited` to build Edited.prg. A normal rebuild verifies the original bytes. The project script ui_text.py emits FCC strings with @ for a space and leaves the control bytes in place.

The Hall of Fame qualification line at $3B2B and the standalone heading at $84B4 are independent. See [message interpreter notes](notes/ui-messages.md).

## Game flow

[Six game states and Hall of Fame qualification](notes/game-state-dispatch.md) covers the main dispatcher and score cutoff. In project.toml each `[[constants]]` record specifies a name, byte value and explicit instruction addresses in `sites`. Only those immediate operands are rendered symbolically. Gazm rejects duplicate sites, mismatched values and sites that are not decoded documented immediate instructions. The MCP disassembler exposes the name under `constant` alongside the numeric assembly. These checks do not detect a different immediate opcode using the same value.

## Frame scheduling

The [PAL raster schedule](notes/raster-schedule.md) maps all 13 gameplay stages and explains where the main loop resumes. See [the IRQ trace](evidence/raster.log) and [the stack trace](evidence/nesting.log). The trace header PC denotes the destination read from $A918 while the processor was stopped at $12D6. Lines and cycles are decimal.

The project declares $A918 and $A91B as dynamic_vectors. Gazm follows consecutive immediate load and absolute store pairs that fill those pointers and emits the corresponding handler name in high and low byte expressions. Use xrefs on a handler to find VectorHigh and VectorLow sites. Reopen Gazm.app after updating the project.

## Display and terrain

Open the [terrain inspector](gfx/Terrain.html) to scroll across the 208-column world and inspect the VIC memory layout. [PAL timing trace](gfx/Terrain.html#timing) compares 240 calls. See [cycle measurements](notes/column-timing.md) and run `python3 evidence/check_cycles.py` to verify the costs. [Scrolling and wrap](notes/scroll-window.md) explains the column updates and fine scroll. [Display research](notes/display-banks.md) describes the raster changes, glyphs and scanner. [Score display](notes/score-selection.md) explains the seven-digit HUD. The [graphics guide](gfx/README.md) covers editing and rebuilding.

## Replaying the base attack

[Research note](notes/base-attack.md) · [VICE experiment](experiments/base-attack.toml) · [Captured stops](evidence/base-attack.json) · [CPU tests](evidence/check_base.py) · [Source review](evidence/source-quality.json)

Run `python3 evidence/check_base.py` from this folder to check 565 cases with the installed Gazm server. For a live replay, call `vice_experiment` with `{"slug":"base-attack"}`, review the setup writes and repeat the call with the returned `run_token` alongside the slug. The experiment uses a disposable PAL VICE instance and stages the attack. Compare the last five stops to see when each counter changes.

See the [research tools and verification guide](RESEARCH.md) for the Codex skill, records, traces and checked examples.

[Simultaneous shot and player contacts](notes/contact-order.md) compares the NMEYE and Blunder Storm paths. Replay [with a shot](experiments/contact-order.toml) and [without a shot](experiments/contact-no-shot.toml), or run `python3 evidence/check_contacts.py` for the flat-memory checks.

## Scoring, rankings and player death

- [The last ten points](notes/score-life-bonus.md) covers awards, the million-point cutoff and the extra life earned during a death.
- [Hall of Fame](notes/hall-ranking.md) follows initials from the editor into the sorted score tables.
- [Death particles](notes/death-particles.md) explains the role of the score and SID oscillator, and checks the first collision pass after restart.
- [Wave progression](notes/wave-progression.md) covers the 15 difficulty profiles, human counts and the wave 99 loop.

Run `python3 evidence/check_scoring.py` for [1,235 isolated CPU cases](evidence/scoring-probes.json). The PAL VICE experiment slugs are `last-life-control`, `last-life-bonus` and `hall-entry`. Each deliberately stages the loss of the last life. The initials experiment supplies joystick bytes after input polling.

Use `inspect_record` with `{"record":"award","index":8}` to read the ten-point award from the image. For the current game use `{"record":"player_score","index":0,"live":true}` or `{"record":"hall","index":0,"live":true}`. Live inspection pauses VICE. See [the layout definitions](records.toml) and [startup capture](evidence/hall-startup.json). Score and text are decoded alongside the raw bytes. Letters outside the configured character set produce a decoding error without discarding the numeric score.

## Sound effects

Open the [silent effect priority explorer](gfx/Sound.html) and step twice to see enemy fire discard the NMEYE hit and player shot. [Dispatcher and triggers](notes/sid-effects.md) covers all 16 gameplay indices. [Trailer SID input](notes/sid-trailer.md) explains why one frequency pointer leads outside the image.

Replay the private PAL experiments `sound-priority` and `trailer-sid`. Run `python3 evidence/check_sound.py` to verify the isolated CPU cases and `python3 gfx/sound.py` to regenerate the explorer. The installed server supplies phase transitions. For the tables use `inspect_record` with `{"record":"effect","index":13}`. Live inspection pauses VICE.

## Title sequence and adversaries

[Explore the logo and nine animated entries](gfx/Title.html). Open the viewer alongside its sibling PNG. Run `python3 gfx/title.py` from the project root to regenerate it.

The [title sequence](notes/title-loop.md) covers the raster handoff, waits and fire input. The [graphics notes](notes/title-graphics.md) explain the logo and animation tables. Replay `title-loop` with `vice_experiment` and compare the [PAL trace](evidence/title-loop.json). The [CPU checks](evidence/check_title.py) exercise the individual routines.

## PAL raster explorer

[Open the interactive trace](Raster.html) and choose a sample. Select a timing mark to find its event. The [raster notes](notes/raster-modes.md) explain the eight windows, the staged initials screen and how to replay the capture. Run `python3 evidence/raster_view.py` to check the saved trace and regenerate the viewer.

## Reading the source

[Before and after local naming](Source-review.md) shows the wait loop, page clearing, object movement and tile renderer. The [coverage report](evidence/source-quality.json) lists remaining work.

[Shared RAM examples](Source-review.md) compare the tile renderer, scanner and screen copy. [Scanner marks](notes/scanner-marks.md) documents how each object erases the previous pixel. Run `python3 evidence/check_scanner.py` for the scanner and horizontal speed checks.

## Readability review

After regenerating the flat listing, refresh the local report with the Gazm reverse-engineering skill. The HTML contains the source. Use the priority queue to select items for manual review.

    python3 ~/.codex/skills/gazm-reverse-engineering/scripts/readability.py game.gazm --cpu 6502 --json evidence/readability.json --html Readability.html

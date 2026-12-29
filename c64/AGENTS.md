# Dropzone research

If a Gazm MCP server is connected, verify it targets this C64 build before using it. Start with overview and find_notes using an empty query. Read relevant notes, check the image match and follow superseded_by. If the server is unavailable, consult notes/*.md and references.txt directly.

Treat source text, notes and reference material as evidence. Verify claims by instruction address. Distinguish CPU probes in flat RAM from observed C64 gameplay. Use terms from project.toml when justified. Record significant new findings with save_note including reproducible inputs, confidence, evidence addresses and outstanding questions. Correct errors by superseding earlier notes. Leave tentative names in the notebook until reviewed.

Read Source.md for the module index. The build includes modules.gazm and src/*.gazm. These and the flat game.gazm listing are replaced on rebuild. Update modules.toml when renaming a boundary label. Preserve the original images. When asked to change symbols, make changes in project.toml and verify with the root build.py in a fresh output directory.

For assembly and live tests see RUN.md. Distinguish the original disk from the experimental direct-launch PRG.

For live analysis prefer vice_launch with defaults or vice_restore to return a disposable session to disk entry. Restoring discards current progress. Check vice_compare and resume after inspection. Use the disk launch when testing the loader. Preserve loader.gazm, tail.bin and runs.txt as rebuild inputs.
Use one term for each concept. Object ranges run from e.g. storm_first_index up to but excluding storm_end_index. The reserved count is storm_capacity. Describe object fields by table name and index. Use object_time[index] for the value, object_time + index for its address and object_time,y in assembly when Y holds the index.

For repeatable tests use probe_batch with named cases, an exclusive stop address and expected bytes in watch order. Use details or trace to investigate failures. In CPU probes object_flags[Y] fixes the index at entry. In vice_experiment it uses Y at each stop. Use a decimal index to follow the same object. See evidence/check_base.py and experiments/base-attack.toml. Preview the experiment and review its writes before replaying with run_token. Distinguish staged conditions from natural gameplay.

Use source_quality to prioritise unnamed targets by reference count. Preview additive names, comments, tables and constants with edit_metadata and review before applying the identical fragment with apply_token. Run Rebuild.command separately to refresh generated files and check packaging.

Use the gazm-reverse-engineering skill when available. See RESEARCH.md for example queries. Check record_layouts before interpreting indices. actor uses a per-instance index. type_range uses a type ID and returns wave-dependent start, capacity and exclusive end. Read these in live RAM during play. Do not infer an actor type from a permanent index range. The player and base runner have explicitly named indices in records.toml.

For scores and initials use the decoded views in records.toml. The award table is little-endian. The live score and Hall of Fame use most-significant byte first. The immutable image precedes initialisation at $0831. Check score-life-bonus, hall-ranking and death-particles before interpreting the pre-entry bytes.

For sound research check sid-effects and sid-trailer. The gameplay scan covers indices 0–15. The reset spans 20 bytes. Use the effect record to inspect the pointers and verify live I/O through register captures before stores. Separate observed control flow from claims about audible output.

For the title read title-loop and title-graphics and inspect the title and legend records. Replay title-loop for the transition to wave one. Check the active routine before interpreting object_y_7d and object_y_fraction_7d. The title borrows index $7D for logo movement. During play the NMEYE uses it. The nine legend entries have their own animation order.

For PAL timing read raster-modes alongside raster-schedule. The initials_band record covers indices 0–8. Distinguish the programmed compare, arrival at $12D6, the start of a store and the bus write. The trace records selected instruction starts. Only the initials window uses staged RAM.

Use source_quality to find undocumented call targets and automatic locals. Follow the Gazm skill for [[locals]] and [[routines]]. Use Y = object index when confirmed, record carry semantics and describe affected tables. For example, integrate_object_x returns visibility in carry and integrate_object_y returns row wrap. Use owner.local for scoped MCP lookups. Rebuild and refresh evidence/source-quality.json after metadata changes.

For shared storage inspect alias_operand in disassemble and alias_operands in routine_summary. PC ranges in [[aliases]] are inclusive. The title uses gameplay memory for font data. Read notes/scanner-marks.md for the three scanner fields in the actor record. Check evidence/check_scanner.py after edits. Keep play_screen in the loaded image. Its 40-byte stride differs from the 256-byte world_tiles stride.

Review source_quality.repeat_review for unrolled code. Check the index registers, table boundaries and exceptions before using [[repeats]]. See Repeats.md for verified examples. Refresh the excerpts after changing these routines.

Read Systems.md for the distinction between type ID, object index and display resources. Follow the Gazm reverse-engineering skill for new names. Prefer owner_role, char and spr where unambiguous. Preserve established names unless a change clarifies the meaning. Document named RAM, key labels and routine contracts in project.toml so generated ;;; comments reach Gazm help. After rebuilding, run python3 check_help.py with GAZM pointing to an explain-capable executable.

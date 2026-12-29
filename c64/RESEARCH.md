# Gazm research plan

1. Separate reusable models from the instruction decoder. Test control flow, memory references and table hypotheses with synthetic addresses above 64 KiB. Adapt the current NMOS 6502 analysis to the models.
2. Resolve optional project records from records.toml. Test parallel arrays and contiguous structures against the same field reader, including invalid indices and overflow.
3. Expose routine_summary, memory_usage, infer_tables, inspect_record, trace_record and trace_writes over MCP. Keep live sampling in the VICE adapter. Distinguish baseline image bytes from RAM and observations from hypotheses.
4. Surface outstanding notebook questions and enable verified renames. Keep generated output reproducible. Bind previews to inputs and reject stale proposals.
5. Document a reusable Codex skill, CPU and platform notes, and a Dropzone profile. Validate in the installed server, exercise live inspection and retain replayable tests.

Scope for this pass covers the existing 6502 decoder and PAL VICE. A second decoder, machine emulator or graphics detector requires a separate adapter. Use a C64 sprite format check on known project data as a first platform example. Never interpret a game-specific index or field in the generic code.

## Implementation and checks

All five steps above were exercised. The installed Codex skill is `$gazm-reverse-engineering`. Its source lives in `gazm-reverse/skills/gazm-reverse-engineering`. The server exposes 33 tools. Restart an existing client if its tool list is stale.

| Layer | Implementation | Boundary |
|---|---|---|
| Portable analysis | `reverse-core/src/lib.rs` | Traverses supplied control flow, indexes static accesses and resolves record addresses. Tested with 64-bit addresses above $FFFF. Use a separate graph per memory mapping. |
| CPU | `reverse-6502/src/research6502.rs` | Supplies NMOS 6502 flow and memory semantics. An indirect jump terminates the static path. |
| Platform | reverse-c64 and reverse-session | [c64.toml](c64.toml) selects the rebuilt program. VIC-II previews and RAM checkpoints are C64 specific. |
| Optional data model | Layout, byte fields, counts and strides | [records.toml](records.toml) describes two views of Dropzone. Projects without this file still have static analysis. |
| Project | Names, research, experiments and special indices | The player, base runner, type ranges and wave behaviour belong here. |

## Using the tools with Dropzone

| Question | Tool | Arguments |
|---|---|---|
| Which tables does the runner use? | routine_summary | `{"address":"advance_base_runner"}` |
| Which instructions refer to the flags table base? | memory_usage | `{"address":"object_flags"}` then add `"offset":64` for page two |
| Where might there be unnamed tables? | infer_tables | `{}` |
| Which record views exist? | record_layouts | `{}` |
| Where is the player state? | inspect_record | `{"record":"actor","index":127}` |
| Which indices are available to Blunder Storm this wave? | inspect_record | `{"record":"type_range","index":11,"live":true}` during play |
| What changes as the base runner moves? | trace_record | `{"record":"actor","index":126,"until":"advance_base_runner","samples":8}` |
| When is a rescued human removed? | trace_writes | `{"address":"humans_inside","samples":1}` near arrival |
| What does this VIC-II block look like? | c64_sprite_preview | `{"address":"shot_sprites"}` |
| What questions were recorded? | research_status | `{}` |

The live record query and both trace tools require an appropriate VICE session. Live sampling pauses the emulator. Resume after inspecting. A breakpoint hit is one sample and can occur several times per frame. Try the [controlled base attack](experiments/base-attack.toml) for reproducible gameplay evidence.

Use `rename_symbol` with `old` and `new` for explicit names. Preview and check external scripts, comments and field names. Repeat with `apply_token` to update project.toml. Run Rebuild.command for generated listings and packaging. The verification test renamed a symbol in a disposable copy and matched all 46,816 bytes. The live project rejected the same rename because a saved experiment depended on the name.

## Evidence

- [Static results](evidence/research-tools.json) show 80 reads and 47 writes with operand base object_flags. These counts describe instructions. They do not measure execution frequency.
- [Live monitor output](evidence/record-monitor.json) captured the same-value store to $0828. The instruction at $082C writes $F5. VICE stops at $082F. Three samples at $0831 show Y descending from 8 to 6. This startup test verifies sampling before gameplay. The actor bytes here are uninitialised game state.
- [Monitor fixture](monitor-test.json) can be replayed from this folder with the following command on this Mac.

```sh
GAZM_LIVE_TEST="$PWD/monitor-test.json" cargo test --manifest-path "$HOME/development/gazm-reverse/reverse-session/Cargo.toml" --offline --locked record_monitor -- --ignored --nocapture
```

The 16 Rust tests include this private-port monitor test. The [object checks](evidence/check_objects.py) and [base checks](evidence/check_base.py) reproduced all 4,214 CPU cases. The next portability milestone is to implement another CPU adapter and validate it on an independent game image.

## Reusable tool ideas from collision research

The [contact-order investigation](notes/contact-order.md) used two 16-step VICE runs and 1,054 CPU cases. Three improvements would transfer to other projects.

1. Fork an experiment at a named stop. Restore the same machine state for each variant, allow one declared input change and compare samples by step ID. The two current runs already differed in one drawn bit before the test. Report early differences as well as outcomes.
2. Generate a Cartesian product of named probe inputs and split it into batches at the server limit. Retain changed input values with any failing case. This would remove the custom Python loops and manual batch split in evidence/check_contacts.py.
3. Show the last writer of a byte across interrupt entry and return. Distinguish saving, overwriting and restoring a scratch byte. A watchpoint stop PC can follow the store, so verify the writer against the executed instruction trace.

These are proposed additions. Current experiment files remain independently replayable.

### Proposed tool improvement — context-sensitive aliases

Allow an address to have different display names by routine range or observed runtime phase. For example, $F67D holds the logo position during the title and the NMEYE position during play. Keep object_y_7d as the shared symbol when the context is unknown or ambiguous. Verify that both the RAM image and loaded PRG still assemble byte for byte.

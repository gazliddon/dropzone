# PAL display interrupts from the intro through initials entry

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

[Raster explorer](../Raster.html) · [Monitor events](../evidence/raster-modes.json) · [Gameplay handler list](raster-schedule.md)

The RAM IRQ vector enters $12D6 and dispatches through $A918. In the eight windows below VICE stopped there 120 times. These lines mark dispatch. A register store in the viewer marks the start of the instruction, several cycles before the write. The clock and vector columns are snapshots. The handler often installs its successor before it finishes.

| Window | Observed PAL lines in display order | What changes |
|---|---|---|
| Early intro | 40, 70 | $85FD arms 70 + 8 × logo row in the low compare byte. The sampled row is zero. $865A advances frame_tick and scales the logo. |
| Legend | 16, 90, 134, 240 | The top handler updates the tick and logo. At 90 the character selection changes from $CA to $CE. The lower handlers change colours and slide the six rows. |
| Bounce | 40, 78, 232 | The middle handler waits for the low raster byte to exceed 86, 88 and 96. The control stores start on 89 and 97. The lower handler advances the logo. |
| Split | 40, 78, 212 | The middle handler replaces 232 with 212 and shifts the halves. |
| Rankings | 40, 78, 212 | The top handler stripes four sprites. The middle handler switches to $CE and enables five sprites. The lower one restores $CA. |
| Wave start | First dispatch at 276, then the gameplay chain | The game enters with a different timing alignment. Do not use 276 as a repeating compare. |
| Play | 25, 90, 130, 138, 178, 186, 194, 202, 210, 220, 224, 240, 248 | $D018 selects $12, then $18, $1A, $1C and $1E. The line 210 handler selects the lower bank and $EC. The compare for 224 is 223. |
| Initials | 40 | One long IRQ runs nine sprite bands, updates sprite RAM and then polls the editor. |

### The update can span several interrupts

At 248 the secondary vector leads to $0C61. The handler increments frame_tick and arms 25 before CLI. The first three wave-start returns at $0D21 were on lines 154, 88 and 19 of the next frame. Before the first return, the dispatcher ran at 25, 90, 130 and 138. The three later play samples returned on 40, 38 and 40. The foreground reached $2097 on 48, 76 and 53 with the play clock exactly one ahead of the object clock each time. By the next sampled update the clocks agreed. The foreground comparison at $092B explains why this work can move relative to the beam.

### Nine bands inside one interrupt

Use the initials_band record with indices 0 through 8. The 15 parallel tables start at $9119. The thresholds are 40 through 208 in steps of 21. $920D waits while the threshold is at least the low raster byte. The first threshold has already passed after setup. The nine $D015 stores began on lines 46, 62, 83, 104, 125, 146, 167, 188 and 209 in each of three complete steady passes. Their values were $E0, $FF, $7F, $71, $71, $71, $71, $7F and $FF. The separate Y mask selects which sprites get a new Y coordinate, starting with bit 7 for sprite 7.

$92A1 writes mirrored rows to two pairs of 64-byte sprite records at $E000 and $E080. It reads SID oscillator 3 at the phase thresholds for colour values. This is separate from the sprite pattern source at $90AD. Scratch names change meaning here. $B914 holds the lower compare during the attract sequence and the pattern OR mask during initials entry.

## Instruction evidence

- `$12D6  jmp ($a918)`
- `$865A  pha`
- `$8AB5  inc $40`
- `$8BBB  pha`
- `$8C50  cpx $d012`
- `$8C6B  sta $d011`
- `$8C77  sta $d016`
- `$8CA5  sta $d012`
- `$8CB4  pha`
- `$0C61  pha`
- `$0C9A  cli`
- `$0D21  rti`
- `$092B  lda $b842`
- `$2097  jsr $24f3`
- `$905F  pha`
- `$91B0  lda #$ff`
- `$920D  cmp $d012`
- `$9275  lda #$80`
- `$92A1  lda #$e0`
- `$92EB  ldy $b97b`

## Reproduction

From the project root run python3 evidence/trace_raster.py > /tmp/dropzone-raster.json with x64sc on PATH. The script verifies entry.vsf against game.bin in a private PAL machine. Port 2 fire starts play after the rankings. Only after both play samples does it stage the qualifying last life using the score from hall-entry. Run python3 evidence/raster_view.py /tmp/dropzone-raster.json to check and render that capture. Omit the path to restore the viewer from the checked-in trace. Direct stores are sampled selectively. Indexed writes, exact bus write cycles and intervening frames are outside this trace.

## Open questions

How far can the gameplay update extend under heavy object load? Which visible pixels change at the bank switch on a busy sprite line?

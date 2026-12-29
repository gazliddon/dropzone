# From the opening logo to the Hall of Fame and back

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

[Explore the legend and logo](../gfx/Title.html) · [PAL monitor stops](../evidence/title-loop.json) · [Replay](../experiments/title-loop.toml)

The title runs inside state 0. Its own title_phase byte at $B90A controls the raster handlers. Leaving the display unattended runs a scripted sequence. The enemy figures use a character animation table, with no autonomous player or enemy AI in this path.

| Phase | Foreground and raster work |
|---|---|
| 0 | The intro pair advances logo motion and expands the image vertically. The foreground waits at $80AB. |
| 1 | The regular title chain shows the credit and the adversaries heading. It slides the six legend rows into position, then adds the point values. |
| 3 | The foreground requests the handoff. The bottom title interrupt changes the next raster vector to irq_attract_top. |
| 4 | The attract handler acknowledges the handoff and the lower interrupt updates the falling logo. |
| 5 | The middle interrupt shifts the two halves of the upper logo apart. Twenty shifts per half clear the four rows. |
| 6 | The rankings appear. The first entry is enlarged with sprites. On timeout the code jumps back to run_title_sequence. |

The observed route skips phase 2. After initials entry, show_hall_first requests a shortcut directly to the ranking display. See [the Hall of Fame investigation](hall-ranking.md).

### Timing and input

wait_title_or_fire waits for X plus one changes of frame_tick, checking active-low fire after each. Both the settled legend and the rankings have six waits of 128 ticks. Each hold is 768 ticks, roughly 15.4 seconds at 50 Hz. The legend uses $49 as its countdown and the rankings use Y. Consecutive stops in each hold were 128 ticks apart modulo 256.

The first cycle had no joystick input. On the next slide the replay pressed port 2 fire. At $8177 the slide counter was still 158 of 160. The title returned to $08D9 with game_state still zero. The first play decision at $09AD then reported state 1 and wave 1. No RAM values were injected.

### Logo movement

Index $7D supplies the vertical position, fraction, speed and direction while the title is running. In gameplay that same index serves the NMEYE. The attract path starts at row 1 with a goal of row 21. On impact, speeds below $40 settle the logo. Otherwise it reverses direction and halves the speed, clearing the low two bits. The settled flag lets the foreground start the split after a short wait. The fixed-point movement and the character row stamps are separate operations.

## Instruction evidence

- `$08D6  jsr $a9c3`
- `$08D9  jsr $0eb4`
- `$8009  jsr $a9f0`
- `$80AB  lda $b90a`
- `$814A  lda $b92a`
- `$8162  ldx #$7f`
- `$8177  lda $d012`
- `$817F  lda $40`
- `$883C  lda $b90a`
- `$89A1  lda #$03`
- `$8A26  sta $b90a`
- `$8A71  ldx #$7f`
- `$8A7E  jmp $8009`
- `$8AE3  sta $b90a`
- `$8C7A  ldx $b90a`
- `$8D41  ldy #$7d`
- `$8D57  lda $f700,y`
- `$8D74  sta $b910`
- `$8DC4  lda $b908`
- `$8E28  lda #$06`

## Reproduction

Preview and replay title-loop with vice_experiment. Compare hold through switch and show through restart, then inspect fire-on-slide, early-exit, title-return and first-wave. Run python3 evidence/check_title.py for the isolated CPU checks. For an interactive snapshot use inspect_record with record title, index 0 and live true while the title is running.

## Open questions

How does an early press during the initial scaling phase behave if released before the first interruptible wait?

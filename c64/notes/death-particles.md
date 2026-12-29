# The score gates SID noise in the death explosion

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The low bit of score_byte_2 is the parity of the hundreds digit. update_life_loss_particles puts this bit in $45. At $98ED the oscillator sample is ANDed with that mask. Even hundreds always select character base $86. Odd hundreds permit an odd oscillator sample to select $1C. The final character adds object_tile_offset[index] divided by four. This is a choice of character code for the current cell. The trail left behind has a separate test.

The explosion borrows the enemy bullet tables. Initialisation prepares 112 indices. The update initially visits eight, then opens all 112 at clock $30. The frame handler advances play_clock while the particle pass advances object_update_clock by two. The updated high nibble selects the playfield colours. At $24 the code hides the player by setting X to zero. At $30 the reverse flash index reads the first byte of the adjacent player colour table. The particle count must drain before the game spends a spare.

In the [last-life replay](../evidence/last-life-bonus.json) restart cleared the player's vertical speed. The first collision pass already reached $1CEE with cloak_active zero, effect_phase $F0, play_clock zero and object_update_clock 40. The delayed actor updates and the two contact protection gates are separate. This result describes the staged restart and does not rule out other protections.

See [wave progression](wave-progression.md) for the survivor counts and [CPU results](../evidence/scoring-probes.json).

## Instruction evidence

- `$0B48  jsr $a95d`
- `$0B5D  lda $b842`
- `$0B76  stx $b853`
- `$0B90  lda $0b13,y`
- `$0B99  inc $b842`
- `$0BBC  lda #$00`
- `$0BD1  lda $b86b`
- `$0BFC  sta $f77f`
- `$0D43  jsr $a99f`
- `$1CE1  lda $b8b2`
- `$1CEE  lda $b92b`
- `$9829  lda $b82f`
- `$9858  and $b82b`
- `$985B  sta $45`
- `$98ED  lda $d41b`
- `$98F0  and $45`
- `$98F4  ldx #$1c`
- `$9902  sta ($4e,x)`
- `$99B8  ldy #$00`
- `$A2A0  sta $b837`

## Reproduction

Run python3 evidence/check_scoring.py. The 400 particle cases cross all 100 packed digit pairs with four synthetic oscillator values. Follow index 0 from $9829 to $9904 and check the write to $44DC. The pose offset of 48 adds 12 to the chosen base. Replay last-life-bonus to inspect the first collision check after respawn.

## Open questions

How does the distribution of the two character families change with real SID timing during a complete explosion?

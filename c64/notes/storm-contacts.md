# Blunder Storm contacts, shot priority and life loss

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Controlled PAL VICE runs confirmed lethal contact with both cloud heights, the extended lightning bolt and the row 7 scrolling tail. Each sample entered state 3 and awarded 250 points with base scoring enabled. In the two controls the player remained in state 1 at zero points. See evidence/storm-contacts.log.

| Storm row | Player row | Setup | Sprite latch | Outcome |
|---|---|---|---|---|
| 2 | 1 | Cloud | $30 | Life lost |
| 4 | 3 | Cloud | $50 | Life lost |
| 2 | 8 | Extended bolt | $50 | Life lost |
| 7 | 8 | Scrolling tail | $50 | Life lost |
| 2 | 8 | Cloud without bolt | $00 | Safe during observation |
| 2 | 8 | Bolt four columns away | $00 | Safe during observation |

### Why the player can die and score

$1494–$149D saves VIC background and sprite collision bits at $B92C and $B92B. $1906 processes shot contacts with characters and sprites before player contact, then clears both saved bytes. The player path requires $B8B2 zero and bit 7 of $B895 set. With player bit $10 and an enemy bit, the NMEYE bit $80 takes priority. Otherwise either storm bit selects type 11 and the first storm slot with both high flags set. The player path does not test storm height. It cannot distinguish cloud, bolt and tail from these bits alone. The latch records participants across the raster bands, without identifying individual pairs.

$1D0A calls the normal object hit routine, which changes the storm flags from $C0 to $20 and can award 250. This path inherits skip_base_award at $B8EC. Setting it to 1 in an isolated probe suppressed points but still cost a life. $1DCA sets life_loss_pending and $09AD selects state 3. No live frequency is inferred for score suppression.

### Why shots behave differently

For a visible storm the highest numbered shot bit selects the sprite Y shadow at $B80F+X. Sprite 6 alone accepts row 4 with Y below 95. Sprite 5, alone or together with 6, accepts row 7 below 95 or row 2 below 55. A successful shot clears skip_base_award before removal.

With $B92B=$31, one eligible row 2 storm and one shot, Y=54 removed the storm before the player check. At Y=55 the shot failed and the player lost a life. This is a synthetic CPU comparison, not a recorded simultaneous hit. The collision controls in gfx/Hardware.html use these thresholds. The 72 combinations at Y 54, 55, 94 and 95 were checked against the CPU.

## Instruction evidence

- `$1494  lda $d01f`
- `$149A  lda $d01e`
- `$1906  ldy #$03`
- `$192A  jsr $1939`
- `$192D  jsr $1ce1`
- `$1932  sta $b92b`
- `$198E  ldx #$03`
- `$199E  lda $b80f,x`
- `$19A5  lda $b92b`
- `$19C6  cmp #$37`
- `$19CA  lda #$00`
- `$1CE1  lda $b8b2`
- `$1CF1  and #$10`
- `$1CFC  and #$80`
- `$1D0A  jsr $1b06`
- `$1D1D  lda $f980,y`
- `$1DCA  sta $b8d8`
- `$1B92  lda $b8ec`
- `$09AD  lda $b8d8`
- `$09B4  sta $b8b6`

## Reproduction

Run python3 evidence/check_objects.py. For VICE restore and compare the disk snapshot per RUN.md. Start play, set $B8E7 to 13 decimal at $A237, then stop at $2CF6 after $0CCD. Clear the storm flags and $F9FD, then set the first storm flags to $40, X to the player column plus the pose offset modulo 208, X speed to zero, row and $FB00+slot to the recorded values. Set $F67F to the player row and clear $F6FF and $F77F. Inspect $1CE1, $1DCD and $09B7. The two controls ran for nine player checks. Restore the snapshot when done.

## Open questions

Which gameplay sequences leave $B8EC set at the player check? Trace the collision gates and simultaneous contacts with the NMEYE.

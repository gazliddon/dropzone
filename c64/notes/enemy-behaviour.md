# Planter transformations, Spore release and Trailer steering

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

A linked Planter whose vertical update reaches row 14 or 15 sets state 3 at $2311. The next normal dispatch uses $23A5, which tracks the player column and selects a vertical goal. It draws the Nemesite map. This is a change of state in the existing slot. When $B8EE, $B8EF, $B8F2 and $B8F6 are all zero, $2857 starts Anti Matter mode. $2728 detaches linked Androids and resets active Planters to flags $50 with a 16-count delay. $20CE selects $A884 and $2120 overrides normal state dispatch.

A Spore hit calls $9635 via $A930. With Trailer capacity enabled, the first slot is trailer_start + 4 * (spore_slot - spore_start). All four start at X+1,Y+1 with zero fractions and states 10,0,1,9. The SID sample masked by $7F and ORed with $10 seeds each steering byte.

$9410 has 18 rows of four next-state choices. The low three state bits select whether to make a decision. For values 0–2, a stored byte of $FF or a higher SID sample selects player-relative steering. Otherwise use the low two bits of the stored byte. The horizontal comparison accounts for the 208-column wrap, and the low bit records whether the Trailer row is at least the player row. At row zero or 15 a table overrides this choice. Other states use the first entry in their row. Four arrays then set speed and direction.

For a visible low-row Blunder Storm in the idle branch, a SID sample of $FC–$FF starts a 40-count sequence. At count four the code calls $2E6A. The NMEYE uses slot $7D and aims for the player column. Vertical integration requires visibility and a countdown below nine. These observations come from code and controlled CPU inputs. No frequency distribution is assumed for SID samples.

## Instruction evidence

- `$2306  cmp #$0e`
- `$2311  sta $f980,y`
- `$2144  jsr $23a5`
- `$23B9  lda $b823`
- `$20CE  lda #$a8`
- `$2120  jsr $2466`
- `$2857  lda $b8ef`
- `$2742  sta $f980,y`
- `$278C  sta $f980,y`
- `$1B45  jsr $a930`
- `$9635  lda $b851`
- `$9647  adc $b845`
- `$9676  lda $9631,x`
- `$969A  lda $d41b`
- `$957A  lda $fb80,y`
- `$95B4  lda $9410,x`
- `$976E  lda $b823`
- `$2DBD  lda $d41b`
- `$2D87  jsr $2e6a`
- `$3057  lda $b823`

## Reproduction

Run python3 evidence/check_objects.py. The cases include two different Spore slots with capacity on and off, all 18 transition rows, wrap and half-world ties, top and bottom choices, rows 13–15 for the Planter and independent Anti Matter guards.

## Open questions

Measure the steering decisions in VICE over several waves and trace the exact effect of a lightning strike.

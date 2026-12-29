# How storms and NMEYE choose transition patterns

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The wrapper skips when storm_eye_clock is at or ahead of play_clock. Storms and the NMEYE supply the shared clock to transition_clock ($B894). The transition handler returns immediately on odd ticks. The renderer uses transition_pattern_index ($B893) as the first of a pair of char patterns. Storms use (storm_eye_clock & 7) | 1. The NMEYE uses the same expression on a SID oscillator 3 sample. When the base is nonzero, even object_time selects the next char entry. Zero is the erase path.

The row 2 and row 4 normal clouds only change the top pair. Row 7 uses the two lower pairs for a cloud and three tail segments. During a strike the row 2 cloud leaves five segments available while row 4 leaves four. See sprite-assignment for the VIC display path.

## Instruction evidence

- `$2CDE  bcs $2ce9`
- `$2CFE  lda $b840`
- `$2D01  sta $b894`
- `$2D04  and #$07`
- `$2D06  ora #$01`
- `$2D08  sta $b893`
- `$2FB5  sta $b894`
- `$2FBB  and #$07`
- `$2FBD  ora #$01`
- `$2FBF  sta $b893`
- `$1DCE  lda $b894`
- `$1F02  lda $b893`
- `$1F32  ldx $49`
- `$1F3B  bne $1f3e`
- `$1F4C  lda $1ea3,x`
- `$2E11  lda $f600,y`
- `$2E6A  lda $f600,y`
- `$2E94  sta $b967`

## Reproduction

Run python3 evidence/check_frames.py. The storm-gate cases compare ticks 10–12 with 11. Pattern probes vary the clock and a fixed SID byte independently in opposite directions. At $1F32 distinct synthetic bytes in the nine entries at $1EA3 reveal the chosen index on odd and even counts. Stage tests use row 2, 4 or 7 at object index 49 and sentinel values in the six pointers and three enable masks. These are flat-memory CPU checks.

## Open questions

The tests do not model oscillator timing or the IRQ taking over during a transition.

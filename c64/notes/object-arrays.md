# Object motion uses parallel arrays spaced $80 bytes apart

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The vertical integrator at $2B5E uses Y as an object index. Each field has its own array. Add $7F to a base to find the player field.

| Base | Player | Observed function |
|---|---|---|
| $F600 | $F67F | Vertical position, coarse |
| $F680 | $F6FF | Vertical position, fraction |
| $F700 | $F77F | Speed magnitude |
| $F780 | $F7FF | Zero adds, nonzero subtracts |
| $FD80 | $FDFF | Speed adjustment |
| $FE00 | $FE7F | Target coarse position |

$A960 jumps to $2C0F, which compares current position with the target and adjusts speed and direction. $A939 jumps to $2B5E, which adds or subtracts speed from the fraction and propagates carry or borrow. Other code calls the same pair at $3269 and $326C. The $80 spacing supports 128 addressable slots per field. It does not establish the number of active entities.

## Instruction evidence

- `$A960  jmp $2c0f`
- `$2C0F  lda $fd80,y`
- `$2C17  cmp $fe00,y`
- `$2C2C  sbc $fd80,y`
- `$2C41  sta $f780,y`
- `$A939  jmp $2b5e`
- `$2B5F  lda $f700,y`
- `$2B64  lda $f780,y`
- `$2B69  lda $f680,y`
- `$2B6C  adc $f700,y`
- `$2B6F  sta $f680,y`
- `$2B79  sta $f600,y`
- `$2B8C  sbc $f700,y`
- `$2B9D  sta $f600,y`
- `$3269  jsr $a960`
- `$326C  jsr $a939`

## Reproduction

Use slot_candidates with index 7f and stride 128. Probe $2B5E to $2BA9 with Y=3, $F603=5, $F683=248, $F703=16 and $F783=0. The result is 6 and 8 at $F603 and $F683. Repeat with Y=127 and the addresses $F67F, $F6FF, $F77F and $F7FF. Only the selected pair changes in each test.

## Open questions

Trace callers of $2B5E and locate allocation, active flags, type fields and iteration bounds.

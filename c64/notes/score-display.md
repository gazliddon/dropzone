# Packed decimal score and seven displayed digits

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

$38E9 uses X bit 7 to choose a prepared increment. Otherwise A selects one of 12 little-endian two-byte BCD increments at $3968. $3905 enables decimal mode. Add from $B82C toward $B829, then switch decimal mode off. Carry from the low four digits calls $3980 before propagating into the upper pair.

The HUD emits only seven digits. $3933–$3948 splits the last three bytes into six nibbles and $394A uses the low nibble of the first byte. $3954 replaces leading zeroes with code $0A, keeping at least the units digit. $BB20 is the leftmost cell. Digit shapes occupy $B000–$B04F and are editable in gfx/score_digits.png. The Hall of Fame comparison uses all four score bytes, including the top nibble omitted here.

## Instruction evidence

- `$38E9  tya`
- `$38ED  bmi $3904`
- `$38F8  lda $3968,x`
- `$3905  sed`
- `$3909  adc $b8d4`
- `$391A  jsr $3980`
- `$392E  cld`
- `$3933  lda $b829,x`
- `$3938  sta $bb20,y`
- `$3943  sta $bb20,y`
- `$394F  sta $bb20`
- `$3954  lda $bb20,y`
- `$395B  sta $bb20,y`
- `$3980  lda $b829`
- `$8F6E  lda $b995,x`

## Reproduction

Run evidence/check_objects.py. Check 0, 99 plus 1, 1234000 plus 750 and the synthetic 12345678 case. The last displays 2345678.

## Open questions

Trace the award index for each object type and confirm the bonus rules at 10000 points.

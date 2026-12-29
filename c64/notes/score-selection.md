# X selects the score award and the HUD displays seven digits

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  
Supersedes `score-display`

$38EB copies X to A before testing the sign. X=$80–$FF uses the prepared increment. X=12–127 returns without scoring. Otherwise X selects one of 12 little-endian two-byte BCD increments at $3968. Indices 0 through 11 award 0, 750, 250, 0, 0, 50, 150, 500, 10, 100, 0 and 250. $3905 enables decimal mode. Add from $B82C toward $B829, then switch decimal mode off. Carry from the low four digits calls $3980 before propagating into the upper pair.

The HUD emits only seven digits. $3933–$3948 splits the last three bytes into six nibbles and $394A uses the low nibble of the first byte. $3954 replaces leading zeroes with code $0A, keeping at least the units digit. $BB20 is the leftmost cell. Digit shapes occupy $B000–$B04F and are editable in gfx/score_digits.png. The Hall of Fame comparison uses all four score bytes, including the top nibble omitted here.

## Instruction evidence

- `$38E9  tya`
- `$38EB  txa`
- `$38ED  bmi $3904`
- `$38EF  cmp #$0c`
- `$38F3  jmp $3963`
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

Run python3 evidence/check_objects.py. The tests set A and X to different indices, then exercise the prepared increment and seven-digit display including 12345678.

## Open questions

Confirm the bonus rules at 10000 points.

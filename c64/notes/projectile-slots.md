# Four candidate player projectile slots

Confidence **Likely**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The firing path checks a change of $B92A against $B802. It uses $B801 as a bit mask, chooses an index through $9A5F and calls $9AA4. That routine uses player Y minus 11 and offsets from the sprite X shadow. $9A88 starts a second pass at index 3. $9AFC moves one shot by five half-resolution X units per update, then disables it when outside its horizontal bounds. This looks like four shot slots in the sprite shadow arrays, distinct from the general motion arrays.

## Instruction evidence

- `$A9EA  jmp $9a6f`
- `$9A6F  lda $b92a`
- `$9A72  cmp $b802`
- `$9A7D  cmp #$0f`
- `$9A82  ldy $9a5f,x`
- `$9A85  jsr $9aa4`
- `$9A88  ldy #$03`
- `$9A92  jsr $9afc`
- `$9AA4  lda $b821`
- `$9AA8  sbc #$0b`
- `$9AB3  sta $b80f,y`
- `$9AD3  lda $b80b`
- `$9ADC  sta $b807,y`
- `$9B06  adc $b807,y`
- `$9B09  sta $b807,y`
- `$9B19  sta $b807,y`

## Reproduction

Inspect xrefs to $B801, $B803, $B807 and $B80F. Compare the indexed writes in $9AA4 with the descending loop at $9A88 and the sprite upload at $1394.

## Open questions

Verify input transitions, which shots are available in each state, and whether other entities reuse sprite slots 0 through 3.

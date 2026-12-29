# Shared four-char poses with different page bases

Confidence **High**  
Origin `$3000`  
SHA-256 `3b06a45794759fdabd4e8381775916d577dbb379216e83ea59191d7bc78db349`  

Atari object index Y selects parallel tables beginning at $2000. A pose uses four clockwise cells. Zero leaves the existing char untouched. Atari uses playfield page $08 plus the row where C64 uses $E0. The Atari drawing routine restores the index immediately after the fourth cell. The C64 path stamps two columns here.

## Instruction evidence

- `$5051  lda $2580,y`
- `$5087  ldy $c2`
- `$5179  lda $2400,y`
- `$519F  adc #$08`
- `$51AC  lda $2500,y`
- `$51BF  and #$c0`

## Reproduction

Run python3 evidence/check_tiles.py from the generated Atari project. The 80 isolated cases cover 16 poses, two sides of the wrap threshold, a moved or stationary column and all 16 transparency masks.

## Open questions

Trace the Atari display list and refresh path in live play.

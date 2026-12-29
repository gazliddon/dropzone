# Terrain, playfield, font and scanner memory

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Rows 0–14 at $4400 use the column stamp at $0300+X versus $B837. $11EB copies one character from each page $E000–$EE00. A stale active column is cleared. Row 15 reads from $EF00. Play normally selects the $4800 character set. $B8D2 can switch a central band to the $4000 bank character data, including font codes $50–$7F at $4280–$43FF. Heading drawing also addresses those glyphs at an offset of one byte.

Terrain occupies screen rows 16–19 at $4680, $46A8, $46D0 and $46F8. All receive the same 40 consecutive indices. At raster compares 178, 186, 194 and 202 the display selects $6000, $6800, $7000 and $7800 respectively. The map has 208 columns. In each bank characters 208–247 repeat 0–39 exactly and characters 248–255 are preserved separately. gfx/terrain.png contains 832 by 32 logical multicolour pixels. Each group of four pixels is one byte. The four bands together occupy 8192 bytes including the repeated and extra columns.

Live observations at $1478 with $B8B9 equal to $30 and $45 confirm both screen windows. The initialisation loop at $A35B clears six rows across eight columns $66–$6D. A second patch at $A0B6 writes in columns $55–$59. See evidence/display-memory.txt. The two captures differed from game.bin in 49 and 48 terrain bytes respectively.

The lower bank is selected at $1568. The scanner spans 28 visible columns beginning at $BB4E, $BB76 and $BB9E. Each column uses three consecutive character codes starting in the $B2–$FF range. The source contains 26 columns of 24 bytes each at $B590. The first 17 rows are cleared by $3629. $3652 uses ($F47F+4) divided by eight to select the coarse phase and the inverted low three bits for fine scroll.

## Instruction evidence

- `$119D  lda $b8b9`
- `$11A6  lda $0300,x`
- `$11EB  lda #$ff`
- `$125F  lda $ef00,x`
- `$12A9  lda $b8b9`
- `$12BA  sta $4680,y`
- `$13CF  sta $d018`
- `$1486  sta $d018`
- `$14CB  sta $d018`
- `$1548  sta $d018`
- `$1563  lda #$d2`
- `$2B21  cmp #$d0`
- `$A35B  sta $6335,y`
- `$A0B9  sta $6aad,y`
- `$3629  lda #$b5`
- `$3652  lda $f47f`
- `$367B  lda $36b6,y`
- `$367E  sta $bb4e,x`
- `$3683  sta $bb76,x`
- `$3688  sta $bb9e,x`

## Reproduction

Run evidence/check_objects.py and compare evidence/terrain.log with evidence/display-memory.txt. In VICE break at $1478 during play, read the four rows of screen RAM, move right and repeat. For a seam test change the top-left logical pixel of terrain.png in a disposable copy. The edited PRG should change at $6000 and $6680 relative to the corrected direct build.

## Open questions

Identify the last eight characters in each band and the semantic meaning of both terrain patches. Map every scanner blip to its object slot.

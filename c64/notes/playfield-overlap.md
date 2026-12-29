# How overlapping Planters share character cells

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The normal playfield uses multicolour character mode. The Planter renderer writes character codes into the world map. Zero in the pose map leaves the cell alone. A nonzero code replaces the whole cell, including the previous object's pixels. The visible column copy transfers the resulting codes to screen RAM at $4400. Playfield colour RAM is filled separately at $0F7F. The ordinary erase path writes zero at the old nonempty cells without checking ownership or restoring a previous image.

In a constructed overlap, flight phase 1 wrote $2D and $2E at $E47D and $E47E. Phase 0 of a second Planter produced $2C and $2E there. The column copy placed $2C at $44A5. Colour $D8A5 stayed $0B and the first byte of character $2C at $4960 stayed $14. Erasing the first pose cleared both cells.

## Instruction evidence

- `$0F7F  sta $d800,y`
- `$11EB  lda #$ff`
- `$11F0  lda $e000,x`
- `$11F3  sta $4400,y`
- `$2A78  lda $f980,y`
- `$2A86  lda ($4a),y`
- `$2A8A  sta ($4e,x)`
- `$2A93  sta ($4e,x)`
- `$2AD0  tay`
- `$2B05  rts`

## Reproduction

Run python3 evidence/check_objects.py and inspect the four probes immediately before the final convergence test. The isolated tests pass the two world cells from one draw to the next and copy world column 125 into screen column 5. They also test the erase operation independently.

## Open questions

How often does draw order allow an overlap artefact to persist into a displayed frame?

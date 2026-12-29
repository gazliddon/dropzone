# Character maps for parent and child objects

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The renderer at $2A78 reads four IDs clockwise from top left, skipping zero. $4A points to the map and $4E to the playfield. $F900 holds a byte offset. Two fractional bits per axis give 16 times Y phase plus 4 times X phase. The linked vertical paths shift the aligned offset right twice.

Parent flight uses $A7F4 and linked deployment uses $A834. Child ground movement uses $A8C4, linked descent $A8D4 and detached descent $A8E4. The two strips share some IDs with the parent. The playfield sheet starts at $4800 and each ID selects eight bytes. VICE observed slot 2 using $A7F4 at offset zero. Only $E47D changed, to $2C. That draw and the scoring observation are separate samples.

## Instruction evidence

- `$21FA  lda #$a7`
- `$2211  jsr $2a60`
- `$2358  lda #$a8`
- `$2371  lda $f900,y`
- `$2379  jsr $2a78`
- `$2441  lda #$a8`
- `$2599  lda #$d4`
- `$25A4  lda #$e4`
- `$265E  lda $f900,y`
- `$2666  jsr $2a78`
- `$2673  lda #$a8`
- `$2723  jsr $2a78`
- `$2A78  lda $f980,y`
- `$2A86  lda ($4a),y`
- `$2A93  sta ($4e,x)`
- `$2AA3  sta ($4e,x)`
- `$2AAC  sta ($4e,x)`
- `$2BE2  lda $f480,y`
- `$2BF6  lsr a`

## Reproduction

Run python3 evidence/check_objects.py for all 64 map entries from $A7F4 to $A8F3. Compare evidence/enemies.log. Break at $2211 and inspect $4A/B, $F900+Y and the four destination cells.

## Open questions

Confirm both alternate maps at $A844 and $A884 visually and trace shared tiles across the linked pair.

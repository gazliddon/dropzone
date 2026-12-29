# Androids queue colour RAM writes for the frame IRQ

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Drawing character codes and setting Android colours are separate operations. When the Android behaviour routine returns carry set at $2548, the loop saves a row, world column and second-cell offset. At the end of the loop the frame handler can read the published count. $0CDF calls the colour routine after the playfield copy and collision checks. It restores the previous cells to colour 14 and paints the current cells colour 10. A second-cell offset of 0 repeats the same cell, 1 reaches right and 40 reaches the row below. This is a separate path from the shared Planter character renderer.

## Instruction evidence

- `$2548  bcc $2568`
- `$2570  lda $b880`
- `$0CDF  jsr $a9de`
- `$9D20  lda $b962`
- `$9D49  lda $b961`
- `$9D50  lda $b930,x`
- `$9D6F  lda #$0a`
- `$9D73  sta ($4a),y`
- `$9D78  sta ($4a),y`
- `$9D7B  sta $b958,x`

## Reproduction

The final three tests in evidence/check_objects.py start at $9D20 with one old pair at $D80C and one queued Android at world column 125, row 4, scroll column 120. Check $D8A5, $D8A6 and $D8CD at $9D87 for offsets 0, 1 and 40.

## Open questions

How does Android recolouring affect another character sharing one of those cells?

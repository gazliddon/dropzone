# Planter flight combines pre-shifting and animation

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The flight map at $A7F4 contains four horizontal phases by four vertical phases. The top two bits of object_x_fraction[index] select the column. Each step moves one multicolour pixel (two VIC dots). The top two bits of object_y_fraction[index] select the row in steps of two scanlines. The first four maps use $2C alone, then pairs $2D/$2E, $2F/$30 and $31/$32. A phase change also moves a transparent gap in scanlines 3 and 4 of the shape. After removing the shifts these rows read $A2, $8A, $2A and $A8 respectively. Preserve this detail if regenerating graphics from an editable master.

## Instruction evidence

- `$21FA  lda #$a7`
- `$2211  jsr $2a60`
- `$2BE2  lda $f480,y`
- `$2BF6  lsr a`
- `$2A78  lda $f980,y`
- `$2A86  lda ($4a),y`
- `$2A93  sta ($4e,x)`

## Reproduction

Run python3 gfx/enemies.py. The generator reconstructs all sixteen original poses from game.bin and checks every scanline. Open gfx/Enemies.html#planter and select Undo horizontal shifts to compare the four shapes.

## Open questions

Was the moving gap intended to depict a rotating feature?

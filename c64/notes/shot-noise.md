# SID noise modulates both projectile sprites

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The game sets voice 3 frequency to $FFFF and selects noise with gate set. $9A98 reads OSC3 and masks it with $55. $9A9D and $9AA0 store the result in the leftmost and rightmost four logical pixels respectively on row 19 (zero-based) of the two images. Multicolour codes 00 and 01 produce a potential flicker. The deployment path also samples OSC3 at $2234.

Screen $4400 and bank $4000 put sprite pointers at $47F8. $1365 enables multicolour on slots 0–4. $9AF6 selects pointer $52 or $53 for shots, giving $5480 or $54C0. Each sprite is 63 pixel bytes and a spare byte. See gfx/ and evidence/noise.log.

## Instruction evidence

- `$0E32  lda #$ff`
- `$0E34  sta $d40e`
- `$0E37  sta $d40f`
- `$0E5C  sta $d412`
- `$131C  sta $d018`
- `$1326  sta $dd00`
- `$1365  sta $d01c`
- `$9A98  lda $d41b`
- `$9A9B  and #$55`
- `$9A9D  sta $54b9`
- `$9AA0  sta $54fb`
- `$9AED  lda #$52`
- `$9AF4  lda #$53`
- `$9AF6  sta $47f8,y`
- `$2234  lda $d41b`

## Reproduction

In gameplay break at $9A9B and record A. Step three instructions to $9AA3 and compare $54B9 and $54FB with the recorded A AND $55. All six samples agreed. For example $7B gave $51.

## Open questions

Check display colours during the active raster band. The editing palette encodes pixel values.

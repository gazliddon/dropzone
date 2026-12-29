# Seven star bands and the SID oscillator

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

All four active states call $A9B7. The seven bands start at $4450 with an 80-cell stride. Glyphs $FC–$FF have one nonzero scanline each ($C0, $30, $08, $02). The dots, scrolling and noise updates identify the effect as a starfield.

Only $FC–$FF are erased. Erasure leaves carry set for ADC. Otherwise C is clear from CLC or the loop CPX. Add star_x[index], ((scroll_fine >> 1) XOR 3) and carry modulo 256. The upper six bits select an offset up to 63 cells from the band origin. The low two bits select the glyph. Only empty cells are written. Even blocked draws record the attempted offset.

Seeding accepts samples below 160 at indices 7 down to 1. Drawing uses 0 through 6. On ticks with low three bits equal to 5 the routine samples SID_OSC3 after drawing for indices 6 down to 0. It accepts the whole byte when bits 0 and 4 are set. WAVE_COMPLETE and GAME_OVER first clear bit 7 of position 0 and zero positions 1 and 2.

## Instruction evidence

- `$16A8  ldy #$07`
- `$16B1  sta $ff80,y`
- `$0CE2  jsr $a9b7`
- `$0D2B  jsr $a9b7`
- `$0D3A  jsr $a9b7`
- `$0D46  jsr $a9b7`
- `$A9B7  jmp $979b`
- `$979B  lda $b8b6`
- `$97A9  lda $ff80`
- `$97CD  clc`
- `$97D0  ldy $ff94,x`
- `$97D7  cmp #$fc`
- `$97E2  adc $41`
- `$97E9  lda ($4a),y`
- `$97F1  ora #$fc`
- `$97F6  sta $ff94,x`
- `$9805  cpx #$07`
- `$9809  lda $40`
- `$9817  lda $d41b`
- `$9822  sta $ff80,y`

## Reproduction

Run python3 evidence/check_frames.py. The isolated CPU cases use staged RAM and exclusive stops. CIA and SID inputs are fixed samples. No live interrupts are injected. For glyphs inspect the last 32 bytes of playfield_tiles.bin.

## Open questions

Was the different seeding range intentional? Check the first live value of star_x[0].

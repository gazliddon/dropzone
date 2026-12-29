# Cost of updating the scrolling playfield

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The routine at $119D takes 1,605 CPU cycles including RTS when all upper columns are skipped. Add 134 per copied column and 83 per cleared column. These increments replace a skip. All 40 copied costs 6,965 cycles. The base includes the unconditional row 15 copy. No caller JSR, IRQ or VIC delays are included.

The 240 PAL VICE samples in evidence/column-timing.csv end just before RTS. Subtract six cycles when comparing to the formula. The first call copied all 40 in 7,784 elapsed cycles. The second cleared all 40 in 5,529. The third skipped all 40 and took 1,599. Of the remaining calls after the first two, sample 112 had the largest elapsed time. It copied 14, cleared 6 and skipped 20. Its 3,973 CPU cycles plus 610 extra elapsed cycles took 23.3% of a PAL frame. This interval crossed the line 25 IRQ. The difference alone cannot separate interrupt work from VIC bus stalls.

Samples 136 and 137 crossed from column 207 to 0. The counts changed from three copies and one clear to three clears. The seam requires no separate branch in the column copy loop. The clock value is not a sequential frame number. It jumped to 255 at sample 109 and rolled over to 1.

## Instruction evidence

- `$119D  lda $b8b9`
- `$11A6  lda $0300,x`
- `$11B6  lda #$00`
- `$11EB  lda #$ff`
- `$124A  dex`
- `$1251  ldx $b8b9`
- `$125F  lda $ef00,x`
- `$127D  rts`
- `$1306  pha`

## Reproduction

Run python3 evidence/check_cycles.py to sweep all 861 copy and clear count combinations at seven camera positions with emu6502, then validate the capture. For the live sample restore entry.vsf on PAL x64sc and compare 46,816 RAM bytes. Resume for four seconds, press fire on port 2 for 12 frames and request right for 220 frames at sample 12. On each $119D read $B8B9, $B837, 40 stamps from $0300 plus the left column and 40 active flags from $0240. Compare raster line and cycle with $127D modulo 312 lines of 63 cycles. See gfx/Terrain.html#timing.

## Open questions

How much of the elapsed overhead comes from nested interrupts versus VIC stalls? What costs occur during a late-wave invasion?

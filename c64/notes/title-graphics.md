# Logo scanlines, sprite headings and the nine adversaries

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

[Legend viewer](../gfx/Title.html) · [Editable logo](../gfx/title_logo.png) · [Original screen](../evidence/awards.png)

### Logo data

The 1,280 bytes at $AB00–$AFFF form forty columns of 32 bytes. A multicolour byte holds four double-width pixels. Source address = $AB00 + 32 × column + scanline. The PNG stores 160 × 32 colour indices. The editing palette represents the four possible pixel values. The title uses changing VIC colours and expanded background sprites.

At $8393, X selects a source scanline and Y the destination. Twenty unrolled copies spaced 64 bytes apart fill alternating columns. Adding 32 to both indices fills the other columns. The intro samples source rows using an 8.8 step, initially $1100. Each update subtracts eight times its current integer part. When the integer part reaches zero the code switches phase and sets the step to $0101. The loop stops at source row 31. The full-size post-entry path also copies rows 0–30. Preserve the final byte of each column when editing.

The character map routine at $8328 writes codes 1–160 down four rows, one column at a time. The glyph data starts at $E808. The header builder independently packs glyphs three across a hardware sprite. It takes eight bytes starting one byte into the source glyph. During the adversaries band the IRQ assigns seven horizontally expanded sprites, pointers $80–$86.

### Enemy display

The slide starts at 160 and subtracts two on each bottom interrupt. Six 40-cell windows are copied during each of 80 steps. Name rows start at (160 minus remaining) divided by four. Picture rows start at remaining divided by four. Both offsets use integer division.

Every fourth tick animate_enemy_legend chooses one of four 18-byte frames. The complete cycle repeats after 16 ticks. Each frame has nine pairs in reading order. They go to columns 3, 16 and 29 in each of three rows. While moving, the picture rows start at $4518, $45B8 and $4658. Once settled, they start at $F280, $F320 and $F3C0. The points routine writes from the last entry back to the first. The [identification notes](enemy-identities.md) relate these positions to gameplay types.

The title bank reuses gameplay memory for glyphs. For example, $FD00 and $FE00 receive the two source pages at $B100 and $B200. Reading the gameplay names for these addresses during the title can be misleading.

## Instruction evidence

- `$81CB  lda $b908`
- `$81E4  lda $44c8,y`
- `$8204  lda $4518,y`
- `$8259  lda $b904`
- `$828B  ldx $b906`
- `$82A8  cmp #$1f`
- `$82BB  jsr $88f6`
- `$8328  lda $f67d`
- `$835A  sta ($41),y`
- `$8393  lda #$01`
- `$8411  adc #$20`
- `$844A  ldx #$f8`
- `$858B  sta $b96d`
- `$85A2  lda #$00`
- `$8759  tya`
- `$8805  lda $b908`
- `$88F6  lda $40`
- `$890C  lda $b908`
- `$8924  ldx #$05`
- `$8945  lda #$f3`

## Reproduction

Run python3 evidence/check_title.py for the full slide, animation and scanline checks. Use inspect_record with record legend and a decimal index 0 through 8. Rebuild.command converts gfx/title_logo.png to title_logo.bin and verifies the original bytes. Use the --edited option for intentional changes.

## Open questions

Which VIC colour combinations are visible on each logo scanline as the expanded sprites pass behind the character layer?

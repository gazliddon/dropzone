# How Dropzone scrolls across the 208-column seam

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

At $10BE the game saves camera_column, camera_fraction and next_scroll_fine in scroll_column, scroll_fraction and scroll_fine before changing speed. The X integrator uses player index $7F. Its new position sets the next visibility bounds. The displayed player world column uses (scroll_column + 19) modulo 208.

### Crossing the seam

With the left edge at 200, the inclusive 40-column range is 200 through 239. For a range crossing 207 the visibility check adds 208 to world columns below 40. Object column 5 therefore compares as 213 and is visible. Column 32 compares as 240 and is outside. The first crossing starts at 169. Terrain uses the same consecutive character codes on each of four rows. Every bank in the original RAM image repeats columns 0–39 at 208–247. Even at start 207 the last code is only 246.

### Which screen cells change

$119D scans 40 columns right to left. If world_column_stamp[worldX] is at least play_clock, the blitter copies rows 0–14 from the world pages to the screen column and marks it active. If the stamp is stale, a previously active screen column is cleared once. An inactive one is skipped. Row 15 always copies separately in four groups of ten. Terrain rows 16–19 refresh only on a coarse column change.

Object draws normally stamp both columns with min(play_clock + 2, 255). At tick 1 the stamp repair loop visits 44 bytes starting two columns before scroll_column. It converts $FF to 2 and other values to zero. The loop beginning at $2834 explicitly saves and restores both stamps around a draw.

### Fine scrolling

The inverted top three fraction bits give 7 down to 0. The PAL playfield interrupt at line 25 masks off bit zero for steps of two dots. Line 178 restores all three bits for the terrain. Lines 178, 186, 194 and 202 select character data at $6000, $6800, $7000 and $7800. See [raster observations](raster-schedule.md) and [terrain inspector](../gfx/Terrain.html#fine). The preview uses the original image before runtime edits.

## Instruction evidence

- `$10BE  lda $f47f`
- `$10CA  lda $b88b`
- `$115C  ldy #$7f`
- `$1161  lda $f4ff`
- `$1170  lda $f47f`
- `$119D  lda $b8b9`
- `$11A6  lda $0300,x`
- `$11EB  lda #$ff`
- `$125F  lda $ef00,x`
- `$127E  lda $b837`
- `$1296  lda $02fe,y`
- `$12A9  lda $b8b9`
- `$1310  lda $b91a`
- `$147C  lda $b91a`
- `$16E1  lda $b8b9`
- `$2B48  lda $f400,y`
- `$2AB2  sta $0300,x`
- `$2834  ldx $4e`

## Reproduction

Run python3 evidence/check_objects.py. The final 515 flat RAM probes cover movement in both directions, all 208 camera columns, visibility samples, both $D016 writes at all eight phases, terrain rows and stamp repair. The test also compares 320 repeated bytes per terrain bank. PAL raster timing and two earlier screen samples are in evidence/raster.log and evidence/display-memory.txt. The crossing tests are controlled CPU inputs.

## Open questions

What is the maximum time spent copying columns during a busy frame?

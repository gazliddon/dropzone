# How the scanner erases and redraws an object mark

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

[CPU checks](../evidence/check_scanner.py) · [Probe results](../evidence/scanner-probes.json) · [VIC banks](display-banks.md)

The scanner draws into character data. The screen scroll routine selects which characters are visible. The redraw routine works in world coordinates and saves enough information to erase the previous position after the object has moved.

### Per-index state

| Table | Base | Use |
|---|---|---|
| object_scanner_ptr_lo | $FC00 | Low byte of the last scanner glyph address |
| object_scanner_ptr_hi | $FC80 | High byte |
| object_scanner_erase_mask | $FD00 | AND mask that clears the two bits of the previous pixel |
| object_x_adjust | $FE80 | Horizontal speed adjustment at $2C5C, independent of the scanner |

Use the actor record with the object index. The scanner loop at $34CA visits seven type IDs in scanner_object_types. The type order index selects the height and style rules. It tests bit 6 of object_flags before redrawing a mark. Type mode zero uses the default style. A positive mode samples SID oscillator 3 and a negative mode looks up the low two flag bits.

### From world column to glyph

redraw_scanner_mark receives X = object index and saves it in scanner_object_index. It clears the old pixel by ANDing the previous mask into the saved address and, for a two-row style, into the next byte as well. This also explains the special erasure at $1B21. That hit path clears both whole bytes instead.

For world column c in 0–207, scanner column = floor(c / 8). The address table at $3435 contains 26 distinct bases from $B590 at 24-byte intervals and one trailing duplicate of the last base. A mark uses base + object_y[index]. The two-bit pixel index is floor(c / 2) modulo 4. Consecutive masks are $3F, $CF, $F3 and $FC. The pattern index is four times the style plus the pixel index. The new address and mask persist in the three scanner tables.

### Memory reuse

During the title font copy the stores at $8494 and $849A use the same addresses for character data. The listing uses title_charset there. The actor table interpretation applies during gameplay. The alias is chosen by instruction location, so a shared instruction still needs a neutral label.

### Horizontal speed

adjust_horizontal_speed reads object_x_adjust[index]. Zero bypasses the update. Braking past zero reverses direction and stores the magnitude. The ordinary speed path applies horizontal_speed_limit. The test varies target relation, direction, speed and adjustment. The exercise uses low magnitudes and does not establish overflow behaviour at high speeds.

## Instruction evidence

- `$34CA  lda #$00`
- `$34D2  ldy $34ad,x`
- `$34E2  sta $43`
- `$34F3  lda #$40`
- `$3513  jsr $3526`
- `$3526  stx $53`
- `$352D  lda $fc00,x`
- `$3537  lda $fd00,x`
- `$354C  lda $f400,x`
- `$355C  lda $3435,x`
- `$3564  sta $fc00,y`
- `$3573  lda $3473,x`
- `$3581  and $346b,x`
- `$35A5  sta $fd00,x`
- `$1B21  lda $fc00,y`
- `$8494  sta $fc00,y`
- `$849A  sta $fd00,y`
- `$2C5C  lda $fe80,y`
- `$2C79  sbc $fe80,y`
- `$2C9B  cmp $b8e5`

## Reproduction

Run python3 evidence/check_scanner.py. The isolated NMOS probes stage a previous mark at the opposite end of the scanner, then check removal, neighbouring bits, new address, pixel bytes, erase mask and X preservation. All 208 columns are tested with both heights, plus 72 horizontal motion cases. These are flat-memory checks without raster timing or live SID sampling.

## Open questions

When two marks share a pixel, which type order and movement paths make one disappear temporarily?

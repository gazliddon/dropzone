# From a VIC-II contact to an object index

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The saved sprite/background collision bits flag which sprites need checking. The software identifies the target separately. At $1906 the game checks player shots from index 3 down to 0, then sprite targets, then player contacts. It clears both saved latches. See [storm contacts](storm-contacts.md) for hardware sprite priority.

### Shot to world cell

For ordinary playfield coordinates the row page is $E0 plus floor((sprite_y[index] - 31) / 8). Start with sprite_x_half[index] minus 5 for a right-moving shot or 9 for a left-moving shot. Add the integer part of this quantity divided by four to scroll_column. Add one more column if its remainder times 64 plus scroll_fraction reaches 256. The 6502 uses byte arithmetic. Starting there, test at most three cells on that row, stepping left for a right-moving shot or right for a left-moving shot. The first nonzero code stops the scan, even when its rule is zero. In the character hit path a successful hit removes the shot only at sprite Y of 152 or greater.

### Character to origin

The 256-entry tile_hit_rules table begins at $A6C0. Its low nibble gives the object type. $40 moves the hit column one left and $20 moves the row page up. A Trailer uses a separate search left, right, up and down for a neighbouring rule with $80 set. Enemy bullet codes are ignored for player shots.

A controlled VICE hit at $E466 read tile $30. Rule $46 identified type 6 and moved the origin to $E465. Index 6 had that saved draw address and flags $C0. Another pair of shots at $E449 scored 150 for Planter 4, then 550 for freefall Android 21. The second screen sample still showed $2C while the world map supplied $69. A screen snapshot alone cannot identify the winner.

### Overlap and partial cover

The loop searches the type range in ascending index order. Both active and drawn bits must be set. It compares object_draw_column[index] and object_draw_row_page[index], independent of the current motion coordinates. If the first matching index or its object_link entry equals saved_object_index from the frame scratch save, the entire search fails. It does not continue to a second matching index. Otherwise begin_object_hit receives the first matching index in Y. Carry set reports success.

All four exposed quarters of the $35–$38 Planter pose independently scored 150 with the other three cells covered. This result assumes the shot samples the remaining cell first. A nonzero cover tile encountered earlier can block the search. See [character overlap](playfield-overlap.md).

### Player and terrain

Without cloak or bomb protection a player background latch triggers a three-column by two-row search beginning at scroll_column + 18 and player_target_row. At row 15 the second row is 14. The player scan reads the world pages rather than the terrain screen rows. A terrain code on its own cannot kill the player through this path. Bullet rules request life loss directly, human rules use the pickup path and other damaging characters require a matched object. Ordinary volcano particles have zero rules. Anti Matter particles use the bullet range.

[Collision inspector](../gfx/Collisions.html) · [controlled VICE trace](../evidence/shot-placement.log) · [input-only shot trace with cloak](../evidence/shot-input.log)

## Instruction evidence

- `$1906  ldy #$03`
- `$1913  jsr $19d8`
- `$1916  bcc $1922`
- `$191B  cmp #$98`
- `$192A  jsr $1939`
- `$19D8  lda $b80f,y`
- `$19F7  sta $41`
- `$1A24  lda ($58),y`
- `$1A3B  ldx #$00`
- `$1A47  sta $b8b7`
- `$1A68  lda $b8d1`
- `$1A7F  ldy $b8d0`
- `$1A91  lda $f980,y`
- `$1AA8  cpy $b8da`
- `$1AB7  jsr $1b06`
- `$1ACB  dec $58`
- `$1AF4  ldy #$00`
- `$1D39  lda #$00`
- `$1D54  ldy $45`
- `$1D68  lda #$ee`

## Reproduction

Run python3 evidence/check_objects.py and python3 gfx/collisions.py. The final 165 probes exercise the resolver and player contacts in flat RAM, including simulated saved latches. For the controlled PAL VICE run restore entry.vsf and compare RAM. Start wave 1 with a cloak event at $37EE, then move right. At $1306 choose a visible Planter character at screen column x and row y. Enable shot 0 alone, direction 0, pointer $52, X half = 4*x + 3 + (($B91A & 6) / 2), Y = 8*y + 35. Trace $19D8, $1A47, $1AB7 and $1916. Leave collision latches, enemy data and screen characters untouched. Pass numbers count visits to $1306. The final capture stops at target selection.

## Open questions

How often do the scratch-index exclusion and the screen-to-world timing difference change the result in ordinary gameplay?

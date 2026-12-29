# Dropzone assembly review

[Assembly-time repeats in the title logo, storm tail and playfield](Repeats.md)

[Full generated listing](game.gazm) · [Source metadata](project.toml) · [Coverage report](evidence/source-quality.json)

These excerpts come directly from the listings before and after the naming pass. The rebuilt RAM image and original loaded PRG match byte for byte.

[Player sprite edge and scanner marker](notes/scanner-player-marker.md) · [Assembly](src/player.gazm#L190)

## Shared RAM in the current listing

[Object tables](game.gazm#L373) · [Tile renderer](game.gazm#L4962) · [Scanner research](notes/scanner-marks.md)

The two bytes at $4A/$4B are reserved once as [temp_ptr_1](src/memory.gazm#L330). The frame IRQ saves and restores this pair. In [the player renderer](src/player.gazm#L163), player_spr_edge_ptr is the CPU address of a sprite edge. The VIC-II sprite pointer in player_sprite_ptr is a separate one-byte value. The wave bonus display uses bonus_cell_ptr for its screen writes. Unreviewed uses keep the neutral name.

MCP reports the actual address and the alias selected by the instruction location. In the tile renderer the pointer selects the cells for one pose. In the scanner it points at a glyph. In the page clearer it points at the page being erased.

```asm
draw_object_tiles:
    ; Read four character IDs clockwise from top left via pose_ptr. Zero preserves the existing playfield cell.
    lda object_flags,y
    ora #$80
    sta object_flags,y
    lda object_tile_offset,y
    tay
    ldx #$00
    lda (pose_ptr),y
    beq !top_right
    sta (new_tile_ptr,x)
```

```asm
redraw_scanner_mark:
    stx scanner_object_index
    lda object_y,x
    sta scanner_mark_row
    lda object_scanner_ptr_lo,x
    sta scanner_mark_ptr
    lda object_scanner_ptr_hi,x
    sta scanner_mark_ptr + 1
    lda object_scanner_erase_mask,x
    ldy #$00
    and (scanner_mark_ptr),y
    sta (scanner_mark_ptr),y
```

The world buffer uses one 256-byte page per row. The visible screen uses 40 bytes per row. This copy takes the last playfield row in four groups of ten, using X for the world column and Y for the destination column.

```asm
!copy_bottom_cells:
    repeat 4, group {
        lda world_tiles + 15 * WORLD_ROW_STRIDE + group * 10,x
        sta play_screen + 15 * SCREEN_WIDTH + group * 10,y
    }
    inx
    iny
    cpy #$0a
    bcc !copy_bottom_cells
    rts
```

The initialized bytes at $4400 remain in the assembled image. The world buffer at $E000, title screen at $F000 and parallel object tables at $F400 occupy runtime RAM. The title reuses the Planter climb table and gameplay object memory.

## Waiting for a tick

The wait routine has 18 direct call sites. The input convention means a caller passing zero still waits for the counter to change.

**Before**

```asm
wait_frame_ticks:
    lda frame_tick
.loop_0fbb:
    cmp frame_tick
    beq .loop_0fbb
    dex
    bpl wait_frame_ticks
    rts
```

**After**

```asm
; ------------------------------------------------------------
; wait_frame_ticks
;
; Delay the foreground without blocking display updates.
;
; In       X = ticks minus one (0 to 127)
; Out      X = $FF, Y preserved
; Alters   A, X, N, Z, C
; Reads    frame_tick
; Requires A running interrupt must advance frame_tick
; ------------------------------------------------------------
wait_frame_ticks:
    lda frame_tick
!wait_for_tick:
    cmp frame_tick
    beq !wait_for_tick
    dex
    bpl wait_frame_ticks
    rts
```

## Jump table and nested loops

The jump at $A9C0 now inherits its name from the page clearer at $168A. The inner loop visits each byte. The outer loop advances the high byte of the pointer.

```asm
sub_a9c0:
    jmp sub_168a
```


```asm
clear_memory_pages_stub:
    jmp clear_memory_pages
```


```asm
; ------------------------------------------------------------
; clear_memory_pages
;
; Zero consecutive pages, leaving the end page untouched.
;
; In       X = first page, Y = exclusive end page
; Out      X preserved. If Y <= X no page is cleared
; Alters   A, Y, N, Z, C
; Writes   clear_end_page, clear_page_ptr and each selected 256-byte page
; Requires Destination must exclude live code, stack and scratch
; ------------------------------------------------------------
clear_memory_pages:
    stx clear_page_ptr + 1
    cpy clear_page_ptr + 1
    bcc !done
    beq !done
    sty clear_end_page
!clear_page:
    lda #$00
    sta clear_page_ptr
    ldy #$00
!clear_byte:
    sta (clear_page_ptr),y
    iny
    bne !clear_byte
    inc clear_page_ptr + 1
    lda clear_page_ptr + 1
    cmp clear_end_page
    bne !clear_page
!done:
    rts
```

## Moving an object

Both directions end in the same visibility test. The carry returned to the caller reports visibility. The vertical movement routine uses carry for a different purpose.

```asm
; ------------------------------------------------------------
; integrate_object_x
;
; Move horizontally in the wrapping world and test visibility.
;
; In       Y = object index
; Out      C set inside the viewport. X and Y preserved
; Alters   A, arithmetic flags
; Reads    object_x_speed, object_x_direction, viewport bounds
; Writes   object_x, object_x_fraction, visible_test_column
; Requires Binary arithmetic (D clear)
; ------------------------------------------------------------
integrate_object_x:
    lda object_x_speed,y
    beq check_visible_column
    lda object_x_direction,y
    bne !move_left
    clc
    lda object_x_fraction,y
    adc object_x_speed,y
    sta object_x_fraction,y
    bcc check_visible_column
    lda object_x,y
    adc #$00
    cmp #WORLD_COLUMNS
    bcc !store_column
    sbc #WORLD_COLUMNS
!store_column:
    sta object_x,y
    jmp check_visible_column
!move_left:
    sec
    lda object_x_fraction,y
    sbc object_x_speed,y
    sta object_x_fraction,y
    bcs check_visible_column
    lda object_x,y
    sbc #$00
    cmp #$fa
    bcc !store_left_column
    clc
    adc #WORLD_COLUMNS
!store_left_column:
    sta object_x,y

; ------------------------------------------------------------
; check_visible_column
;
; Test the wrapped column against both viewport edges.
;
; In       Y = object index
; Out      C set if visible. visible_test_column holds the adjusted column
; Alters   A, arithmetic flags
; Reads    object_x, world_wrap_offset, visible_column_start, visible_column_last
; Writes   visible_test_column
; Requires Binary arithmetic (D clear)
; ------------------------------------------------------------
check_visible_column:
    ; Add world_wrap_offset for columns below 40 before checking the inclusive viewport bounds.
    lda object_x,y
    cmp #$28
    bcs !test_bounds
    adc world_wrap_offset
!test_bounds:
    sta visible_test_column
    cmp visible_column_start
    bcc !done
    lda visible_column_last
    cmp visible_test_column
!done:
    rts
```


```asm
; ------------------------------------------------------------
; integrate_object_y
;
; Integrate vertical motion through the 16-row playfield.
;
; In       Y = object index
; Out      Y preserved. C set on a row wrap for valid input rows
; Alters   A, arithmetic flags
; Reads    object_y_speed, object_y_direction
; Writes   object_y, object_y_fraction
; Requires Binary arithmetic (D clear)
; ------------------------------------------------------------
integrate_object_y:
    clc
    lda object_y_speed,y
    beq finish_vertical_step
    lda object_y_direction,y
    bne !move_up
    lda object_y_fraction,y
    adc object_y_speed,y
    sta object_y_fraction,y
    bcc finish_vertical_step
    lda object_y,y
    adc #$00
    sta object_y,y
    cmp #$10
    bcc finish_vertical_step
    lda #$00
    sta object_y,y
    jmp finish_vertical_step
!move_up:
    sec
    lda object_y_fraction,y
    sbc object_y_speed,y
    sta object_y_fraction,y
    bcc !decrement_row
    clc
    jmp finish_vertical_step
!decrement_row:
    lda object_y,y
    sbc #$00
    sta object_y,y
    cmp #$f0
    bcc finish_vertical_step
    lda #$0f
    sta object_y,y
finish_vertical_step:
    rts
```

## Drawing and erasing

The routines visit cells clockwise. They can both use !top_right, !bottom_right and !bottom_left because each has its own scope. In MCP use draw_object_tiles.top_right or erase_pose_tiles.top_right.

```asm
; ------------------------------------------------------------
; draw_object_tiles
;
; Draw nonzero pose cells clockwise and mark both columns for refresh.
;
; In       Y = object index, pose_ptr = pose table, new_tile_ptr = top left
; Out      Y restored from tile_object_index. Bit 7 of object_flags set
; Alters   A, X, Y, N, Z, new_tile_ptr
; Reads    object_tile_offset, column_stamp_value, row lookup
; Writes   World cells, object_flags and world_column_stamp
; Requires tile_object_index holds the index to resume
; ------------------------------------------------------------
draw_object_tiles:
    ; Read four character IDs clockwise from top left via pose_ptr. Zero preserves the existing playfield cell.
    lda object_flags,y
    ora #$80
    sta object_flags,y
    lda object_tile_offset,y
    tay
    ldx #$00
    lda (pose_ptr),y
    beq !top_right
    sta (new_tile_ptr,x)
!top_right:
    iny
    inc new_tile_ptr
    lda (pose_ptr),y
    beq !bottom_right
    sta (new_tile_ptr,x)
!bottom_right:
    iny
    ldx new_tile_ptr + 1
    lda table_1f22,x
    sta new_tile_ptr + 1
    ldx #$00
    lda (pose_ptr),y
    beq !bottom_left
    sta (new_tile_ptr,x)
!bottom_left:
    iny
    dec new_tile_ptr
    lda (pose_ptr),y
    beq !stamp_columns
    sta (new_tile_ptr,x)
!stamp_columns:
    ldx new_tile_ptr
    lda column_stamp_value
    sta world_column_stamp,x
    sta world_column_stamp + 1,x
    ldy tile_object_index
    rts
```


```asm
; ------------------------------------------------------------
; erase_pose_tiles
;
; Clear just the cells covered by the old pose.
;
; In       A = old pose offset, pose_ptr = pose table, old_tile_ptr = old top left
; Out      Y restored from tile_object_index
; Alters   A, X, Y, N, Z, old_tile_ptr
; Reads    Four pose bytes and row lookup
; Writes   Nonzero pose positions in the world buffer
; ------------------------------------------------------------
erase_pose_tiles:
    tay
    ldx #$00
    lda (pose_ptr),y
    beq !top_right
    lda #$00
    sta (old_tile_ptr,x)
!top_right:
    iny
    inc old_tile_ptr
    lda (pose_ptr),y
    beq !bottom_right
    lda #$00
    sta (old_tile_ptr,x)
!bottom_right:
    iny
    ldx old_tile_ptr + 1
    lda table_1f22,x
    sta old_tile_ptr + 1
    ldx #$00
    lda (pose_ptr),y
    beq !bottom_left
    lda #$00
    sta (old_tile_ptr,x)
!bottom_left:
    iny
    dec old_tile_ptr
    lda (pose_ptr),y
    beq !restore_index
    lda #$00
    sta (old_tile_ptr,x)
!restore_index:
    ldy tile_object_index
    rts
```

## Storm and NMEYE review

[Storm and NMEYE assembly](src/storms_and_eye.gazm) · [Clock, pattern pairs and sprite staging](notes/storm-eye-patterns.md)

Gazm infers zero page for named workspace and aliases defined before use. A forward reference to an inline byte can still need a width override during assembly.

## Coverage at this pass

292 of 667 local targets have descriptive names. The other 375 remain automatic. The listing has 47 reviewed routine headers, including 38 of the 216 direct call targets.

The isolated CPU checks covered 128 combinations of vertical position, direction, speed and fraction. The page-clear checks covered an empty range, reversed bounds, one page and two pages, with sentinel bytes on both sides.

## Screen coordinates and zero page

The colour RAM base is fixed at $D800. Each character row occupies 40 addresses. This loop counts Y from 200 down to 1, so the three stores reach columns 0 through 39 on rows 5–19. The subtraction compensates for the final index of 1.

```asm
cram equ $d800
SCREEN_WIDTH equ 40

fill_title_text_colour:
    ldy #5 * SCREEN_WIDTH
!fill_text_colours:
    sta cram + 5 * SCREEN_WIDTH - 1,y
    sta cram + 10 * SCREEN_WIDTH - 1,y
    sta cram + 15 * SCREEN_WIDTH - 1,y
    dey
    bne !fill_text_colours
    rts
```

The pointer at $4E occupies $4E and $4F. High-byte accesses use temp_ptr_3 + 1. The next anonymous byte at $50 belongs to the scratch area saved and restored by the interrupt. No distinct purpose has been established for that byte.

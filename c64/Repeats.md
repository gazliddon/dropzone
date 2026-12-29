# Unrolled code in Dropzone

Gazm expands each repeat at assembly time. The 17 blocks represent 179 instructions. Disassembly still exposes every instruction and its original address.

## Title logo

[copy_logo_scanline](game.gazm#L8385)

The store formerly on line 8080 belongs to the load at $8398. One character column occupies 32 bytes. Each pass selects one column of every pair, so successive copies are 64 bytes apart. Adding $20 to X and Y selects the other half of each pair.

```asm
copy_logo_scanline:
    ; X selects a source scanline and Y the destination. Two unrolled passes copy alternate columns of the 40-column logo.
    lda #$01
    sta temp_ptr_0
    clc
loc_8398:
    repeat 20, pair {
        lda title_logo + pair * 64,x
        sta logo_column_data + pair * 64,y
    }
    txa
    adc #$20
    tax
    tya
    adc #$20
    tay
    dec temp_ptr_0
    bne !done
    jmp loc_8398
!done:
    rts
```

## NMEYE gaze

[Copy the selected gaze](src/storms_and_eye.gazm#L593). Y selects one four-byte pattern in nmeye_gaze. The bytes at $5B70, $5B73, $5B76 and $5B79 are the first byte of consecutive rows 16 through 19 in nmeye_sprite. Each row occupies three bytes. The adjacent cap rows stay separate. The blink loop uses a runtime count.

```asm
    repeat 4, row {
        lda nmeye_gaze + row,y
        sta nmeye_sprite + (16 + row) * SPRITE_ROW_BYTES
    }
```

## Storm tail

[scroll_storm_tail](game.gazm#L5666)

The first group began on line 5413 at $2ED0. Each sprite row occupies three bytes. A step of 12 visits every fourth row. The middle block stores the incoming byte before loading the next one. The final store after that block consumes the last load. The seam transfers and SID reads remain explicit.

```asm
scroll_storm_tail:
    sty storm_saved_index
    lda frame_tick
    and #STORM_TAIL_PHASE_MASK
    tay
    ldx storm_phase_x,y
    lda storm_second_seam_y,y
    sta storm_second_offset
    lda storm_first_seam_y,y
    sta storm_first_offset
    tay
    ; X selects one of four phases. Move a byte down one row in each four-row group.
    repeat 5, group {
        lda storm_tail_top + group * 12,x
        sta storm_tail_top + SPRITE_ROW_BYTES + group * 12,x
    }
    ; Switch to the phase-specific Y offset at the boundary between sprites $5A and $5B.
    lda storm_tail_top + 20 * SPRITE_ROW_BYTES,y
    repeat 4, group {
        sta storm_tail_middle + group * 12,x
        lda storm_tail_middle + 3 * SPRITE_ROW_BYTES + group * 12,x
    }
    sta storm_tail_middle + 16 * SPRITE_ROW_BYTES,x
    ldy storm_second_offset
    lda storm_tail_middle + 19 * SPRITE_ROW_BYTES,y
    ldy storm_first_offset
    sta storm_tail_middle + 20 * SPRITE_ROW_BYTES,y
    repeat 5, group {
        lda storm_tail_bottom + 2 * SPRITE_ROW_BYTES + group * 12,x
        sta storm_tail_bottom + 3 * SPRITE_ROW_BYTES + group * 12,x
    }
    sta storm_tail_bottom + 20 * SPRITE_ROW_BYTES
    ldy storm_first_offset
    lda #$00
    ; Clear the source positions in the same phase before injecting new noise.
    repeat 5, group {
        sta storm_tail_top + group * 12,x
    }
    sta storm_tail_top + 20 * SPRITE_ROW_BYTES,y
    ldy storm_second_offset
    repeat 4, group {
        sta storm_tail_middle + 3 * SPRITE_ROW_BYTES + group * 12,x
    }
    sta storm_tail_middle + 19 * SPRITE_ROW_BYTES,y
    repeat 5, group {
        sta storm_tail_bottom + 2 * SPRITE_ROW_BYTES + group * 12,x
    }
    ldx SID_OSC3
    lda frame_tick
    and #STORM_TAIL_PHASE_MASK
    cmp #STORM_NOISE_PHASE
    bne !restore_storm_index
    txa
    pha
    pla
    and SID_OSC3
    sta storm_tail_top
!restore_storm_index:
    ldy storm_saved_index
    rts
```

## Playfield

[blit_playfield_columns](game.gazm#L1775)

Rows 0 through 14 use different source and destination strides. Row 15 copies four groups of ten cells. The CPU still performs the ten iterations over X and Y.

```asm
blit_playfield_columns:
    lda scroll_column
    clc
    adc #SCREEN_LAST_COLUMN
    tax
    ldy #SCREEN_LAST_COLUMN
    ; Compare world_column_stamp,X with play_clock. Skip a stale column if screen_column_active,Y is already zero.
loc_11a6:
    lda world_column_stamp,x
    cmp play_clock
    bcs !skip_11eb
    lda screen_column_active,y
    bne !skip_11b6
    jmp loc_124a
    ; Clear the screen flag and all 15 upper cells once. The next stale pass skips this column.
!skip_11b6:
    lda #$00
    sta screen_column_active,y
    repeat 15, row {
        sta play_screen + row * SCREEN_WIDTH,y
    }
    jmp loc_124a
    ; Mark the screen column active. Copy rows 0 to 14 from world column X to screen column Y.
!skip_11eb:
    lda #$ff
    sta screen_column_active,y
    repeat 15, row {
        lda world_tiles + row * WORLD_ROW_STRIDE,x
        sta play_screen + row * SCREEN_WIDTH,y
    }
loc_124a:
    dex
    dey
    bmi !skip_1251
    jmp loc_11a6
!skip_1251:
    ldx scroll_column
    lda play_clock
    ; The two left guard positions share $02FE and $02FF with the last two motion-scaling entries. X is the scroll column.
    sta stamp_window_left,x
    sta world_column_stamp + $029,x
    ldy #$00
    ; Always copy row 15 in four groups of ten. No stamp check here.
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

## Base animation

[update_base_animation](src/base.gazm#L224) splits each six-scanline frame across two terrain char sets. The two three-row repeats preserve all twelve loads and stores. The outer loop advances one source column and one destination char. [Frame probes](evidence/check_frames.py) verify both halves against the original frame bytes, including the end frames where no redraw occurs.

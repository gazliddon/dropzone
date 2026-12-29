# Player motion uses object slot $7F

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Start at `$0C9B`. The input reader runs through `$A9E7` to `$9B26`. It samples CIA1 port A into `$B929` (direction nibble) and `$B92A` (bit 4 shifted down). The update path calls `$10BE` for horizontal motion, `$A9EA` for the firing path, then `$16E1` for player motion and display.

The player uses index **127** for shared motion and sprite **4** for display. These are separate indices. Vertical input selects target and acceleration. Two shared helpers adjust velocity and integrate position. The result goes to `$B821` and sprite shadow `$B813`. The sprite update loop doubles the shadow X value and copies Y unchanged.

| Suggested name | Address | Interpretation |
|---|---|---|
| joy_direction_raw | $B929 | Active-low direction bits |
| joy_fire_raw | $B92A | Fire bit |
| player_y_cell | $F67F | Coarse Y |
| player_y_fraction | $F6FF | Fractional Y |
| player_screen_y | $B821 | Scaled Y with offset and upper clamp |
| sprite4_x_half | $B80B | Half-resolution sprite X |
| sprite4_y | $B813 | Sprite Y |

These names are proposals. See also `object-arrays` and `horizontal-scroll`.

## Instruction evidence

- `$0C9B  jsr $a9e7`
- `$A9E7  jmp $9b26`
- `$9B2B  lda $dc00`
- `$9B30  sta $b929`
- `$9B41  sta $b92a`
- `$0CCD  jsr $10be`
- `$0CD0  jsr $a9ea`
- `$0CD3  jsr $16e1`
- `$16FF  ldy #$7f`
- `$1701  lda $b929`
- `$1723  jsr $a960`
- `$1743  jsr $a939`
- `$1788  sta $b821`
- `$178B  sta $b813`
- `$17ED  sta $b80b`
- `$1394  lda $b807,y`
- `$139B  sta $d000,x`
- `$13A4  lda $b80f,y`
- `$13A7  sta $d001,x`

## Reproduction

Probe `$16E1` to `$17F0` with decimal values 7 at $F67F, 128 at $F6FF, 9 at $B8AD, 1 at $B8D9 and 1 at $B8B6. Compare $B929 values 15, 14 and 13. The corresponding target values at $FE7F are 15, 0 and 15. The speed at $F77F is 1, 12 and 12. Screen Y is 110, 109 and 110.

Separately probe $1394 to $13B5 with X=14, Y=7, $B80B=85 and $B813=110. The loop writes 170 and 110 to $D008 and $D009. These are flat-memory CPU probes with synthetic inputs.

## Open questions

Confirm slot ownership during death, respawn and cloak with a live gameplay trace. Check whether sprite 4 is reassigned in other states.

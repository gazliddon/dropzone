# What happens when the object tables fill up

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Player shots use four sprite bits in player_shot_mask. A change in either direction updates previous_fire_input before the full-mask check. A full mask drops the request. Otherwise shot_index_by_mask selects an unused sprite index. The launch routine also checks player height and fire input. The update still processes existing shots.

Enemy bullets (type 4) require the firing tick and SID threshold test. Zero capacity or a count equal to capacity skips firing. The scan uses bit 6 of object_flags[index] and stops before enemy_bullet_slot_end. Even with a stale low count a full table drops the shot. The caller continues without testing carry. A successful launch can return carry clear or set depending on the SID sample.

Bonus popups (type 7) display an award already scored. Zero capacity suppresses the display. The first zero object_flags entry wins. If all are occupied the code erases the entry with the smallest object_time[index], retaining the first index on equal values, then sets the new timer to 25.

Volcano particles (type 3) use a separate launch gate. Normal mode allows an attempt when volcano_active_count is less than or equal to capacity divided by four. Anti Matter requires a count strictly below capacity. The scan checks bit 6 over the full reserved range. A full range or distant vent skips launch and proceeds to movement. Zero capacity bypasses both. The normal movement loop shifts the absolute end index twice and visits the first entry before comparing. With wave 1 bounds 11 to 19 exclusive, the movement pass only visits index 11. The count therefore cannot be assumed to describe every reserved entry.

## Instruction evidence

- `$9A6F  lda $b92a`
- `$9A77  sta $b802`
- `$9A7D  cmp #$0f`
- `$9A82  ldy $9a5f,x`
- `$9AA4  lda $b821`
- `$335C  lda $40`
- `$3375  cmp $b86b`
- `$3382  lda #$40`
- `$3418  lda #$7d`
- `$3432  pla`
- `$290F  lda $b828`
- `$2938  lda $b856`
- `$2948  lda $f980,y`
- `$2958  iny`
- `$2963  jsr $a984`
- `$3198  lda $b852`
- `$31B0  lda $b852`
- `$31BD  ldy $b846`
- `$31E9  cmp #$28`
- `$3244  ldy $b846`

## Reproduction

Run python3 evidence/check_objects.py. The final 62 isolated CPU tests cover all 16 shot masks with three input pairs, enemy count and scan guards, popup replacement including tied timers, and volcano launches with controlled counts, flags and vent distances. Compare evidence/probes.log. The controlled cases are flat RAM tests, not live gameplay.

## Open questions

Do extra volcano indices launched outside the normal movement range become visible on entry to Anti Matter mode?

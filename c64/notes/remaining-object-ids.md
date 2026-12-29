# VICE verification of types 3, 4 and 7

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

All ten IDs assigned by the standard wave allocator now have gameplay roles. IDs 0 and 8 are skipped. In the first wave, the captured slot ranges in decimal were 11–18 for volcano particles, 19–20 for enemy bullets and 24–25 for bonus popups. The boundaries are values held in the three object type tables. See [observations](../evidence/object-ids.log).

### 3 · Volcano particles

A [joystick-only run](../evidence/joystick-only.png) caught slot 11 launching at world column $3A with Y=$0F.FF. The first launch was outside the visible range. Later draws from this slot wrote $2A, $26 and $22 to $EF3A. Three camera-controlled runs linked the terrain vents to the draw path at $328C. The selectors in $3190 choose [column 9](../evidence/volcano-09.png), [58](../evidence/volcano-3a.png), [143](../evidence/volcano-8f.png) and 143 again. Base vertical speeds are 12, 48, 24 and 56. Selector 3 was tested in the CPU harness. The shared renderer adds the fractional phase to $1C normally or $86 in Anti Matter mode. This latter base uses the same lethal tile rules as bullets. Outside Anti Matter mode $3251 halves the absolute slot end twice. For the captured bounds this produces 4, so the post-tested loop visits just slot 11.

### 4 · Enemy bullets

In a [controlled shot](../evidence/enemy-bullet.png) the firing Planter in slot 3 supplied X=41+237/256 and Y=2+2/256 to bullet slot 19. The player target was (31,15). Speed magnitudes were 21 and 27. The bullet moved left and down, changed tile phase and counted down from 125. $335C normally tests every sixteenth tick and compares a per-shooter threshold to SID noise. $33DB onward takes player motion into account and a late SID sample can override X speed. On life loss $99B8 repurposes the type 4 table entries for a particle burst.

### 7 · Temporary bonus display

Two controlled deliveries awarded [100](../evidence/bonus-100.png) and [500](../evidence/bonus-500.png) points. Both used temporary origin slot $7C and allocated slot 24 with counter 25. The displays at $EE54 were $C7/$73 and $72/$73 respectively. Each reached $29BF with counter zero. The 500 path is also called for the falling Android bonus. Scoring happens before allocation and still works with zero display capacity. These digits use runtime character writes. $2A22 is both the last scanline of the fourth leading digit and the byte at index zero of the offset table.

## Instruction evidence

- `$31ED  lda $3190,x`
- `$3211  adc $3194,x`
- `$3225  sta $fb00,y`
- `$3251  lsr a`
- `$328C  jsr $32c1`
- `$3308  sta ($4e,x)`
- `$334A  jsr $32c1`
- `$335C  lda $40`
- `$3395  lda $f600,y`
- `$3418  lda #$7d`
- `$99B8  ldy #$00`
- `$9F2F  jsr $a9c9`
- `$290F  lda $b828`
- `$292F  lda #$00`
- `$2938  lda $b856`
- `$2984  sta $f980,y`
- `$29BF  jsr $2abb`
- `$29D6  jsr $2a78`
- `$2A34  lda $29e3,x`
- `$2A53  lda $2a0f,x`

## Reproduction

Run python3 evidence/check_objects.py. In PAL VICE restore and compare before each trial. Start play and stop at $0CCD. For the joystick trial hold left for 60 frames. For the controlled vent trials at $10BE set $F47F to 0, 47 or 130, $F57F to 3 and $F4FF to 128. At $335C allow a shot by clearing the low nibble of $40 and setting $FB00+Y to 255. Watch $3395, $342D, $334A and $3308. For deliveries use camera 68, speed 3 and fraction 128. At $9ED8 set $B8F2 to 1 and $B821 to 168. Leave $B828 at 1 or set it to 5. Watch $2987, $29D6 and $29BF. All numbers without a dollar sign are decimal. Restore afterwards.

## Open questions

Measure the frequency of the shared $8F launch choices during normal play. Trace type 4 reuse during the life-loss sequence separately from ordinary bullets.

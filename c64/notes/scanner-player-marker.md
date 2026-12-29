# Player sprite edge and scanner player marker

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Two consecutive operations write different sprites. At $1830 the edge pointer selects a byte in the current player sprite. The offsets 33, 39 and 36 select rows 11, 13 and 12. X selects an even byte offset in the five pairs at $18DE. $18DF,X is the middle-row pattern in the same pair.

At $1842 the game chooses $40 or $20 from player_sprite_side, then uses X = 3 * floor((player_display_y - 50) / 8). It writes 0, tip, $60, tip, 0 down the middle byte of five rows starting at $BC04+X. The lower display copies $F0 from $3621 to $BBF8 for sprite 0. In VIC bank $8000 this selects $BC00. The lower IRQ sets $D01C to $C0 so sprite 0 is single colour. The masks draw a two-pixel centre with the upper and lower tips on the left or right.

## Instruction evidence

- `$1830  ldy #$21`
- `$1832  lda $18de,x`
- `$183D  lda $18df,x`
- `$1842  lda #$40`
- `$1849  lda #$20`
- `$185F  sta $bc04,x`
- `$1866  sta $bc07,x`
- `$186C  lda #$60`
- `$186E  sta $bc0a,x`
- `$35AE  lda $3621,y`
- `$35B1  sta $bbf8,y`
- `$15AB  sta $d01c`
- `$15B8  sta $d000,x`

## Reproduction

Run python3 evidence/check_frames.py. The 40 sprite-rows probes start at $1830 and stop before $1871. Seed X with 0, 2, 4, 6 or 8, side with 0 or 1, $4A/$4B with $5000 + twice the side, and display Y with 50, 57, 58 or 168. Check all eight output bytes against nonzero starting values. These are isolated CPU writes. The display interpretation follows the lower bank, sprite mode and pointer setup.

## Open questions

Compare both facings in a live scanner capture to check visible alignment and colour.

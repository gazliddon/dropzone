# Release fire is gated by projected Y

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The shot routine saves either input change before checking the four occupied bits. A full mask consumes the edge. On release the unsigned test (player_display_y - 11) mod 256 < 150 accepts display Y 11 through 160. Press bypasses the height rejection. The projection caps Y at 168. With horizontal input the direction selects pointer $52 for right and $53 for left.

## Instruction evidence

- `$9A6F  lda $b92a`
- `$9AA4  lda $b821`
- `$9AB3  sta $b80f,y`
- `$9AF6  sta $47f8,y`

## Reproduction

Run python3 evidence/check_feel.py. Probe $9A6F through the exclusive stop $9A88. Compare Y 160, 161 and 168 on release with room for a shot. Check previous_fire_input even with all four bits set.

## Open questions

Capture live release edges at the bottom of the playfield and check shot survival after movement.

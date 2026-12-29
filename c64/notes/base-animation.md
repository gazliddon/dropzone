# Base animation across the terrain char seam

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

At target row 6 or higher and columns 73 through 98 with humans outside, player_alternate can latch the animation. The latch holds until a condition fails. Every fourth tick the frame approaches 0 when latched or 6 otherwise. On a change, the routine copies six scanlines of five chars from $5980 into $6AAD and $72A8 with a stride of eight between chars.

## Instruction evidence

- `$A066  lda $b824`
- `$A075  sbc #$56`
- `$A08B  sta $b8f9`
- `$A09E  lda $a04f,y`
- `$A0B6  lda $5980,x`
- `$A0C8  lda $598f,x`

## Reproduction

Run python3 evidence/check_frames.py. The base cases check both bands separately for each transition, boundary and stable endpoint.

## Open questions

Check the visual effect in live gameplay before naming the animated feature more specifically.

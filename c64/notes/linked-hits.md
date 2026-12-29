# How the order of two hits changes the score

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

During linked deployment the Planter (parent, type 6) and Android (child, type 5) have state 1 and reciprocal links. A parent hit changes the child to state 2, clears both links to $7C and sets a vertical goal of $0F. Hit the child before landing clears that state and it earns 500 extra. The two base awards are 150 and 50. The reverse order resets the parent to state 0, so the pair is worth 200 instead of 700. A stale back-link prevents either handler changing the other slot. Parent state 3 independently adds 100. $B8EC suppresses the base award only.

The projectile path supplies the character ID to $1A47. The table at $A6C0 maps it to an object type ID in the low nibble. Bits $40 and $20 move the hit left and up to the origin. The search checks both high flag bits, position and exclusions. A hit retains the low state bits through dispatch.

VICE observed one type 6 hit scoring 150. Both shot orders are isolated CPU results with the survivor transferred to the test slot between calls. They do not establish the timing of a second shot in live play.

## Instruction evidence

- `$1A47  sta $b8b7`
- `$1A4B  lda $a6c0,y`
- `$1A55  sta $b8d0`
- `$1A6F  dec $58`
- `$1A7A  lda $1810,x`
- `$1AB7  jsr $1b06`
- `$1B4B  cpx #$06`
- `$1B55  cpx #$05`
- `$1B92  lda $b8ec`
- `$1B9A  jsr $a91e`
- `$1BB2  cmp $fa80,x`
- `$1BBE  sta $f980,x`
- `$1BD8  sta $fe00,x`
- `$1BEA  ldx #$09`
- `$1BFF  cmp $fa80,x`
- `$1C09  sta $f980,x`
- `$1C37  jsr $a98d`
- `$260E  and $f980,y`
- `$2933  ldx #$07`
- `$2935  jsr $a91e`

## Reproduction

Run python3 evidence/check_objects.py. Compare reciprocal and stale links, then test both values of $B8EC in each state. In VICE compare $B829–$B82C before and after the base award as in evidence/enemies.log.

## Open questions

Capture both hits before landing in VICE. Confirm character names against the onscreen legend.

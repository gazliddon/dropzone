# Player turn tables and runtime sprite patches

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Player display uses hardware sprite 4 in the gameplay raster band. The animation frame $B8AD indexes 18 entries. After a delay reload of 3, active-low horizontal input selects $1872 for left, $1884 for right or $1896 for idle. State 2 forces idle. $17CA calculates $40 + frame, adding $2E when $B8F2 is nonzero. The IRQ copies $B92F to $47FC. With bank $4000 these are two 18-record sets at $5000 and $5B80. The pickup and delivery paths at $1D92 and $9EFE suggest the alternate set represents carrying a passenger.

The game modifies the selected sprite at runtime. Side = $18BA[frame]. Add 2 × side to the frame address and write offsets 33, 36 and 39. The first and third use the same byte. Two bits from the tick and side select a pair at $18DE when enabled. Otherwise the final pair clears the edge. In the live run frame 9 used $5240 and alternated $04/$14/$04 with $14/$44/$14. Ten normal-frame samples matched the pointer uploaded to $47FC. See evidence/frames.log.

A second routine uses 32 pointers and eight seven-byte strips. It writes every third byte from $50C6 or $5248, changing rows 2 through 8 of normal frame 3 or 9. The addresses stay fixed even when the alternate set displays. See gfx/README.md.

## Instruction evidence

- `$1796  dec $b8d9`
- `$17B1  lda $1884,y`
- `$17BE  lda $1872,y`
- `$17C4  lda $1896,y`
- `$17CA  lda $b8ad`
- `$17D6  adc #$2e`
- `$17D8  sta $b92f`
- `$1376  sta $47fc`
- `$17DE  lda $18ba,y`
- `$181D  lda $18a8,y`
- `$1832  lda $18de,x`
- `$1835  sta ($4a),y`
- `$1839  sta ($4a),y`
- `$1840  sta ($4a),y`
- `$9C2F  lda $9c84,y`
- `$9C44  sta $50c0,x`
- `$9C58  sta $5240,x`
- `$1D92  sta $b8f2`
- `$9EFE  sta $b8f2`

## Reproduction

Run python3 evidence/check_objects.py. For live testing start a wave, hold right then left and break at $1842. Read $B8AD, $B8F2, $B92F, $004A–$004B and the three edge bytes. Continue to $1379 and compare $47FC. The alternate set and strip pointer map were tested with isolated probes.

## Open questions

Confirm the passenger interpretation visually during pickup. Establish the gameplay trigger for the seven-row patch.

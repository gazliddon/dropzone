# From world objects to eight VIC-II sprites

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

During ordinary play sprite indices 0 to 3 are player shots, 4 is the player, 5 and 6 are the Blunder Storm pair, and 7 is the NMEYE. Object indices are independent. The player uses $7F for motion and the NMEYE uses $7D. Planters and Androids instead write character IDs to the playfield. Enemy bullets and volcano particles also use character tiles.

The storm loop starts with $7C in $52. An active storm outside transition is tested against the visible column range. Each success stores Y at $2D47. The last qualifying index wins. A controlled pair at indices 49 and 50 selected index 50 with columns 51 and 60 in either order. When neither qualified the game hid the pair. This establishes the selection rule without assuming a natural overlap.

The winning storm supplies a shared X for both sprites. The initial raster pass reads sprite_x_half, sprite_y and sprite_colour using the hardware sprite index. It doubles X, rotates the carry bits into the mask for $D010 and copies Y and colour. Later interrupts reuse sprites 5 and 6 down the screen. For a row 2 strike the VICE pointer pairs were $54/$55, $56/$57 and $58/$59, six pieces of one storm. See [hardware sprite captures](hardware-sprites.md) and [tile rendering](enemy-tiles.md).

## Instruction evidence

- `$138B  ldx #$0e`
- `$1394  lda $b807,y`
- `$1398  rol $b914`
- `$139B  sta $d000,x`
- `$13A1  sta $d027,y`
- `$13A7  sta $d001,x`
- `$13B2  sta $d010`
- `$13DD  sta $47fd`
- `$13F8  sta $47fe`
- `$142F  sta $47fd`
- `$1466  sta $47fe`
- `$2B48  lda $f400,y`
- `$2D14  lda $f980,y`
- `$2D47  sty $52`
- `$2D49  inc $53`
- `$2DCC  lda $f600,y`
- `$2E11  lda $f600,y`
- `$30EE  lda #$0a`
- `$2A78  lda $f980,y`

## Reproduction

Run python3 evidence/check_objects.py. The final ten cases in evidence/probes.log test five visibility combinations at $2CF6 through $2E10 and five X high-bit masks at $138B through $13B5. These are isolated CPU probes. The three pointer pairs were observed separately in controlled VICE runs in evidence/hardware.log.

## Open questions

Can two storms enter the visible range simultaneously under normal play?

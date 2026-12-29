# Identifying the nine title-screen objects

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The original disk legend is in evidence/awards.png. In VICE the names occupy $F230, $F2D0 and $F370. The pairs of character IDs begin 80 bytes below each row at columns 3, 16 and 29. $88F6 rotates four 18-byte frames. The title copies $B100 and $B200 into $FD00 and $FE00, so the title characters at $F800+8*ID can be compared with playfield characters at $4800+8*ID. The award digits are separate from the gameplay score table.

| Legend | Shown | Type ID | Identification |
|---|---:|---:|---|
| Man | ? | 10 | $A8F4 starts with $6B. The human is the target passed to the Android. |
| Nemesite | 250 | 6 | Title $BB equals tile $96 in $A844. State 3 adds 100 to 150. |
| Spore | 750 | 1 | Title $BF/$C0 equals $01/$02 at the start of $A7C0. |
| Planter | 150 | 6 | Title $C5 equals $2C at the start of $A7F4. VICE saw that draw and a separate 150 award. |
| Blunder Storm | 250 | 11 | Paired sprite and lightning code at $2CF6. |
| Trailer | 250 | 2 | Title $CD equals $17 in the head table. Four are released by a Spore. |
| Android | ? | 5 | $A8C4 starts with $5D. The Planter deploys this actor and it pursues the Man. |
| NMEYE | 100 | 9 | Reserved slot $7D tracks the player and draws sprite $6D at $30EE. |
| Anti Matter | 150 | 6 | $A884 begins with $CA. Its first seven scanlines match the last seven of title $D1 after changing colour index 2 to 3. |

Man and Android deliberately share artwork. Both cycle through $B7–$BA in opposite phase order. $B8 matches both $5D and $6B. The reciprocal links, saved target and contact removal distinguish the actors. See vice-live-targeting and linked-hits. This resolves the earlier tentative identifications. The two sprite-based identifications use behaviour and score, with no byte-for-byte title match claimed.

## Instruction evidence

- `$815B  jsr $8945`
- `$8485  lda $4280,y`
- `$88F6  lda $40`
- `$8903  lda $88c5,y`
- `$8928  lda $887d,y`
- `$892E  sta ($4a),y`
- `$8945  lda #$f3`
- `$895B  lda $88db,x`
- `$2211  jsr $2a60`
- `$22E9  sta $fb80,x`
- `$2441  lda #$a8`
- `$2619  ldx $fb80,y`
- `$2673  lda #$a8`
- `$26DD  jsr $2870`
- `$27D4  lda #$a8`
- `$2CF6  lda $b85a`
- `$30EE  lda #$0a`
- `$3111  sta $b966`
- `$96B5  lda #$01`

## Reproduction

Break at $815E and $8169 on the original disk. Compare evidence/legend.log and evidence/awards.log. Run python3 evidence/check_objects.py for both screen destinations, four phases and glyph comparisons.

## Open questions

Capture each hardware sprite during play and compare its VIC pointer, shape and animation with the legend.

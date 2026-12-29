# Hall of Fame sorting and joystick initials

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The game holds nine records in seven parallel tables. Four bytes encode the score and three hold glyphs. Index 8 is the candidate. Indices 0–7 are displayed. Startup fills all nine with ADM and 10,000. A later game reset at $0858 preserves them. [Startup trace](../evidence/hall-startup.json) shows why pre-entry bytes alone give misleading scores.

At game over, index 8 must strictly beat index 7. The initial check compares all four score bytes. The initials editor starts at A followed by two blanks. Fire is active low. A held press cannot accept another cell until released. The selected glyph resets to $7C after each acceptance. Left decrements and right increments. From $7C the first left reaches blank $7B and the second reaches Z. The first right wraps to blank $60 and the second reaches A. A direction change acts immediately. An unchanged direction repeats every eight ticks.

The timeout counts twelve wraps of the frame tick, so the first partial period depends on the starting tick. On timeout or on the poll after three accepted cells, the editor copies the screen bytes to candidate index 8. The next title path sorts all nine in descending order, swapping only on a strict comparison. Equal scores keep their previous order. The swap advances both indices by nine seven times, keeping the initials attached. Only eight rows are rendered.

In [the staged replay](../evidence/hall-entry.json), 19,980 became 19,990 on death. The third press left the old ADM bytes in the candidate for one more poll. The next poll wrote AZA and the sort moved it into first place.

## Instruction evidence

- `$0831  lda #$61`
- `$084D  sta $b99e,y`
- `$0C0E  ldx #$07`
- `$0C2A  jsr $a9d2`
- `$0C2D  bcs $0c35`
- `$8E9F  jsr $8f4c`
- `$8F08  cpx #$08`
- `$8F4C  lda #$08`
- `$8F5C  bcs $8f61`
- `$8F6E  lda $b995,x`
- `$8F93  lda #$07`
- `$8FA7  adc #$09`
- `$9019  lda #$61`
- `$9034  lda #$0c`
- `$932B  lda $40`
- `$9352  lda $b802`
- `$937C  lda $b802`
- `$93B1  dec $b913`
- `$93C0  inc $b913`
- `$93DB  lda $f293`

## Reproduction

Replay hall-entry. It sets the score, forces a pending life loss and supplies decoded joystick values at $932B. Compare third-fire, commit and sorted. Use inspect_record with record hall, index 0 and live true while viewing the rankings. CPU probes cover all nine insertion positions, ties, repeat timing, character boundaries and timeout.

## Open questions

What happens to unfinished initials if a direction and fire change during the final timeout tick?

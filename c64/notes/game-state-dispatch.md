# Six game states and the Hall of Fame cutoff

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The loop at $0874 reloads $B8B6 before each comparison. A handler that advances to a later state can cause another handler to run in the same pass. An earlier state waits for the next pass. $08BF gates the next pass on $B909.

| State | Handler | Behaviour |
|---|---|---|
| 0 START | $08C7 | Title sequence and game setup, then play |
| 1 PLAY | $092B | Life loss takes priority. Otherwise five counters gate wave completion |
| 2 WAVE_COMPLETE | $09D6 | Wave and bonus messages, then play |
| 3 LIFE_LOST | $0B33 | Consume a spare and resume or proceed to game over |
| 4 GAME_OVER | $0C0B | Check qualification, show game over on failure |
| 5 HALL_ENTRY | $A9CC → $8FB4 | Qualification and entry, then reset at $0858 |

$0C0E sets X=7 and Y=8. Four bytes at $B829–$B82C are copied to index 8 in parallel arrays with bases $B995, $B99E, $B9A7 and $B9B0. $8F6E compares the existing eighth score against the candidate in order. Carry set includes ties and bypasses state 5. Only a strictly higher candidate qualifies. The probes verify comparison order without assuming the score encoding.

## Instruction evidence

- `$0874  lda $b8b6`
- `$0885  jsr $092b`
- `$088F  jsr $09d6`
- `$0899  jsr $0b33`
- `$08A3  jsr $0c0b`
- `$08AD  jsr $a9cc`
- `$08B0  jmp $0858`
- `$08BF  lda $b909`
- `$09AD  lda $b8d8`
- `$09BA  lda $b874`
- `$0BE7  lda $b8b4`
- `$0BF4  dec $b8b4`
- `$0C0E  ldx #$07`
- `$0C12  lda $b829`
- `$0C2A  jsr $a9d2`
- `$0C2D  bcs $0c35`
- `$0C31  sta $b8b6`
- `$8F6E  lda $b995,x`
- `$8F92  rts`
- `$8FD9  jsr $a966`

## Reproduction

Run python3 evidence/check_objects.py. Start at $0874 with $B8B6 set to 0 through 5, then test the out-of-range guard. From $0C0E compare a synthetic score with index 7, varying each of its four bytes below, equal and above. Check $0C34 for qualification or $0C35 for failure.

## Open questions

Trace insertion and initials entry. Confirm how the four score bytes map to displayed digits.

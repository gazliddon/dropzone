# A shot can save the player from a storm but not an NMEYE in the same collision pass

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

A single eligible Blunder Storm and an NMEYE behave differently when a shot and the unprotected player both register contact. In both cases process_collisions handles shots before player contact and retains the original sprite latch for both checks.

For one storm at index 49 on row 2, a shot with sprite Y 54 and latch $31 removes the storm. The player scan at $1D1D requires both high bits of object_flags[index]. It now sees $20 and finds no qualifying storm. Life loss stays clear. Another eligible storm could change this result.

The NMEYE bit takes priority over either storm bit. A shot checks bit 7 of object_flags[125] at $1951. An accepted shot clears skip_base_award and the normal hit path removes the eye for 100 points. The player path at $1D00 reads nmeye_first_slot without checking bit 7. It calls begin_object_hit again. The second call sees bit 6 clear at $1B09 and returns without a second award. The jump at $1D0D still requests life loss. In flat RAM even an inactive eye with a stale latch bit prevents the storm fallback.

### Where the suppressed award comes from

The linked Android landing sets skip_base_award to 1 at $25E5. In both controlled VICE runs the next collision pass inherited 1. The frame handler saves it at saved_skip_base_award ($B991) without resetting the live byte. The shot can change the live byte for this pass. The restore at $0DFC–$0DFF puts the interrupted value back.

| Saved sprite bits injected at $1906 | Eye flags after shot pass | Points | Life loss pending | Award suppression restored |
|---|---|---|---|---|
| $F0, player and enemy bits | $C0 | 0 | 1 | 1 |
| $F1, also shot 0 | $20 | 100 | 1 | 1 |

The saved bits were injected at the consumer. These observations establish the software response, not physical contact between particular sprites. The runs used separate starts. The Planter drawn bit differed at alignment, then captured bytes matched from deployment through the pre-contact check. The CPU sweep independently controls the inputs.

[With shot](../evidence/contact-order.json) · [Without shot](../evidence/contact-no-shot.json) · [CPU checks](../evidence/check_contacts.py)

## Instruction evidence

- `$0DD8  lda $b8ec`
- `$0DDB  sta $b991`
- `$0DFC  lda $b991`
- `$0DFF  sta $b8ec`
- `$192A  jsr $1939`
- `$192D  jsr $1ce1`
- `$194D  and #$80`
- `$1951  lda $f9fd`
- `$195D  stx $b8ec`
- `$1969  jsr $1b06`
- `$1B09  and #$40`
- `$1B92  lda $b8ec`
- `$1D00  ldx #$09`
- `$1D05  ldy $b84c`
- `$1D0A  jsr $1b06`
- `$1D0D  jmp $1dc8`
- `$1D1D  lda $f980,y`
- `$1D3B  sta $b8ec`
- `$1DC8  lda #$01`
- `$25E5  sta $b8ec`

## Reproduction

Run python3 evidence/check_contacts.py. The first batch crosses all 256 latch values with both cloak and award flag states. A second batch varies NMEYE flags with competing storm bits. For PAL VICE preview and replay contact-order and contact-no-shot. Compare inherited, after-shot, player-target, after-player and restored. Each replay stages the Android landing, disables cloak at the collision check, sets the eye active and clears the starting score.

## Open questions

How often does the VIC latch these combinations in ordinary play? Can the stale NMEYE bit outlast the visible eye during an unstaged frame?

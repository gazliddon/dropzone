# How an object chooses its next action

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Each object has its own state. The type selects the update code through a range of indices. The main state byte is in the object_flags table. Y usually holds the current index. The address of its timer is object_time + index and the value is object_time[index]. The same index selects its link, parameters and movement targets. Different routines count time up or down.

Type 6 checks bits 4 and 5 for transitions first. A pending activation can end the pass when eight are active. Otherwise bit 6 must be set. A nonzero global anti_matter_clock selects Anti Matter movement. In ordinary play the low two bits select flight (0), lowering an Android (1) or Nemesite pursuit (2 or 3). When bit 7 is clear, movement alternates by index and clock parity, except for ordinary lowering. Type 5 interprets the same bits differently. State 0 pursues a human and states 1 to 3 take the descent path.

In VICE, object_link[2] held 21 and object_link[21] held 2. The Android saved human index 27 in object_param_2[21]. At row 14 the Planter changed object_flags[2] from $41 to $43. The same index then took the pursuit path and wrote player column 31 to object_x_goal[2].

The player uses fixed motion index $7F. Both axes load Y explicitly. The shared wave reset starts at $7D and counts down to zero. Life loss clears object_y_speed[$7F] separately. Sprite 4 displays the player.

## Instruction evidence

- `$115C  ldy #$7f`
- `$16FF  ldy #$7f`
- `$A0E5  ldy #$7d`
- `$0BF4  dec $b8b4`
- `$20E0  lda #$30`
- `$2101  ldx $f980,y`
- `$2126  txa`
- `$213F  txa`
- `$2144  jsr $23a5`
- `$22B9  ldy $b8e7`
- `$22E9  sta $fb80,x`
- `$2311  sta $f980,y`
- `$23A5  inc $b8df`
- `$23BC  sta $ff00,y`
- `$251D  ldx $f980,y`
- `$253B  and #$03`
- `$258D  inc $b880`
- `$2673  lda #$a8`
- `$1DDA  lda $fa00,y`

## Reproduction

Run python3 evidence/check_objects.py for the independent CPU checks. See evidence/object-state.log for the PAL VICE run. Start play from disk entry, set the cloak event at $B92D to 1 at $37EE to keep the player alive, then inspect Y, X and A at $22E9, the store at $2311 and the goal after $23BC. No object state was injected.

## Open questions

Which natural events produce type 6 state 2? State 3 was observed in play.

# Cloak and Strata Bomb protection

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The player check at $1CE1 returns early if cloak_active is nonzero or bit 7 of effect_phase[0] is clear. Both prevent sprite and background collisions, including human pickups. Player shots are resolved earlier. See [VICE samples](../evidence/defences.log) and the [interactive storm test](../gfx/Hardware.html#contacts). The tests supply decoded events at $B92D, so they do not verify host keyboard mapping.

### Cloak

The keyboard scan checks on odd ticks and uses $B92E to suppress repeats. The ordinary event $01 toggles the cloak during play when charge remains. The cloak leaves the bomb ($21) and pause ($1C) events for their handlers. The player colour changes from $0F to $0B. See [captured frame](../evidence/cloaked.png).

The six HUD cells at $BB40 hold four charge units each. Starting with 24, the cloak uses one unit whenever the low five bits of the global frame tick are zero. Full charge lasts 737–768 active updates depending on tick alignment. The recorded toggle was at tick 188. Charge first drained at 192 and reached zero at tick 160 after wrapping, with 24 drains in total. Losing the last unit clears the flag immediately. Wave completion restores up to 12 units, capped at 24.

In the controlled storm contact test the saved sprite bits were $30 on consecutive checks. At tick 11 cloak was on, storm flags remained $C0 and the score stayed zero. At tick 12 cloak was off, flags changed to $20, pending life loss became 1 and the score reached 250.

### Strata Bomb

The game starts with three bombs. Event $21 spends one if stock remains and no request is pending. The main loop resolves it at $09A5. The HUD clamps the stock display to three. The first trace consumed one bomb, hit two objects and earned 300. The next 28 player checks saw phases 0 through 27. Phase $F0 re-enabled contacts at tick 102. The timer is shared with the effect handler at $41D6.

| Pass | Type | Condition after checking the slot range |
|---|---|---|
| 1 | 2 Trailer | Flags $C0–$C3 |
| 2 | 1 Spore | Same |
| 3 | 6 Planter family | Same |
| 4 | 2 Trailer | Same plus OSC3 at most $C0 per candidate |
| 5 | 9 NMEYE | Flags $C0–$C3 |
| 6 | 11 Blunder Storm | Same |

A destroyed Spore releases four Trailers between passes one and four. In VICE, a controlled Spore in slot 13 released slots 14–17. The threshold comparison passed for 14, 16 and 17. Slot 15 survived. The score was 750 + 3 × 250 = 1500. A constant SID byte in CPU probes produced 1750 at $C0 and 750 at $C1. These results do not imply a uniform SID distribution.

The bomb does not directly select types 3, 4, 5, 7 or 10. The normal hit routine still runs, including state-dependent effects. In a nine-Planter CPU test all nine scored. Only the first seven retained transition flags. From hit eight onward $1CBA clears the slot immediately.

## Instruction evidence

- `$1CE1  lda $b8b2`
- `$1CE6  lda $b895`
- `$37FD  lda $b92d`
- `$381F  stx $b8b2`
- `$382B  and #$1f`
- `$382F  jsr $38cc`
- `$38E0  dec $b8b3`
- `$0A71  jsr $a96f`
- `$3845  cmp #$21`
- `$3858  dec $b8b5`
- `$3860  sta $b8d6`
- `$09A5  jsr $a96c`
- `$1C72  sta $b895`
- `$1C7E  ldx $1c58,y`
- `$1C9B  cmp $d41b`
- `$1CA3  and #$fc`
- `$1CA9  jsr $1b06`
- `$1CBA  sta $f980,y`
- `$41E0  cmp $3fd2,x`
- `$41E7  sta $b895,x`

## Reproduction

Run python3 evidence/check_objects.py from the project root. For each PAL VICE case restore and compare the entry snapshot. Start play, then at $37EE supply $01 for cloak or $21 for a bomb via $B92D. Trace $382F for the 24 drains or $1CD4 then $1CE1 for phase progression. For the contact replay use the row 2 cloud and player row 1 from storm-contacts.md and toggle again immediately after the first $30 contact. For the isolated Spore set $B8E7=1 at $A237 and request a bomb. At $1C6D clear flags for types 2, 6, 9 and 11. Set slot 13 flags to $C0, X=30 and Y=4 decimal. Record carry after CMP at $1C9E for each new Trailer. Restore after testing.

## Open questions

Trace which other effects are interrupted when the bomb phase ends. Check cloak behaviour across pause and wave transitions in live play.

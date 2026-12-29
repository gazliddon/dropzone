# How the update loops follow object links

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The main loop calls a fixed stub at $A97E. At $2097 the game calls update_androids and then runs the Planter loop. Each uses its own entries in object_type_start and object_type_end. The type determines which range the routine visits. There is no per-object jump table in this path.

The object_link table at $FA80 holds another object index. Its meaning depends on the owner and the current state. During deployment the Planter and Android point to each other. The Planter loads the Android index into X to compare heights. If the Planter is hit, the code checks that the Android points back before breaking the pair and starting freefall.

The Android keeps the intended human index separately in object_param_2. On ordinary landing it replaces its own link with the human index if active or $7C if unavailable. The Planter entry can still contain the old Android index. A link alone cannot prove an active pairing. The pursuit code can search again when the link is $7C or the target is inactive.

## Instruction evidence

- `$092B  lda $b842`
- `$A97E  jmp $2097`
- `$2097  jsr $24f3`
- `$24F3  lda #$00`
- `$251D  ldx $f980,y`
- `$2568  inc $53`
- `$20E0  lda #$30`
- `$214D  inc $53`
- `$2290  sta $fa80,y`
- `$2294  sta $fa80,x`
- `$22E9  sta $fb80,x`
- `$22F5  ldx $fa80,y`
- `$1BB2  cmp $fa80,x`
- `$2619  ldx $fb80,y`
- `$262C  sta $fa80,y`
- `$2673  lda #$a8`
- `$2689  jsr $2894`

## Reproduction

See evidence/object-state.log for the live deployment pair. In evidence/check_objects.py use Y=21 at $2619 with object_link[21]=2, object_link[2]=21 and object_param_2[21]=27. At $2635 the Android link becomes 27 for object_flags[27]=$40 or 124 for zero. Both isolated tests leave object_link[2]=21.

## Open questions

Which other object types repurpose object_link during their lifetime?

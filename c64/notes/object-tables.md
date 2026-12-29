# Object type tables and per-wave slot ranges

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  
Supersedes `object-pools`

The game uses two indices. A fixed type ID selects an entry in each object type table. An individual slot number selects entries in the object property tables such as object_x at $F400 and object_flags at $F980. Several forms can share one type ID, including Planter, Nemesite and Anti Matter (6).

### Blunder Storm example

Blunder Storm always uses type ID 11 ($0B). The hit dispatcher compares X with $0B at $1B6E. The object type tables each have 12 one-byte entries. The addresses of the three entries for type 11 stay fixed. The wave setup code writes their values.

| Table | Base | Entry 11 | Captured value |
|---|---|---|---|
| object_type_start | $B843 | $B84E | $31 (49) |
| object_type_capacity | $B84F | $B85A | $04 (4) |
| object_type_end | $B85B | $B866 | $35 (53, exclusive) |

Wave index 13 used slots 49 through 52. The first storm's X coordinate was therefore at $F400 + $31 = $F431. The wave table at $A170 uses the wave index to determine capacity. Wave index 0 gives zero, so start equals end. See evidence/hardware.log.

### Allocation and dispatch

$A313 reserves slot $7D for NMEYE (type 9). Starting at slot 1, $A335 reads IDs 6, 1, 2, 3, 4, 5, 7, 10, 11 from object_type_order at $A309. For each type Y, store the current slot in object_type_start,Y, add object_type_capacity,Y and store the result in object_type_end,Y. This is also the next type's first slot.

In evidence/slots.log the Planter range was $01–$0A, Android $15–$17 and human $1A–$21. At $22E9 Planter $03 and Android $15 had reciprocal links through $FA80. The Android saved target $1D at $FB95. At $251D it had flags $41 and entered $258D. $2097 updates Androids before Planters.

Android allocation takes the first slot with zero flags. $A0EE resets selected fields including the link to $7C but leaves $FB80+Y untouched. Bits 4 and 5 take priority in the Android update. Bit 6 gates normal processing. Low bits 0 call $2673, while 1–3 call $258D. Type 6 dispatches separately at $2101.

## Instruction evidence

- `$A313  lda #$01`
- `$A335  ldy $a309,x`
- `$A338  sta $b843,y`
- `$A33B  adc $b84f,y`
- `$A33E  sta $b85b,y`
- `$A27C  lda $a170,y`
- `$A282  sta $b85a`
- `$1B6E  cpx #$0b`
- `$2D0F  ldy $b84e`
- `$2D4D  cpy $b866`
- `$2097  jsr $24f3`
- `$2101  ldx $f980,y`
- `$2277  lda $f980,x`
- `$22E9  sta $fb80,x`
- `$251D  ldx $f980,y`
- `$252C  jsr $a93f`
- `$253F  jsr $258d`
- `$2545  jsr $2673`
- `$A0EE  lda #$00`
- `$A130  sta $fa80,y`

## Reproduction

Run python3 evidence/check_objects.py. The last two cases hold preceding capacities fixed and vary the storm capacity between 0 and 4. For live values follow notes/hardware-sprites.md and read $B84E, $B85A and $B866 after allocation.

## Open questions

Identify the remaining type IDs and document the counters at $B867 and $B873.

# Planter deployment and Android pursuit use different searches

Confidence **Likely**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The likely **Planter drop** at $2224 and **Android chase** at $2673 are connected by the target byte at $FB80 plus the new slot. The code and tests establish the mechanics. The character names still need live visual confirmation.

### Deployment

The caller at $2171 checks vertical state. $2224 checks counters, a masked SID sample and alignment. On the normal path $226A calls $2870. It scans X from $B84D up to but excluding $B865. The first entry with the same coarse horizontal coordinate ($F400+X equals $F400+Y) and bit 6 set at $F980+X wins. This search ignores fractional X and vertical distance. Carry indicates success and X holds the result.

There is a special path when $B8F3 is nonzero. Under further conditions it requires column $59 and supplies sentinel $7C instead of a selected human. Its gameplay meaning is unverified.

The allocation scan uses [$B848,$B860). The caller links parent and child through $FA80, copies coordinates and stores the selected candidate at $FB80+child. At ground level $2619 reads that saved slot and transfers it to $FA80+child if it remains eligible.

### Pursuit

$2673 keeps an eligible target. On loss or sentinel $7C it calls $2894. That routine searches only when ($40 & $1F) equals zero. It uses the same bounds and bit filter but ranks an eight-bit subtraction, complementing negative results without adding one. The score must be below 20. Earlier slots win ties. For an actor at 60, a candidate at 61 scores zero and can tie one at 60. $26DD calls the exact-column search again for contact.

## Instruction evidence

- `$2189  jsr $2224`
- `$2224  lda $b8dd`
- `$2234  lda $d41b`
- `$225E  cmp #$59`
- `$226A  jsr $2870`
- `$2870  ldx $b84d`
- `$2876  cmp $f400,x`
- `$2888  and #$40`
- `$2277  lda $f980,x`
- `$2290  sta $fa80,y`
- `$2294  sta $fa80,x`
- `$22E9  sta $fb80,x`
- `$2619  ldx $fb80,y`
- `$262C  sta $fa80,y`
- `$2689  jsr $2894`
- `$2896  and #$1f`
- `$28AD  sbc $f400,x`
- `$28B2  eor #$ff`
- `$28CF  cmp #$14`
- `$26DD  jsr $2870`

## Reproduction

Use Gazm probe with decimal values, each run starting from fresh RAM. Start $2224, stop before $22F1, Y=1. Set the following hex addresses to decimal byte values.

```
B84D=10 B865=13 F401=60 F40A=61 F40B=60 F40C=60
F98A=64 F98B=64 F98C=64 B8DD=0 B8ED=1 B878=0
B854=1 B8E8=0 B8F3=0 B848=4 B860=6 0053=1 B8E7=0 F981=64
```

Observed $FA81=4, $FA84=1, $FB84=11, $F404=60 and $F984=65. Making both exact matches miss (59 and 62) prevented deployment. So did saturating $B8DD at 1, setting $F481 to 64 or occupying both free slots. Probe $2870 to $2893 separately. Clearing $F98B switched the result from 11 to 12.

Probe $2894 to $28E7 with the original inputs and $40=0. It returns slot 10. With $40=1 it returns $7C and carry clear. With $B865=11 and $40=0, candidate columns 41 and 80 pass, while 40 and 81 fail.

## Open questions

Use a live C64 breakpoint at $22E9. Correlate X with the descending Android and A with the human. Check $2619 at landing. Test the $59 special path against the base and establish how often $40 advances.

# Slot allocation and per-pool dispatch

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

$A313 reserves pool 9 at [$7D,$7E). Starting at slot 1, $A335 reads pool IDs 6,1,2,3,4,5,7,10,11 from $A309. For each i the start is $B843+i, capacity $B84F+i and exclusive end $B85B+i. Empty pools share boundaries.

In evidence/slots.log pool 6 spans $01–$0A, pool 5 $15–$17 and pool 10 $1A–$21. At $22E9 parent $03 and child $15 were linked through $FA80. The child stored target $1D at $FB95. At $251D the same child had flags $41 and entered $258D. Pool 5 runs before pool 6 at $2097.

Allocation scans pool 5 for the first zero flags byte. $A0EE resets selected fields including the link to $7C but leaves $FB80+Y untouched. During update, bits 4 or 5 take priority via $A93F. Otherwise bit 6 gates normal processing. Low bits 0 call $2673, while 1–3 call $258D. Pool 6 has separate dispatch at $2101. Interpret the low bits per pool.

## Instruction evidence

- `$A313  lda #$01`
- `$A335  ldy $a309,x`
- `$A338  sta $b843,y`
- `$A33B  adc $b84f,y`
- `$A33E  sta $b85b,y`
- `$A0EE  lda #$00`
- `$A130  sta $fa80,y`
- `$2097  jsr $24f3`
- `$2101  ldx $f980,y`
- `$2274  ldx $b848`
- `$2277  lda $f980,x`
- `$227D  cpx $b860`
- `$228A  jsr $a984`
- `$22E9  sta $fb80,x`
- `$251D  ldx $f980,y`
- `$252C  jsr $a93f`
- `$2533  and #$40`
- `$253F  jsr $258d`
- `$2545  jsr $2673`
- `$256C  cpy $52`

## Reproduction

Run python3 evidence/check_objects.py. For live testing restore entry, resume for four seconds, queue port 2 fire for 12 frames and break at $22E9. Inspect 48 bytes at $B843. Step the store and follow the same index in Y at $251D and $258D. Slot choices vary.

## Open questions

Identify other pools visually and trace the transitions that free a slot. Check counters at $B867+i.

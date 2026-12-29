# Wave progression, difficulty and fresh object tables

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

After checking for life loss the game checks remaining Spores, Trailers, the Planter family, storms and humans outside. The bonus per rescued human is 100 times the completed wave, capped at 500. Wave numbers advance in binary and packed decimal. Completing 99 returns to 95.

The 15 entries use zero-based wave_table_index. For waves 1 to 15 subtract one. Later, last digits 0 through 5 select indices 9 through 14 and digits 6 through 9 select 10 through 13. Wave 16 uses index 10 and wave 20 uses index 9. Waves ending in 4 or 9 announce TRAILER INVASION. Wave 1 and multiples of five restore eight humans and reset the Anti Matter clock. Other waves carry forward the rescued count.

Fresh setup reserves four Trailer indices per Spore. Capacity differs from the number currently active. A restart after life loss rebuilds from survivors and includes active Trailers in the outstanding count. The NMEYE timer starts at the delay table entry plus 33. Planter speed and fire threshold each add a SID low nibble to a wave-specific base. Index 12 onward removes the random deployment gate. Alignment and deployment limits still apply. Both linked objects receive the descent speed.

## Instruction evidence

- `$09BA  lda $b874`
- `$0A1E  ldx $b8d7`
- `$0A84  inc $b828`
- `$0AAB  lda #$04`
- `$0ABB  lda $b828`
- `$A1A0  lda $b828`
- `$A1BC  dec $b8e7`
- `$A1CC  lda #$08`
- `$A1E2  lda $b8ef`
- `$A240  stx $b8e8`
- `$A2BD  ldy $b8e7`
- `$A313  lda #$01`
- `$A376  ldy $b8e7`
- `$A605  ldx $b8e7`
- `$22B9  ldy $b8e7`
- `$335C  lda $40`

## Reproduction

Run python3 evidence/check_objects.py. In PAL VICE start a game, break at $09BA and set the previous wave at $B828 and $B8D7 in binary and BCD. Clear $B874, $B875, $B879, $B87E and $B8EE. Set $B8EF to 3. Continue to $A29A. See evidence/waves.log for controlled completions of 3, 4, 14, 15, 19 and 99. The log profile number is wave_table_index plus one.

## Open questions

How do concurrent enemy limits affect the timing of encounters on later waves?

# Blunder Storm lightning and the NMEYE pupil in VICE

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The hardware sprites match the cloud and eye silhouettes on the original legend. See evidence/lightning.png and evidence/after-lightning.png. These are controlled VICE observations. The separate low cloud capture in evidence/storm-tail.png used only a wave index change. See evidence/hardware.log and gfx/Hardware.html.

### Blunder Storm

Blunder Storm always uses type ID 11 ($0B). Entry 11 in each of three tables holds its first slot ($B84E), capacity ($B85A) and exclusive end ($B866). In the captured wave those bytes held $31, $04 and $35, so the storms occupied slots $31–$34. See [object type tables](object-tables.md). The wave capacity table at $A170 starts with zero. The spawn row table is 2, 4, 4, 7. At row 2, the strike stages six hires sprite records from $5500 to $567F. The observed $47FD/$47FE pairs were $54/$55 at $138B, $56/$57 at $1407 and $58/$59 at $1469. After the strike only the cloud remained, with $54/$6C then two blank pairs. Row 4 omits $55. At row 7 a different path selects $54/$5A then $5B/$5C. It shifts a tail through runtime RAM. $2F6D and $2F7B read OSC3 twice and AND the samples into $5680 on tick phase 3. The CPU tests use a constant SID byte, so they verify the phase gate without modelling noise.

### NMEYE

The reserved slot $7D uses VIC sprite 7, pointer $6D, base $5B40. The game doubles the width horizontally. $3034 calls the same player quadrant routine as the Trailer via $A996. $3131 indexes four groups of four bytes at $30DE. The left byte of rows 15–20 becomes $7E, four gaze bytes, $7E. Quadrant zero produced FF BB 93 93 in the strike capture. A separate run produced FF DD C9 C9 for quadrant two. VICE kept $47FF at $6D through all three bands.

When $FBFD is zero, an OSC3 value of $FD or above loads eight. Counts 8 down to 1 fill 1, 1, 2, 3, 4, 4, 3, 2 inner rows with $FF. Above eight the gaze is drawn without this fill. The eye's initial countdown also uses this field. Check the mask sequence in the isolated CPU tests.

## Instruction evidence

- `$1379  lda $b966`
- `$1382  sta $47fd`
- `$13DD  sta $47fd`
- `$13F8  sta $47fe`
- `$142F  sta $47fd`
- `$1466  sta $47fe`
- `$2E11  lda $f600,y`
- `$2E6A  lda $f600,y`
- `$2EBB  sty $53`
- `$2F6D  ldx $d41b`
- `$2F7B  and $d41b`
- `$2F7E  sta $5680`
- `$3034  jsr $a996`
- `$3111  sta $b966`
- `$3131  lda $b8e4`
- `$3142  sta $5b70`
- `$3168  sta $5b70,x`
- `$3174  lda $d41b`
- `$A996  jmp $976e`
- `$976E  lda $b823`

## Reproduction

Use a disposable VICE session. Restore and compare the disk snapshot. Start a game, stop at $A237 and set $B8E7 to $0D before LDY. For the controlled strike stop at $2CF6 after $0CCD. Clear flags for slots $31–$34. Set X,Y,flags to $13,$02,$40 in slot $31 and $2B,$05,$40 in slot $7D with player column $1F. Set $FB31 to 9 and $FBFD to 0. Stop at $2EAE and the three raster stops listed above. Restore after testing. Run python3 evidence/check_objects.py to exercise the gaze, blink and sprite masks.

## Open questions

Trace the collision window against the visible bolt and the row 7 tail. Check which part of the strike can actually hit the player.

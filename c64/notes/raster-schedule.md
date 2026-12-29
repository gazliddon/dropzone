# PAL raster chain and foreground game scheduling

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The PAL gameplay loop has 13 raster interrupts. $12D6 jumps through $A918. Each stage installs its successor and sets the next compare. The last stage dispatches through a second pointer at $A91B. $12DC primes the first compare at 20, then gameplay uses 25. In three consecutive gameplay frames the following schedule repeated. Observed line means arrival at $12D6, before the handler starts.

| Compare | Observed | Destination | Work |
|---:|---:|---|---|
| 25 | 25 | $1306 | Select bank $4000, screen $4400 and upload sprite coordinates and colours |
| 90 | 90 | $13C4 | Reuse sprites 5 and 6, optional character mode switch |
| 130 | 130 | $1416 | Reposition the pair and select sprite 5 data |
| 138 | 138 | $1462 | Replace sprite 6 pointer |
| 178 | 178 | $1478 | Change charset and latch $D01F and $D01E into $B92C and $B92B |
| 186 | 186 | $14AF | Reconfigure sprite 6 and select $D018 = $1A |
| 194 | 194 | $1538 | Select $D018 = $1C |
| 202 | 202 | $1550 | Select $D018 = $1E |
| 210 | 210 | $1568 | Switch to bank $8000, screen $B800, charset $B000 and load lower sprites |
| 220 | 220 | $15F9 | Change scroll settings and background colours |
| 223 | 224 | $1623 | Change sprite positions and colours. Keep compare 223 despite the measured dispatch delay |
| 240 | 240 | $1651 | Change colours and point $A918 at $12D9 |
| 248 | 248 | $12D9 → $0C61 | Follow $A91B into the frame update |

### How foreground work fits

For states 1–4 the handler saves scratch RAM, increments the shared tick at $40 and arms line 25. After VIC acknowledgement, CLI at $0C9A allows the next display interrupts to interrupt the update. It reads controls and takes different paths for pause, wave completion, life loss and game over. Ordinary play updates scrolling, shots and player display at $0CCD–$0CD3. $0CFA advances $B837. On wrap it skips zero and clears five counters. The interrupted code resumes after scratch restoration and RTI at $0D21.

Three live stack samples at line 25 contained return PCs $29DD, $2A56 and $12A9. In those passes $0D21 was reached on lines 53, 55 and 46, respectively. Foreground object updates at $2097 followed on lines 68, 68 and 57. These are measurements under one workload. $092B updates the objects while $B842 is behind $B837. $2097 calls the child pass before the parent pass. The $2012 call at $0940 is gated by parity of $B842. The game can still adjust those clocks at $0946–$095A.

### Other modes

In one title phase the observed loop was $868B → $8736 → $87C0 → $8837 on lines 16, 90, 134 and 240. The intro, additional attract phases and Hall of Fame use other vector assignments, including $905F for Hall entry. Those paths were identified statically. See evidence/raster.log and evidence/nesting.log.

## Instruction evidence

- `$12D6  jmp ($a918)`
- `$12D9  jmp ($a91b)`
- `$12EA  sta $d012`
- `$1306  pha`
- `$13C4  pha`
- `$1416  pha`
- `$1462  pha`
- `$1478  pha`
- `$14AF  pha`
- `$1538  pha`
- `$1550  pha`
- `$1568  pha`
- `$15F9  pha`
- `$1623  pha`
- `$1651  pha`
- `$0C9A  cli`
- `$0CFA  inc $b837`
- `$0D21  rti`
- `$092B  lda $b842`
- `$2097  jsr $24f3`

## Reproduction

In PAL x64sc start play and break at $0CCD. Repeatedly use vice_until with access execute at $12D6 and read the little-endian pointer at $A918, raster, cycle, SP, $40 and $B8B6. For nesting stop at $0C61, $0C9B and then $12D6. Read the interrupted PC at $0102+SP and $0103+SP. Continue to $1306, $0D21 and $2097. Resume after inspection. Run python3 evidence/check_objects.py for the isolated CPU checks. They test the compare writes and saved registers, not VIC timing.

## Open questions

Measure the timing during heavy waves and on NTSC. Check what determines the one-line delay at compare 223. Trace other attract phases and initials entry live.

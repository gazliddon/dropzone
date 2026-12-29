# An Android can catch a different human from the one it follows

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

### Live contact in wave 1

In [the PAL VICE trace](../evidence/android-contact.csv), Planter 1 deployed Android 22 at column 124 with human 27 in the same column. At landing, human 27 had moved to 118. The Android copied that human’s direction and moved left. At tick 247 the Android was in column 123, with object_link[22] still equal to 27. The contact search returned human 28 at column 123. After the removal calls at $2727, object_flags[22] and object_flags[28] were both $20 and humans_outside had fallen from 8 to 7. The tick byte wraps. Read traces in capture order. At $22E9 the saved field has yet to be written. At $26DD selected records the current link and at $26E2 it records the result in X.

### Landing and movement

Ordinary landing sets horizontal speed to 20/256 column per Android update. When the saved human is active the Android copies its index and direction. As long as the link is active the Android retains its heading. An ordinary human starts with a speed of 32/256 column but the human pass is scheduled every two ticks and alternates index parity. That gives each active human a movement step every four ticks under steady scheduling. At human clock zero the direction reset sends columns below 86 right and the rest left.

### Replacing a lost target

With no active link a new search is possible only when frame_tick AND $1F is zero. The best active human with a score below 20 wins. Earlier indices win ties. The CPU subtracts the human column from the Android column as a byte. If the sign bit is set it complements the result without adding one. Within range this gives a human one column to the right a score of zero. From column 60 the accepted columns are 41 through 80 inclusive. Columns 207 and 0 are not treated as neighbours. With no eligible human on a search tick the Android picks its heading from a SID bit.

### Contact and indicators

A change in the top two X fraction bits triggers a fresh search of the human table at the new column. This can catch a different human. Both entries enter removal and the player earns no points. The HUD separately remembers the column of deployment or successful retargeting for a 200-count indicator. Its direction comparison accounts for the world seam. It does not continuously follow the Android’s current X position.

## Instruction evidence

- `$2601  lda #$00`
- `$2619  ldx $fb80,y`
- `$262B  txa`
- `$2673  lda #$a8`
- `$2689  jsr $2894`
- `$2692  lda $f400,x`
- `$26B4  lda $40`
- `$26C7  lda $f480,y`
- `$26DD  jsr $2870`
- `$26E2  plp`
- `$26F2  dec $b8ee`
- `$27E1  lda $b841`
- `$2870  ldx $b84d`
- `$2894  lda $40`
- `$28AA  lda $43`
- `$28B4  cmp $42`
- `$28CF  cmp #$14`
- `$28E8  lda $b841`
- `$9FFF  lda $b8f5`
- `$A019  lda $b8f4`

## Reproduction

Run python3 evidence/check_objects.py. The final 740 probes cover all 208 human columns for actors at 0, 60 and 207, tick gates, movement, interception and HUD cells. For the PAL sample restore entry.vsf, compare all 46,816 RAM bytes, start wave 1 and set the cloak event at $37EE via $B92D=1. Trace $22E9, $2619, $262B, $269E, $26BA, $26DD and $26E2. At contact compare X with object_link[Y], then proceed to $2727 and read both flags and humans_outside. No object or target fields were injected.

## Open questions

How does the base-target path affect humans already rescued? Does the HUD indicator prioritise a particular Android when two deploy in the same pass?

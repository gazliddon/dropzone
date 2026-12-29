# Planter flight follows a world-column table

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The Planter index is in Y. At $2191 the game reads object_x[Y] into X and uses the world column as an index into planter_climb_by_column at $F000. Marked columns are 8–17, 51–66, 76–105 and 136–151 inclusive. The game builds these bands from volcano_columns and a separate range around the base. Two vent entries share column 143. The western vent starts with X=9. STA $F008,X followed by DEX writes columns 17 down to 8 and then $F107 down to $F102, leaving columns 2–7 unmarked.

### Height changes

Initial rows are 2–5. A second SID sample sets object_y_goal[index] one to four rows lower. A level Planter in a marked column starts climbing if its row exceeds the goal. In an unmarked column it starts descending if its row is at or above the goal (numerically less than or equal). Once started the sweep continues across column boundaries. The goal is a braking threshold. When braking would reverse the direction, the Planter clears object_y_adjust and object_y_speed and flies level. For ordinary off-screen flight, alternate updates double the speeds and quadruple acceleration once. Drawing restores normal scaling.

In PAL VICE Planter index 2 had a goal of 4. At column 8 it began climbing from row 6 plus 34/256. At column 13 it stopped at row 1 plus 162/256. At column 18 it began descending. See [flight events](../evidence/planter-flight.csv).

### Deployment takes priority

With no vertical adjustment underway, rows 0–10 and Y fraction below 128 permit a deployment attempt before choosing the next height. X fraction must be below 64. The masked SID sample, deployment count and Android capacity must permit it. Normal targeting searches for the first active human in the same column. The separate base path at $2248 requires 1–7 humans inside, no other deployment and column 89. It supplies sentinel $7C. Carry set from try_deploy_android means the pair was created. The trace includes Planter 3 deploying Android 21 toward human 29 at column 111 and Planter 8 deploying Android 22 toward human 31 at column 73. Deploy rows in the trace were captured after the game cleared the fractional Y field.

## Instruction evidence

- `$37B3  lda #$00`
- `$37BF  ldx $3190,y`
- `$37C8  sta $f008,x`
- `$37D7  sta $f000,x`
- `$A635  lda $d41b`
- `$A645  sec`
- `$2171  lda #$70`
- `$2189  jsr $2224`
- `$2191  ldx $f400,y`
- `$21AC  lda #$02`
- `$21B8  jsr $2c0f`
- `$21BD  lda #$00`
- `$21CD  lda $0280,y`
- `$2224  lda $b8dd`
- `$2248  lda $b8f3`
- `$226A  jsr $2870`
- `$22E9  sta $fb80,x`
- `$2A60  lda $0280,y`
- `$2C0F  lda $fd80,y`
- `$2870  ldx $b84d`

## Reproduction

The final 686 cases of evidence/check_objects.py cover the table builder, 208 columns at three heights, motion, deployment alignment, base targeting and scaling. For the PAL capture verify the disk entry snapshot, start wave 1 and set the cloak event at $37EE. Inspect RAM $F000–$F107. Count visits to $0CFA and record registers and object tables at $21B5, $21BD and $22E9 for 490 updates. At $21BD direction has reversed but the speed reset has yet to run.

## Open questions

Was the western vent spill intentional? What else uses $F102–$F107 during gameplay?

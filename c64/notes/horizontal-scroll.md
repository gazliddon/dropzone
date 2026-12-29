# Horizontal motion and scrolling share slot $7F

Confidence **Likely**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

$10BE copies $F47F and $F4FF to $B8B9 and $B8B8 before handling horizontal input. $115C selects slot $7F for $2B06 via $A936. $F47F and $F4FF are likely the coarse and fractional scroll position. $F57F and $F5FF behave like speed and direction. $16E1 derives $B823 from $B8B9 plus $13 with a wrap at $D0. This is a candidate for the player world coordinate. The displayed sprite X follows the separate $B80B path.

## Instruction evidence

- `$10BE  lda $f47f`
- `$10C1  sta $b8b9`
- `$10C4  lda $f4ff`
- `$10C7  sta $b8b8`
- `$10F5  lda $b929`
- `$1103  lda $b929`
- `$115C  ldy #$7f`
- `$115E  jsr $a936`
- `$A936  jmp $2b06`
- `$1161  lda $f4ff`
- `$116D  sta $b88b`
- `$1170  lda $f47f`
- `$16E1  lda $b8b9`
- `$16ED  sta $b823`

## Reproduction

Run isolated probes from $10BE to $119C with $F47F=50 and $F4FF=128. Set $B929 to 15, 11 and 7 in separate runs. $F4FF finishes at 128, 117 and 140. $F57F finishes at 0, 11 and 12. $F5FF finishes at 0, 1 and 0. All probes reach the requested stop.

## Open questions

Check collision consumers of $B823 against the scrolling origin at the $D0 wrap. Establish units before naming the world coordinate.

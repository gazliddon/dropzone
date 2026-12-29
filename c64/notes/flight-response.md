# Braking versus coasting at cruise speed

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Speed units are 1/32 pixel per update. With speed 192, neutral subtracts 2 and opposing input subtracts 12. Summing post-update speeds gives 285 pixels coasting versus 45 pixels braking to zero. At speeds below 12, braking flips direction and leaves 11 minus old speed. Matching thrust tests the cap before addition so 191 can reach 193.

## Instruction evidence

- `$10BE  lda $f47f`
- `$10F0  lda $10ae,y`
- `$1119  sec`
- `$1126  lda $f57f`
- `$1148  lda $f57f`
- `$115C  ldy #$7f`

## Reproduction

Run python3 evidence/check_feel.py from the project. Test both directions, every byte speed and three inputs, stopping before $119C. See Notebook.md for the distance calculation.

## Open questions

How often does a motion update occur under maximum load?

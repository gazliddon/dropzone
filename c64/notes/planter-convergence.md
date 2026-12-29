# Two flying Planters can occupy the same position

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

In a controlled CPU test two active type 6 objects at indices 2 and 3 approached from opposite directions at a quarter column per update. They began at columns 59.75 and 60.25, both at row 4.5. The ordinary update loop moved both to column 60.00 and left both at row 4.5 with flags $C0. The shared cells held $41 and $42. Ordinary flight does not guarantee separation. This test does not establish the frequency of natural encounters.

## Instruction evidence

- `$20E0  lda #$30`
- `$214A  jsr $2171`
- `$2171  lda #$70`
- `$21C5  jsr $2b5e`
- `$21FA  lda #$a7`
- `$2211  jsr $2a60`
- `$2A78  lda $f980,y`
- `$2B06  lda $f500,y`

## Reproduction

Run python3 evidence/check_objects.py. The final probe starts at $20E0 with Y=2 and exclusive end 4, stops at $2158, and checks both positions, flags and character codes.

## Open questions

How frequently do naturally spawned Planters converge?

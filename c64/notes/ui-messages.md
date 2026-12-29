# Hall of Fame and the message interpreter

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

There are two separate HALL OF FAME strings. The prompt selected at $8FD9 uses message 8 at $3AEA, with the final lettering at $3B2B. The heading at $84B4 is zero terminated and fed to $8588 by the loop at $8505. The adjoining headings are at $84A7 and $84C1.

$3C2F accepts 21 IDs including empty ID 0. It doubles A and reads a little-endian pointer from $39A1. The destination begins at $44C8. Bytes below $28 advance the column. $9B stops, $9C advances 40 bytes and resets the column, $9D fills the row with $7C. $40 maps to $7C and ordinary letters add $20. $9E and $9F insert wave digits. $A1 inserts a bonus digit. Edit ordinary text in ui-text.toml. The rebuild emits FCC and preserves control bytes.

## Instruction evidence

- `$3C2F  cmp #$15`
- `$3C39  lda $39a1,y`
- `$3C3E  lda $39a2,y`
- `$3C53  cmp #$28`
- `$3C5E  cmp #$9c`
- `$3C74  cmp #$9b`
- `$3C78  cmp #$9d`
- `$3C88  cmp #$9e`
- `$3C9A  cmp #$9f`
- `$3CA6  cmp #$a1`
- `$3CBB  cmp #$40`
- `$3CC9  sta ($4c),y`
- `$8FD9  jsr $a966`
- `$8507  lda $84b4,y`
- `$850C  jsr $8588`
- `$8588  clc`

## Reproduction

Probe $3C2F to $3CD6 for A=0 through 20 with a 10000 step limit. All returned. A=8 produced 68 61 6C 6C 7C 6F 66 7C 66 61 6D 65 at $4616–$4621. An edited build changing the first letter of the standalone heading changed only $84B4.

## Open questions

Identify the dynamic Hall of Fame name and score rows, initials entry and any other character encodings.

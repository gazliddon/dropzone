# The last ten points can prevent game over

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The death routine itself awards ten points. It passes X=8 to add_score before testing spare_lives. If a player with no spares dies at 9,990, the score crosses 10,000. The new spare is immediately spent to restart the wave. The extra Strata Bomb remains.

| Controlled PAL run | Score after death | Spares before decision | Result | Bombs |
|---|---:|---:|---|---:|
| [Start at 9,980](../evidence/last-life-control.json) | 9,990 | 0 | Game over | 3 |
| [Start at 9,990](../evidence/last-life-bonus.json) | 10,000 | 1 | Play resumes on wave 1 | 4 |

### Thresholds and limits

The four bytes at $B829–$B82C hold eight packed decimal digits, most significant first. The HUD displays the low seven. A carry out of the low four digits calls check_score_bonus before the upper pair changes. It checks the old score_byte_0. From zero this grants a spare and a bomb at every multiple of 10,000 through **1,000,000 inclusive**. At 1,010,000 the old top byte is already 1. At 100,000,000 the stored score wraps to zero without an award. These boundaries were tested with synthetic CPU inputs.

Each stock increments independently while its high bit is clear. It can reach 128 from 127. Both HUD glyphs saturate at three. A new game sets two spares and three bombs. The bonus also starts effect 1.

### Award callers

The [award table](../records.toml) uses two bytes per entry, low byte first. X selects the index. The standard hit dispatcher at $1B9A uses hit_object_type unless skip_base_award is set. Values are 750 for Spore, 250 for Trailer, 50 for Android, 150 for the Planter family, 100 for NMEYE and 250 for Blunder Storm. Indices 0, 3, 4 and 10 give zero. Initialisation uses 0. Death uses index 8. Indices 7 and 9 also supply the extra 500 and 100 in [linked hits](linked-hits.md). The prepared increment path at $2929 handles delivery and $0A4A pays each rescued human on wave completion. Both use 100 times the wave up to 500. See [the score routine](score-selection.md) and [wave profiles](wave-progression.md).

## Instruction evidence

- `$091F  jsr $a91e`
- `$0A17  lda #$00`
- `$0A4A  jsr $a91e`
- `$0B3B  ldx #$08`
- `$0B3D  jsr $a91e`
- `$0BE7  lda $b8b4`
- `$0BF4  dec $b8b4`
- `$1B9A  jsr $a91e`
- `$1BEC  jsr $a91e`
- `$2929  jsr $a91e`
- `$2935  jsr $a91e`
- `$389F  ldy $b8b4`
- `$38AF  ldy $b8b5`
- `$3905  sed`
- `$391A  jsr $3980`
- `$391D  sec`
- `$3980  lda $b829`
- `$3987  sta $b896`
- `$398D  bmi $3995`
- `$3998  bmi $39a0`

## Reproduction

Replay last-life-bonus and last-life-control via vice_experiment. The experiment sets life_loss_pending, the starting score and stocks at $09AD, then allows the original game to decide the outcome. Run python3 evidence/check_scoring.py for boundary, display, stock and award tests.

## Open questions

How often can multiple awards around a frame interrupt cross the same threshold in natural play?

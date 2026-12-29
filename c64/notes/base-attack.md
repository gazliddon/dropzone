# When a linked Android costs a rescued human

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The Android starts a second animation when it lands. The rescued human is still alive at that point.

At $9F32 the game enables base targeting when humans_outside is zero, base_runner_flags is clear and base_marker_count matches humans_inside. The Planter deployment path uses column 89 and target value $7C for the base. In the controlled wave-one run, object_link[1] pointed to Android index 21 and object_link[21] pointed back to Planter index 1. At $25D9 the Android had object_flags[21] = $41. The landing code retired the Android and started the runner at index $7E (126). Sprite 6 displays the runner in the base area.

The runner starts at column 89 with speed $20. At $9F8C the game advances it before comparing its column with 97. On arrival the game clears object_flags[126]. An attack decrements base_arrival_count if nonzero. A delivery increments it. In the attack run humans_inside and base_marker_count were both still three after base_arrival_count fell to two.

On the next base update remove_base_occupant sees fewer arrivals than markers. It decrements base_marker_count and humans_inside once, clears six bytes for the last marker and starts a removal effect at human_first_slot. We observed $6346 change from $7C to zero and object_flags[26] become $20. humans_outside stayed zero.

See [the experiment](../experiments/base-attack.toml) and [captured stops](../evidence/base-attack.json).

## Instruction evidence

- `$2224  lda $b8dd`
- `$2248  lda $b8f3`
- `$225E  cmp #$59`
- `$2265  ldx #$7c`
- `$25BC  lda $f980,y`
- `$25C8  lda $b8f3`
- `$25D9  lda $fa80,y`
- `$25FA  jsr $a9d5`
- `$9E57  lda #$00`
- `$9E6C  lda $b8f0`
- `$9E74  dec $b8f1`
- `$9E77  dec $b8ef`
- `$9F32  lda $b8ee`
- `$9F8C  ldy #$7e`
- `$9F96  jsr $a936`
- `$9F9D  cmp #$61`
- `$9FB4  dec $b8f0`
- `$14AF  pha`

## Reproduction

Preview vice_experiment with slug base-attack and replay with its run_token. The experiment restores disk entry, starts wave one, activates the cloak, stages three arrivals with nobody outside, aligns the Planter and clears deployment_sid_mask. There are no further RAM writes by the experiment. Compare landing, runner, arrival, before-loss and result. Run python3 evidence/check_base.py for 565 independent flat-RAM checks covering setup, mode selection, all 256 fractions at column 96 in each mode and marker removal for counts 1 through 8.

## Open questions

How often does this happen without staging the alignment or changing the SID mask? Can a second deployment interfere with a runner already in transit?

# VICE confirms a child carries its target to ground level

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Original disk in PAL x64sc 3.11. At $22E9 Y=$04 (parent), X=$15 (child), A=$1D (target). All three had column $63. Candidate range [$1A,$22), target flags $40. $FA95=$04 and $FA84=$15. Stepping to $22EC wrote $1D to $FB95. At $2619 Y=$15, $F615=$0F and $FB95 still held $1D. See evidence/disk-run.log. The direct PRG also wrote a target but that trial timed out before landing.

## Instruction evidence

- `$22E9  sta $fb80,x`
- `$2619  ldx $fb80,y`
- `$2870  ldx $b84d`

## Reproduction

Launch disk with stop_at_entry=true. Check vice_compare, resume to title, then queue port 2 fire bits 16 for 12 frames. Use vice_until at 22e9, inspect $F400, $F980 and $FA80 indexed by the three slots, step, read $FB80+X, then run to 2619 and compare Y. Timing and slots vary.

## Open questions

Confirm the predicted Planter, Android and human identities visually. Check more than one eligible slot in the same column during live play.

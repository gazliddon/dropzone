# How Dropzone selects and cancels SID effects

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

[Step through the priority scan](../gfx/Sound.html) · [Decoded effect records](../evidence/sound-records.json)

The play frame calls the dispatcher at $0CF7 via $A969 and $3D17. It scans effect_phase[0] through effect_phase[15] from the beginning on every call. A clear sign bit means active. Only the first active effect runs. Switching indices clears the controls for voices 1 and 2. The selected index at $B8FA can retain an old value when no effect qualifies. Check the phase table too.

### Gameplay requests

| Index | Trigger | Write | Last phase | Advances |
|---:|---|---|---:|---|
| 0 | Strata Bomb | $1C72 | 27 | Every tick |
| 1 | Score threshold | $3987 | 12 | Even ticks |
| 2 | Cloak charge falls from six to five | $38DD | 37 | Every tick |
| 3 | Android deployment or alert | $22A4, $26AE | 23 | Every tick |
| 4 | Nemesite draw path with drawn bit clear | $245A | 12 | Even ticks |
| 5 | Enemy bullet | $342F | 8 | Every tick |
| 6 | Spore hit | $1B42 | 18 | Every tick |
| 7 | Object transition | $1E1B, $1E25 | 32 | External countdown |
| 8 | NMEYE hit | $1C47 | 21 | Every tick |
| 9 | Blunder Storm hit | $1C54 | 21 | Every tick |
| 10 | Android hit | $1B5E | 9 | Every tick |
| 11 | Human pickup | $1DA4 | 6 | Even ticks |
| 12 | Human delivery | $9F04 | 6 | Even ticks |
| 13 | Trailer first draw or zero OSC3 sample | $960A, $961A | 4 | Even ticks |
| 14 | Hit dispatcher after the score call | $1B9F | 6 | Every tick |
| 15 | Player shot | $9AEA | 39 | Every tick |

The phase limit is inclusive. A masked tick still renders but skips advancement and expiry. Effect 7 takes its phase from object_time[index]. Zero takes a special cancellation path before rendering. For phases 1–31 its step is zero. Underflow in the object update can also mark it idle directly.

### Interruption and expiry

A higher priority request leaves lower priority phases intact while it plays. On normal expiry, reset_effect_channels writes $F0 from the selected index through 15 and clears the two voice controls. A queued effect can therefore vanish without being heard. In [staged PAL VICE](../evidence/sound-priority.json), index 5 advanced from 7 to 8 while indices 8 and 15 waited. The next pass cleared all three. A bomb at phase 27 cancelled a pending bonus and player shot, leaving index 19 untouched. Cancelling the bonus sound does not undo the awarded stock.

The wider reset at $0EE7 initialises 20 bytes. Index 17 belongs to the life-loss sound routine. Index 18 controls the separate wave-complete routine. Index 19 is written on human loss and suppressed on rescue. No direct playback reader was found for 19. The game-over dispatch returns without scanning. With no gameplay request the idle path uses joystick direction to gate voice 2 and records $7F for movement or $80 for neutral at $B900.

The [CPU sweep](../evidence/sound-probes.json) checks every pair of distinct priorities in both the waiting and expiry cases. The explorer uses the actual per-phase transitions on each tick parity. It does not simulate new game events or audio.

## Instruction evidence

- `$0CF7  jsr $a969`
- `$0EEB  sta $b895,y`
- `$1E1B  sta $b89c`
- `$3D1A  jsr $4092`
- `$4092  lda $b8b6`
- `$40A5  lda $b895,x`
- `$40B2  stx $b8fa`
- `$40BD  jsr $41e5`
- `$40C9  lda $b900`
- `$40F9  lda $b929`
- `$411A  cpx $b900`
- `$41D6  lda $3fc2,x`
- `$41E0  cmp $3fd2,x`
- `$41E7  sta $b895,x`
- `$41FA  adc $3fb2,x`
- `$9BA7  ldx #$20`
- `$9DF0  ldy $b8a6`

## Reproduction

Run python3 evidence/check_sound.py and python3 gfx/sound.py. Replay sound-priority via vice_experiment. The test seeds effect phases in a private PAL session. Compare first, discarded, bomb-end, held and cancelled. Use inspect_record with record effect and decimal index 0–15. Set live true to inspect a running session.

## Open questions

Does any indirect reader use index 19? What happens when the external transition countdown underflows before its zero phase can be selected?

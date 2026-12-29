# The Trailer effect uses live SID registers as its frequency source

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

Most effects load three little-endian pointers and a pulse width. The frequency selector chooses a fixed offset or phase times two. Control bytes and envelope pairs have separate indexing flags. The envelope pair stores sustain/release before attack/decay. The Android alert also writes a second frequency stream on voice 2. Enemy bullets and player shots have dedicated handlers that bypass the common pointer reader.

Effect 13 has a frequency pointer of $D41A and a fixed offset of zero. That address is SID_POT_Y. The following byte is SID_OSC3. Both are read through the same indirect load sequence used for ordinary data. The low byte comes from the paddle input and the high byte from oscillator 3. The resulting pair goes to voice 1. A separate OSC3 zero test in the Trailer draw path can also request the effect.

In the [staged VICE capture](../evidence/trailer-sid.json), the pointer stayed at $D41A. The processor reached $41AB with Y zero and A equal to $FF on all three visits. At $41B1 Y was one and A varied on every visit. The experiment inspected the accumulator before each store. Reading back write-only SID frequency registers would not establish those values. No physical paddle was tested.

This is a useful warning for static analysis. The instruction operand is a zero-page pointer. The hardware address is stored in the pointer table, so searching only direct register references misses this input.

## Instruction evidence

- `$0E34  sta $d40e`
- `$0E37  sta $d40f`
- `$0E5C  sta $d412`
- `$413B  lda $4012,y`
- `$413E  sta $4a`
- `$4140  lda $4013,y`
- `$4143  sta $4b`
- `$4172  lda $3fe2,x`
- `$418B  lda $3d80,y`
- `$41A9  lda ($4a),y`
- `$41AB  sta $d400`
- `$41AF  lda ($4a),y`
- `$41B1  sta $d401`
- `$41BD  lda ($4c),y`
- `$41CB  lda ($4e),y`
- `$4201  lda $b895,x`
- `$423C  lda $b8a4`
- `$960A  sta $b8a2`
- `$9615  lda $d41b`
- `$961A  sta $b8a2`

## Reproduction

Inspect record effect at index 13 and check frequency_source. Replay trailer-sid and compare the A and Y registers at each low/high stop. evidence/check_sound.py also tests all 256 simulated oscillator values at four paddle inputs. Those are CPU data-flow tests, not audio measurements.

## Open questions

How much does a real paddle or different SID revision change the result?

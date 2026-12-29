# How a transition frees a slot for reuse

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

At $1B10, Y holds the object index. The game keeps the low two bits of `object_flags[index]`, sets bit 5 and clears `object_time[index]`. The transition handler skips odd $B894 values. For the removal path with counter below $21 and bit 4 clear, the counter increments. At $20 both flags and counter are cleared. The Android slot allocator accepts the zero flags even if a stale link and target remain. Bit 4 has the opposite effect in this counter range. A decrement through zero clears bits 4 and 5 and sets bit 6. Counters at or above $21 follow separate logic.

These are isolated CPU results. The live breakpoint at $1E48 timed out, so the sequence from a specific on-screen kill through reuse is unconfirmed.

## Instruction evidence

- `$1B06  lda $f980,y`
- `$1B15  and #$03`
- `$1B17  ora #$20`
- `$1B19  sta $f980,y`
- `$1B1E  sta $fa00,y`
- `$1DCE  lda $b894`
- `$1DDD  cmp #$21`
- `$1E0C  lda $f980,y`
- `$1E15  dec $fa00,x`
- `$1E2F  sta $f980,y`
- `$1E3C  inc $fa00,x`
- `$1E42  cmp #$20`
- `$1E48  sta $f980,y`
- `$1E4B  sta $fa00,y`
- `$2277  lda $f980,x`
- `$227A  beq $2285`

## Reproduction

Run python3 evidence/check_objects.py. For Y=$15 start with flags $C3. $1B10 gives $23 and counter zero. Test $1DCE at counter $1F with $B894=1 then 0. The latter clears both bytes while preserving link 4 and target $1D. Probe $2274 with those values to confirm reuse. Test flags $11 and counter zero for the opposite transition.

## Open questions

Capture a live release and follow that slot to its next allocation. Determine how each object type accounts for departures.

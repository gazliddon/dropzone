# Code shared with the C64

The first scan used 4,466 decoded Atari instructions and 9,086 C64 instructions. It found 106 candidate spans. Of these, 92 covered 2,453 Atari instructions with unique anchors, no overlap with another candidate and a consistent one-to-one mapping of address operands within each span. These are static leads. A span may cross function boundaries or cover part of a function.

The matcher anchors on eight consecutive instructions unique in each disassembly. It keeps opcode, addressing mode, width, immediate and branch displacement. It extends along contiguous instructions, ignoring absolute and zero-page addresses until the consistency check. A change of immediate splits a span even when the meaning is clear. Review both sides before transferring names.

| Atari | C64 | Interpretation |
| --- | --- | --- |
| $3045 | $0874 | Six-state foreground dispatcher. One common source builds both complete images. |
| $42D4 | $1B06 | Hit processing starts with bit 6 of object_flags. The early exit skips the state change. |
| $5051 | $2A78 | Draw four nonzero chars clockwise. Atari restores Y immediately. C64 stamps two columns first. |
| $50D5 | $2B06 | Integrate horizontal position and wrap across 208 columns. |
| $5179 | $2BAA | Select a pose and calculate tile pointers. The page constant differs. |
| $51DE | $2C0F | Adjust vertical speed toward a target row. |

The [tile probes](evidence/check_tiles.py) exercise the Atari code with synthetic state. At column 5 with seam offset 208 and row 6, the Atari pointer is $0ED5. The corresponding C64 calculation yields $E6D5. Both use the top two fractional bits on each axis to select a four-byte pose. The [evidence note](notes/tile-positions.md) records the limits of the test.

The original priority at $3619 remains unnamed. It clears several Atari-specific I/O locations. A C64 routine name would imply more than the scan establishes.

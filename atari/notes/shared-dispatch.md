# The C64 dispatcher assembles unchanged on Atari

Confidence **High**  
Origin `$3000`  
SHA-256 `3b06a45794759fdabd4e8381775916d577dbb379216e83ea59191d7bc78db349`  

Six sequential state tests reload game_state at $05AE after each handler. Invalid states become zero. The wait loop polls $0600. The 83-byte block shares a single source with C64 $0874. Handler names are provisional correspondences by dispatch index.

## Instruction evidence

- `$3045  lda $05ae`
- `$304C  jsr $3098`
- `$3077  lda $05ae`
- `$3084  lda $05ae`
- `$3090  lda $0600`

## Reproduction

Run python3 compare.py with GAZM set to the development binary. Both complete program images must match.

## Open questions

Confirm handler behaviour and pause input during live Atari execution.

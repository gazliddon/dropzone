# Foreground and IRQ scheduling during pause and state changes

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The foreground dispatcher tests states in order. The pause loop at $08BF gates the next pass. It cannot preempt a handler already running. Life loss wins over all 32 combinations of the five wave completion counters. With none outstanding and no loss, PLAY waits three tick changes before publishing WAVE_COMPLETE.

The game IRQ advances frame_tick in states 1–4 before sampling controls. Each call samples the joystick. Odd ticks also scan keys and suppress repeats. Entering pause removes four shots and silences SID voices 1 and 2. Carry set skips the state handler but still prepares column stamps. A direction or a new key event resumes play. Fire alone does not. WAVE_COMPLETE clears pause.

On overflow PLAY restarts play_clock at 1, decrements nmeye_delay and clears five bytes. LIFE_LOST sets object_update_clock to $E0 and play_clock to $E1 while preserving the other tested clocks. WAVE_COMPLETE and GAME_OVER omit the gameplay clock increment.

## Instruction evidence

- `$0874  lda $b8b6`
- `$08BF  lda $b909`
- `$09AD  lda $b8d8`
- `$09CB  ldx #$02`
- `$09D2  sta $b8b6`
- `$0C83  inc $40`
- `$0C9B  jsr $a9e7`
- `$0CA9  bcc $0cae`
- `$0CFA  inc $b837`
- `$0D16  jsr $127e`
- `$0D4C  inc $b837`
- `$0D58  sta $b837`
- `$0D5E  lda $b8b6`
- `$0D81  jsr $a963`
- `$0D98  sec`
- `$0D9C  lda #$ff`
- `$0DA6  lda $b929`
- `$0DAF  clc`
- `$9B26  lda #$0f`
- `$9B44  lda $40`

## Reproduction

Run python3 evidence/check_frames.py. The isolated CPU cases use staged RAM and exclusive stops. CIA and SID inputs are fixed samples. No live interrupts are injected. For glyphs inspect the last 32 bytes of playfield_tiles.bin.

## Open questions

Where in the foreground pass does a live pause usually arrive?

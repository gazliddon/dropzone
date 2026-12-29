# How the foreground AI catches up with the raster clock

Confidence **High**  
Origin `$0820`  
SHA-256 `72ee5d5be31df6e059861b4174b814cc61a645c7e8be489bd2f84fe99252e977`  

The frame IRQ advances play_clock at $0CFA. The foreground loop runs volcano particles, Androids and the Planter family when object_update_clock is below play_clock. Even object ticks add Spores and Trailers. $0943 advances the object clock by one. A later visit can run again if a frame interrupt advanced play_clock while the previous pass was running. Humans advance their own clock by two. The frame handler separately checks storm_eye_clock and calls Blunder Storms and the NMEYE before copying the playfield. Enemy bullets and popups are also frame tasks.

### Two PAL captures

The first human pass occurred at update 21 and the first main object pass at 77. On wave 1 none of 133 completed passes crossed a clock advance. On wave 16 ten of 132 did. A further wave 16 pass was unfinished at the end of the recording and excluded. At update 108 in wave 16 the interrupted pass reached $0943 on line 77. With object clock 107 and play clock 108 the next pass began on line 79 and reached $0943 on line 128. These spans include any nested interrupt work. A crossed tick does not establish a lost video frame.

When enabled, clock_reset_counter forces both clocks to 255 after 33 object passes. This happened at update 109. The frame code then wraps to 1 and clears the dependent clocks. Use the capture index to order events across this reset.

### Scanner refresh

The scanner mark pass visits types 1, 2, 9, 10, 11, 5 and 6. Scrolling is separate. After updating marks it sets scanner_update_clock to play_clock plus a delay, capped at 255. The next refresh requires play_clock strictly above this value. With bit 7 of effect_phase set the delay is 8 for a light load or 12 when planter_pass_count plus floor(active_trailers / 4) reaches 18. With bit 7 clear the delay is 16. The nominal intervals are therefore 9, 13 or 17 ticks, subject to scheduling and clock resets.

See [the scheduler viewer](../gfx/Scheduler.html) and [raw events](../evidence/scheduler.csv).

## Instruction evidence

- `$092B  lda $b842`
- `$0933  jsr $a92a`
- `$0939  lda $b842`
- `$0940  jsr $a92d`
- `$0943  inc $b842`
- `$0946  lda $b83a`
- `$0954  sta $b837`
- `$095D  lda $b841`
- `$0968  inc $b841`
- `$096E  lda $b83e`
- `$0979  lda $b895`
- `$0985  lda $b869`
- `$0994  txa`
- `$0CD6  jsr $a993`
- `$0CFA  inc $b837`
- `$2CD8  lda $b840`
- `$2CE0  jsr $2cf6`
- `$34CA  lda #$00`
- `$2097  jsr $24f3`
- `$208D  lda $b880`

## Reproduction

Restore entry.vsf in PAL x64sc and compare 46,816 RAM bytes. Start with 12 frames of port 2 fire. For wave 16 force completion of wave 15 as in wave-progression with eight humans inside. For both runs set the cloak event at $37EE via $B92D=1 after setup. Log execution at $0CFA, $0933, $0940, $0943, $0965, $0976 and $2CE0 until 210 visits to $0CFA. Event addresses are hexadecimal. Record registers and clocks before each instruction. Run python3 gfx/scheduler.py to verify the pairs and rebuild the viewer, and python3 evidence/check_objects.py for the flat RAM checks.

## Open questions

How long can the foreground clock stay behind during a full Trailer invasion?

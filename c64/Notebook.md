# Dropzone · C64 techniques notebook

Fly right at full speed, pull left and press fire. The landscape keeps moving in the old direction while the laser points back the way you came. The player can respond to danger before the backpack has turned around. That split between **momentum and aim** is my favourite detail in the C64 code.

In [Halcyon Days](https://dadgum.com/halcyon/BOOK/MACLEAN.HTM), Archer Maclean recalls admiring Eugene Jarvis’s arcade games and wanting to match the speed and play of the machines of the day. That gives us a design question for the C64 version. How do you keep the weight of a jetpack without making the controls feel late?

[Zzap!64’s review](https://www.zzap64.co.uk/zzap3/dropzone.html) singles out the inertia and controls. [Kodiak64’s retrospective](https://kodiak64.co.uk/microblog/Retrospect_Dropzone) raises the cost of that speed. With the player near the centre, there’s little time to react. Both readings make sense once you measure the distance the world travels after you let go.

## A stop can take almost a screen

[update_horizontal_motion](game.gazm#L1655) uses the shared object movement routine with player index `$7F`. A column is eight horizontal pixels and the fraction divides it into 256 steps. One speed unit therefore moves the camera 1/32 of a pixel per update.

| Input from cruise speed 192 | First new speed | Updates to zero | Distance to zero |
| --- | ---: | ---: | ---: |
| Release the stick | 190 | 96 | 285 pixels |
| Push the other way | 180 | 16 | 45 pixels |

The routine changes speed **before** moving. The coast covers `(190 + 188 + … + 0) / 32` pixels. Braking covers `(180 + 168 + … + 0) / 32`. That saves 240 pixels, or 30 char columns. These are calculated distances from tested transitions, assuming uninterrupted movement. Update counts describe calls to the routine, independent of display timing.

Hold the stick forward from rest and the increments taper from 12 below speed 64, to 8 below 128, then 2. The first six updates reach 72. It takes another 39 to reach 192, or six pixels per update. This gives a quick start and a long run up to full speed.

Two details matter for anyone modelling the controls. The speed check comes before the addition, so a seeded 191 can reach 193 for one update. When braking below 12, the code complements the subtraction result and flips direction. Starting at zero gives 11 in the new direction. Starting at exactly 12 gives zero with the old direction still selected. [Flight probes and addresses](notes/flight-response.md)

## The laser turns before the player

The [C64-Wiki controls](https://www.c64-wiki.com/wiki/Dropzone) suggest firing backwards and describe a shot on each change of the button. [The shot routine](game.gazm#L11153) reads horizontal joystick input directly. Only a neutral horizontal stick makes it consult the player animation frame. A left input can therefore select the left-facing shot while the camera is still moving right.

There are two catches to the double shot.

* **All four shots are busy.** The game records the new button state before it looks for space. A shot that expires later in that update frees an index, but the missed edge has already gone.
* **The player is low on screen.** The code subtracts 11 from display Y and compares the unsigned result with 150. Pressing can still start a shot when that test fails. Releasing only works at display Y 11–160 inclusive. [The projection](game.gazm#L2503) caps Y at 168. With space available, a release at 160 passed and one at 161 failed.

The [input probes](notes/laser-input-edges.md) stop before the first movement of the shot. A useful live test is to watch `player_display_y` and `player_shot_mask` at the bottom of the playfield. Check which values above 160 occur in ordinary flight and whether a newly accepted shot survives its first update.

## A landscape drawn with four alphabets

[Kodiak64](https://kodiak64.co.uk/microblog/Retrospect_Dropzone) recalls the impression that the landscape was a scrolling bitmap. Here is the terrain decoded from the C64 image, with the four bands stacked.

![The 208-column landscape in logical multicolour pixels](gfx/terrain.png)

Imagine looking down a single column. All four screen rows contain the **same char code**. Raster interrupts change the char set at lines 178, 186, 194 and 202. Code 37 therefore draws four different slices of terrain, one from each of `$6000`, `$6800`, `$7000` and `$7800`. The four slices form a 32-scanline strip. [Display banks](notes/display-banks.md)

There is even a difference in smoothness between the two layers. The PAL playfield interrupt masks off the lowest scroll bit, matching the two-dot steps of the Planters. The terrain gets all three bits back at line 178. [Inspect the fine scroll](gfx/Terrain.html#fine)

The world is 208 columns wide. Each set spends 40 spare codes on a copy of the start. At the very last camera column the renderer can still use codes 207 through 246 consecutively. The objects solve the same problem arithmetically. With the left edge at 200, object column 5 compares as 213 inside the window 200–239. [The player](game.gazm#L2425) is at `(200 + 19) mod 208 = 11`. [Window and seam evidence](notes/scroll-window.md)

## Three ways to make a tiny image move

| What moves | What changes | Detail worth preserving |
| --- | --- | --- |
| [Planter](notes/planter-shifts.md) | Two fractional bits per axis select one of 16 char arrangements. | Each phase advances two VIC dots or two scanlines. Undo the shifts and a gap still moves on lines 3 and 4. A tool that regenerates every phase from one shape would erase that animation. |
| [Player](notes/player-frames.md) | A frame selects a hardware sprite. The game then patches one edge on three consecutive rows. | In a [live trace](evidence/frames.log), frame 9 stays at `$5240` while the three bytes alternate between `04 14 04` and `14 44 14`. A viewer showing only frame changes misses the effect. |
| [Laser](notes/shot-noise.md) | One read of SID voice 3 supplies a byte for each of the two directional images. | AND with `$55` leaves four multicolour pairs, each 00 or 01. The writes land at opposite ends of row 19. The same flicker follows either direction. |

The laser is particularly economical. The [VICE trace](evidence/noise.log) shows OSC3 samples `$A4` and `$7B` becoming `$04` and `$51` respectively at **both** `$54B9` and `$54FB`. The CPU tests check all 256 possible sample bytes. The live trace establishes what the chip actually supplied on those reads.

## A Planter and its Android ask different questions

The [game guide](https://www.c64-wiki.com/wiki/Dropzone) gives us the names and the rescue objective. The [targeting tests](notes/planter-targeting.md) explain why two humans that look equally vulnerable can have different outcomes.

On the ordinary deployment path the Planter scans eligible humans in ascending index order for the same coarse column. The first match wins. Neither vertical distance nor fractional X breaks a tie. The Android remembers that index on the way down and checks it at landing. If it needs a replacement, a separate search runs only when the low five bits of the counter at `$40` are zero.

That search has a subtle bias. It complements negative differences, so from column 60 a human at 61 can score zero, tying one at 60. The earlier index wins. To distinguish this from nearest-human selection, swap those two humans’ table indices and leave their positions unchanged. The special deployment path at column `$59` remains an open question.

## Reproduce the measurements

Run `python3 evidence/check_feel.py` here with Gazm MCP installed at the path at the top of [the script](evidence/check_feel.py). It reads the original post-relocation image at `$0820`. The [recorded result](evidence/feel.json) covers 4,800 isolated CPU cases.

* 1,536 motion cases cover every speed byte, both directions and three inputs at the world seam.
* 3,008 fire cases cover every Y with an empty mask, plus eight selected heights for each remaining mask, both horizontal directions and all four button transitions.
* 256 SID cases supply a byte directly to the read at `$9A98`. These test the graphics transformation in isolation.

The probes use fresh RAM per case. The opening manoeuvre combines two independently tested behaviours. A continuous joystick recording would establish their precise timing relative to the raster. See the [source index](Source.md) to follow the routines in address order.

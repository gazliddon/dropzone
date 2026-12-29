# How Dropzone runs a frame

Start at [dispatch_state](game.gazm#L546) for game progression and [irq_frame_update](game.gazm#L1047) for work driven by the raster. These paths share memory. The foreground can be halfway through an object update when the IRQ starts.

## Foreground

The dispatcher rereads game_state before each call. Entry to a later state can happen immediately. Returning to an earlier one takes another pass. For example, PLAY can run LIFE_LOST immediately, but resuming PLAY after losing a life takes another pass.

| State | Foreground work | Active game IRQ |
| --- | --- | --- |
| 0 START | Title and setup | Blanks the display if this handler is entered |
| 1 PLAY | Object AI, humans, scanner marks, bomb requests and exit tests | Motion, drawing, collisions, HUD, sound and gameplay clock |
| 2 WAVE_COMPLETE | Messages, bonuses and next wave setup | Player display and animation patch, stars, lives, effects and base |
| 3 LIFE_LOST | Process death particles and decide restart or game over | Death sound, stars, base and separate clock wrap |
| 4 GAME_OVER | Check ranking and qualification | Stars and effects |
| 5 HALL_ENTRY | Enter initials and reset | The gameplay handler blanks the display. Initials use a separate raster sequence. |

[update_play](game.gazm#L648) services each due subsystem once per visit. Object work advances by one tick, humans by two. The scanner sets a future deadline. Life loss takes priority over wave completion. See [foreground scheduling](notes/ai-scheduling.md) and [state transitions](notes/game-state-dispatch.md).

## Raster and pause

The PAL gameplay chain reaches the frame handler via the line 248 compare. It saves scratch, increments frame_tick, schedules the next playfield compare and permits nested IRQs. The next display interrupt can therefore arrive before this handler returns. See the [PAL captures](notes/raster-schedule.md) and [other display modes](notes/raster-modes.md).

[read_controls](game.gazm#L11269) samples the joystick every call and scans keys on odd ticks. [check_pause](game.gazm#L1193) returns carry set to skip the state update. The IRQ still prepares column stamps. The [foreground gate](game.gazm#L594) stops the next dispatch until the IRQ clears pause.

[frame_play](game.gazm#L1110) advances play_clock after its updates. On overflow it restarts at 1 and resets the dependent clocks. During life loss the clock restarts at $E1 with object_update_clock one tick behind. During pause frame_tick advances and play_clock holds.

[Pause and clock evidence](notes/frame-dispatch.md) · [Starfield routine](game.gazm#L10784) · [SID sampling and star placement](notes/starfield.md)

## Reproduce

Run `python3 evidence/check_frames.py` from this directory. The 355 cases use isolated 6502 execution with staged inputs. The tests stop at selected PCs to distinguish the chosen handlers. Hardware timing comes from the earlier PAL captures linked above.

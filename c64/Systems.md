# Following a Planter through Dropzone

Start with two questions. **Which type is being updated? Which object index is in Y?** Type 6 includes Planters, Nemesites and Anti Matter. An index of 6 in a property table means the seventh object, regardless of its type.

## When does it run?

[The foreground dispatcher](Main-loop.md) checks `game_state` again between handlers. A transition from play to life lost can run both handlers in one pass. Resuming play needs another pass. Pause has its own flag and the raster IRQ continues.

During play, separate the IRQ frame count (`play_clock`) from the foreground update clocks. The foreground services one due tick per pass. To investigate a stationary enemy, check [whether its update ran](notes/ai-scheduling.md) before inferring a state change from two identical positions.

## Which object moves?

1. Use [the wave's type tables](notes/object-tables.md) to find the range from `object_type_first_index[6]` up to but excluding `object_type_end_index[6]`. The Planter loop visits that range directly.
2. With the individual index, read `object_x`, `object_y`, `object_flags` and `object_time`. Interpret the [state and counter](notes/object-state.md) in the current handler. The counter can count in either direction.
3. During deployment, follow `object_link` to the Android and check the return link. [The update code](notes/object-links.md) uses the linked index to compare heights. [The hit path](notes/linked-hits.md) checks the pairing before releasing the Android.

## What appears on screen?

The Planter draws into `world_tiles`. At `draw_object_tiles` the pose selects four char IDs and zero leaves the existing cell alone. [Fractional position selects the pose](notes/planter-shifts.md). [Column refresh](notes/column-timing.md) copies the visible window to `play_screen`. Check [scanner marks](notes/scanner-marks.md) and [VIC-II sprites](notes/hardware-sprites.md) separately. An object index alone tells you neither the sprite number nor what is currently visible.

## What happens on a second hit?

At `begin_object_hit` ($1B06), bit 6 of `object_flags[index]` gates removal. The first accepted hit stores `(flags & $03) | $20`, resets `object_time[index]` and clears the scanner mark and drawn tiles. That write clears bit 6, so the next hit bypasses removal and scoring. [Contact handling](notes/contact-order.md) can still affect the player. See [collision resolution](notes/collision-resolution.md) for the caller's role.

## Next experiment

Compare the same world columns and object indices across a life loss and a wave change. Capture the tables before each transition and on the first resumed play tick, then trace writes to distinguish retained values from identical values rebuilt during setup. Compare world RAM separately from the displayed window.

# Dropzone source

Start with [the main loop](src/main.gazm) and [frame interrupts](src/interrupts.gazm). The [include list](modules.gazm) follows the original address order. Each link in the last column opens the corresponding section of the [single-file listing](game.gazm).

Build from this directory with `gazm build` or `gazm build launch.toml`. A project rebuild regenerates these files. Keep lasting changes in the project metadata and editable assets.

| Module | First global label | Listing lines |
| --- | --- | ---: |
| [memory](src/memory.gazm) | `equates` | [1–492](game.gazm#L1) |
| [main](src/main.gazm) | `game_entry` | [493–1039](game.gazm#L493) |
| [interrupts](src/interrupts.gazm) | `irq_frame_update` | [1040–1296](game.gazm#L1040) |
| [initialisation](src/initialisation.gazm) | `init_vectors_and_sid` | [1297–1627](game.gazm#L1297) |
| [camera](src/camera.gazm) | `camera_start_columns` | [1628–1886](game.gazm#L1628) |
| [raster](src/raster.gazm) | `irq_dispatch` | [1887–2349](game.gazm#L1887) |
| [display_setup](src/display_setup.gazm) | `clear_memory_pages` | [2350–2418](game.gazm#L2350) |
| [player](src/player.gazm) | `update_player_display` | [2419–2676](game.gazm#L2419) |
| [collisions](src/collisions.gazm) | `shot_sprite_bits` | [2677–3357](game.gazm#L2677) |
| [object_transitions](src/object_transitions.gazm) | `update_object_transition` | [3358–3617](game.gazm#L3358) |
| [spores](src/spores.gazm) | `update_spores` | [3618–3683](game.gazm#L3618) |
| [planters](src/planters.gazm) | `update_androids_then_planters` | [3684–4223](game.gazm#L3684) |
| [androids](src/androids.gazm) | `update_androids` | [4224–4590](game.gazm#L4224) |
| [humans](src/humans.gazm) | `update_humans` | [4591–4775](game.gazm#L4591) |
| [bonuses](src/bonuses.gazm) | `award_delivery_bonus` | [4776–4942](game.gazm#L4776) |
| [object_drawing](src/object_drawing.gazm) | `restore_motion_and_draw` | [4943–5061](game.gazm#L4943) |
| [movement](src/movement.gazm) | `integrate_object_x` | [5062–5370](game.gazm#L5062) |
| [storms_and_eye](src/storms_and_eye.gazm) | `update_storms_and_eye` | [5371–5995](game.gazm#L5371) |
| [volcanoes](src/volcanoes.gazm) | `volcano_columns` | [5996–6194](game.gazm#L5996) |
| [enemy_bullets](src/enemy_bullets.gazm) | `update_enemy_bullets` | [6195–6350](game.gazm#L6195) |
| [scanner](src/scanner.gazm) | `scanner_column_addresses` | [6351–6514](game.gazm#L6351) |
| [hud](src/hud.gazm) | `init_lower_display` | [6515–6791](game.gazm#L6515) |
| [cloak_and_bombs](src/cloak_and_bombs.gazm) | `update_cloak` | [6792–6884](game.gazm#L6792) |
| [score](src/score.gazm) | `lives_glyphs` | [6885–7046](game.gazm#L6885) |
| [messages](src/messages.gazm) | `message_addresses` | [7047–7302](game.gazm#L7047) |
| [effects](src/effects.gazm) | `sprite_multicolour_cycle` | [7303–7689](game.gazm#L7303) |
| [graphics](src/graphics.gazm) | `ui_font` | [7690–7884](game.gazm#L7690) |
| [title](src/title.gazm) | `run_title_sequence` | [7885–8299](game.gazm#L7885) |
| [title_graphics](src/title_graphics.gazm) | `logo_row_pointers` | [8300–8672](game.gazm#L8300) |
| [title_interrupts](src/title_interrupts.gazm) | `irq_title_intro` | [8673–9002](game.gazm#L8673) |
| [legend](src/legend.gazm) | `legend_animation` | [9003–9697](game.gazm#L9003) |
| [hall_of_fame](src/hall_of_fame.gazm) | `show_hall_after_entry` | [9698–9921](game.gazm#L9698) |
| [initials](src/initials.gazm) | `enter_hall_of_fame` | [9922–10398](game.gazm#L9922) |
| [trailers](src/trailers.gazm) | `trailer_next_state` | [10399–10776](game.gazm#L10399) |
| [starfield](src/starfield.gazm) | `update_starfield` | [10777–10882](game.gazm#L10777) |
| [death_particles](src/death_particles.gazm) | `update_life_loss_particles` | [10883–11142](game.gazm#L10883) |
| [player_shots](src/player_shots.gazm) | `shot_clear_masks` | [11143–11261](game.gazm#L11143) |
| [controls](src/controls.gazm) | `read_controls` | [11262–11332](game.gazm#L11262) |
| [wave_sound](src/wave_sound.gazm) | `update_wave_sound` | [11333–11369](game.gazm#L11333) |
| [player_animation](src/player_animation.gazm) | `update_player_patch` | [11370–11456](game.gazm#L11370) |
| [colour_updates](src/colour_updates.gazm) | `update_android_colours` | [11457–11648](game.gazm#L11457) |
| [base](src/base.gazm) | `update_base` | [11649–11933](game.gazm#L11649) |
| [waves](src/waves.gazm) | `reset_nonplayer_indices` | [11934–12697](game.gazm#L11934) |
| [jump_table](src/jump_table.gazm) | `jump_stubs` | [12698–12906](game.gazm#L12698) |
| [title_and_scanner_data](src/title_and_scanner_data.gazm) | `title_logo` | [12907–13004](game.gazm#L12907) |
| [state_data](src/state_data.gazm) | `table_b800` | [13005–13659](game.gazm#L13005) |

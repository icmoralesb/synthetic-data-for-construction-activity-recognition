## 02-jan-27 - Timing that follows the oil (test 7)

**Question**
Can the dig and the opening of the bucket be timed so that the pumps work near their full flow (like an operator with the levers pushed all the way), with smooth starts and stops, while every frame stays inside the limits of test 6? How much shorter does the clip become?

**Expected**
- Every check of test 6 still passes, with the same cylinder length ranges (same paths).
- The dig phases and the opening use a larger share of the pumps' flow than in test 6, and the clip is shorter than 36 s.

**Setup**
- Script: `scripts/blender/dig_swing_dump.py` (test 7). The test 6 version is kept as `scripts/blender/archive/dig_swing_dump_test6.py`. Model, Blender version and device: as test 3. Limits and the second check (Hitachi ZX330-3): as test 6.
- Effort time: each dig path (a straight line between the phase ends) and the path of the opening are measured at 200 evenly spaced points. For each step, oil = rod movement × area of the side being filled, added over the three cylinders; the effort time of the step = oil ÷ 558 L/min. Their sum is the least time that any timing can need.
- Pace: the effort time runs at one steady rate through the phase, after a half-cosine ramp of 0.4 s at the start and before one at the end (RAMP_S, our choice). Shortest phase = effort time + 0.4 s, plus 5 %. This is a simple form of the time-optimal time scaling of a fixed path (Lynch and Park, Modern Robotics, section 9.4), with speed limits only.
- After planning, the opening is checked frame by frame (its boom lift is smoothed over frames); it would get more frames if one frame needed too much oil. Not needed in this run.
- The swing keeps the slow-in, slow-out ease and the test 6 rule: a real swing is limited mostly by the swing motor's torque (how fast it can speed up the heavy, loaded upper structure), which we do not model yet.

**Settings**
- Seed 1, 25 frames per second; the same draws, paths, truck and dump as tests 4 to 6.

**Results** (from `data/renders/dig_swing_dump_report_test7.txt`, 2 Jan 2027: "RESULT: all checks passed")

| Check (every frame) | Test 7 | Test 6 | Allowed |
|---|---|---|---|
| Oil for all moving rods together | 511 L/min (frame 67, reach) | 523 L/min | 558 L/min |
| Boom rod, out / in | 0.21 / 0.13 m/s | 0.20 / 0.14 m/s | 0.26 / 0.52 m/s |
| Stick rod, out / in | 0.14 / 0.53 m/s | 0.15 / 0.24 m/s | 0.41 / 0.76 m/s |
| Bucket rod, out / in | 0.20 / 0.46 m/s | 0.21 / 0.34 m/s | 0.46 / 0.88 m/s |
| Quicker than the Hitachi ZX330-3 | no phase; closest: the opening, 3.12 s against 1.35 s | no phase | not quicker |
| Largest move of a bucket or stick vertex in one frame | 12.7 cm (frame 118) | 9.0 cm | under the smallest truck clearance (59 cm) |
| Largest change of curl in one frame | 2.10 degrees (frame 641) | 1.29 degrees | under the 5-degree curl margin |
| Every other check of test 4 | passed; the same cylinder length ranges | passed | as test 4 |

| Phase | Test 6: used | Test 7: needed | Test 7: used | Average share of the pumps' flow (test 6, then test 7) |
|---|---|---|---|---|
| Reach | 8.56 s | 5.30 s | 5.48 s | 54 %, then 85 % |
| Lower | 2.76 s | 1.63 s | 2.48 s | 42 %, then 47 % |
| Fill | 3.88 s | 1.90 s | 3.52 s | 36 %, then 40 % |
| Curl | 2.32 s | 1.77 s | 1.96 s | 56 %, then 66 % |
| Lift | 5.48 s | 3.45 s | 4.20 s | 53 %, then 69 % |
| Swing (test 6 rule) | 7.08 s | 5.69 s | 7.08 s | 31 %, then 31 % |
| Dump: open | 5.40 s | 2.45 s | 3.12 s | 36 %, then 62 % |
| Dump: hold | 0.52 s | - | 0.52 s | - |
| Whole clip | 36.04 s | - | 28.40 s | - |

- Labels: dig = frames 1-442 (0.00-17.68 s); swing = frames 443-619 (17.68-24.76 s); dump = frames 620-710 (24.76-28.40 s). Soil falls from frame 639 to frame 709 (2.84 s).
- The least times (oil ÷ pump flow) are the same as in test 6 (for example, reach 4.65 s), because the paths did not change.

**Observations**
- Iván ran test 7 in Blender on 2 Jan 2027. No notes on the motion in the viewport yet.

**Interpretation**
- Answer: yes. The dig and the opening now follow the oil, every frame is still inside the limits, and the clip is 21 % shorter: 28.40 s against 36.04 s (dig 17.64 s against 23.00 s; dump 3.64 s against 5.92 s).
- In the reach, whose shortest time is far above its drawn range, the pumps now give 85 % of their flow on average (54 % in test 6). In the other phases the drawn durations are longer than the shortest, so the "operator" is slower there by design, and the share is lower (40-69 %).
- Following the oil, the fastest stick rod speed rose from 0.24 to 0.53 m/s (in the reach): the stick moves fast where the boom needs little oil, as the shared-oil rule allows.
- The range rule moves a whole range up, also when the drawn time was already possible (lower: drawn 1.84 s, shortest 1.63 s, used 2.48 s). It keeps the variety of durations, but it adds time.
- The slowest part left is the swing (7.08 s, 31 % of the flow): the boom rises in the first half of the swing under the slow-in, slow-out ease. It needs the swing motor's speed-up limit, planned with the return swing.
- For the same paths, no timing can be quicker than about 16 s; our clip takes 28.4 s. The difference comes from the swing, the ramps and the margin, and the random ranges.

**Limitations**
- RAMP_S (0.4 s) is our choice, without a source; how fast a real cylinder reaches its full speed is not measured.
- Speed limits only: no force, power or acceleration limits (except our ramps), no regeneration, no swing motor oil and no digging forces (as test 6).
- The swing is not yet timed by its real limit (the swing motor's torque).
- One seed.

**Next steps**
- The return swing, with a limit for how fast the swing can speed up and slow down (the swing motor's torque against the upper structure), then the same limit for the loaded swing.
- Travel and idle.
- Render a new GIF with the truck in view, and look at the motion in the viewport.


## 02-jan-27 - Speed checks: every rod, shared oil and a real machine's cycle times (test 6)

**Question**
Can every frame of the dig, swing and dump clip stay inside what a real excavator of the same size can do, if we keep the paths and change only the durations? How much longer does the clip become?

**Expected**
- No rod moves faster than the pumps allow, coming out or going in.
- The rods that move together never need more oil than the pumps give (558 L/min).
- No phase is quicker than a real machine at full lever for the same share of each cylinder's stroke.
- Every check of test 4 still passes, and the cylinder length ranges stay the same (same paths).

**Setup**
- Script: `scripts/blender/dig_swing_dump.py` (test 6). The test 5 version is kept as `scripts/blender/archive/dig_swing_dump_test5.py`. Model, Blender version and device: as test 3.
- Limits: rod coming out = pump flow ÷ piston area; rod going in = pump flow ÷ ring area (piston area minus rod area) (LibreTexts, Fluids 2: Basic Hydraulics, Northeast Wisconsin Technical College, sections 18.1 and 18.4). Cat 336 data sheet: 558 L/min; bores 150 mm (two boom cylinders), 170 mm (stick) and 160 mm (bucket). The data sheet gives no rod diameters, so we use seal kits for the Cat 336D (the earlier 336, with the same bores): 105, 115 and 110 mm (HW Part Store; Reliable Aftermarket Parts). Check: the Komatsu PC360LC-11 data sheet (36 t) gives rods of about 0.7 times the bore, as here. One rod alone: boom 0.26 m/s out and 0.52 m/s in; stick 0.41 and 0.76; bucket 0.46 and 0.88.
- Shared oil: at every frame, rod speed × area of the side being filled, added up over the three cylinders, must not be more than 558 L/min. Excavator motion planners use the same pump-flow limit (Jud and others, 2021, HEAP, ETH Zurich).
- Second check: cylinder cycle times of a Hitachi ZX330-3 at full lever, from its technical manual (fast idle, power mode P, oil at 50 ± 5 degrees C, empty bucket, full stroke with the cushioning, average of three runs): boom raise 3.3 s, boom lower 2.2 s, arm roll-in 3.5 s, arm roll-out 3.7 s, bucket roll-in 3.6 s, bucket roll-out 2.4 s, each ± 0.3 s. We use each time minus 0.3 s, times the share of our own stroke that a phase uses.
- The fix: every phase follows a fixed path, and its duration only stretches time (a trajectory is a path plus a time scaling: Lynch and Park, Modern Robotics, 2017, chapter 9). Before any keyframe exists, the script measures each phase's path in 100 steps and finds the shortest duration that keeps every limit, plus 5 % (our choice). If a phase's random range starts below it, the whole range moves up, with the same width and the same random place inside it.

**Settings**
- Seed 1, 25 frames per second; poses, truck and dump as test 4.
- The random draws are the same as in tests 4 and 5; only the ranges that were too fast moved up.

**Results** (from `data/renders/dig_swing_dump_report_test6.txt`, 2 Jan 2027: "RESULT: all checks passed")

| Check (every frame) | Result | Allowed |
|---|---|---|
| Oil for all moving rods together | 523 L/min (frame 66, reach: boom 408, stick 92, bucket 24) | 558 L/min |
| Boom rod, out / in | 0.20 / 0.14 m/s | 0.26 / 0.52 m/s |
| Stick rod, out / in | 0.15 / 0.24 m/s | 0.41 / 0.76 m/s |
| Bucket rod, out / in | 0.21 / 0.34 m/s | 0.46 / 0.88 m/s |
| Quicker than the Hitachi ZX330-3 | no phase; closest: curl, 2.32 s against 0.62 s | not quicker |
| Top swing speed | 20.0 degrees/s (frame 665) | Cat 336: 52.5 degrees/s |
| Largest move of a bucket or stick vertex in one frame | 9.0 cm (frame 671) | under the smallest truck clearance (59 cm) |
| Largest change of curl in one frame | 1.29 degrees (frame 821) | under the 5-degree curl margin |
| Every check of test 4 | passed; cylinder lengths 2.50-3.78, 3.33-4.52 and 2.43-3.54 m, as in test 4 | as test 4 |

| Phase | Tests 4 and 5 | Needed (limits + 5 %) | Used in test 6 | Least time (oil ÷ pump flow) | Average share of the pumps' flow |
|---|---|---|---|---|---|
| Reach | 1.64 s | 8.42 s | 8.56 s | 4.65 s | 54 % |
| Lower | 1.84 s | 1.92 s | 2.76 s | 1.15 s | 42 % |
| Fill | 3.52 s | 2.33 s | 3.88 s | 1.41 s | 36 % |
| Curl | 0.76 s | 2.14 s | 2.32 s | 1.29 s | 56 % |
| Lift | 2.24 s | 4.71 s | 5.48 s | 2.88 s | 53 % |
| Swing | 4.36 s | 5.68 s | 7.08 s | 2.20 s | 31 % |
| Dump: open | 1.64 s | 4.73 s | 5.40 s | 1.93 s | 36 % |
| Dump: hold | 0.52 s | - | 0.52 s | - | - |
| Whole clip | 16.56 s | - | 36.04 s | about 16 s | - |

- Used = the drawn time plus the shift of its range (for example, fill: 3.52 s + 0.33 s, rounded to whole frames = 3.88 s).
- Labels: dig = frames 1-576 (0.00-23.04 s); swing = frames 577-753 (23.04-30.12 s); dump = frames 754-901 (30.12-36.04 s).
- In every phase the oil decided the time; the real machine's times (0.51-1.95 s) were far below.

**Observations**
- Iván ran test 6 in Blender on 2 Jan 2027. No notes on the motion in the viewport yet.

**History**
- Test 5 (30 Dec 2026) checked rods coming out only, and failed (entry below). Test 6 passed on its first run.

**Interpretation**
- Answer: yes. With the same paths, every frame is now inside the pump limits of a Cat 336, and no phase is quicker than a Hitachi ZX330-3 for the same share of each stroke.
- The cost: the clip is 2.2 times longer (36.04 s against 16.56 s). The oil decided every phase.
- Most of the extra time comes from our slow-in, slow-out ease: its top speed is 1.57 times its average, so the pumps are fully used for a moment only (31-56 % of their flow on average). With the same paths, no timing can be quicker than the least times, about 16 s in total; a real machine also needs time to speed up and slow down, so a timing that kept the pumps near full flow would lie between about 16 s and our 36 s.
- This matters for action recognition: if our clips are slower than real work, a model trained on them sees slower motion than it will meet on site.

**Limitations**
- Not counted: the swing motor's oil (the check is too easy during the swing), regeneration (the arm roll-in check is too strict), the pumps' power limit at high pressure, and digging forces (real soil may slow the fill).
- The rod diameters come from parts sellers for the earlier Cat 336D, not from Caterpillar's current data sheet.
- The Hitachi boom test starts with the bucket on the ground, so for the boom the second check is too easy. The ZX330-3 (33 t class) is smaller than the Cat 336 (37 t), and its times are for one cylinder at a time, so the second check is lenient when several cylinders move together.
- One seed; the width of each range is still our choice.

**Next steps**
- Decide how each phase is timed: keep the slow-in, slow-out ease, or time the path so that the pumps stay near full flow with short, smooth starts and stops (time-optimal time scaling along a path, Lynch and Park, chapter 9).
- Add the return swing inside every limit, then travel and idle.
- Render a new GIF with the truck in view.


## 30-dec-26 - Speed check of every rod coming out (test 5)

**Question**
How fast does each hydraulic rod move in the dig, swing and dump clip, and is that faster than a Cat 336 can push it out?

**Expected**
- Every rod coming out stays below pump flow ÷ piston area: boom 0.26 m/s, stick 0.41 m/s and bucket 0.46 m/s (Cat 336 data sheet: 558 L/min; bores 150 mm (two cylinders), 170 mm and 160 mm).

**Setup**
- Script: `scripts/blender/dig_swing_dump.py` (test 5; kept as `scripts/blender/archive/dig_swing_dump_test5.py`). Rod speed at each frame = change in cylinder length from the frame before × 25 frames per second; out = the cylinder gets longer. Limit for a rod coming out: v = Q ÷ A (LibreTexts, Fluids 2, section 18.1). Rods going in: reported only, because the data sheet gives no rod diameters.

**Settings**
- Seed 1, 25 frames per second; the same clip as test 4 (414 frames, 16.56 s).

**Results** (from `data/renders/dig_swing_dump_report_test5.txt`, 30 Dec 2026: "RESULT: a check failed")

| Rod | Fastest | Limit | Result |
|---|---|---|---|
| Boom, out | 1.02 m/s (frame 12, reach) | 0.26 m/s | 3.9 times the limit; frames over it: reach 22, lift 23, dump: open 2 |
| Stick, out | 0.31 m/s (frame 217, lift) | 0.41 m/s | OK |
| Bucket, out | 0.63 m/s (frame 185, curl) | 0.46 m/s | 1.4 times the limit; frames over it: curl 9 |
| Boom, in | 0.21 m/s (frame 67, lower) | not set yet | information |
| Stick, in | 1.23 m/s (frame 27, reach) | not set yet | information |
| Bucket, in | 1.12 m/s (frame 385, dump: open) | not set yet | information |

- Every other check of test 4 passed again.

**Interpretation**
- Answer: too fast. The duration ranges, chosen by eye in earlier tests, let the boom and the bucket move 1.4 to 3.9 times faster than a Cat 336 can push them out; the reach is the worst phase. This confirms the estimate in test 4.

**Next steps**
- Limits for rods going in; one check for all rods together (they share the oil); published cycle times as a second check; slow down the phases that break the limits. Done in test 6.


## 01-dec-26 - Dig, swing and dump into a truck (test 4)

**Question**
Can the Blender generator extend the first clip to a loading cycle up to the dump (dig, swing to a truck, dump into it), with every frame physically possible and labelled?

**Expected**
- Every check of test 3 still passes, now at every frame of the longer clip.
- The bucket and stick stay at least 0.50 m above the truck while they pass over it, and never touch it.
- The machine does not swing during the dump.
- The falling soil lands inside the truck body.
- Labels: dig, swing, dump.

**Setup**
- Model, Blender version and device: as test 3.
- Script: `scripts/blender/dig_swing_dump.py`, built in three parts (part 1: commit f09adcb; part 2: commit 6f785e1; part 3: this entry). `dig_swing.py` (test 3) is unchanged.
- Truck stand-in made of boxes, sized from published data: cab 3.24 m high (Renault C440 8x4 data sheet), body sides 2.6 m high (8x4 Scania tipper, UK fleet list), body 6.0 x 2.5 m, frame 1.1 m. The body is open on top. The truck stands on the operator's left (John Deere advice) with its cab at the far end (Caterpillar: do not load across the truck cab).
- Soil stand-ins, without physics: a load in the bucket, a falling curtain under the teeth, and a heap that grows on the body floor (sizes change so that their volume changes steadily).
- Comparison machine: Cat 336 (37 t). Its bucket tip radius (1.91 m with the 2.41 m3 bucket) is close to ours (1.96 m). Data sheet values used: swing speed 8.75 rpm, boom cylinder stroke 1440 mm (two cylinders, bore 150 mm), stick cylinder bore 170 mm, bucket cylinder stroke 1356 mm (bore 160 mm), main pump flow 558 L/min.

**Settings**
- Seed 1, 25 frames per second. Dig as in test 3. Swing 3.0-6.0 s, 90 degrees to the left; the boom raises the bucket during the swing (Komatsu US 9,309,650) and finishes at half the swing time.
- Over the truck: the bucket's lowest point at least 0.50 m above the sides (our choice), planned 0.60 m (0.10 m margin).
- Dump: open 1.0-2.0 s, then hold open 0.3-0.6 s; no swing during the dump (Caterpillar US 8,185,290). The bucket opens to the most open position allowed by our curl limit (-141 degrees), the bucket cylinder's shortest allowed length plus 0.02 m, and the bucket links. While it opens, the boom lifts the bucket to keep its lowest point 0.60 m above the sides, and the stick pulls the bucket pin 0.60 m towards the machine. The end of the swing is chosen by the script so that the falling soil is centred across the body.
- Soil starts to fall when the tip line is 30 degrees below level (loose earth slides out of a tipped body at 28 degrees, Engineering ToolBox); it falls from the teeth, the lowest edge of the opening.
- Every frame: the checks of test 3, plus mesh contacts with the real triangles (bucket-stick, bucket and stick against the truck, load against the stick), machine vertices inside the truck, and two bounds for what can happen between frames.

**Results** (from `data/renders/dig_swing_dump_report.txt`, 1 Dec 2026: "RESULT: all checks passed")

| Check (every frame) | Result | Allowed |
|---|---|---|
| Bucket pin against its target | largest gap 0.0 cm | under 2 cm |
| Bucket curl from rest | -139.9 to 0.0 degrees | -141.0 to +17.8 degrees |
| Boom cylinder length | 2.50-3.78 m | 2.46-3.99 m |
| Stick cylinder length | 3.33-4.52 m | 2.94-5.00 m |
| Bucket cylinder length | 2.43-3.54 m | 2.41-3.98 m |
| Bucket links folded to the wrong side | 0 frames | 0 |
| Bucket clearance to the ground or pit floor | 0.04 m (frame 176) | above 0 |
| Tip line during the lift and swing (frames 195-360) | at most +2.1 degrees from level | 5 degrees |
| Bucket and stick above the truck | 0.59 m (frame 323) | at least 0.50 m |
| Mesh contacts: bucket-stick, bucket and stick-truck, load-stick | 0 of 414 frames | 0 |
| Machine vertices inside the truck | 0 of 414 frames | 0 |
| Swing during the dump (frames 361-414) | 0.00 degrees | 0.5 degrees |
| Falling soil, across the body | -1.02 to +1.00 m from the middle | +/-1.15 m |
| Bucket's lowest point while the soil falls | 0.60-0.75 m above the sides | 0.50-0.90 m |
| Largest move of a bucket or stick vertex in one frame | 34.0 cm (frame 12) | under the smallest truck clearance (59 cm) |
| Largest change of curl in one frame | 4.24 degrees (frame 381) | under the 5-degree curl margin |
| Top swing speed | 32.4 degrees/s (frame 306) | Cat 336: 52.5 degrees/s |

- Durations: dig 10.00 s; swing 4.36 s; dump 2.16 s (open 1.64 s, hold 0.52 s); soil falls from frame 374 to frame 413 (1.60 s).
- Labels: dig = frames 1-251 (0.00-10.04 s); swing = frames 252-360 (10.04-14.40 s); dump = frames 361-414 (14.40-16.56 s).
- End of the swing: bucket pin 6.85 m from the swing axis, 4.52 m above the ground. During the dump the boom lifted the pin up to 0.69 m.
- For information (not checks): stroke used, boom 1.27 m (Cat 336: 1.44 m stroke), stick 1.18 m, bucket 1.11 m (Cat 336: 1.36 m); fastest rod speeds, boom 1.02 m/s (frame 12), stick 1.23 m/s (frame 27), bucket 1.12 m/s (frame 385).

**Observations**
- In Blender (29 Nov): the truck stands on the operator's left; the bucket opens over the truck, the soil falls and the heap grows; the bucket never touches the tipper.

**History**
- Part 1 (27 Nov): the swing to the truck with the boom rising; the swing ended with the middle of the closed bucket over the middle of the body. All checks passed.
- Part 2 (27-29 Nov): drawing the dump before coding it showed two problems. (1) The teeth tip is 1.96 m from the pin, but the closed bucket hangs only 1.32 m below it, so if only the bucket opened, its teeth would dip about 6 cm below the top of the sides. (2) As the bucket opens, its teeth sweep about 2.4 m across a body 2.5 m wide. Fixes: the boom lifts during the dump, the stick pulls in 0.6 m, and the end of the swing is chosen so the soil is centred (this replaced part 1's rule; the end moved from 6.93 m to 6.85 m). The first run failed one check because the report wrote -140 degrees as +220 degrees (the same turn); the measurement now writes angles between -180 and +180 degrees.
- Part 3 (29 Nov-1 Dec): mesh contacts at every frame instead of 11 key frames; checks at frames alone can miss a part passing through another between frames ("tunnelling"), so two bounds were added; the Cat 336 as a yardstick.

**Interpretation**
- Answer: yes, for one cycle up to the dump. Every frame passed every check, and the labels come from the script.
- Closest margins: the curl change in one frame (4.24 of 5 degrees, during the dump); the bucket cylinder at full open (2.43 m against 2.41 m, by design); the boom cylinder (0.21 m of stroke left); the falling soil (0.13 m from the near limit).
- New finding, not yet a check: speed. The fastest vertex moves 34 cm in one frame (8.5 m/s) during the reach at frame 12, and the fastest rod speeds are 1.0-1.2 m/s. Our rough estimate from the Cat 336 data sheet: 558 L/min of pump flow pushed into the head side of one cylinder gives about 0.26 m/s for the two boom cylinders, 0.41 m/s for the stick and 0.46 m/s for the bucket. Retracting, gravity-assisted motions and regeneration circuits can be faster, so this bound is uncertain, but our fastest motions (mainly the reach out of the transport pose) are probably two to four times faster than a real machine can move. For action recognition this matters, because a model learns from motion over time.

**Limitations**
- One seed, one camera, one truck position, one truck size; the truck is boxes and the soil is stand-ins.
- No return swing yet; no bounding boxes or masks; speeds are reported but not checked.
- Limits come from the model's geometry and are compared with one real machine only.

**Next steps**
- Add speed checks (rod speeds from pump flow and cylinder bores; teeth speed) and slow down the phases that break them, starting with the reach. Check published cycle times (for example, boom raising time) to confirm the bound.
- Add the return swing, then travel and idle.
- Render a new GIF with the truck in view.


## 07-nov-26 - First synthetic clip: dig and swing in Blender (test 3)

**Question**
Can the Blender generator produce one dig and one loaded swing that a real excavator could perform, with an activity label in every frame?

**Expected**
- The bucket pin reaches its target at every frame.
- Every joint stays inside the machine's physical limits (hydraulic cylinder strokes, bucket range against the stick).
- The full bucket keeps its tip line (bucket pin to teeth tip) level during the lift and the swing.
- Labels: dig, then swing.

**Setup**
- Model: "Excavator" by kurtismedia (Sketchfab), CC BY 4.0; the file is not stored in this repository (see `assets/excavator/SOURCE.md`).
- Blender 4.2, Eevee Next renderer, 640 x 360 pixels.
- Scripts: `scripts/blender/dig_swing.py` (test 3), `render_gif.py` (version 3), `make_gif_labels.py`.
- Device: Apple M4 Pro.

**Settings**
- Seed 1, 25 frames per second. Phase durations drawn at random: reach 1.5-2.5 s, lower 1.0-2.0 s, fill 2.0-4.0 s, curl 0.6-1.2 s, lift 1.5-3.0 s, swing 3.0-6.0 s.
- Phase ends (reach change in m, height change in m, bucket curl in degrees from rest): reach (5.0, 2.1, -76), lower (4.6, 0.25, -113), fill (3.3, -0.35, -96), curl (3.0, 0.2, -63), lift (1.25, 2.75, -70); then a 90-degree swing to the left.
- Limits measured from the model: bucket curl from -146 degrees (bucket cylinder fully closed) to +22.75 degrees (the bucket's back touches the stick), used with a 5-degree margin; cylinder strokes from the barrel and rod meshes, with at least 0.15 m of rod inside the barrel and 0.05 m from the barrel bottom.
- Pit 4.3-10.4 m in front of the swing axis, 2.6 m wide, 1.2 m deep; the bucket may cut 0.30 m into the pit floor.
- Rendered every second frame: 180 pictures; GIF at 12.5 pictures per second.

**Results** (from `data/renders/dig_swing_report.txt`: "RESULT: all checks passed")

| Check (every frame) | Result | Allowed |
|---|---|---|
| Bucket pin against its target | largest gap 0.0 cm | under 2 cm |
| Bucket curl from rest | -112.9 to 0.0 degrees | -141.0 to +17.8 degrees |
| Boom cylinder length | 2.50-3.43 m | 2.46-3.99 m |
| Stick cylinder length | 3.33-4.52 m | 2.94-5.00 m |
| Bucket cylinder length | 2.76-3.54 m | 2.41-3.98 m |
| Bucket links folded to the wrong side | 0 frames | 0 |
| Bucket clearance to the ground or pit floor | 0.04 m (frame 176) | above 0 |
| Stick clearance to the ground or pit floor | 0.32 m (frame 1) | above 0 |
| Tip line during the lift and swing (frames 195-360) | at most +2.1 degrees from level | 5 degrees |
| Bucket twist against the stick during the swing | 0.5 degrees | under 3 degrees |

- Durations: dig 10.00 s (reach 1.64, lower 1.84, fill 3.52, curl 0.76, lift 2.24 s); swing 90 degrees in 4.36 s (average 20.6 degrees/s, top 32.4 degrees/s).
- Labels: dig = frames 1-251 (0.00-10.04 s); swing = frames 252-360 (10.04-14.40 s).

**Observations**
- In the 180 pictures the bucket digs into the pit, closes until its tip line is level, lifts out and swings; no part passes through another, and the machine stays inside the picture.

**History: tests 1 and 2**
- Test 1: the lift target was inside the arm's inner reach limit (boom length minus stick length = 3.74 m; the target was 3.32 m from the boom foot), so the bucket pin missed it by 42 cm. A 90-degree swing also twisted the bucket 32.8 degrees against the stick; setting the bucket's Copy Rotation mix to "After Original" (in memory only) removed the twist (0.0 degrees, `rig_check_2.py`, 3 Nov).
- Test 2 (3-4 Nov): every check passed, but the preview pictures showed the bucket passing through the stick. The curl values (+30 and +60 degrees) were measured from the rest pose, which is the transport pose with the bucket almost fully closed: only +22.75 degrees of closing were left. At frame 42 the bucket pin was 1.0 m under a flat ground, so only the teeth showed. Lesson: test 2 checked that the rig did what we asked, not that what we asked was physically possible.
- Test 3 changes: limits measured from the model and checked at every frame; a pit; a separate curl phase; and the carry rule from site practice (tip line level, so wet material does not spill). A carry with level teeth was designed first and rejected after review, because the opening would still lean 43 degrees towards the machine.

**Interpretation**
- Answer: yes, for one dig and one swing. Every frame passed the physical checks, and the labels come from the script, not from a person.
- The closest margin is the bucket's cut into the pit floor at the end of the fill (0.26 m of the 0.30 m allowed). Other seeds change only the speed, not the path, so this margin stays the same.

**Limitations**
- One machine, one camera, one seed, two activities; the bucket is empty (no soil model); no bounding boxes or masks yet; the far edge of the ground shows at the top right.
- The limits come from the model's own geometry, which may differ from a real excavator of the same size.

**Next steps**
- Export bounding boxes and masks for every frame.
- Randomise camera, lighting, weather and background.
- Add the dump, travel and idle activities, then render the first batch of clips.


## 14-oct-26 - Active vs. idle from tracked-box movement

**Question**
On a fixed-camera clip, does the motion rule (τ = 0.02, minimum durations 1.5 s active and 2.0 s idle) label the state of an excavator (active or idle) correctly over time?

**Expected**
- The detector finds the excavator in every frame.
- The excavator keeps one track ID for the whole clip.
- The rule labels the whole clip as active, because the excavator works without stopping.

**Setup**
- Model: best.pt (experiment 06-oct-26), 5 epochs
- Tracker: ByteTrack, `conf=0.1`
- Video: 161126-822582239_medium.mp4
	- Duration: 23.6 s (589 frames)
	- Resolution: 3840 x 2160
	- Frame rate: 25 frames per second
	- Camera: fixed
	- Link: https://pixabay.com/videos/excavator-building-hall-work-161126/
	- Published date: 1-may-23
	- License: Pixabay Content License (not CC0: content uploaded to Pixabay after 9 January 2019 is under Pixabay's own licence)
- Device: Apple M4 Pro (MPS)

**Settings**
- Script: active_idle_B.py
- Tau (τ): 0.02 (threshold on the motion score)
- Minimum durations: active 1.5 s, idle 2.0 s

**Observations**
- One real excavator, fixed camera.
- The excavator was tracked in all 589 frames: no gaps, no class flicker.
- Duplicate box: ID 2 appeared on the same excavator in the first 13 frames (0 to 12, which is 0.5 s); after that only ID 1 remained, until the last frame (588).
- The excavator worked during the whole clip and never stopped for more than a moment.

**Results**
- Segments: one active segment from 0.5 s to 23.6 s (23.1 s). Idle: 0 s (0%).
- The first 0.5 s has no score, because the rule needs half a second of history before it can compare positions.
- Motion score: from 0.002 to 0.186 (median 0.049).
- Main peaks: 2.7 s (0.13), 9.2 s (0.19, the highest), and three similar peaks at 18.4, 20.6 and 22.0 s (about 0.13).
- Main lows: 5.2 s (0.014), 11.2 s (0.008) and 16.0 s (0.002, the lowest).
- The score fell below τ four times:

| Dip | Time         | Duration | Lowest score |
|-----|--------------|----------|--------------|
| 1   | 5.0–5.4 s    | 0.3 s    | 0.014        |
| 2   | 11.1–11.3 s  | 0.2 s    | 0.008        |
| 3   | 15.5–16.8 s  | 1.2 s    | 0.002        |
| 4   | 21.2–21.4 s  | 0.2 s    | 0.016        |

  All four dips are shorter than the 2.0 s minimum idle duration, so the rule kept them as active.

- Box changes (ID 1, from B_tracks.csv, smoothed over 0.5 s):

| Period         | Box width                   | Box centre (x)            | Box height              |
|----------------|-----------------------------|---------------------------|-------------------------|
| 0 to 7 s       | about the same (940–1000 px) | about the same            | 513 → 737 px (taller)   |
| 7 to 11 s      | 940 → 546 px (narrower)     | about 160 px to the left  | 737 → 476 px (shorter)  |
| 11 to 16.8 s   | about the same (505–563 px) | about the same            | 476 → 571 px            |
| 16.8 to 23.6 s | 510 → 929 px (wider)        | about 170 px to the right | 571 → 801 px (taller)   |

**Interpretation**
- Answer to the question: partly yes. For active time the rule worked: there was no false idle on a clip where the excavator never stops. Idle detection was not tested, because the clip has no idle period.
- Expected 1 was met: the excavator was detected in all 589 frames.
- Expected 2 was partly met: the main track kept one ID (ID 1) for the whole clip, but the detector drew a second box (ID 2) on the same excavator for the first 0.5 s. The same happened on 09-oct-26, so it is a pattern, not chance.
- Expected 3 was met: the whole clip was labelled active.
- The four dips were short slow moments, not pauses. The minimum idle duration did what it was designed to do: it stopped short slow moments from becoming idle periods.
- The motion score measures how much the box changes, not in which direction. A rising score means faster movement and a falling score means slower movement; the score alone cannot tell opening the arm from closing it, or digging from dumping.
- Hypothesis (from the box changes; not yet checked in the video): the clip shows one work cycle.
	- 0 to 7 s: digging and lifting the bucket (the box grows taller while its width and centre stay about the same).
	- 7 to 11 s: swing (the box becomes narrower and moves left; this is the fastest change in the clip, which is why the highest score is at 9.2 s).
	- 11 to 16.8 s: dumping, then a short pause (the box hardly changes; the score is nearly zero at 16.0 s).
	- 16.8 to 23.6 s: swing back (the reverse of 7 to 11 s: the box becomes wider and moves right).

**Limitations**
- The clip is short (23.6 s) and the excavator never stops, so idle detection could not be tested and τ could not be calibrated, because calibration needs examples of both states.
- One clip, one machine, one camera view.

**Next steps**
- Watch the video at 0–7 s, 7–11 s, 11–16.8 s and 16.8–23.6 s, write what is seen under Observations, then keep or correct the hypothesis.
- Rerun on a fixed-camera clip of 1 to 3 minutes with at least one idle period of several seconds, then calibrate τ.
- Duplicate-box test (open since 09-oct-26): rerun with `conf=0.25` and with the 50-epoch detector. Does the second box disappear?


## 09-oct-26 - Excavator video tracked with ByteTrack

**Setup**
- Model: best.pt (experiment 06-oct-26), 5 epochs
- Tracker: ByteTrack,`conf=0.1`
- Video: 15106480_1920_1080_50fps.mp4 (pexel.com), 00:00:25
- Device: Apple M4 Pro (MPS)

**Observations**
- One real excavator, continuously detected for the whole clip (no gaps, no class flicker).
- ID switch: the excavator was id=1 from 0:00 to 0:14, then a second box (id=14) appeared from 0:14 to 0:19, and from 0:19 only id=14 remained. A machine-hours system would count two machines.
- Cause to verify: duplicate box on the same excavator. Track IDs reached 14, which suggests many short-lived tracks, probably from low-confidence boxes (conf=0.1).
- Inference: 2.2 ms per frame on MPS.

**Next step**
- Rerun with conf=0.25 and compare: does the ID switch disappear?
- Repeat the test with the 50-epoch detector, since a stronger detector gives the tracker cleaner boxes.
- If the switch remains, tune ByteTrack (track_buffer, match_thresh). 


## 06-oct-26 - Evaluation of YOLOv8s, 5 epochs

**Setup**
- Model: YOLOv8s (pretrained on COCO), run `excavator_v8s_e5`, weights `best.pt`.
- Data: Excavators (Roboflow, v3, CC BY 4.0), validation split (267 images).
- Device: Apple M4 Pro (MPS).

**Results**

| Class        | Instances | P     | R     | mAP50 | mAP50-95 |
|--------------|-----------|-------|-------|-------|----------|
| all          | 426       | 0.945 | 0.737 | 0.863 | 0.630    |
| EXCAVATORS   | 36        | 0.884 | 0.694 | 0.797 | 0.532    |
| dump truck   | 212       | 0.971 | 0.622 | 0.832 | 0.630    |
| wheel loader | 178       | 0.980 | 0.893 | 0.959 | 0.727    |

**Observations**
- Precision (0.945) is much higher than recall (0.737): at its balanced threshold the model rarely gives false alarms but misses about a quarter of the machines. Dump truck has the lowest recall (0.622).
- EXCAVATORS has the lowest mAP50 (0.797), but only 36 validation instances, so this estimate is noisy. The target class of the project is the minority class in this dataset.
- Confusion matrix at the default val threshold (conf = 0.001): 52% of real excavators (19/36), 33% of dump trucks and 26% of wheel loaders were correctly classified, with thousands of background false positives. Probably caused by low-confidence boxes, since mAP50 (0.863) shows the confident predictions are mostly correct.

**Next step**
- Count instances per class in the training split.
- Retrain with identical settings except epochs = 50 and patience = 15, then compare with this run.

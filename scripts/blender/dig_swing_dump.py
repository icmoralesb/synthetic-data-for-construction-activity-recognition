# dig_swing_dump.py - Dig, swing to a truck while the boom rises, and dump into the truck (test 7, timing that follows the oil, 2 Jan 2027)
# Model: "Excavator" by kurtismedia (Sketchfab), CC BY 4.0. Blender 4.2.
# Safety: no internet, nothing saved in the .blend file. It changes only the open file in memory (keyframes,
# one constraint setting, a ground with a pit, a truck made of boxes, and three soil stand-ins: the load in the
# bucket, the falling soil and the heap in the truck). It WRITES one small text file, REPORT_FILE (inside your
# project's data/ folder, which Git ignores), so that Claude can read the report directly.
# Close Blender with "Don't Save". dig_swing.py (test 3, tag v0.2-first-clip) stays unchanged as our record,
# and dump parts 1 and 2 of this script are in Git (commits f09adcb and 6f785e1); test 4 is commit ee7a1ee;
# test 5 (speed checks, part 2) is kept as scripts/blender/archive/dig_swing_dump_test5.py, and test 6 (speed
# checks, part 3) as scripts/blender/archive/dig_swing_dump_test6.py.
#
# Changes in test 7 (timing that follows the oil, 2 Jan 2027):
# - Test 6 kept every limit, but our slow-in, slow-out ease is fastest only in the middle of a move, so the pumps
#   gave their full flow for a moment only (31-56 % on average) and the clip grew from 16.6 s to 36.0 s.
# - Now the five dig phases and the opening of the bucket follow the oil. Along each path the script measures the
#   oil that every small step needs, and gives each step at least the time the pumps need to deliver it (its
#   "effort time"). An operator with the levers fully pushed moves like this: as fast as the pumps allow, at every
#   point of the path. In robotics this is the time-optimal time scaling of a fixed path (Lynch and Park, Modern
#   Robotics, 2017, section 9.4); we use only its speed limits.
# - Smooth starts and stops: the pace rises from zero over RAMP_S seconds and falls back to zero over RAMP_S at the
#   end, along a half cosine, so the acceleration has no jumps. RAMP_S is our choice (no source yet).
# - The shortest duration of a phase is now its effort time plus one RAMP_S (plus SPEED_MARGIN). The ranges move up
#   as in test 6. A drawn duration longer than the shortest means a slower operator: the same path, with a steady
#   share of the pumps' flow below 100 %.
# - The swing keeps the slow-in, slow-out ease and the test 6 rule. A real swing is limited mostly by how fast the
#   swing motor can speed up the heavy, loaded upper structure (its torque), which we do not model yet; short ramps
#   would make the swing far too sudden. We plan to model this with the return swing.
# - The checks at every frame are the same as in test 6. The report goes to dig_swing_dump_report_test7.txt.
#
# Changes in test 6 (speed checks, part 3 of 3, 30 Dec 2026):
# - A rod going in now has a limit too: pump flow / ring area (the piston area minus the rod's area; LibreTexts,
#   Fluids 2: Basic Hydraulics, Northeast Wisconsin Technical College, sections 18.1 and 18.4). The Cat 336 data
#   sheet gives no rod diameters, so we use seal kits for the Cat 336D (the earlier 336, with the same bores).
# - Cylinders that move together share the oil. New check at every frame: the oil that all moving rods need
#   (rod speed x area of the side being filled, added up) must not be more than the pumps' 558 L/min. One rod
#   alone is a special case of this rule. Excavator motion planners use the same pump-flow limit (Jud and others,
#   2021, "HEAP - The autonomous walking excavator", ETH Zurich). Not counted: the swing motor's oil (no data, so
#   during the swing the check is a little too easy) and regeneration (a real machine speeds up the arm roll-in
#   with it, so there the check is a little too strict).
# - Second check, from measurements: the full-lever cylinder cycle times of a Hitachi ZX330-3 (33 t), from its
#   technical manual (see REAL_TIME). A phase must not be quicker than that machine for the same share of each
#   cylinder's stroke.
# - The fix: every phase follows a fixed path, and its duration only stretches time (Lynch and Park, Modern
#   Robotics, 2017, chapter 9: a trajectory is a path plus a time scaling). A phase that takes twice as long moves
#   every rod half as fast. So, before any keyframe exists, the script measures each phase's path at SPEED_STEPS
#   steps and works out the shortest duration that keeps every limit (plus SPEED_MARGIN). If a phase's range starts
#   below it, the whole range moves up to start there, with the same width and the same random place inside it.
# - Our slow-in, slow-out easing (ease, below) reaches its top speed only at the middle of a move: 1.57 times the
#   average speed. So the oil limit is reached for a moment only, and the report shows how much time this costs.
# - The report goes to dig_swing_dump_report_test6.txt, so the test 5 report stays as it was.
#
# Changes in test 5 (speed checks, part 2 of 3, 30 Dec 2026):
# - New check at every frame: how fast each hydraulic rod moves, and in which direction (out = the cylinder
#   gets longer, in = it gets shorter). Rod speed = change in cylinder length from one frame to the next x FPS.
# - The limit for a rod coming out is pump flow / piston area (v = Q / A; LibreTexts, Fluids 2: Basic
#   Hydraulics, Northeast Wisconsin Technical College, section 18.1). Cat 336 data sheet (Hawthorne Cat): main
#   pumps 558 L/min (279 x 2); bores: boom 150 mm (two cylinders), stick 170 mm, bucket 160 mm (TB linkage).
#   All 558 L/min into one function is the fastest case; cylinders that move together share the flow.
# - A rod going in is faster with the same flow (only the ring around the rod is filled), but the data sheet
#   gives no rod diameters. So in part 2 the rod-in speeds are reported for information only; part 3 sets
#   their limit from published cycle times and slows down the phases that break the limits.
# - The report goes to dig_swing_dump_report_test5.txt, so the test 4 report stays as it was.
#
# Changes from dump part 1 (dump part 2 of 3, 27 Nov 2026):
# - The dump: at the truck the bucket opens (the bucket cylinder gets shorter), as far as its measured range
#   allows: our curl limit (5 deg from the real end) and the bucket cylinder's shortest allowed length.
#   Komatsu's patent US 9,309,650 describes this step as moving the right-hand lever to the right at the truck.
# - The machine does not swing during the dump (Caterpillar's patent US 8,185,290: during most of the dump
#   segment the swing speed is about zero).
# - The soil starts to pour once the bucket has tipped past the angle of repose of loose earth: 28 deg in
#   Engineering ToolBox's table of angles at which materials slide out of a tipped body. We use 30 deg.
# - Two problems we found by drawing the dump before coding it (from the part 1 report, the teeth tip is 1.98 m
#   from the bucket pin, but the closed bucket hangs only 1.32 m below it):
#   1. If only the bucket moved, its teeth would swing down past the top of the truck's sides. So the boom lifts
#      the bucket while it opens, just enough to keep its lowest point where it was at the end of the swing
#      (0.60 m above the sides). Both are on the same right-hand lever in Komatsu's patent (rearward raises the
#      boom; right removes the soil), so an operator can do both at once. Doing both is our choice.
#   2. As the bucket opens, its teeth sweep about 2.4 m across a body only 2.5 m wide. So the stick pulls the
#      bucket pin DUMP_PULL (0.6 m, our choice) towards the machine while the bucket opens, and the script moves
#      the end of the swing so that the falling soil is centred across the body (Caterpillar: centre the
#      material in the truck body). In part 1 we centred the closed bucket instead; the soil is what matters.
# - The truck's body is now open on top, so the falling soil and the heap can be seen. (The checks still treat
#   the body as a solid box, which is the safe side.)
# - New checks: no swing during the dump; the falling soil lands inside the body; the bucket stays close to the
#   body but never closer than CLEARANCE (JCB's JS300 manual: dump close to the bed, not from height).
# - Fix after the first run (28 Nov 2026): the curl measurement wrote some open angles the long way round
#   (+220 deg instead of -140 deg, which is the same turn). It now always writes them between -180 and +180 deg.
#
# Changes for dump part 3 of 3 (29 Nov 2026): every physics check at EVERY frame.
# - Mesh contacts at every frame (not only at 11 key frames): bucket against stick, bucket and stick against the
#   truck (real triangles), the load in the bucket against the stick; machine vertices inside the truck.
# - Between two frames nothing is checked, and a fast part could pass through another unseen ("tunnelling" in
#   discrete collision detection). So two new checks bound what can happen between frames: the largest distance any
#   bucket or stick vertex moves in one frame must be smaller than the smallest clearance to the truck, and the
#   largest change of curl in one frame must be smaller than our 5 deg curl margin.
# - A real machine of the same size as a yardstick: our bucket's teeth tip is 1.96 m from its pin, close to the
#   1.91 m bucket tip radius of a Cat 336 (37 t). The Cat 336 data sheet gives a swing speed of 8.75 rpm
#   (52.5 deg/s), so our top swing speed must stay below it. The report also lists its cylinder strokes
#   (boom 1440 mm, bucket 1356 mm) next to ours, for information.
#
# Changes from test 3 (dump part 1 of 3, 27 Nov 2026):
# - A truck stands on the operator's left, where the swing ends. It is a stand-in made of boxes; a real truck
#   model comes in stage 2. Its heights come from published data for an 8x4 tipper: chassis frame about 1.1 m
#   (Renault Trucks C440 8x4 tipper data sheet), body sides 2.6 m (UK 8x4 tipper fleet list), cab 3.24 m (Renault).
#   The truck's cab is at the far end of the body, so the bucket never passes over it (Caterpillar truck-loading tips).
# - The boom rises while the machine swings, as operators do when they swing towards a truck (described in
#   Komatsu's patent US 9,309,650). It finishes rising halfway through the swing, before the bucket reaches the truck.
# - Too low, the bucket hits the truck; too high, the falling soil can damage it (Hitachi's patent US 12,630,998).
#   Our rule: over the truck, the bucket's lowest point stays at least CLEARANCE (0.5 m, our choice) above the body sides.
# - At the end of the swing, the middle of the bucket is above the middle of the truck body. (Replaced in part 2:
#   now the falling soil is centred.)
# - The full bucket's tip line stays level all the way: the script corrects the curl at every frame, because
#   raising the boom turns the stick, and the stick carries the bucket with it.
# - New checks: the bucket and the stick against the truck at every frame; no part of the machine inside the truck;
#   the bucket's position above the body at the end. Part 2 opens the bucket (the dump itself).
#
# Changes from test 2, after the preview pictures of 4 Nov 2026 and the rig read from the .blend file on 5 Nov 2026:
# - The bucket's curl now stays inside its real range. At rest, this model's bucket is almost fully closed:
#   it can close only 22.75 deg more before its back plate (Bucket Tray) touches the stick, and it can open
#   146 deg before the bucket cylinder is fully closed. Test 2 asked for +30 deg (fill) and +60 deg (lift),
#   so the bucket turned through the stick.
# - The dig has five phases (reach, lower, fill, curl, lift), designed from where the teeth must be.
# - A pit in front of the machine, so the bucket digs into soil we can see. In test 2 the bucket went
#   1 m under a flat ground, and only the teeth showed above it.
# - New checks at every frame: the curl range, the strokes of the three hydraulic cylinders, the bucket
#   links, and the bucket and the stick against the ground and the pit. At the key frames: real mesh
#   contact between the bucket and the stick.
# - Updated twice on 5 Nov 2026 after checking the side-view drawings against site practice:
#   when the bucket is full, the operator closes it until its TIP LINE (bucket pin -> teeth tip) is level,
#   and keeps it level through the lift and the swing. Then the opening of the bucket faces up, so even wet
#   sand or muddy clay stays in. (Level TEETH were not enough: the opening still leaned 43 deg towards the
#   machine, and wet material would pour out.) So a new "curl" phase closes the full bucket in the pit, and
#   new checks hold the tip line level at every frame from the end of the curl to the end of the swing.
# Note on JCB above: the JS300 manual gives that advice for large, heavy loads.

import os
import bpy
import math
import random
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# ---------- 1. Settings: change only these ----------
SEED = 1               # same seed = same random speeds; another seed = new speeds
FPS = 25               # frames per second, the same as our real video B
REACH_S = (1.5, 2.5)   # seconds: the arm goes out and up, and the bucket opens
LOWER_S = (1.0, 2.0)   # seconds: the bucket goes down into the pit, teeth first
FILL_S = (2.0, 4.0)    # seconds: the stick drags the bucket through the soil towards the cab; the bucket closes
CURL_S = (0.6, 1.2)    # seconds: the full bucket closes until its tip line is level, still in the pit
LIFT_S = (1.5, 3.0)    # seconds: the bucket rises out of the pit with its tip line kept level
SWING_S = (3.0, 6.0)   # seconds: the loaded swing
OPEN_S = (1.0, 2.0)    # seconds: the bucket opens over the truck (the dump). Our choice: in a mining example the
                       # dump took about a quarter of the swing time (3 s against 11.5 s, US patent 7,832,126)
HOLD_S = (0.3, 0.6)    # seconds: the bucket stays fully open while the last soil falls out (our choice)
SWING_DEG = 90         # swing angle in degrees; positive = to the operator's left
# End of each dig phase, measured from the START pose: (reach change m, height change m, bucket curl deg from rest).
# Curl: negative = the bucket opens, positive = it closes. Designed on 5 Nov 2026 from where the teeth must be.
# Two angles, both seen from the side; 0 deg = level, pointing at the machine; +90 = straight up; -90 = straight down:
#   "tip line" = the line from the bucket pin to the teeth tip;
#   "teeth"    = the direction the teeth point (in this bucket always 38.5 deg above the tip line).
REACH = (5.0, 2.1, -76)     # teeth tip 7.9 m in front of the swing axis, 1.0 m above the ground; tip line -54, teeth -16
LOWER = (4.6, 0.25, -113)   # teeth at the far end of the pit, 1.2 m below the ground; tip line -75, teeth -36 (into the soil)
FILL = (3.3, -0.35, -96)    # teeth dragged 2.4 m towards the cab, 1.0 m below the ground; tip line -35, teeth +3
CURL = (3.0, 0.2, -63)      # bucket full and closed: tip line 0 (level), teeth +38; opening faces up; still in the pit
LIFT = (1.25, 2.75, -70)    # bucket out of the pit, tip line still 0, its lowest point 1.9 m above the ground
TIP_LINE_TOLERANCE = 5.0    # from the end of the curl to the end of the swing, tip line within 5 deg of level
# The bucket's real range against the stick, measured from the model on 5 Nov 2026 (curl from rest, degrees):
CURL_LIMITS = (-146.0, 22.75)   # open: the bucket cylinder is fully closed; close: the bucket's back touches the stick
CURL_MARGIN = 5.0               # stay this far from both limits
curl_ok = (CURL_LIMITS[0] + CURL_MARGIN, CURL_LIMITS[1] - CURL_MARGIN)   # the curl we allow
# The pit: distances along the arm's direction at the start, from the swing axis (metres)
PIT_NEAR, PIT_FAR = 4.3, 10.4
PIT_HALF_WIDTH = 1.3            # the bucket is 1.5 m wide: 0.55 m of room on each side
PIT_DEPTH = 1.2
CUT = 0.30                      # the bucket may cut this far into the pit floor (that is the digging)
# The truck, in metres (see the notes at the top). "Along" = along the truck; "across" = from the swing axis outwards.
TRUCK_REACH = 6.0               # from the swing axis to the middle of the truck body, on the line where the swing ends
BODY_LENGTH, BODY_WIDTH = 6.0, 2.5
BODY_FLOOR = 1.1                # top of the chassis frame, above the ground
BODY_TOP = 2.6                  # top of the body's side walls, above the ground
CAB_LENGTH, CAB_GAP, CAB_TOP = 2.3, 0.3, 3.24
CLEARANCE = 0.5                 # over the truck, the bucket's lowest point stays this far above the body sides (our choice)
EXTRA = 0.10                    # the swing ends this much higher than CLEARANCE asks, as a safety margin
RAISE_END = 0.5                 # the boom finishes rising when this share of the swing time has passed
# The dump (part 2):
POUR_TILT = 30.0                # the soil pours once the tip line is this far below level (loose earth: 28 deg)
DUMP_PULL = 0.6                 # while the bucket opens, the stick pulls the bucket pin this far towards the machine
POUR_MARGIN = 0.10              # the falling soil lands at least this far inside the body's walls and ends (our choice)
CYL_SPARE = 0.02                # fully open: the bucket cylinder stays this far above its shortest allowed length
POUR_HIGH = 0.90                # while the soil pours, the bucket's lowest point stays at most this far above the
                                # sides (not from height); never closer than CLEARANCE (our choice)
HEAP_ALONG, HEAP_HEIGHT = 1.2, 0.5   # the heap in the truck: half-length along the body, and height (our choice)
STREAM_THICK = 0.25             # the falling soil: thickness across the body (our choice)
# A real machine of about the same size, for comparison (Cat 336 technical specifications, Hawthorne Cat data sheet):
REAL_SWING_RPM = 8.75           # Cat 336 swing speed, revolutions per minute (8.75 rpm = 52.5 deg/s)
REAL_STROKE = {"boom cylinder": 1.440, "bucket cylinder": 1.356}   # Cat 336 cylinder strokes, metres
# Speed checks (tests 5 and 6), same data sheet: rod speed = oil flow / area (v = Q / A). A rod coming out is
# pushed by oil on the full piston; a rod going in, by oil in the ring around the rod (piston area minus rod area).
REAL_PUMP_FLOW = 558.0          # litres per minute, both main pumps (279 x 2): all moving rods share it
REAL_BORE = {"boom cylinder": 0.150, "stick cylinder": 0.170, "bucket cylinder": 0.160}   # bore diameters, metres
REAL_COUNT = {"boom cylinder": 2, "stick cylinder": 1, "bucket cylinder": 1}             # cylinders side by side
# Rod diameters (test 6). The data sheet gives none, so we use seal kits for the Cat 336D (the earlier 336, with
# the same bores): boom 105 x 150 mm and bucket 110 x 160 mm (HW Part Store), stick 115 x 170 mm (Reliable
# Aftermarket Parts, kit for the 325C to 340D stick cylinders).
REAL_ROD = {"boom cylinder": 0.105, "stick cylinder": 0.115, "bucket cylinder": 0.110}   # rod diameters, metres
# Second check (test 6): full-lever cycle times of a Hitachi ZX330-3 (33 t), technical manual TT1V7-E-00,
# operational performance standard: fast idle, empty bucket, oil at 50 deg C, full stroke (with the cushioning),
# average of three runs. We take each time minus its 0.3 s tolerance (the quickest a good machine may be).
# Rod out = boom raise, arm roll-in, bucket roll-in; rod in = boom lower, arm roll-out, bucket roll-out.
# Hitachi starts the boom test with the bucket on the ground, so it covers only part of the boom's stroke:
# for the boom, this check is too easy to pass.
REAL_TIME = {"boom cylinder": {"out": 3.3 - 0.3, "in": 2.2 - 0.3},     # seconds for a full stroke
             "stick cylinder": {"out": 3.5 - 0.3, "in": 3.7 - 0.3},
             "bucket cylinder": {"out": 3.6 - 0.3, "in": 2.4 - 0.3}}
SPEED_STEPS = 200               # each phase's path is measured at this many steps, before the keyframes (test 6: 100)
SPEED_MARGIN = 0.05             # each phase gets 5 % more time than the limits need (frame steps; our choice)
RAMP_S = 0.4                    # test 7: seconds to speed up at the start of a dig or dump phase, and to slow down
                                # at its end (our choice)
# Our safety margins for the hydraulic cylinders (our choice, not from a standard):
ROD_OVERLAP = 0.15              # at full extension, keep at least 0.15 m of the rod inside the barrel
ROD_BOTTOM = 0.05               # at full retraction, keep the rod end 0.05 m from the barrel bottom
# The project folder is two levels above the .blend file (assets/excavator/excavator_1.blend),
# so the script works on any computer, wherever the project folder is.
if not bpy.data.filepath:
    raise RuntimeError("Open assets/excavator/excavator_1.blend first, then run this script.")
PROJECT = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "..", ".."))
REPORT_FILE = os.path.join(PROJECT, "data", "renders", "dig_swing_dump_report_test7.txt")

# ---------- 2. The rig (names read from the .blend file) ----------
arm = bpy.data.objects["Armature"]
scene = bpy.context.scene
sphere = arm.pose.bones["CO: Bucket"]      # the control sphere: the only thing we animate
cab = arm.pose.bones["Pivot Point Main"]   # turns the cab by itself: we only measure it
cr = arm.pose.bones["Bucket Main"].constraints["Copy Rotation"]   # gives the bucket its curl
# Each cylinder: (bone at the barrel's pin, barrel object, bone at the rod's pin, rod object)
CYLINDERS = {
    "boom cylinder": ("Main Arm Pivot 2", "Main Hydraulic Arm", "Main Arm Pivot 1", "Main Hydraulic Piston"),
    "stick cylinder": ("Boom Pivot 1", "Boom Hydraulic Arm", "Boom Pivot 2", "Boom Hydraulic Piston"),
    "bucket cylinder": ("Stick Pivot 1", "Stick Hydraulic Arm", "Stick Pivot 2", "Stick Hydraulic Piston"),
}
BUCKET_PARTS = ["Bucket Tray", "Bucket Side", "Bucket Front", "Bucket Liner", "Bucket Claw"]   # all follow Bucket Main
STICK_PARTS = ["Stick Arm 1", "Stick Arm 2"]                                                  # both follow Stick
rng = random.Random(SEED)

# ---------- 3. Start clean, and fix the bucket's constraint in memory ----------
scene.render.fps = FPS
scene.render.fps_base = 1
if arm.animation_data:
    arm.animation_data.action = None       # unlink keyframes from an earlier run
sphere.location = (0, 0, 0)                # sphere back to its rest place
sphere.rotation_euler = (0, 0, 0)          # and to its rest angle
old_mix = cr.mix_mode
cr.mix_mode = "AFTER"                      # "After Original": keep the bucket's own turn, add the curl on top
scene.frame_set(1)
bpy.context.view_layer.update()

# ---------- 4. Geometry at rest (world coordinates, metres) ----------
rest = arm.matrix_world @ sphere.bone.matrix_local   # rest place and axes of the sphere
rest_inv = rest.inverted()
axes = rest.to_3x3().normalized()                     # the sphere's own axes
start = rest.translation.copy()                       # the sphere's rest position
centre = arm.matrix_world @ cab.bone.head_local       # a point on the swing axis
flat = Vector((start.x - centre.x, start.y - centre.y, 0))
r0 = flat.length                                      # reach at the start
bearing0 = math.atan2(flat.y, flat.x)                 # direction of the arm at the start
left = Vector((0, 0, 1)).cross(flat.normalized())     # the machine's left-right axis
c2 = np.array([centre.x, centre.y])                   # the same directions as plain numbers, for the pit
f2 = np.array([flat.normalized().x, flat.normalized().y])
l2 = np.array([left.x, left.y])

# The ground: the lowest point of the machine at rest (the tracks), the same rule as render_gif.py.
ground_z = None
for ob in scene.objects:
    if ob.type == 'MESH' and not ob.name.startswith(("Custom Shape:", "GIF")):
        for corner in ob.bound_box:
            z = (ob.matrix_world @ Vector(corner)).z
            ground_z = z if ground_z is None else min(ground_z, z)
# Every visible part of the machine (for the check that nothing enters the truck).
MACHINE = [ob.name for ob in scene.objects
           if ob.type == 'MESH' and not ob.name.startswith(("Custom Shape:", "GIF")) and ob.visible_get()]


def soil(name, rgb):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
    return m


# A ground of 80 m x 80 m with a box-shaped pit in front of the machine (made again on every run).
def make_ground():
    old = bpy.data.objects.get("GIF Ground")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    g, b, big = ground_z, ground_z - PIT_DEPTH, 40.0
    n, fa, w = PIT_NEAR, PIT_FAR, PIT_HALF_WIDTH

    def pt(d, s, z):                                  # (distance forward, distance to the left, height) -> world
        p = c2 + f2 * d + l2 * s
        return (float(p[0]), float(p[1]), z)
    quads = [  # four ground pieces around the hole, then the pit floor and its four walls
        [(-big, -big, g), (n, -big, g), (n, big, g), (-big, big, g)],
        [(fa, -big, g), (big, -big, g), (big, big, g), (fa, big, g)],
        [(n, -big, g), (fa, -big, g), (fa, -w, g), (n, -w, g)],
        [(n, w, g), (fa, w, g), (fa, big, g), (n, big, g)],
        [(n, -w, b), (fa, -w, b), (fa, w, b), (n, w, b)],
        [(n, -w, g), (n, w, g), (n, w, b), (n, -w, b)],
        [(fa, w, g), (fa, -w, g), (fa, -w, b), (fa, w, b)],
        [(fa, -w, g), (n, -w, g), (n, -w, b), (fa, -w, b)],
        [(n, w, g), (fa, w, g), (fa, w, b), (n, w, b)],
    ]
    verts = [pt(*c) for q in quads for c in q]
    faces = [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))]
    mesh = bpy.data.meshes.new("GIF Ground")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(soil("GIF Soil", (0.15, 0.09, 0.05)))        # the ground (darker: 0.36 looked almost white)
    mesh.materials.append(soil("GIF Soil Dug", (0.07, 0.04, 0.025)))   # fresh, darker soil in the pit
    for i, poly in enumerate(mesh.polygons):
        poly.material_index = 0 if i < 4 else 1
    mesh.update()
    ground = bpy.data.objects.new("GIF Ground", mesh)
    scene.collection.objects.link(ground)


make_ground()

# The truck's own directions, as plain numbers (plan view, metres):
truck_bearing = bearing0 + math.radians(SWING_DEG)                    # the line where the swing ends
u_across = np.array([math.cos(truck_bearing), math.sin(truck_bearing)])   # from the swing axis outwards
u_along = np.array([-math.sin(truck_bearing), math.cos(truck_bearing)])   # along the truck, the way the swing goes
truck_mid = c2 + u_across * TRUCK_REACH                                # the middle of the truck body
# Three boxes: (along from, along to, across from, across to, bottom, top), heights above the ground.
# The cab is at the far end (positive "along"), so the bucket, coming from the dig side, never passes over it.
TRUCK_BOXES = {
    "body": (-BODY_LENGTH / 2, BODY_LENGTH / 2, -BODY_WIDTH / 2, BODY_WIDTH / 2, BODY_FLOOR, BODY_TOP),
    "chassis": (-BODY_LENGTH / 2, BODY_LENGTH / 2 + CAB_GAP + CAB_LENGTH, -1.15, 1.15, 0.0, BODY_FLOOR),
    "cab": (BODY_LENGTH / 2 + CAB_GAP, BODY_LENGTH / 2 + CAB_GAP + CAB_LENGTH, -BODY_WIDTH / 2, BODY_WIDTH / 2,
            BODY_FLOOR, CAB_TOP),
}
TRUCK_COLOURS = {"body": (0.55, 0.40, 0.08), "chassis": (0.04, 0.04, 0.04), "cab": (0.70, 0.70, 0.70)}


def make_truck():
    old = bpy.data.objects.get("GIF Truck")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    verts, faces, mats = [], [], []
    for k, (name, (a0, a1, s0, s1, z0, z1)) in enumerate(TRUCK_BOXES.items()):
        base = len(verts)
        for a, s, z in [(a0, s0, z0), (a1, s0, z0), (a1, s1, z0), (a0, s1, z0),
                        (a0, s0, z1), (a1, s0, z1), (a1, s1, z1), (a0, s1, z1)]:
            p = truck_mid + u_along * a + u_across * s
            verts.append((float(p[0]), float(p[1]), ground_z + z))
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            if name == "body" and f == (4, 5, 6, 7):
                continue                          # the body is open on top, so we can see the soil fall in
            faces.append(tuple(base + i for i in f))
            mats.append(k)
    mesh = bpy.data.meshes.new("GIF Truck")
    mesh.from_pydata(verts, [], faces)
    for name in TRUCK_BOXES:
        mesh.materials.append(soil("GIF Truck " + name, TRUCK_COLOURS[name]))
    for i, poly in enumerate(mesh.polygons):
        poly.material_index = mats[i]
    mesh.update()
    truck = bpy.data.objects.new("GIF Truck", mesh)
    scene.collection.objects.link(truck)


make_truck()
for old_name in ("GIF Load", "GIF Heap", "GIF Pour"):     # soil stand-ins from an earlier run
    old = bpy.data.objects.get(old_name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)


# A dome (half of an egg shape) with its flat base on its origin: a, b = half-sizes along its x and y, c = height.
def make_dome(name, a, b, c, material, rings=8, segs=32):
    verts = [(0.0, 0.0, 0.0)]                                     # the middle of the flat base
    for j in range(rings):
        e = 0.5 * math.pi * j / rings
        for i in range(segs):
            t = 2 * math.pi * i / segs
            verts.append((a * math.cos(e) * math.cos(t), b * math.cos(e) * math.sin(t), c * math.sin(e)))
    verts.append((0.0, 0.0, c))                                   # the top
    top = len(verts) - 1
    faces = [(0, 1 + (i + 1) % segs, 1 + i) for i in range(segs)]  # the flat base
    for j in range(rings - 1):
        for i in range(segs):
            p, q = 1 + j * segs + i, 1 + j * segs + (i + 1) % segs
            faces.append((p, q, q + segs, p + segs))
    last = 1 + (rings - 1) * segs
    faces += [(last + i, last + (i + 1) % segs, top) for i in range(segs)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    return ob


# A box 1 x 1 x 1 m with its origin in the middle of its bottom face (for the falling soil).
def make_box(name, material):
    verts = [(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0),
             (-0.5, -0.5, 1.0), (0.5, -0.5, 1.0), (0.5, 0.5, 1.0), (-0.5, 0.5, 1.0)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    return ob


# ---------- 5. Tools ----------
# World position from a reach change, a height change and a swing angle.
def place(d_reach, d_height, swing_deg=0):
    a = bearing0 + math.radians(swing_deg)
    r = r0 + d_reach
    return Vector((centre.x + r * math.cos(a), centre.y + r * math.sin(a), start.z + d_height))


# Put the sphere at a world position with a bucket curl; add keyframes if a frame is given.
def set_sphere(position, curl_deg, frame=None):
    sphere.location = rest_inv @ position
    curl = Matrix.Rotation(math.radians(curl_deg), 3, left)
    sphere.rotation_euler = (axes.transposed() @ curl @ axes).to_euler('XYZ', sphere.rotation_euler)
    if frame is not None:
        sphere.keyframe_insert("location", frame=frame)
        sphere.keyframe_insert("rotation_euler", frame=frame)


# Let Blender move the rig, then read what we check.
def measure():
    bpy.context.view_layer.update()
    rig = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bones = rig.pose.bones
    world = rig.matrix_world
    bucket = bones["Bucket Main"].matrix
    stick = bones["Stick"].matrix
    turn = bones[cab.name].matrix.to_3x3() @ cab.bone.matrix_local.to_3x3().inverted()
    # the bucket links: D (pin on the stick), C (joint where the cylinder pushes), B (pin on the bucket)
    d_pin = world @ bones["Bucket Arm 1"].head
    c_pin = world @ bones["Bucket Arm 2"].head
    b_pin = world @ bones["Bucket Arm 2"].tail
    hinge_axis = (world.to_3x3() @ bucket.to_3x3()).col[0].normalized()
    return {
        "pin": world @ bucket.translation,                                   # the bucket pin
        "rel": stick.to_quaternion().inverted() @ bucket.to_quaternion(),    # the bucket seen from the stick
        "cab": math.degrees(math.atan2(turn[1][0], turn[0][0])),
        "bucket_world": world @ bucket,
        "cyl": {name: ((world @ bones[p1].head) - (world @ bones[p2].head)).length
                for name, (p1, _, p2, _) in CYLINDERS.items()},
        "bend": (c_pin - d_pin).cross(b_pin - c_pin).dot(hinge_axis),        # which side the links bend to
        "link_gap": (b_pin - world @ bucket @ Vector((0, bones["Bucket Main"].length, 0))).length,
    }


# Angle in degrees between two orientations.
def angle_between(q1, q2):
    return math.degrees(2 * math.acos(min(1.0, abs(q1.dot(q2)))))


# Signed curl from rest: the turn of the bucket against the stick, about the bucket's hinge (its X axis).
def curl_of(rel):
    axis, angle = (rel_rest.inverted() @ rel).to_axis_angle()
    curl = math.degrees(angle) * (1 if axis.x >= 0 else -1)
    return (curl + 180.0) % 360.0 - 180.0    # the same turn, always written between -180 and +180 deg


# Slow in, slow out: 0 -> 0, 0.5 -> 0.5, 1 -> 1, with zero speed at both ends.
def ease(t):
    return (1 - math.cos(math.pi * t)) / 2


# The vertices of a part, in world coordinates, as an N x 3 table of numbers.
LOCAL = {}


def world_points(name):
    ob = bpy.data.objects[name]
    if name not in LOCAL:
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        LOCAL[name] = co.reshape(-1, 3)
    m = np.array(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)
    return LOCAL[name] @ m[:3, :3].T + m[:3, 3]


# How far the lowest point of some parts is above the level it may reach (negative = too low).
# Outside the pit that level is the ground; inside the pit it is the pit floor minus `cut`.
def clearance(parts, cut):
    worst = None
    for name in parts:
        p = world_points(name)
        rel = p[:, :2] - c2
        d, s = rel @ f2, rel @ l2
        in_pit = (d >= PIT_NEAR) & (d <= PIT_FAR) & (np.abs(s) <= PIT_HALF_WIDTH)
        level = np.where(in_pit, ground_z - PIT_DEPTH - cut, ground_z)
        low = float((p[:, 2] - level).min())
        worst = low if worst is None else min(worst, low)
    return worst


# Points in the truck's own directions: along, across, and height above the ground.
def truck_coords(p):
    rel = p[:, :2] - truck_mid
    return rel @ u_along, rel @ u_across, p[:, 2] - ground_z


# Over the truck: the smallest height of some parts above the top of the box under them (None = not over the truck).
def truck_gap(parts):
    worst = None
    for name in parts:
        a, s, z = truck_coords(world_points(name))
        for a0, a1, s0, s1, z0, z1 in TRUCK_BOXES.values():
            over = (a >= a0) & (a <= a1) & (s >= s0) & (s <= s1)
            if over.any():
                low = float((z[over] - z1).min())
                worst = low if worst is None else min(worst, low)
    return worst


# How many vertices of some parts are inside the truck's boxes (should be 0).
def inside_truck(parts):
    count = 0
    for name in parts:
        a, s, z = truck_coords(world_points(name))
        for a0, a1, s0, s1, z0, z1 in TRUCK_BOXES.values():
            count += int(((a > a0) & (a < a1) & (s > s0) & (s < s1) & (z > z0) & (z < z1)).sum())
    return count


# A part's real triangles in world space, as a search tree (a BVH) that can find touching triangles quickly.
def mesh_tree(name):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects[name].evaluated_get(depsgraph)
    me = ob.to_mesh()
    tree = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me.vertices],
                                [tuple(p.vertices) for p in me.polygons])
    ob.to_mesh_clear()
    return tree


# Number of touching triangle pairs between the bucket and the stick (real meshes, with modifiers).
def contacts(trees=None):
    trees = trees or {name: mesh_tree(name) for name in BUCKET_PARTS + STICK_PARTS}
    return sum(len(trees[b].overlap(trees[s])) for b in BUCKET_PARTS for s in STICK_PARTS)


# The tip line and the teeth direction (see section 1), and the teeth tip's height above the ground.
def bucket_angles(m):
    out = Vector((m["pin"].x - centre.x, m["pin"].y - centre.y, 0)).normalized()   # away from the machine

    def side_angle(v):                           # side-view angle: 0 = level towards the machine, +90 = up
        return math.degrees(math.atan2(v.z, -(v.x * out.x + v.y * out.y)))
    tip = m["bucket_world"] @ tip_in_bucket
    tooth = m["bucket_world"].to_3x3() @ tooth_in_bucket
    return side_angle(tip - m["pin"]), side_angle(tooth), tip.z - ground_z


# The lowest point of the bucket above the ground (call measure() first).
def bucket_low():
    return float(np.vstack([world_points(n) for n in BUCKET_PARTS])[:, 2].min() - ground_z)


# The curl that makes the full bucket's tip line level with the bucket pin at `target` (Newton steps).
def level_curl_at(target, curl):
    for _ in range(3):
        set_sphere(target, curl)
        curl -= bucket_angles(measure())[0] / tip_per_curl
    return curl


# ---------- 6. Rest measurements, and the rig check ----------
m0 = measure()                                  # the rig at rest
rel_rest = m0["rel"]
start_cm = (m0["pin"] - start).length * 100     # bucket pin against sphere, in cm
bend_rest = m0["bend"]
# The teeth tip: the claw vertex farthest from the bucket pin, kept in the bucket's own frame.
# The tooth direction: from the middle of the tooth's base to its tip (the tooth is 0.25 m long).
claw = world_points("Bucket Claw")
far = claw[np.argmax(np.linalg.norm(claw - np.array(m0["pin"]), axis=1))]
base = claw[np.linalg.norm(claw - far, axis=1) > 0.15].mean(axis=0)
tip_in_bucket = m0["bucket_world"].inverted() @ Vector(far.tolist())
tooth_in_bucket = (m0["bucket_world"].to_3x3().inverted() @ Vector((far - base).tolist())).normalized()
# Each cylinder's allowed length, from its barrel and rod meshes: the rod must stay inside the barrel.
stroke = {}
rig0 = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
for name, (p1, barrel, p2, rod) in CYLINDERS.items():
    a = np.array(rig0.matrix_world @ rig0.pose.bones[p1].head)
    b = np.array(rig0.matrix_world @ rig0.pose.bones[p2].head)
    u = (b - a) / np.linalg.norm(b - a)                       # along the cylinder, from the barrel pin
    barrel_along = (world_points(barrel) - a) @ u             # barrel: from its pin towards the rod pin
    rod_along = (world_points(rod) - b) @ (-u)                # rod: from its pin towards the barrel pin
    stroke[name] = (barrel_along.min() + rod_along.max() + ROD_BOTTOM,
                    barrel_along.max() + rod_along.max() - ROD_OVERLAP)
contacts_rest = contacts()
truck_tree = mesh_tree("GIF Truck")             # the truck does not move, so its triangles are read once
# Rig check: with "After Original", a swing must not twist the bucket.
set_sphere(place(0, 0, SWING_DEG), 0)           # move the sphere round by the swing angle
m1 = measure()
test_twist = angle_between(m0["rel"], m1["rel"])
set_sphere(start, 0)                            # back to rest

# 6b. The full bucket at the lift pose (tip line level): how far it hangs below its pin, and where its middle is.
set_sphere(place(LIFT[0], LIFT[1]), LIFT[2])
m_lift = measure()
bucket_pts = np.vstack([world_points(n) for n in BUCKET_PARTS])
pin_lift = np.array(m_lift["pin"])
hang = float(pin_lift[2] - bucket_pts[:, 2].min())            # from the pin down to the bucket's lowest point
low_lift = float(bucket_pts[:, 2].min() - ground_z)          # the bucket's lowest point above the ground
out_lift = (pin_lift[:2] - c2) / np.linalg.norm(pin_lift[:2] - c2)   # along the arm, away from the machine
along_arm = (bucket_pts[:, :2] - pin_lift[:2]) @ out_lift
mid_offset = float((along_arm.min() + along_arm.max()) / 2)  # middle of the bucket minus the pin, along the arm
# The bucket's size, seen from the side and from the front (for the dump and for the load in the bucket).
hinge = m_lift["bucket_world"].to_3x3().col[0].normalized()   # the bucket's hinge axis (its X axis), level
tip_lift = m_lift["bucket_world"] @ tip_in_bucket
v_tip = tip_lift - m_lift["pin"]
v_side = v_tip - hinge * v_tip.dot(hinge)                     # the pin -> teeth tip line, seen from the side
L_side = v_side.length                                        # how far the teeth tip is from the pin, from the side
across_hinge = (bucket_pts - pin_lift) @ np.array(hinge)
W_bucket = float(across_hinge.max() - across_hinge.min())     # the bucket's width
hinge_mid = float((across_hinge.max() + across_hinge.min()) / 2)

# The load in the bucket: a low dome of soil above the bucket's opening, which moves with the bucket.
# It is a stand-in (real soil comes later). Sizes are our choice, from the bucket's own size.
LOAD = (0.30 * L_side, 0.38 * W_bucket, 0.40)                 # half-length, half-width, height (metres)
to_teeth = Vector((v_side.x, v_side.y, 0.0)).normalized()     # level, from the pin towards the teeth
load_y = hinge.copy()
if to_teeth.cross(load_y).z < 0:                              # keep the dome's own z axis pointing up
    load_y = -load_y
load_z = to_teeth.cross(load_y)
load_base = m_lift["pin"] + to_teeth * (0.45 * L_side) + hinge * hinge_mid + Vector((0.0, 0.0, -0.10))
load_place = Matrix(((to_teeth.x, load_y.x, load_z.x, load_base.x),
                     (to_teeth.y, load_y.y, load_z.y, load_base.y),
                     (to_teeth.z, load_y.z, load_z.z, load_base.z),
                     (0.0, 0.0, 0.0, 1.0)))
load = make_dome("GIF Load", *LOAD, soil("GIF Soil Dug", (0.07, 0.04, 0.025)))
load.parent = arm
load.parent_type = 'BONE'
load.parent_bone = "Bucket Main"
load.matrix_parent_inverse = Matrix.Identity(4)
load.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
follow = load.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()   # where the bone holds it
load.matrix_basis = follow.inverted() @ load_place
bpy.context.view_layer.update()
load_error_cm = (load.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation
                 - load_base).length * 100
load_scale = load.scale.copy()                                # its full size (the keyframes multiply this)
# How the tip line answers the curl: try 2 deg more and see how much the tip line turns.
tl_a = bucket_angles(m_lift)[0]
set_sphere(place(LIFT[0], LIFT[1]), LIFT[2] + 2)
tl_b = bucket_angles(measure())[0]
tip_per_curl = (tl_b - tl_a) / 2                              # about +1 or -1
if abs(tip_per_curl) < 0.3:
    raise RuntimeError(f"The tip line hardly answers the curl ({tip_per_curl:+.2f} deg per deg): send me this message.")
set_sphere(start, 0)
# The end of the swing: the bucket's lowest point CLEARANCE + EXTRA above the body sides (part 1).
# Where the swing ends across the body (DUMP_REACH) is found in 7b, from where the soil falls during the dump.
LOW_TARGET = BODY_TOP + CLEARANCE + EXTRA                     # the bucket's lowest point above the ground, at the truck
DUMP_HEIGHT = (ground_z + LOW_TARGET + hang) - start.z        # height change from START, like LIFT[1]

# 6c. How far the bucket may open: open it 0.5 deg at a time until the next step would pass a limit:
# our curl limit, the bucket cylinder's shortest allowed length (plus CYL_SPARE), or the bucket links.
# The bucket cylinder joins the stick to the bucket, so its length depends only on the curl.
lift_target = place(LIFT[0], LIFT[1])
C_DUMP = float(LIFT[2])
open_limit = f"our curl limit ({curl_ok[0]:.1f} deg, 5 deg from the real end)"
while C_DUMP - 0.5 >= curl_ok[0] + 0.5:
    set_sphere(lift_target, C_DUMP - 0.5)
    m = measure()
    if m["cyl"]["bucket cylinder"] < stroke["bucket cylinder"][0] + CYL_SPARE:
        open_limit = "the bucket cylinder's shortest allowed length"
        break
    if m["bend"] * bend_rest <= 0 or m["link_gap"] > 0.02:
        open_limit = "the bucket links"
        break
    C_DUMP -= 0.5
set_sphere(lift_target, C_DUMP)
cyl_open = measure()["cyl"]["bucket cylinder"]
set_sphere(start, 0)


# ---------- 7. Random speed: draw a duration for each phase, then check that the machine can move that fast ----------
def frames_for(range_s):
    return max(1, round(rng.uniform(*range_s) * FPS))


n_reach = frames_for(REACH_S)
n_lower = frames_for(LOWER_S)
n_fill = frames_for(FILL_S)
n_curl = frames_for(CURL_S)
n_lift = frames_for(LIFT_S)
n_swing = frames_for(SWING_S)
n_open = frames_for(OPEN_S)     # drawn after the others, so seed 1 keeps the same dig and swing as part 1
n_hold = frames_for(HOLD_S)
drawn = {"reach": n_reach, "lower": n_lower, "fill": n_fill, "curl": n_curl, "lift": n_lift,
         "swing": n_swing, "dump: open": n_open}          # the drawn durations, kept for the report

# 7a. Speed limits (test 6). Rod speed = oil flow / area of the side being filled, and all moving rods share the
# pumps' oil. Every phase follows a fixed path; its duration only stretches time (Lynch and Park, Modern Robotics,
# chapter 9: a trajectory is a path plus a time scaling). So a phase that takes T seconds moves every rod T times
# slower than the same phase done in 1 second. We measure each path once, as if it took 1 second, and get the
# shortest duration that keeps every limit.
Q_REAL = REAL_PUMP_FLOW / 1000.0 / 60.0             # litres per minute -> cubic metres per second
AREA = {name: {"out": REAL_COUNT[name] * math.pi * REAL_BORE[name] ** 2 / 4,                          # full piston
               "in": REAL_COUNT[name] * math.pi * (REAL_BORE[name] ** 2 - REAL_ROD[name] ** 2) / 4}   # ring
        for name in CYLINDERS}                       # square metres, for all cylinders of that name together
LIMIT = {name: {side: Q_REAL / AREA[name][side] for side in ("out", "in")} for name in CYLINDERS}   # m/s, one rod alone


def phase_needs(lengths, extra=0.0):
    """lengths: the three cylinder lengths at equally spaced moments of one phase, from its start to its end.
    extra: another shortest duration to respect (in the swing: the cab's turning speed).
    Returns the shortest duration in seconds that keeps every limit, and the numbers behind it."""
    steps = len(lengths) - 1
    flow_top, volume = 0.0, 0.0
    travel = {name: {"out": 0.0, "in": 0.0} for name in CYLINDERS}
    for k in range(steps):
        flow = 0.0                                   # oil all rods need (m3/s), if the phase took 1 second
        for name in CYLINDERS:
            d = lengths[k + 1][name] - lengths[k][name]   # how far the rod moves in this step: + out, - in
            side = "out" if d > 0 else "in"
            travel[name][side] += abs(d)
            flow += abs(d) * steps * AREA[name][side]
        flow_top = max(flow_top, flow)
        volume += flow / steps                       # oil used in this step (m3)
    t_real, who = 0.0, ""
    for name in CYLINDERS:                           # the real machine: share of the stroke x full-stroke time
        full = stroke[name][1] - stroke[name][0]
        t = sum(travel[name][side] / full * REAL_TIME[name][side] for side in ("out", "in"))
        if t > t_real:
            t_real, who = t, name
    t_flow = flow_top / Q_REAL                       # with this duration, the top oil need = what the pumps give
    return {"t_min": max(t_flow, t_real, extra) * (1 + SPEED_MARGIN), "t_flow": t_flow, "t_real": t_real,
            "who": who, "t_volume": volume / Q_REAL, "extra": extra}


def at_least(n, range_s, t_min):
    """Keep the drawn duration n (frames) if its range starts at t_min or later. If not, move the whole range up
    so that it starts at t_min: the same width, and the same random place inside it."""
    shift = t_min - range_s[0]
    if shift <= 0:
        return n
    return max(n + math.ceil(shift * FPS), math.ceil(t_min * FPS))


def lengths_at(target, curl):                        # the three cylinder lengths for one pose of the sphere
    set_sphere(target, curl)
    return dict(measure()["cyl"])


# Test 7: timing that follows the oil.
def effort_needs(lengths):
    """lengths: the three cylinder lengths at equally spaced points along one phase's path, from its start to its
    end. tau[k] = the effort time from the start to point k: the seconds the pumps need to deliver the oil of all
    the steps so far, giving all their flow. No timing can be quicker than tau[-1]."""
    tau = [0.0]
    travel = {name: {"out": 0.0, "in": 0.0} for name in CYLINDERS}
    for k in range(len(lengths) - 1):
        oil = 0.0                                    # cubic metres of oil for this step
        for name in CYLINDERS:
            d = lengths[k + 1][name] - lengths[k][name]   # how far the rod moves in this step: + out, - in
            side = "out" if d > 0 else "in"
            travel[name][side] += abs(d)
            oil += abs(d) * AREA[name][side]
        tau.append(tau[-1] + oil / Q_REAL)
    t_real, who = 0.0, ""
    for name in CYLINDERS:                           # the real machine, as in phase_needs
        full = stroke[name][1] - stroke[name][0]
        t = sum(travel[name][side] / full * REAL_TIME[name][side] for side in ("out", "in"))
        if t > t_real:
            t_real, who = t, name
    t_effort = tau[-1]
    return {"tau": tau, "t_min": max(t_effort + min(t_effort, RAMP_S), t_real) * (1 + SPEED_MARGIN),
            "t_effort": t_effort, "t_real": t_real, "who": who, "extra": 0.0}


def pace(tau, n):
    """How far along its path (0 = start, 1 = end) a phase of n frames is at each of its frames 0 to n. The effort
    time runs at one steady rate, after a half-cosine ramp of RAMP_S at the start and before one at the end. So
    every step gets at least the time the pumps need for it, when n is at least the phase's t_min."""
    T, total = n / FPS, tau[-1]
    if total <= 0.0 or n < 2:
        return [j / n for j in range(n + 1)]
    ramp = min(RAMP_S, T / 2)

    def done(t):                                     # effort seconds done by time t, at a top rate of 1
        if t <= ramp:
            return t / 2 - ramp / (2 * math.pi) * math.sin(math.pi * t / ramp)
        if t >= T - ramp:
            return (T - ramp) - done(T - t)
        return ramp / 2 + (t - ramp)

    rate = total / (T - ramp)                        # the steady share of the pumps' flow (1 = all of it)
    steps, k, out = len(tau) - 1, 0, []
    for j in range(n + 1):
        goal = min(total, rate * done(j / FPS))
        while k < steps - 1 and tau[k + 1] < goal:
            k += 1
        span = tau[k + 1] - tau[k]
        part = min(1.0, max(0.0, (goal - tau[k]) / span)) if span > 0 else 0.0
        out.append((k + part) / steps)
    out[0], out[-1] = 0.0, 1.0
    return out


# The five dig phases: straight-line steps between the phase ends (the same path as dig_at, further down).
# Test 7: the points are evenly spaced along the line (no ease), and pace() gives the point at every frame.
START = (0.0, 0.0, 0.0)
need, SIGMA = {}, {}                                  # phase -> what it needs; phase -> point of its path at every frame
n_dig = {"reach": n_reach, "lower": n_lower, "fill": n_fill, "curl": n_curl, "lift": n_lift}
for phase, p, q, range_s in (("reach", START, REACH, REACH_S), ("lower", REACH, LOWER, LOWER_S),
                             ("fill", LOWER, FILL, FILL_S), ("curl", FILL, CURL, CURL_S),
                             ("lift", CURL, LIFT, LIFT_S)):
    lengths = []
    for k in range(SPEED_STEPS + 1):
        s = k / SPEED_STEPS
        d = [p[i] + (q[i] - p[i]) * s for i in range(3)]
        lengths.append(lengths_at(place(d[0], d[1]), d[2]))
    need[phase] = effort_needs(lengths)
    n_dig[phase] = at_least(n_dig[phase], range_s, need[phase]["t_min"])
    SIGMA[phase] = pace(need[phase]["tau"], n_dig[phase])
set_sphere(start, 0)
n_reach, n_lower, n_fill, n_curl, n_lift = (n_dig[k] for k in ("reach", "lower", "fill", "curl", "lift"))


# 7b. Plan the dump, for a swing that ends with the bucket pin r_pin metres from the swing axis.
# At every point of the opening (test 7: sigmas[k] = how far along its path, from 0 to 1): the curl (from level to
# fully open) and the pin pulled in by the stick, along a straight line, and the boom lift that keeps the bucket's
# lowest point at LOW_TARGET (Newton steps, then smoothed).
# Returns one entry per point (then the held frames), and where the falling soil lands (the teeth tip, the lowest
# edge of the opening).
def plan_dump(r_pin, c_end, sigmas):
    reach_end = r_pin - r0
    steps, need, lift = [], [], 0.0
    for k in range(1, len(sigmas)):
        e = sigmas[k]
        curl = c_end + (C_DUMP - c_end) * e
        reach = reach_end - DUMP_PULL * e
        for _ in range(3):
            set_sphere(place(reach, DUMP_HEIGHT + lift, SWING_DEG), curl)
            measure()
            lift = min(1.5, lift + LOW_TARGET - bucket_low())   # 1.5 m cap: if the arm cannot reach, the report shows it
        steps.append((reach, curl))
        need.append(max(0.0, lift))      # never lower than at the end of the swing
    # The boom only goes up during the dump: keep the largest lift needed so far. Then soften its corners
    # (an average over 5 frames), but never below what a frame needs.
    top = max(need)
    held, run = [], 0.0
    for n in need:
        run = max(run, n)
        held.append(run)
    lifts = []
    for k in range(len(steps)):
        window = held[max(0, k - 2): k + 3]
        lifts.append(max(held[k], sum(window) / len(window)))
    path = "softened"
    plan = []
    for k in range(len(steps)):
        reach, curl = steps[k]
        pos = place(reach, DUMP_HEIGHT + lifts[k], SWING_DEG)
        set_sphere(pos, curl)
        m = measure()
        tip = m["bucket_world"] @ tip_in_bucket
        _, s_tip, z_tip = truck_coords(np.array([[tip.x, tip.y, tip.z]]))
        a_b, _, _ = truck_coords(np.vstack([world_points(n) for n in BUCKET_PARTS]))
        plan.append({"pos": pos, "curl": curl, "tip_line": bucket_angles(m)[0], "lift": lifts[k],
                     "lip": (float(s_tip[0]), float(z_tip[0])), "along": float((a_b.min() + a_b.max()) / 2)})
    plan += [dict(plan[-1]) for _ in range(n_hold)]   # held fully open
    set_sphere(start, 0)
    pour = [i for i, p in enumerate(plan) if p["tip_line"] <= -POUR_TILT]
    if not pour:
        raise RuntimeError(f"The bucket never tipped {POUR_TILT:.0f} deg below level, so no soil would pour out: "
                           "send me this message.")
    first = pour[0]
    lips = [p["lip"][0] for p in plan[first:]]
    return {"plan": plan, "first": first, "s_min": min(lips), "s_max": max(lips), "top": top, "path": path}


# Where should the swing end? Move the pin across until the falling soil is centred across the body.
# First guess: a little outside the body's middle (the teeth swing towards the machine before they pour).
# Moving the pin outwards moves the falling soil outwards by about the same distance, so two corrections are enough.
# Test 7: the trial plans use SPEED_STEPS evenly spaced points of the opening's path. Then the path is measured at
# those points; its effort time gives the shortest opening, and pace() gives the point of the path at every frame.
UNIFORM = [k / SPEED_STEPS for k in range(SPEED_STEPS + 1)]
r_pin = TRUCK_REACH + 0.6
for _ in range(2):
    end_target = place(r_pin - r0, DUMP_HEIGHT, SWING_DEG)
    trial = plan_dump(r_pin, level_curl_at(end_target, LIFT[2]), UNIFORM)
    r_pin -= (trial["s_min"] + trial["s_max"]) / 2
end_target = place(r_pin - r0, DUMP_HEIGHT, SWING_DEG)
c_guess = level_curl_at(end_target, LIFT[2])
trial = plan_dump(r_pin, c_guess, UNIFORM)
lengths = [lengths_at(end_target, c_guess)] + [lengths_at(s["pos"], s["curl"]) for s in trial["plan"][:SPEED_STEPS]]
set_sphere(start, 0)
need["dump: open"] = effort_needs(lengths)
n_open = at_least(n_open, OPEN_S, need["dump: open"]["t_min"])
SIGMA["dump: open"] = pace(need["dump: open"]["tau"], n_open)
DUMP_REACH = r_pin - r0                                       # reach change from START, like LIFT[0]


# During the swing: (reach change, height change, swing angle). The swing and the reach change are eased over
# the whole swing; the boom rises in the first part (RAISE_END), so the bucket is high before it reaches the truck.
def swing_pose_t(t):                                     # t = 0 at the start of the swing, 1 at the end
    e = ease(t)                                          # slow in, slow out
    up = ease(min(1.0, t / RAISE_END))
    return (LIFT[0] + (DUMP_REACH - LIFT[0]) * e,
            LIFT[1] + (DUMP_HEIGHT - LIFT[1]) * up,
            SWING_DEG * e)


def swing_pose(frame):
    return swing_pose_t((frame - f_lift) / n_swing)


# Test 6: the swing's speeds, measured along its path before any keyframe exists (the curl is kept level with
# the same Newton steps as below). The cab may not turn faster than a Cat 336 (REAL_SWING_RPM).
lengths, cabs, curl_now = [], [], LIFT[2]
for k in range(SPEED_STEPS + 1):
    dr, dh, sw = swing_pose_t(k / SPEED_STEPS)
    target = place(dr, dh, sw)
    if k > 0:
        for _ in range(3):
            set_sphere(target, curl_now)
            curl_now -= bucket_angles(measure())[0] / tip_per_curl
    set_sphere(target, curl_now)
    m = measure()
    lengths.append(dict(m["cyl"]))
    cabs.append(m["cab"])
set_sphere(start, 0)
turn_top = max(abs(cabs[k + 1] - cabs[k]) for k in range(SPEED_STEPS)) * SPEED_STEPS   # deg/s if the swing took 1 s
need["swing"] = phase_needs(lengths, extra=turn_top / (REAL_SWING_RPM * 6.0))
n_swing = at_least(n_swing, SWING_S, need["swing"]["t_min"])

# Every duration is now final: the last frame of each phase.
f_reach = 1 + n_reach
f_lower = f_reach + n_lower
f_fill = f_lower + n_fill
f_curl = f_fill + n_curl
f_lift = f_curl + n_lift        # last frame of the dig
f_end = f_lift + n_swing        # last frame of the swing
f_raise = f_lift + max(1, round(n_swing * RAISE_END))   # the boom has finished rising
f_open = f_end + n_open         # the bucket is fully open
f_dump_end = f_open + n_hold    # last frame of the dump (and of the clip)


def swing_at(frame):
    return swing_pose(frame)[2]


# The curl that keeps the full bucket's tip line level, found before any keyframe exists (Newton steps).
level_curl = {}
curl_now = LIFT[2]
for frame in range(f_lift + 1, f_end + 1):
    dr, dh, sw = swing_pose(frame)
    target = place(dr, dh, sw)
    for _ in range(3):
        set_sphere(target, curl_now)
        curl_now -= bucket_angles(measure())[0] / tip_per_curl
    level_curl[frame] = curl_now
set_sphere(start, 0)

# The final dump plan, starting from the curl the swing really ends with (so there is no jump at frame f_end + 1).
dump = plan_dump(r_pin, level_curl[f_end], SIGMA["dump: open"])
# Test 7: check the planned opening frame by frame (its boom lift is smoothed over frames, so it can differ a little
# from the path that was measured). If a frame would need more oil than the pumps give, the opening gets more
# frames and is planned again (at most three times).
for attempt in range(3):
    prev_len, top = lengths_at(place(DUMP_REACH, DUMP_HEIGHT, SWING_DEG), level_curl[f_end]), 0.0
    for s in dump["plan"][:n_open]:
        now_len = lengths_at(s["pos"], s["curl"])
        oil = sum(abs(now_len[c] - prev_len[c]) * FPS * AREA[c]["out" if now_len[c] > prev_len[c] else "in"]
                  for c in CYLINDERS)
        top, prev_len = max(top, oil), now_len
    set_sphere(start, 0)
    if top <= Q_REAL:
        break
    n_open = math.ceil(n_open * top / Q_REAL * 1.03)
    SIGMA["dump: open"] = pace(need["dump: open"]["tau"], n_open)
    dump = plan_dump(r_pin, level_curl[f_end], SIGMA["dump: open"])
f_open = f_end + n_open         # the bucket is fully open (again here, in case the opening got more frames)
f_dump_end = f_open + n_hold    # last frame of the dump (and of the clip)
plan = dump["plan"]
f_pour = f_end + 1 + dump["first"]           # the first frame with soil falling
pour_frames = list(range(f_pour, f_dump_end + 1))


# The dig pose at any frame: straight-line steps between the phase ends (START is set in 7a). Test 7: how far along
# the line each frame is comes from pace() (SIGMA), so the move follows the oil.
dig_steps = [(1, f_reach, START, REACH, "reach"), (f_reach, f_lower, REACH, LOWER, "lower"),
             (f_lower, f_fill, LOWER, FILL, "fill"), (f_fill, f_curl, FILL, CURL, "curl"),
             (f_curl, f_lift, CURL, LIFT, "lift")]


def dig_at(frame):
    for a, b, p, q, phase in dig_steps:
        if frame <= b:
            s = SIGMA[phase][frame - a]
            return tuple(p[i] + (q[i] - p[i]) * s for i in range(3))
    return LIFT


def designed(frame):                             # (target position, designed curl) at any frame
    if frame <= f_lift:
        d_reach, d_height, curl = dig_at(frame)
        return place(d_reach, d_height), curl
    if frame <= f_end:
        dr, dh, sw = swing_pose(frame)
        return place(dr, dh, sw), level_curl[frame]
    p = plan[frame - f_end - 1]
    return p["pos"], p["curl"]


def cab_designed(frame):                         # the cab angle we expect at any frame
    if frame <= f_lift:
        return 0.0
    return swing_at(frame) if frame <= f_end else float(SWING_DEG)


# ---------- 8. Keyframes: one key at every frame ----------
for frame in range(1, f_dump_end + 1):
    target, curl = designed(frame)
    set_sphere(target, curl, frame=frame)
scene.frame_start = 1
scene.frame_end = f_dump_end
scene["dig_swing_keys"] = [1, f_reach, f_lower, f_fill, f_curl, f_lift, f_raise, f_end,
                           f_pour, f_open, f_dump_end]   # render_gif.py previews these


# 8b. The soil stand-ins. Their sizes change so that their VOLUME changes steadily (volume goes with size cubed).
def truck_point(along, across, height):          # truck directions -> world position
    p = truck_mid + u_along * along + u_across * across
    return Vector((float(p[0]), float(p[1]), ground_z + height))


def key_size(ob, frame, size, full=None):
    full = full if full is not None else Vector((1.0, 1.0, 1.0))
    ob.scale = Vector((full.x * size, full.y * size, full.z * size))
    ob.keyframe_insert("scale", frame=frame)


# The load in the bucket: none until the bucket enters the soil, it fills during the fill and the curl,
# and it leaves during the pour.
key_size(load, 1, 0.0, load_scale)
key_size(load, f_lower, 0.0, load_scale)
for frame in range(f_lower + 1, f_curl + 1):
    key_size(load, frame, ((frame - f_lower) / (f_curl - f_lower)) ** (1 / 3), load_scale)
key_size(load, f_pour - 1, 1.0, load_scale)
n_pour = len(pour_frames)
for i, frame in enumerate(pour_frames):
    key_size(load, frame, (1 - (i + 1) / n_pour) ** (1 / 3), load_scale)

# The heap in the truck: on the body floor, under the middle of where the soil falls; it grows as the load leaves.
s_lo, s_hi = dump["s_min"], dump["s_max"]
heap_across = min(BODY_WIDTH / 2 - 0.10, (s_hi - s_lo) / 2 + 0.15)
heap_along_mid = float(np.mean([plan[f - f_end - 1]["along"] for f in pour_frames]))
heap_across_mid = (s_lo + s_hi) / 2
heap = make_dome("GIF Heap", HEAP_ALONG, heap_across, HEAP_HEIGHT, soil("GIF Soil Dug", (0.07, 0.04, 0.025)))
heap.location = truck_point(heap_along_mid, heap_across_mid, BODY_FLOOR + 0.01)   # 1 cm above the floor, so the two faces do not flicker
heap.rotation_euler = (0.0, 0.0, truck_bearing + math.pi / 2)    # its own x axis along the truck
key_size(heap, 1, 0.0)
key_size(heap, f_pour - 1, 0.0)
heap_size = {}
for i, frame in enumerate(pour_frames):
    heap_size[frame] = ((i + 1) / n_pour) ** (1 / 3)
    key_size(heap, frame, heap_size[frame])

# The falling soil: a curtain from the teeth tip (the lowest edge of the opening) down to the heap.
stream = make_box("GIF Pour", soil("GIF Soil Dug", (0.07, 0.04, 0.025)))
stream.rotation_euler = (0.0, 0.0, truck_bearing)   # its own x axis across the truck, y along it
stream_width = 0.7 * W_bucket


def heap_top(across, size):                       # the heap's height under a point, at a given size
    r = (across - heap_across_mid) / max(1e-6, heap_across * size)
    return BODY_FLOOR + 0.01 + HEAP_HEIGHT * size * math.sqrt(max(0.0, 1 - r * r))


stream.location = truck_point(0.0, 0.0, BODY_FLOOR)
stream.scale = (0.0, 0.0, 0.0)
stream.keyframe_insert("location", frame=1)
stream.keyframe_insert("scale", frame=1)
stream.keyframe_insert("location", frame=f_pour - 1)
stream.keyframe_insert("scale", frame=f_pour - 1)
for frame in pour_frames[:-1]:
    p = plan[frame - f_end - 1]
    lip_across, lip_height = p["lip"]
    bottom = heap_top(lip_across, heap_size[frame])
    stream.location = truck_point(p["along"], lip_across, bottom)
    stream.scale = (STREAM_THICK, stream_width, max(0.0, lip_height - bottom))
    stream.keyframe_insert("location", frame=frame)
    stream.keyframe_insert("scale", frame=frame)
stream.scale = (0.0, 0.0, 0.0)                    # the bucket is empty at the last frame
stream.keyframe_insert("scale", frame=f_dump_end)

# ---------- 9. Checks ----------
# 9a. At EVERY frame: reach gap, curl range, cylinder strokes, bucket links, ground and pit, truck;
# during the dump also: no swing, where the soil falls, and how high the bucket is above the sides.
worst = {"gap": (0.0, 1), "curl_min": (0.0, 1), "curl_max": (0.0, 1),
         "bucket_ground": (9.0, 1), "stick_ground": (9.0, 1), "link_gap": (0.0, 1),
         "tip_drop": (0.0, f_fill), "tip_level": (0.0, f_curl), "truck_gap": (9.0, 0),
         "dump_swing": (0.0, f_end), "pour_low": (9.0, f_pour), "pour_high": (-9.0, f_pour),
         "step": (0.0, 2), "curl_step": (0.0, 2), "swing_speed": (0.0, 2)}
# Part 3: mesh contacts at every frame, and what can happen between two frames.
contact_frames = {"bucket-stick": [], "bucket and stick - truck": [], "machine inside truck": [], "load - stick": []}
cyl_speed = {name: (0.0, 2) for name in CYLINDERS}   # fastest rod movement (m/s) and its frame
# Speed checks (tests 5 and 6): the fastest rod-out and rod-in speeds, the oil that all rods need together, and,
# for each phase, how far each rod moved (for the real machine's cycle times). The limits are AREA and LIMIT (7a).
rod_out = {name: (0.0, 2) for name in CYLINDERS}     # fastest rod-out speed (m/s) and its frame
rod_in = {name: (0.0, 2) for name in CYLINDERS}      # fastest rod-in speed (m/s) and its frame
over_rod = {name: {} for name in CYLINDERS}          # phase -> frames over that rod's own limit
oil_top = (0.0, 2, {})                               # most oil needed at one frame (m3/s), its frame, per cylinder
over_oil = {}                                        # phase -> frames over the pumps' flow
oil_volume = {}                                      # phase -> oil used (m3)
moved = {}                                           # phase -> cylinder -> metres moved out and in


def phase_of(frame):
    """The phase a frame belongs to (the speed at a frame is the move from the frame before it)."""
    for last, name in ((f_reach, "reach"), (f_lower, "lower"), (f_fill, "fill"), (f_curl, "curl"),
                       (f_lift, "lift"), (f_end, "swing"), (f_open, "dump: open"), (f_dump_end, "dump: hold")):
        if frame <= last:
            return name
    return "after the clip"


prev = None                                          # the previous frame's numbers
pour_seen = {"s_min": 9.0, "s_max": -9.0, "a_min": 9.0, "a_max": -9.0}   # where the falling soil is (truck directions)
highest_tip = None               # during the curl: the highest tip line so far
cyl_seen = {name: [9.0, 0.0] for name in CYLINDERS}
link_flips = []
for frame in range(1, f_dump_end + 1):
    scene.frame_set(frame)
    m = measure()
    target, _ = designed(frame)
    gap = (m["pin"] - target).length * 100
    curl = curl_of(m["rel"])
    if gap > worst["gap"][0]:
        worst["gap"] = (gap, frame)
    if curl < worst["curl_min"][0]:
        worst["curl_min"] = (curl, frame)
    if curl > worst["curl_max"][0]:
        worst["curl_max"] = (curl, frame)
    for name, length in m["cyl"].items():
        cyl_seen[name] = [min(cyl_seen[name][0], length), max(cyl_seen[name][1], length)]
    if m["bend"] * bend_rest <= 0:
        link_flips.append(frame)
    if m["link_gap"] * 100 > worst["link_gap"][0]:
        worst["link_gap"] = (m["link_gap"] * 100, frame)
    gb = clearance(BUCKET_PARTS, CUT)
    gs = clearance(STICK_PARTS, 0.0)
    if gb < worst["bucket_ground"][0]:
        worst["bucket_ground"] = (gb, frame)
    if gs < worst["stick_ground"][0]:
        worst["stick_ground"] = (gs, frame)
    gt = truck_gap(BUCKET_PARTS + STICK_PARTS)       # None while the bucket and the stick are not over the truck
    if gt is not None and gt < worst["truck_gap"][0]:
        worst["truck_gap"] = (gt, frame)
    # Real triangles touching, at every frame (part 3).
    trees = {name: mesh_tree(name) for name in BUCKET_PARTS + STICK_PARTS}
    if contacts(trees) > contacts_rest:
        contact_frames["bucket-stick"].append(frame)
    if sum(len(tree.overlap(truck_tree)) for tree in trees.values()) > 0:
        contact_frames["bucket and stick - truck"].append(frame)
    if inside_truck(MACHINE) > 0:
        contact_frames["machine inside truck"].append(frame)
    load_size = load.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.to_scale()
    if min(load_size) > 1e-3:                        # only while the load can be seen
        load_tree = mesh_tree("GIF Load")
        if sum(len(load_tree.overlap(trees[name])) for name in STICK_PARTS) > 0:
            contact_frames["load - stick"].append(frame)
    # Between this frame and the previous one (part 3).
    pts_now = np.vstack([world_points(name) for name in BUCKET_PARTS + STICK_PARTS])
    if prev is not None:
        step = float(np.linalg.norm(pts_now - prev["pts"], axis=1).max())
        if step > worst["step"][0]:
            worst["step"] = (step, frame)
        if abs(curl - prev["curl"]) > worst["curl_step"][0]:
            worst["curl_step"] = (abs(curl - prev["curl"]), frame)
        turn_speed = abs(m["cab"] - prev["cab"]) * FPS        # degrees per second
        if turn_speed > worst["swing_speed"][0]:
            worst["swing_speed"] = (turn_speed, frame)
        ph = phase_of(frame)
        oil, parts = 0.0, {}
        sides = moved.setdefault(ph, {c: {"out": 0.0, "in": 0.0} for c in CYLINDERS})
        for name, length in m["cyl"].items():
            speed = abs(length - prev["cyl"][name]) * FPS        # metres per second
            if speed > cyl_speed[name][0]:
                cyl_speed[name] = (speed, frame)
            signed = (length - prev["cyl"][name]) * FPS          # + the rod comes out, - the rod goes in
            side = "out" if signed > 0 else "in"
            if signed > rod_out[name][0]:
                rod_out[name] = (signed, frame)
            if -signed > rod_in[name][0]:
                rod_in[name] = (-signed, frame)
            if speed > LIMIT[name][side]:
                over_rod[name][ph] = over_rod[name].get(ph, 0) + 1
            parts[name] = speed * AREA[name][side]               # oil this rod needs, cubic metres per second
            oil += parts[name]
            sides[name][side] += speed / FPS                     # metres moved in this frame
        if oil > oil_top[0]:
            oil_top = (oil, frame, parts)
        if oil > Q_REAL:
            over_oil[ph] = over_oil.get(ph, 0) + 1
        oil_volume[ph] = oil_volume.get(ph, 0.0) + oil / FPS
    prev = {"pts": pts_now, "curl": curl, "cab": m["cab"], "cyl": dict(m["cyl"])}
    if f_fill <= frame <= f_curl:                # full bucket closing: its tip line may only go up
        tl = bucket_angles(m)[0]
        highest_tip = tl if highest_tip is None else max(highest_tip, tl)
        if highest_tip - tl > worst["tip_drop"][0]:
            worst["tip_drop"] = (highest_tip - tl, frame)
    if f_curl <= frame <= f_end:                 # lift and swing: the tip line must stay level
        tl = bucket_angles(m)[0]
        if abs(tl) > abs(worst["tip_level"][0]):
            worst["tip_level"] = (tl, frame)
    if frame > f_end:                            # the dump: the cab must not swing
        turn = abs((m["cab"] - m0["cab"]) - SWING_DEG)
        if turn > worst["dump_swing"][0]:
            worst["dump_swing"] = (turn, frame)
    if f_pour <= frame < f_dump_end:             # soil falling: from the teeth tip, straight down
        tip = m["bucket_world"] @ tip_in_bucket
        _, s_tip, _ = truck_coords(np.array([[tip.x, tip.y, tip.z]]))
        a_b, _, _ = truck_coords(np.vstack([world_points(n) for n in BUCKET_PARTS]))
        a_mid = float((a_b.min() + a_b.max()) / 2)
        pour_seen["s_min"] = min(pour_seen["s_min"], float(s_tip[0]))
        pour_seen["s_max"] = max(pour_seen["s_max"], float(s_tip[0]))
        pour_seen["a_min"] = min(pour_seen["a_min"], a_mid - stream_width / 2)
        pour_seen["a_max"] = max(pour_seen["a_max"], a_mid + stream_width / 2)
        low = bucket_low() - BODY_TOP            # the bucket's lowest point above the body sides
        if low < worst["pour_low"][0]:
            worst["pour_low"] = (low, frame)
        if low > worst["pour_high"][0]:
            worst["pour_high"] = (low, frame)

every_frame = []
ok = worst["gap"][0] < 2
every_frame.append(f"IK reach: largest gap {worst['gap'][0]:.1f} cm at frame {worst['gap'][1]}" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = ok
ok = curl_ok[0] <= worst["curl_min"][0] and worst["curl_max"][0] <= curl_ok[1]
every_frame.append(f"Bucket curl from rest: {worst['curl_min'][0]:.1f} (frame {worst['curl_min'][1]}) to "
                   f"{worst['curl_max'][0]:.1f} deg (frame {worst['curl_max'][1]}); allowed {curl_ok[0]:.1f} to {curl_ok[1]:.1f}"
                   + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
for name, (lo, hi) in cyl_seen.items():
    ok = stroke[name][0] <= lo and hi <= stroke[name][1]
    every_frame.append(f"{name}: length {lo:.2f} to {hi:.2f} m; the rod stays in the barrel from "
                       f"{stroke[name][0]:.2f} to {stroke[name][1]:.2f} m" + (" -> OK" if ok else " -> PROBLEM"))
    all_ok = all_ok and ok
ok = not link_flips and worst["link_gap"][0] < 2
every_frame.append(f"Bucket links: bend side flipped at {len(link_flips)} frames"
                   + (f" (first {link_flips[0]})" if link_flips else "")
                   + f"; largest gap at the bucket's link pin {worst['link_gap'][0]:.1f} cm" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = worst["bucket_ground"][0] > -0.02
every_frame.append(f"Bucket against the ground (and {CUT:.2f} m under the pit floor): smallest clearance "
                   f"{worst['bucket_ground'][0]:.2f} m at frame {worst['bucket_ground'][1]}" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = worst["stick_ground"][0] > -0.02
every_frame.append(f"Stick against the ground and the pit floor: smallest clearance "
                   f"{worst['stick_ground'][0]:.2f} m at frame {worst['stick_ground'][1]}" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = worst["tip_drop"][0] <= 1.0
every_frame.append(f"Curl (frames {f_fill}-{f_curl}): the full bucket's tip line went back down by at most "
                   f"{worst['tip_drop'][0]:.1f} deg (frame {worst['tip_drop'][1]}); allowed 1" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = abs(worst["tip_level"][0]) <= TIP_LINE_TOLERANCE
every_frame.append(f"Lift and swing (frames {f_curl}-{f_end}): tip line furthest from level {worst['tip_level'][0]:+.1f} deg "
                   f"at frame {worst['tip_level'][1]}; allowed +/-{TIP_LINE_TOLERANCE:.0f}" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
if worst["truck_gap"][1] == 0:
    ok = False
    every_frame.append("Bucket and stick over the truck: they never came over the truck -> PROBLEM")
else:
    ok = worst["truck_gap"][0] >= CLEARANCE
    every_frame.append(f"Bucket and stick over the truck: smallest height above the box under them "
                       f"{worst['truck_gap'][0]:.2f} m at frame {worst['truck_gap'][1]}; needed {CLEARANCE:.2f}"
                       + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = worst["dump_swing"][0] <= 0.5
every_frame.append(f"No swing during the dump (frames {f_end + 1}-{f_dump_end}): the cab moved at most "
                   f"{worst['dump_swing'][0]:.2f} deg from {SWING_DEG} deg; allowed 0.5" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
s_room = BODY_WIDTH / 2 - POUR_MARGIN
a_room = BODY_LENGTH / 2 - POUR_MARGIN
ok = (-s_room <= pour_seen["s_min"] and pour_seen["s_max"] <= s_room
      and -a_room <= pour_seen["a_min"] and pour_seen["a_max"] <= a_room)
every_frame.append(f"Falling soil (frames {f_pour}-{f_dump_end - 1}): across {pour_seen['s_min']:+.2f} to "
                   f"{pour_seen['s_max']:+.2f} m, along {pour_seen['a_min']:+.2f} to {pour_seen['a_max']:+.2f} m "
                   f"from the middle of the body; allowed across +/-{s_room:.2f}, along +/-{a_room:.2f}"
                   + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
ok = CLEARANCE <= worst["pour_low"][0] and worst["pour_high"][0] <= POUR_HIGH
every_frame.append(f"Bucket while the soil falls: its lowest point {worst['pour_low'][0]:.2f} m (frame "
                   f"{worst['pour_low'][1]}) to {worst['pour_high'][0]:.2f} m (frame {worst['pour_high'][1]}) above "
                   f"the body sides; allowed {CLEARANCE:.2f} to {POUR_HIGH:.2f}" + (" -> OK" if ok else " -> PROBLEM"))
all_ok = all_ok and ok
# Part 3: real triangles at every frame.
for name, frames in contact_frames.items():
    ok = not frames
    all_ok = all_ok and ok
    every_frame.append(f"Mesh contact, {name}: {len(frames)} of {f_dump_end} frames"
                       + (f" (first {frames[0]}, last {frames[-1]})" if frames else "") + "; allowed 0"
                       + (" -> OK" if ok else " -> PROBLEM"))
# Part 3: between two frames.
gap_min = worst["truck_gap"][0]
ok = worst["step"][0] < gap_min
all_ok = all_ok and ok
every_frame.append(f"Between frames: the largest move of a bucket or stick vertex in one frame is "
                   f"{worst['step'][0] * 100:.1f} cm (frame {worst['step'][1]}); smallest clearance to the truck "
                   f"{gap_min * 100:.0f} cm, so nothing can pass through the truck unseen between frames"
                   + (" -> OK" if ok else " -> PROBLEM"))
ok = worst["curl_step"][0] < CURL_MARGIN
all_ok = all_ok and ok
every_frame.append(f"Between frames: the largest change of curl in one frame is {worst['curl_step'][0]:.2f} deg "
                   f"(frame {worst['curl_step'][1]}); our curl margin is {CURL_MARGIN:.0f} deg, so the bucket cannot "
                   "reach its real limits between frames" + (" -> OK" if ok else " -> PROBLEM"))
real_speed = REAL_SWING_RPM * 6.0                    # rpm -> degrees per second
ok = worst["swing_speed"][0] <= real_speed
all_ok = all_ok and ok
every_frame.append(f"Swing speed: top {worst['swing_speed'][0]:.1f} deg/s (frame {worst['swing_speed'][1]}); a Cat 336 "
                   f"swings at {real_speed:.1f} deg/s ({REAL_SWING_RPM} rpm, its data sheet)" + (" -> OK" if ok else " -> PROBLEM"))
LPM = 60000.0                                        # cubic metres per second -> litres per minute
oil, frame, parts = oil_top                          # speed checks (test 6): the oil all moving rods need
ok = oil <= Q_REAL * 1.001                           # 0.1 % for rounding
all_ok = all_ok and ok
where = ", ".join(f"{ph} {k}" for ph, k in over_oil.items())
every_frame.append(f"Oil flow: all moving rods together need at most {oil * LPM:.0f} L/min (frame {frame}, "
                   f"{phase_of(frame)}: " + ", ".join(f"{name.split()[0]} {q * LPM:.0f}" for name, q in parts.items())
                   + f"); a Cat 336's pumps give {REAL_PUMP_FLOW:.0f} L/min"
                   + (" -> OK" if ok else f" -> PROBLEM ({oil / Q_REAL:.1f} times; frames over it: {where})"))
for name in CYLINDERS:                               # each rod alone (the oil check above covers this too)
    (v_out, f_out), (v_in, f_in) = rod_out[name], rod_in[name]
    lim = LIMIT[name]
    ok = v_out <= lim["out"] * 1.001 and v_in <= lim["in"] * 1.001
    all_ok = all_ok and ok
    where = ", ".join(f"{ph} {k}" for ph, k in over_rod[name].items())
    every_frame.append(f"Rod speed, {name}: out {v_out:.2f} m/s (frame {f_out}, {phase_of(f_out)}), in {v_in:.2f} m/s "
                       f"(frame {f_in}, {phase_of(f_in)}); with all the oil it could reach {lim['out']:.2f} out and "
                       f"{lim['in']:.2f} in ({REAL_COUNT[name]} x {REAL_BORE[name] * 1000:.0f} mm bore, "
                       f"{REAL_ROD[name] * 1000:.0f} mm rod)"
                       + (" -> OK" if ok else f" -> PROBLEM (frames over it: {where})"))
# Second check (test 6): a real machine's full-lever cycle times, for the share of each stroke that a phase uses.
used_s = {"reach": n_reach / FPS, "lower": n_lower / FPS, "fill": n_fill / FPS, "curl": n_curl / FPS,
          "lift": n_lift / FPS, "swing": n_swing / FPS, "dump: open": n_open / FPS, "dump: hold": n_hold / FPS}
real_need = {}                                       # phase -> (seconds the real machine needs, which cylinder)
for ph, sides in moved.items():
    for name, travel in sides.items():
        full = stroke[name][1] - stroke[name][0]
        t = sum(travel[side] / full * REAL_TIME[name][side] for side in ("out", "in"))
        if t > real_need.get(ph, (0.0, ""))[0]:
            real_need[ph] = (t, name)
tight = min(((used_s[ph] / t, ph, t, who) for ph, (t, who) in real_need.items() if t > 0), default=None)
ok = tight is None or tight[0] >= 0.999
all_ok = all_ok and ok
every_frame.append("Real machine (Hitachi ZX330-3, 33 t, full lever, empty bucket): no phase is quicker than that "
                   "machine for the same share of each cylinder's stroke"
                   + (f"; closest: {tight[1]} {used_s[tight[1]]:.2f} s against {tight[2]:.2f} s ({tight[3]})"
                      if tight else "") + (" -> OK" if ok else " -> PROBLEM"))
real_lines = []
for name in CYLINDERS:
    lo, hi = cyl_seen[name]
    real = (f"; a Cat 336 {name} has a {REAL_STROKE[name]:.2f} m stroke" if name in REAL_STROKE else "")
    real_lines.append(f"{name}: used {hi - lo:.2f} m of a {stroke[name][1] - stroke[name][0]:.2f} m allowed stroke{real}; "
                      f"fastest rod speed {cyl_speed[name][0]:.2f} m/s (frame {cyl_speed[name][1]})")
# What our slow-in, slow-out timing costs (test 6): the oil a phase uses, divided by the pumps' flow, is the least
# time that any timing could need (all 558 L/min used all the time).
for ph in ("reach", "lower", "fill", "curl", "lift", "swing", "dump: open"):
    if ph in oil_volume:
        real_lines.append(f"{ph}: takes {used_s[ph]:.2f} s; the oil it uses ({oil_volume[ph] * 1000:.0f} L) needs at "
                          f"least {oil_volume[ph] / Q_REAL:.2f} s from the pumps; on average it uses "
                          f"{oil_volume[ph] / Q_REAL / used_s[ph] * 100:.0f} % of the pumps' flow")

# 9b. Key frames: target reached, cab angle, signed curl, tip line, teeth, teeth height, bucket-stick contact, twist.
checks = [(f_reach, "arm out, bucket open"),
          (f_lower, "teeth at the far end of the pit"),
          (f_fill, "end of the fill"),
          (f_curl, "bucket closed, tip line level"),
          (f_lift, "lifted, swing starts"),
          (f_raise, "boom raised, still swinging"),
          (f_end, "end of swing, above the truck"),
          (f_pour, "the soil starts to fall"),
          (f_open, "bucket fully open"),
          (f_dump_end, "end of the dump, bucket empty")]
results = []
for frame, name in checks:
    scene.frame_set(frame)
    m = measure()
    target, curl_expected = designed(frame)
    cab_expected = cab_designed(frame)
    miss_cm = (m["pin"] - target).length * 100
    cab_now = m["cab"] - m0["cab"]
    curl_now = curl_of(m["rel"])
    tip_deg, teeth_deg, tip_h = bucket_angles(m)
    touch = contacts()
    ok = (miss_cm < 2 and abs(cab_now - cab_expected) < 2 and abs(curl_now - curl_expected) < 3
          and touch <= contacts_rest)
    all_ok = all_ok and ok
    results.append(f"frame {frame} ({name}): misses sphere by {miss_cm:.1f} cm; cab {cab_now:.1f} deg "
                   f"(expected {cab_expected:.1f}); curl {curl_now:.1f} deg (expected {curl_expected:.1f}); "
                   f"tip line {tip_deg:+.0f} deg, teeth {teeth_deg:+.0f} deg; teeth tip {tip_h:+.2f} m from the ground; "
                   f"bucket-stick contacts {touch} (at rest {contacts_rest})"
                   + (" -> OK" if ok else " -> PROBLEM"))

# 9c. The truck: nothing of the machine inside it (at the start, when the boom is up, at the end of the swing,
# when the bucket is fully open, at the end of the dump), and at the end of the swing the bucket over the body,
# at the planned height.
truck_results = []
for frame in (1, f_raise, f_end, f_open, f_dump_end):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    n_in = inside_truck(MACHINE)
    ok = n_in == 0
    all_ok = all_ok and ok
    truck_results.append(f"frame {frame}: machine vertices inside the truck {n_in}" + (" -> OK" if ok else " -> PROBLEM"))
scene.frame_set(f_end)
bpy.context.view_layer.update()
a, s, z = truck_coords(np.vstack([world_points(n) for n in BUCKET_PARTS]))
mid_along, mid_across = float((a.min() + a.max()) / 2), float((s.min() + s.max()) / 2)
above_sides = float(z.min()) - BODY_TOP
# Part 2 rule: the closed bucket arrives over the body, with its middle at least 0.5 m inside the walls and ends
# (in part 1 it was over the middle; now the falling soil is centred instead, see 7b).
ok = abs(mid_across) <= BODY_WIDTH / 2 - 0.5 and abs(mid_along) <= BODY_LENGTH / 2 - 0.5
all_ok = all_ok and ok
truck_results.append(f"frame {f_end}: middle of the bucket along {mid_along:+.2f} m, across {mid_across:+.2f} m from "
                     f"the middle of the body; allowed along +/-{BODY_LENGTH / 2 - 0.5:.2f}, across "
                     f"+/-{BODY_WIDTH / 2 - 0.5:.2f}" + (" -> OK" if ok else " -> PROBLEM"))
ok = CLEARANCE <= above_sides <= CLEARANCE + EXTRA + 0.20
all_ok = all_ok and ok
truck_results.append(f"frame {f_end}: bucket's lowest point {above_sides:.2f} m above the body sides "
                     f"(planned {CLEARANCE + EXTRA:.2f}; allowed {CLEARANCE:.2f} to {CLEARANCE + EXTRA + 0.20:.2f})"
                     + (" -> OK" if ok else " -> PROBLEM"))
scene.frame_set(1)
all_ok = all_ok and start_cm < 2 and test_twist < 3


# ---------- 10. Report: a text inside Blender, and the same text in REPORT_FILE ----------
def sec(n):
    return n / FPS


# Test 6: the shortest time each phase needs (measured in 7a, before any keyframe), and the time we used.
RANGES = {"reach": REACH_S, "lower": LOWER_S, "fill": FILL_S, "curl": CURL_S, "lift": LIFT_S,
          "swing": SWING_S, "dump: open": OPEN_S}
FINAL = {"reach": n_reach, "lower": n_lower, "fill": n_fill, "curl": n_curl, "lift": n_lift,
         "swing": n_swing, "dump: open": n_open}
need_lines = []
for ph in RANGES:
    nd, (lo, hi) = need[ph], RANGES[ph]
    if nd["t_min"] > lo:
        moved_text = f"our range {lo:.1f}-{hi:.1f} s moved up to {nd['t_min']:.2f}-{nd['t_min'] + hi - lo:.2f} s"
    else:
        moved_text = f"our range {lo:.1f}-{hi:.1f} s kept"
    extra = f"; cab turning speed {nd['extra']:.2f} s" if nd["extra"] else ""
    how = (f"effort {nd['t_effort']:.2f} s + one {RAMP_S:.1f} s ramp" if "tau" in nd
           else f"slow in, slow out: oil {nd['t_flow']:.2f} s")
    need_lines.append(f"{ph}: needs {nd['t_min']:.2f} s ({how}; real machine {nd['t_real']:.2f} s, "
                      f"{nd['who'] or 'no cylinder moves'}{extra}; plus {SPEED_MARGIN * 100:.0f} %); {moved_text}; "
                      f"drawn {sec(drawn[ph]):.2f} s, used {sec(FINAL[ph]):.2f} s")

ok = load_error_cm < 2
all_ok = all_ok and ok
load_line = (f"Load in the bucket (object 'GIF Load', follows the bucket): placed {load_error_cm:.1f} cm from where we "
             f"asked; dome {2 * LOAD[0]:.2f} x {2 * LOAD[1]:.2f} m, {LOAD[2]:.2f} m high"
             + (" -> OK" if ok else " -> PROBLEM"))
heap_volume = 2 / 3 * math.pi * HEAP_ALONG * heap_across * HEAP_HEIGHT
lift_used = max(p["lift"] for p in plan)

report = [
    f"DIG, SWING AND DUMP INTO THE TRUCK - TEST 7 (timing that follows the oil: the dig and the opening as fast as the pumps allow, with smooth starts and stops) - seed {SEED}, {FPS} fps, {f_dump_end} frames "
    f"({sec(f_dump_end):.2f} s)",
    f"Rig fix in memory: Copy Rotation on Bucket Main, mix {old_mix} -> {cr.mix_mode} (file not saved)",
    f"World points: sphere at rest ({start.x:.2f}, {start.y:.2f}, {start.z:.2f}), "
    f"swing axis point ({centre.x:.2f}, {centre.y:.2f}, {centre.z:.2f}); reach {r0:.2f} m",
    f"Ground z = {ground_z:.2f} m; pit {PIT_NEAR}-{PIT_FAR} m in front of the swing axis, "
    f"{2 * PIT_HALF_WIDTH:.1f} m wide, {PIT_DEPTH} m deep (object 'GIF Ground', in memory)",
    f"Start: bucket pin {start_cm:.1f} cm from the sphere" + (" -> OK" if start_cm < 2 else " -> PROBLEM"),
    f"Rig check: sphere moved {SWING_DEG} deg round -> cab turned {m1['cab'] - m0['cab']:.1f} deg, "
    f"bucket twisted {test_twist:.1f} deg against the stick" + (" -> OK" if test_twist < 3 else " -> PROBLEM"),
    "",
    f"Dig: reach {sec(n_reach):.2f} s + lower {sec(n_lower):.2f} s + fill {sec(n_fill):.2f} s"
    f" + curl {sec(n_curl):.2f} s + lift {sec(n_lift):.2f} s = {sec(n_reach + n_lower + n_fill + n_curl + n_lift):.2f} s",
    f"Swing: {SWING_DEG} deg in {sec(n_swing):.2f} s (average {abs(SWING_DEG) / sec(n_swing):.1f} deg/s,"
    f" top {math.pi / 2 * abs(SWING_DEG) / sec(n_swing):.1f} deg/s); the boom finishes rising at frame {f_raise}",
    f"Dump: the bucket opens in {sec(n_open):.2f} s and stays open {sec(n_hold):.2f} s; soil falls from frame "
    f"{f_pour} to frame {f_dump_end - 1} ({sec(f_dump_end - f_pour):.2f} s)",
    "",
    "Shortest time each phase needs, measured along its path before the keyframes (oil: Cat 336; real machine: "
    "Hitachi ZX330-3), and the time used. Test 7: the dig and the opening follow the oil; the swing keeps slow in, "
    "slow out",
] + need_lines + [
    "",
    f"Truck (object 'GIF Truck', in memory): body middle {TRUCK_REACH:.1f} m from the swing axis, body "
    f"{BODY_LENGTH:.1f} x {BODY_WIDTH:.1f} m, floor {BODY_FLOOR:.2f} m, sides {BODY_TOP:.2f} m, cab {CAB_TOP:.2f} m",
    f"Full bucket at the lift pose: lowest point {low_lift:.2f} m above the ground, {hang:.2f} m below its pin; "
    f"its middle is {mid_offset:+.2f} m from the pin along the arm; tip line turns {tip_per_curl:+.2f} deg per deg of curl",
    f"Bucket size: teeth tip {L_side:.2f} m from the pin (seen from the side); width {W_bucket:.2f} m",
    f"End of swing (designed): pin {r0 + DUMP_REACH:.2f} m from the swing axis and {start.z + DUMP_HEIGHT - ground_z:.2f} m "
    f"above the ground (lift pose: {r0 + LIFT[0]:.2f} m and {start.z + LIFT[1] - ground_z:.2f} m); chosen so the "
    f"falling soil is centred (body middle {TRUCK_REACH:.2f} m)",
    f"Curl that keeps the tip line level during the swing: {min(level_curl.values()):.1f} to {max(level_curl.values()):.1f} deg",
    f"Fully open: curl {C_DUMP:.1f} deg, bucket cylinder {cyl_open:.2f} m (shortest allowed "
    f"{stroke['bucket cylinder'][0]:.2f} m); stopped by {open_limit}",
    f"During the dump: the stick pulls the pin {DUMP_PULL:.2f} m in; the boom lifts it up to {lift_used:.2f} m "
    f"({dump['path']} path), to keep the bucket's lowest point {LOW_TARGET - BODY_TOP:.2f} m above the sides",
    f"Soil starts to fall when the tip line is {POUR_TILT:.0f} deg below level; designed landing across "
    f"{dump['s_min']:+.2f} to {dump['s_max']:+.2f} m from the middle of the body",
    load_line,
    f"Heap in the truck (object 'GIF Heap'): {2 * HEAP_ALONG:.2f} x {2 * heap_across:.2f} m, {HEAP_HEIGHT:.2f} m high, "
    f"{heap_volume:.2f} m3; falling soil (object 'GIF Pour'): {STREAM_THICK:.2f} x {stream_width:.2f} m "
    "(stand-ins; real soil comes later)",
    "",
    "Labels (frame 1 starts at 0.00 s)",
    "activity,first_frame,last_frame,start_s,end_s",
    f"dig,1,{f_lift},0.00,{sec(f_lift):.2f}",
    f"swing,{f_lift + 1},{f_end},{sec(f_lift):.2f},{sec(f_end):.2f}",
    f"dump,{f_end + 1},{f_dump_end},{sec(f_end):.2f},{sec(f_dump_end):.2f}",
    "",
    "Checks at every frame",
] + every_frame + ["", "Compared with a real machine of about the same size (information, not a check)"] + real_lines + [
    "", "Checks at the key frames"] + results + ["", "Checks against the truck"] + truck_results + [
    "RESULT: " + ("all checks passed" if all_ok else "a check failed - send me this report")]

text = bpy.data.texts.get("dig_swing_dump_report") or bpy.data.texts.new("dig_swing_dump_report")
text.clear()
text.write("\n".join(report))
os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
with open(REPORT_FILE, "w") as f:
    f.write("\n".join(report))

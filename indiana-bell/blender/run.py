"""Render one shot. blender -b --factory-startup -P run.py -- <shot> <proof|final> <outdir>

Shot times (seconds) follow the original cut so the original narration track lines up.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KIT = os.environ.get("GD_KIT_DIR")
if KIT:
    sys.path.insert(0, KIT)

import bpy  # noqa: E402

import iblib as L  # noqa: E402

CUTS = [("s01", 0.0), ("s02", 4.5), ("s03", 8.125), ("s04", 13.875), ("s05", 16.667), ("s06", 19.75),
        ("s07", 24.208), ("s08", 26.75), ("s09", 28.0), ("s10", 37.875), ("s11", 44.208), ("s12", 49.5),
        ("s13", 56.0), ("s14", 61.25), ("s15", 64.958), ("s16", 71.208), ("s17", 78.25), ("s18", 85.667),
        ("s19", 90.917), ("s20", 95.125), ("s21", 101.792)]
END = 106.0


def frame_range(shot):
    ids = [c[0] for c in CUTS]
    i = ids.index(shot)
    t0 = CUTS[i][1]
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
    f0, f1 = round(t0 * L.FPS), round(t1 * L.FPS)
    return t0, f1 - f0


def registry():
    reg = {}
    for mod in ("shots_office", "shots_world"):
        try:
            m = __import__(mod)
        except ImportError as e:
            if mod in str(e):
                continue
            raise
        reg.update(m.SHOTS)
    return reg


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    shot, mode, out = a[0], a[1], a[2]
    t0, frames = frame_range(shot)
    if mode == "proof":
        L.setup(frames, 540, 960, samples=6)
    else:
        L.setup(frames, 540, 960, samples=5)
        bpy.context.scene.cycles.max_bounces = 0
        bpy.context.scene.render.use_persistent_data = True
    registry()[shot](frames, t0)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    os.makedirs(out, exist_ok=True)
    if mode == "proof":
        for f in (1, frames // 2, frames):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, "%s_%04d.png" % (shot, f))
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(out, "f_")
        sc.render.use_file_extension = True
        bpy.ops.render.render(animation=True)
    print("SHOT_DONE", shot, frames)


main()

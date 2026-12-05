"""Office shots: the clerk, his coworkers, the window, the note. Window wall faces the camera (+Y)."""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import iblib as L

PIVOT = Vector((0, -6, 0))       # the building's centre: the outside world turns about it
CLERK_AT = (0.62, 1.55, 0)
CLERK_ROT = -22
DESK_AT = (-0.18, 1.45, 0)
PHONE_AT = Vector((0.08, 1.2, 0.76))


def outside_angle(t):
    """Degrees the outside world has turned (anticlockwise seen from above) at story time t seconds."""
    pts = [(0, 0.0), (4.5, 0.5), (8.125, 9.0), (13.875, 14.0), (28.0, 18.0)]
    if t >= 90:
        return 90.0
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            return va + (vb - va) * u
    return pts[-1][1]


def office(t0, frames, month_later=False, sign=False, extras=True):
    L.world("#cfd8d6")
    # floor, walls, ceiling
    fl = L.plane("floor", 16, 12, (0, -2.9, 0), None, rot=(0, 0, 0),
                 mat=L.checker_mat("#e6cfa6", "#d9bd90", 1.0, "tiles"))
    L.box("wall_low", (16, 0.25, 1.0), (0, 3.15, 0.5), "#7d8a5c", outl=0.02)
    for i in range(-7, 8):
        L.box("panel%d" % i, (0.85, 0.05, 0.6), (i * 1.0, 3.0, 0.5), "#8f9a68", outl=0.01)
    L.box("sill", (16, 0.4, 0.08), (0, 3.0, 1.02), "#6e5a3c", outl=0.02)
    L.box("wall_top", (16, 0.25, 0.9), (0, 3.15, 4.15), "#e7dcc3", outl=0.02)
    L.box("transom", (16, 0.18, 0.12), (0, 3.08, 3.6), "#6e5a3c", outl=0.02)
    for i in range(-5, 6):
        L.box("mull%d" % i, (0.14, 0.2, 2.6), (i * 1.5, 3.08, 2.3), "#6e5a3c", outl=0.02)
    L.box("wall_side_l", (0.2, 12, 5), (-7.5, -2, 2.5), "#e7dcc3")
    L.box("wall_side_r", (0.2, 12, 5), (7.5, -2, 2.5), "#e7dcc3")
    L.plane("ceiling", 16, 12, (0, -2, 4.6), "#efe5cf", rot=(180, 0, 0))
    for x in (-3.5, 0.0, 3.5):
        L.cyl("lampcord%.0f" % x, 0.01, 0.8, (x, 1.0, 4.2), "#333333", outl=False)
        L.cyl("lampshade%.0f" % x, 0.06, 0.18, (x, 1.0, 3.75), "#e9e2cc", r2=0.28)
    for x in (-4.2, 2.6):
        rad = L.empty("rad%.0f" % x, (x, 2.85, 0))
        for k in range(12):
            L.cyl("radfin%.0f_%d" % (x, k), 0.045, 0.7, (k * 0.1 - 0.55, 0, 0.45), "#b8bcb8", parent=rad, outl=0.006)
        L.box("radtop%.0f" % x, (1.25, 0.1, 0.05), (0, 0, 0.82), "#a7aba6", parent=rad, outl=0.006)
    if sign:
        s = L.box("monthsign", (0.9, 0.03, 0.62), (-2.6, 2.95, 3.0), "#f3ead6", outl=0.015)
        L.text("monthsign_t1", "ONE MONTH", (-2.6, 2.92, 3.12), 0.15, "#3b2a22")
        L.text("monthsign_t2", "LATER", (-2.6, 2.92, 2.9), 0.17, "#3b2a22")
        L.box("monthsign_pin", (0.05, 0.02, 0.05), (-2.6, 2.93, 3.27), "#b03a2e", outl=False)
    # the outside world: two streets around the pivot; it turns while the building turns
    piv = L.empty("pivot", PIVOT)
    a = L.empty("streetA", (0, 0, 0), parent=piv)
    b = L.empty("streetB", (0, 0, 0), parent=piv)
    b.rotation_euler = (0, 0, math.radians(-90))
    for grp, names, aw, cols in ((a, ["PRINTING", "WILLOW", "BAKERY", "TAILOR", "PRINTING"], False,
                                  ["#b45a43", "#a9503c", "#bd6a4c"]),
                                 (b, ["DRUGS", "MARKET", "FLOWERS", "HARDWARE", "CAFE"], True,
                                  ["#b8603f", "#a44b3a", "#c07052"])):
        L.box(grp.name + "_road", (60, 6.0, 0.05), (0, 15.5, -0.6), "#8e8d86", parent=grp, outl=False, flat=True)
        L.box(grp.name + "_walk", (60, 2.0, 0.1), (0, 12.2, -0.55), "#c9bfa9", parent=grp, outl=False, flat=True)
        L.box(grp.name + "_walk2", (60, 2.0, 0.1), (0, 19.2, -0.55), "#c9bfa9", parent=grp, outl=False, flat=True)
        row = L.facade_row(grp.name + "_row", -14, 14, 20.8, [3, 4, 3, 4, 3], cols, names, parent=grp,
                           awnings=aw)
        row.location.z = -0.6
        L.lamp_post(grp.name + "_lamp", (1.3 if grp is a else -1.0, 12.6, -0.6), parent=grp)
        L.lamp_post(grp.name + "_lamp2", (-9.0, 12.6, -0.6), parent=grp)
    hill = L.sky_backdrop("hills", (0, 60, 10), 200, 40, top="#b7c9cc", bottom="#d8cdb4")
    L.box("hillsil", (200, 1, 14), (0, 58, 4), "#c2b596", outl=False, flat=True, rot=(0, 0, 0))
    ang0 = outside_angle(t0)
    ang1 = outside_angle(t0 + frames / L.FPS)
    piv.rotation_euler = (0, 0, math.radians(ang0))
    piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.radians(ang1))
    piv.keyframe_insert("rotation_euler", frame=frames)
    L.set_interp(piv, "LINEAR")

    # desks and people
    L.desk("desk_clerk", DESK_AT, w=1.5, d=0.75, rot=90)
    L.stool("stool_clerk", (CLERK_AT[0], CLERK_AT[1] + 0.05, 0))
    phone, hook = L.candlestick_phone("phone", PHONE_AT, (CLERK_AT[0], CLERK_AT[1], 1.1))
    L.box("papers", (0.22, 0.3, 0.008), (-0.25, 1.0, 0.765), "#f4eedf", rot=(0, 0, 14), outl=0.004)
    L.box("cards", (0.12, 0.18, 0.03), (-0.35, 1.55, 0.78), "#4a6a80", rot=(0, 0, -8), outl=0.004)
    L.cyl("inkwell", 0.035, 0.05, (0.05, 1.7, 0.79), "#2b2b2b", outl=0.004)
    clerk = L.character("clerk", shirt="#7f9b72", pants="#6b6658", hat="cap", hair="#6b4426", tie="#9b4a3a",
                        at=CLERK_AT, rot=CLERK_ROT)
    L.sit(clerk, 0.53)
    cast = {"clerk": clerk, "phone": phone, "hook": hook}
    if extras:
        L.desk("desk_co", (-2.3, 2.15, 0), w=1.3, d=0.7, rot=0)
        L.stool("stool_co", (-2.3, 2.75, 0))
        co = L.character("cowork", shirt="#8c7a5e", vest=None, pants="#57524a", hair="#6b4426", tie="#5b3a2a",
                         at=(-2.3, 2.7, 0), rot=8)
        L.sit(co, 0.53)
        cast["co"] = co
        L.desk("desk_far", (2.6, 2.3, 0), w=1.3, d=0.7, rot=0)
        L.stool("stool_far", (2.6, 2.85, 0))
        far = L.character("far", shirt="#6f8aa0", pants="#4f4d48", hair="#3a2a1e", tie="#7a3a2a",
                          at=(2.6, 2.8, 0), rot=-5)
        L.sit(far, 0.53)
        cast["far"] = far
        L.box("far_paper", (0.25, 0.32, 0.006), (2.55, 2.2, 0.765), "#f4eedf", outl=0.004)
    return cast


def sandwich(co, frames, bite_frames):
    """Coworker eats: both hands hold the sandwich, the sandwich rides between the hands."""
    sw = L.empty("sandwich")
    L.box("bread1", (0.17, 0.08, 0.025), (0, 0, 0.022), "#e2b974", parent=sw, outl=0.005)
    L.box("filling", (0.18, 0.085, 0.018), (0, 0, 0.0), "#7aa356", parent=sw, outl=0.004)
    L.box("bread2", (0.17, 0.08, 0.025), (0, 0, -0.022), "#e2b974", parent=sw, outl=0.005)
    down = Vector((0, -0.33, 0.98))
    up = Vector((0, -0.27, 1.13))
    L.hand_to(co, "L", 1, down + Vector((0.09, 0, 0)))
    L.hand_to(co, "R", 1, down + Vector((-0.09, 0, 0)))
    for f in bite_frames:
        for df, p in ((-14, down), (-4, up), (6, up), (16, down)):
            ff = max(1, min(frames, f + df))
            L.hand_to(co, "L", ff, p + Vector((0.09, 0, 0)))
            L.hand_to(co, "R", ff, p + Vector((-0.09, 0, 0)))
        L.talk(co, f, min(frames, f + 30), rate=4)
    for s, sx in (("L", 1), ("R", -1)):
        L.pole_to(co, s, 1, (sx * 0.6, 0.2, 0.55))

    def fn(f):
        a = L.hand_matrix(co, "L").translation
        b = L.hand_matrix(co, "R").translation
        m = (a + b) / 2
        d = (a - b).normalized()
        q = Vector((1, 0, 0)).rotation_difference(d)
        return Matrix.Translation(m + Vector((0, 0, 0.03))) @ q.to_matrix().to_4x4()
    L.bake_follow(sw, frames, fn, step=1)
    return sw


def phone_at_ear(cast, frames, side="R", from_hook_frame=None, lift_end=None):
    """The clerk holds the receiver to his ear. With from_hook_frame he first reaches for it on the hook."""
    clerk, hook = cast["clerk"], cast["hook"]
    rec = L.receiver("receiver")
    ear = L.ear_point(clerk, side, out=0.02) + Vector((0, 0.0, -0.085))
    L.pole_to(clerk, side, 1, (-0.6 if side == "R" else 0.6, 0.15, 0.55))
    if from_hook_frame is None:
        L.hand_to(clerk, side, 1, ear)
        grab = 0
    else:
        grab = from_hook_frame
        L.rest_arm(clerk, side, 1)
        L.hand_to(clerk, side, max(2, grab - 22), (-0.3, -0.12, 0.62))
        L.upd()
        hw = hook.matrix_world.translation
        L.hand_world(clerk, side, grab, hw)
        L.hand_world(clerk, side, grab + 3, hw + Vector((0, 0, 0.02)))
        L.hand_to(clerk, side, lift_end, ear)
    head = clerk.root

    def fn(f):
        if grab and f <= grab:
            m = hook.matrix_world.copy()
            return Matrix.Translation(m.translation)
        hm = L.hand_matrix(clerk, side).translation
        e = clerk.root.matrix_world @ (L.ear_point(clerk, side) + Vector((0, 0, 0.0)))
        d = (e - hm)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        if grab:
            k = min(1.0, (f - grab) / 10.0)
            q = Quaternion().slerp(q, k)
        return Matrix.Translation(hm) @ q.to_matrix().to_4x4()
    L.bake_follow(rec, frames, fn, step=1)
    base = L.empty("cordbase", (0, 0, 0), parent=cast["phone"])
    base.location = (0.0, 0.06, 0.03)
    L.cord("cord", base, rec, frames, sag=0.18)
    return rec


def idle(ch, frames, seed=0):
    L.blink(ch, [f for f in range(30 + seed * 7, frames, 70 + seed * 5)])


# ------------------------------------------------------------------------- shots

def s01(frames, t0):
    c = office(t0, frames)
    clerk = c["clerk"]
    phone_at_ear(c, frames)
    L.hand_to(clerk, "L", 1, (0.2, -0.32, 0.58))
    L.pole_to(clerk, "L", 1, (0.6, 0.2, 0.6))
    L.smile(clerk, 1)
    L.talk(clerk, 30, 60, rate=5)
    L.smile(clerk, 64)
    L.bone_rot(clerk, "head", 1, x=4, z=-4)
    L.bone_rot(clerk, "head", 88, x=4, z=-4)
    L.bone_rot(clerk, "head", 102, x=-14, z=6)
    idle(clerk, frames)
    idle(c["co"], frames, 1)
    sandwich(c["co"], frames, [40])
    L.hand_to(c["far"], "R", 1, (-0.1, -0.45, 0.8))
    L.hand_to(c["far"], "L", 1, (0.12, -0.42, 0.8))
    cam = L.camera((-0.15, -1.25, 1.3), (0.45, 1.6, 1.12), lens=32)
    L.cam_move(cam, 1, (-0.15, -1.25, 1.3), (0.45, 1.6, 1.12), frames, (-0.05, -1.0, 1.3), (0.5, 1.6, 1.15))


def window_pov(frames, t0, month_later=False):
    c = office(t0, frames, extras=False)
    tgt = (0.9, 10, 2.4)
    cam = L.camera((0.9, 1.9, 1.55), tgt, lens=28)
    L.cam_move(cam, 1, (0.9, 1.9, 1.55), tgt, frames, (0.9, 2.15, 1.55), (0.9, 10, 2.45))


def s02(frames, t0):
    window_pov(frames, t0)


def s21(frames, t0):
    window_pov(frames, t0, True)


def s03(frames, t0):
    c = office(t0, frames)
    clerk = c["clerk"]
    phone_at_ear(c, frames)
    L.hand_to(clerk, "L", 1, (0.2, -0.32, 0.58))
    L.pole_to(clerk, "L", 1, (0.6, 0.2, 0.6))
    root = clerk.root
    L.key(root, 1, rot=(0, 0, CLERK_ROT))
    L.key(root, 30, rot=(0, 0, CLERK_ROT))
    L.key(root, 75, rot=(0, 0, CLERK_ROT - 30))
    L.key(root, frames, rot=(0, 0, CLERK_ROT - 35))
    L.bone_rot(clerk, "head", 1, x=-6)
    L.bone_rot(clerk, "head", 60, x=-8, z=-25)
    L.bone_rot(clerk, "head", 100, x=-4, z=-35)
    L.bone_rot(clerk, "head", 120, x=2, z=-40)
    idle(clerk, frames)
    co = c["co"]
    idle(co, frames, 1)
    sandwich(co, frames, [50, 110])
    L.hand_to(c["far"], "R", 1, (-0.1, -0.45, 0.8))
    L.hand_to(c["far"], "L", 1, (0.12, -0.42, 0.8))
    cam = L.camera((1.3, -4.6, 2.2), (-0.4, 2.0, 1.1), lens=26)
    L.cam_move(cam, 1, (1.3, -4.6, 2.2), (-0.4, 2.0, 1.1), frames, (1.0, -4.1, 2.1), (-0.7, 2.0, 1.1))


def s04(frames, t0):
    c = office(t0, frames)
    co = c["co"]
    sandwich(co, frames, [20, 52])
    idle(co, frames, 2)
    L.bone_rot(co, "head", 1, x=6, z=-6)
    cam = L.camera((-2.05, 0.95, 1.25), (-2.3, 2.7, 1.05), lens=35)
    L.cam_move(cam, 1, (-2.05, 0.95, 1.25), (-2.3, 2.7, 1.05), frames, (-2.1, 1.1, 1.24), (-2.3, 2.7, 1.07))


def s05(frames, t0):
    L.world("#a8743f")
    L.plane("desktop", 4, 4, (0, 0, 0), None, rot=(0, 0, 0), flat=True,
            mat=L.FLAT("#c08a52", "desktopm"))
    for i in range(14):
        L.box("grain%d" % i, (4, 0.004, 0.001), (0, -1.8 + i * 0.27, 0.0005), "#b07b45", outl=False, flat=True)
    note = L.empty("note", (0.0, 0.05, 0.002))
    note.rotation_euler = (0, 0, math.radians(8))
    L.box("note_paper", (0.42, 0.56, 0.004), (0, 0, 0), "#f4ecd8", parent=note, outl=0.004)
    lines = [("INDIANA BELL", 0.2, 0.048), ("TELEPHONE COMPANY", 0.155, 0.02),
             ("To the staff", 0.06, 0.03), ("The office will move.", 0.0, 0.03),
             ("Please keep taking calls.", -0.06, 0.03), ("Manager", -0.2, 0.022)]
    for i, (tx, y, sz) in enumerate(lines):
        L.text("note_t%d" % i, tx, (0 if i < 2 else -0.17, y, 0.004), sz, "#3b2a22", rot=(0, 0, 0),
               parent=note, align="CENTER" if i < 2 else "LEFT")
    L.box("note_rule", (0.3, 0.004, 0.0005), (0, 0.128, 0.003), "#7b6a5a", parent=note, outl=False, flat=True)
    sig = L.cyl("note_sig", 0.003, 0.12, (0.1, -0.16, 0.004), "#2b2b5a", rot=(0, 90, 20), parent=note, outl=False)
    L.box("stack", (0.3, 0.2, 0.06), (-0.42, -0.42, 0.03), "#5e7a8a", rot=(0, 0, -12), outl=0.004)
    L.cyl("pen", 0.008, 0.16, (0.3, -0.25, 0.008), "#2b2b2b", rot=(0, 90, 35), outl=0.003)
    cam = L.camera((0.05, -0.12, 1.45), (0.0, 0.02, 0.0), lens=40)
    L.cam_move(cam, 1, (0.05, -0.12, 1.45), (0.0, 0.02, 0.0), frames, (0.03, -0.06, 1.2), (0.0, 0.02, 0.0))


def clerk_cu(frames, t0, talk_spans=(), surprised_at=None, look_window_at=None):
    c = office(t0, frames)
    clerk = c["clerk"]
    phone_at_ear(c, frames)
    L.hand_to(clerk, "L", 1, (0.2, -0.32, 0.58))
    L.pole_to(clerk, "L", 1, (0.6, 0.2, 0.6))
    for a, b in talk_spans:
        L.talk(clerk, a, b, rate=5)
    if surprised_at:
        L.surprise(clerk, surprised_at)
        L.bone_rot(clerk, "head", 1, x=2, z=0)
        L.bone_rot(clerk, "head", surprised_at - 10, x=2, z=0)
        L.bone_rot(clerk, "head", surprised_at + 6, x=-8, z=-18)
        L.bone_rot(clerk, "head", frames, x=-6, z=-12)
    idle(clerk, frames)
    cam = L.camera((0.05, 0.1, 1.2), (0.6, 1.55, 1.12), lens=38)
    L.cam_move(cam, 1, (0.05, 0.1, 1.2), (0.6, 1.55, 1.12), frames, (0.12, 0.25, 1.2), (0.6, 1.55, 1.13))


def s06(frames, t0):
    # "Hang on." at 21.0 s, "I think we're moving." 22.25 to 24.0 s
    clerk_cu(frames, t0, talk_spans=[(int((21.0 - t0) * 24), int((21.6 - t0) * 24)),
                                     (int((22.25 - t0) * 24), int((24.0 - t0) * 24))],
             surprised_at=int((20.6 - t0) * 24))


def s08(frames, t0):
    clerk_cu(frames, t0, talk_spans=[(1, frames - 2)])


def s19(frames, t0):
    c = office(t0, frames, month_later=True, sign=True)
    clerk = c["clerk"]
    rec = L.receiver("receiver")
    L.upd()
    rec.matrix_world = Matrix.Translation(c["hook"].matrix_world.translation)
    base = L.empty("cordbase", (0, 0, 0), parent=c["phone"])
    base.location = (0.0, 0.06, 0.03)
    L.cord("cord", base, rec, frames, sag=0.12)
    L.hand_to(clerk, "L", 1, (0.2, -0.32, 0.58))
    L.hand_to(clerk, "R", 1, (-0.2, -0.32, 0.6))
    for s, sx in (("L", 1), ("R", -1)):
        L.pole_to(clerk, s, 1, (sx * 0.6, 0.2, 0.6))
    L.smile(clerk, 1)
    idle(clerk, frames)
    co = c["co"]
    L.hand_to(co, "L", 1, (0.15, -0.4, 0.8))
    L.hand_to(co, "R", 1, (-0.15, -0.4, 0.8))
    idle(co, frames, 1)
    L.hand_to(c["far"], "R", 1, (-0.1, -0.45, 0.8))
    L.hand_to(c["far"], "L", 1, (0.12, -0.42, 0.8))
    cam = L.camera((1.6, -4.4, 2.0), (-0.3, 2.2, 1.3), lens=26)
    L.cam_move(cam, 1, (1.6, -4.4, 2.0), (-0.3, 2.2, 1.3), frames, (1.4, -3.9, 1.95), (-0.3, 2.2, 1.3))


def s20(frames, t0):
    c = office(t0, frames, month_later=True)
    clerk = c["clerk"]
    grab = int((96.6 - t0) * 24)
    lift = grab + 26
    phone_at_ear(c, frames, side="R", from_hook_frame=grab, lift_end=lift)
    L.hand_to(clerk, "L", 1, (0.2, -0.32, 0.58))
    L.pole_to(clerk, "L", 1, (0.6, 0.2, 0.6))
    L.smile(clerk, 1)
    L.bone_rot(clerk, "head", 1, x=4, z=0)
    L.bone_rot(clerk, "head", grab - 10, x=10, z=-18)
    L.bone_rot(clerk, "head", lift, x=4, z=-6)
    up = int((100.9 - t0) * 24)
    L.bone_rot(clerk, "head", up, x=4, z=-6)
    L.bone_rot(clerk, "head", min(frames, up + 14), x=-16, z=8)
    idle(clerk, frames)
    cam = L.camera((-0.15, -1.25, 1.3), (0.4, 1.55, 1.05), lens=32)
    L.cam_move(cam, 1, (-0.15, -1.25, 1.3), (0.4, 1.55, 1.05), frames, (-0.05, -0.85, 1.3), (0.45, 1.55, 1.1))


SHOTS = {"s01": s01, "s02": s02, "s03": s03, "s04": s04, "s05": s05, "s06": s06, "s08": s08,
         "s19": s19, "s20": s20, "s21": s21}

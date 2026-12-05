"""Shots outside the office: the caller's shoe shop, the aerial city, the switchboard, the basement,
the cutaway section and the cable crew."""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import iblib as L


def fr(t, t0):
    return max(1, int(round((t - t0) * L.FPS)))


def follow_hand(ch, side, frames, fn, step=2):
    """Key the hand target of `side` every `step` frames to world point fn(frame)."""
    sc = bpy.context.scene
    for f in list(range(1, frames + 1, step)) + [frames]:
        sc.frame_set(f)
        p = fn(f)
        loc = ch.root.matrix_world.inverted() @ Vector(p)
        t = ch.tgt[side]
        t.location = loc
        t.keyframe_insert("location", frame=f)
    sc.frame_set(1)


# ------------------------------------------------------------------ the caller in the shoe shop

def shop(frames):
    L.world("#e7cfa2")
    L.plane("floor", 8, 6, (0, -1.5, 0), None, rot=(0, 0, 0), mat=L.checker_mat("#c98e6a", "#bd8260", 1.2, "shopfl"))
    L.box("backwall", (8, 0.2, 4), (0, 1.6, 2), "#ecd5a8", outl=False)
    L.box("wains", (8, 0.1, 1.0), (0, 1.48, 0.5), "#a9b8ac", outl=0.015)
    for i in range(-8, 9):
        L.box("wslat%d" % i, (0.03, 0.04, 1.0), (i * 0.45, 1.42, 0.5), "#93a396", outl=False, flat=True)
    L.box("wrail", (8, 0.12, 0.06), (0, 1.43, 1.02), "#8a6a46", outl=0.01)
    # window with a skyline and blinds
    L.box("winframe", (1.5, 0.1, 1.3), (-1.05, 1.5, 1.95), "#8a6a46", outl=0.015)
    L.box("winsky", (1.3, 0.05, 1.1), (-1.05, 1.44, 1.95), "#b9cdd2", outl=False, flat=True)
    for i, (x, h) in enumerate(((-1.5, 0.5), (-1.25, 0.75), (-0.95, 0.45), (-0.7, 0.65))):
        L.box("sky%d" % i, (0.22, 0.04, h), (x, 1.42, 1.4 + h / 2), "#9fb2b8", outl=False, flat=True)
    L.box("winbar", (0.04, 0.06, 1.1), (-1.05, 1.41, 1.95), "#8a6a46", outl=False)
    L.box("winbar2", (1.3, 0.06, 0.04), (-1.05, 1.41, 1.95), "#8a6a46", outl=False)
    L.box("blind", (1.5, 0.12, 0.16), (-1.05, 1.42, 2.55), "#f0e6cc", outl=0.01)
    # poster
    L.box("poster", (0.62, 0.03, 0.8), (0.75, 1.46, 2.05), "#f3ead6", outl=0.012)
    L.text("poster_t", "SHOE REPAIR", (0.75, 1.43, 2.33), 0.075, "#4a3a2c")
    L.box("boot1", (0.22, 0.02, 0.1), (0.78, 1.43, 1.95), "#7a5034", outl=0.004)
    L.box("boot2", (0.08, 0.02, 0.18), (0.71, 1.43, 2.07), "#7a5034", outl=0.004)
    L.text("poster_t2", "SOLES  HEELS", (0.75, 1.43, 1.78), 0.045, "#4a3a2c")
    # shelves of shoes
    for k in range(3):
        L.box("shelf%d" % k, (0.9, 0.35, 0.04), (1.7, 1.3, 0.45 + k * 0.42), "#8a6a46", outl=0.01)
        for j in range(3):
            L.sph("shoe%d_%d" % (k, j), 0.09, (1.42 + j * 0.27, 1.25, 0.52 + k * 0.42), "#6b432c",
                  scale=(1.3, 0.6, 0.45))
    L.box("shelfside", (0.05, 0.35, 1.4), (1.25, 1.3, 0.7), "#7a5a3a", outl=0.01)
    # side table and the phone, mouthpiece turned to the caller
    L.desk("table", (0.78, 0.15, 0), w=0.6, d=0.5, h=0.85, rot=0, drawers=False, color="#8a6a46")
    caller = L.character("caller", shirt="#f3eee0", vest="#7d2f35", tie="#3b2a2a", pants="#555a60",
                         hair="#3b2618", at=(0.05, -0.05, 0), rot=12)
    phone, hook = L.candlestick_phone("phone", Vector((0.82, 0.12, 0.85)), (0.05, -0.05, 1.15))
    rec = L.receiver("rec")
    ear = L.ear_point(caller, "L", out=0.02) + Vector((0, 0, -0.085))
    L.hand_to(caller, "L", 1, ear)
    L.pole_to(caller, "L", 1, (0.6, 0.15, 0.55))

    def fn(f):
        hm = L.hand_matrix(caller, "L").translation
        e = caller.root.matrix_world @ L.ear_point(caller, "L")
        q = Vector((0, 0, 1)).rotation_difference((e - hm).normalized())
        return Matrix.Translation(hm) @ q.to_matrix().to_4x4()
    L.bake_follow(rec, frames, fn)
    base = L.empty("cordbase", (0, 0.06, 0.03), parent=phone)
    L.cord("cord", base, rec, frames, sag=0.3)
    L.blink(caller, list(range(25, frames, 66)))
    return caller


def gesture(ch, f0, f1):
    poses = [(-0.33, -0.28, 0.82), (-0.3, -0.33, 0.9), (-0.36, -0.25, 0.8), (-0.28, -0.32, 0.92)]
    f = f0
    i = 0
    while f < f1:
        L.hand_to(ch, "R", f, poses[i % 4])
        f += 14
        i += 1
    L.hand_to(ch, "R", f1 + 8, (-0.23, -0.08, 0.52))


def shop_cam(frames, push=0.2):
    cam = L.camera((0.4, -3.6, 1.25), (0.38, 0.2, 1.1), lens=30)
    L.cam_move(cam, 1, (0.4, -3.6, 1.25), (0.38, 0.2, 1.1), frames, (0.4, -3.6 + push, 1.25), (0.38, 0.2, 1.12))


def s07(frames, t0):
    c = shop(frames)
    L.rest_arm(c, "R", 1)
    L.pole_to(c, "R", 1, (-0.6, 0.2, 0.55))
    L.smile(c, 1)
    L.talk(c, fr(24.75, t0), fr(26.5, t0))
    gesture(c, fr(24.6, t0), fr(26.3, t0))
    L.bone_rot(c, "head", 1, x=0, z=-4)
    L.bone_rot(c, "head", fr(25.3, t0), x=-6, z=4)
    shop_cam(frames)


def s15(frames, t0):
    c = shop(frames)
    L.rest_arm(c, "R", 1)
    L.pole_to(c, "R", 1, (-0.6, 0.2, 0.55))
    L.talk(c, fr(65.25, t0), fr(66.0, t0))
    L.surprise(c, fr(65.3, t0))
    L.talk(c, fr(66.75, t0), fr(71.0, t0))
    gesture(c, fr(66.6, t0), fr(70.6, t0))
    L.bone_rot(c, "head", 1, x=0, z=0)
    L.bone_rot(c, "head", fr(65.3, t0), x=-8, z=6)
    L.bone_rot(c, "head", fr(69.5, t0), x=4, z=-8)
    shop_cam(frames, 0.35)


# ------------------------------------------------------------------ the aerial city

def bell_building(name="bell", at=(0, 0, 0)):
    root = L.empty(name, at)
    w, d, fh, n = 8.0, 6.0, 1.35, 8
    H = 1.0 + fh * n
    bm = L.brick_mat("#b5553e", "#d9c2a0", 3.0, "bellbrick")
    L.box(name + "_body", (w, d, H), (0, 0, H / 2), None, parent=root, outl=0.05, mat=bm)
    L.box(name + "_roof", (w + 0.25, d + 0.25, 0.3), (0, 0, H + 0.15), "#73847a", parent=root, outl=0.05)
    for i, (x, y) in enumerate(((-2.5, -1.2), (0, 1.0), (2.4, -0.8))):
        L.box(name + "_rb%d" % i, (0.7, 0.6, 0.45), (x, y, H + 0.5), "#5f6d66", parent=root, outl=0.03)
    L.box(name + "_base", (w + 0.1, d + 0.1, 1.0), (0, 0, 0.5), "#cdbfa2", parent=root, outl=0.05)
    for f in range(n):
        z = 1.0 + f * fh + fh * 0.5
        for k in range(8):
            x = -w / 2 + w * (k + 0.5) / 8
            L.box(name + "_wf%d_%d" % (f, k), (0.55, 0.06, 0.8), (x, -d / 2 - 0.02, z), "#4f6f86", parent=root,
                  outl=False, flat=True)
            L.box(name + "_wb%d_%d" % (f, k), (0.55, 0.06, 0.8), (x, d / 2 + 0.02, z), "#4f6f86", parent=root,
                  outl=False, flat=True)
        for k in range(6):
            y = -d / 2 + d * (k + 0.5) / 6
            L.box(name + "_ws%d_%d" % (f, k), (0.06, 0.55, 0.8), (-w / 2 - 0.02, y, z), "#4f6f86", parent=root,
                  outl=False, flat=True)
            L.box(name + "_we%d_%d" % (f, k), (0.06, 0.55, 0.8), (w / 2 + 0.02, y, z), "#4f6f86", parent=root,
                  outl=False, flat=True)
        L.box(name + "_band%d" % f, (w + 0.04, d + 0.04, 0.06), (0, 0, 1.0 + f * fh), "#c9a988", parent=root,
              outl=False, flat=True)
    L.box(name + "_door", (1.4, 0.1, 1.3), (0, -d / 2 - 0.05, 0.65), "#3e4a44", parent=root, outl=0.02)
    L.box(name + "_signb", (2.6, 0.08, 0.36), (0, -d / 2 - 0.08, 1.55), "#e9dfc4", parent=root, outl=0.02)
    L.text(name + "_sign", "INDIANA BELL", (0, -d / 2 - 0.13, 1.55), 0.24, "#3b2a22", parent=root)
    return root


def city(frames):
    L.world("#c6d1d1")
    L.plane("ground", 200, 200, (0, 0, 0), None, rot=(0, 0, 0), mat=L.FLAT("#c9c3b1", "gnd"))
    L.box("roadx", (200, 7, 0.02), (0, -9, 0.01), "#8e8e8a", outl=False, flat=True)
    L.box("roady", (7, 200, 0.02), (-13, 0, 0.01), "#8e8e8a", outl=False, flat=True)
    for i in range(-12, 12):
        L.box("dashx%d" % i, (1.2, 0.15, 0.02), (i * 4, -9, 0.025), "#e8e2cf", outl=False, flat=True)
        L.box("dashy%d" % i, (0.15, 1.2, 0.02), (-13, i * 4, 0.025), "#e8e2cf", outl=False, flat=True)
    L.box("walk1", (200, 1.6, 0.06), (0, -4.8, 0.03), "#d9d3c2", outl=False, flat=True)
    L.box("walk2", (1.6, 200, 0.06), (-8.8, 0, 0.03), "#d9d3c2", outl=False, flat=True)
    # the new lot outline (the site the old building rolls aside from)
    for i, (sz, loc) in enumerate((((8.4, 0.12, 0.02), (0, -3.15, 0.07)), ((8.4, 0.12, 0.02), (0, 3.15, 0.07)),
                                   ((0.12, 6.4, 0.02), (-4.2, 0, 0.07)), ((0.12, 6.4, 0.02), (4.2, 0, 0.07)))):
        L.box("lot%d" % i, sz, loc, "#a59c86", outl=False, flat=True)
    # far skyline
    import random
    rnd = random.Random(3)
    for i in range(26):
        x = -60 + i * 5 + rnd.uniform(-1, 1)
        h = rnd.uniform(10, 26)
        L.box("far%d" % i, (4.2, 4, h), (x, 34 + rnd.uniform(0, 6), h / 2), rnd.choice(["#a3adb0", "#98a3a8", "#acb4b4"]),
              outl=0.04)
    for i in range(10):
        y = -30 + i * 6
        h = rnd.uniform(8, 18)
        L.box("farl%d" % i, (4, 4.5, h), (-34 + rnd.uniform(0, 4), y, h / 2), "#a7b0b2", outl=0.04)
    for i in range(7):
        L.sph("cloud%d" % i, 2.0, (-30 + i * 11, 70, 45 + rnd.uniform(-4, 4)), "#f4f1e8", scale=(2.2, 0.4, 0.5),
              outl=False, flat=True)
    # street life
    for i, (x, y, rot, col) in enumerate(((-16, -10.5, 0, "#5b4a3a"), (6, -7.5, 180, "#3f4f5f"),
                                          (-12, 6, 90, "#6a3a30"))):
        car = L.empty("car%d" % i, (x, y, 0))
        car.rotation_euler = (0, 0, math.radians(rot))
        L.box("carb%d" % i, (2.0, 0.9, 0.5), (0, 0, 0.45), col, parent=car, outl=0.02)
        L.box("cart%d" % i, (1.0, 0.8, 0.45), (-0.2, 0, 0.9), col, parent=car, outl=0.02)
        for k, (wx, wy) in enumerate(((-0.6, -0.45), (0.6, -0.45), (-0.6, 0.45), (0.6, 0.45))):
            L.cyl("carw%d_%d" % (i, k), 0.2, 0.12, (wx, wy, 0.2), "#222222", rot=(90, 0, 0), parent=car, outl=False)
        if i < 2:
            L.key(car, 1, loc=(x, y, 0))
            L.key(car, frames, loc=(x + (10 if rot == 0 else -10), y, 0))
            L.set_interp(car, "LINEAR")
    for i, (x, y) in enumerate(((-9.2, -5.2), (5.5, -5.0), (-9.4, 4.5))):
        L.lamp_post("lp%d" % i, (x, y, 0), h=3.0)
    for i, (x, y) in enumerate(((-3, -5.2), (2.5, -4.6), (-9.0, -1.0))):
        L.capsule("pp%d" % i, (x, y, 0.1), (x, y, 1.0), 0.18, ["#6b4a3a", "#3f5a6a", "#7a6a4a"][i])
        L.sph("ph%d" % i, 0.2, (x, y, 1.35), L.SKIN)


def aerial_cam(frames, s0=34, s1=30, tgt0=(0, 0, 4), tgt1=(0, 0, 4)):
    d = Vector((-0.75, -1.0, 0.75)).normalized() * 80
    cam = L.camera(Vector(tgt0) + d, tgt0, ortho=s0)
    cam.data.ortho_scale = s0
    cam.data.keyframe_insert("ortho_scale", frame=1)
    cam.data.ortho_scale = s1
    cam.data.keyframe_insert("ortho_scale", frame=frames)
    L.cam_move(cam, 1, Vector(tgt0) + d, tgt0, frames, Vector(tgt1) + d, tgt1)
    return cam


def s09(frames, t0):
    city(frames)
    bell_building()
    cam = aerial_cam(frames, 34, 29)
    # the site plan slides in when the new headquarters is mentioned
    sp = L.empty("siteplan", (0, 0, 0), parent=cam)
    L.box("sp_paper", (7.5, 5.5, 0.02), (0, 0, 0), "#f1e8d2", parent=sp, outl=0.06)
    L.text("sp_t", "SITE PLAN", (-1.8, 2.0, 0.02), 0.6, "#5a4a3a", rot=(0, 0, 0), parent=sp)
    for i, (sz, loc) in enumerate((((3.0, 0.08, 0.01), (-0.8, 0.9, 0.02)), ((3.0, 0.08, 0.01), (-0.8, -1.5, 0.02)),
                                   ((0.08, 2.4, 0.01), (-2.3, -0.3, 0.02)), ((0.08, 2.4, 0.01), (0.7, -0.3, 0.02)),
                                   ((2.0, 0.06, 0.01), (2.2, 0.4, 0.02)), ((2.0, 0.06, 0.01), (2.2, -1.2, 0.02)),
                                   ((0.06, 1.6, 0.01), (1.2, -0.4, 0.02)), ((0.06, 1.6, 0.01), (3.2, -0.4, 0.02)))):
        L.box("sp_l%d" % i, sz, loc, "#4f6f86" if i < 4 else "#b5553e", parent=sp, outl=False, flat=True)
    sp.rotation_euler = (0, 0, math.radians(12))
    f_in = fr(33.2, t0)
    L.key(sp, 1, loc=(-30, -16, -20))
    L.key(sp, f_in, loc=(-30, -16, -20))
    L.key(sp, f_in + 16, loc=(-10.5, -14.5, -20))
    L.key(sp, frames, loc=(-10.2, -14.3, -20))


def s11(frames, t0):
    city(frames)
    b = bell_building()
    f0 = fr(45.6, t0)
    L.key(b, 1, loc=(0, 0, 0), rot=(0, 0, 0))
    L.key(b, f0, loc=(0, 0, 0), rot=(0, 0, 0))
    L.key(b, frames, loc=(3.5, 0.0, 0), rot=(0, 0, -22))
    aerial_cam(frames, 31, 32, (0, 0, 4), (1.5, 0, 4))


# ------------------------------------------------------------------ the switchboard

def s10(frames, t0):
    L.world("#e2cfa6")
    L.plane("floor", 8, 6, (0, -1.5, 0), None, rot=(0, 0, 0), mat=L.FLAT("#d3b88c", "sbfloor"))
    L.box("wall", (8, 0.2, 4), (0, 1.0, 2), "#e8d6b0", outl=False)
    L.box("sb_frame", (3.4, 0.25, 1.9), (0, 0.8, 1.85), "#7a5a3a", outl=0.03)
    L.box("sb_panel", (3.1, 0.1, 1.6), (0, 0.66, 1.85), "#2f4a3f", outl=0.015)
    jacks = []
    for r in range(6):
        for c in range(12):
            x = -1.35 + c * 0.245
            z = 1.2 + r * 0.24
            L.cyl("jk%d_%d" % (r, c), 0.03, 0.02, (x, 0.6, z), "#d8d0b4", rot=(90, 0, 0), outl=False, flat=True)
            L.cyl("jh%d_%d" % (r, c), 0.015, 0.03, (x, 0.595, z), "#1a1a1a", rot=(90, 0, 0), outl=False, flat=True)
            L.box("jl%d_%d" % (r, c), (0.06, 0.02, 0.02), (x + 0.09, 0.6, z), "#e9e2c9", outl=False, flat=True)
            jacks.append(Vector((x, 0.58, z)))
    L.box("shelf", (3.4, 0.55, 0.08), (0, 0.45, 0.98), "#8a6a46", outl=0.02)
    L.box("shelf_front", (3.4, 0.05, 0.9), (0, 0.2, 0.5), "#7a5a3a", outl=0.02)
    op = L.character("op", shirt="#4f7f86", skirt="#5a4636", female=True, tie=None, hair="#4a2f1e",
                     headset=True, at=(0.15, -0.25, 0), rot=165)
    # left hand on the headset earpiece, right hand works the cords
    L.hand_world(op, "L", 1, Vector((0.45, 0.35, 1.04)))
    L.pole_to(op, "L", 1, (0.6, 0.1, 0.55))
    L.pole_to(op, "R", 1, (-0.6, 0.35, 0.5))
    plug_home = [Vector((-0.35, 0.3, 1.05)), Vector((-0.2, 0.3, 1.05))]
    jack_a, jack_b = jacks[3 * 12 + 3], jacks[4 * 12 + 6]
    seq = [(1, plug_home[0], None), (16, plug_home[0], 0), (40, jack_a + Vector((0, -0.12, 0)), 0),
           (50, jack_a + Vector((0, -0.06, 0)), 0), (60, jack_a + Vector((0, -0.06, 0)), None),
           (82, plug_home[1], None), (92, plug_home[1], 1), (116, jack_b + Vector((0, -0.12, 0)), 1),
           (126, jack_b + Vector((0, -0.06, 0)), 1), (frames, jack_b + Vector((0, -0.09, -0.02)), None)]
    for f, p, _ in seq:
        if f <= frames:
            L.hand_world(op, "R", f, p)
    plugs = []
    for i in range(2):
        pl = L.empty("plug%d" % i)
        L.cyl("plug%d_body" % i, 0.018, 0.09, (0, 0, 0), "#b48a4a", parent=pl)
        L.cyl("plug%d_tip" % i, 0.007, 0.05, (0, 0, 0.06), "#cfc5a8", parent=pl, outl=False)
        plugs.append(pl)
    grab = [(16, 50), (92, 126)]
    seat = [jack_a + Vector((0, -0.03, 0)), jack_b + Vector((0, -0.03, 0))]

    def mk(i):
        def fn(f):
            g0, g1 = grab[i]
            if f < g0:
                return Matrix.Translation(plug_home[i]) @ Quaternion().to_matrix().to_4x4()
            q = Vector((0, 0, 1)).rotation_difference(Vector((0, 1, 0)))
            if f >= g1:
                return Matrix.Translation(seat[i]) @ q.to_matrix().to_4x4()
            hm = L.hand_matrix(op, "R").translation
            k = min(1.0, (f - g0) / 12.0)
            return Matrix.Translation(hm) @ Quaternion().slerp(q, k).to_matrix().to_4x4()
        return fn
    for i in range(2):
        L.bake_follow(plugs[i], frames, mk(i))
        base = L.empty("cb%d" % i, plug_home[i] + Vector((0, 0, -0.04)))
        L.cord("cord%d" % i, base, plugs[i], frames, sag=0.25, color="#2a2a2a", radius=0.006)
    L.talk(op, 64, 90, rate=5)
    L.blink(op, [30, 100, 140])
    L.bone_rot(op, "head", 1, x=6, z=-8)
    cam = L.camera((-2.5, -0.75, 1.5), (0.1, 0.25, 1.3), lens=30)
    L.cam_move(cam, 1, (-2.5, -0.75, 1.5), (0.1, 0.25, 1.3), frames, (-2.25, -0.65, 1.5), (0.1, 0.25, 1.32))


# ------------------------------------------------------------------ the basement

def basement(frames):
    L.world("#cbb088")
    L.plane("floor", 12, 8, (0, -1.5, 0), None, rot=(0, 0, 0), mat=L.FLAT("#c9ab7c", "bsfloor"))
    for i in range(16):
        L.box("plank%d" % i, (12, 0.015, 0.002), (0, -5 + i * 0.45, 0.001), "#b49565", outl=False, flat=True)
    L.box("wall", (12, 0.2, 4.5), (0, 2.0, 2.25), None, outl=False, mat=L.brick_mat("#cdb48a", "#b59c74", 3.0, "bsw"))
    L.box("win", (0.7, 0.05, 0.45), (2.4, 1.88, 3.1), "#e6efe8", outl=0.02)
    L.box("ceilbeam", (12, 0.4, 0.35), (0, 0.4, 4.2), "#3f5f86", outl=0.03)
    for x in (-3.2, -1.6, 1.6, 3.2):
        L.box("post%.0f" % x, (0.12, 0.12, 4.2), (x, 1.75, 2.1), "#8a9a8a", outl=0.015)
    L.cyl("lampc", 0.01, 0.6, (-2.5, 0.6, 3.9), "#333333", outl=False)
    L.cyl("lamps", 0.05, 0.16, (-2.5, 0.6, 3.55), "#59625c", r2=0.22)
    # rails
    for y in (-0.15, 0.15):
        L.box("rail%.2f" % y, (12, 0.06, 0.08), (0, y, 0.06), "#6a6f72", outl=0.01)
    for i in range(30):
        L.box("tie%d" % i, (0.12, 0.6, 0.03), (-6 + i * 0.4, 0, 0.015), "#7a5a3a", outl=False, flat=True)
    rig = L.empty("move")             # everything that belongs to the building moves with this
    col = L.empty("column", parent=rig)
    L.box("col", (0.32, 0.32, 3.5), (0, 0, 2.45), "#3f5f86", parent=col, outl=0.025)
    L.box("colplate", (0.5, 0.5, 0.05), (0, 0, 0.72), "#34506f", parent=col, outl=0.015)
    for k in range(6):
        L.sph("colriv%d" % k, 0.02, (-0.08 + (k % 2) * 0.16, -0.17, 0.9 + (k // 2) * 0.12), "#9fb4c8", parent=col,
              outl=False, flat=True)
    beam = L.empty("beam", parent=rig)
    L.box("beam_web", (2.3, 0.18, 0.22), (0, 0, 0), "#3f5f86", parent=beam, outl=0.02)
    L.box("beam_top", (2.3, 0.3, 0.05), (0, 0, 0.13), "#4f6f96", parent=beam, outl=0.015)
    L.box("beam_bot", (2.3, 0.3, 0.05), (0, 0, -0.13), "#4f6f96", parent=beam, outl=0.015)
    for k in range(10):
        L.sph("briv%d" % k, 0.018, (-1.05 + k * 0.233, -0.1, 0.0), "#c9b878", parent=beam, outl=False, flat=True)
    w1 = L.character("w1", shirt="#6f8f6a", pants="#55534a", hat="hardhat", hair="#5a3a22", tie=None,
                     at=(-1.45, -0.35, 0), rot=-90)
    w2 = L.character("w2", shirt="#8a3f4f", pants="#55534a", hat="hardhat", hair="#3a2618", tie=None,
                     at=(1.45, -0.35, 0), rot=90)
    for w in (w1, w2):
        L.pole_to(w, "L", 1, (0.6, 0.3, 0.5))
        L.pole_to(w, "R", 1, (-0.6, 0.3, 0.5))
        L.blink(w, list(range(30, frames, 60)))
    return rig, col, beam, w1, w2


def grip_beam(w, beam, frames, sign, reach=0.95):
    """Both hands on the beam end nearest this worker (sign -1 left end, +1 right end)."""
    for side, dy in (("L", -0.12), ("R", 0.12)) if sign < 0 else (("L", 0.12), ("R", -0.12)):
        def fn(f, side=side, dy=dy):
            return beam.matrix_world @ Vector((sign * reach, dy - 0.03, 0.02))
        follow_hand(w, side, frames, fn)


def bs_cam(frames, x0=0.0, x1=0.0):
    cam = L.camera((x0, -7.2, 1.7), (x0, 0.5, 1.45), lens=26)
    L.cam_move(cam, 1, (x0, -7.2, 1.7), (x0, 0.5, 1.45), frames, (x1, -6.8, 1.7), (x1, 0.5, 1.45))


def s12(frames, t0):
    rig, col, beam, w1, w2 = basement(frames)
    L.key(beam, 1, loc=(0, -0.35, 0.35))
    L.key(beam, 40, loc=(0, -0.35, 0.65))
    L.key(beam, 70, loc=(0, -0.05, 0.62))
    L.key(beam, frames, loc=(0, -0.05, 0.62))
    grip_beam(w1, beam, frames, -1)
    grip_beam(w2, beam, frames, +1)
    for w, s in ((w1, -1), (w2, 1)):
        L.bone_rot(w, "chest", 1, x=-14)
        L.bone_rot(w, "chest", 40, x=-4)
        L.bone_rot(w, "head", 1, x=10)
        L.bone_rot(w, "head", 80, x=-4)
    # bolts go in, one by one
    for k in range(4):
        b = L.box("bolt%d" % k, (0.05, 0.05, 0.05), (-0.25 + (k % 2) * 0.5, -0.24, 0.55 + (k // 2) * 0.14),
                  "#d6c27a", outl=0.006)
        L.hide_between(b, 95 + k * 12)
    L.talk(w1, 100, 125)
    bs_cam(frames)


def roller_cart(name, parent=None):
    cart = L.empty(name, parent=parent)
    L.box(name + "_bed", (1.6, 0.4, 0.06), (0, 0, 0.36), "#6a7a8a", parent=cart, outl=0.015)
    rollers = []
    for k in range(5):
        r = L.empty(name + "_r%d" % k, (-0.6 + k * 0.3, 0, 0.21), parent=cart)
        L.cyl(name + "_rc%d" % k, 0.12, 0.42, (0, 0, 0), "#9fb0be", rot=(90, 0, 0), parent=r, outl=0.012)
        L.box(name + "_rs%d" % k, (0.2, 0.43, 0.03), (0, 0, 0), "#7d8e9c", parent=r, outl=False, flat=True)
        rollers.append(r)
    return cart, rollers


def s13(frames, t0):
    rig, col, beam, w1, w2 = basement(frames)
    jack = L.empty("jack", (-0.55, -0.05, 0))
    L.box("jack_base", (0.3, 0.3, 0.12), (0, 0, 0.06), "#c0603a", parent=jack, outl=0.012)
    screw = L.cyl("jack_screw", 0.05, 0.4, (0, 0, 0.3), "#8a8a8a", parent=jack, outl=0.008)
    lever = L.empty("lever", (0.12, -0.05, 0.2), parent=jack)
    L.cyl("lever_bar", 0.015, 0.5, (0, -0.25, 0), "#5a5a5a", rot=(90, 0, 0), parent=lever, outl=0.005)
    for f, a in ((1, 0), (20, 0), (30, 25), (40, 0), (50, 25), (60, 0), (70, 25), (80, 0)):
        L.key(lever, f, rot=(a, 0, 0))
    L.key(beam, 1, loc=(0, -0.05, 0.62))
    L.key(beam, 20, loc=(0, -0.05, 0.62))
    L.key(beam, 80, loc=(0, -0.05, 0.72))
    L.key(beam, frames, loc=(0, -0.05, 0.72))
    L.key(col, 1, loc=(0, 0, 0))
    L.key(col, 20, loc=(0, 0, 0))
    L.key(col, 80, loc=(0, 0, 0.1))
    cart, rollers = roller_cart("cart")
    L.key(cart, 1, loc=(3.2, -0.05, 0))
    L.key(cart, 78, loc=(3.2, -0.05, 0))
    L.key(cart, 118, loc=(0.1, -0.05, 0))
    for r in rollers:
        L.key(r, 78, rot=(0, 0, 0))
        L.key(r, 118, rot=(0, -360 * 3.1 / (2 * math.pi * 0.12) / 3, 0))
    # worker one pumps the jack lever, worker two pushes the roller cart in
    def lever_end(f):
        return lever.matrix_world @ Vector((0, -0.48, 0.0))
    follow_hand(w1, "R", frames, lever_end)
    follow_hand(w1, "L", frames, lambda f: lever.matrix_world @ Vector((0, -0.36, 0.0)))
    L.key(w1.root, 1, loc=(-0.75, -0.8, 0), rot=(0, 0, -20))
    L.bone_rot(w1, "chest", 1, x=-32)
    L.bone_rot(w1, "head", 1, x=-12)
    L.sit(w1, 0.5) if False else None
    for s in ("L", "R"):
        L.bone_rot(w1, "thigh." + s, 1, x=-60)
        L.bone_rot(w1, "shin." + s, 1, x=70)
    w1.arm.location = (0, 0, -0.17)
    L.key(w2.root, 1, loc=(2.3, -0.4, 0), rot=(0, 0, 90))
    L.key(w2.root, 78, loc=(2.3, -0.4, 0), rot=(0, 0, 90))
    L.key(w2.root, 118, loc=(1.35, -0.4, 0), rot=(0, 0, 90))
    L.walk_cycle(w2, 78, 118)
    follow_hand(w2, "L", frames, lambda f: cart.matrix_world @ Vector((0.82, -0.12, 0.38)))
    follow_hand(w2, "R", frames, lambda f: cart.matrix_world @ Vector((0.82, 0.12, 0.38)))
    L.bone_rot(w2, "chest", 1, x=-25)
    bs_cam(frames)


def s14(frames, t0):
    rig, col, beam, w1, w2 = basement(frames)
    L.key(beam, 1, loc=(0, -0.05, 0.72))
    col.location = (0, 0, 0.1)
    cart, rollers = roller_cart("cart", parent=rig)
    cart.location = (0.1, -0.05, 0)
    L.key(rig, 1, loc=(0, 0, 0))
    L.key(rig, 10, loc=(0, 0, 0))
    L.key(rig, frames, loc=(0.9, 0, 0))
    for r in rollers:
        L.key(r, 10, rot=(0, 0, 0))
        L.key(r, frames, rot=(0, math.degrees(0.9 / 0.12) * 0.5, 0))
    L.key(w1.root, 1, loc=(-1.45, -0.35, 0), rot=(0, 0, -90))
    L.key(w1.root, 10, loc=(-1.45, -0.35, 0), rot=(0, 0, -90))
    L.key(w1.root, frames, loc=(-0.55, -0.35, 0), rot=(0, 0, -90))
    L.key(w2.root, 1, loc=(1.45, -0.35, 0), rot=(0, 0, 90))
    L.key(w2.root, 10, loc=(1.45, -0.35, 0), rot=(0, 0, 90))
    L.key(w2.root, frames, loc=(2.35, -0.35, 0), rot=(0, 0, 90))
    for w in (w1, w2):
        L.set_interp(w.root, "LINEAR")
        L.walk_cycle(w, 10, frames - 4, period=22, amp=14)
    L.set_interp(rig, "LINEAR")
    # worker one pushes the beam, worker two guides it
    follow_hand(w1, "L", frames, lambda f: beam.matrix_world @ Vector((-1.12, -0.12, 0.02)))
    follow_hand(w1, "R", frames, lambda f: beam.matrix_world @ Vector((-1.12, 0.12, 0.02)))
    follow_hand(w2, "L", frames, lambda f: beam.matrix_world @ Vector((1.12, 0.12, 0.02)))
    follow_hand(w2, "R", frames, lambda f: beam.matrix_world @ Vector((1.12, -0.12, 0.02)))
    L.bone_rot(w1, "chest", 1, x=-18)
    bs_cam(frames, 0.0, 0.6)


# ------------------------------------------------------------------ the cutaway section

def section(frames):
    L.world("#bfc9c6")
    L.box("earth", (40, 0.2, 6), (0, 1.4, -3), "#8f7458", outl=False, flat=True)
    L.box("street", (40, 1.2, 0.12), (0, 0.4, -0.06), "#6f6a62", outl=False, flat=True)
    import random
    rnd = random.Random(5)
    for i in range(14):
        h = rnd.uniform(3, 9)
        L.box("sk%d" % i, (2.4, 0.2, h), (-14 + i * 2.3, 6, h / 2), "#a9b3b1", outl=False, flat=True)
    bld = L.empty("bld", (0, 0, 0))
    wall = "#e3d9c2"
    L.box("b_back", (6, 0.1, 13), (2.5, 1.2, 3.5), "#d8cdb4", parent=bld, outl=False, flat=True)
    L.box("b_lwall", (0.25, 1.0, 13), (-0.5, 0.6, 3.5), wall, parent=bld, outl=0.04)
    L.box("b_rwall", (0.25, 1.0, 13), (5.5, 0.6, 3.5), wall, parent=bld, outl=0.04)
    for k, z in enumerate((-3.0, 0.0, 3.0, 6.0, 9.0, 10.0)):
        L.box("b_floor%d" % k, (6.2, 1.0, 0.2), (2.5, 0.6, z), "#bca98a", parent=bld, outl=0.03)
    for k, z in enumerate((1.5, 4.5, 7.5)):
        L.box("b_win%d" % k, (0.12, 0.2, 1.2), (-0.5, 0.0, z), "#9fb6c2", parent=bld, outl=0.02)
    # the switchboard upstairs
    L.box("sbd", (2.0, 0.15, 1.6), (2.5, 1.0, 7.4), "#2f4a3f", parent=bld, outl=0.03)
    for r in range(4):
        for c in range(8):
            L.cyl("sbj%d_%d" % (r, c), 0.05, 0.02, (1.7 + c * 0.23, 0.9, 6.9 + r * 0.35), "#d8d0b4",
                  rot=(90, 0, 0), parent=bld, outl=False, flat=True)
    L.box("sbdesk", (2.2, 0.5, 0.12), (2.5, 0.7, 6.55), "#8a6a46", parent=bld, outl=0.02)
    # the wire: switchboard down the riser to the basement, out through the wall
    path = [Vector((3.6, 0.5, 7.0)), Vector((5.1, 0.5, 7.0)), Vector((5.1, 0.5, -2.0)), Vector((-0.4, 0.5, -2.0))]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        c = (a + b) / 2
        d = b - a
        L.box("riser%d" % i, (abs(d.x) + 0.08, 0.08, abs(d.z) + 0.08), c, "#3d6b55", parent=bld, outl=0.012)
    entry = L.empty("entry", (-0.65, 0.5, -2.0), parent=bld)
    jb = L.empty("jbox", (-2.6, 0.5, -2.0))
    L.box("jb_body", (0.8, 0.6, 0.9), (0, -0.45, 0.1), "#8d948f", parent=jb, outl=0.03)
    L.box("jb_lid", (0.9, 0.7, 0.12), (0, -0.45, 0.6), "#7c837e", parent=jb, outl=0.02)
    jend = L.empty("jend", (0.45, 0, 0), parent=jb)
    return bld, entry, jend, path


def cable_between(name, a, b, frames, length_fn):
    """A thick cable from a to b whose slack follows length_fn(frame) (the cable's real length)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.09
    cu.bevel_resolution = 3
    n = 24
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    o = bpy.data.objects.new(name, cu)
    L.K._link(o)
    cu.materials.append(L.M("#3d6b55", "cablemat"))
    L.K.outline(o, width=0.025, color=L.INK)
    sc = bpy.context.scene
    for f in list(range(1, frames + 1, 2)) + [frames]:
        sc.frame_set(f)
        A = a.matrix_world.translation.copy()
        B = b.matrix_world.translation.copy()
        d = (B - A).length
        Lc = max(d, length_fn(f))
        sag = math.sqrt(max(0.0, Lc * Lc - d * d)) * 0.42
        for i, p in enumerate(sp.points):
            t = i / (n - 1)
            q = A.lerp(B, t)
            q.z -= sag * 4 * t * (1 - t)
            p.co = (q.x, q.y, q.z, 1.0)
            p.keyframe_insert("co", frame=f)
    sc.frame_set(1)
    return o


def pulses(name, pts_fn, frames, count=3, speed=1.0, start=1, color="#ffd75a"):
    for k in range(count):
        s = L.sph("%s%d" % (name, k), 0.16, (0, 0, 0), color, flat=True, outl=0.02)
        sc = bpy.context.scene
        for f in list(range(1, frames + 1, 2)) + [frames]:
            sc.frame_set(f)
            pts = pts_fn(f)
            u = ((f - start) * 0.012 * speed + k / count) % 1.0 if f >= start else 0.0
            # walk the polyline by arc length
            segs = list(zip(pts, pts[1:]))
            total = sum((b - a).length for a, b in segs)
            dist = u * total
            for a, b in segs:
                ln = (b - a).length
                if dist <= ln:
                    s.location = a.lerp(b, dist / max(ln, 1e-6))
                    break
                dist -= ln
            s.keyframe_insert("location", frame=f)
            s.hide_render = f < start
            s.keyframe_insert("hide_render", frame=f)
        sc.frame_set(1)


def section_cam(frames, z0, z1, x0=0.0, x1=0.0, s0=12, s1=12):
    cam = L.camera((x0, -40, z0), (x0, 0, z0), ortho=s0)
    L.cam_move(cam, 1, (x0, -40, z0), (x0, 0, z0), frames, (x1, -40, z1), (x1, 0, z1))
    cam.data.ortho_scale = s0
    cam.data.keyframe_insert("ortho_scale", frame=1)
    cam.data.ortho_scale = s1
    cam.data.keyframe_insert("ortho_scale", frame=frames)
    return cam


def s16(frames, t0):
    bld, entry, jend, path = section(frames)
    move0, move1 = fr(73.9, t0), fr(76.0, t0)
    L.key(bld, 1, loc=(0, 0, 0))
    L.key(bld, move0, loc=(0, 0, 0))
    L.key(bld, move1, loc=(1.2, 0, 0))
    L.key(bld, frames, loc=(1.2, 0, 0))
    cable_between("cable", jend, entry, frames, lambda f: 1.75)
    L.upd()

    def pts(f):
        off = bld.matrix_world.translation
        return [p + off + Vector((0, -0.3, 0)) for p in path] + [jend.matrix_world.translation + Vector((0, -0.3, 0))]
    pulses("sig", pts, frames, count=4, speed=1.3)
    # the street box stays put: a ring marks it
    ring = L.cyl("ring", 0.7, 0.02, (-2.6, -0.9, -1.9), "#f2d36b", rot=(90, 0, 0), flat=True, outl=False)
    L.cyl("ringhole", 0.6, 0.03, (-2.6, -0.92, -1.9), "#8f7458", rot=(90, 0, 0), flat=True, outl=False, parent=None)
    L.hide_between(ring, fr(76.3, t0))
    L.key(ring, fr(76.3, t0), scale=(0.6, 0.6, 1))
    L.key(ring, fr(77.0, t0), scale=(1.1, 1.1, 1))
    section_cam(frames, 7.2, -1.0, 2.5, 0.0, 9, 12)


def s18(frames, t0):
    bld, entry, jend, path = section(frames)
    L.key(bld, 1, loc=(0, 0, 0))
    L.key(bld, 12, loc=(0, 0, 0))
    L.key(bld, frames - 10, loc=(2.6, 0, 0))
    # the spliced cable is longer than the gap: its slack lets the building roll away
    cable_between("cable", jend, entry, frames, lambda f: 4.5)
    L.upd()

    def pts(f):
        off = bld.matrix_world.translation
        return [p + off + Vector((0, -0.3, 0)) for p in path]
    pulses("sig", pts, frames, count=4, speed=1.3)
    section_cam(frames, -0.8, -0.8, 0.4, 1.4, 12, 12)


# ------------------------------------------------------------------ the cable crew

def s17(frames, t0):
    L.world("#bdb39f")
    L.plane("floor", 10, 6, (0, -1.5, 0), None, rot=(0, 0, 0), mat=L.FLAT("#b78a5e", "crfloor"))
    L.box("wall", (10, 0.2, 4), (0, 1.6, 2), "#bdb5a3", outl=False)
    L.box("wallband", (10, 0.12, 0.1), (0, 1.5, 1.2), "#9c927e", outl=False, flat=True)
    L.box("hwin", (1.0, 0.05, 0.5), (-1.8, 1.48, 2.6), "#5c6f78", outl=0.02)
    L.desk("bench", (0, 0.65, 0), w=3.6, d=0.6, h=0.85, drawers=False, color="#8a6a46")
    drum = L.empty("drum", (1.75, 0.65, 0.85))
    L.cyl("drum_core", 0.25, 0.4, (0, 0, 0.42), "#7a5a3a", rot=(90, 0, 0), parent=drum)
    for y in (-0.22, 0.22):
        L.cyl("drum_fl%.2f" % y, 0.42, 0.04, (0, y, 0.42), "#a57d4a", rot=(90, 0, 0), parent=drum)
    L.cyl("drum_wind", 0.31, 0.36, (0, 0, 0.42), "#3d6b55", rot=(90, 0, 0), parent=drum)
    w1 = L.character("cw1", shirt="#3f6b74", pants="#4f4d48", hat="cap", hair="#5a3a22", tie=None,
                     at=(-0.42, 0.0, 0), rot=-75)
    w2 = L.character("cw2", shirt="#8a3f4f", pants="#4f4d48", hat="cap", hair="#3a2618", tie=None,
                     at=(0.42, 0.0, 0), rot=75)
    for w in (w1, w2):
        L.pole_to(w, "L", 1, (0.6, 0.3, 0.5))
        L.pole_to(w, "R", 1, (-0.6, 0.3, 0.5))
        L.blink(w, list(range(25, frames, 64)))
    ea = L.empty("endA")
    eb = L.empty("endB")
    meet = fr(81.6, t0)
    L.key(ea, 1, loc=(-0.42, 0.2, 1.0))
    L.key(ea, 20, loc=(-0.42, 0.2, 1.0))
    L.key(ea, meet, loc=(-0.03, 0.2, 1.02))
    L.key(eb, 1, loc=(0.42, 0.2, 1.0))
    L.key(eb, 20, loc=(0.42, 0.2, 1.0))
    L.key(eb, meet, loc=(0.03, 0.2, 1.02))
    for e in (ea, eb):
        L.key(e, meet + 50, loc=(e.location.x, 0.2, 1.02))
        L.key(e, frames, loc=(e.location.x, 0.2, 0.98))
    for e, sx in ((ea, -1), (eb, 1)):
        tip = L.cyl(e.name + "_tip", 0.035, 0.12, (sx * 0.06, 0, 0), "#3d6b55", rot=(0, 90, 0), parent=e, outl=0.008)
        L.cyl(e.name + "_cu", 0.02, 0.03, (-sx * 0.0, 0, 0), "#d08a4a", rot=(0, 90, 0), parent=e, outl=False)
    a_start = L.empty("aS", (-2.4, 0.75, 0.88))
    b_start = L.empty("bS", (1.45, 0.62, 1.4))
    ta = L.empty("taA", (-0.12, 0, 0), parent=ea)
    tb = L.empty("taB", (0.12, 0, 0), parent=eb)
    L.cord("cableA", a_start, ta, frames, sag=0.08, color="#3d6b55", radius=0.035)
    L.cord("cableB", b_start, tb, frames, sag=0.2, color="#3d6b55", radius=0.035)
    sleeve = L.cyl("sleeve", 0.05, 0.2, (0.3, 0.2, 1.02), "#c9853f", rot=(0, 90, 0), outl=0.01)
    L.hide_between(sleeve, meet + 2)
    L.key(sleeve, meet + 2, loc=(0.32, 0.2, 1.02))
    L.key(sleeve, meet + 28, loc=(0.0, 0.2, 1.02))
    L.key(sleeve, frames, loc=(0.0, 0.2, 0.98))
    follow_hand(w1, "R", frames, lambda f: ea.matrix_world @ Vector((-0.06, -0.05, -0.02)))
    follow_hand(w1, "L", frames, lambda f: ea.matrix_world @ Vector((-0.2, 0.0, -0.03)))
    follow_hand(w2, "L", frames, lambda f: eb.matrix_world @ Vector((0.06, -0.05, -0.02)))
    follow_hand(w2, "R", frames, lambda f: eb.matrix_world @ Vector((0.2, 0.0, -0.03)))
    for w in (w1, w2):
        L.bone_rot(w, "head", 1, x=14)
        L.bone_rot(w, "chest", 1, x=-8)
    L.talk(w2, meet + 30, meet + 60)
    L.smile(w2, meet + 62)
    cam = L.camera((0.0, -4.4, 1.45), (0.0, 0.3, 1.05), lens=28)
    L.cam_move(cam, 1, (0.0, -4.4, 1.45), (0.0, 0.3, 1.05), frames, (0.0, -3.8, 1.4), (0.0, 0.3, 1.05))


SHOTS = {"s07": s07, "s15": s15, "s09": s09, "s11": s11, "s10": s10, "s12": s12, "s13": s13, "s14": s14,
         "s16": s16, "s18": s18, "s17": s17}

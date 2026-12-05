"""Indiana Bell Short, Blender rebuild: shared library (characters, props, sets).

Characters stand on a real armature. Every arm is a shoulder ball, an upper arm and a forearm
parented to their own bones, so an arm can never come off the wrong shoulder. Hands are driven by
IK targets, and each elbow has a pole target set behind and outside the elbow, so arms always bend
the way a human elbow bends.

World axes: Z up, characters face -Y at rest, the camera usually sits on the -Y side, +X is screen
right. A character's own right hand is on -X when it faces the camera.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector

KIT = os.environ.get("GD_KIT_DIR")
if KIT and KIT not in sys.path:
    sys.path.insert(0, KIT)
import gd_kit as K  # noqa: E402

FPS = 24
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK = "#2a2119"

SKIN = "#f2c9a0"


# ---------------------------------------------------------------------------- scene setup

def setup(frames, width=540, height=960, samples=8):
    K.reset(fps=FPS, width=width, height=height, engine="CYCLES", samples=samples)
    K.look("toon3d")
    K._S["toon_dir"] = Vector((-0.45, -0.7, 0.55)).normalized()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.use_adaptive_sampling = False
    sc.render.threads_mode = "AUTO"
    return sc


def world(color):
    K.world_color(color, 1.0)


def upd():
    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------- materials and meshes

def M(color, name=None):
    return K.mat(name or ("m" + color.strip("#")), color)


def FLAT(color, name=None):
    return K.glow(name or ("f" + color.strip("#")), color, 1.0)


def checker_mat(c1, c2, scale=2.0, name="checker"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = K._rgba(c1)
    ck.inputs["Color2"].default_value = K._rgba(c2)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def brick_mat(brick, mortar, scale=4.0, name="brick", axis="XZ"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.inputs["Scale"].default_value = scale
    bt.inputs["Color1"].default_value = K._rgba(brick)
    bt.inputs["Color2"].default_value = K._rgba(brick, 0.92)
    bt.inputs["Mortar"].default_value = K._rgba(mortar)
    bt.inputs["Mortar Size"].default_value = 0.018
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    a, b = axis[0], axis[1]
    nt.links.new(sep.outputs[a], comb.inputs[0])
    nt.links.new(sep.outputs[b], comb.inputs[1])
    nt.links.new(comb.outputs[0], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def stripe_mat(c1, c2, scale=20.0, name="stripe"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_profile = "SIN"
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = K._rgba(c1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = K._rgba(c2)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _mk(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False, outl=True, parent=None, scale=None):
    o = K._obj(name, bm, [mat], loc=loc, rot=rot, smooth=smooth, outl=False, parent=parent)
    if scale:
        o.scale = scale
    if outl:
        w = outl if isinstance(outl, float) else None
        K.outline(o, width=w, color=INK)
        md = o.modifiers.get("gd_outline")
        if md:
            md.use_even_offset = False
    return o


def box(name, size, loc, color, rot=(0, 0, 0), outl=True, parent=None, flat=False, mat=None):
    bm = bmesh.new()
    K._bm_box(bm, size)
    m = mat or (FLAT(color) if flat else M(color))
    return _mk(name, bm, m, loc, rot, outl=outl, parent=parent)


def cyl(name, r, h, loc, color, rot=(0, 0, 0), r2=None, seg=24, outl=True, parent=None, flat=False, mat=None):
    bm = bmesh.new()
    K._bm_cyl(bm, r, h, seg=seg, r2=r2)
    m = mat or (FLAT(color) if flat else M(color))
    return _mk(name, bm, m, loc, rot, smooth=True, outl=outl, parent=parent)


def sph(name, r, loc, color, scale=None, outl=True, parent=None, seg=24, flat=False, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    m = FLAT(color) if flat else M(color)
    return _mk(name, bm, m, loc, rot, smooth=True, outl=outl, parent=parent, scale=scale)


def capsule(name, a, b, r, color, outl=True, parent=None, flat=False):
    bm = bmesh.new()
    K._bm_capsule(bm, a, b, r, seg=20)
    m = FLAT(color) if flat else M(color)
    return _mk(name, bm, m, smooth=True, outl=outl, parent=parent)


def plane(name, w, h, loc, color, rot=(90, 0, 0), parent=None, flat=True, mat=None, outl=False):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= h
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x / w + 0.5, lp.vert.co.y / h + 0.5)
    m = mat or (FLAT(color) if flat else M(color))
    return _mk(name, bm, m, loc, rot, outl=outl, parent=parent)


_FONTS = {}


def font(path):
    if path not in _FONTS:
        _FONTS[path] = bpy.data.fonts.load(path)
    return _FONTS[path]


def text(name, body, loc, size, color, rot=(90, 0, 0), fnt=SERIF, align="CENTER", parent=None, extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = font(fnt)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    o = bpy.data.objects.new(name, cu)
    K._link(o)
    cu.materials.append(FLAT(color))
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    K._link(e)
    e.empty_display_size = 0.05
    e.location = loc
    if parent:
        e.parent = parent
    return e


def key(obj, frame, loc=None, rot=None, scale=None, interp=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot is not None:
        obj.rotation_euler = [math.radians(a) for a in rot]
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert("scale", frame=frame)
    if interp:
        set_interp(obj, interp)


def set_interp(idb, interp):
    for fc in K._fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def hide_between(obj, f_show, f_hide=None):
    """Make obj visible from f_show (and hidden again from f_hide)."""
    def st(f, h):
        obj.hide_render = h
        obj.keyframe_insert("hide_render", frame=f)
    if f_show > 1:
        st(1, True)
    st(f_show, False)
    if f_hide:
        st(f_hide, True)
    for fc in K._fcurves(obj):
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def camera(loc, target, lens=35.0, ortho=None, name="cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24.0
    cd.clip_start, cd.clip_end = 0.05, 800
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    cam = bpy.data.objects.new(name, cd)
    K._link(cam)
    aim(cam, loc, target)
    bpy.context.scene.camera = cam
    return cam


def aim(cam, loc, target, frame=None):
    cam.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
    if frame is not None:
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)


def cam_move(cam, f0, loc0, tgt0, f1, loc1, tgt1):
    aim(cam, loc0, tgt0, f0)
    aim(cam, loc1, tgt1, f1)


# ---------------------------------------------------------------------------- characters

class Char:
    pass


def _bones(sh_x=0.17):
    B = []
    B.append(("hips", None, (0, 0, 0.58), (0, 0, 0.74)))
    B.append(("chest", "hips", (0, 0, 0.74), (0, 0, 1.06)))
    B.append(("head", "chest", (0, 0, 1.06), (0, 0, 1.42)))
    for s, sx in (("L", 1), ("R", -1)):
        sh = (sx * sh_x, 0.0, 1.01)
        el = (sx * (sh_x + 0.04), 0.03, 0.77)
        wr = (sx * (sh_x + 0.05), -0.03, 0.55)
        hd = (sx * (sh_x + 0.05), -0.04, 0.49)
        B.append(("upper_arm." + s, "chest", sh, el))
        B.append(("forearm." + s, "upper_arm." + s, el, wr))
        B.append(("hand." + s, "forearm." + s, wr, hd))
        B.append(("thigh." + s, "hips", (sx * 0.085, 0, 0.58), (sx * 0.085, -0.01, 0.31)))
        B.append(("shin." + s, "thigh." + s, (sx * 0.085, -0.01, 0.31), (sx * 0.085, 0, 0.06)))
    return B


def character(name, shirt="#7f9b72", pants="#6b6658", skin=SKIN, hat=None, hair="#5a3a22",
              tie="#9b4a3a", vest=None, sleeves=None, skirt=None, hairstyle="short", collar="#f3eee0",
              shoes="#3a2c24", at=(0, 0, 0), rot=0.0, female=False, headset=False, scale=1.0):
    ch = Char()
    ch.name = name
    root = empty(name, (0, 0, 0))
    arm = K._make_armature(name + "_rig", _bones())
    arm.parent = root
    ch.root, ch.arm = root, arm
    ch.parts = {}
    sleeves = sleeves or shirt
    torso_c = vest or shirt

    def bp(o, bone):
        K._bone_parent(o, arm, bone)
        return o

    # torso: a rounded tapered body
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        wide = 0.205 if z > 0 else 0.19
        v.co.x *= wide * (0.95 + 0.08 * z)
        v.co.y *= 0.135
        v.co.z = 0.83 + z * 0.25
    torso = bp(_mk(name + "_torso", bm, M(torso_c), smooth=True), "chest")
    ch.parts["torso"] = torso
    if vest:
        # shirt shows at the shoulders under a vest
        for s, sx in (("L", 1), ("R", -1)):
            bp(sph(name + "_shoulder_shirt" + s, 0.075, (sx * 0.15, 0, 1.0), sleeves), "chest")
    # collar and tie
    col = sph(name + "_collar", 0.06, (0, -0.085, 1.045), collar, scale=(1.25, 0.7, 0.45), outl=0.005)
    bp(col, "chest")
    for s, sx in (("L", 1), ("R", -1)):
        cp = sph(name + "_cpt" + s, 0.03, (sx * 0.035, -0.12, 1.02), collar, scale=(1.0, 0.5, 0.8), outl=0.004)
        bp(cp, "chest")
    if tie:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.042, radius2=0.026, depth=0.21)
        t = _mk(name + "_tie", bm, M(tie), loc=(0, -0.133, 0.93), rot=(0, 0, 45), outl=0.005)
        t.scale = (1, 0.4, 1)
        bp(t, "chest")
    # neck
    bp(cyl(name + "_neck", 0.05, 0.1, (0, 0, 1.08), skin, outl=False), "chest")
    # hips and legs
    if skirt:
        bm = bmesh.new()
        K._bm_cyl(bm, 0.2, 0.52, seg=24, r2=0.15)
        sk = _mk(name + "_skirt", bm, M(skirt), loc=(0, 0, 0.36), smooth=True)
        sk.scale = (1, 0.75, 1)
        bp(sk, "hips")
        for s, sx in (("L", 1), ("R", -1)):
            bp(capsule(name + "_leg" + s, (sx * 0.06, 0, 0.12), (sx * 0.06, 0, 0.06), 0.035, "#5a4a3e"), "shin." + s)
            bp(_shoe(name + "_shoe" + s, (sx * 0.065, -0.03, 0.03), shoes), "shin." + s)
    else:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
        for v in bm.verts:
            v.co.x *= 0.17
            v.co.y *= 0.12
            v.co.z = 0.62 + v.co.z * 0.09
        bp(_mk(name + "_pelvis", bm, M(pants), smooth=True), "hips")
        for s, sx in (("L", 1), ("R", -1)):
            x = sx * 0.085
            bp(capsule(name + "_thigh" + s, (x, 0, 0.6), (x, -0.01, 0.31), 0.065, pants), "thigh." + s)
            bp(capsule(name + "_shin" + s, (x, -0.01, 0.31), (x, 0, 0.07), 0.055, pants), "shin." + s)
            bp(_shoe(name + "_shoe" + s, (x, -0.035, 0.035), shoes), "shin." + s)
    # arms: every piece rides its own bone, so the arm is always on its own shoulder
    for s, sx in (("L", 1), ("R", -1)):
        sh = Vector((sx * 0.17, 0.0, 1.01))
        el = Vector((sx * 0.21, 0.03, 0.77))
        wr = Vector((sx * 0.22, -0.03, 0.55))
        bp(sph(name + "_shoulder" + s, 0.058, sh, sleeves), "upper_arm." + s)
        bp(capsule(name + "_upper" + s, sh, el, 0.05, sleeves), "upper_arm." + s)
        bp(capsule(name + "_fore" + s, el, wr + (wr - el).normalized() * -0.01, 0.045, sleeves), "forearm." + s)
        bp(cyl(name + "_cuff" + s, 0.047, 0.03, wr, collar if vest else sleeves, outl=0.006,
               rot=_rot_to(wr - el)), "forearm." + s)
        hand = sph(name + "_hand" + s, 0.045, wr + Vector((0, -0.005, -0.045)), skin, scale=(0.85, 0.8, 1.0))
        bp(hand, "hand." + s)
        ch.parts["hand" + s] = hand
    # head
    head_c = Vector((0, -0.01, 1.27))
    hd = sph(name + "_head", 0.2, head_c, skin, scale=(1.0, 0.95, 1.0), seg=32)
    bp(hd, "head")
    ch.parts["head"] = hd
    ch.head_c = head_c
    for s, sx in (("L", 1), ("R", -1)):
        bp(sph(name + "_ear" + s, 0.045, head_c + Vector((sx * 0.195, 0.0, -0.01)), skin, scale=(0.5, 0.8, 1)), "head")
    eyes = []
    for s, sx in (("L", 1), ("R", -1)):
        e = sph(name + "_eye" + s, 0.02, head_c + Vector((sx * 0.07, -0.183, 0.025)), "#231a14", outl=False,
                scale=(0.8, 0.5, 1.15), flat=True)
        bp(e, "head")
        eyes.append(e)
        b = box(name + "_brow" + s, (0.06, 0.012, 0.012), head_c + Vector((sx * 0.075, -0.18, 0.085)),
                hair if not female else "#4a2f1e", outl=False, flat=True)
        bp(b, "head")
        ch.parts["brow" + s] = b
        bl = sph(name + "_blush" + s, 0.03, head_c + Vector((sx * 0.11, -0.165, -0.04)), "#e8968a", outl=False,
                 scale=(1, 0.3, 0.6), flat=True)
        bp(bl, "head")
    ch.eyes = eyes
    bp(sph(name + "_nose", 0.022, head_c + Vector((0, -0.197, -0.01)), "#e9b48c", outl=0.004), "head")
    mouth = sph(name + "_mouth", 0.03, head_c + Vector((0, -0.178, -0.085)), "#5b2a22", outl=False,
                scale=(1.0, 0.4, 0.25), flat=True)
    bp(mouth, "head")
    ch.mouth = mouth
    # hair, hats
    if hairstyle != "none":
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.212)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < (0.02 if not female else -0.09)
                                   and not (v.co.y > 0.05 and v.co.z > -0.16)], context="VERTS")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.07 and v.co.z < 0.1], context="VERTS")
        hr = _mk(name + "_hair", bm, M(hair), loc=head_c + Vector((0, 0.008, 0.01)), smooth=True)
        bp(hr, "head")
        if female:
            bp(sph(name + "_bun", 0.085, head_c + Vector((0, 0.19, 0.03)), hair), "head")
    if hat == "cap":
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.225)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.0], context="VERTS")
        cap = _mk(name + "_cap", bm, M(hat_color(hat)), loc=head_c + Vector((0, 0.0, 0.065)), smooth=True)
        cap.scale = (1.04, 1.06, 0.62)
        bp(cap, "head")
        bm = bmesh.new()
        K._bm_cyl(bm, 0.14, 0.018, seg=24)
        brim = _mk(name + "_brim", bm, M("#8a6a46"), loc=head_c + Vector((0, -0.2, 0.075)), rot=(-10, 0, 0))
        brim.scale = (1.2, 0.75, 1)
        bp(brim, "head")
    elif hat == "hardhat":
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.215)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.0], context="VERTS")
        h = _mk(name + "_hardhat", bm, M("#a8875a"), loc=head_c + Vector((0, 0.01, 0.12)), smooth=True)
        h.scale = (1.05, 1.05, 0.85)
        bp(h, "head")
        bp(cyl(name + "_hhbrim", 0.25, 0.016, head_c + Vector((0, 0.0, 0.12)), "#8f7048"), "head")
    if headset:
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=False, radius=0.225, segments=24)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.12], context="VERTS")
        hs = cyl(name + "_hsband", 0.012, 0.3, head_c + Vector((0, 0, 0.2)), "#2c2c2c", rot=(0, 90, 0), outl=False)
        hs.scale = (1, 1, 1.4)
        bp(hs, "head")
        bp(cyl(name + "_hsear", 0.05, 0.03, head_c + Vector((0.2, 0, 0)), "#2c2c2c", rot=(0, 90, 0)), "head")
        bp(capsule(name + "_hsmic", head_c + Vector((0.2, -0.02, -0.03)), head_c + Vector((0.1, -0.2, -0.1)),
                   0.01, "#2c2c2c", outl=False), "head")
    # IK rig
    ch.tgt, ch.pole = {}, {}
    for s, sx in (("L", 1), ("R", -1)):
        t = empty(name + "_tgt" + s, (sx * 0.22, -0.04, 0.5), parent=root)
        p = empty(name + "_pole" + s, (sx * 0.55, 0.45, 0.6), parent=root)
        pb = arm.pose.bones["forearm." + s]
        c = pb.constraints.new("IK")
        c.target = t
        c.pole_target = p
        c.chain_count = 2
        c.use_tail = True
        ch.tgt[s], ch.pole[s] = t, p
        ch_ik = c
        ch_ik.pole_angle = 0.0
    _calibrate_poles(ch)
    root.location = at
    root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (scale, scale, scale)
    upd()
    ch.talk_keys = []
    return ch


def hat_color(h):
    return "#9a7b55"


def _shoe(name, loc, color):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.05
        v.co.y *= 0.09
        v.co.z *= 0.04
    return _mk(name, bm, M(color), loc=loc, smooth=True)


def _rot_to(d):
    q = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
    return [math.degrees(a) for a in q.to_euler()]


def _calibrate_poles(ch):
    """Pick the pole angle that puts each elbow on the pole side (the human bend)."""
    for s in ("L", "R"):
        c = ch.arm.pose.bones["forearm." + s].constraints[0]
        t, p = ch.tgt[s], ch.pole[s]
        keep_t, keep_p = t.location.copy(), p.location.copy()
        sx = 1 if s == "L" else -1
        t.location = (sx * 0.3, -0.25, 0.85)
        p.location = (sx * 0.6, 0.4, 0.6)
        best = None
        for ang in range(-180, 180, 15):
            c.pole_angle = math.radians(ang)
            upd()
            el = (ch.arm.matrix_world @ ch.arm.pose.bones["forearm." + s].head)
            pw = p.matrix_world.translation
            sh = ch.arm.matrix_world @ ch.arm.pose.bones["upper_arm." + s].head
            hw = t.matrix_world.translation
            axis = (hw - sh).normalized()
            def perp(v):
                v = v - sh
                return v - axis * v.dot(axis)
            d = perp(el).normalized().dot(perp(pw).normalized())
            if best is None or d > best[0]:
                best = (d, ang)
        c.pole_angle = math.radians(best[1])
        t.location, p.location = keep_t, keep_p
    upd()


def head_world(ch):
    upd()
    return ch.root.matrix_world @ ch.head_c


def ear_point(ch, side, out=0.0):
    """A point just outside the ear on this side, in the root's local space."""
    sx = 1 if side == "L" else -1
    return Vector((sx * (0.235 + out), -0.02, 1.25))


def hand_to(ch, side, frame, loc, interp=None):
    """Key the hand IK target of `side` at a root-local location."""
    t = ch.tgt[side]
    t.location = loc
    t.keyframe_insert("location", frame=frame)


def hand_world(ch, side, frame, world_loc):
    upd()
    loc = ch.root.matrix_world.inverted() @ Vector(world_loc)
    hand_to(ch, side, frame, loc)


def far_arm(ch, side):
    """Hide the arm on the far side of a character seen in profile: tuck the hand behind the hip and
    leave the arm out of the render, so no second arm shows on the near side."""
    sx = 1 if side == "L" else -1
    hand_to(ch, side, 1, (sx * 0.16, 0.14, 0.62))
    for part in ("_shoulder", "_upper", "_fore", "_cuff", "_hand"):
        o = bpy.data.objects.get(ch.name + part + side)
        if o:
            o.hide_render = True


def pole_to(ch, side, frame, loc):
    p = ch.pole[side]
    p.location = loc
    p.keyframe_insert("location", frame=frame)


def rest_arm(ch, side, frame, fwd=0.0):
    sx = 1 if side == "L" else -1
    hand_to(ch, side, frame, (sx * 0.23, -0.06 - fwd, 0.52 + fwd * 0.3))


def bone_rot(ch, bone, frame, x=0.0, y=0.0, z=0.0):
    """Rotate a bone by armature-space angles (degrees): x nods forward (negative tips the head down),
    z turns toward the character's left."""
    pb = ch.arm.pose.bones[bone]
    b = ch.arm.data.bones[bone]
    R = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()
    ml = b.matrix_local
    pb.rotation_mode = "XYZ"
    m = ml.inverted() @ R @ ml
    if b.parent:
        # undo the parent's own armature space rotation so angles stay armature-space
        pass
    pb.rotation_euler = m.to_euler("XYZ")
    pb.keyframe_insert("rotation_euler", frame=frame)


def sit(ch, seat_h=0.5):
    """Seated legs: thighs forward, shins down. Hips are lowered onto the seat."""
    for s in ("L", "R"):
        bone_rot(ch, "thigh." + s, 1, x=-88)
        bone_rot(ch, "shin." + s, 1, x=88)
    ch.arm.location = (0, 0, seat_h - 0.6)


def walk_cycle(ch, f0, f1, period=18, amp=22):
    for f in range(f0, f1 + 1, 3):
        ph = (f - f0) / period * 2 * math.pi
        a = math.sin(ph) * amp
        for s, sg in (("L", 1), ("R", -1)):
            bone_rot(ch, "thigh." + s, f, x=a * sg)
            bone_rot(ch, "shin." + s, f, x=max(0.0, -math.sin(ph) * sg) * amp * 1.2)
    for s in ("L", "R"):
        bone_rot(ch, "thigh." + s, f1 + 3, x=0)
        bone_rot(ch, "shin." + s, f1 + 3, x=0)


def blink(ch, frames):
    for e in ch.eyes:
        sc = e.scale.copy()
        for f in frames:
            for df, k in ((-2, 1.0), (0, 0.12), (2, 1.0)):
                e.scale = (sc.x, sc.y, sc.z * k)
                e.keyframe_insert("scale", frame=max(1, f + df))
        e.scale = sc


def talk(ch, f0, f1, rate=5):
    m = ch.mouth
    sc = m.scale.copy()
    m.scale = sc
    m.keyframe_insert("scale", frame=max(1, f0 - 1))
    f = f0
    i = 0
    while f < f1:
        k = (2.6, 1.6, 3.2, 1.3)[i % 4]
        m.scale = (sc.x * (0.75 if k > 2 else 1.0), sc.y, sc.z * k)
        m.keyframe_insert("scale", frame=f)
        f += rate
        m.scale = (sc.x, sc.y, sc.z * 0.9)
        m.keyframe_insert("scale", frame=f)
        f += rate - 1
        i += 1
    m.scale = sc
    m.keyframe_insert("scale", frame=f1)


def smile(ch, frame, k=1.5):
    m = ch.mouth
    m.scale = (0.9 * k, m.scale.y, 0.3)
    m.keyframe_insert("scale", frame=frame)


def surprise(ch, frame, lift=0.025):
    m = ch.mouth
    m.scale = (0.6, m.scale.y, 0.7)
    m.keyframe_insert("scale", frame=frame)
    for s in ("L", "R"):
        b = ch.parts["brow" + s]
        b.keyframe_insert("location", frame=max(1, frame - 4))
        b.location = b.location + Vector((0, 0, lift))
        b.keyframe_insert("location", frame=frame)
        b.location = b.location - Vector((0, 0, lift))


# ---------------------------------------------------------------------------- props

def candlestick_phone(name, at, face_to, parent=None):
    """A candlestick telephone. The mouthpiece is turned to face the point face_to (the user's mouth)."""
    root = empty(name, at, parent)
    d = Vector(face_to) - Vector(at)
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
    black = "#1e1e20"
    cyl(name + "_base", 0.075, 0.03, (0, 0, 0.015), black, r2=0.06, parent=root)
    cyl(name + "_stem", 0.016, 0.34, (0, 0, 0.18), black, parent=root)
    cyl(name + "_neck", 0.026, 0.05, (0, -0.01, 0.36), black, rot=(70, 0, 0), parent=root)
    # mouthpiece cone points along local +Y, toward the user
    cyl(name + "_mouthpiece", 0.025, 0.09, (0, 0.05, 0.38), black, r2=0.05, rot=(-90, 0, 0), parent=root)
    hook = box(name + "_hook", (0.012, 0.012, 0.06), (0.035, 0, 0.27), black, parent=root, outl=False)
    hk = empty(name + "_hookpt", (0.06, 0, 0.24), parent=root)
    return root, hk


def receiver(name, color="#1e1e20"):
    """Receiver: an empty at the grip, earpiece cup at local -Z end pointing local -Y."""
    r = empty(name)
    cyl(name + "_handle", 0.016, 0.13, (0, 0, 0), color, parent=r)
    cyl(name + "_cup", 0.022, 0.05, (0, 0, 0.08), color, r2=0.045, parent=r)
    return r


def cord(name, a_obj, b_obj, frames, sag=0.15, color="#1e1e20", radius=0.006, n=16):
    """A cord from a_obj to b_obj, its points keyed every other frame so it follows both ends."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    o = bpy.data.objects.new(name, cu)
    K._link(o)
    cu.materials.append(FLAT(color))
    sc = bpy.context.scene
    for f in list(range(1, frames + 1, 2)) + [frames]:
        sc.frame_set(f)
        a = a_obj.matrix_world.translation.copy()
        b = b_obj.matrix_world.translation.copy()
        sg = min(sag, (b - a).length * 0.35)
        for i, pt in enumerate(sp.points):
            t = i / (n - 1)
            p = a.lerp(b, t)
            p.z -= sg * 4 * t * (1 - t)
            pt.co = (p.x, p.y, p.z, 1.0)
            pt.keyframe_insert("co", frame=f)
    sc.frame_set(1)
    return o


def bake_follow(obj, frames, fn, step=1):
    """Key obj's world matrix every `step` frames from fn(frame) -> Matrix (world)."""
    sc = bpy.context.scene
    obj.rotation_mode = "QUATERNION"
    for f in list(range(1, frames + 1, step)) + [frames]:
        sc.frame_set(f)
        mw = fn(f)
        loc, rot, _ = mw.decompose()
        obj.location = loc
        obj.rotation_quaternion = rot
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_quaternion", frame=f)
    sc.frame_set(1)


def hand_matrix(ch, side):
    pb = ch.arm.pose.bones["hand." + side]
    return ch.arm.matrix_world @ pb.matrix


def desk(name, at, w=1.4, d=0.7, h=0.76, rot=0.0, color="#a8743f", drawers=True, parent=None):
    root = empty(name, at, parent)
    root.rotation_euler = (0, 0, math.radians(rot))
    box(name + "_top", (w, d, 0.05), (0, 0, h - 0.025), "#b98049", parent=root)
    if drawers:
        box(name + "_ped", (0.42, d - 0.06, h - 0.05), (-w / 2 + 0.24, 0, (h - 0.05) / 2), color, parent=root)
        for i in range(3):
            box(name + "_dr%d" % i, (0.36, 0.02, 0.17), (-w / 2 + 0.24, -d / 2 + 0.02, 0.13 + i * 0.21), "#b98049",
                parent=root)
        box(name + "_leg2", (0.05, 0.05, h - 0.05), (w / 2 - 0.05, -d / 2 + 0.05, (h - 0.05) / 2), color, parent=root)
        box(name + "_leg3", (0.05, 0.05, h - 0.05), (w / 2 - 0.05, d / 2 - 0.05, (h - 0.05) / 2), color, parent=root)
    else:
        for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            box(name + "_leg%d" % i, (0.05, 0.05, h - 0.05), (x * (w / 2 - 0.05), y * (d / 2 - 0.05), (h - 0.05) / 2),
                color, parent=root)
    return root


def stool(name, at, seat_h=0.5, parent=None):
    root = empty(name, at, parent)
    cyl(name + "_seat", 0.2, 0.05, (0, 0, seat_h), "#8a5a35", parent=root)
    cyl(name + "_post", 0.03, seat_h, (0, 0, seat_h / 2), "#6a4426", parent=root)
    for a in range(4):
        ang = a * math.pi / 2 + 0.6
        box(name + "_foot%d" % a, (0.28, 0.04, 0.04), (math.cos(ang) * 0.13, math.sin(ang) * 0.13, 0.03), "#6a4426",
            rot=(0, 0, math.degrees(ang)), parent=root)
    box(name + "_back", (0.3, 0.04, 0.22), (0, 0.19, seat_h + 0.3), "#8a5a35", parent=root)
    box(name + "_bpost", (0.04, 0.04, 0.3), (0, 0.19, seat_h + 0.12), "#6a4426", parent=root)
    return root


def lamp_post(name, at, h=4.2, parent=None):
    root = empty(name, at, parent)
    cyl(name + "_p", 0.07, h, (0, 0, h / 2), "#2d3a31", parent=root)
    cyl(name + "_b", 0.14, 0.4, (0, 0, 0.2), "#2d3a31", parent=root)
    cyl(name + "_l", 0.18, 0.45, (0, 0, h + 0.2), "#f2e3b0", r2=0.12, parent=root)
    cyl(name + "_c", 0.22, 0.08, (0, 0, h + 0.45), "#2d3a31", r2=0.05, parent=root)
    return root


def facade_row(name, x0, x1, y, floors, color, shops, parent=None, awnings=False, depth=1.0, base_h=3.0):
    """A row of brick buildings facing -Y with windows and shop signs."""
    root = empty(name, (0, y, 0), parent)
    bw = (x1 - x0) / max(1, len(shops))
    for i, shop in enumerate(shops):
        cx = x0 + bw * (i + 0.5)
        fl = floors[i % len(floors)]
        h = base_h + fl * 3.0
        c = color[i % len(color)]
        b = box(name + "_b%d" % i, (bw - 0.05, depth, h), (cx, 0, h / 2), c, parent=root, outl=0.03,
                mat=brick_mat(c, "#e0c9a8", 6.0, name + "_bm%d" % i))
        box(name + "_cor%d" % i, (bw, depth + 0.2, 0.35), (cx, -0.05, h + 0.1), "#cfc0a3", parent=root, outl=0.03)
        # windows
        n = max(2, int(bw / 1.4))
        for f in range(fl):
            z = base_h + 0.6 + f * 3.0 + 0.9
            for k in range(n):
                wx = cx - bw / 2 + bw * (k + 0.5) / n
                box(name + "_w%d_%d_%d" % (i, f, k), (0.85, 0.1, 1.5), (wx, -depth / 2 - 0.02, z), "#ece3cf",
                    parent=root, outl=0.02)
                box(name + "_g%d_%d_%d" % (i, f, k), (0.65, 0.1, 1.3), (wx, -depth / 2 - 0.06, z), "#5f86a3",
                    parent=root, outl=False, flat=True)
                box(name + "_s%d_%d_%d" % (i, f, k), (0.65, 0.12, 0.05), (wx, -depth / 2 - 0.07, z), "#ece3cf",
                    parent=root, outl=False, flat=True)
        # shop front
        box(name + "_shop%d" % i, (bw - 0.3, 0.1, 2.0), (cx, -depth / 2 - 0.03, 1.0), "#4d6f78", parent=root,
            outl=0.02)
        box(name + "_sign%d" % i, (bw - 0.4, 0.12, 0.6), (cx, -depth / 2 - 0.08, 2.5), "#2f4a40", parent=root,
            outl=0.02)
        if shop:
            text(name + "_t%d" % i, shop, (cx, -depth / 2 - 0.15, 2.5), 0.36, "#e9dfc4", parent=root)
        if awnings:
            aw = box(name + "_aw%d" % i, (bw - 0.4, 0.8, 0.08), (cx, -depth / 2 - 0.45, 2.1), "#c44b3b",
                     rot=(-20, 0, 0), parent=root, outl=0.02,
                     mat=stripe_mat("#c44b3b", "#f1e6d2", 7.0, name + "_awm%d" % i))
    return root


def sky_backdrop(name, at, w, h, top="#a9c0c8", bottom="#e8dcc4", rot=(90, 0, 0), parent=None, hills=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = K._rgba(bottom)
    ramp.color_ramp.elements[1].color = K._rgba(top)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    p = plane(name, w, h, at, None, rot=rot, mat=m, parent=parent)
    return p

# Indiana Bell Short: Blender rebuild

A rebuild in Blender of the Short "Indiana Bell: the receiver on the desk" (106 seconds, 21 shots),
timed to the original cut so the original narration and sound line up.

What changed from the original: every character's arms are rebuilt on a real rig. Each arm is a
shoulder, upper arm and forearm riding their own bones, so an arm can only come out of its own
shoulder, and each hand is placed by IK with an elbow pole set behind and outside the elbow, so
elbows bend the way a human elbow bends. Props held in a hand (receivers, plugs, beams, cable ends)
follow the hand frame by frame. The candlestick phones' mouthpieces face the person using them.

Files:
- `blender/iblib.py`: characters, rig, props, materials (uses the Golden Dawn `gd_kit.py`).
- `blender/shots_office.py`, `blender/shots_world.py`: one function per shot.
- `blender/run.py`: renders one shot (`proof` stills or `final` frames).
- `blender/render_all.sh`: renders all shots.
- `captions.tsv`, `assemble.py`: captions and the final cut with the original audio.

```
export GD_KIT_DIR=<golden-dawn-v2>/scripts/blender
blender/render_all.sh /path/to/renders
python3 assemble.py /path/to/renders original.mp4 indiana-bell-rebuild.mp4
```

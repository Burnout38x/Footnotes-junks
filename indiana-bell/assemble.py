"""Assemble the rendered shots into the finished Short with the original sound and captions.

python3 assemble.py RENDER_DIR ORIGINAL_MP4 OUT_MP4
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = ["s%02d" % i for i in range(1, 22)]


def ts(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def write_ass(path):
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, "captions.tsv")) if l.strip()]
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H00241A14,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,80,80,400,1
Style: Label,DejaVu Serif,30,&H00F0F0F0,&H00F0F0F0,&H00181818,&H00181818,1,0,0,0,100,100,1,0,3,8,0,7,30,30,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w") as f:
        f.write(head)
        f.write("Dialogue: 0,%s,%s,Label,,0,0,0,,DRAMATIZED OFFICE SCENE\n" % (ts(0.2), ts(4.4)))
        for a, b, text in rows:
            f.write("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s\n" % (ts(float(a)), ts(float(b)), text))


def main():
    rdir, orig, out = sys.argv[1:4]
    seq = os.path.join(rdir, "_seq")
    os.makedirs(seq, exist_ok=True)
    n = 0
    for s in SHOTS:
        frames = sorted(f for f in os.listdir(os.path.join(rdir, s)) if f.startswith("f_") and f.endswith(".png"))
        for f in frames:
            n += 1
            dst = os.path.join(seq, "%06d.png" % n)
            if os.path.lexists(dst):
                os.remove(dst)
            os.symlink(os.path.join(rdir, s, f), dst)
    print("frames", n, "seconds", n / 24.0)
    ass = os.path.join(rdir, "captions.ass")
    write_ass(ass)
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(seq, "%06d.png"), "-i", orig,
           "-filter_complex", "[0:v]scale=1080:1920:flags=lanczos,subtitles=%s[v]" % ass,
           "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "24", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
    subprocess.check_call(cmd)
    print("wrote", out)


main()

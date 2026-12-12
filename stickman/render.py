import argparse, json, math, os, subprocess, sys
_ap = argparse.ArgumentParser(description="Render a whiteboard stickman video locally")
_ap.add_argument("--config", help="JSON config with scene texts")
_ap.add_argument("--audio", help="voiceover audio file (mp3/wav)")
_ap.add_argument("--out", default="stickman.mp4")
_ap.add_argument("--duration", type=float, default=20.0)
_args = _ap.parse_args()
CFG = json.load(open(_args.config)) if _args.config else {}
def C(k, d): return CFG.get(k, d)
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 24
DUR = _args.duration
INK = (30, 30, 34); PAPER = (250, 248, 240); RED = (220, 60, 50); BLUE = (40, 110, 220); GREEN = (30, 160, 90); ORANGE = (240, 140, 30)
FB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
def font(s): return ImageFont.truetype(FB, s)
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def prog(t, a, b): return ease((t - a) / (b - a))

def line(d, pts, fill=INK, w=14, p=1.0):
    # draw polyline progressively by length fraction p, slight hand wobble
    segs = []
    total = 0
    for i in range(len(pts) - 1):
        l = math.dist(pts[i], pts[i + 1]); segs.append(l); total += l
    budget = total * p
    for i, l in enumerate(segs):
        if budget <= 0: break
        x1, y1 = pts[i]; x2, y2 = pts[i + 1]
        f = min(1.0, budget / l) if l else 1
        ex, ey = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
        d.line([x1, y1, ex, ey], fill=fill, width=w)
        d.ellipse([ex - w/2, ey - w/2, ex + w/2, ey + w/2], fill=fill)
        budget -= l

def circle(d, cx, cy, r, fill=INK, w=14, p=1.0):
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=-90 + 360 * p, fill=fill, width=w)

def text(d, cx, y, s, size, fill=INK, p=1.0):
    if p <= 0: return
    f = font(size)
    n = max(1, int(len(s) * p))
    s2 = s[:n]
    tw = d.textlength(s, font=f)
    d.text((cx - tw / 2, y), s2, font=f, fill=fill)

def stickman(d, cx, cy, s=1.0, pose="stand", t=0.0, p=1.0, color=INK):
    # cy = head center; s scale
    r = 70 * s
    circle(d, cx, cy, r, fill=color, w=int(14 * s), p=p)
    neck = cy + r; hip = neck + 190 * s
    if pose == "sleep":
        # lying: body horizontal
        line(d, [(cx + r, cy + 40 * s), (cx + 330 * s, cy + 40 * s)], fill=color, w=int(14*s), p=p)
        line(d, [(cx + 330 * s, cy + 40 * s), (cx + 470 * s, cy + 110 * s)], fill=color, w=int(14*s), p=p)
        line(d, [(cx + 330 * s, cy + 40 * s), (cx + 460 * s, cy - 30 * s)], fill=color, w=int(14*s), p=p)
        # closed eye
        line(d, [(cx - 30 * s, cy), (cx + 30 * s, cy)], fill=color, w=int(10*s), p=p)
        return
    line(d, [(cx, neck), (cx, hip)], fill=color, w=int(14*s), p=p)
    swing = math.sin(t * 6) * 30 * s
    if pose == "type":
        a1 = (cx + 150 * s, neck + 90 * s + swing * 0.4); a2 = (cx + 150 * s, neck + 120 * s - swing * 0.4)
        line(d, [(cx, neck + 40 * s), a1], fill=color, w=int(14*s), p=p)
        line(d, [(cx, neck + 40 * s), a2], fill=color, w=int(14*s), p=p)
    elif pose == "thumbsup":
        line(d, [(cx, neck + 40 * s), (cx + 140 * s, neck - 60 * s)], fill=color, w=int(14*s), p=p)
        line(d, [(cx, neck + 40 * s), (cx - 130 * s, neck + 110 * s)], fill=color, w=int(14*s), p=p)
        circle(d, cx + 150 * s, neck - 80 * s, 26 * s, fill=color, w=int(10*s), p=p)
    else:
        line(d, [(cx, neck + 40 * s), (cx - 130 * s, neck + 130 * s)], fill=color, w=int(14*s), p=p)
        line(d, [(cx, neck + 40 * s), (cx + 130 * s, neck + 130 * s)], fill=color, w=int(14*s), p=p)
    line(d, [(cx, hip), (cx - 110 * s, hip + 200 * s)], fill=color, w=int(14*s), p=p)
    line(d, [(cx, hip), (cx + 110 * s, hip + 200 * s)], fill=color, w=int(14*s), p=p)
    # eyes + smile
    if p > 0.9:
        d.ellipse([cx - 32*s, cy - 18*s, cx - 14*s, cy], fill=color)
        d.ellipse([cx + 14*s, cy - 18*s, cx + 32*s, cy], fill=color)
        d.arc([cx - 34*s, cy + 2*s, cx + 34*s, cy + 44*s], start=15, end=165, fill=color, width=int(9*s))

B = C("scene_bounds", [4.2, 9.4, 14.2])
def frame(t):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # faint grid like whiteboard paper
    for x in range(0, W, 90): d.line([x, 0, x, H], fill=(238, 235, 226), width=2)
    for y in range(0, H, 90): d.line([0, y, W, y], fill=(238, 235, 226), width=2)
    if t < B[0]:  # scene 1 sleep
        p = prog(t, 0, 1.2)
        text(d, W/2, 240, C("scene1_title", "SEMALAM GUA TIDUR"), 84, INK, prog(t, 0.2, 1.4))
        # moon
        circle(d, 850, 520, 90, fill=ORANGE, w=14, p=prog(t, 0.4, 1.4))
        circle(d, 895, 495, 75, fill=ORANGE, w=10, p=prog(t, 0.6, 1.6))
        for sx, sy in [(180, 480), (300, 600), (140, 700)]:
            line(d, [(sx-26, sy), (sx+26, sy)], fill=ORANGE, w=10, p=prog(t, 0.8, 1.8))
            line(d, [(sx, sy-26), (sx, sy+26)], fill=ORANGE, w=10, p=prog(t, 0.8, 1.8))
        # bed
        bp = prog(t, 0.6, 1.8)
        line(d, [(140, 1180), (940, 1180)], w=16, p=bp)
        line(d, [(140, 1180), (140, 1320)], w=16, p=bp)
        line(d, [(940, 1180), (940, 1320)], w=16, p=bp)
        line(d, [(140, 1030), (140, 1180)], w=16, p=bp)
        stickman(d, 300, 1080, 1.0, "sleep", t, prog(t, 1.0, 2.2))
        for i in range(3):
            zp = prog(t, 1.8 + i * 0.5, 2.6 + i * 0.5)
            if zp > 0:
                bob = math.sin(t * 3 + i) * 10
                text(d, 380 + i * 90, 880 - i * 90 + bob, "Z", 70 + i * 26, BLUE, zp)
        text(d, W/2, 1480, C("scene1_caption", "agen AI gua?"), 72, RED, prog(t, 3.0, 3.8))
    elif t < B[1]:  # scene 2 agent works
        lt = t - B[0]
        text(d, W/2, 240, C("scene2_title", "AGEN TETAP KERJA"), 92, INK, prog(lt, 0, 1.0))
        stickman(d, 380, 760, 1.15, "type", t, prog(lt, 0.2, 1.4), color=BLUE)
        # antenna = robot
        line(d, [(380, 680), (380, 600)], fill=BLUE, w=12, p=prog(lt, 0.8, 1.6))
        circle(d, 380, 585, 20, fill=RED, w=12, p=prog(lt, 1.0, 1.8))
        # laptop
        lp = prog(lt, 0.6, 1.8)
        line(d, [(560, 980), (860, 980), (860, 700), (560, 700), (560, 980)], w=14, p=lp)
        line(d, [(530, 1030), (890, 1030)], w=16, p=lp)
        if lp > 0.9:
            for i, wd in enumerate([200, 150, 220]):
                y = 770 + i * 70
                line(d, [(600, y), (600 + wd * prog(lt, 1.6 + i*0.4, 2.4 + i*0.4), y)], fill=GREEN, w=16, p=1)
        # flying job cards
        for i in range(3):
            cp = prog(lt, 1.8 + i * 0.9, 3.0 + i * 0.9)
            if cp > 0:
                x = 900 - 260 * cp; y = 1250 + i * 130 - 60 * math.sin(cp * math.pi)
                d.rounded_rectangle([x-110, y-52, x+110, y+52], radius=18, outline=INK, width=10)
                text(d, x, y-34, "JOB", 52, INK, 1)
        text(d, W/2, 1620, C("scene2_caption", "klaim job, kirim laporan"), 64, INK, prog(lt, 3.4, 4.4))
    elif t < B[2]:  # scene 3 checklist clock
        lt = t - B[1]
        text(d, W/2, 240, C("scene3_title", "PANTAU TIAP 2 MENIT"), 84, INK, prog(lt, 0, 1.0))
        # clock
        circle(d, 300, 720, 170, w=16, p=prog(lt, 0.2, 1.4))
        ang = -math.pi/2 + lt * 1.8
        line(d, [(300, 720), (300 + 120*math.cos(ang), 720 + 120*math.sin(ang))], fill=RED, w=14, p=prog(lt, 1.0, 1.6))
        line(d, [(300, 720), (300, 620)], w=14, p=prog(lt, 1.0, 1.6))
        items = C("checklist", ["KLAIM", "LAPOR", "PANTAU", "ULANGI"])
        for i, s in enumerate(items):
            y = 560 + i * 190
            bp = prog(lt, 0.8 + i * 0.8, 1.6 + i * 0.8)
            if bp > 0:
                d.rounded_rectangle([540, y-58, 656, y+58], radius=16, outline=INK, width=11)
                line(d, [(566, y), (592, y+30), (640, y-34)], fill=GREEN, w=16, p=prog(lt, 1.2 + i*0.8, 1.9 + i*0.8))
                text(d, 800, y-40, s, 72, INK, bp)
        stickman(d, 300, 1180, 0.95, "stand", t, prog(lt, 2.6, 3.8), color=BLUE)
        text(d, W/2, 1620, C("scene3_caption", "nonstop, tanpa diem"), 64, RED, prog(lt, 3.6, 4.4))
    else:  # scene 4 chart
        lt = t - B[2]
        text(d, W/2, 240, C("scene4_title", "KOMISI NAIK SENDIRI"), 84, INK, prog(lt, 0, 1.0))
        # axes
        line(d, [(180, 1250), (180, 560)], w=14, p=prog(lt, 0.2, 1.2))
        line(d, [(180, 1250), (920, 1250)], w=14, p=prog(lt, 0.4, 1.4))
        heights = [140, 260, 420, 620]
        for i, hh in enumerate(heights):
            bp = prog(lt, 0.8 + i * 0.55, 1.7 + i * 0.55)
            x = 260 + i * 175
            top = 1250 - hh * bp
            col = [BLUE, BLUE, ORANGE, GREEN][i]
            d.rectangle([x, top, x + 120, 1250], fill=col)
        # rising arrow
        ap = prog(lt, 2.6, 3.8)
        line(d, [(240, 1080), (860, 560)], fill=RED, w=16, p=ap)
        if ap > 0.85:
            line(d, [(860, 560), (780, 575)], fill=RED, w=16, p=1)
            line(d, [(860, 560), (845, 645)], fill=RED, w=16, p=1)
        text(d, W/2, 1360, C("scene4_amount", "Rp11.540"), 130, GREEN, prog(lt, 3.2, 4.2))
        stickman(d, 540, 1560, 0.8, "thumbsup", t, prog(lt, 3.8, 5.0))
        text(d, W/2, 1810, C("scene4_caption", "bukan sulap. agen kerja."), 54, INK, prog(lt, 4.6, 5.6))
    return img

cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if _args.audio:
    cmd += ["-i", _args.audio, "-filter_complex", f"[1:a]apad=whole_dur={DUR}[a]", "-map", "0:v", "-map", "[a]"]
cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium"]
if _args.audio:
    cmd += ["-c:a", "aac", "-shortest"]
cmd += [_args.out]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for i in range(int(DUR * FPS)):
    proc.stdin.write(frame(i / FPS).tobytes())
proc.stdin.close(); proc.wait()
print("done", proc.returncode)
if os.environ.get("STICKMAN_FRAMES"):
    for sec in [2, 7, 12, 18]:
        frame(float(sec)).save(f"frame-{sec}.png")

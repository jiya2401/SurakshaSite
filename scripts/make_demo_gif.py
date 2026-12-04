"""Render an animated dashboard demo GIF of the SurakshaSite pipeline.

The scene, worker motion and telemetry are SIMULATED. The zone test and the
fusion decision use the project's real code (point_in_polygon, classify_context).

Run from the repo root:  python -m scripts.make_demo_gif
"""
from __future__ import annotations
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from src.safety_twin.fusion import classify_context
from src.safety_twin.vision.geometry import point_in_polygon

S = 2                       # supersampling factor
W, H = 1000, 640
FPS = 12
FD = "/usr/share/fonts/truetype/dejavu/"
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), int(size * S))
    return _fc[k]

# palette
BG, PANEL, EDGE = (15, 20, 30), (24, 31, 44), (44, 54, 72)
TXT, DIM = (232, 237, 245), (140, 152, 172)
GREEN, AMBER, RED, BLUE, ORANGE = (52, 199, 120), (255, 193, 59), (255, 82, 82), (74, 158, 255), (255, 150, 40)
LEVEL_COL = {"NO_DEMO_EVENT": GREEN, "REVIEW": AMBER, "HIGH_CONTEXT_PRIORITY": RED}

def sc(v):
    return [int(round(x * S)) for x in v] if isinstance(v, (list, tuple)) else int(round(v * S))

class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), BG)
        self.d = ImageDraw.Draw(self.im)
    def rect(self, box, fill=None, outline=None, r=0, w=1):
        self.d.rounded_rectangle(sc(box), radius=sc(r), fill=fill, outline=outline, width=max(1, sc(w)))
    def text(self, xy, s, size=11, fill=TXT, bold=False, anchor="la"):
        self.d.text(sc(xy), s, font=font(size, bold), fill=fill, anchor=anchor)
    def line(self, pts, fill, w=1):
        self.d.line(sc([c for p in pts for c in p]), fill=fill, width=max(1, sc(w)), joint="curve")
    def poly(self, pts, fill=None, outline=None, w=1):
        self.d.polygon(sc([c for p in pts for c in p]), fill=fill, outline=outline)
        if outline:
            self.line(list(pts) + [pts[0]], outline, w)
    def ell(self, box, fill=None, outline=None, w=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=max(1, sc(w)))
    def out(self):
        return self.im.resize((W, H), Image.LANCZOS)

def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- scenario
CAM = (16, 60, 606, 400)            # camera panel (x0,y0,x1,y1)
CW, CH = CAM[2] - CAM[0], CAM[3] - CAM[1]
ZONE = [(200, 150), (430, 150), (520, 320), (110, 320)]       # camera-local px
ZONE_ABS = [(x + CAM[0], y + CAM[1]) for x, y in ZONE]

def path_pos(keys, t):
    """keys: [(t, x, y)] piecewise-linear with easing."""
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
            return lerp(x0, x1, u), lerp(y0, y1, u)
    return keys[-1][1:]

A_PATH = [(0, 40, 262), (4, 110, 255), (8, 265, 250), (13, 300, 262), (17, 90, 272), (20, 40, 262)]
B_PATH = [(0, 535, 215), (6, 512, 205), (14, 522, 215), (20, 535, 215)]
MACHINE_ACTIVE = lambda t: 8.5 <= t < 17.5
def gas_at(t):
    if t < 10: return 5.5
    if t < 13: return lerp(5.5, 14.5, ease((t - 10) / 3))
    if t < 15.5: return 14.5
    return lerp(14.5, 6.0, ease((t - 15.5) / 3.5)) if t < 19 else 6.0

CAPTIONS = [
    (0, "1  Camera frame analysed - worker is outside the configured zone"),
    (4, "2  YOLO person box -> foot point enters the 2D hazard polygon"),
    (8.5, "3  Machine state turns ACTIVE -> context fusion escalates"),
    (10, "4  Telemetry gas value crosses the demo threshold (illustrative)"),
    (13, "5  Worker leaves the zone, gas still high -> back to REVIEW"),
    (17.5, "6  Machine stops, gas normal -> no event. Every decision lists its reasons"),
]
STAGES = ["Video input", "YOLO person", "Zone check", "Context fusion", "Safety event"]

# ---------------------------------------------------------------- drawing
def draw_scene(c, t, machine_on, frame):
    x0, y0, x1, y1 = CAM
    ox, oy = x0, y0
    hor = 108
    # sky + ground
    for i in range(hor):
        c.rect((x0, y0 + i, x1, y0 + i + 1.2), fill=mix((70, 98, 130), (150, 175, 200), i / hor))
    for i in range(hor, CH):
        c.rect((x0, y0 + i, x1, y0 + i + 1.2), fill=mix((120, 108, 88), (88, 78, 64), (i - hor) / (CH - hor)))
    # background buildings / crane
    for bx, bw, bh in [(20, 70, 60), (95, 50, 80), (150, 60, 45), (440, 80, 70), (525, 60, 95)]:
        c.rect((ox + bx, oy + hor - bh, ox + bx + bw, oy + hor), fill=(92, 104, 120))
        for k in range(3):
            c.rect((ox + bx + 8 + k * 16, oy + hor - bh + 10, ox + bx + 16 + k * 16, oy + hor - bh + 20), fill=(120, 134, 152))
    c.line([(ox + 360, oy + hor), (ox + 360, oy + 18)], (200, 160, 50), 4)
    c.line([(ox + 300, oy + 22), (ox + 470, oy + 22)], (200, 160, 50), 3)
    c.line([(ox + 440, oy + 22), (ox + 440, oy + 55)], (60, 60, 60), 1)
    # road marks
    for yy in (200, 260, 320):
        c.line([(ox + 0, oy + yy), (ox + 100, oy + yy)], (100, 90, 74), 1)
    # hazard zone: translucent fill via blended overlay
    zone_pts = [(ox + x, oy + y) for x, y in ZONE]
    fill = mix((120, 108, 88), ORANGE, 0.28 + (0.12 if machine_on else 0))
    ov = Image.new("RGB", c.im.size, (0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon(sc([v for p in zone_pts for v in p]), fill=(255, 255, 255))
    base = c.im.copy()
    tint = Image.new("RGB", c.im.size, ORANGE)
    mask = ov.convert("L").point(lambda v: 60 if v else 0)
    c.im.paste(Image.composite(tint, base, mask), (0, 0))
    c.d = ImageDraw.Draw(c.im)
    # dashed outline
    ring = zone_pts + [zone_pts[0]]
    off = (frame * 2) % 14
    for p, q in zip(ring, ring[1:]):
        L = math.dist(p, q); n = int(L // 14) + 1
        for k in range(n):
            a = max(0, k * 14 - off) / L; b = min(L, k * 14 + 8 - off) / L
            if b > a:
                c.line([(lerp(p[0], q[0], a), lerp(p[1], q[1], a)), (lerp(p[0], q[0], b), lerp(p[1], q[1], b))], ORANGE, 2)
    c.text((ox + 262, oy + 304), "HAZARD ZONE (image-space polygon)", 8, ORANGE, True, "mm")
    # machine (excavator-style)
    mx, my = ox + 315, oy + 148
    c.rect((mx - 48, my - 14, mx + 48, my + 14), fill=(236, 184, 40), r=3)
    c.rect((mx - 54, my + 6, mx + 54, my + 22), fill=(40, 42, 48), r=6)
    c.rect((mx - 14, my - 34, mx + 22, my - 12), fill=(250, 205, 70), r=2)
    c.rect((mx - 9, my - 30, mx + 17, my - 18), fill=(150, 190, 220))
    swing = math.sin(frame / 5) * 10 if machine_on else 0
    c.line([(mx + 22, my - 22), (mx + 62 + swing, my - 44 - swing * .4), (mx + 80 + swing, my - 10)], (236, 184, 40), 5)
    beacon = ORANGE if (machine_on and (frame // 3) % 2 == 0) else (90, 70, 40)
    c.ell((mx - 6, my - 42, mx + 6, my - 34), fill=beacon)
    state_col = RED if machine_on else DIM
    c.rect((mx - 36, my - 62, mx + 36, my - 46), fill=(18, 22, 32), outline=state_col, r=3)
    c.text((mx, my - 54), "ACTIVE" if machine_on else "INACTIVE", 8, state_col, True, "mm")

def person(c, x, y, walk, hat):
    h = 34 + (y - 108) * 0.30
    w = h * 0.34
    px, py = CAM[0] + x, CAM[1] + y
    leg = math.sin(walk) * h * 0.09
    c.line([(px - w * .18, py - h * .42), (px - w * .18 + leg, py)], (40, 50, 80), max(2, h * .09))
    c.line([(px + w * .18, py - h * .42), (px + w * .18 - leg, py)], (40, 50, 80), max(2, h * .09))
    c.rect((px - w * .42, py - h * .78, px + w * .42, py - h * .40), fill=(255, 120, 40), r=2)
    c.line([(px - w * .42, py - h * .74), (px - w * .62, py - h * .50 + leg * .5)], (255, 120, 40), max(2, h * .07))
    c.line([(px + w * .42, py - h * .74), (px + w * .62, py - h * .50 - leg * .5)], (255, 120, 40), max(2, h * .07))
    c.ell((px - w * .28, py - h * .98, px + w * .28, py - h * .78), fill=(224, 178, 140))
    c.d.pieslice(sc([px - w * .33, py - h * 1.04, px + w * .33, py - h * .84]), 180, 360, fill=hat)
    return (px - w * .7, py - h * 1.06, px + w * .7, py)       # bbox (absolute)

def detect(c, bbox, conf, label_idx, frame):
    x0, y0, x1, y1 = bbox
    foot = ((x0 + x1) / 2, y1)
    inz = point_in_polygon(foot, ZONE_ABS)                      # real project geometry
    col = RED if inz else GREEN
    c.rect((x0, y0, x1, y1), outline=col, w=1.6)
    c.ell((foot[0] - 3, foot[1] - 3, foot[0] + 3, foot[1] + 3), fill=BLUE)
    lab = f"person {conf:.2f}" + (" | IN ZONE" if inz else "")
    tw = len(lab) * 5.3 + 8
    c.rect((x0, y0 - 14, x0 + tw, y0 - 1), fill=col)
    c.text((x0 + 4, y0 - 7.5), lab, 8, (10, 10, 10), True, "lm")
    return inz

def sparkline(c, box, series, label, unit, color, lo, hi, thr=None):
    x0, y0, x1, y1 = box
    c.rect(box, fill=PANEL, outline=EDGE, r=6)
    c.text((x0 + 8, y0 + 5), label, 8, DIM, True)
    c.text((x1 - 8, y0 + 5), f"{series[-1]:.1f} {unit}", 8, color, True, "ra")
    gx0, gx1, gy0, gy1 = x0 + 8, x1 - 8, y0 + 19, y1 - 6
    if thr is not None:
        ty = lerp(gy1, gy0, (thr - lo) / (hi - lo))
        c.line([(gx0, ty), (gx1, ty)], (110, 80, 80), 1)
    pts = [(lerp(gx0, gx1, i / (len(series) - 1)), lerp(gy1, gy0, max(0, min(1, (v - lo) / (hi - lo)))))
           for i, v in enumerate(series)]
    c.line(pts, color, 1.6)

def kpi(c, box, label, value, col):
    x0, y0, x1, y1 = box
    c.rect(box, fill=PANEL, outline=EDGE, r=6)
    c.text((x0 + 9, y0 + 7), label, 8, DIM, True)
    c.text((x0 + 9, y0 + 24), value, 15, col, True)

# ---------------------------------------------------------------- telemetry
def build_telemetry(n):
    rng = random.Random(11)
    gas, vib, temp, pres = [], [], [], []
    tp, pp = 48.0, 330.0
    for i in range(n):
        t = i / FPS
        gas.append(max(0, gas_at(t) + rng.uniform(-.5, .5)))
        vib.append(max(.2, (4.2 if MACHINE_ACTIVE(t) else .7) + rng.uniform(-.6, .6)))
        tp += rng.uniform(-.4, .45) + (0.05 if MACHINE_ACTIVE(t) else -0.03); temp.append(tp)
        pp += rng.uniform(-3, 3); pres.append(pp)
    return gas, vib, temp, pres

# ---------------------------------------------------------------- frames
def title_card(c, k, n, outro=False):
    u = ease(min(1, k / 10))
    c.rect((0, 0, W, H), fill=BG)
    for i in range(0, W, 40):
        c.line([(i, 0), (i, H)], (20, 27, 40), 1)
    for i in range(0, H, 40):
        c.line([(0, i), (W, i)], (20, 27, 40), 1)
    cx, cy = W / 2, H / 2 - 20
    # shield logo
    sh = [(cx, cy - 150), (cx + 55, cy - 130), (cx + 55, cy - 80), (cx, cy - 45), (cx - 55, cy - 80), (cx - 55, cy - 130)]
    c.poly(sh, fill=(30, 60, 100), outline=BLUE, w=3)
    c.line([(cx - 20, cy - 92), (cx - 5, cy - 78), (cx + 22, cy - 112)], GREEN, 5)
    if not outro:
        c.text((cx, cy + 10), "SurakshaSite", int(44 * u + 10), TXT, True, "mm")
        c.text((cx, cy + 58), "Construction Site Safety Intelligence Digital Twin", 17, BLUE, True, "mm")
        c.text((cx, cy + 92), "Computer vision  +  equipment state  +  telemetry  ->  explainable safety events", 12, DIM, False, "mm")
        c.rect((cx - 190, cy + 128, cx + 190, cy + 158), outline=AMBER, r=14, w=1.5)
        c.text((cx, cy + 143), "SIMULATED DEMO - synthetic scene and telemetry", 11, AMBER, True, "mm")
    else:
        c.text((cx, cy + 5), "What you just saw", 26, TXT, True, "mm")
        rows = [("Detect", "pretrained YOLO finds people in the video frame"),
                ("Locate", "foot point tested against a configured zone polygon"),
                ("Fuse", "zone + machine state + telemetry -> transparent rules"),
                ("Explain", "every event level ships with its list of reasons")]
        for i, (a, b) in enumerate(rows):
            y = cy + 50 + i * 30
            c.text((cx - 250, y), a, 14, GREEN, True, "lm"); c.text((cx - 170, y), b, 12, TXT, False, "lm")
        c.text((cx, cy + 190), "Research prototype - not a certified safety system", 11, AMBER, True, "mm")
    return c.out()

def main_frame(c, i, tel):
    t = i / FPS
    gas, vib, temp, pres = tel
    machine_on = MACHINE_ACTIVE(t)
    mstate = "ACTIVE" if machine_on else "INACTIVE"
    # header
    c.rect((0, 0, W, 50), fill=(18, 24, 36))
    c.poly([(26, 12), (40, 17), (40, 30), (26, 40), (12, 30), (12, 17)], fill=(30, 60, 100), outline=BLUE, w=1.5)
    c.text((52, 10), "SurakshaSite", 16, TXT, True)
    c.text((52, 30), "Construction Safety Intelligence Dashboard", 9, DIM)
    c.rect((470, 14, 638, 38), outline=AMBER, r=12, w=1.2)
    c.text((554, 26), "SIMULATED DEMO", 10, AMBER, True, "mm")
    live = (i // 6) % 2 == 0
    c.ell((660, 21, 670, 31), fill=RED if live else (90, 40, 40))
    c.text((676, 26), "LIVE SIM", 10, TXT, True, "lm")
    c.text((W - 16, 26), f"cam-01  |  t = {t:05.1f}s", 10, DIM, False, "rm")

    # camera
    c.rect((CAM[0] - 1, CAM[1] - 1, CAM[2] + 1, CAM[3] + 1), fill=None, outline=EDGE, r=4, w=1.5)
    draw_scene(c, t, machine_on, i)
    a = path_pos(A_PATH, t); b = path_pos(B_PATH, t)
    walk = i / 2.2
    bboxes = []
    bb = person(c, a[0], a[1], walk, (255, 220, 40)); bboxes.append(bb)
    bb2 = person(c, b[0], b[1], walk + 1.7, (240, 240, 240)); bboxes.append(bb2)
    rng = random.Random(i)
    in_flags = []
    for k, bx in enumerate(bboxes):
        jit = [bx[0] + rng.uniform(-1, 1), bx[1] + rng.uniform(-1, 1), bx[2] + rng.uniform(-1, 1), bx[3] + rng.uniform(-1, 1)]
        conf = 0.90 - 0.02 * k + rng.uniform(-.03, .03)
        in_flags.append(detect(c, jit, conf, k, i))
    person_in_zone = any(in_flags)
    c.rect((CAM[0] + 8, CAM[1] + 8, CAM[0] + 148, CAM[1] + 25), fill=(10, 12, 18), r=3)
    c.text((CAM[0] + 14, CAM[1] + 16.5), "CAM-01  yolo person  conf>=0.35", 7.5, TXT, True, "lm")
    # caption
    cap = [s for tt, s in CAPTIONS if t >= tt][-1]
    c.rect((CAM[0], CAM[3] - 26, CAM[2], CAM[3]), fill=(10, 12, 18))
    c.text((CAM[0] + 10, CAM[3] - 13), cap, 10, TXT, True, "lm")

    # fusion (real project code)
    gas_now = gas[i]
    res = classify_context(person_in_zone, mstate, gas_now)
    lvl = res["event_level"]; col = LEVEL_COL[lvl]

    # KPIs
    rx0, rx1 = 618, 984
    kw = (rx1 - rx0 - 8) / 2
    kpi(c, (rx0, 60, rx0 + kw, 106), "PERSONS DETECTED", "2", BLUE)
    kpi(c, (rx0 + kw + 8, 60, rx1, 106), "IN HAZARD ZONE", str(sum(in_flags)), RED if person_in_zone else GREEN)
    kpi(c, (rx0, 114, rx0 + kw, 160), "MACHINE STATE", mstate, RED if machine_on else DIM)
    kpi(c, (rx0 + kw + 8, 114, rx1, 160), "GAS (SYNTH. ppm)", f"{gas_now:.1f}", AMBER if gas_now >= 10 else GREEN)

    # sparklines
    W60 = 60; lo = max(0, i - W60 + 1)
    def win(s): return s[lo:max(i + 1, 2)]
    sy = 168; sh = 56
    sparkline(c, (rx0, sy, rx1, sy + sh), win(gas), "GAS CONCENTRATION", "ppm", AMBER, 0, 25, 10)
    sparkline(c, (rx0, sy + 60, rx1, sy + 60 + sh), win(vib), "VIBRATION", "mm/s", BLUE, 0, 8)
    sparkline(c, (rx0, sy + 120, rx1, sy + 120 + sh), win(temp), "TEMPERATURE", "C", ORANGE, 40, 62)
    sparkline(c, (rx0, sy + 180, rx1, sy + 180 + sh - 4), win(pres), "PRESSURE", "kPa", (170, 130, 255), 300, 360)

    # fusion panel
    fx0, fy0, fx1, fy1 = 16, 412, 606, 560
    c.rect((fx0, fy0, fx1, fy1), fill=PANEL, outline=EDGE, r=6)
    c.text((fx0 + 12, fy0 + 8), "CONTEXT FUSION  -  rule-based, explainable", 9, DIM, True)
    ins = [("person_in_zone", str(person_in_zone), RED if person_in_zone else GREEN),
           ("equipment_state", mstate, RED if machine_on else DIM),
           ("gas_ppm", f"{gas_now:.1f}", AMBER if gas_now >= 10 else GREEN)]
    for k, (n, v, cc) in enumerate(ins):
        y = fy0 + 34 + k * 30
        c.rect((fx0 + 12, y, fx0 + 200, y + 24), fill=(18, 24, 36), outline=EDGE, r=4)
        c.text((fx0 + 20, y + 12), n, 9, DIM, False, "lm"); c.text((fx0 + 192, y + 12), v, 10, cc, True, "rm")
        c.line([(fx0 + 200, y + 12), (fx0 + 236, fy0 + 79)], EDGE, 1.5)
    c.rect((fx0 + 236, fy0 + 52, fx0 + 316, fy0 + 106), fill=(18, 24, 36), outline=BLUE, r=6, w=1.5)
    c.text((fx0 + 276, fy0 + 79), "classify_\ncontext()", 8, BLUE, True, "mm")
    c.line([(fx0 + 316, fy0 + 79), (fx0 + 346, fy0 + 79)], col, 2)
    c.rect((fx0 + 346, fy0 + 32, fx1 - 12, fy0 + 70), fill=mix(PANEL, col, .22), outline=col, r=6, w=2)
    c.text(((fx0 + 346 + fx1 - 12) / 2, fy0 + 51), lvl, 12, col, True, "mm")
    c.text((fx0 + 346, fy0 + 80), "WHY:", 8, DIM, True)
    reasons = res["reasons"] or ["no rule matched"]
    for k, r_ in enumerate(reasons[:3]):
        c.text((fx0 + 346, fy0 + 94 + k * 14), "- " + r_.replace("illustrative_gas_value_at_or_above_demo_threshold", "gas_at_or_above_demo_threshold"), 7.5, TXT)
    c.text((fx0 + 12, fy1 - 14), res["disclaimer"], 7.5, DIM)

    # event log (dedupe by level change)
    ex0, ey0, ex1, ey1 = 618, 412, 984, 560
    c.rect((ex0, ey0, ex1, ey1), fill=PANEL, outline=EDGE, r=6)
    c.text((ex0 + 12, ey0 + 8), "SAFETY EVENT LOG", 9, DIM, True)
    log, prev = [], None
    for j in range(i + 1):
        tj = j / FPS
        pz = point_in_polygon((CAM[0] + path_pos(A_PATH, tj)[0], CAM[1] + path_pos(A_PATH, tj)[1]), ZONE_ABS)
        l = classify_context(pz, "ACTIVE" if MACHINE_ACTIVE(tj) else "INACTIVE", gas[j])["event_level"]
        if l != prev:
            if l != "NO_DEMO_EVENT" or prev is not None:
                log.append((tj, l))
            prev = l
    for k, (tj, l) in enumerate(reversed(log[-5:])):
        y = ey0 + 30 + k * 22
        cc = LEVEL_COL[l]
        c.ell((ex0 + 12, y + 4, ex0 + 20, y + 12), fill=cc)
        c.text((ex0 + 28, y + 8), f"{tj:05.1f}s", 9, DIM, False, "lm")
        c.text((ex0 + 78, y + 8), l, 9, cc, True, "lm")
    if not log:
        c.text((ex0 + 12, ey0 + 40), "waiting for events...", 9, DIM)

    # pipeline strip
    py0, py1 = 570, 604
    n = len(STAGES); gw = (W - 32 - 12 * (n - 1)) / n
    sweep = (i / (FPS * 0.9)) % (n + 1)
    for k, s in enumerate(STAGES):
        x0 = 16 + k * (gw + 12)
        lit = abs(sweep - k) < 0.8
        cc = col if k == n - 1 else BLUE
        c.rect((x0, py0, x0 + gw, py1), fill=mix(PANEL, cc, .30 if lit else .08), outline=cc if lit else EDGE, r=6, w=1.5 if lit else 1)
        c.text((x0 + gw / 2, (py0 + py1) / 2), f"{k + 1}. {s}", 10, TXT if lit else DIM, True, "mm")
        if k < n - 1:
            c.text((x0 + gw + 6, (py0 + py1) / 2), ">", 11, DIM, True, "mm")
    c.text((W / 2, 622), "Synthetic scene & telemetry; person boxes are scripted for the demo. Zone test + fusion use the repo's real code. "
           "Advisory research prototype - not a certified safety system.", 7.5, DIM, False, "mm")
    return c.out()

def main(out="docs/demo_dashboard.gif"):
    main_n = 20 * FPS
    tel = build_telemetry(main_n)
    frames, durs = [], []
    for k in range(30):
        frames.append(title_card(Canvas(), k, 30)); durs.append(1000 // FPS)
    for i in range(main_n):
        frames.append(main_frame(Canvas(), i, tel)); durs.append(1000 // FPS)
    for k in range(26):
        frames.append(title_card(Canvas(), k, 26, outro=True)); durs.append(1000 // FPS)
    samples = frames[::12]
    tile = Image.new("RGB", (W, H * len(samples)))
    for k, f in enumerate(samples): tile.paste(f, (0, k * H))
    pal = tile.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    q[0].save(out, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True, disposal=1)
    print(out, len(frames), "frames", Path(out).stat().st_size // 1024, "KB")

if __name__ == "__main__":
    main()

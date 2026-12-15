#!/usr/bin/env python3
"""秋2026年度总结 v3 — 按奶蛙原版分镜复刻结构/风格，内容为虚拟示例数据。"""
import math, subprocess, sys, wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from bootstrap_assets import ensure_assets; ensure_assets()
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent.parent  # skill 根目录
ROOT = BASE
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else BASE / 'output'
W, H, FPS, DUR = 1280, 720, 30, 26.0
BLUE = (43, 127, 255); BLUE2 = (77, 163, 255); INK = (24, 28, 36); GRAY = (110, 122, 140)

# ---------- fonts ----------
_fc = {}
def font(kind, size, weight=400):
    k = (kind, size, weight)
    if k not in _fc:
        p = BASE / 'assets' / 'fonts' / ('NotoSerifSC.ttf' if kind == 'serif' else 'NotoSansSC.ttf')
        f = ImageFont.truetype(str(p), size)
        try: f.set_variation_by_axes([weight])
        except Exception: pass
        _fc[k] = f
    return _fc[k]

def tw(d, s, f, sp=0):
    return sum(d.textlength(c, font=f) + sp for c in s) - (sp if s else 0)

def spaced(d, x, y, s, f, fill, sp=0, align='left'):
    w = tw(d, s, f, sp)
    if align == 'center': x -= w / 2
    if align == 'right': x -= w
    for c in s:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + sp
    return w

def bar_title(d, x, y, s, size, fill=INK, align='left', weight=900):
    """衬线竖线分隔标题 如 年|度|总|结"""
    f = font('serif', size, weight)
    sep = size * 0.42
    total = tw(d, s, f, sep)
    if align == 'center': x -= total / 2
    if align == 'right': x -= total
    for i, c in enumerate(s):
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f)
        if i < len(s) - 1:
            lx = x + sep / 2
            d.line((lx, y + size * 0.18, lx, y + size * 0.92), fill=(fill[0], fill[1], fill[2], 160), width=max(2, size // 22))
            x += sep
    return total

# ---------- background: 无限白影棚 + 镜面地板 ----------
def make_bg():
    img = Image.new('RGB', (W, H))
    px = np.zeros((H, W, 3), dtype=np.float32)
    for y in range(H):
        if y < 478:  # 墙面/无限背景
            t = y / 478
            c = (252 - 14 * t, 253 - 12 * t, 255 - 6 * t)
        else:        # 镜面地板
            t = (y - 478) / (H - 478)
            c = (238 - 26 * t, 244 - 24 * t, 251 - 18 * t)
        px[y, :, :] = c
    # 中央柔光
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - 640) / 560) ** 2 + ((yy - 330) / 330) ** 2)) * 10
    px += glow[:, :, None]
    img = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle((0, 476, W, 480), fill=(255, 255, 255, 190))          # 地平高光
    d.rectangle((0, 480, W, 484), fill=(190, 212, 240, 90))
    for i, fx in enumerate(range(-200, W + 200, 260)):                 # 地板透视反光带
        d.polygon([(fx, H), (fx + 130, H), (640 + (fx - 640) * 0.28, 482), (640 + (fx + 130 - 640) * 0.28, 482)],
                  fill=(255, 255, 255, 26))
    return img.convert('RGBA')

BG = make_bg()
BG.convert('RGB').save(BASE / 'assets' / 'bg_studio_v3.png')

# ---------- tiles / elements ----------
PAD = 40
def tile(w, h, fn):
    im = Image.new('RGBA', (w + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im, 'RGBA'), PAD, PAD, w, h)
    return im

def glass(d, x, y, w, h, r=24, blue=False, alpha=158):
    # 柔影
    sh = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + w, 38 + h), r, fill=(70, 110, 170, 66))
    d._image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (x - 30, y - 30))
    if blue:
        for i in range(h):
            t = i / max(1, h - 1)
            c = tuple(int(BLUE2[j] + (BLUE[j] - BLUE2[j]) * t) for j in range(3))
            d.line((x + r // 2, y + i, x + w - r // 2, y + i), fill=c + (246,))
        d.rounded_rectangle((x, y, x + w, y + h), r, outline=(255, 255, 255, 220), width=2)
    else:
        d.rounded_rectangle((x, y, x + w, y + h), r, fill=(255, 255, 255, alpha),
                            outline=(255, 255, 255, 235), width=2)
        d.line((x + r, y + 2, x + w - r, y + 2), fill=(255, 255, 255, 255), width=2)  # 顶部高光
        # 斜向反光
        shine = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(shine).polygon([(w * .06, h), (w * .4, 0), (w * .58, 0), (w * .24, h)], fill=(255, 255, 255, 34))
        mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), r, fill=255)
        shine.putalpha(Image.composite(shine.getchannel('A'), Image.new('L', (w, h), 0), mask))
        d._image.alpha_composite(shine, (x, y))

def icon(d, cx, cy, r, kind, bg=BLUE):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg + (255,))
    d.ellipse((cx - r * .72, cy - r * .88, cx + r * .05, cy - r * .30), fill=(255, 255, 255, 52))
    s = r * 0.52; wh = (255, 255, 255, 255); lw = max(3, int(r * .16))
    if kind == 'check': d.line([(cx - s, cy), (cx - s * .25, cy + s * .7), (cx + s, cy - s * .75)], fill=wh, width=lw, joint='curve')
    elif kind == 'up': d.line([(cx, cy + s), (cx, cy - s)], fill=wh, width=lw); d.line([(cx - s * .6, cy - s * .35), (cx, cy - s), (cx + s * .6, cy - s * .35)], fill=wh, width=lw, joint='curve')
    elif kind == 'play': d.polygon([(cx - s * .6, cy - s), (cx - s * .6, cy + s), (cx + s, cy)], fill=wh)
    elif kind == 'chart':
        for i, bh in enumerate([.45, .75, 1.1]):
            bx = cx - s + i * s * .85
            d.rectangle((bx, cy + s - bh * s, bx + s * .5, cy + s), fill=wh)
    elif kind == 'heart':
        d.ellipse((cx - s * .95, cy - s * .85, cx - s * .02, cy + s * .08), fill=wh)
        d.ellipse((cx + s * .02, cy - s * .85, cx + s * .95, cy + s * .08), fill=wh)
        d.polygon([(cx - s * .88, cy - s * .18), (cx + s * .88, cy - s * .18), (cx, cy + s * 1.05)], fill=wh)
    elif kind == 'star':
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = s * 1.15 if i % 2 == 0 else s * .5
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=wh)
    elif kind == 'people':
        d.ellipse((cx - s * .55, cy - s, cx + s * .55, cy + s * .1), fill=wh)
        d.pieslice((cx - s * 1.05, cy - s * .1, cx + s * 1.05, cy + s * 1.7), 180, 360, fill=wh)
    elif kind == 'doc':
        for i in range(3): d.line((cx - s * .8, cy - s * .6 + i * s * .6, cx + s * .8, cy - s * .6 + i * s * .6), fill=wh, width=lw)
    elif kind == 'target':
        for rr in (s, s * .62, s * .26): d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=wh, width=lw)
    elif kind == 'signal':
        for i in range(4):
            bh = s * (0.4 + i * 0.32); bx = cx - s + i * s * .58
            d.rectangle((bx, cy + s - bh, bx + s * .36, cy + s), fill=wh)

class El:
    def __init__(self, im, x, y, enter='R', stagger=0.0, exit='R', estagger=0.0):
        self.im, self.x, self.y = im, x, y
        self.enter, self.stagger, self.exit, self.estagger = enter, stagger, exit, estagger

def ease_out_back(t):
    t = min(1, max(0, t)); c = 1.35
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def ease_in(t):
    t = min(1, max(0, t)); return t * t
def clamp01(v): return min(1.0, max(0.0, v))

DIRS = {'L': (-1, 0), 'R': (1, 0), 'U': (0, -1), 'D': (0, 1), 'deep': (0, 0), 'none': (0, 0)}
def draw_el(frame, el, t, seg_start, seg_end, last=False):
    dx = dy = 0.0; alpha = 1.0; scale = 1.0; rot = 0.0
    if el.enter != 'none':
        e = ease_out_back((t - (seg_start - 0.28) - el.stagger) / 0.68)
        if e <= 0: return
        ux, uy = DIRS[el.enter]
        dx += -ux * (1 - e) * 560; dy += -uy * (1 - e) * 380
        if el.enter == 'deep': scale = 0.68 + 0.32 * e
        rot += (1 - e) * 3.2 * (1 if ux >= 0 else -1)
        alpha *= clamp01(e * 1.6)
    if not last and el.exit != 'none':
        e2 = ease_in((t - (seg_end - 0.48 - el.estagger)) / 0.48)
        if e2 > 0:
            ux, uy = DIRS[el.exit]
            dx += ux * e2 * 620; dy += uy * e2 * 420
            if el.exit == 'deep': scale *= 1 - 0.45 * e2
            rot += e2 * 4 * (1 if ux >= 0 else -1)
            alpha *= 1 - e2
    if alpha <= 0.01: return
    im = el.im
    if scale != 1.0:
        im = im.resize((max(2, int(im.width * scale)), max(2, int(im.height * scale))), Image.LANCZOS)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    frame.alpha_composite(im, (int(el.x - PAD * scale + dx - (im.width - el.im.width * scale) / 2),
                               int(el.y - PAD * scale + dy - (im.height - el.im.height * scale) / 2)))

# ---------- character ----------
_gif = Image.open(BASE / 'assets' / 'qiu_dance.gif')
FRAMES = []
for i in range(_gif.n_frames):
    _gif.seek(i); FRAMES.append(_gif.convert('RGBA').copy())
_char_cache = {}
def char_img(t, h):
    idx = int(t * 12) % len(FRAMES); hh = int(round(h / 8) * 8)
    k = (idx, hh)
    if k not in _char_cache:
        im = FRAMES[idx]
        _char_cache[k] = im.resize((hh, hh), Image.LANCZOS)
        if len(_char_cache) > 400: _char_cache.clear(); _char_cache[k] = _char_cache.get(k, im.resize((hh, hh), Image.LANCZOS))
    return _char_cache[k]

# (time, cx, bottom, height, rot)  飞扑/出拳=前景放大 后空翻=rot+360 隧道=缩小居中
KEYS = [
    (0.0, 640, 782, 606, 0), (0.65, 640, 782, 606, 0), (1.05, 640, 648, 440, 0),
    (1.45, 640, 648, 440, 0), (1.95, 332, 638, 395, 0), (2.62, 332, 638, 395, 0),
    (3.0, 640, 530, 185, 0), (3.45, 885, 668, 525, 0), (4.55, 885, 668, 525, 0),
    (4.95, 640, 615, 400, 200), (5.3, 455, 800, 780, 360), (6.3, 455, 712, 650, 360),
    (6.75, 935, 768, 650, 360), (7.85, 935, 768, 650, 360), (8.3, 885, 668, 525, 360),
    (9.8, 885, 668, 525, 360), (10.3, 305, 748, 630, 360), (11.8, 305, 748, 630, 360),
    (12.25, 640, 628, 370, 360), (12.7, 945, 768, 630, 360), (13.85, 945, 768, 630, 360),
    (14.3, 885, 668, 525, 360), (15.8, 885, 668, 525, 360), (16.3, 305, 748, 630, 360),
    (17.12, 305, 748, 630, 360), (17.42, 520, 800, 740, 360), (17.85, 945, 752, 610, 360), (18.85, 945, 752, 610, 360),
    (19.3, 885, 668, 525, 360), (20.8, 885, 668, 525, 360), (21.3, 305, 748, 630, 360),
    (22.08, 305, 748, 630, 360), (22.42, 640, 615, 400, 560), (22.8, 560, 800, 760, 720), (23.3, 648, 718, 448, 720),
    (24.8, 648, 718, 448, 720), (25.3, 925, 668, 505, 720), (26.0, 925, 668, 505, 720),
]
def char_pose(t):
    if t <= KEYS[0][0]: return KEYS[0][1:]
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); u = u * u * (3 - 2 * u)
            return tuple(a[i] + (b[i] - a[i]) * u for i in range(1, 5))
    return KEYS[-1][1:]

def draw_char(frame, t):
    cx, bottom, h, rot = char_pose(t)
    cx2, _, h2, rot2 = char_pose(min(DUR, t + 0.05))
    speed = abs(h2 - h) + abs(rot2 - rot) * 1.4 + abs(cx2 - cx)
    im = char_img(t, h)
    # 地面阴影 + 倒影
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - h * .30, bottom - 16, cx + h * .30, bottom + 14), fill=(60, 95, 150, 74))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    rh = max(2, int(h * 0.30))
    refl = im.transpose(Image.FLIP_TOP_BOTTOM).resize((im.width, rh))
    grad = Image.linear_gradient('L').resize((1, rh)).point(lambda v: int((255 - v) * 0.17))
    refl.putalpha(Image.composite(refl.getchannel('A').point(lambda v: int(v * 0.5)),
                                  Image.new('L', refl.size, 0),
                                  grad.resize(refl.size)))
    frame.alpha_composite(refl.filter(ImageFilter.GaussianBlur(2)), (int(cx - im.width / 2), int(bottom - 4)))
    if abs(rot % 360) > 0.5:
        im = im.rotate(-rot, resample=Image.BICUBIC, expand=True)
    if speed > 26:
        im = im.filter(ImageFilter.GaussianBlur(min(2.4, speed / 42)))
    frame.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))

# ---------- floating UI ----------
def ui_tile(w, h, fn): return tile(w, h, fn)
def _capsule(label, dark=True):
    def fn(d, x, y, w, h):
        d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(22, 26, 34, 235) if dark else (255, 255, 255, 215),
                            outline=(255, 255, 255, 200), width=1)
        spaced(d, x + w / 2, y + h / 2 - 11, label, font('sans', 19, 600), (255, 255, 255, 255) if dark else INK + (255,), 2, 'center')
    return ui_tile(150, 42, fn)
UI = []
UI.append((_capsule('Titles'), 66, 34))
UI.append((_capsule('return'), 1064, 34))
def _clock(d, x, y, w, h):
    spaced(d, x + w / 2, y, '42:42', font('sans', 30, 700), INK + (235,), 3, 'center')
UI.append((ui_tile(130, 44, _clock), 575, 26))
def _wifi_batt(d, x, y, w, h):
    for i, r in enumerate((26, 18, 10)):
        d.arc((x + 26 - r, y + 30 - r, x + 26 + r, y + 30 + r), 215, 325, fill=INK + (230,), width=4)
    d.ellipse((x + 22, y + 26, x + 30, y + 34), fill=INK + (230,))
    d.rounded_rectangle((x + 66, y + 8, x + 118, y + 32), 6, outline=INK + (200,), width=2)
    d.rounded_rectangle((x + 69, y + 11, x + 104, y + 29), 4, fill=BLUE + (255,))
    d.rectangle((x + 119, y + 15, x + 124, y + 25), fill=INK + (200,))
UI.append((ui_tile(130, 44, _wifi_batt), 880, 30))
def _toggle(d, x, y, w, h):
    glass(d, x, y, w, h, 20, alpha=170)
    d.rounded_rectangle((x + 16, y + 14, x + 76, y + 44), 15, fill=BLUE + (255,))
    d.ellipse((x + 46, y + 17, x + 73, y + 41), fill=(255, 255, 255, 255))
UI.append((ui_tile(96, 58, _toggle), 34, 548))
def _heart_bubble(d, x, y, w, h):
    glass(d, x, y, w, h, 22, alpha=175)
    icon(d, x + 34, y + h / 2, 19, 'heart', bg=(255, 92, 120))
    spaced(d, x + 62, y + h / 2 - 12, '8.6万', font('sans', 21, 700), INK + (255,), 1)
UI.append((ui_tile(140, 58, _heart_bubble), 1100, 528))
def _up_btn(d, x, y, w, h):
    icon(d, x + w / 2, y + h / 2, 30, 'up')
UI.append((ui_tile(66, 66, _up_btn), 1162, 612))
def _traffic(d, x, y, w, h):
    glass(d, x, y, w, h, 14, alpha=165)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x + 14 + i * 26, y + 12, x + 30 + i * 26, y + 28), fill=c + (255,))
    d.rounded_rectangle((x + 98, y + 12, x + w - 14, y + 28), 8, fill=(225, 236, 250, 220))
UI.append((ui_tile(210, 42, _traffic), 296, 36))
def _search(d, x, y, w, h):
    glass(d, x, y, w, h, 21, alpha=170)
    d.ellipse((x + 16, y + 11, x + 36, y + 31), outline=GRAY + (255,), width=3)
    d.line((x + 33, y + 28, x + 42, y + 37), fill=GRAY + (255,), width=3)
    spaced(d, x + 52, y + 10, 'SEARCH', font('sans', 16, 600), GRAY + (255,), 4)
UI.append((ui_tile(196, 44, _search), 56, 636))

BOUNDARIES = [1, 3, 5, 6.5, 8, 10, 12, 14, 16, 17.5, 19, 21, 22.5, 25]
def draw_ui(frame, t):
    f = 0.0
    for b in BOUNDARIES:
        f = max(f, 1 - abs(t - b) / 0.42)
    f = clamp01(f)
    for i, (im, x, y) in enumerate(UI):
        drift = math.sin(t * 1.3 + i * 1.7) * 5
        cx, cy = x + im.width / 2 - PAD, y + im.height / 2 - PAD
        ox = (cx - 640) / 640 * f * 190; oy = (cy - 360) / 360 * f * 90
        scale = 1 + f * 0.45
        tile_im = im
        if scale != 1:
            tile_im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        if f > 0.25:
            tile_im = tile_im.filter(ImageFilter.GaussianBlur(f * 1.8))
        a = 0.92 - f * 0.25
        tile_im = tile_im.copy(); tile_im.putalpha(tile_im.getchannel('A').point(lambda v: int(v * a)))
        frame.alpha_composite(tile_im, (int(x - PAD * scale + ox), int(y - PAD * scale + drift + oy)))

# ---------- segment content builders ----------
def T(w, h, fn): return tile(w, h, fn)

def cover_els():
    def card(d, x, y, w, h):
        glass(d, x, y, w, h, 30, alpha=188)
        spaced(d, x + w / 2, y + 26, '2026', font('sans', 30, 800), BLUE + (255,), 14, 'center')
        bar_title(d, x + w / 2, y + 62, '年度总结', 74, INK, 'center')
        spaced(d, x + w / 2, y + 156, 'ANNUAL SUMMARY', font('sans', 19, 600), GRAY + (255,), 8, 'center')
        spaced(d, x + w / 2, y + 192, '汇报人：秋（示例数据）', font('sans', 20, 500), GRAY + (255,), 3, 'center')
    return [El(T(896, 224, card), 192, 442, 'none', 0, 'deep')]

def toc_els():
    els = []
    def bar(d, x, y, w, h):
        glass(d, x, y, w, h, 26, alpha=175)
        icon(d, x + 42, y + h / 2, 24, 'signal')
        d.rounded_rectangle((x + 86, y + h / 2 - 7, x + w - 96, y + h / 2 + 7), 7, fill=(214, 230, 250, 255))
        d.rounded_rectangle((x + 86, y + h / 2 - 7, x + 86 + (w - 182) * 0.72, y + h / 2 + 7), 7, fill=BLUE + (255,))
        icon(d, x + w - 44, y + h / 2, 26, 'up')
    els.append(El(T(620, 72, bar), 330, 556, 'D', 0, 'L'))
    def title(d, x, y, w, h):
        spaced(d, x, y, '目录', font('serif', 62, 900), INK + (255,), 10)
        spaced(d, x + 4, y + 80, 'CONTENTS', font('sans', 21, 700), BLUE + (255,), 9)
        d.rectangle((x + 4, y + 118, x + 64, y + 124), fill=BLUE + (255,))
    els.append(El(T(300, 140, title), 62, 150, 'L', 0.12, 'L'))
    items = [('01', '项目复盘', '128 个项目 · 达成 126%'), ('02', '增长数据', '粉丝 1.2万 → 8.6万'),
             ('03', '内容成果', '总播放 1200万'), ('04', '明年计划', '粉丝冲 20万')]
    def card(d, x, y, w, h):
        glass(d, x, y, w, h, 28, alpha=162)
        for i, (num, t1, t2) in enumerate(items):
            cx = x + 36 + (i % 2) * (w / 2); cy = y + 34 + (i // 2) * (h / 2)
            d.ellipse((cx, cy, cx + 62, cy + 62), fill=(255, 255, 255, 245), outline=(205, 224, 248, 255), width=2)
            spaced(d, cx + 31, cy + 14, num, font('sans', 27, 800), BLUE + (255,), 1, 'center')
            spaced(d, cx + 82, cy + 2, t1, font('serif', 33, 900), INK + (255,), 4)
            spaced(d, cx + 82, cy + 48, t2, font('sans', 18, 500), GRAY + (255,), 1)
    els.append(El(T(716, 400, card), 500, 150, 'R', 0.25, 'deep'))
    def ring(d, x, y, w, h):
        for r, a in [(300, 150), (238, 110), (176, 80)]:
            d.ellipse((x + w / 2 - r, y + h / 2 - r * .30, x + w / 2 + r, y + h / 2 + r * .30),
                      outline=BLUE + (a,), width=4)
    els.append(El(T(640, 200, ring), 60, 520, 'deep', 0.1, 'deep'))
    return els

def chapter_els(num, title, en, desc):
    els = []
    def txt(d, x, y, w, h):
        spaced(d, x, y, f'CHAPTER {num}', font('sans', 20, 700), BLUE + (255,), 7)
        spaced(d, x - 6, y + 34, title, font('serif', 96, 900), INK + (255,), 16)
        spaced(d, x, y + 158, en, font('sans', 19, 600), GRAY + (255,), 5)
        spaced(d, x, y + 196, desc, font('sans', 21, 500), GRAY + (255,), 2)
        d.rectangle((x, y + 248, x + 92, y + 262), fill=BLUE + (255,))
        d.rectangle((x + 100, y + 248, x + 140, y + 262), fill=INK + (255,))
    els.append(El(T(560, 290, txt), 110, 196, 'L', 0, 'L'))
    def scale(d, x, y, w, h):
        for i in range(4):
            yy = y + i * 92; cur = (i == int(num) - 1)
            spaced(d, x, yy, f'0{i+1}', font('sans', 30 if cur else 22, 800), (BLUE if cur else GRAY) + (255,), 2)
            d.line((x + 58, yy + 16, x + (118 if cur else 88), yy + 16), fill=(BLUE if cur else (190, 202, 218)) + (255,), width=4 if cur else 2)
    els.append(El(T(140, 380, scale), 1120, 180, 'R', 0.15, 'R'))
    return els

def content01a():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w, y, '项目复盘', 46, INK, 'right')
        d.rounded_rectangle((x + w - 196, y + 66, x + w, y + 104), 19, fill=BLUE + (255,))
        spaced(d, x + w - 98, y + 74, '全年交付', font('sans', 20, 700), (255, 255, 255, 255), 4, 'center')
    els.append(El(T(420, 116, head), 790, 96, 'R', 0, 'R'))
    rows = [('01', '完成项目', '128 个'), ('02', '目标达成率', '126%'), ('03', '合作客户', '46 家')]
    for i, (n, t1, t2) in enumerate(rows):
        def row(d, x, y, w, h, n=n, t1=t1, t2=t2):
            glass(d, x, y, w, h, 22, alpha=168)
            spaced(d, x + 26, y + 20, n, font('sans', 30, 800), BLUE + (255,), 1)
            spaced(d, x + 96, y + 24, t1, font('sans', 24, 600), INK + (255,), 3)
            spaced(d, x + w - 26, y + 18, t2, font('sans', 32, 800), INK + (255,), 1, 'right')
        els.append(El(T(440, 82, row), 756, 248 + i * 104, 'R', 0.1 + i * 0.1, 'R'))
    return els

def content01b():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w / 2, y, '交付节奏', 48, INK, 'center')
    els.append(El(T(500, 72, head), 150, 84, 'U', 0, 'U'))
    rows = [('check', '项目交付', '128 个全部上线'), ('heart', '客户复购率', '78% 的客户回来啦'), ('star', '单条爆款', '播放 320万')]
    for i, (ic, t1, t2) in enumerate(rows):
        def row(d, x, y, w, h, ic=ic, t1=t1, t2=t2):
            glass(d, x, y, w, h, 24, alpha=168)
            icon(d, x + 52, y + h / 2, 30, ic)
            spaced(d, x + 104, y + 22, t1, font('serif', 30, 900), INK + (255,), 4)
            spaced(d, x + 104, y + 64, t2, font('sans', 20, 500), GRAY + (255,), 2)
        els.append(El(T(560, 112, row), 110, 196 + i * 140, 'L', 0.08 + i * 0.1, 'L'))
    return els

def content02a():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w / 2, y, '增长曲线', 48, INK, 'center')
    els.append(El(T(500, 72, head), 560, 70, 'U', 0, 'U'))
    # 蓝色细弧线
    def arc(d, x, y, w, h):
        d.arc((x, y - 190, x + w, y + h + 190), 18, 162, fill=BLUE + (150,), width=3)
    els.append(El(T(660, 330, arc), 540, 240, 'deep', 0, 'deep'))
    cards = [('1.2万', '年初粉丝', 'people', False), ('3.4万', '年中粉丝', 'chart', False),
             ('8.6万', '年末粉丝', 'star', True), ('1200万', '总播放量', 'play', False), ('+617%', '全年增长', 'up', False)]
    pos = [(548, 452), (700, 330), (856, 262), (1012, 330), (1096, 452)]
    for i, ((big, lab, ic, blue), (px, py)) in enumerate(zip(cards, pos)):
        w, h = (196, 196) if blue else (158, 158)
        def card(d, x, y, w, h, big=big, lab=lab, ic=ic, blue=blue):
            glass(d, x, y, w, h, 26, blue=blue, alpha=170)
            icon(d, x + w / 2, y + 46, 24, ic, bg=(255, 255, 255) if blue else BLUE)
            if blue:  # 白圆底蓝图标重绘
                d.ellipse((x + w/2 - 24, y + 22, x + w/2 + 24, y + 70), fill=(255, 255, 255, 255))
                icon(d, x + w / 2, y + 46, 17, ic)
            spaced(d, x + w / 2, y + 84, big, font('sans', 34 if blue else 28, 800),
                   (255, 255, 255, 255) if blue else INK + (255,), 1, 'center')
            spaced(d, x + w / 2, y + h - 40, lab, font('sans', 18, 500),
                   (235, 244, 255, 255) if blue else GRAY + (255,), 3, 'center')
        els.append(El(T(w, h, card), px - w // 2, py - h // 2, 'deep', 0.08 + i * 0.09, 'deep'))
    return els

def content02b():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x, y, '数据总览', 46, INK, 'left')
    els.append(El(T(420, 70, head), 110, 96, 'L', 0, 'L'))
    def top(d, x, y, w, h):
        glass(d, x, y, w, h, 24, alpha=168)
        icon(d, x + 50, y + h / 2, 28, 'people')
        spaced(d, x + 100, y + 24, '粉丝总量', font('sans', 22, 600), GRAY + (255,), 4)
        spaced(d, x + w - 30, y + 16, '86,000', font('sans', 44, 800), INK + (255,), 1, 'right')
    els.append(El(T(600, 104, top), 110, 196, 'L', 0.08, 'L'))
    def big(d, x, y, w, h):
        glass(d, x, y, w, h, 26, blue=True)
        spaced(d, x + 36, y + 30, '全年总播放量', font('sans', 23, 600), (225, 240, 255, 255), 5)
        spaced(d, x + 34, y + 72, '12,000,000', font('sans', 72, 800), (255, 255, 255, 255), 1)
        spaced(d, x + 36, y + 168, '单条最高 320万 · 爆款诞生啦', font('sans', 20, 500), (225, 240, 255, 255), 2)
    els.append(El(T(600, 224, big), 110, 330, 'L', 0.18, 'L'))
    return els

def content03a():
    els = []
    def card(d, x, y, w, h):
        glass(d, x, y, w, h, 26, alpha=168)
        bar_title(d, x + 36, y + 28, '内容成果', 42, INK, 'left')
        spaced(d, x + 36, y + 92, '双平台同步更新，教程与成片', font('sans', 21, 500), GRAY + (255,), 2)
        spaced(d, x + 36, y + 126, '一起跑，爆款单条 320万播放。', font('sans', 21, 500), GRAY + (255,), 2)
    els.append(El(T(560, 186, card), 640, 104, 'R', 0, 'R'))
    def chart(d, x, y, w, h):
        glass(d, x, y, w, h, 26, alpha=168)
        rows = [('教程类', 80), ('成片类', 45), ('直播切片', 35), ('图文类', 30)]
        for i, (lab, v) in enumerate(rows):
            yy = y + 34 + i * 56
            spaced(d, x + 32, yy, lab, font('sans', 20, 600), INK + (255,), 2)
            d.rounded_rectangle((x + 150, yy + 2, x + w - 96, yy + 24), 11, fill=(220, 234, 252, 255))
            d.rounded_rectangle((x + 150, yy + 2, x + 150 + (w - 246) * v / 100, yy + 24), 11, fill=BLUE + (255,))
            spaced(d, x + w - 32, yy - 2, f'{v}%', font('sans', 22, 800), BLUE + (255,), 0, 'right')
    els.append(El(T(560, 262, chart), 640, 330, 'R', 0.14, 'R'))
    return els

def content03b():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w / 2, y, '四象限复盘', 44, INK, 'center')
    els.append(El(T(520, 68, head), 120, 76, 'U', 0, 'U'))
    items = [('star', '爆款', '320万播放'), ('heart', '口碑', '复购率 78%'),
             ('chart', '增长', '粉丝 +617%'), ('check', '交付', '128 个项目')]
    for i, (ic, t1, t2) in enumerate(items):
        def card(d, x, y, w, h, ic=ic, t1=t1, t2=t2):
            glass(d, x, y, w, h, 24, alpha=170)
            icon(d, x + 48, y + 48, 27, ic)
            spaced(d, x + 94, y + 26, t1, font('serif', 32, 900), INK + (255,), 4)
            spaced(d, x + 36, y + 104, t2, font('sans', 22, 600), GRAY + (255,), 2)
        els.append(El(T(292, 168, card), 110 + (i % 2) * 316, 178 + (i // 2) * 196,
                      'L' if i % 2 == 0 else 'deep', 0.08 + i * 0.09, 'L'))
    return els

def content04a():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w, y, '明年计划', 46, INK, 'right')
    els.append(El(T(420, 70, head), 790, 84, 'R', 0, 'R'))
    rows = [('01', '粉丝冲 20万', '双平台一起涨'), ('02', '团队扩到 12 人', '从 8 人再出发'), ('03', '产品标准化', '演示包可复制交付')]
    for i, (n, t1, t2) in enumerate(rows):
        def card(d, x, y, w, h, n=n, t1=t1, t2=t2):
            glass(d, x, y, w, h, 24, alpha=168)
            d.ellipse((x + 28, y + 30, x + 90, y + 92), outline=BLUE + (255,), width=3)
            spaced(d, x + 59, y + 44, n, font('sans', 27, 800), BLUE + (255,), 1, 'center')
            spaced(d, x + 118, y + 28, t1, font('serif', 31, 900), INK + (255,), 3)
            spaced(d, x + 118, y + 72, t2, font('sans', 20, 500), GRAY + (255,), 2)
        els.append(El(T(500, 122, card), 700, 186 + i * 150, 'R', 0.08 + i * 0.1, 'R'))
    return els

def content04b():
    els = []
    def head(d, x, y, w, h):
        bar_title(d, x + w / 2, y, '明年四件事', 50, INK, 'center')
        spaced(d, x + w / 2, y + 72, 'NEXT YEAR PLAN', font('sans', 17, 600), GRAY + (255,), 8, 'center')
    els.append(El(T(640, 112, head), 320, 66, 'U', 0, 'U'))
    cols = [('target', '冲刺目标', '粉丝 20万\n播放翻一倍'), ('people', '团队扩张', '3 人 → 8 人\n明年到 12 人'),
            ('doc', '产品沉淀', '模板与流程\n标准化交付'), ('heart', '陪伴用户', '每周更新\n认真回复')]
    for i, (ic, t1, t2) in enumerate(cols):
        def card(d, x, y, w, h, ic=ic, t1=t1, t2=t2):
            glass(d, x, y, w, h, 26, alpha=166)
            icon(d, x + w / 2, y + 62, 34, ic)
            spaced(d, x + w / 2, y + 118, t1, font('serif', 30, 900), INK + (255,), 4, 'center')
            for j, line in enumerate(t2.split('\n')):
                spaced(d, x + w / 2, y + 172 + j * 36, line, font('sans', 20, 500), GRAY + (255,), 2, 'center')
        els.append(El(T(272, 308, card), 86 + i * 292, 224, 'D', 0.08 + i * 0.1, 'D'))
    return els

def end_els():
    def txt(d, x, y, w, h):
        spaced(d, x, y, '感谢您的观赏', font('serif', 72, 900), INK + (255,), 12)
        spaced(d, x + 4, y + 104, 'THANK YOU FOR WATCHING', font('sans', 20, 700), BLUE + (255,), 7)
        spaced(d, x + 4, y + 148, '秋的 2026 · 示例数据 · 明年见', font('sans', 21, 500), GRAY + (255,), 3)
        d.rectangle((x + 4, y + 196, x + 96, y + 210), fill=BLUE + (255,))
    return [El(T(620, 230, txt), 110, 240, 'L', 0, 'none')]

SEGMENTS = [  # (start, end, char_front, builder)
    (0, 1, True, cover_els), (1, 3, True, toc_els),
    (3, 5, True, lambda: chapter_els('01', '项目复盘', 'CLICK HERE TO ADD A TITLE', '128 个项目，目标达成 126%')),
    (5, 6.5, True, content01a), (6.5, 8, True, content01b),
    (8, 10, True, lambda: chapter_els('02', '增长数据', 'CLICK HERE TO ADD A TITLE', '粉丝从 1.2万 涨到 8.6万')),
    (10, 12, True, content02a), (12, 14, True, content02b),
    (14, 16, True, lambda: chapter_els('03', '内容成果', 'CLICK HERE TO ADD A TITLE', '总播放 1200万，爆款 320万')),
    (16, 17.5, True, content03a), (17.5, 19, True, content03b),
    (19, 21, True, lambda: chapter_els('04', '明年计划', 'CLICK HERE TO ADD A TITLE', '团队 3 人到 8 人，明年冲 20万粉')),
    (21, 22.5, True, content04a), (22.5, 25, True, content04b),
    (25, 26, True, end_els),
]
BUILT = [(s, e, front, fn()) for s, e, front, fn in SEGMENTS]

def render_frame(t):
    frame = BG.copy()
    active = [(s, e, front, els) for s, e, front, els in BUILT if s - 0.3 <= t < e + 0.02]
    for s, e, front, els in active:
        if not front:
            for el in els: draw_el(frame, el, t, s, e, last=(e >= DUR))
    draw_char(frame, t)
    for s, e, front, els in active:
        if front:
            for el in els: draw_el(frame, el, t, s, e, last=(e >= DUR))
    draw_ui(frame, t)
    return frame.convert('RGB')

def make_audio(path):
    sr = 44100; n = int(sr * DUR); audio = np.zeros(n, dtype=np.float32)
    tt = np.arange(n) / sr
    chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]
    for i in range(13):
        seg = slice(int(i * 2 * sr), int(min(DUR, (i + 1) * 2) * sr))
        env = np.minimum(1, np.arange(seg.stop - seg.start) / (sr * 0.4)) * 0.5
        for f in chords[i % 4]:
            audio[seg] += (np.sin(2 * np.pi * f * tt[seg]) * 0.045 * env).astype(np.float32)
    for beat in np.arange(0, DUR, 0.5):
        i0 = int(beat * sr); ln = int(0.16 * sr)
        env = np.exp(-np.arange(ln) / (sr * 0.045))
        audio[i0:i0 + ln] += (np.sin(2 * np.pi * 62 * np.arange(ln) / sr) * env * 0.5).astype(np.float32)
        j0 = int((beat + 0.25) * sr); ln2 = int(0.05 * sr)
        if j0 + ln2 < n:
            audio[j0:j0 + ln2] += (np.random.default_rng(int(beat * 10)).standard_normal(ln2) *
                                   np.exp(-np.arange(ln2) / (sr * 0.012)) * 0.07).astype(np.float32)
    audio = np.clip(audio, -0.9, 0.9)
    with wave.open(str(path), 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    if '--stills' in sys.argv:
        times = [0.5, 2.2, 4.2, 5.9, 7.3, 9.2, 11.2, 13.2, 15.2, 16.9, 18.3, 20.2, 21.9, 24.2, 25.6]
        for t in times:
            render_frame(t).save(f'/tmp/still_{t}.jpg', quality=88)
        print('stills done'); sys.exit()
    wav = OUT / 'bgm_v3.wav'; make_audio(wav)
    out = OUT / '秋_2026年度总结演示动画.mp4'
    cmd = ['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', str(wav), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19',
           '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-shortest', str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(render_frame(i / FPS).tobytes())
        if i % 150 == 0: print(f'frame {i}', flush=True)
    proc.stdin.close(); proc.wait()
    print('saved', out, out.stat().st_size)

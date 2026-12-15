#!/usr/bin/env python3
"""首次运行自动补齐素材：背景程序化生成、字体从 Google Fonts 下载、
跳舞角色 GIF 程序化绘制占位（可替换 assets/qiu_dance.gif 为自己的角色）。
仓库只含文本文件，靠这个脚本让 skill 自包含可复现。"""
import base64, math, shutil, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ASSETS = BASE / 'assets'
FONTS = ASSETS / 'fonts'
FONT_URLS = {
    FONTS / 'NotoSerifSC.ttf': 'https://github.com/google/fonts/raw/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
    FONTS / 'NotoSansSC.ttf': 'https://github.com/google/fonts/raw/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf',
    ASSETS / 'ZCOOLKuaiLe-Regular.ttf': 'https://github.com/google/fonts/raw/main/ofl/zcoolkuaile/ZCOOLKuaiLe-Regular.ttf',
}
SYSTEM_FALLBACKS = [
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/System/Library/Fonts/PingFang.ttc',
    'C:/Windows/Fonts/msyh.ttc',
]

def make_bg(path, w=1920, h=1080):
    """无限白影棚：上部墙面渐变、下1/3镜面地板+地平高光+透视反光带+蓝圆环。"""
    from PIL import Image, ImageDraw, ImageFilter
    img = Image.new('RGB', (w, h), (248, 250, 253))
    d = ImageDraw.Draw(img, 'RGBA')
    horizon = int(h * 0.68)
    for y in range(horizon):  # 墙面：顶部略灰到地平线近白
        t = y / horizon
        d.line([(0, y), (w, y)], fill=(int(238 + 14 * t), int(242 + 11 * t), int(248 + 6 * t)))
    for y in range(horizon, h):  # 地板：镜面渐变
        t = (y - horizon) / (h - horizon)
        d.line([(0, y), (w, y)], fill=(int(252 - 10 * t), int(253 - 8 * t), int(255 - 4 * t)))
    # 柔和彩色光晕
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for cx, cy, r, col in [(w*0.18, h*0.30, 420, (150, 190, 255, 60)),
                           (w*0.85, h*0.25, 380, (255, 190, 220, 55)),
                           (w*0.55, h*0.15, 300, (190, 170, 255, 45))]:
        gd.ellipse((cx-r, cy-r, cx+r, cy+r), fill=col)
    img = Image.alpha_composite(img.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(0, horizon), (w, horizon)], fill=(255, 255, 255, 220), width=3)  # 地平高光
    for i in range(-6, 7):  # 地板透视反光带
        x0 = w/2 + i * 90; x1 = w/2 + i * 340
        d.line([(x0, horizon), (x1, h)], fill=(190, 210, 235, 70), width=2)
    for r, a in [(330, 90), (250, 60)]:  # 蓝色发光圆环（地板）
        d.ellipse((w/2-r, horizon+40-r*0.16, w/2+r, horizon+40+r*0.16),
                  outline=(43, 127, 255, a), width=5)
    img.convert('RGB').save(path)

def draw_chibi(size=360, phase=0.0):
    """程序化 Q 版角色一帧：蓝紫长发猫耳、异色瞳、星星裙，摆臂蹦跳。"""
    from PIL import Image, ImageDraw
    S = size * 2  # 超采样抗锯齿
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    bounce = int(math.sin(phase * math.pi * 2) * S * 0.03)
    cx, cy = S // 2, int(S * 0.52) + bounce
    hair, hair2 = (110, 90, 220, 255), (160, 120, 255, 255)
    skin, dress, white = (255, 228, 210, 255), (120, 100, 235, 255), (255, 255, 255, 255)
    # 长发（身后）
    d.rounded_rectangle((cx-S*0.24, cy-S*0.34, cx+S*0.24, cy+S*0.34), S*0.20, fill=hair)
    d.rounded_rectangle((cx-S*0.24, cy+S*0.05, cx+S*0.24, cy+S*0.34), S*0.16, fill=hair2)
    # 腿与鞋
    step = math.sin(phase * math.pi * 2) * S * 0.04
    for sgn in (-1, 1):
        lx = cx + sgn * S * 0.09 + (step if sgn > 0 else -step)
        d.rounded_rectangle((lx-S*0.045, cy+S*0.20, lx+S*0.045, cy+S*0.40), S*0.04, fill=skin)
        d.ellipse((lx-S*0.07, cy+S*0.38, lx+S*0.07, cy+S*0.45), fill=(60, 50, 110, 255))
    # 裙子
    d.polygon([(cx-S*0.10, cy-S*0.02), (cx+S*0.10, cy-S*0.02),
               (cx+S*0.22, cy+S*0.24), (cx-S*0.22, cy+S*0.24)], fill=dress)
    d.polygon([(cx-S*0.22, cy+S*0.24), (cx+S*0.22, cy+S*0.24),
               (cx+S*0.18, cy+S*0.17), (cx-S*0.18, cy+S*0.17)], fill=white)
    # 星星
    sx, sy, r = cx, cy + S*0.08, S*0.05
    pts = []
    for i in range(10):
        ang = -math.pi/2 + i * math.pi/5; rr = r if i % 2 == 0 else r*0.45
        pts.append((sx + rr*math.cos(ang), sy + rr*math.sin(ang)))
    d.polygon(pts, fill=(255, 215, 90, 255))
    # 手臂（随节拍摆动）
    swing = math.sin(phase * math.pi * 2) * S * 0.10
    for sgn in (-1, 1):
        hx, hy = cx + sgn*S*0.30, cy - S*0.10 + (swing if sgn > 0 else -swing)
        d.line([(cx+sgn*S*0.09, cy), (hx, hy)], fill=skin, width=int(S*0.07))
        d.ellipse((hx-S*0.045, hy-S*0.045, hx+S*0.045, hy+S*0.045), fill=skin)
    # 头
    d.ellipse((cx-S*0.20, cy-S*0.42, cx+S*0.20, cy-S*0.02), fill=skin)
    # 猫耳
    for sgn in (-1, 1):
        d.polygon([(cx+sgn*S*0.17, cy-S*0.34), (cx+sgn*S*0.20, cy-S*0.50),
                   (cx+sgn*S*0.05, cy-S*0.40)], fill=hair)
        d.polygon([(cx+sgn*S*0.145, cy-S*0.36), (cx+sgn*S*0.165, cy-S*0.45),
                   (cx+sgn*S*0.08, cy-S*0.39)], fill=(255, 170, 200, 255))
    # 刘海
    d.pieslice((cx-S*0.21, cy-S*0.46, cx+S*0.21, cy-S*0.10), 180, 360, fill=hair)
    d.polygon([(cx-S*0.21, cy-S*0.28), (cx+S*0.21, cy-S*0.28),
               (cx+S*0.10, cy-S*0.20), (cx, cy-S*0.30), (cx-S*0.10, cy-S*0.20)], fill=hair)
    # 异色瞳 + 腮红 + 嘴
    blink = (phase % 1.0) > 0.92
    for sgn, col in [(-1, (240, 110, 170, 255)), (1, (240, 180, 60, 255))]:
        ex, ey = cx + sgn*S*0.09, cy - S*0.20
        if blink:
            d.line([(ex-S*0.035, ey), (ex+S*0.035, ey)], fill=(60, 40, 60, 255), width=int(S*0.012))
        else:
            d.ellipse((ex-S*0.035, ey-S*0.05, ex+S*0.035, ey+S*0.05), fill=col)
            d.ellipse((ex-S*0.015, ey-S*0.035, ex+S*0.015, ey+S*0.02), fill=(255, 255, 255, 255))
        d.ellipse((cx+sgn*S*0.14-S*0.04, cy-S*0.15, cx+sgn*S*0.14+S*0.04, cy-S*0.10),
                  fill=(255, 170, 190, 160))
    d.arc((cx-S*0.04, cy-S*0.16, cx+S*0.04, cy-S*0.08), 15, 165, fill=(200, 90, 110, 255),
          width=int(S*0.012))
    return img.resize((size, size), Image.LANCZOS)

def make_dance_gif(path, frames=16):
    imgs = [draw_chibi(360, i / frames) for i in range(frames)]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=125, loop=0, disposal=2)
    imgs[0].save(ASSETS / 'qiu_fullbody_cutout.png')

def decode_bundled():
    # 素材以 .b64 文本随仓库分发（连接器只支持 UTF-8 快照），首次运行解码还原原文件
    for b64 in sorted(ASSETS.rglob('*.b64')):
        dest = b64.with_suffix('')
        if not dest.exists():
            print(f'[silk-ppt] 还原素材 {dest.relative_to(BASE)}')
            dest.write_bytes(base64.b64decode(b64.read_text()))

def ensure_assets():
    ASSETS.mkdir(parents=True, exist_ok=True); FONTS.mkdir(parents=True, exist_ok=True)
    decode_bundled()
    for name in ('bg_studio.png', 'bg_studio_v3.png'):
        if not (ASSETS / name).exists():
            print(f'[silk-ppt] 生成背景 {name}'); make_bg(ASSETS / name)
    for dest, url in FONT_URLS.items():
        if dest.exists() and dest.stat().st_size > 10000:
            continue
        try:
            print(f'[silk-ppt] 下载字体 {dest.name}')
            urllib.request.urlretrieve(url, dest)
        except Exception as e:
            print(f'[silk-ppt] 字体下载失败 {dest.name}: {e}，尝试系统字体兜底')
            for fb in SYSTEM_FALLBACKS:
                if Path(fb).exists():
                    shutil.copy(fb, dest); break
    if not (ASSETS / 'qiu_dance.gif').exists():
        print('[silk-ppt] 生成跳舞角色 GIF（程序化占位，可替换为自己的角色）')
        make_dance_gif(ASSETS / 'qiu_dance.gif')

if __name__ == '__main__':
    ensure_assets(); print('[silk-ppt] 素材齐全')

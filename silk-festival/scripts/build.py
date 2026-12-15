#!/usr/bin/env python3
"""silk-festival 独立生成脚本：python3 scripts/build.py <输出目录> [--mp4]"""
import sys, json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path.home() / 'workspace/.pylibs'))
# 复用参数化引擎（同目录 engine.py），素材指向本 skill assets
import engine
import base64
for _n in ['qiu_dance.gif','bg.png']:
    _p=BASE/'assets'/_n; _b=BASE/'assets'/(_n+'.b64')
    if not _p.exists() and _b.exists(): _p.write_bytes(base64.b64decode(_b.read_text()))
engine.GIF = BASE / 'assets' / 'qiu_dance.gif'
cfg_raw = json.loads((BASE / 'variant.json').read_text())
def tup(x):
    return tuple(tup(i) for i in x) if isinstance(x, list) else x
cfg = tup(cfg_raw)
out = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else BASE / 'output'
out.mkdir(parents=True, exist_ok=True)
bg = engine.make_bg(cfg[2], cfg[3], cfg[4], out / '背景.png')
# 优先用随包背景（与生成时一致）
import shutil
shutil.copy(BASE / 'assets' / 'bg.png', out / '背景.png')
from PIL import Image
bg = Image.open(out / '背景.png')
title = cfg[6].replace('|', '')
pptx = engine.build_pptx(cfg, out / '背景.png', out / f'{title}_丝滑PPT.pptx')
engine.render_slide(cfg, bg, 0).save(out / '封面预览.png')
print('saved', pptx)
if '--mp4' in sys.argv:
    tmp = out / '_frames'; tmp.mkdir(exist_ok=True)
    mp4 = engine.make_mp4(cfg, bg, out / f'{title}_演示动画.mp4', tmp)
    for p in tmp.glob('*.png'): p.unlink()
    tmp.rmdir(); print('saved', mp4)

#!/usr/bin/env python3
"""秋2026年度总结 v3 PPT：11页，Morph平滑切换，自动换片时长与分镜一致。"""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent  # skill 根目录
ROOT = BASE
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / 'output'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path.home() / 'workspace/.pylibs'))
sys.path.insert(0,str(Path(__file__).resolve().parent)); from bootstrap_assets import ensure_assets; ensure_assets()
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

SX, SY = 13.333 / 1280, 7.5 / 720
def X(v): return Inches(v * SX)
def Y(v): return Inches(v * SY)
BLUE = RGBColor(0x2B, 0x7F, 0xFF); INK = RGBColor(0x18, 0x1C, 0x24); GRAY = RGBColor(0x6E, 0x7A, 0x8C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SERIF, SANS = 'Noto Serif SC', 'Microsoft YaHei'
GIF = BASE / 'assets' / 'qiu_dance.gif'

def set_alpha(shape, pct):
    sp = shape.fill._xPr.find(qn('a:solidFill'))
    if sp is None: return
    srgb = sp.find(qn('a:srgbClr'))
    a = etree.SubElement(srgb, qn('a:alpha')); a.set('val', str(int(pct * 1000)))

def text(slide, name, x, y, w, h, s, size=20, color=INK, font=SANS, bold=False, align='left', spacing=None):
    tb = slide.shapes.add_textbox(X(x), Y(y), X(w), Y(h)); tb.name = '!!' + name
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(s.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}[align]
        if spacing is not None:
            p._p.get_or_add_pPr().set('spc', str(int(spacing * 100)))
        for r in p.runs:
            r.font.size = Pt(size * 0.75); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font
    return tb

def card(slide, name, x, y, w, h, blue=False, alpha=46):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(x), Y(y), X(w), Y(h))
    sh.name = '!!' + name; sh.adjustments[0] = 0.09
    sh.fill.solid(); sh.fill.fore_color.rgb = BLUE if blue else WHITE
    set_alpha(sh, 96 if blue else alpha)
    sh.line.color.rgb = WHITE; sh.line.width = Pt(1.5); sh.shadow.inherit = True
    return sh

def icon(slide, name, cx, cy, r, glyph):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, X(cx - r), Y(cy - r), X(2 * r), Y(2 * r))
    sh.name = '!!' + name; sh.fill.solid(); sh.fill.fore_color.rgb = BLUE
    sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.text = glyph; p.alignment = PP_ALIGN.CENTER
    for run in p.runs:
        run.font.size = Pt(r * 0.72); run.font.bold = True; run.font.color.rgb = WHITE; run.font.name = SANS
    return sh

def capsule(slide, name, x, y, label):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(x), Y(y), X(150), Y(42))
    sh.name = '!!' + name; sh.adjustments[0] = 0.5
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0x16, 0x1A, 0x22); set_alpha(sh, 92)
    sh.line.color.rgb = WHITE; sh.line.width = Pt(1); sh.shadow.inherit = False
    tf = sh.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = False
    p = tf.paragraphs[0]; p.text = label; p.alignment = PP_ALIGN.CENTER
    for run in p.runs:
        run.font.size = Pt(14); run.font.color.rgb = WHITE; run.font.name = SANS
    return sh

def char(slide, cx, bottom, h):
    pic = slide.shapes.add_picture(str(GIF), X(cx - h / 2), Y(bottom - h), X(h), Y(h))
    pic.name = '!!qiu'
    return pic

def ui(slide):
    capsule(slide, 'titles', 66, 34, 'Titles')
    capsule(slide, 'return', 1064, 34, 'return')
    text(slide, 'clock', 575, 26, 130, 44, '42:42', 30, INK, SANS, True, 'center', 3)
    icon(slide, 'upbtn', 1195, 645, 30, '↑')

def chapter(slide, num, title, desc):
    text(slide, 'chap_en', 110, 196, 400, 34, f'CHAPTER {num}', 20, BLUE, SANS, True, 'left', 7)
    text(slide, 'chap_title', 104, 230, 560, 130, title, 96, INK, SERIF, True, 'left', 16)
    text(slide, 'chap_sub', 110, 372, 560, 30, 'CLICK HERE TO ADD A TITLE', 19, GRAY, SANS, False, 'left', 5)
    text(slide, 'chap_desc', 110, 412, 560, 34, desc, 21, GRAY)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(110), Y(466), X(92), Y(14))
    bar.name = '!!chap_bar'; bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background(); bar.shadow.inherit = False
    for i in range(4):
        cur = i == int(num) - 1
        text(slide, f'scale{i}', 1120, 180 + i * 92, 90, 40, f'0{i+1}', 30 if cur else 22,
             BLUE if cur else GRAY, SANS, True)
    char(slide, 885, 668, 525)

MORPH = '''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med" advTm="{adv}"><p159:morph type="byObject"/></p:transition>
</mc:Choice>
<mc:Fallback>
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med" advTm="{adv}"><p:fade/></p:transition>
</mc:Fallback></mc:AlternateContent>'''

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]
DURATIONS = [1000, 2000, 2000, 3000, 2000, 4000, 2000, 3000, 2000, 4000, 1000]

def new_slide(idx):
    slide = prs.slides.add_slide(blank)
    bg = slide.shapes.add_picture(str(BASE / 'assets' / 'bg_studio_v3.png'), 0, 0, prs.slide_width, prs.slide_height)
    bg.name = '!!bg'
    if idx > 0:
        trans = etree.fromstring(MORPH.format(adv=DURATIONS[idx]))
        sld = slide._element; pos = 1
        for i, ch in enumerate(sld):
            if ch.tag.endswith('}clrMapOvr'): pos = i + 1
        sld.insert(pos, trans)
    else:
        trans = etree.fromstring(MORPH.format(adv=DURATIONS[0]))
        sld = slide._element; pos = 1
        for i, ch in enumerate(sld):
            if ch.tag.endswith('}clrMapOvr'): pos = i + 1
        sld.insert(pos, trans)
    return slide

# 1 封面
s = new_slide(0); char(s, 640, 782, 606)
card(s, 'cover_card', 192, 442, 896, 224)
text(s, 'cover_year', 440, 468, 400, 44, '2026', 30, BLUE, SANS, True, 'center', 14)
text(s, 'cover_title', 340, 506, 600, 100, '年|度|总|结', 74, INK, SERIF, True, 'center', 10)
text(s, 'cover_en', 440, 606, 400, 30, 'ANNUAL SUMMARY', 19, GRAY, SANS, False, 'center', 8)
text(s, 'cover_by', 440, 636, 400, 30, '汇报人：秋（示例数据）', 20, GRAY, SANS, False, 'center', 3)
ui(s)

# 2 目录
s = new_slide(1)
text(s, 'toc_title', 62, 150, 300, 90, '目录', 62, INK, SERIF, True, 'left', 10)
text(s, 'toc_en', 66, 238, 300, 34, 'CONTENTS', 21, BLUE, SANS, True, 'left', 9)
char(s, 332, 638, 395)
card(s, 'toc_card', 500, 150, 716, 400)
for i, (n, t1, t2) in enumerate([('01', '项目复盘', '128 个项目 · 达成 126%'), ('02', '增长数据', '粉丝 1.2万 → 8.6万'),
                                  ('03', '内容成果', '总播放 1200万'), ('04', '明年计划', '粉丝冲 20万')]):
    cx, cy = 536 + (i % 2) * 358, 184 + (i // 2) * 200
    icon(s, f'toc_num{i}', cx + 31, cy + 31, 31, n)
    text(s, f'toc_t{i}', cx + 82, cy, 260, 48, t1, 33, INK, SERIF, True, 'left', 4)
    text(s, f'toc_d{i}', cx + 82, cy + 50, 260, 30, t2, 18, GRAY)
card(s, 'toc_bar', 330, 556, 620, 72)
icon(s, 'toc_up', 906, 592, 26, '↑')
ui(s)

# 3 章节01
s = new_slide(2); chapter(s, '01', '项目复盘', '128 个项目，目标达成 126%'); ui(s)

# 4 内容01 三横条
s = new_slide(3)
text(s, 'c1_head', 150, 84, 500, 72, '交|付|节|奏', 48, INK, SERIF, True, 'center', 8)
for i, (g, t1, t2) in enumerate([('✓', '项目交付', '128 个全部上线'), ('♥', '客户复购率', '78% 的客户回来啦'), ('★', '单条爆款', '播放 320万')]):
    card(s, f'c1_card{i}', 110, 196 + i * 140, 560, 112)
    icon(s, f'c1_icon{i}', 162, 252 + i * 140, 30, g)
    text(s, f'c1_t{i}', 214, 218 + i * 140, 400, 44, t1, 30, INK, SERIF, True, 'left', 4)
    text(s, f'c1_d{i}', 214, 262 + i * 140, 400, 32, t2, 20, GRAY)
char(s, 935, 768, 650); ui(s)

# 5 章节02
s = new_slide(4); chapter(s, '02', '增长数据', '粉丝从 1.2万 涨到 8.6万'); ui(s)

# 6 内容02 弧线五卡
s = new_slide(5)
text(s, 'c2_head', 560, 70, 500, 72, '增|长|曲|线', 48, INK, SERIF, True, 'center', 8)
char(s, 305, 748, 630)
for i, ((big, lab, g, blue), (px, py)) in enumerate(zip(
        [('1.2万', '年初粉丝', '●', False), ('3.4万', '年中粉丝', '↗', False), ('8.6万', '年末粉丝', '★', True),
         ('1200万', '总播放量', '▶', False), ('+617%', '全年增长', '↑', False)],
        [(548, 452), (700, 330), (856, 262), (1012, 330), (1096, 452)])):
    w = 196 if blue else 158
    card(s, f'c2_card{i}', px - w // 2, py - w // 2, w, w, blue=blue)
    icon(s, f'c2_icon{i}', px, py - w // 2 + 46, 24, g)
    text(s, f'c2_big{i}', px - w // 2, py - w // 2 + 84, w, 48, big, 34 if blue else 28,
         WHITE if blue else INK, SANS, True, 'center')
    text(s, f'c2_lab{i}', px - w // 2, py + w // 2 - 40, w, 30, lab, 18,
         WHITE if blue else GRAY, SANS, False, 'center', 3)
ui(s)

# 7 章节03
s = new_slide(6); chapter(s, '03', '内容成果', '总播放 1200万，爆款 320万'); ui(s)

# 8 内容03 文字卡+条形图
s = new_slide(7); char(s, 305, 748, 630)
card(s, 'c3_card', 640, 104, 560, 186)
text(s, 'c3_head', 676, 132, 480, 60, '内|容|成|果', 42, INK, SERIF, True, 'left', 8)
text(s, 'c3_desc', 676, 200, 500, 70, '双平台同步更新，教程与成片一起跑，\n爆款单条 320万播放。', 21, GRAY)
card(s, 'c3_chart', 640, 330, 560, 262)
for i, (lab, v) in enumerate([('教程类', 80), ('成片类', 45), ('直播切片', 35), ('图文类', 30)]):
    yy = 364 + i * 56
    text(s, f'c3_lab{i}', 672, yy, 120, 30, lab, 20, INK, SANS, True)
    bg_bar = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(790), Y(yy + 2), X(314), Y(22))
    bg_bar.name = f'!!c3_bgbar{i}'; bg_bar.adjustments[0] = 0.5
    bg_bar.fill.solid(); bg_bar.fill.fore_color.rgb = RGBColor(0xDC, 0xEA, 0xFC)
    bg_bar.line.fill.background(); bg_bar.shadow.inherit = False
    bar = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(790), Y(yy + 2), X(314 * v / 100), Y(22))
    bar.name = f'!!c3_bar{i}'; bar.adjustments[0] = 0.5
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background(); bar.shadow.inherit = False
    text(s, f'c3_val{i}', 1112, yy - 2, 70, 30, f'{v}%', 22, BLUE, SANS, True, 'right')
ui(s)

# 9 章节04
s = new_slide(8); chapter(s, '04', '明年计划', '团队 3 人到 8 人，明年冲 20万粉'); ui(s)

# 10 内容04 四栏
s = new_slide(9)
text(s, 'c4_head', 320, 66, 640, 72, '明|年|四|件|事', 50, INK, SERIF, True, 'center', 8)
text(s, 'c4_en', 320, 140, 640, 28, 'NEXT YEAR PLAN', 17, GRAY, SANS, False, 'center', 8)
for i, (g, t1, t2) in enumerate([('◎', '冲刺目标', '粉丝 20万\n播放翻一倍'), ('●', '团队扩张', '3 人 → 8 人\n明年到 12 人'),
                                  ('≡', '产品沉淀', '模板与流程\n标准化交付'), ('♥', '陪伴用户', '每周更新\n认真回复')]):
    x = 86 + i * 292
    card(s, f'c4_card{i}', x, 224, 272, 308)
    icon(s, f'c4_icon{i}', x + 136, 286, 34, g)
    text(s, f'c4_t{i}', x, 342, 272, 46, t1, 30, INK, SERIF, True, 'center', 4)
    text(s, f'c4_d{i}', x, 400, 272, 80, t2, 20, GRAY, SANS, False, 'center', 2)
char(s, 648, 718, 448); ui(s)

# 11 结尾
s = new_slide(10)
text(s, 'end_title', 110, 240, 620, 110, '感谢您的观赏', 72, INK, SERIF, True, 'left', 12)
text(s, 'end_en', 114, 356, 620, 34, 'THANK YOU FOR WATCHING', 20, BLUE, SANS, True, 'left', 7)
text(s, 'end_sub', 114, 400, 620, 34, '秋的 2026 · 示例数据 · 明年见', 21, GRAY, SANS, False, 'left', 3)
char(s, 925, 668, 505); ui(s)

out = OUT / '秋_2026年度总结.pptx'
prs.save(str(out))
print('saved', out, out.stat().st_size, 'slides', len(prs.slides._sldIdLst))

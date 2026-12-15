import sys
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'workspace/naiwa-ppt'
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path.home()/'workspace/.pylibs')); sys.path.insert(0,str(BASE/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parent)); from bootstrap_assets import ensure_assets; ensure_assets()
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
from slides_def import SLIDES

EMU_IN=914400; SX=13.333/1280; SY=7.5/720
def X(v): return Inches(v*SX)
def Y(v): return Inches(v*SY)
def hexcol(h): return RGBColor.from_string(h.lstrip('#'))

def set_alpha(shape, alpha_pct):
    # alpha_pct: opacity 0-100
    sp=shape.fill._xPr.find(qn('a:solidFill'))
    if sp is None: return
    srgb=sp.find(qn('a:srgbClr'))
    a=etree.SubElement(srgb, qn('a:alpha')); a.set('val', str(int(alpha_pct*1000)))

def add_text(slide, el):
    tb=slide.shapes.add_textbox(X(el['x']),Y(el['y']),X(el['w']),Y(el['h']))
    tb.name='!!'+el['id']
    tf=tb.text_frame; tf.word_wrap=True
    lines=el['text'].split('\n')
    for i,line in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=line
        p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[el.get('align','left')]
        for r in p.runs:
            r.font.size=Pt(el['size']*0.75); r.font.bold=el.get('bold',False)
            r.font.color.rgb=hexcol(el['color']); r.font.name='ZCOOL KuaiLe' if el.get('bold') else 'Microsoft YaHei'
    if el.get('rot'): tb.rotation=el['rot']
    return tb

def add_card(slide, el):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(el['x']),Y(el['y']),X(el['w']),Y(el['h']))
    sh.name='!!'+el['id']; sh.adjustments[0]=0.08
    sh.fill.solid(); sh.fill.fore_color.rgb=RGBColor(255,255,255); set_alpha(sh,42)
    sh.line.color.rgb=RGBColor(255,255,255); sh.line.width=Pt(1.5)
    sh.shadow.inherit=True
    tf=sh.text_frame; tf.word_wrap=True; tf.vertical_anchor=MSO_ANCHOR.TOP
    tf.margin_left=Inches(0.18); tf.margin_right=Inches(0.12); tf.margin_top=Inches(0.12)
    p=tf.paragraphs[0]; p.text=el['text']
    for r in p.runs: r.font.size=Pt(19); r.font.bold=True; r.font.color.rgb=hexcol('#274b73'); r.font.name='ZCOOL KuaiLe'
    p2=tf.add_paragraph(); p2.text=el.get('body','')
    for r in p2.runs: r.font.size=Pt(13); r.font.color.rgb=hexcol('#7a93ad'); r.font.name='Microsoft YaHei'
    return sh

def add_icon(slide, el):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(el['x']),Y(el['y']),X(el['w']),Y(el['h']))
    sh.name='!!'+el['id']; sh.adjustments[0]=0.28
    sh.fill.solid(); sh.fill.fore_color.rgb=RGBColor(0xDCE,0xEC//16,0xFF) if False else RGBColor(0xDC,0xEC,0xFF); set_alpha(sh,38)
    sh.line.color.rgb=RGBColor(255,255,255); sh.line.width=Pt(1.25)
    sh.shadow.inherit=True
    tf=sh.text_frame; tf.word_wrap=False
    p=tf.paragraphs[0]; p.text=el['text']; p.alignment=PP_ALIGN.CENTER
    for r in p.runs: r.font.size=Pt(el['w']*0.34); r.font.color.rgb=hexcol('#4a7fc1'); r.font.name='Microsoft YaHei'
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    return sh

def add_bar(slide, el):
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(el['x']),Y(el['y']),X(el['w']),Y(el['h']))
    sh.name='!!'+el['id']; sh.adjustments[0]=0.12
    sh.fill.solid(); sh.fill.fore_color.rgb=RGBColor(0x5B,0x9B,0xE6); set_alpha(sh,88)
    sh.line.fill.background(); sh.shadow.inherit=False
    add_text(slide, dict(id=el['id']+'lab',x=el['x']-15,y=el['y']+el['h']+8,w=el['w']+30,h=32,text=el['text'],size=18,color='#5b7fa6',align='center'))
    return sh

MORPH='''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow" advTm="1700"><p159:morph type="byObject"/></p:transition>
</mc:Choice>
<mc:Fallback>
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow" advTm="1700"><p:fade thruBlk="1"/></p:transition>
</mc:Fallback></mc:AlternateContent>'''

prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]
for idx,elements in enumerate(SLIDES):
    slide=prs.slides.add_slide(blank)
    bg=slide.shapes.add_picture(str(BASE/'assets/bg_studio.png'),0,0,prs.slide_width,prs.slide_height)
    bg.name='!!bg'
    for el in elements:
        if el['type']=='char':
            pic=slide.shapes.add_picture(str(BASE/'assets/qiu_dance.gif'),X(el['x']-(el['h']-el['w'])/2),Y(el['y']),X(el['h']),Y(el['h']))
            pic.name='!!qiu'
            if el.get('rot'): pic.rotation=el['rot']
        elif el['type']=='text': add_text(slide,el)
        elif el['type']=='card': add_card(slide,el)
        elif el['type']=='icon': add_icon(slide,el)
        elif el['type']=='bar': add_bar(slide,el)
    if idx>0:
        trans=etree.fromstring(MORPH)
        sld=slide._element
        # insert after cSld (and clrMapOvr if present)
        pos=1
        for i,child in enumerate(sld):
            if child.tag.endswith('}clrMapOvr'): pos=i+1
        sld.insert(pos,trans)
prs.save(str(OUT/'秋_丝滑PPT模板.pptx'))
print('saved', len(prs.slides.__iter__.__self__._sldIdLst))

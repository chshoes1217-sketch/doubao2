import sys, math, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'workspace/naiwa-ppt'
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(BASE/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parent)); from bootstrap_assets import ensure_assets; ensure_assets()
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from slides_def import SLIDES
W,H=1280,720; FPS=30; HOLD=0.65; TRANS=1.45
bg=Image.open(BASE/'assets/bg_studio.png').convert('RGB').resize((W,H))
_gif=Image.open(BASE/'assets/qiu_dance.gif')
dance_frames=[]
for _i in range(_gif.n_frames):
    _gif.seek(_i); dance_frames.append(_gif.convert('RGBA').copy())
CUR=[0.0]
FONT=str(BASE/'assets/fonts/NotoSansSC.ttf')
if not __import__('os').path.exists(FONT): FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONTB=str(BASE/'assets/ZCOOLKuaiLe-Regular.ttf')  # 站酷快乐体 for headings
import os
if not os.path.exists(FONTB): FONTB=FONT
def font(size,bold=False):
    return ImageFont.truetype(FONTB if bold else FONT,int(size))
def hexcol(h,a=255):
    h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(a,)
def ease(t): return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t


def draw_glass(img,x,y,w,h,radius,a,tint=(255,255,255),tint_alpha=95):
    x,y,w,h=int(x),int(y),int(w),int(h)
    if w<=4 or h<=4: return
    # soft shadow
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle((x+3,y+8,x+w+3,y+h+8),radius=radius,fill=(90,120,180,int(a*0.28)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    # backdrop blur (frosted glass)
    box=(max(0,x),max(0,y),min(W,x+w),min(H,y+h))
    crop=img.crop(box).filter(ImageFilter.GaussianBlur(14))
    mask=Image.new('L',(box[2]-box[0],box[3]-box[1]),0); md=ImageDraw.Draw(mask)
    md.rounded_rectangle((0,0,box[2]-box[0],box[3]-box[1]),radius=radius,fill=int(a))
    img.paste(crop,box,mask)
    # tint + border + top highlight
    layer=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.rounded_rectangle((x,y,x+w,y+h),radius=radius,fill=tint+(int(a*tint_alpha/255),),outline=(255,255,255,int(a*0.95)),width=2)
    d.line((x+radius,y+2,x+w-radius,y+2),fill=(255,255,255,int(a*0.9)),width=2)
    shine=Image.new('RGBA',(W,H),(0,0,0,0)); shd=ImageDraw.Draw(shine)
    shd.polygon([(x+w*0.08,y+h),(x+w*0.42,y),(x+w*0.62,y),(x+w*0.28,y+h)],fill=(255,255,255,int(a*0.20)))
    smask=Image.new('L',(W,H),0); ImageDraw.Draw(smask).rounded_rectangle((x,y,x+w,y+h),radius=radius,fill=255)
    shine.putalpha(Image.composite(shine.getchannel('A'),Image.new('L',(W,H),0),smask))
    layer.alpha_composite(shine)
    img.alpha_composite(layer)

def draw_el(img,el):
    a=int(255*el.get('alpha',1))
    if a<=0: return
    x,y,w,h=el['x'],el['y'],el['w'],el['h']
    layer=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    if el['type']=='char':
        c=dance_frames[int(CUR[0])%len(dance_frames)].resize((max(2,int(h)),max(2,int(h))),Image.LANCZOS)
        if el.get('rot'): c=c.rotate(-el['rot'],expand=True,resample=Image.BICUBIC)
        if a<255: c.putalpha(c.getchannel('A').point(lambda v:v*a//255))
        cx=int(x-(c.width-w)/2)
        # contact shadow + floor reflection
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
        sd.ellipse((cx+c.width*0.18,y+h*0.94,cx+c.width*0.82,y+h*1.02),fill=(70,90,140,int(a*0.30)))
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        refl=c.transpose(Image.FLIP_TOP_BOTTOM).resize((c.width,max(2,int(c.height*0.32))))
        refl.putalpha(refl.getchannel('A').point(lambda v:int(v*0.16)))
        layer.alpha_composite(refl.filter(ImageFilter.GaussianBlur(2)),(cx,int(y+h*0.98)))
        layer.alpha_composite(c,(cx,int(y)))
    elif el['type']=='icon':
        draw_glass(img,x,y,w,h,int(w*0.28),a,tint=(215,235,255),tint_alpha=80)
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(w*0.42))
        d.text((x+w/2,y+h/2),el['text'],font=f,fill=(74,127,193,a),anchor='mm')
    elif el['type']=='card':
        draw_glass(img,x,y,w,h,20,a,tint=(255,255,255),tint_alpha=72)
        d.text((x+22,y+18),el['text'],font=font(25,True),fill=(39,75,115,a))
        d.text((x+22,y+58),el.get('body',''),font=font(17),fill=(122,147,173,a))
    elif el['type']=='bar':
        d.rounded_rectangle((x,y,x+w,y+h),radius=14,fill=(91,155,230,int(a*0.9)))
        d.text((x+w/2,y+h+10),el['text'],font=font(18),fill=(91,127,166,a),anchor='ma')
    elif el['type']=='text':
        f=font(el['size'],el.get('bold',False))
        anchor={'left':'la','center':'ma','right':'ra'}[el.get('align','left')]
        tx=x if el.get('align')=='left' else x+w/2 if el.get('align')=='center' else x+w
        d.multiline_text((tx,y),el['text'],font=f,fill=hexcol(el['color'],a),anchor=anchor,spacing=8)
    img.alpha_composite(layer)

def frame(state):
    CUR[0]+=8/30  # gif is 8fps, demo 30fps
    img=bg.convert('RGBA')
    for el in state: draw_el(img,el)
    return img.convert('RGB')

def interp(s1,s2,t):
    m1={e['id']:e for e in s1}; m2={e['id']:e for e in s2}; out=[]
    for id_,e2 in m2.items():
        if id_ in m1:
            e1=m1[id_]; e=dict(e2)
            for k in ('x','y','w','h','rot','alpha'):
                e[k]=lerp(e1.get(k,0),e2.get(k,0),t)
            if e2['type']=='text' and e1.get('text')!=e2.get('text'):
                # crossfade differing text: draw old fading in first half handled by caller via extra
                e['alpha']=e2.get('alpha',1)*min(1,t*2)
                old=dict(e1); old['alpha']=e1.get('alpha',1)*max(0,1-t*2)
                for k in ('x','y','w','h','rot'): old[k]=e[k]
                out.append(old)
            if e2['type']=='char': e['y']-=math.sin(t*math.pi)*26  # little hop
            out.append(e)
        else:
            e=dict(e2); e['alpha']=e2.get('alpha',1)*t; e['y']+= (1-t)*36; out.append(e)
    for id_,e1 in m1.items():
        if id_ not in m2:
            e=dict(e1); e['alpha']=e1.get('alpha',1)*(1-t); e['y']-=t*30; out.append(e)
    # keep character above cards/icons but below chapter number text
    order={'icon':0,'card':1,'bar':1,'char':2,'text':3}
    out.sort(key=lambda e:order.get(e['type'],1))
    return out

frames=[]
for i,slide in enumerate(SLIDES):
    for _ in range(int(HOLD*FPS)): frames.append(frame(slide))
    if i<len(SLIDES)-1:
        n=int(TRANS*FPS)
        for j in range(n):
            t=ease((j+1)/(n+1))
            frames.append(frame(interp(slide,SLIDES[i+1],t)))
print('frames',len(frames),'sec',len(frames)/FPS)
# synth upbeat BGM
import numpy as np, wave
sr=44100; dur=len(frames)/FPS; t=np.arange(int(sr*dur))/sr
audio=np.zeros_like(t)
bpm=126; beat=60/bpm
notes=[523.25,587.33,659.25,783.99,659.25,587.33,523.25,440.0]
for i,f in enumerate(notes*8):
    start=i*beat/2
    if start>=dur: break
    seg=(t>=start)&(t<start+beat/2)
    env=np.exp(-(t[seg]-start)*7)
    audio[seg]+=0.16*np.sin(2*np.pi*f*t[seg])*env+0.05*np.sin(4*np.pi*f*t[seg])*env
for i in range(int(dur/beat)+1):
    start=i*beat; seg=(t>=start)&(t<start+0.16)
    audio[seg]+=0.28*np.sin(2*np.pi*58*t[seg])*np.exp(-(t[seg]-start)*22)
audio=np.clip(audio,-0.9,0.9)
with wave.open(str(OUT/'bgm.wav'),'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes((audio*32767).astype(np.int16).tobytes())
# pipe frames to ffmpeg
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-i',str(OUT/'bgm.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-shortest',
 str(OUT/'秋_丝滑PPT演示动画.mp4')],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for fr in frames: proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
print('mp4 done',proc.returncode)

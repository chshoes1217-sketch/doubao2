from PIL import Image, ImageDraw, ImageFilter
W,H=1920,1080
img=Image.new('RGB',(W,H),(248,250,253))
px=img.load()
for y in range(H):
    t=y/H
    c=(int(252-28*t),int(253-24*t),int(255-12*t)) if t<0.72 else (int(232-10*(t-0.72)/0.28),int(238-8*(t-0.72)/0.28),250)
    for x in range(W): px[x,y]=c
d=ImageDraw.Draw(img,'RGBA')
# soft colour blobs
for (x,y,r,col) in [(300,200,420,(170,200,255,70)),(1650,180,460,(205,180,255,65)),(960,120,520,(190,225,255,55)),(500,900,500,(255,220,190,45))]:
    d.ellipse((x-r,y-r,x+r,y+r),fill=col)
img=img.filter(ImageFilter.GaussianBlur(60))
d=ImageDraw.Draw(img,'RGBA')
# studio horizon + reflective floor
d.line((0,778,W,778),fill=(190,205,225,160),width=3)
for i in range(9):
    y=800+i*34; d.line((0,y,W,y),fill=(200,214,232,70),width=2)
for i in range(-8,9):
    d.line((960+i*70,778,960+i*260,1080),fill=(200,214,232,55),width=2)
# dotted sparkles
import random
rng=random.Random(3)
for _ in range(90):
    x,y=rng.uniform(0,W),rng.uniform(0,760); r=rng.uniform(2,5)
    d.ellipse((x-r,y-r,x+r,y+r),fill=(150,180,230,90))
img.save('workspace/naiwa-ppt/assets/bg_studio.png')
print('bg ok')

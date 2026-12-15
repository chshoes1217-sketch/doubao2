# Slide states on a 1280x720 canvas. Same id across slides = Morph / demo interpolation.
def icon(i,x,y,s,sym): return dict(id=f'icon{i}',type='icon',x=x,y=y,w=s,h=s,rot=0,alpha=1,text=sym)
def card(i,x,y,w,h,title,body='单击此处输入正文'): return dict(id=f'card{i}',type='card',x=x,y=y,w=w,h=h,rot=0,alpha=1,text=title,body=body)
def txt(i,x,y,w,h,text,size,color='#274b73',bold=False,align='left'): return dict(id=i,type='text',x=x,y=y,w=w,h=h,rot=0,alpha=1,text=text,size=size,color=color,bold=bold,align=align)
def char(x,y,h,rot=0): return dict(id='qiu',type='char',x=x,y=y,w=h*0.848,h=h,rot=rot,alpha=1)

SLIDES=[
 # 1 opening: tiny character in white space
 [icon(1,180,120,64,'★'),icon(2,1010,110,72,'♥'),icon(3,260,500,58,'●'),icon(4,980,480,66,'♪'),icon(5,560,80,52,'▲'),icon(6,700,560,56,'◆'),
  char(580,300,130),
  txt('subtitle',390,470,500,50,'秋 · 你为何如此丝滑？',30,'#5b7fa6',True,'center')],
 # 2 title
 [icon(1,90,80,84,'★'),icon(2,1120,70,92,'♥'),icon(3,120,540,76,'●'),icon(4,1110,520,84,'♪'),icon(5,520,60,66,'▲'),icon(6,620,600,70,'◆'),
  char(790,80,580),
  txt('kicker',100,148,520,36,'UNIVERSITY TEMPLATE',20,'#7aa7d9',True),
  txt('title',95,180,640,110,'通用演示模板',64,'#1d3f66',True),
  txt('subtitle',100,300,560,50,'青春不设限 · 梦想正启航',30,'#5b7fa6',True,'left'),
  txt('reporter',100,430,420,44,'汇报人：秋',24,'#7a93ad')],
 # 3 contents
 [icon(1,1150,90,70,'★'),icon(2,560,600,64,'♥'),icon(3,90,60,60,'●'),icon(4,1180,560,72,'♪'),icon(5,500,70,54,'▲'),icon(6,620,120,58,'◆'),
  char(30,55,630),
  txt('title',640,70,520,80,'目录 CONTENTS',44,'#1d3f66',True),
  card(1,650,175,520,82,'01  此处添加标题'),card(2,650,275,520,82,'02  此处添加标题'),
  card(3,650,375,520,82,'03  此处添加标题'),card(4,650,475,520,82,'04  此处添加标题')],
 # 4 chapter 01
 [icon(1,120,90,76,'★'),icon(2,1120,80,80,'♥'),icon(3,180,560,66,'●'),icon(4,1080,540,74,'♪'),icon(5,560,70,58,'▲'),icon(6,640,590,62,'◆'),
  char(760,60,620),
  txt('title',110,210,560,90,'添加标题',54,'#1d3f66',True),
  txt('subtitle',115,315,520,90,'单击此处输入你的正文内容，\n介绍这一章节要讲什么。',24,'#5b7fa6'),
  txt('chapnum',875,445,220,120,'01',92,'#ffffff',True,'center')],
 # 5 chapter 02
 [icon(1,140,110,76,'★'),icon(2,1100,100,80,'♥'),icon(3,160,540,66,'●'),icon(4,1060,520,74,'♪'),icon(5,540,90,58,'▲'),icon(6,620,570,62,'◆'),
  char(745,55,625,-4),
  txt('title',110,210,560,90,'添加标题',54,'#1d3f66',True),
  txt('subtitle',115,315,520,90,'单击此处输入你的正文内容，\n介绍这一章节要讲什么。',24,'#5b7fa6'),
  txt('chapnum',860,440,220,120,'02',92,'#ffffff',True,'center')],
 # 6 2x2 cards
 [icon(1,90,70,64,'★'),icon(2,1140,60,72,'♥'),icon(3,420,600,58,'●'),icon(4,1150,580,66,'♪'),icon(5,760,50,52,'▲'),icon(6,90,600,56,'◆'),
  char(45,140,540),
  txt('title',520,55,640,70,'此处添加标题',42,'#1d3f66',True,'center'),
  card(1,540,150,300,190,'01 添加小标题'),card(2,870,150,300,190,'02 添加小标题'),
  card(3,540,370,300,190,'03 添加小标题'),card(4,870,370,300,190,'04 添加小标题')],
 # 7 chart
 [icon(1,1080,80,70,'★'),icon(2,120,80,76,'♥'),icon(3,150,580,62,'●'),icon(4,1140,540,72,'♪'),icon(5,600,60,54,'▲'),icon(6,700,610,58,'◆'),
  char(35,95,580),
  txt('title',560,70,620,70,'此处添加标题',42,'#1d3f66',True),
  dict(id='bar1',type='bar',x=620,y=430,w=90,h=150,rot=0,alpha=1,text='类别1'),
  dict(id='bar2',type='bar',x=760,y=350,w=90,h=230,rot=0,alpha=1,text='类别2'),
  dict(id='bar3',type='bar',x=900,y=270,w=90,h=310,rot=0,alpha=1,text='类别3'),
  dict(id='bar4',type='bar',x=1040,y=190,w=90,h=390,rot=0,alpha=1,text='类别4')],
 # 8 four columns
 [icon(1,80,60,62,'★'),icon(2,600,55,68,'♥'),icon(3,120,600,56,'●'),icon(4,1180,70,70,'♪'),icon(5,420,610,52,'▲'),icon(6,760,600,58,'◆'),
  char(900,110,560,3),
  txt('title',90,55,700,70,'此处添加标题',42,'#1d3f66',True),
  card(1,80,170,185,380,'添加小标题'),card(2,290,170,185,380,'添加小标题'),
  card(3,500,170,185,380,'添加小标题'),card(4,710,170,185,380,'添加小标题')],
 # 9 ending zoom out
 [icon(1,150,100,58,'★'),icon(2,1050,90,64,'♥'),icon(3,220,520,52,'●'),icon(4,1010,500,60,'♪'),icon(5,580,70,46,'▲'),icon(6,680,570,50,'◆'),
  char(585,285,120),
  txt('title',340,450,600,70,'谢谢观看',44,'#1d3f66',True,'center'),
  txt('subtitle',390,530,500,46,'青春不设限 · 梦想正启航',24,'#5b7fa6',False,'center')],
]

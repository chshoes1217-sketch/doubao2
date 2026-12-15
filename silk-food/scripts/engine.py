#!/usr/bin/env python3
"""silk-ppt 变体参数化生成器：主题配色+题材内容 -> PPTX(11页Morph)+封面预览PNG(+可选MP4)。
用法: python3 build_variants.py [变体key ...] [--mp4 key,key,key]  不带参数=全部变体,MP4默认3个代表。
"""
import sys, json, math, subprocess
from pathlib import Path
sys.path.insert(0, str(Path.home() / 'workspace/.pylibs'))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

SKILL = Path.home() / 'workspace/custom-skills/silk-ppt'
OUTROOT = Path.home() / 'workspace/naiwa-ppt/变体'
GIF = SKILL / 'assets/qiu_dance.gif'
SERIF_F = str(SKILL / 'assets/fonts/NotoSerifSC.ttf')
SANS_F = str(SKILL / 'assets/fonts/NotoSansSC.ttf')

# key: (目录名, skill短名, 主色, 辅色, 深色?, 封面小字, 封面标题, 英文, 汇报人, 目录4项, 章节4, 三横条, 五数据, 条形图(标题,描述,4条), 四栏, 结尾副题, 适用场景)
V = {
'birthday': ('02_粉紫少女心_生日派对','silk-birthday',(255,105,180),(167,139,250),False,'HAPPY','生|日|派|对','BIRTHDAY PARTY','寿星：小秋（示例）',
 [('派对流程','签到→游戏→切蛋糕'),('甜品菜单','草莓蛋糕 · 气泡水'),('惊喜环节','气球雨 + 合唱'),('合影打卡','拍立得墙')],
 [('派对流程','18:00 签到入场'),('甜品菜单','三层草莓蛋糕登场'),('惊喜环节','气球雨准时落下'),('合影打卡','拍立得墙留纪念')],
 [('✓','签到入场','18:00 准时开场'),('♥','好友到齐','32 位朋友（示例）'),('★','蛋糕登场','三层草莓蛋糕')],
 [('18:00','签到时间'),('32人','到场好友'),('3层','草莓蛋糕'),('99张','拍立得'),('+100%','快乐值')],
 ('甜|品|人|气','草莓蛋糕最受欢迎，\n气泡水紧随其后。',[('草莓蛋糕',92),('气泡水',74),('马卡龙',58),('布丁杯',45)]),
 [('◎','许愿时刻','闭眼许愿\n吹蜡烛'),('●','游戏时间','你画我猜\n笑到肚子疼'),('≡','礼物交换','盲盒互换\n惊喜拉满'),('♥','合影留念','拍立得墙\n人手一张')],
 '小秋的生日 · 示例 · 明年见','生日宴/派对邀请/闺蜜聚会'),
'launch': ('03_深空黑金_产品发布会','silk-launch',(212,175,55),(245,220,150),True,'2026','新|品|发|布','PRODUCT LAUNCH','发布人：秋（示例数据）',
 [('产品亮点','旗舰芯片 · 全天续航'),('性能数据','跑分提升 42%'),('价格公布','首发价 4999 起'),('上市计划','下月正式开售')],
 [('产品亮点','旗舰芯片正式登场'),('性能数据','跑分提升 42%'),('价格公布','首发价 4999 起'),('上市计划','下月正式开售')],
 [('✓','旗舰芯片','性能提升 42%'),('♥','全天续航','重度使用一整天'),('★','影像旗舰','夜景清晰锐利')],
 [('42%','性能提升'),('24h','续航时间'),('4999','首发价格'),('120Hz','高刷屏幕'),('+38%','影像提升')],
 ('性|能|对|比','与上一代全面对比，\n每一项都在进步。',[('性能',95),('续航',88),('影像',82),('充电',76)]),
 [('◎','首发权益','以旧换新\n补贴加码'),('●','渠道布局','线上线下\n同步开售'),('≡','配件生态','保护壳耳机\n一应俱全'),('♥','用户社区','首批用户\n专属活动')],
 '新品发布 · 示例数据 · 下月见','产品发布/新品路演/品牌发布会'),
'eco': ('04_清新绿_环保公益','silk-eco',(34,197,94),(132,204,22),False,'GREEN','环|保|公|益','GREEN EARTH','发起人：秋（示例数据）',
 [('植树行动','种下 1000 棵树'),('减塑计划','少用 5 万个塑料袋'),('河流守护','清理 12 公里河岸'),('未来目标','明年翻一倍')],
 [('植树行动','1000 棵树苗扎根'),('减塑计划','少用 5 万个塑料袋'),('河流守护','12 公里河岸变干净'),('未来目标','明年目标翻一倍')],
 [('✓','植树成活','成活率 94%'),('♥','志愿者','860 人参与'),('★','碳减排','约 320 吨')],
 [('1000','种下树木'),('860人','志愿者'),('94%','成活率'),('320吨','碳减排'),('+120%','参与增长')],
 ('行|动|成|果','每一项行动都有回响，\n绿色正在扩散。',[('植树',90),('减塑',72),('净河',64),('宣讲',52)]),
 [('◎','再种一片','明年 2000 棵'),('●','社区联动','20 个社区\n一起行动'),('≡','环保课堂','走进校园\n从小做起'),('♥','邀你同行','扫码加入\n志愿者')],
 '环保公益 · 示例数据 · 一起行动','公益汇报/环保宣讲/志愿者招募'),
'food': ('05_橙黄活力_美食探店','silk-food',(249,115,22),(245,197,66),False,'YUMMY','美|食|探|店','FOOD TOUR','探店员：秋（示例）',
 [('必吃榜单','招牌菜 TOP3'),('人均消费','80 元吃到撑'),('排队攻略','错峰不用等'),('下次计划','夜市专场')],
 [('必吃榜单','招牌菜 TOP3 出炉'),('人均消费','80 元吃到撑'),('排队攻略','错峰到店不用等'),('下次计划','夜市专场走起')],
 [('✓','招牌必点','炭火烤肉'),('♥','性价比','人均 80 元'),('★','回头客','排队也要吃')],
 [('9.6分','综合评分'),('80元','人均消费'),('TOP3','招牌榜单'),('40分','高峰排队'),('+200%','收藏增长')],
 ('口|味|评|分','炭火香气最出圈，\n甜品也不输。',[('烤肉',96),('甜品',85),('小吃',78),('饮品',66)]),
 [('◎','夜市专场','下周五晚\n不见不散'),('●','隐藏菜单','报暗号\n送小菜'),('≡','探店地图','收藏这份\n不迷路'),('♥','粉丝福利','抽免单\n名额 3 个')],
 '美食探店 · 示例 · 下次夜市见','探店分享/美食推荐/餐厅种草'),
'festival': ('06_红金国潮_节日庆典','silk-festival',(220,38,38),(217,164,65),False,'FESTIVAL','节|日|庆|典','FESTIVAL DAY','主办：秋（示例数据）',
 [('庆典开场','舞狮点睛'),('民俗市集','60 个摊位'),('非遗展演','皮影 + 糖画'),('烟花收官','压轴大秀')],
 [('庆典开场','舞狮点睛闹新春'),('民俗市集','60 个摊位开张'),('非遗展演','皮影糖画轮番上'),('烟花收官','压轴烟花大秀')],
 [('✓','舞狮开场','锣鼓喧天'),('♥','市集人气','单日 3 万人'),('★','非遗展演','老手艺新活力')],
 [('3万人','单日客流'),('60个','市集摊位'),('12场','非遗展演'),('20分','烟花时长'),('+85%','人气增长')],
 ('人|气|项|目','舞狮和市集最热闹，\n年味拉满。',[('舞狮',94),('市集',88),('糖画',71),('皮影',59)]),
 [('◎','明年再办','规模翻倍\n提前预约'),('●','非遗进校园','让孩子\n爱上传统'),('≡','文创周边','限定款\n限量发售'),('♥','感谢有你','每一位\n到场朋友')],
 '节日庆典 · 示例数据 · 明年见','节日活动/国潮市集/庆典汇报'),
'business': ('07_极简黑白_商务汇报','silk-business',(17,24,39),(107,114,128),False,'2026','商|务|汇|报','BUSINESS REPORT','汇报人：秋（示例数据）',
 [('经营概览','营收增长 28%'),('成本控制','费用率降 4 个点'),('客户结构','大客户占比提升'),('下季目标','再增 15%')],
 [('经营概览','营收同比增长 28%'),('成本控制','费用率下降 4 个点'),('客户结构','大客户占比提升'),('下季目标','营收再增 15%')],
 [('✓','营收增长','同比 +28%'),('♥','客户满意','满意度 96%'),('★','回款效率','周期缩短 9 天')],
 [('+28%','营收增长'),('96%','客户满意'),('-4pt','费用率'),('9天','回款提速'),('+15%','下季目标')],
 ('业|务|占|比','核心业务稳步增长，\n结构持续优化。',[('核心业务',82),('新业务',57),('服务收入',44),('其他',28)]),
 [('◎','增长目标','下季 +15%\n责任到人'),('●','降本增效','流程再造\n人效提升'),('≡','人才梯队','关键岗位\n双备份'),('♥','客户深耕','大客户\n专属服务')],
 '商务汇报 · 示例数据 · 谢谢','季度汇报/经营分析/述职报告'),
'tech': ('08_梦幻紫蓝_科技AI发布','silk-tech',(124,58,237),(59,130,246),True,'AI 2026','智|能|未|来','AI FUTURE','发布人：秋（示例数据）',
 [('模型升级','推理速度翻倍'),('多模态','图文音视频全懂'),('智能体','自己规划任务'),('开放计划','API 全面开放')],
 [('模型升级','推理速度翻一倍'),('多模态','图文音视频全懂'),('智能体','自己规划多步任务'),('开放计划','API 全面开放')],
 [('✓','推理提速','速度翻倍'),('♥','多模态','全模态理解'),('★','智能体','自主完成任务')],
 [('2x','推理速度'),('128K','上下文'),('98分','基准测试'),('40%','成本下降'),('+300%','调用增长')],
 ('能|力|雷|达','推理与多模态领先，\n智能体补齐短板。',[('推理',93),('多模态',89),('编程',85),('智能体',78)]),
 [('◎','开放 API','开发者\n即刻接入'),('●','生态伙伴','首批 50 家\n共建应用'),('≡','安全对齐','可控可信\n全程护航'),('♥','与你共创','反馈通道\n长期开放')],
 '科技发布 · 示例数据 · 未来已来','AI发布/科技路演/产品宣讲'),
'kids': ('09_奶油黄_儿童教育课件','silk-kids',(245,158,11),(251,191,36),False,'HELLO','快|乐|课|堂','HAPPY CLASS','老师：秋（示例）',
 [('认识数字','1 到 10 数一数'),('动物朋友','谁在叫呀'),('颜色魔法','红黄蓝变变变'),('小小奖励','贴纸大派送')],
 [('认识数字','1 到 10 一起数'),('动物朋友','听听谁在叫'),('颜色魔法','红黄蓝变变变'),('小小奖励','贴纸大派送')],
 [('✓','数一数','数到 10 啦'),('♥','认动物','叫声猜一猜'),('★','涂颜色','小手真灵巧')],
 [('10个','认识数字'),('8只','动物朋友'),('3色','颜色魔法'),('20枚','奖励贴纸'),('+100%','快乐值')],
 ('小|朋|友|最|爱','动物环节最受欢迎，\n笑声停不下来。',[('动物',95),('数字',80),('颜色',76),('儿歌',68)]),
 [('◎','回家练习','数一数\n家里椅子'),('●','亲子共读','睡前故事\n15 分钟'),('≡','下节预告','形状王国\n探险'),('♥','给个拥抱','你今天\n超棒的')],
 '快乐课堂 · 示例 · 下节课见','幼儿园课件/亲子活动/儿童分享'),
'travel': ('10_薄荷青_旅行攻略','silk-travel',(20,184,166),(45,212,191),False,'TRAVEL','旅|行|攻|略','TRAVEL GUIDE','旅行者：秋（示例）',
 [('行程路线','5 天 4 晚环线'),('必去景点','海岛 + 古镇'),('美食地图','本地人推荐'),('预算清单','人均 3000')],
 [('行程路线','5 天 4 晚环线'),('必去景点','海岛与古镇都要'),('美食地图','本地人私藏推荐'),('预算清单','人均 3000 搞定')],
 [('✓','海岛日落','美到失语'),('♥','古镇夜游','灯火人间'),('★','本地美食','排队也值')],
 [('5天','行程天数'),('12个','打卡景点'),('3000','人均预算'),('98分','推荐指数'),('+150%','收藏增长')],
 ('景|点|热|度','海岛日落封神，\n古镇夜游第二。',[('海岛',97),('古镇',89),('夜市',81),('博物馆',63)]),
 [('◎','最佳季节','春秋两季\n不冷不热'),('●','交通贴士','环岛公交\n一日票'),('≡','住宿推荐','古镇民宿\n推窗见河'),('♥','一起出发','收藏攻略\n说走就走')],
 '旅行攻略 · 示例 · 路上见','旅行分享/攻略种草/行程汇报'),
'beauty': ('11_樱花粉_美妆种草','silk-beauty',(244,114,182),(251,207,232),False,'BEAUTY','美|妆|种|草','BEAUTY PICK','分享者：秋（示例）',
 [('底妆测评','持妆 12 小时'),('口红试色','显白 TOP3'),('护肤流程','早晚这样搭'),('避坑清单','别交智商税')],
 [('底妆测评','持妆 12 小时实测'),('口红试色','显白 TOP3 出炉'),('护肤流程','早晚搭配公式'),('避坑清单','这些别交智商税')],
 [('✓','持妆实测','12 小时不脱妆'),('♥','显白色号','黄皮友好'),('★','性价比','百元内真香')],
 [('12h','持妆时间'),('TOP3','显白色号'),('99元','到手价格'),('4.9分','用户评分'),('+220%','种草增长')],
 ('实|测|评|分','持妆和显白双满分，\n闭眼入。',[('持妆',94),('显白',91),('滋润',83),('性价比',88)]),
 [('◎','色号推荐','黄皮选\n03 号色'),('●','上妆手法','少量多次\n更服帖'),('≡','搭配公式','底妆+口红\n同色系'),('♥','粉丝福利','评论区\n抽 3 份')],
 '美妆种草 · 示例 · 变美路上见','美妆分享/好物推荐/种草笔记'),
'space': ('12_深蓝星空_航天科普','silk-space',(37,99,235),(147,197,253),True,'SPACE','航|天|科|普','SPACE SCIENCE','讲解员：秋（示例数据）',
 [('火箭升空','推力从哪来'),('空间站','太空里的家'),('月球探索','嫦娥的足迹'),('火星计划','下一站红色星球')],
 [('火箭升空','推力到底从哪来'),('空间站','太空里的家'),('月球探索','嫦娥留下的足迹'),('火星计划','下一站红色星球')],
 [('✓','火箭推力','冲出大气层'),('♥','空间站','长期驻留'),('★','月球采样','带回月壤')],
 [('400km','空间站高度'),('7.9km/s','第一宇宙速度'),('38万km','地月距离'),('180天','驻留时长'),('+90%','发射增长')],
 ('探|索|进|度','近地轨道最成熟，\n深空正在加速。',[('近地轨道',92),('月球',74),('火星',48),('深空',30)]),
 [('◎','载人登月','新一代\n飞船研制'),('●','空间站扩建','实验舱\n陆续上天'),('≡','火星采样','无人探测\n先行一步'),('♥','仰望星空','保持好奇\n一起探索')],
 '航天科普 · 示例数据 · 星辰大海','科普宣讲/校园讲座/航天主题'),
}

def hexs(c): return '#%02X%02X%02X' % c
def mix(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

def make_bg(primary, accent, dark, path):
    W,H=1280,720
    if dark:
        top=mix((8,10,24),primary,0.18); bot=mix((16,20,40),primary,0.30)
        img=Image.new('RGB',(W,H))
        d=ImageDraw.Draw(img)
        for y in range(H):
            d.line([(0,y),(W,y)],fill=mix(top,bot,y/H))
        # stars / glow dots
        import random; random.seed(7)
        for _ in range(160):
            x,y=random.randint(0,W),random.randint(0,int(H*0.72)); r=random.choice([1,1,2])
            d.ellipse([x-r,y-r,x+r,y+r],fill=mix((255,255,255),accent,random.random()*0.6))
        glow=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
        gd.ellipse([W*0.55,-H*0.45,W*1.25,H*0.45],fill=primary+(90,))
        gd.ellipse([-W*0.3,H*0.35,W*0.35,H*1.05],fill=accent+(60,))
        img=Image.alpha_composite(img.convert('RGBA'),glow.filter(ImageFilter.GaussianBlur(90))).convert('RGB')
        d=ImageDraw.Draw(img)
        horizon=int(H*0.72)
        d.rectangle([0,horizon,W,H],fill=mix(bot,(255,255,255),0.06))
        d.line([(0,horizon),(W,horizon)],fill=mix(accent,(255,255,255),0.35),width=2)
        for i in range(9):  # floor perspective lines
            x=W//2+(i-4)*90; d.line([(x,horizon),(W//2+(i-4)*260,H)],fill=mix(bot,accent,0.35),width=1)
    else:
        base=Image.open(SKILL/'assets/bg_studio_v3.png') if (SKILL/'assets/bg_studio_v3.png').exists() else Image.new('RGB',(W,H),(248,250,252)).convert('RGB').resize((W,H))
        tint=Image.new('RGB',(W,H),mix((255,255,255),primary,0.55))
        img=Image.blend(base,tint,0.28)
        glow=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
        gd.ellipse([W*0.6,-H*0.5,W*1.3,H*0.4],fill=accent+(110,))
        gd.ellipse([-W*0.35,H*0.3,W*0.3,H*1.1],fill=primary+(80,))
        img=Image.alpha_composite(img.convert('RGBA'),glow.filter(ImageFilter.GaussianBlur(100))).convert('RGB')
    img.save(path)
    return img

# ---------- PPTX ----------
SX,SY=13.333/1280,7.5/720
def X(v): return Inches(v*SX)
def Y(v): return Inches(v*SY)
MORPH='''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med" advTm="{adv}"><p159:morph type="byObject"/></p:transition>
</mc:Choice><mc:Fallback>
<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med" advTm="{adv}"><p:fade/></p:transition>
</mc:Fallback></mc:AlternateContent>'''
DUR=[1000,2000,2000,3000,2000,4000,2000,3000,2000,4000,1000]

def build_pptx(cfg, bg_path, out_path):
    _,_,pri,acc,dark,cover_small,cover_title,cover_en,by,toc,chaps,rows,stats,(c3h,c3d,bars),cols,end_sub,_scene=cfg
    PRI=RGBColor(*pri); INK=RGBColor(255,255,255) if dark else RGBColor(24,28,36)
    GRAY=RGBColor(200,205,220) if dark else RGBColor(110,122,140); WHITE=RGBColor(255,255,255)
    SERIF,SANS='Noto Serif SC','Microsoft YaHei'
    def set_alpha(sh,pct):
        sp=sh.fill._xPr.find(qn('a:solidFill'))
        if sp is None: return
        a=etree.SubElement(sp.find(qn('a:srgbClr')),qn('a:alpha')); a.set('val',str(int(pct*1000)))
    def text(s,name,x,y,w,h,t,size=20,color=INK,font=SANS,bold=False,align='left',spacing=None):
        tb=s.shapes.add_textbox(X(x),Y(y),X(w),Y(h)); tb.name='!!'+name
        tf=tb.text_frame; tf.word_wrap=True
        for i,line in enumerate(t.split('\n')):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=line
            p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[align]
            if spacing is not None: p._p.get_or_add_pPr().set('spc',str(int(spacing*100)))
            for r in p.runs:
                r.font.size=Pt(size*0.75); r.font.bold=bold; r.font.color.rgb=color; r.font.name=font
        return tb
    def card(s,name,x,y,w,h,fill=False,alpha=46):
        sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(x),Y(y),X(w),Y(h))
        sh.name='!!'+name; sh.adjustments[0]=0.09; sh.fill.solid()
        sh.fill.fore_color.rgb=PRI if fill else (RGBColor(30,34,52) if dark else WHITE)
        set_alpha(sh,96 if fill else (72 if dark else alpha))
        sh.line.color.rgb=WHITE; sh.line.width=Pt(1.5); sh.shadow.inherit=True
        return sh
    def icon(s,name,cx,cy,r,glyph):
        sh=s.shapes.add_shape(MSO_SHAPE.OVAL,X(cx-r),Y(cy-r),X(2*r),Y(2*r))
        sh.name='!!'+name; sh.fill.solid(); sh.fill.fore_color.rgb=PRI
        sh.line.fill.background(); sh.shadow.inherit=False
        tf=sh.text_frame; tf.word_wrap=False; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        p=tf.paragraphs[0]; p.text=glyph; p.alignment=PP_ALIGN.CENTER
        for run in p.runs:
            run.font.size=Pt(r*0.72); run.font.bold=True; run.font.color.rgb=WHITE; run.font.name=SANS
        return sh
    def capsule(s,name,x,y,label):
        sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(x),Y(y),X(150),Y(42))
        sh.name='!!'+name; sh.adjustments[0]=0.5; sh.fill.solid()
        sh.fill.fore_color.rgb=WHITE if dark else RGBColor(22,26,34); set_alpha(sh,92)
        sh.line.color.rgb=WHITE; sh.line.width=Pt(1); sh.shadow.inherit=False
        tf=sh.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=False
        p=tf.paragraphs[0]; p.text=label; p.alignment=PP_ALIGN.CENTER
        for run in p.runs:
            run.font.size=Pt(14); run.font.color.rgb=RGBColor(22,26,34) if dark else WHITE; run.font.name=SANS
        return sh
    def char(s,cx,bottom,h):
        pic=s.shapes.add_picture(str(GIF),X(cx-h/2),Y(bottom-h),X(h),Y(h)); pic.name='!!qiu'; return pic
    def ui(s):
        capsule(s,'titles',66,34,'Titles'); capsule(s,'return',1064,34,'return')
        text(s,'clock',575,26,130,44,'42:42',30,INK,SANS,True,'center',3)
        icon(s,'upbtn',1195,645,30,'↑')
    def chapter(s,num,title,desc):
        text(s,'chap_en',110,196,400,34,f'CHAPTER {num}',20,PRI,SANS,True,'left',7)
        text(s,'chap_title',104,230,620,130,title,88,INK,SERIF,True,'left',10)
        text(s,'chap_sub',110,372,560,30,'CLICK HERE TO ADD A TITLE',19,GRAY,SANS,False,'left',5)
        text(s,'chap_desc',110,412,620,34,desc,21,GRAY)
        bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,X(110),Y(466),X(92),Y(14))
        bar.name='!!chap_bar'; bar.fill.solid(); bar.fill.fore_color.rgb=PRI; bar.line.fill.background(); bar.shadow.inherit=False
        for i in range(4):
            cur=i==int(num)-1
            text(s,f'scale{i}',1120,180+i*92,90,40,f'0{i+1}',30 if cur else 22,PRI if cur else GRAY,SANS,True)
        char(s,885,668,525)
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    blank=prs.slide_layouts[6]
    def new_slide(idx):
        s=prs.slides.add_slide(blank)
        bg=s.shapes.add_picture(str(bg_path),0,0,prs.slide_width,prs.slide_height); bg.name='!!bg'
        trans=etree.fromstring(MORPH.format(adv=DUR[idx])); sld=s._element; pos=1
        for i,ch in enumerate(sld):
            if ch.tag.endswith('}clrMapOvr'): pos=i+1
        sld.insert(pos,trans); return s
    s=new_slide(0); char(s,640,782,606); card(s,'cover_card',192,442,896,224)
    text(s,'cover_year',440,468,400,44,cover_small,30,PRI,SANS,True,'center',10)
    text(s,'cover_title',290,506,700,100,cover_title,70,INK,SERIF,True,'center',8)
    text(s,'cover_en',390,606,500,30,cover_en,19,GRAY,SANS,False,'center',6)
    text(s,'cover_by',440,636,400,30,by,20,GRAY,SANS,False,'center',3); ui(s)
    s=new_slide(1)
    text(s,'toc_title',62,150,300,90,'目录',62,INK,SERIF,True,'left',10)
    text(s,'toc_en',66,238,300,34,'CONTENTS',21,PRI,SANS,True,'left',9)
    char(s,332,638,395); card(s,'toc_card',500,150,716,400)
    for i,(t1,t2) in enumerate(toc):
        cx,cy=536+(i%2)*358,184+(i//2)*200
        icon(s,f'toc_num{i}',cx+31,cy+31,31,f'0{i+1}')
        text(s,f'toc_t{i}',cx+82,cy,270,48,t1,32,INK,SERIF,True,'left',3)
        text(s,f'toc_d{i}',cx+82,cy+50,270,30,t2,17,GRAY)
    card(s,'toc_bar',330,556,620,72); icon(s,'toc_up',906,592,26,'↑'); ui(s)
    for ci in range(4):
        title,desc=chaps[ci]
        s=new_slide(2+ci*2); chapter(s,f'0{ci+1}',title,desc); ui(s)
        if ci==0:
            s=new_slide(3); text(s,'c1_head',150,84,500,72,rows_head(rows),46,INK,SERIF,True,'center',6)
            for i,(g,t1,t2) in enumerate(rows):
                card(s,f'c1_card{i}',110,196+i*140,560,112); icon(s,f'c1_icon{i}',162,252+i*140,30,g)
                text(s,f'c1_t{i}',214,218+i*140,430,44,t1,30,INK,SERIF,True,'left',3)
                text(s,f'c1_d{i}',214,262+i*140,430,32,t2,20,GRAY)
            char(s,935,768,650); ui(s)
        elif ci==1:
            s=new_slide(5); text(s,'c2_head',560,70,500,72,'数|据|一|览',46,INK,SERIF,True,'center',6)
            char(s,305,748,630)
            for i,((big,lab), (px,py)) in enumerate(zip(stats,[(548,452),(700,330),(856,262),(1012,330),(1096,452)])):
                fill=i==2; w=196 if fill else 158
                card(s,f'c2_card{i}',px-w//2,py-w//2,w,w,fill=fill)
                icon(s,f'c2_icon{i}',px,py-w//2+46,24,['●','↗','★','▶','↑'][i])
                text(s,f'c2_big{i}',px-w//2,py-w//2+84,w,48,big,32 if fill else 26,WHITE if fill else INK,SANS,True,'center')
                text(s,f'c2_lab{i}',px-w//2,py+w//2-40,w,30,lab,17,WHITE if fill else GRAY,SANS,False,'center',2)
            ui(s)
        elif ci==2:
            s=new_slide(7); char(s,305,748,630); card(s,'c3_card',640,104,560,186)
            text(s,'c3_head',676,132,500,60,c3h,40,INK,SERIF,True,'left',6)
            text(s,'c3_desc',676,200,500,70,c3d,21,GRAY)
            card(s,'c3_chart',640,330,560,262)
            for i,(lab,v) in enumerate(bars):
                yy=364+i*56; text(s,f'c3_lab{i}',672,yy,130,30,lab,19,INK,SANS,True)
                bg_bar=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(806),Y(yy+2),X(298),Y(22))
                bg_bar.name=f'!!c3_bgbar{i}'; bg_bar.adjustments[0]=0.5; bg_bar.fill.solid()
                bg_bar.fill.fore_color.rgb=RGBColor(*mix(pri,(255,255,255),0.78)); bg_bar.line.fill.background(); bg_bar.shadow.inherit=False
                bar=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,X(806),Y(yy+2),X(298*v/100),Y(22))
                bar.name=f'!!c3_bar{i}'; bar.adjustments[0]=0.5; bar.fill.solid(); bar.fill.fore_color.rgb=PRI
                bar.line.fill.background(); bar.shadow.inherit=False
                text(s,f'c3_val{i}',1112,yy-2,70,30,f'{v}%',22,PRI,SANS,True,'right')
            ui(s)
        else:
            s=new_slide(9); text(s,'c4_head',320,66,640,72,'接|下|来|做|什|么',46,INK,SERIF,True,'center',6)
            text(s,'c4_en',320,140,640,28,'WHAT IS NEXT',17,GRAY,SANS,False,'center',8)
            for i,(g,t1,t2) in enumerate(cols):
                x=86+i*292; card(s,f'c4_card{i}',x,224,272,308); icon(s,f'c4_icon{i}',x+136,286,34,g)
                text(s,f'c4_t{i}',x,342,272,46,t1,29,INK,SERIF,True,'center',3)
                text(s,f'c4_d{i}',x,400,272,80,t2,20,GRAY,SANS,False,'center',2)
            char(s,648,718,448); ui(s)
    s=new_slide(10)
    text(s,'end_title',110,240,660,110,'感谢您的观赏',70,INK,SERIF,True,'left',10)
    text(s,'end_en',114,356,620,34,'THANK YOU FOR WATCHING',20,PRI,SANS,True,'left',7)
    text(s,'end_sub',114,400,660,34,end_sub,21,GRAY,SANS,False,'left',3)
    char(s,925,668,505); ui(s)
    prs.save(str(out_path)); return out_path

def rows_head(rows): return '亮|点|速|览'

# ---------- PIL 预览/MP4帧 ----------
def font(kind,size,weight=900):
    path=SERIF_F if kind=='serif' else SANS_F
    if not Path(path).exists():
        # 独立skill环境无Noto字体时回退到随包/系统字体,保证能跑通
        for cand in [str(Path(__file__).resolve().parent.parent/'assets'/'ZCOOLKuaiLe-Regular.ttf'),
                     '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
            if Path(cand).exists(): path=cand; break
    f=ImageFont.truetype(path,size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    return f
_char_cache={}
def char_frame(h,idx=10):
    if (h,idx) not in _char_cache:
        g=Image.open(GIF); g.seek(idx % g.n_frames)
        im=g.convert('RGBA').resize((h,h),Image.LANCZOS); _char_cache[(h,idx)]=im
    return _char_cache[(h,idx)]
def draw_text(d,x,y,t,f,fill,align='left',spacing=0):
    lines=t.split('\n')
    for li,line in enumerate(lines):
        w=sum(d.textlength(c,font=f)+spacing for c in line)-spacing
        cx=x-w/2 if align=='center' else (x-w if align=='right' else x)
        for c in line:
            d.text((cx,y+li*(f.size+8)),c,font=f,fill=fill); cx+=d.textlength(c,font=f)+spacing
def glass(img,x,y,w,h,pri,dark,fill=False):
    lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    col=pri+(245,) if fill else ((30,34,52,185) if dark else (255,255,255,150))
    d.rounded_rectangle([x+4,y+8,x+w+4,y+h+8],28,fill=(0,0,0,45))
    d.rounded_rectangle([x,y,x+w,y+h],28,fill=col,outline=(255,255,255,220),width=2)
    img.alpha_composite(lay)
def render_slide(cfg,bg,idx):
    _,_,pri,acc,dark,cs,ct,ce,by,toc,chaps,rows,stats,(c3h,c3d,bars),cols,end_sub,_=cfg
    ink=(255,255,255) if dark else (24,28,36); gray=(200,205,220) if dark else (110,122,140)
    img=bg.convert('RGBA'); d=ImageDraw.Draw(img)
    def ui():
        for x,lab in [(66,'Titles'),(1064,'return')]:
            d.rounded_rectangle([x,34,x+150,76],21,fill=(255,255,255,235) if dark else (22,26,34,235))
            draw_text(d,x+75,44,lab,font('sans',20,600),(22,26,34) if dark else (255,255,255),'center')
        draw_text(d,640,28,'42:42',font('sans',30,800),ink,'center',3)
        d.ellipse([1165,615,1225,675],fill=pri); draw_text(d,1195,628,'↑',font('sans',30,800),(255,255,255),'center')
    def char(cx,bottom,h,fi=10):
        im=char_frame(h,fi); img.alpha_composite(im,(int(cx-h/2),int(bottom-h)))
    if idx==0:
        char(640,782,606); glass(img,192,442,896,224,pri,dark); d=ImageDraw.Draw(img)
        draw_text(d,640,468,cs,font('sans',30,800),pri,'center',10)
        draw_text(d,640,512,ct,font('serif',68),ink,'center',8)
        draw_text(d,640,606,ce,font('sans',19,500),gray,'center',6)
        draw_text(d,640,638,by,font('sans',20,500),gray,'center',3)
    elif idx==1:
        draw_text(d,62,150,'目录',font('serif',62),ink,'left',10)
        draw_text(d,66,238,'CONTENTS',font('sans',21,800),pri,'left',9)
        char(332,638,395); glass(img,500,150,716,400,pri,dark); d=ImageDraw.Draw(img)
        for i,(t1,t2) in enumerate(toc):
            cx,cy=536+(i%2)*358,184+(i//2)*200
            d.ellipse([cx,cy,cx+62,cy+62],fill=pri); draw_text(d,cx+31,cy+14,f'0{i+1}',font('sans',24,800),(255,255,255),'center')
            draw_text(d,cx+82,cy+2,t1,font('serif',32),ink,'left',3)
            draw_text(d,cx+82,cy+50,t2,font('sans',17,500),gray)
        glass(img,330,556,620,72,pri,dark); d=ImageDraw.Draw(img)
    elif idx in (2,4,6,8):
        title,desc=chaps[idx//2-1]
        draw_text(d,110,196,f'CHAPTER 0{idx//2}',font('sans',20,800),pri,'left',7)
        draw_text(d,104,232,title,font('serif',86),ink,'left',10)
        draw_text(d,110,372,'CLICK HERE TO ADD A TITLE',font('sans',19,500),gray,'left',5)
        draw_text(d,110,412,desc,font('sans',21,500),gray)
        d.rectangle([110,466,202,480],fill=pri)
        for i in range(4):
            cur=i==idx//2-1
            draw_text(d,1120,180+i*92,f'0{i+1}',font('sans',30 if cur else 22,800),pri if cur else gray)
        char(885,668,525,idx*7)
    elif idx==3:
        draw_text(d,400,84,'亮|点|速|览',font('serif',46),ink,'center',6)
        for i,(g,t1,t2) in enumerate(rows):
            glass(img,110,196+i*140,560,112,pri,dark); d=ImageDraw.Draw(img)
            d.ellipse([132,222+i*140,192,282+i*140],fill=pri); draw_text(d,162,236+i*140,g,font('sans',26,800),(255,255,255),'center')
            draw_text(d,214,218+i*140,t1,font('serif',30),ink,'left',3)
            draw_text(d,214,262+i*140,t2,font('sans',20,500),gray)
        char(935,768,650,21)
    elif idx==5:
        draw_text(d,810,70,'数|据|一|览',font('serif',46),ink,'center',6); char(305,748,630,35)
        for i,((big,lab),(px,py)) in enumerate(zip(stats,[(548,452),(700,330),(856,262),(1012,330),(1096,452)])):
            fill=i==2; w=196 if fill else 158
            glass(img,px-w//2,py-w//2,w,w,pri,dark,fill); d=ImageDraw.Draw(img)
            d.ellipse([px-24,py-w//2+22,px+24,py-w//2+70],fill=pri if not fill else (255,255,255))
            draw_text(d,px,py-w//2+84,big,font('sans',32 if fill else 26,800),(255,255,255) if fill else ink,'center')
            draw_text(d,px,py+w//2-40,lab,font('sans',17,500),(255,255,255) if fill else gray,'center',2)
    elif idx==7:
        char(305,748,630,49); glass(img,640,104,560,186,pri,dark); d=ImageDraw.Draw(img)
        draw_text(d,676,132,c3h,font('serif',40),ink,'left',6)
        draw_text(d,676,200,c3d,font('sans',21,500),gray)
        glass(img,640,330,560,262,pri,dark); d=ImageDraw.Draw(img)
        for i,(lab,v) in enumerate(bars):
            yy=364+i*56; draw_text(d,672,yy,lab,font('sans',19,700),ink)
            d.rounded_rectangle([806,yy+2,1104,yy+24],11,fill=mix(pri,(255,255,255),0.78))
            d.rounded_rectangle([806,yy+2,806+298*v/100,yy+24],11,fill=pri)
            draw_text(d,1182,yy-2,f'{v}%',font('sans',22,800),pri,'right')
    elif idx==9:
        draw_text(d,640,66,'接|下|来|做|什|么',font('serif',46),ink,'center',6)
        draw_text(d,640,140,'WHAT IS NEXT',font('sans',17,500),gray,'center',8)
        for i,(g,t1,t2) in enumerate(cols):
            x=86+i*292; glass(img,x,224,272,308,pri,dark); d=ImageDraw.Draw(img)
            d.ellipse([x+102,252,x+170,320],fill=pri); draw_text(d,x+136,268,g,font('sans',30,800),(255,255,255),'center')
            draw_text(d,x+136,342,t1,font('serif',29),ink,'center',3)
            draw_text(d,x+136,400,t2,font('sans',20,500),gray,'center',2)
        char(648,718,448,63)
    else:
        draw_text(d,110,240,'感谢您的观赏',font('serif',70),ink,'left',10)
        draw_text(d,114,356,'THANK YOU FOR WATCHING',font('sans',20,800),pri,'left',7)
        draw_text(d,114,400,end_sub,font('sans',21,500),gray,'left',3)
        char(925,668,505,70)
    d=ImageDraw.Draw(img); ui()
    return img.convert('RGB')

def make_mp4(cfg,bg,out_path,tmpdir):
    frames=[]
    for i in range(11):
        p=tmpdir/f'f{i:02d}.png'; render_slide(cfg,bg,i).save(p); frames.append(p)
    # 每页1.9s, xfade 0.5s -> 总长约 11*1.9-10*0.5=15.9s, 30fps
    inputs=[]; 
    for p in frames: inputs+=['-loop','1','-t','1.9','-i',str(p)]
    fc=''; prev='0:v'
    for i in range(1,11):
        off=round(i*1.4,2); lab=f'x{i}'
        fc+=f'[{prev}][{i}:v]xfade=transition=fade:duration=0.5:offset={off}[{lab}];'
        prev=lab
    fc=fc.rstrip(';')+f';[{prev}]fps=30,format=yuv420p[v]'
    cmd=['ffmpeg','-y','-v','error']+inputs+['-filter_complex',fc,'-map','[v]','-c:v','libx264','-crf','20',str(out_path)]
    subprocess.run(cmd,check=True)
    return out_path

def main():
    args=[a for a in sys.argv[1:] if not a.startswith('--')]
    mp4_keys=['birthday','launch','tech']
    for a in sys.argv[1:]:
        if a.startswith('--mp4='): mp4_keys=a.split('=',1)[1].split(',')
    keys=args or list(V.keys())
    results=[]
    for key in keys:
        cfg=V[key]; dirname,skill,pri,acc,dark=cfg[0],cfg[1],cfg[2],cfg[3],cfg[4]
        out=OUTROOT/dirname; out.mkdir(parents=True,exist_ok=True)
        bg=make_bg(pri,acc,dark,out/'背景.png')
        title=cfg[6].replace('|','')
        pptx=build_pptx(cfg,out/'背景.png',out/f'{title}_丝滑PPT.pptx')
        render_slide(cfg,bg,0).save(out/'封面预览.png')
        mp4=None
        if key in mp4_keys:
            tmp=out/'_frames'; tmp.mkdir(exist_ok=True)
            mp4=make_mp4(cfg,bg,out/f'{title}_演示动画.mp4',tmp)
            for p in tmp.glob('*.png'): p.unlink()
            tmp.rmdir()
        results.append((key,dirname,skill,pptx,mp4))
        print(key,dirname,'pptx',pptx.stat().st_size,'mp4',mp4.stat().st_size if mp4 else '-')
    return results

if __name__=='__main__':
    main()

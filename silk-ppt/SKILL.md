# 丝滑跳舞PPT

## 执行步骤（给执行 agent，照做即可）

1. 装依赖：`pip install python-pptx Pillow numpy`（演示 MP4 另需系统 ffmpeg）。
2. 素材已随仓库分发：跳舞 GIF、背景图、字体在 `assets/` 下以 `.b64` 文本存放，脚本首次运行会自动解码还原，无需手动处理。
3. 把用户数据填进文案：分镜版改 `scripts/render_storyboard.py` 与 `scripts/build_ppt_storyboard.py` 里的标题/数据文字；九页版改 `scripts/slides_def.py` 的文字。示例数据必须换成用户真实数据或标注示例。
4. 生成 PPTX：`python3 scripts/build_ppt_storyboard.py <输出目录>`（11 页分镜版）或 `python3 scripts/build_ppt.py <输出目录>`（9 页版）。
5. 渲染演示 MP4：`python3 scripts/render_storyboard.py <输出目录>` 或 `python3 scripts/render_demo.py <输出目录>`。
6. 验证：PPTX 第 2 页起 slide XML 含 morph；MP4 用 ffprobe 查 1280×720/30fps。交付 PPTX+MP4，说明平滑切换需 Office 2019 以上或新版 WPS。


## 理解效果

- 把丝滑感归因于平滑切换。同一角色、卡片和图标在相邻页改变位置、大小和旋转，观众看到的是连续移动和伪镜头推进。

- 用极端缩放制造镜头感。开场把角色缩到画面中心极小，下一页放大占满，收尾再缩回极小，形成首尾闭环。

- 让角色本身动起来。静态图靠切换移动，透明背景跳舞 GIF 靠自身帧动画，两者叠加才有原版的活泼感。

## 准备素材

- 用 `avatar.get` 拿到当前形象图，再用 `media.generate_image` 生成全身站立图。要求纯白背景、人物居中、四周留白、完整露出全身。

- 用 `media.generate_video` 以全身图为参考生成约 10 秒跳舞视频。要求原地摆臂、转圈、蹦跳、敬礼，镜头固定，纯白背景。

- 用 `muse.exec` 跑 ffmpeg 以 12fps 抽帧，再逐帧只去掉与画面边缘连通的近白色区域。不要全局去白，否则皮肤和白色衣服会变透明。

- 用 ffmpeg 调色板把透明帧压成 8fps、360 像素、128 色的 GIF。实测约 3.3MB，适合嵌进 PPT 并通过微信发送。

- 复用本技能 assets 里的现成素材时跳过生成步骤。里面有白色影棚背景、秋的全身图和跳舞 GIF。

## 搭建页面

- 在 scripts/slides_def.py 里定义每页元素状态。画布按 1280 乘 720 写坐标，同一 id 在相邻页出现就会被切换和演示渲染自动插值。

- 沿用九页结构。开场极小角色、标题页、目录页、01 章节页、02 章节页、2 乘 2 卡片页、图表页、四列页、缩小收尾。

- 给每个形状命名时加两个感叹号前缀。角色、卡片、图标和标题都这样命名，强制 PowerPoint 把跨页元素识别为同一对象。

- 把毛玻璃卡片做成半透明白色圆角矩形加浅蓝描边。浮动图标保留在每页但换位置，维持空间连续性。

- 改用户文案时只改 slides_def.py 里的文字和坐标。不要动元素 id，否则跨页匹配会断。

## 生成文件

- 先确认 python-pptx 可用。缺失时用 `muse.exec` 把它装到 ~/workspace/.pylibs，不要装进系统环境。

- 运行 `python3 ~/workspace/custom-skills/silk-ppt/scripts/build_ppt.py <输出目录>` 生成 PPTX。脚本给第 2 页起每页注入 Morph 平滑切换和 1.7 秒自动换片，老版本自动降级为淡入淡出。

- 运行 `python3 ~/workspace/custom-skills/silk-ppt/scripts/render_demo.py <输出目录>` 渲染演示动画。脚本按相同状态插值出 1280 乘 720、30fps 的 MP4，并合成一段原创快节奏配乐。

- 不要把版权歌曲扒下来嵌进演示动画。用户提供自己有权使用的音频时再替换配乐轨，或建议用户发布时在平台曲库里选原声。

## 验证交付

- 用 `muse.exec` 检查 PPTX 压缩包里第 2 页起的 slide XML 都含 morph 字样。再用 LibreOffice 转 PDF 确认文件能打开、九页版式无溢出。

- 用 ffprobe 检查演示动画的分辨率、帧率和时长，并抽几帧用 `muse.read` 看角色姿势、图标字形和文字是否正常。图标符号用 DejaVu 字体渲染，避免中文子集字体出现豆腐块。

- 把 PPTX 和演示 MP4 一起发给用户，并说明平滑切换需要 Office 2019 以上或新版 WPS。转成 PDF 或图片后动态效果会消失。

- 说明跳舞 GIF 已嵌进文件。对方打开放映就会动，不需要另外安装或联网加载素材。

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- 换角色时先生成新角色的全身图和跳舞视频，再替换 assets 里的 GIF。页面状态和切换逻辑不用改。

- 想要更强的舞蹈感时生成多个姿势的动态素材分段使用。注意测试 GIF 在平滑切换时是否重播，重播明显时改用逐页姿势图交叉淡化。

- 用户只要静态模板时用全身抠图代替 GIF。文件更小，但舞蹈感会明显打折。

## 分镜版（v3，贴原版）

用户要求「照原版走」时用分镜版，不要用上面的九页简化版。完整逐秒分镜见同目录 `storyboard.md`。

- 结构节奏：总长约 26 秒、11 段。封面 0–1s、目录 1–3s、01 章 3–5s、内容 01 5–8s、02 章 8–10s、内容 02 10–14s、03 章 14–16s、内容 03 16–19s、04 章 19–21s、内容 04 21–25s、结尾 25–26s。每页停稳 0.8–1.2 秒，转场 0.5–1 秒，约每 5–6 秒一章（章节页→内容 A→内容 B），镜头全程慢推/环绕不停。

- 背景：无限延伸纯白/极浅蓝灰影棚，无墙角线；下 1/3 高光镜面地板反射角色与卡片，角色脚下加阴影和倒影。不要用带墙角的玻璃房背景。

- 配色字体：白底 + 亮蓝 #2B7FFF~#4DA3FF + 近黑文字，角色是唯一高饱和暖色。中文大标题粗宋体衬线（Noto Serif SC 900）、字距拉开、竖线分隔如「年|度|总|结」；章节标题超大粗衬线；正文细黑体；英文全大写宽字距；数字 01–04 粗黑大号。

- 卡片图标：半透明白毛玻璃圆角卡、细白边、柔影、悬浮感；强调卡实心亮蓝白字；图标蓝色圆底白色线性图标。

- 漂浮 UI 层：42:42、Wi-Fi、电池、黑胶囊 Titles/return、toggle 开关、红黄绿点浏览器顶栏、爱心气泡、搜索框、蓝圆上箭头，分布四角边缘，转场时在不同景深飞掠（位移+缩放+模糊），营造操作系统界面漂浮感。

- 版式逐段照分镜：封面角色大头探出标题卡；目录右大卡 2×2 编号网格；章节页左文右角色加右缘 01–04 竖刻度；内容页左右交替，三横条、弧线五卡（四白一蓝）、数据大数字、横向条形图、四象限、堆叠卡、四栏；结尾左大标题右角色挥手，漂浮 UI 回归呼应封面。

- 转场四式：①镜头拉远隧道散开（角色缩到宽约 8%，UI 两侧飞掠）；②角色飞扑向镜头落地即新版式；③出拳/前景放大打散旧元素，新卡对侧滑入；④后空翻旋转 360° 缩小居中，元素四散再聚。卡片从左右边缘或深处滑入带轻微旋转转正，ease 先快后慢到位微回弹；图标错峰 0.05–0.1 秒入场；文字整块平移淡入。

- 脚本：`scripts/render_storyboard.py <输出目录>` 渲染 1280×720/30fps/26 秒演示 MP4（原创合成节拍音轨）；`scripts/build_ppt_storyboard.py <输出目录>` 生成 11 页 PPTX，Morph 平滑切换、自动换片时长与分镜一致、跳舞 GIF 嵌入。改内容改脚本内文案与数据，示例数据须标注。

- 素材：`assets/bg_studio_v3.png` 无墙角影棚背景（render 脚本可程序化重绘）；`assets/fonts/NotoSerifSC.ttf`、`NotoSansSC.ttf` 为 Google Fonts 可变字体，SIL Open Font License 1.1 授权，可免费商用与再分发；`assets/qiu_dance.gif` 跳舞角色。素材随仓库以 .b64 分发、首次运行自动解码（字体为 GB2312 常用字子集，Noto Serif SC 900 / Sans SC 500）。

- 与原版的差距（如实告知用户）：角色没有原版敬礼/出拳/抓镜头专属姿势，用跳舞帧位移+缩放+旋转近似，透视冲击弱于原版 3D 角色；毛玻璃为半透明白+高光+柔影模拟，无真实背景模糊与 3D 透视倾斜；镜头靠元素运动模拟，无持续慢推环绕；PPT 版内容页每章只取一个版式，字体指定 Noto Serif SC，对方没装会回退宋体类字体。

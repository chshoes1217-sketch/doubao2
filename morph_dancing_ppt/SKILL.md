# 丝滑跳舞PPT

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

- 运行 `python3 ~/workspace/custom-skills/morph_dancing_ppt/scripts/build_ppt.py <输出目录>` 生成 PPTX。脚本给第 2 页起每页注入 Morph 平滑切换和 1.7 秒自动换片，老版本自动降级为淡入淡出。

- 运行 `python3 ~/workspace/custom-skills/morph_dancing_ppt/scripts/render_demo.py <输出目录>` 渲染演示动画。脚本按相同状态插值出 1280 乘 720、30fps 的 MP4，并合成一段原创快节奏配乐。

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

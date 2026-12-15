# 豆包 skill 仓库

## silk-ppt 丝滑跳舞PPT

做带平滑切换（Morph）和跳舞动态角色的丝滑 PPT 模板，并渲染演示动画。含两版：九页简化版与 26 秒 11 段分镜版（贴原版：无墙角白影棚镜面地板、蓝白配色、粗宋体竖线标题、漂浮 UI、隧道拉远/飞扑/后空翻转场）。

- 方法说明见 `silk-ppt/SKILL.md`，逐秒分镜见 `silk-ppt/storyboard.md`
- 简化版脚本：`slides_def.py` 定义九页元素状态，`build_ppt.py` 生成 PPTX，`render_demo.py` 渲染演示动画
- 分镜版脚本：`render_storyboard.py` 渲染 26 秒演示动画，`build_ppt_storyboard.py` 生成 11 页 PPTX，均接受输出目录参数
- 二进制素材不随仓库分发：角色跳舞 GIF、背景图按 SKILL.md「准备素材」生成后放入 `silk-ppt/assets/`；分镜版背景 `assets/bg_studio_v3.png` 可由 render 脚本程序化重绘；字体 Noto Serif SC / Noto Sans SC（SIL OFL 1.1）从 Google Fonts 下载后放入 `silk-ppt/assets/fonts/`
- 安装方式：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 上的 silk-ppt skill（chshoes1217-sketch/doubao2）」，装好把你的数据给他即可

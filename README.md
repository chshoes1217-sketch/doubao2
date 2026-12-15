# silk-ppt 丝滑跳舞PPT

带平滑切换（Morph）和跳舞动态角色的丝滑 PPT 模板，附 26 秒分镜版演示动画渲染。

## 怎么用（豆包工作）

打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-ppt skill，把我的数据做成同款丝滑PPT」，再把你的数据给他就可以了。

## 手动运行

```bash
pip install python-pptx Pillow numpy   # 演示 MP4 另需 ffmpeg
python3 scripts/build_ppt_storyboard.py output   # 11页分镜版 PPTX
python3 scripts/render_storyboard.py output      # 26秒演示 MP4
python3 scripts/build_ppt.py output              # 9页版 PPTX
python3 scripts/render_demo.py output            # 9页版演示 MP4
```

跳舞 GIF、背景图、字体素材都在 `assets/` 里随仓库分发（`.b64` 编码，脚本首次运行自动解码还原）。字体：Noto Serif/Sans SC（SIL OFL 1.1，GB2312 常用字子集）、站酷快乐体。平滑切换需 Office 2019 以上或新版 WPS。

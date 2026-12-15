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

## 丝滑PPT变体（11款）

- `silk-birthday/` 粉紫少女心_生日派对：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-birthday skill，把我的数据做成同款丝滑PPT」
- `silk-launch/` 深空黑金_产品发布会：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-launch skill，把我的数据做成同款丝滑PPT」
- `silk-eco/` 清新绿_环保公益：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-eco skill，把我的数据做成同款丝滑PPT」
- `silk-food/` 橙黄活力_美食探店：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-food skill，把我的数据做成同款丝滑PPT」
- `silk-festival/` 红金国潮_节日庆典：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-festival skill，把我的数据做成同款丝滑PPT」
- `silk-business/` 极简黑白_商务汇报：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-business skill，把我的数据做成同款丝滑PPT」
- `silk-tech/` 梦幻紫蓝_科技AI发布：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-tech skill，把我的数据做成同款丝滑PPT」
- `silk-kids/` 奶油黄_儿童教育课件：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-kids skill，把我的数据做成同款丝滑PPT」
- `silk-travel/` 薄荷青_旅行攻略：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-travel skill，把我的数据做成同款丝滑PPT」
- `silk-beauty/` 樱花粉_美妆种草：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-beauty skill，把我的数据做成同款丝滑PPT」
- `silk-space/` 深蓝星空_航天科普：打开豆包电脑版，切换到豆包工作，输入指令「安装 GitHub 仓库 chshoes1217-sketch/doubao2 里的 silk-space skill，把我的数据做成同款丝滑PPT」

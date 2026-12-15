# 丝滑PPT · 商务汇报（silk-business）

极简黑白_商务汇报主题变体：主色 #111827、辅色 #6B7280、浅色影棚背景。11 页结构：封面→目录→4 章（章节页+内容页）→结尾，Morph 平滑切换、毛玻璃卡、漂浮 UI（42:42/Titles/return）、跳舞角色 GIF 嵌入。适用场景：季度汇报/经营分析/述职报告。

## 执行步骤（给执行 agent，照做即可）

1. 装依赖：`pip install python-pptx Pillow`（演示 MP4 另需 ffmpeg；预览/MP4 渲染另需 Noto Serif/Sans SC 字体，Google Fonts 免费下载，SIL OFL 1.1）。
2. 素材已随包：`assets/qiu_dance.gif` 跳舞角色、`assets/bg.png` 本主题背景、`assets/qiu_fullbody_cutout.png` 全身图，无需另备。
3. 改内容：编辑 `variant.json` 里的标题/目录/章节/数据文字（示例数据换成用户真实数据或标注示例），不要改结构顺序。
4. 生成：`python3 scripts/build.py <输出目录>` 出 PPTX+封面预览；加 `--mp4` 另出演示动画。
5. 验证：PPTX 第 2 页起 slide XML 含 morph；平滑切换需 Office 2019 以上或新版 WPS，老版本降级淡入淡出，GIF 仍动。

## 安装方式

- A) GitHub 仓库文件夹（推荐）：指令写「安装 GitHub 仓库 <owner/repo> 里的 silk-business skill，把我的数据做成同款丝滑PPT」，豆包直接定位仓库里的 silk-business/ 文件夹读取 SKILL.md，无需解压，最稳。
- B) zip 包：把 silk-business.zip 发给豆包工作，它是 agent、能下载后用命令解压再按 SKILL.md 执行；但依赖它实际执行终端命令，不如 A 稳。

# 小屋叶子的演出直播切片 skill

**#大冰小屋**

用录好的现场演出做短视频切片。按歌选一段连贯演唱，保留同期画面和现场原声，校准歌词，默认交付可编辑的剪映草稿。

| 款式 | 歌词和画面效果 |
| --- | --- |
| 1. 白字淡入 | 暖白细斜字带引号，整句轻轻淡入淡出 |
| 2. 留白宋体 | 疏字距宋体配直角引号和小号英文 |
| 3. 暖双色手写 | 奶油黄行楷叠浅粉字影，默认配闪动爱心 |
| 4. 红白叠字 | 暗红毛笔大字叠小白字，按短词组出现 |
| 5. 花笺手写 | 浅梅紫晕染，手写歌词逐行出现，线条小画随歌词展开 |

## 安装与使用

在 [GitHub Releases](../../releases/latest) 下载 `live-song-clips.zip`。

- WorkBuddy 的「技能 → 添加技能 → 上传技能」可以导入 ZIP。
- Codex 可解压后将整个 `live-song-clips` 文件夹放入项目的 `.agents/skills/`，或放入个人技能目录。
- 把录好的演出视频交给助手，直接说「用第五款花笺手写剪这首歌，给我可编辑的剪映草稿」。

剪映草稿流程在 macOS 上运行，需要当前剪映保存过的本机工程，以及 Python 3.9+、Pillow、fontTools、FFmpeg/FFprobe 和 Swift 工具链。花笺手写的装饰轨使用 Remotion 4。安装后先阅读[技能入口](live-song-clips/SKILL.md)和[剪映流程](live-song-clips/references/jianying.md)。

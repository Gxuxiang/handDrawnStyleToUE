# 扑蝶小径的手账动效

[Journal](Journal) 是可编辑的 [Rive Markup Language](https://rive.app/docs/runtimes/advanced-topic/rml) 项目。源文件包括矢量路径、渐变、关键帧和默认播放状态机。两个画板都由 Rive 官方 CLI 编译、播放并逐帧渲染。UE 通过 HUD 材质播放渲染好的透明图集，游戏本身无需加载 Rive 插件。更改 RML 后要重新渲染、导入图集。

| 画板 | 动作和用途 | 图集 | 播放 |
| --- | --- | --- | --- |
| [Flutter](Journal/Flutter.rml) | 蝴蝶的两翼独立收放，身体浮动，金星闪烁 | [T_JournalFlutter.png](T_JournalFlutter.png) | 32 帧/秒，2 秒循环 |
| [Stamp](Journal/Stamp.rml) | 命中时画出朱红铅笔圈，星星依次弹出 | [T_JournalStamp.png](T_JournalStamp.png) | 源时间轴 1 秒，UE 在 0.75 秒内播完并定格 |

## 重建

实测使用 Windows 上的 [Rive CLI](https://rive.app/docs/cli/getting-started) 1.16.0 和 Node.js 24。以下 PowerShell 命令从 TestGame 根目录执行。只为修改动效的开发者安装依赖。

~~~powershell
npm.cmd install --prefix Saved/RiveWork --ignore-scripts --no-audit --no-fund @napi-rs/canvas@1.2.1
rive Tools/rive/Journal --verify
rive inspect Tools/rive/Journal --json
node Tools/rive/bake.cjs
~~~

如果 CLI 不在 PATH 中，最后一步可传入可执行文件路径，例如 `node Tools/rive/bake.cjs Saved/RiveWork/rive.exe`。项目的预览和渲染流程无需登录 Rive，不向远端发布文件。需要另存独立 .riv 时，使用 Rive CLI 账户的官方导出流程。

[bake.cjs](bake.cjs) 用官方 CLI 的 `--commands` 在同一画板上逐帧推进时间轴。由于 CLI 默认截图背景不透明，脚本先在 `Saved/RiveWork/JournalBake` 临时副本给画板加上纯黑和纯白底色，分别渲染两次，再按两次采样的差值恢复透明度。每帧用 256 × 256 渲染，最后按 2 × 2 像素平均缩小至 128 × 128。画面内容和动画均来自 Rive。图集为 1024 × 1024 RGBA，8 列 8 行，帧编号 0–63，从左到右，再从上到下。

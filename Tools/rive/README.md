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

## 标本册的翻页和贴合

[Album](Album) 是第二个 Rive 项目。在原有依赖之外无需额外安装。使用相同的 CLI 和 Node，在工程根目录运行以下命令。

~~~powershell
rive Tools/rive/Album --verify
rive inspect Tools/rive/Album --json
node Tools/rive/album.cjs
~~~

[Page.rml](Album/Page.rml) 的 Turn 时间轴用控制点驱动纸角卷曲、页边高光、纸张投影和横线透视。画板 512 × 256 映射到 1200 × 600 的书本，中缝在正中。40 帧/秒，共 32 帧，输出 [T_JournalPage.png](T_JournalPage.png)，4 列 8 行。前翻时把画板沿中缝镜像。为了在纸面遮住文字时换页，第 3 帧可以换出发侧的内容，第 28 帧可以换落下侧的内容。

[Spark.rml](Album/Spark.rml) 的 Set down 时间轴负责标本从右上方滑入、触纸时压扁、回弹和周围的星光。在 Rive 中预览的蓝蝴蝶是用于校准动作的占位图。游戏可替换为不同的标本图案。

[album.cjs](album.cjs) 在临时副本中分两步采样同一条时间轴，均为 64 帧/秒，1 秒。

1. 隐藏样品和定位点，保留星光与墨点，渲染 [T_JournalSpark.png](T_JournalSpark.png)。8 列 8 行，每帧 128 × 128 映射到 500 × 455 的装饰范围。
2. 显示 Sticker 下的三个定位点，分别标记中心、局部 X 轴和局部 Y 轴。在 1000 × 910 的实际渲染结果中取三个色块的加权质心，解出位移、转角和两轴缩放，写入 [StickerMotion.json](StickerMotion.json)。每帧五个值依次为 X、Y 像素偏移、顺时针弧度、X 和 Y 缩放。

[sticker_motion.py](sticker_motion.py) 用这组数据在构建 HUD 材质时生成 SM5 可用的分段线性插值。每种 420 × 350 的标本都可以共用同一条 Rive 运动曲线。源文件变更后请重跑对应的烘焙脚本并重建手账材质。

## 旅行地图与关卡结算

[Chapters](Chapters) 包含两块 128 × 128 的 Rive 画板。画板各有一条 40 帧/秒的时间轴，单次播放 0.8 秒。两段动画合用一张 [T_ChapterMotion.png](T_ChapterMotion.png) 透明图集，尺寸为 1024 × 1024，每行 8 格。按行从左到右读取，播完保留末帧。

| 源画板 | 格子编号 | 动效 |
| --- | --- | --- |
| [Locator](Chapters/Locator.rml) | 0–31 | 猫爪跳到地图编号上方。朱红蜡笔从爪印旁顺时针画出选中圈，纸边和金星随笔尖依次出现。中心直径 54 像素的区域保持透明，以便显示关卡编号。 |
| [Laurel](Chapters/Laurel.rml) | 32–63 | 金色星星贴纸带着旋转落下，触纸时压扁、回弹，周围迸出彩色笔触和星光。结算时按获得的星数依次播放。 |

使用与前两节相同的 Rive CLI 和 Node.js 环境，在工程根目录下运行以下命令。

~~~powershell
rive Tools/rive/Chapters --verify
rive inspect Tools/rive/Chapters --json
node Tools/rive/chapters.cjs
~~~

如果 CLI 未加入 PATH，可以直接传入它的位置，例如 `node Tools/rive/chapters.cjs Saved/RiveWork/rive.exe`。[烘焙脚本](chapters.cjs) 在 `Saved/RiveWork/ChapterBake` 中复制画板，交给 Rive CLI 以 256 × 256 渲染黑底、白底两套帧。恢复透明度并缩小后，脚本会逐帧检查图块边缘、编号留白和起止帧。重绘后需用 `trail_materials.py -UIOnly -ArtUpdate` 在 UE 中重新导入。

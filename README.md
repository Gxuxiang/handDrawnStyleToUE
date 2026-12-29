# 风铃溪 · 扑蝶小径

在 UE 5.9 的手绘草地上，操控一只系着蓝领巾的小橘猫，从钟楼沿着花径跑到野餐地，再穿过邮局旁的木桥，追到风车下。沿途有 6 只蓝蝴蝶。

[手绘流程详解](HandPainted-UE5.md) · [小猫扑蝶](Preview/Pounce.png) · [通关画面](Preview/Win.png) · [溪畔邮局微风实录](Preview/Breeze.mp4)

![扑蝶小径的 UE 实机截图](Preview/Trail.png)

## 开始游戏

1. Windows 上安装 UE 5.9，取得整个仓库，包括 `Content` 中的二进制资源。工程已包含原生蓝图、网格、贴图和地图，运行不需要 Python 或 C++ 编译。
2. 双击 **PlayCat.cmd** 或打开 **TestGame.uproject** 后按 **Alt + P**。启动脚本默认使用 `D:\EPIC\UE_5.9\Engine\Binaries\Win64`，也可把环境变量 `UEBIN` 设为自己的 UE 可执行文件所在目录。首次加载要等待着色器编译。
3. 单击游戏窗口获得焦点。顺着黄色箭头移动，看到“靠近了”时按空格。蝴蝶在飞，扑空后可以再试。计时从第一次移动或扑跃开始，没有倒计时。第六次命中后用时定格，按 R 重玩。

| 按键 | 动作 |
| --- | --- |
| WASD 或方向键 | 上下左右走动，可斜向移动。过河时走木桥 |
| 空格 | 扑跃。近距离会自动朝蝴蝶起跳 |
| R | 随时回到钟楼，清空进度和用时 |
| N / F | 分别切换日夜和降雪 |
| Esc / Alt + F4 | 分别退出编辑器试玩和独立窗口 |

## 游戏资源

- 默认关卡 `/Game/Trail/Maps/L_ButterflyTrail`，可行走横向跨度 65.8 米。原版邮差地图仍可从 **PlayDemo.cmd** 启动。
- `/Game/Trail/BP_Kitten` 管理相机、移动、扑跃判定和收集进度。目标按顺序出现。调整路线时修改 `Tools/catpawn.py` 的 `TARGETS`，调整按键、速度、过桥限制和判定时机时查看 `Tools/Chase.dsl`。
- `M_TrailInk` 将中文界面叠在画面上，`MPC_Chase` 传递方向、用时和计数。地图中两岸草地使用 Trail 目录里的材质和 `T_TrailRoots`。关卡共享 Meadow 目录里的建筑、风场和天气资源，请一起保留。
- 这是本地单人小游戏，使用固定俯角。没有跨局存档、音轨和独立打包的 exe。关卡重建和验证见[流程文档第 11 节](HandPainted-UE5.md)。

## 原版场景 · 溪畔邮局



[微风实机视频](Preview/Breeze.mp4) · [白天实机](Preview/Day.png) · [走上木桥](Preview/Bridge.png) · [邮局外景](Preview/Posthouse.png) · [雪夜实机](Preview/SnowNight.png) · [上一版同机位](Preview/BeforeAtlas.png) · [植被修改前](Preview/BeforeBreeze.png) · [初版](Preview/Before.png)

### 邮差操作

- 双击 **PlayDemo.cmd** 可直接用本机 UE 5.9 运行游戏窗口。第一次启动需要等待着色器和缓存加载。单击窗口获得键盘焦点，按 Alt + F4 退出。
- 双击 **OpenEditor.cmd** 后在内容浏览器打开 Meadow/Maps/L_Bramblebrook。点击编辑器工具栏上的播放按钮，或按 Alt + P 进入游戏视角，Esc 返回编辑器。
- 两个入口都指向 `D:\EPIC\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe`。如果迁移到另外一台机器，可在 UE 5.9 中选择 TestGame.uproject。

| 按键 | 动作 |
| --- | --- |
| W A S D 或方向键 | 行走。初始位置向右直走即可过桥 |
| N | 在白天与夜晚之间渐变，窗户、路牌和桥灯随夜色变亮 |
| F | 切换降雪与积雪，再按一次融雪。可以与夜景叠加 |

## 关卡和资源

邮差地图为 `/Game/Meadow/Maps/L_Bramblebrook`。在大纲视图中按 Landscape、Planting、Post village、Player 和 Light and air 分组。主要模型有独立的静态网格资产，树木和花草按区域合批。场景使用厘米，UE 世界坐标 +X 朝画面上方，+Y 朝右。

- **BP_Courier** 控制小邮差行走、独立脚步、转向、桥面高度和跟随相机。MeadowCamera 使用 32.4° 正交俯角，宽度 1850 cm。编辑器视口保留方便搭建的透视视角。
- **M_Meadow** 和 **M_Grass** 使用同一个世界坐标配色函数。草根从地面颜色开始，向草尖逐渐转入草叶颜色。**T_Planting** 记录草丛、灌木和树根周围的密度，控制地面的深浅。移动大片植被时需同步更新这张遮罩。
- **M_Canopy** 在整个树冠尺度计算明暗，叶团保留局部起伏。边缘由带遮罩的笔触面片形成。叶片顶点色 R 表示亮度，G 区分树种和灌木，B 用于积雪朝向。A 控制风摆。树干保留普通颜色。
- **M_Gouache** 挂在关卡的 Afternoon grade 后处理体积上。Tooth 控制边缘起伏，Strength 控制局部色块的合并程度，Mist 控制上方的暖光薄雾。夜景会自动减弱暖光。可在体积的后处理材质列表中把权重改为零，对比原始材质。
- **M_Stream** 通过双层扭曲纹理、边沿泡沫和流动亮点绘制溪流。**M_Motes** 与 **M_Snowfall** 通过材质顶点偏移绘制漂浮光点和雪花。
- **MPC_Valley** 提供夜色、雪量和双脚接触数据。左右鞋附近的草叶会下压并在脚离开时恢复。投影与材质配色共同塑造体积，灯光暖色范围和昼夜变化主要由材质控制。

## 建筑手绘图集

邮局、钟楼和邮局招牌使用 `M_Atelier`。AI 生成的[手绘原图](Tools/art/T_Atelier.png)已导入为 `/Game/Meadow/Textures/T_Atelier`，随项目保存。UE 从静态网格的 UV0 采样这张 sRGB 图集。两个屋坡分别展开，局部的曲率和起伏由几何形状决定。

| 图集位置 | 贴图与用途 |
| --- | --- |
| 左上 | 陶瓦。行列沿着屋脊到屋檐的方向铺开 |
| 右上 | 掉灰的石灰墙面。正立面和山墙沿用同一投影 |
| 左下 | 旧木。按每根木梁自身的长边排列木纹 |
| 右下 | 剥落的蓝绿漆。门板从左到右共用完整纹理 |

要更换图集，可在 `M_Atelier` 的材质实例里指定 `Hand painted atlas`，新图沿用四等分的布局。调低 `Atlas blend` 可以对比底层着色。UV0 为负值的五金、玻璃与藤叶继续使用原来的着色。建筑不需要联网或在运行时调用图像生成服务。

## 微风与笔触

在内容浏览器里打开 `/Game/Meadow/Materials/MPC_Breeze`。启用编辑器视口的实时显示后，调整下列标量默认值可以观察同一阵风经过河岸、草地、树冠和屋檐藤叶的效果。动效是材质对顶点的实时偏移，场景以世界坐标计算每个位置感受到风的时刻。

| 标量 | 默认值 | 作用 |
| --- | --- | --- |
| WindStrength | 1 | 风力系数。设为 0 可观察静止的草木，水流和脚步互动继续运行 |
| SpeedCM | 345 | 风沿画面横向移动的速度，单位为厘米每秒 |
| GustSpacingCM | 1730 | 两阵风之间的基准距离，每阵在局部有所变化 |
| CrossSlope | 0.34 | 风向沿场景纵深方向的分量 |

`M_Grass` 的叶片有多段几何，根部权重为零。风过时草尖弯曲、压低，随后回弹。`M_Canopy` 的外缘叶片先动，主体稍后跟随，树干固定。积雪会压低摆幅。想单独调节一类植物，可改对应材质里的 `Bend cm` 和 `Gust lag`。

`M_Meadow` 和 `M_Grass` 中的 `Wave contrast` 默认均为 1.12，单独控制叠加的冷色暗边和暖色亮带。两边使用相同值可保持草根与地表连贯。设为 0 可以只保留原有的风场明暗和弯曲。风吹过小路时亮带会变淡，积雪会覆盖大部分草地颜色。建筑上只有带摆动权重的藤叶响应风，屋顶、灯和木架保持固定。

## 修改前须知

这是固定视角的户外场景。桥面高度、河道和部分道具边界由蓝图中的坐标限制控制，搬动桥或建筑时应一同修改。邮局没有室内区域，未设置任务或存档。当前模型和颜色均按此镜头制作，岸边花草的单面轮廓不适合超近距离观察。

本机的 Fab 模块缺失，因此项目描述文件里已对当前项目禁用 Fab。场景不依赖商店资源。MeadowStudy 目录是单独的材质练习，不影响本场景启动。

## 制作源文件

以下步骤只用于在**项目副本**中重建资源，可能覆盖同名资产，正常打开工程无需执行。

1. 外部 Python 安装 NumPy 和 Pillow 后运行 `Tools/art/generate.py`，在 Saved/Art 中产生几何数据，同时生成 `Tools/art/T_Planting.png`。artkit 的作者坐标系与 UE 的 X、Y 对调，导出时换轴。
2. 用 UE Python 命令行依次运行 `Tools/bake.py`、`Tools/collection.py`、`Tools/palette.py`、`Tools/pawn.py`、`Tools/place.py`。材质编译用 `-AllowCommandletRendering -RenderOffscreen`。全新项目添加资源时不传刷新参数。更新已有模型需传 `-RefreshMeshes`，重新布置已有地图的演示物体需传 `-Restage`。
3. 仅更新植被时，给 bake.py 传入 `-RefreshMeshes -PlantingOnly`，再给 palette.py 传入 `-RefreshPlanting -PlantingOnly`。单独运行 `Tools/grade.py` 可重新应用灯光和后处理。在已加载关卡的完整编辑器中执行 `Tools/frame.py` 可保存编辑视角。
4. 需要自动验证时，给邮差地图的游戏窗口额外传入 `-MeadowVerify`。这个测试模式会在西岸、桥中、东岸各截一张图并自动退出，结果在 Saved/Screenshots/WindowsEditor。额外传入 `-ValleyTwilight` 可从雪夜开始。正常启动不会触发自动测试。
5. 若要重新录制微风，给试玩命令添加 `-DumpMovie -benchmark -fps=30 -benchmarkseconds=12 -noscreenmessages`。使用安装了 OpenCV 和 NumPy 的 Windows Python 执行 `python Tools/reel.py --start 30 --frames 300 --out NewBreeze` 可将画面编码为无声 H.264 视频。此示例假设录制前截图目录中没有 MovieFrame 文件。若已有旧帧，请将原有帧数加到 start 上。编码脚本不影响游戏运行。

仅重建建筑时，先运行 `Tools/art/generate.py` 生成几何数据和对应的 .uv 文件，再给 bake.py 传入 `-RefreshMeshes -Atelier`。只更新建筑材质时，给 palette.py 传入 `-AtlasOnly`。若要一起更新草地和草叶材质，改用 `-Atelier`。

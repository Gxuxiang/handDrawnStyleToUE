# 在 UE5 中做出会随风流动的手绘场景

这份笔记以《溪畔邮局》和《风铃溪·扑蝶小径》为例，按制作顺序从白模讲到可运行关卡。使用 UE 5.9。项目已保存原生资源，阅读和试玩无需 Python。试玩扑蝶关卡前请按 [README 的配置步骤](README.md#首次配置猫咪资产) 导入第三方猫咪资源。文末的重建步骤会覆盖同名资源，只在工程副本里执行。

![溪畔邮局实机](Preview/Day.png)

[最初的模型效果](Preview/Before.png) · [换贴图前](Preview/BeforeAtlas.png) · [微风实机视频](Preview/Breeze.mp4) · [雪夜实机](Preview/SnowNight.png)

## 1　先定游戏镜头，再定模型精度

在空关卡放置 Pawn 和正交相机。场地单位为厘米。世界 +X 对应画面上方，+Y 对应右方，Z 是高度。美术脚本更习惯把向右写成 x、向远处写成 y，因而 `Tools/art/artkit.py` 导出时交换 x、y。制作新模型时只交换一次，位置和法线都要换。

| 项目 | 邮局 Demo 设置 | 如何判断是否合适 |
| --- | --- | --- |
| 相机 | 正交，Pitch −32.4°，Yaw 0°，宽 1850 cm | 检查窗户、桥面、脚下的路能否同时读出来 |
| 镜头距离 | 相对 X −2200、Z 1555，蓝图随角色修正位置 | 上桥时画面不应跟着桥拱上下跳 |
| 曝光 | 手动曝光，补偿 0，关闭物理相机曝光 | 走进树荫时远处亮区保持稳定 |
| 画面 | 16∶9，TAA，关闭运动模糊 | 看细花和叶缘是否拖影、抖动 |
| 光照 | 两盏可移动方向光，无烘焙光照，关闭 Lumen、虚拟阴影和 Nanite | 建立可预测的受光面和一组清楚的投影 |

1600 像素宽的画面里，1850 cm 对应每厘米约 0.865 像素。一个 3 cm 的笔触缩到屏幕只剩约 2.6 像素，垂直纵深方向还会压缩。先在游戏分辨率检查轮廓，再考虑加细节。编辑器自由视角用于搭建，最终判断以播放后的相机为准。

## 2　把构图分成几层

先放溪流、弧形木桥、邮局和钟楼四个大形。让角色的行动路线穿过画面中间亮区，远景用成组的树遮住地平线，近景树冠从下边缘进入。关掉花草再看一次，若桥和门已经难辨，先改位置和明度。

1. 地面由沿河岸拼接的条带构成。岸壁下沉，水面放在 Z = −21 cm，避免水面与地面重叠闪烁。
2. 河道、岸线泡沫和草地退让同时依赖中心线与半宽。源函数是 `artkit.river`，材质中有同一公式。移动河道后要同时调整桥、地面边界和可行走判断。
3. 木桥的板面高度使用抛物线。邮局蓝图中的桥面高程取 `max(0,38−30×(横向位置/215)²)`，避免角色悬空。
4. 在主路边种疏草，在岸边和林缘种密草。留出几块安静的区域作为亮带和移动目标的背景。远景可以合批，人物、会转动的部件和可交互物单独保留。

## 3　网格、颜色和 UV 的约定

本项目先用外部 Python 生成几何，再用 UE 的 Geometry Script 保存成静态网格。手工建模也可以沿用这些通道。三角面要有正确绕序，尽量避免共面重叠。不要在导入后无条件重算法线。

| 资产 | 顶点色 RGB | 顶点色 A | UV0 |
| --- | --- | --- | --- |
| 草与花 | 草尖颜色、花瓣色与根部色 | 根部为 0，叶尖接近 0.94 | 主要使用世界坐标 |
| 树叶 | R 为树冠明暗，G 区分针叶、阔叶和灌木，B 表示积雪朝向 | 植物摆动权重 | 核心为零，边缘笔刷卡片使用相对中心的坐标 |
| 木屋与钟楼 | 局部染色及材质识别 | 固定件为 0，藤叶渐变，灯光保留 1 | 手绘图集，负值区域沿用顶点色 |
| 普通道具 | 以十六进制颜色写入 | 最高值作为发光标记 | 通过世界位置叠加笔触 |

`artkit.tri` 将坐标、法线和 RGBA 按 `<6f4B` 写入缓冲区。普通摆动权重最多写成 240，发光标记为 255。材质中草叶权重乘 1.0625 恢复到 0～1。普通道具顶点色会用约 2.16 的指数转入线性空间，树叶中的明暗数据直接读取。不要把数值遮罩当作颜色再次校正。

## 4　从 AI 原画到可以贴上网格的图集

[打开原始图集](Tools/art/T_Atelier.png) · [查看建筑效果](Preview/Posthouse.png)

生成时要求正视、等分、无留白、无文字、无透视和均匀漫射光。画面需要画出笔刷本身的明暗，避免整幅图带固定的太阳投影。可参考下面的描述。

> 一张正方形水粉画游戏材质图集，横竖各二等分，无边框。左上是横向错开的红陶瓦，弧形下缘、苔斑、碎裂和暖色干刷。右上是奶油色石灰墙，边缘露出旧砖。左下是横向旧木梁，木纹顺着长边。右下是纵向蓝绿色剥漆门板。用大色块塑形，保留几处清楚的笔锋。

在内容浏览器导入 PNG，勾选 sRGB，使用默认颜色压缩。本例的 `T_Atelier` 源图是 1254×1254，UE 纹理资源使用 Stretch To Power Of Two。让每块 UV 离图集分界留一点余量，缩小时检查相邻象限串色。

- 屋面沿屋脊到屋檐展开，整片坡面连续采样。模型负责外轮廓、弯曲和瓦脊，画里的瓦片负责内部排列。
- 灰泥墙的矩形和三角山墙共用同一个立面投影。每根木梁单独判断长边，倾斜的撑木也要顺纹。
- 门板按整扇门的宽度取样。把整幅图贴在每条木板上会造成密集重复。
- 在 `M_Atelier` 中用 Texture Object Parameter 传入图集。用 UV 判断区域，分区域调色，再用 `Atlas blend` 与原有底色插值。窗灯、金属和叶片的 UV 为负，绕开图集。
- 让屋脊略微下垂，两侧檐口略有高低，烟囱底座贴合斜坡。变形要同时作用于屋顶、饰条、窗框和墙体，否则接缝会裂开。参考 `Tools/bake.py` 的 silhouette。

## 5　让草地和草叶长在同一片颜色上

先做地表，再做草叶。地表函数见 `Tools/palette.py` 的 ground。它同时编译到 `M_Meadow` 和 `M_Grass`。两者都使用排除顶点偏移的世界坐标，让风吹过时纹理不会沿草叶滑动。

| 输入 | 用途 | 导入方式 |
| --- | --- | --- |
| T_FieldNoise | 大色块、色块边缘的断续和水纹 | Masks，关闭 sRGB |
| T_LeafStrokes | 有方向的叶形笔触 | Masks，关闭 sRGB |
| T_Planting | 根据草丛、树根和灌木位置生成的密度值 | Masks，关闭 sRGB |

地面先用不同频率的噪声求明度，再在暗青、鼠尾草绿、黄绿和暖黄之间分段插值。每段保留宽缓坡和一小段明显转折。路面按距路径中心的距离逐渐变暖，叠加干笔打散边缘。种植密度遮罩在根部形成柔和的接触色。它的原始投影范围是中心 4096 cm，扩大地图时要给新区域定义取样范围，避免把中心树影重复到远方。

草叶按扇形小组种植。每片草从根部、宽肩、中上段到尖端形成多段轮廓，左右边不完全对称。只用一个三角形时，顶点变形只能拉斜整片草。用下列思路在着色时连接根部和草尖。

~~~hlsl
float h = smoothstep(1.0, 15.0, Pos.z);
float3 leaf = lerp(groundColor, tipColor, h * (0.66 + 0.19 * value));
~~~

这是平地版本。若使用有高差的 Landscape，应改用相对草根高度或专门的顶点权重。草片开启双面，使用世界朝上的统一法线并处理 TwoSidedSign，避免背面发黑。让大片细草不投单独的动态阴影，将体积交给底色、树影和草尖层次。

## 6　树冠先共享明暗，再画轮廓

在 `Tools/art/flora.py` 中，先在枝干上放数个不规则树团。为整棵树定义共同中心与半径。用顶点相对于共同中心的位置决定大部分亮度，再保留少量当前叶团法线和局部起伏。这样两个叶团相交时仍像一整片受光面。

在外缘放置大小、角度不一的叶片卡。卡片继承母体颜色、积雪朝向和风权重。将 UV 从中心向外展开，用径向距离、叶形笔触和两档噪声切出边缘。核心实体保持不透明。用 Masked 材质，避免半透明层排序。检查树底是否形成一圈黑边，树顶是否亮成一整块白色，卡片是否脱离母体。

固定相机下，叶片投影可使用 `float2(Pos.y,-0.536*Pos.x-0.844*Pos.z)`，系数来自 32.4° 俯角。改镜头时要一起改投影和卡片方向。

## 7　让同一阵风经过水岸、草地和树梢

打开 `MPC_Breeze`，在实时视口里观察。WindStrength 默认 1，SpeedCM 345 cm/s，GustSpacingCM 1730 cm，CrossSlope 0.34。单看间距与速度，约五秒一阵，实际还会受空间扰动影响。

1. 把世界位置投影到风向，在投影距离上加缓慢的弯曲项。用时间乘速度得到风走过的距离。两者相减得到行进的相位。
2. 取不同相位的余弦并对正值做幂运算，得到窄暗边、宽亮带和拖尾。参考实现使用了 29、10、46 次幂塑造前沿和高光。
3. 草地和草叶的颜色都叠加同一条亮带。按叶形遮罩破坏规则边缘，经过道路时衰减。两种材质的 Wave contrast 默认均为 1.12。先一起改为 0 做对照，再逐步提高。
4. World Position Offset 让叶尖沿风向倾倒，垂直方向适当降低。草根权重为零。前沿抵达后增加短暂反向回弹，叠加不完全同步的高频抖动。
5. 水面响应提前约 0.16 秒。草片延迟约 0.086 秒。树冠主体延迟约 0.45 秒，叶团卡片比主体稍早。雪量增大时摆幅下降。运动幅度用 Bend cm 调，明暗对比用 Wave contrast 调。
6. 角色每帧将脚掌位置与接触权重写入 `MPC_Valley` 的 LeftBoot、RightBoot。材质按脚掌到顶点的距离求 6～28 cm 的衰减，将草尖向外并向下压。离地时减少接触权重，避免在跳跃过程中压出一条痕迹。

## 8　水面、日夜与后处理

水面使用两层移动速度不同的噪声。让一层扰动另一层的采样位置，再用岸线距离控制浅色带和白沫。小面积高光按单元格随机相位闪烁。将风场的局部明暗加入这组底色。岸边石块可以盖住部分几何边界。

`MPC_Valley` 的 Night 和 Snow 是插值后的实际值。N 和 F 改变目标，Tick 使用 FInterpTo 过渡。夜间逐渐换成冷色，门口、桥头与路牌附近有暖光池。灯窗走发光通道。积雪根据坡度和噪声分片出现，草片单独处理双面和高度。移动灯具后，记得更新 `sky_tint` 中对应的光池位置。

主光俯角 −33°、偏航 −115°，强度 4.32，光源角 6.2°。冷色补光强度 0.54，不投影。后处理体积 Afternoon grade 覆盖全场。在色调映射后，`M_Gouache` 对像素附近四个方向分别求均值和方差，优先融合变化小的区域，再加入很轻的纸纹偏移及画面上方的暖色空气感。Tooth、Strength、Mist 分别影响笔触边缘、局部融合和薄雾。

先移除后处理权重观察原始明暗。轮廓和大色块成立后再开回去。过强的滤镜会抹掉猫的眼睛、蝴蝶触角和窗框。GPU 成本较高时先减少邻域采样或降低后处理分辨率，再检查双面植被的过度绘制。

## 9　按什么顺序重建

项目用 `Tools` 存源文件，`Content` 保存已生成的 UE 资产。以下顺序用于理解依赖关系。仅修改配色时无需重建模型。生成脚本写入的是资源，游玩时不运行 Python。

| 顺序 | 文件 | 产物和注意事项 |
| --- | --- | --- |
| 1 | MeadowStudy/make_masks.py | 外部 Python、NumPy 与 Pillow 生成基础线性遮罩 |
| 2 | Tools/art/generate.py | 调用地形、村庄、邮差和植被脚本，写入 Saved/Art 及 T_Planting |
| 3 | Tools/bake.py | UE Python 通过 Geometry Script 建网格。更新已有资产需 -RefreshMeshes |
| 4 | Tools/collection.py、Tools/palette.py | 参数集合、纹理、材质和材质分配。重新导入密度图使用 -RefreshPlanting |
| 5 | Tools/pawn.py | 创建可玩邮差、相机和蓝图事件 |
| 6 | Tools/place.py、Tools/grade.py、Tools/finish.py | 摆放邮局关卡和灯光。place 会调用后两者。-Restage 会重新生成带演示标签的对象 |

下面示例仅在副本中更新建筑和草地材质。请先关闭正在编辑同一资源的编辑器。将 PowerShell 当前目录切换到项目根目录。

~~~powershell
$editor = 'D:\EPIC\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = (Resolve-Path .\TestGame.uproject).Path
$source = (Resolve-Path .\Tools\palette.py).Path
& $editor $project -run=pythonscript "-script=$source" -Atelier -AllowCommandletRendering -RenderOffscreen -Unattended -NoSound -nop4
~~~

## 10　用实机画面验收

| 现象 | 优先检查 |
| --- | --- |
| 一块块球状树叶 | 共享树冠中心、整体光照权重和轮廓卡片颜色 |
| 草根一圈深色 | 世界坐标是否一致、双面法线、底色采样、独立投影 |
| 风像扫描线 | 降低 Wave contrast，增大横向扰动并检查笔触遮罩 |
| 屋顶碎成三角形 | 重新导出 UV0，确认网格和 .uv 来自同一批次 |
| 雪花或树梢在画面边缘消失 | 动态偏移可能超出包围盒，适当扩大 Bounds Scale |
| 角色移动时整屏涂抹 | 分别关闭动态模糊、后处理材质和高频风摆定位原因 |
| 首次启动材质发黑 | 等待着色器编译，检查日志中的 Failed to compile 和实际材质槽 |

最后固定机位录一段 10 秒视频，在两岸选几处相同尺寸的草地，并选静止窗框作对照。逐帧取每块区域的平均亮度，用第 95 与第 5 百分位之差表示变化范围。若所有区块同时变亮，应排查曝光。若峰值依次经过不同草地而窗框基本稳定，风场传播才清楚。最后分别在白天、雪夜以及角色运动中复核一次。

## 11　把画面扩展成可玩的扑蝶小径

![从钟楼出发](Preview/Trail.png)

### 空间与构图

把原版邮差能走的 UE 世界 Y 范围从 −725～720 cm 扩展成 −3290～3290 cm。小猫可以沿溪流两岸在纵深方向活动，每到桥头，可行走区域收窄至世界 X 的 ±68 cm。把六个追逐点按从近到远、折返过桥、最后到风车的顺序布置。第一个目标就在镜头内，玩家可以先学扑跃再认路。野餐地用红白格毯和彩旗定位，风车田用旋转叶片和黄色向日葵定位。主要景物放在活动区的远侧，避免树冠盖住小猫。

小猫使用透视相机，俯角 32.4°，水平视场角约 47.54°。镜头距跟随点 1680 cm，经过该点且平行于屏幕的平面宽 1480 cm。前景石头会显得更大，远处的栅栏和彩旗会显得更小。相机平滑跟随支撑面。跳跃时 Pawn 走真实三维抛物线，Heading 抵消动画已有的垂直位移。起跳和着陆时镜头不会追逐每一帧的飞行高度。

在 `Tools/tabby.py` 调整镜头距离、俯角和取景宽度。水平视场角由 `2 × atan(宽度 / (2 × 距离))` 换算成度数。瞄准时，`MPC_Chase` 的 `Progress.w`、`Guide.w`、`Trajectory.x` 分别保存小猫的世界 X、Y、Z，`Sight.xyz` 保存蝴蝶的世界位置。`Tools/trail_materials.py` 先在三维空间计算每一段虚线的端点，再用当前相机矩阵投影到手账界面。调整镜头后，在平地和屋顶各试一次，检查金圈、虚线终点和落点标记是否对齐。

### 扩图时保持材质连贯

- 按东西岸各四段生成树与草，留出两岸的交通过道。`Tools/art/trail.py` 里的 `plant()` 收集根部落点并输出 `T_TrailRoots`。如果只扩大草坪模型却仍用原版密度图，邮局旁的树影会在外圈重复。
- `Tools/trail_materials.py` 为新地图单独生成 `M_Meadow` 和 `M_Grass`。两者把根部图的世界覆盖宽度从 4096 改成 10240 cm，重新生成密度图时让生成端覆盖范围与材质分母保持一致。场景噪声和风的波长沿用原值，保持草叶笔触尺寸和阵风速度。
- 风车的旋转部分独立成 `SM_WindBlades`，原点就是轮毂。蓝图把轮毂锁在世界坐标 (530, 2460, 242)，每秒转动 27°。调风车位置时同时修改轮毂和塔身。
- 当前小猫使用第 12 节的绒毛材质。蝴蝶用 `M_Enamel` 显示顶点绘色，翅缘的深色和亮色斑点让暖色翅膀在黄草地上也能辨认。界面在手绘后处理完成后叠加，字形与按键图标不会被纸纹扭曲。

### 追逐如何运作

1. 经典路线中，`Tools/catpawn.py` 将 `TARGETS` 里的六组 UE 世界坐标写入蓝图。`Tools/flight.py` 为每种蝴蝶定义独立的轨迹和扑中范围。两片翅膀绕身体反向转动。导航按镜头投影压缩纵深分量，隔河时先指向桥面。
2. 根据按键选择走、跑或潜行。地面移动、蓄力和攻击的输入分别处理。蓄力阶段允许原地瞄准，松开后锁定方向和距离。具体参数见第 13 节。
3. 近身左右爪与飞扑各有独立判定时段。每次出手至多得一分。第六次命中冻结计时，R 恢复出生位置并清空本局计分，图鉴单独保存。
4. `MPC_Chase.Progress` 的 RGB 分别传递命中数、秒数、提示状态。`Guide` 的前两通道传递方向，第三通道控制 HUD 可见性和蓄力进度。`M_TrailInk` 用这些值从 `T_TrailUI` 截取图标、数字和中文提示。界面按 16∶9 设计，计时面板最多显示 999 秒。

[扑中瞬间](Preview/Pounce.png) · [终点结算](Preview/Win.png)

### 重建与回归测试

已有这份仓库时可直接玩。只想调整动作时，改 `Chase.dsl` 或 `catpawn.py` 并重跑下方的 catpawn 命令即可，它会重写蓝图事件图中的同名事件。全量重建请先在工程副本中按第 9 节准备好 Meadow 资产。外部 Python 需要 NumPy 与 Pillow，生成中文图集的脚本使用 Windows 微软雅黑粗体。关闭占用副本的 UE 编辑器，再在副本根目录运行以下 PowerShell。

~~~powershell
$editor = 'D:\EPIC\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = (Resolve-Path .\TestGame.uproject).Path
function Invoke-TrailBuild([string]$scriptName, [string[]]$flags) {
    $source = (Resolve-Path ".\Tools\$scriptName.py").Path
    & $editor $project -run=pythonscript "-script=$source" -Unattended -NoSound -nop4 @flags
    if ($LASTEXITCODE -ne 0) { throw "$scriptName failed" }
}
python .\Tools\art\trail.py
python .\Tools\art\scoreboard.py
python .\Tools\art\species.py
python .\Tools\art\album.py
python .\Tools\art\chapter_props.py
python .\Tools\art\chapters.py
Invoke-TrailBuild bake_species @('-Garden','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild bake_species @('-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild bake @('-Trail','-RefreshMeshes','-NullRHI')
Invoke-TrailBuild trail_materials @('-ArtUpdate','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild catpawn @('-NullRHI')
Invoke-TrailBuild trail_stage @('-Restage','-AllowCommandletRendering','-RenderOffscreen')
~~~

`-Restage` 会移除并重建带 ButterflyTrail 标签的演示对象。手动布置的物体不要沿用这个标签。只改 UI 时，按需要重画 scoreboard 或 album 图集后在材质步骤额外传入 `-UIOnly` 即可。

以下两次测试使用经典六蝶路线并自动退出。第一轮以模拟按键测试短扑、蓄力、撞石、撞钟楼、惊飞和重开。第二轮让小猫自动追踪目标，检查完整路线。查看 `Saved/Logs` 日志，第二轮应出现六条 `TRAIL CAUGHT` 和一条 `TRAIL WON`，随后出现 `TRAIL RESET`。在 `Saved/Screenshots/WindowsEditor` 里检查计分、提示和重开后的画面。正常游玩无需这些参数。

~~~powershell
$gameArgs = @('-game','-RenderOffscreen','-windowed','-ResX=1600','-ResY=900',
              '-NoSound','-Unattended','-benchmark','-fps=30','-benchmarkseconds=44',
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
& $editor $project @gameArgs -TrailKeys -log=TrailKeys.log
& $editor $project @gameArgs -TrailTest -log=TrailTest.log
~~~

## 12　橘白猫的手绘绒毛与骨骼动作

本机工程使用已导入的 Stylized Fantasy Creatures Bundle。`SK_Cat`、`SKEL_Cat`、`T_Cat_Rd_D` 和动画序列均保留在原包内。新增资源在 `/Game/Trail/Tabby`，玩家仍为 `BP_Kitten`。仓库只提供项目自制的动画蓝图和材质等内容，原包需要自行导入。

[同机位无风](Preview/TabbyCalm.png) · [阵风经过](Preview/TabbyGust.png)

### 从原画色到短绒轮廓

1. 用 `M_TabbyGouache` 采样猫的橘白花纹。UV 的左右两侧在相邻的整数分区，先用 `frac` 折回同一范围后再计算面部保护遮罩和笔触。若直接比较 UV 大小，一侧背部也可能被识别成口部区域。
2. 用场景已有的 `T_FieldNoise` 和 `T_LeafStrokes` 打散大块明暗，亮侧加蜂蜜色笔触，暗侧加冷紫色。眼球区域保留绿色并单独强化深色瞳孔和白色高光。毛层避开眼球、眼周、胡须、口鼻及耳内。后处理在角色附近减少屏幕像素扭曲，防止细小五官在远景糊成一块。
3. 最底层为正常蒙皮模型。`Tuft01` 到 `Tuft06` 使用同一个骨骼网格，通过 `SetLeaderPoseComponent` 共享 Tabby 的骨骼变换。材质实例的 `Shell` 从 1/6 到 1。`Opacity Mask` 随层数逐渐收紧，同一簇笔触从根到尖逐渐稀疏。只有底层投影，避免多层暗边。该方法仍会增加网格绘制和遮罩开销，批量放置猫时需另做远距离简化。
4. 根据绑定姿态下的位置控制毛长。爪尖贴地，腿部短，肩背、胸口和尾部更蓬松。`World Position Offset` 先沿蒙皮法线偏移，再把来自 `MPC_Breeze` 的风投影到毛发表面。侧向偏转随 `Shell` 的平方增加，毛根位置保持固定。风峰、亮边和草地引用 `Tools/palette.py` 中同一段 `wave`，雪天减小摆动。

| 参数 | 默认 | 用途 |
| --- | --- | --- |
| Fur length cm | 6.2 | 绒毛基础长度，实际长度还受身体分区及噪声调制 |
| Wind bend | 1.33 | 猫毛受风幅度，调零可单独关闭偏转 |
| Gust lag | 0.095 | 毛层响应的时间延迟，单位为秒 |
| Brush contrast | 0.88 | 橘白底色上的笔触强弱 |
| MPC_Breeze.WindStrength | 1 | 草木与猫毛共用的风强，调零同时关闭阵风明暗和偏移 |

### 动作和镜头

`ABP_Tabby` 混合资产包的 `A_Cat_idle`、`A_Cat_Idle01`、`A_Cat_Walk_Forward`、`A_Cat_Run_Forward`、左右挥爪、眩晕、`A_Cat_Jump_Start` 和 `A_Cat_Jump_End`。静止约四秒会进入坐下整理毛发的动作。起跳和落地序列自带骨盆高度，使用 Sequence Evaluator 将播放时间映射到扑蝶计时，并让落地缓冲延续约 0.16 秒。禁用原来整组模型额外上移的逻辑以免重复升高。朝向、平面位移和命中判定仍由玩家蓝图负责。

按住 **C** 可观察近景，跟随点处的取景宽度从 1480 收至 475 cm，俯角从 32.4° 降至 16.5°，游戏 UI 暂时隐藏。松开恢复，游戏不会暂停。

### 在已有素材的本地副本中重建

需要先导入上述资产包并保持 `/Game/StylizedCreaturesBundle` 路径。使用第 11 节的 PowerShell 函数，依次执行以下步骤。仅调毛色和毛长时只需要第二步。仅调动画混合时可只执行第一步。

~~~powershell
Invoke-TrailBuild tabby_anim @('-NullRHI')
Invoke-TrailBuild tabby_coat @('-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild trail_materials @('-UIOnly','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild catpawn @('-NullRHI')
~~~

在测试命令中使用 `-TabbyPortrait` 可以模拟按住 C 并在固定时间截图。再用相同帧率加 `-StillAir` 对比同一姿势的毛尖位置，观察背部、尾巴和脸颊边缘。`-TrailKeys` 和 `-TrailTest` 仍可验证扑蝶玩法。

## 13　从按键到扑蝶判定

[蓄力画面](Preview/HuntCharge.png) · [撞晕画面](Preview/HuntStun.png) · [UE 游戏实录](Preview/Hunt.mp4)

### 步态与攻击

当前版本的 `Tools/Chase.dsl` 管理输入、计时和判定，`Tools/tabby.py` 把各状态写到 `ABP_Tabby`。`Tools/tabby_anim.py` 负责生成动画图。跑、走、潜行和休息之间用独立的混合权重切换。走路基础速度 166 cm/s，按住 Shift 加速至 442 cm/s。按住 Ctrl 压低身体潜行，速度为 89 cm/s，松开退出潜行。Ctrl 优先于 Shift。靠近蝴蝶时保持玩家选择的步态，拍击和飞扑的命中判定都不检查 Ctrl。潜行使用慢放的前行与起跳准备姿势混合。停止操作约四秒后小猫休息。

按下空格时先检查行动锁定和恢复时间。按住后小猫留在原地。WASD 或方向键给出目标朝向，`Chase.dsl` 用当前方向与目标方向的叉积和点积求最短转角。每次按下或更换方向，转速在 0.25 秒内从 45°/秒提升到 180°/秒。松开方向键后停止更新角度，蓄力继续。接近地图边缘时，沿瞄准方向截短距离，避免落点贴着边界滑动。松开空格时保留上一帧朝向，起跳后需要改变方向输入才会触发空中微调。蓄力条显示力度，地面圆圈预览无阻挡时的落点。放开时只选择一种动作。

- **挥爪**　蝴蝶低飞、水平距离小于 104 cm 且按住不足 0.225 秒时，小猫转向蝴蝶，交替使用左右爪。两个 0.7667 秒的动画映射到半秒内。左爪在动作约 0.156～0.298 秒判定，右爪约 0.183～0.298 秒。判定时再次检查距离、方向和蝴蝶是否已飞高。
- **飞扑**　其他情况下，位移为 `102 + 322 × clamp(按住秒数 / 1.12, 0, 1)` cm。松开时锁定方向和位移，在 0.52 秒内走完整段，末帧只消耗剩余时间。起跳约 0.115 秒后，在小猫中心前方 27 cm、脚底上方 48 cm 的位置检查蝴蝶，水平和竖直容差由品种决定，详见第 14 节。跳得过远或起跳太晚都会扑空。每次出手只能得一分。
- **蝴蝶反应**　六个目标的飞行周期逐步缩短。冲刺进入对应的警戒范围会惊飞蝴蝶。近处扑空也会惊动它，短时间内它会侧飞并抬高。等蝴蝶回落再拍，或者提前瞄准下一个落点。
- **撞击**　`Tools/art/hunt_rocks.py` 记录 11 处苔石的中心与半径，生成地景和角色移动边界时使用同一组数字。`Tools/hunt.py` 按两个轴分别计算可行位置。碰到石头和钟楼、邮局、风车塔基的阻挡范围时，未命中的飞扑会中止，小猫反弹并进入 1.35 秒的眩晕，头上出现旋转星星。普通移动和河岸限位不触发眩晕。阻挡范围为固定二维近似，移动建筑后需要同步更新。飞扑时记录最近的安全支撑位置。撞击会中断抛物线，小猫用 0.12 秒退回障碍外侧，同时受重力下落。阻挡水平移动的高台不会暂停垂直下落。撞击不会触发连跳奖励。

### 从场景道具到可行走的瓦面

`Tools/catpawn.py` 的 `TARGETS` 记录六只蝴蝶的基准高度，依次为 60、170、267、311、462、545 cm。前两只可以在地面完成，后四只分别需要至少 67、105、265、342 cm 高的起跳面。飞扑判定同时检查起跳高度、当前爪尖位置和蝴蝶高度。这样玩家需要寻找高处，也能选择不同的起跳位置。

`Tools/hunt.py` 的 `surface(x,y)` 同时计算准星落点和脚下支撑面，使用 UE 世界坐标，X 正方向朝画面上方，Y 正方向向右。手绘关卡由成组静态网格构成，碰撞依据手工拟合的几何范围。移动建筑、调整栅栏或增加新摆件时要同步更新这些范围和 `route()` 的导航路标，再生成蓝图。

| 对象 | 支撑面与反馈 |
| --- | --- |
| 苔石 | 取 `Tools/art/hunt_rocks.py` 的 11 处石心，向苔面中心偏移。半径取石块的 83%，边缘略低于中心 |
| 栅栏 | 保留原场景 `SM_Fence` 的两个矮栏，野餐地的花藤围栏由 `ORCHARD` 共用位置参数。窄栏的落脚判定稍宽于木条 |
| 邮筒及招牌 | 小范围矩形，红色邮筒高 131 cm，招牌横梁高 196 cm |
| 钟楼和邮局 | 仿照 `village.tiled_roof` 的坡度与脊瓦建立连续高度。钟楼、邮局的屋脊分别在 Y = −425、465 cm。烟囱有单独的顶面 |

屋顶从横向距离计算归一化坡面坐标 `u = clamp(abs(Y − 屋脊Y) / 半宽, 0, 1)`。高度取 `基高 − 落差 × (u + 0.116 × sin(πu))`，靠近脊线时再叠加最高约 10 cm 的脊瓦厚度。角色根据朝向和坡面调节俯仰。走出檐口后用 3400 cm/s² 的下落加速度回到下层，保留低空撞击时的眩晕。

当玩家瞄准下一处引导落脚点且预测误差小于 65 cm 时，计算落点误差在当前瞄准方向上的投影，逐渐修正距离，保留玩家选定的角度。落脚后有 0.15 秒的站稳时间。平地可跳上高差 121 cm 以内的物体，站上道具后可上跳 150 cm。沿瓦面步行时按独立的高度差限制循坡移动。

### 抛物线与镜头

设飞行进度为 `u`，从 0 到 1。水平位置在起点和目标之间线性插值，高度为 `起点Z + 4 × 抬升量 × u × (1 − u) + (落点Z − 起点Z) × u²`。抬升量由蓄力决定，下跳时再补偿落差的 18.5%。`MPC_Chase.Trajectory` 把相对镜头的起点高度、落点高差、抬升量送给 `M_TrailInk`。它用同一条曲线投影出虚线。橘猫的跳跃动作自带骨盆升降，`Tools/tabby.py` 在 Heading 上抵消约 67 cm 的动画抬升，避免叠加到世界坐标上。

`MPC_Chase.Trajectory.w` 单独传递金色光圈的状态。0 表示隐藏，1 提示近身轻点空格，2 提示松开空格飞扑，3 提示在空中再次按空格伸爪。`M_TrailInk` 根据 `Sight` 把光圈画在蝴蝶周围。五关蓄力时用 `flock.forecast()` 沿品种轨迹向前取样。空中和屋顶目标取 0.34 秒后的运动位置，低飞目标取 0.48 秒。用这段位移估计相对速度，计算猫爪进入和离开水平捕捉范围的时刻，再检查这段时间内抛物线的最高点与最低点是否进入竖直捕捉范围。出手后逐帧检测实际接触，检查到落地当帧。蝴蝶改变位置或小猫途中撞到障碍都可能造成扑空。

普通镜头缓慢跟随支撑面高度的 56%，留出观察上下级和落点的空间。从第三只起命中时，`ShotLeft` 控制约 0.94 秒的推近、停留和拉回。镜头跟随飞行中的小猫，界面暂隐。飞扑碰撞触发 `ShakeLeft`，左右与上下使用不同频率，幅度在 0.30 秒内按剩余时间的平方衰减。两个镜头计时器都使用正常帧时间。

### 手账界面和 Rive 动画

`Tools/art/scoreboard.py` 用 2 倍分辨率绘制撕边纸、胶带、进度贴纸、怀表、蓄力条、22 条提示和结算明信片。`Tools/trail_materials.py` 通过后处理材质按当前状态采样 `T_TrailUI`。屏幕空间按 1600 × 900 换算，导航箭头和眩晕星星扣除角色相对镜头的实际高度差。

[可编辑的 Rive 工程](Tools/rive/README.md) 中，`Journal` 子项目包含 `Flutter.rml` 和 `Stamp.rml`，图鉴的 `Album` 子项目见第 14 节。Rive 官方 CLI 计算关键帧和状态机，在两种纯色背景上离线渲染，由 `bake.cjs` 恢复透明度并排成两张 8 × 8 的 RGBA 图集。每张 1024 × 1024，每格 128 × 128。UE 不需要插件。运行时不解析 `.riv`，也不会随 RML 修改自动更新。

- `Clock` 取两秒循环的小数进度，乘以 64 并向下取整，从 `T_JournalFlutter` 取出扇翅帧。
- 捕获时蓝图重置 `MPC_Chase.StampTime`。高空特写结束后再计时，约 0.75 秒从 0 走到 1。材质按进度取出 `T_JournalStamp` 的红圈与星芒，停在第 63 帧。这样特写不会挡住盖章。
- 修改动画时先按 Rive 文档重烘图集，再运行下方 `trail_materials` 命令。只改静态纸张时重画 `scoreboard` 后重新导入即可。

### 重建和测试

首次从零重建时也请执行第 15 节的花丛和手账资源步骤，再运行 `catpawn`。在工程副本中使用第 11 节的 PowerShell 函数。已导入橘白猫素材的工程可以按以下顺序更新。仅调整手感可只重跑 catpawn 步骤。

~~~powershell
python .\Tools\art\hunt_rocks.py
python .\Tools\art\scoreboard.py
python .\Tools\art\species.py
python .\Tools\art\album.py
python .\Tools\art\chapter_props.py
python .\Tools\art\chapters.py
Invoke-TrailBuild bake_species @('-Garden','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild bake_species @('-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild hunt_field @('-Trail','-Hunt','-RefreshMeshes','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild trail_materials @('-UIOnly','-ArtUpdate','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild tabby_anim @('-NullRHI')
Invoke-TrailBuild catpawn @('-NullRHI')
~~~

以第 11 节的 30 fps 固定步长启动。`-HuntLeap` 模拟按住 A 和空格后放开，检查飞扑命中。`-TrailKeys` 检查不同蓄力距离、撞晕、恢复、惊飞与重开。`-RoofKeys` 使用模拟键盘从出生点过桥，借助矮栅栏和邮筒登上邮局，再走下屋檐。`-TrailTest` 依次测试挥爪、平地飞扑、苔石、野餐地围栏、钟楼、过桥、邮筒和邮局屋脊，捕获六个目标后重开。测试会自动退出。普通启动不会自动控制小猫。

## 14　给每种蝴蝶留一页手账

[实机翻页和贴纸](Preview/FieldNotes.mp4) · [捕捉晴空闪蝶](Preview/SkyButterfly.png) · [金羽燕蝶标本](Preview/FieldNotes.png)

### 让现场和图鉴里的蝴蝶相互对应

`Tools/art/species.py` 用一套轮廓和斑纹数据同时生成左右翅网格与俯视插画。先用多边形勾出前翅、后翅、凹边和尾突，再画深色翅缘、翅脉和眼斑。网格保留翅根作为旋转轴，`Tools/bake_species.py` 将顶点色和三角形导入 `/Game/Trail/Meshes/SM_WingL01` 至 `SM_WingR06`。场景里只需要左右两个翅膀组件。命中时先保持当前品种，等特写结束、蝴蝶隐去时再换网格，避免镜头里突然变色。

六张 768 × 640 的插画保存在 `Tools/art/species/`。`Tools/art/album.py` 将每张图的透明轮廓向外扩出一圈米白纸边，合成 `T_AlbumSpecies`。书脊、纸页和标签来自 `T_AlbumBook`。`T_AlbumNotes` 放各页中文、轨迹线、星级、捕获建议和按键条。改名或修改线索时编辑 `FAUNA`，保持与 `TARGETS` 和 `PROFILE` 的顺序一致。

### 通过轨迹给玩家可观察的机会

在 `Tools/flight.py` 的 `motion()` 内用当前蝴蝶的飞行时间计算相位。每次捕获重置相位。基础轨迹叠加受惊时的侧移和抬升，翅膀另有独立的扇动频率和振幅。下表中的距离单位为 cm，容差从飞扑时的爪尖判定点量起。

| 品种 | 周期（秒） | 水平容差 | 高度容差 | 冲刺惊飞距离 | 可观察的动作 |
| --- | ---: | ---: | ---: | ---: | --- |
| 薄荷粉蝶 | 5.30 | 72 | 54 | 248 | 沿低矮的椭圆慢慢兜圈，练习潜行挥爪 |
| 蜜橘斑蝶 | 4.70 | 65 | 50 | 270 | 高度随横向位置起伏，来回经过相同的波谷 |
| 晴空闪蝶 | 3.65 | 60 | 46 | 284 | 纵深和高度是横向频率的两倍，路线交叉成横向 8 字 |
| 蔷薇凤蝶 | 3.18 | 55 | 43 | 300 | 折返前短暂停留，在栅栏上瞄准端点 |
| 暮紫眼蝶 | 2.92 | 50 | 39 | 314 | 盘旋半径随高度改变，在下旋时靠近瓦脊 |
| 金羽燕蝶 | 2.60 | 46 | 36 | 332 | 掠过屋顶后减速，扇翅幅度收小，短暂滑翔 |

### 打开、翻页和贴上标本

1. `Tools/field_notes.py` 生成 `BP_FieldNotes` 存档类和 `BP_Kitten` 的阅读逻辑。`TagCount` 只统计本局，`Page0` 至 `Page5` 分别记录已捕获的品种，`FoundCount` 只显示总数。旧版存档自动将前 N 个编号转换为已收录。
2. 每次第一次捕获某个品种，蓝图写入 `WindbellFieldNotes` 存档槽，通过 `MPC_Chase.NewEntry` 显示提示，打开时定位到刚捕获的蝴蝶。按 B 取消当前蓄力，暂停追逐与本局计时。图鉴继续接收按键和动画时间。A、D 或左右键只在翻页结束后开始下一次翻页，不会翻过首尾页。
3. `Album` 向材质传入打开进度、当前页、收录数和用六位二进制数字记录的解锁状态，`Leaf` 传入方向、翻页进度和贴纸进度。`Tools/album_hud.py` 将纸面、图文和动画分层合成到 `M_TrailInk`。打开约 0.24 秒。翻页约 0.8 秒，`Page.rml` 的 32 帧纸张动画沿书脊镜像即可反向播放。在纸张盖住两边的第 3 和第 28 帧分别切换内容。
4. 翻页结束后，用 `Spark.rml` 的 1 秒时间轴播放贴纸滑入、触纸回弹和星光。Rive CLI 离线采样的 `StickerMotion.json` 记录位置、角度和双轴缩放。材质给六张不同标本套用同一段运动。按空格重播。未收录的页保留深色剪影、问号和右页线索，不播放贴纸。

修改 Rive 动画后先按 [Rive 重建说明](Tools/rive/README.md) 重新采样，再执行第 13 节的 `trail_materials` 命令。只改飞行参数或按键时仅需重建 `catpawn`。只改图鉴文字时运行 `python .\Tools\art\album.py` 后重新导入 UI 贴图。

### 独立存档回归测试

下面的命令使用第 11 节的 `$editor`、`$project` 和 `$gameArgs`。第二个测试预留 75 秒用于追逐和逐页翻阅。测试槽为 `WindbellFieldNotes_Automation`，不会覆盖玩家的 `WindbellFieldNotes`。按顺序运行可以对比收录前后。

~~~powershell
& $editor $project @gameArgs -FreshGuide -log=EmptyNotes.log
$notesArgs = @($gameArgs | Where-Object { $_ -notlike '-benchmarkseconds=*' }) + '-benchmarkseconds=75'
& $editor $project @notesArgs -TrailTest -NotesTour -log=CollectNotes.log
& $editor $project @gameArgs -ReadNotes -log=ReadNotes.log
~~~

空白测试应显示问号，第一页向前翻和未收录页的空格都应无效。完整路线应有六次 `NOTES DISCOVERED` 和六次 `NOTES SAVED`，随后依次检查翻页、贴纸重播和重开。重新启动后 `NOTES LOADED` 的下一行为 `6.0`，本局计分仍从 0 开始。

## 15　用同一座村庄制作五种关卡

[选关地图](Preview/ChapterMap.png) · [空中伸爪实录](Preview/AirHunter.mp4) · [完美捕获](Preview/PerfectClaw.png) · [赶蝶授粉](Preview/FlowerDrive.png) · [结算明信片](Preview/ChapterResult.png)

### 出发、游玩与结算

`PlayCat.cmd` 默认从第一章地图开始。五个关卡都使用 `L_ButterflyTrail`。`BP_Kitten.MenuMode` 的 1、0、2 分别对应选关、游玩和结算。`Pick` 是地图上选中的地点，按 Enter 才会写入当前 `Stage`。关卡内按 M 返回手账，重进时从起点再出发。翻阅图鉴会暂停关卡和选关输入。命令行参数 `-Classic` 进入第 11 至 14 节所述的六蝶连续路线。

- `Tools/chapters.py` 中的 `OUTINGS` 包含小猫出生点、各只蝴蝶的品种编号与坐标、挑战时限。`complete()` 判断两项独立的额外目标。通关必得一星，完成额外目标各奖励一星。保存每关单次最高星数，重复游玩不会减少历史记录。
- `Tools/flock.py` 为每只蝴蝶建立独立场景组件，分别管理身体、左右翼、锚点、飞行相位、警戒、进食、逃跑方向和任务状态。当前蓝图预留三个位置，使用同一只小猫的事件图驱动。导航和伸爪选择最近的有效目标。蓄力超过 0.225 秒后，除屋顶路线外优先提示瞄准方向上的蝴蝶。捕获一只时只移除该只，另外两只继续活动。`flight.py` 提供各品种的运动曲线和捕获范围。
- 五关共用近身拍击和飞扑判定。第一、二关的花丛和高草只在关卡开始或重开时摆放。`Flowers`、`Cover` 和 `Visitor` 根组件使用 `absolute_location` 固定世界坐标，避免小猫移动时把它们带走。蝶身和翅膀保留相对坐标，跟随各自的 `Visitor`。蝴蝶围绕花丛活动，采蜜时飞行范围缩小、拍翅变慢，更容易瞄准。草丛能掩护放慢脚步的小猫。冲刺或近处扑空容易惊动蝴蝶。
- 第二关捕获两只即可通关。50 秒内完成得一颗额外星，分别潜行接近两只再捕获得另一颗。小猫在目标 200 cm 内潜行移动时记下接近记录，之后可以松开 Ctrl 拍击或飞扑，无需等待采蜜。蝴蝶受惊时只清除该只的接近记录。
- 第三关普通飞扑就能完成。想拿完美捕获星，可在空中再按一次空格。伸爪后的前 0.19 秒内，爪尖判定向前多伸 15 cm，水平和竖直范围分别增加 24 cm 和 18 cm。出爪后约 0.105 秒内命中会出现完美捕获特写，回满专注，并在近景上叠加纸屑与星光。保持蓄力时按鼠标右键可以取消。
- 第四关沿用第 13 节的屋面支撑与高度判断。空中只附加侧向速度，最大 120 cm/s。每帧把修正后的落点送回原有高度查询，拒绝落入河水、越过边界或高度相差超过 14 cm 的修正。落地后 0.45 秒内按住空格，下一跳以 1.5 倍速度蓄力，落地才计入连续跳跃。
- 第五关把亲手捕获和赶回花圃的数量相加，共 3 只即可通关。冲到距离蝴蝶 178 cm 以内时，检查跑动方向，以及从小猫指向蝴蝶的向量和花圃方向的夹角。位置合适的蝴蝶会沿弧线飞入花圃并停留，抵达才得分。错误方向会引起暂时逃逸。55 秒内完成得一颗额外星，至少成功赶回一只且全程没有赶错方向再得一颗。授粉只计关卡进度，亲手捕获才能解锁图鉴。
- 按住 Q 时，追逐模拟步长缩小到 35%，成绩仍按实际经过时间计时。屏幕突出最近的目标，三个闪点按短期速度估计未来 0.09、0.18、0.27 秒的位置。蝴蝶转向时预测会变化。专注耗尽后松开再按，草丛中恢复较快。

### 关卡美术与手账动效

`Tools/art/chapter_props.py` 制作高草、暖色蜜源和预测闪点。`Tools/art/chapters.py` 绘制 4096 × 4096 的手账图集，地图点位、五张插图、挑战文字与结算复用同一套元素。修改关卡数据时同步核对插图及提示，特别是时间和额外挑战。`Tools/chapter_hud.py` 把 `Chapter`、`Marks`、`Rewards`、`Instinct`、`Track` 中的游戏状态合成到 `M_TrailInk`。选关爪印和星章的两条 Rive 时间轴共用 `T_ChapterMotion`。星章按 0.18 秒间隔出现。具体导出方法见 [Rive 重建步骤](Tools/rive/README.md)。

`BP_FieldNotes` 在原存档槽中保存六个品种和五关最高星数。旧存档首次读取按原来的解锁顺序初始化，后续任意顺序捕获均独立记录。`Album.w` 把六个品种的状态打包传给手账。新收录弹出时，提示显示刚捕到的品种，等提示结束才切换到下一个目标。

### 重建与验证

以下命令供制作时使用。沿用第 11 节的 PowerShell 函数和已经有猫咪、场景及图鉴的工程副本。仅调整动作或蝴蝶逻辑时，运行最后一条蓝图命令即可。

~~~powershell
python .\Tools\art\chapter_props.py
python .\Tools\art\chapters.py
Invoke-TrailBuild bake_species @('-Garden','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild trail_materials @('-UIOnly','-ArtUpdate','-AllowCommandletRendering','-RenderOffscreen')
Invoke-TrailBuild catpawn @('-NullRHI')
~~~

`-AimKeys` 检查蓄力转向、松键停转、点按微调、起跳位移、边缘截断和反向转身。UE 5.9 的 `Input.-key` 命令会清空所有模拟按键，测试首段直接设置蓄力状态，用方向键做转向和松键测试，随后通过空格事件起跳。

`-ImpactKeys` 检查飞扑下落时撞到栅栏和石头、眩晕中回落、恢复移动及正常落上栅栏。测试还会在起跳上升、下降和落脚时读取第二关两组花草的世界坐标，核对植被是否移位。[跳跃时的花草位置对比](Preview/GrassAnchor.mp4)`-CaptureKeys` 覆盖第二关普通飞扑与拍击、松开 Ctrl 后的潜行奖励、第三关普通飞扑、第五关混合玩法以及金圈提示。`-ChapterKeys` 模拟按键，涵盖选关、专注、取消、空中伸爪、连续着陆、开合图鉴与两个方向的驱赶。`-ChapterTest` 用自动控制器按正常命中规则连续玩五关。`-ChapterRead` 在新进程中读回图鉴与总星数。这些测试都与玩家存档隔离，测试存档槽为 `WindbellChapters_Automation`。测试不要求在玩家存档上预先开关卡。

~~~powershell
$chapterArgs = @($gameArgs | Where-Object { $_ -notlike '-benchmarkseconds=*' }) + '-benchmarkseconds=125'
& $editor $project @chapterArgs -AimKeys -log=Aim.log
& $editor $project @chapterArgs -CaptureKeys -log=Capture.log
& $editor $project @chapterArgs -ImpactKeys -log=Impact.log
& $editor $project @chapterArgs -ChapterKeys -log=Keys.log
& $editor $project @chapterArgs -ChapterTest -log=FiveTrails.log
& $editor $project @chapterArgs -ChapterRead -log=Reload.log
python .\Tools\verify_chapters.py .\Saved\Logs\Keys.log .\Saved\Logs\FiveTrails.log .\Saved\Logs\Reload.log --aim .\Saved\Logs\Aim.log --capture .\Saved\Logs\Capture.log --impact .\Saved\Logs\Impact.log
~~~

检查日志中的五条 `CHAPTER WON`、三条 `GARDEN POLLINATED` 和 `TOTAL STARS` 后的总数。分别检查 `Saved/Screenshots/WindowsEditor` 里的选关、结算和图鉴画面。

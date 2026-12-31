# 风铃溪 · 扑蝶小径

翻开小猫的旅行手账，从五处地点任选一站。你可以躲在草丛里等一只蝴蝶停下采蜜，也可以借着栅栏和邮筒飞上屋顶，或是把三只迷路的蝴蝶赶回风车花园。第一章共有 15 颗挑战星，沿途可以收集 6 种蝴蝶。

> **首次运行请先[配置猫咪资产](#首次配置猫咪资产)。** 第三方包需自行获取，仓库中仅包含本项目制作的蓝图、材质、场景、工具和实机预览。

[选关、空中伸爪和结算实录](Preview/AirHunter.mp4) · [翻页和贴纸实录](Preview/FieldNotes.mp4) · [手绘流程详解](HandPainted-UE5.md) · [近景风动实录](Preview/TabbyBreeze.mp4) · [屋顶扑蝶与手账界面实录](Preview/RooftopJournal.mp4) · [Rive 动效源项目](Tools/rive/README.md) · [野餐地栅栏](Preview/GardenRail.png) · [早期撞击震动实录](Preview/Impact.mp4) · [手账结算](Preview/JournalWin.png) · [溪畔邮局微风实录](Preview/Breeze.mp4)

[透视相机实机视频](Preview/Perspective.mp4) · [第二关蓄力截图](Preview/Perspective.png) · [同机位对比（左侧正交，右侧透视）](Preview/CameraComparison.png)

![风铃溪手账选关地图](Preview/ChapterMap.png)

## 跳跃练习场

[观看自由移动、镜头旋转与蹬墙跳实录](Preview/JumpOrbit.mp4) · [墙前、墙顶、墙角与墙后实机对照](Preview/JumpOcclusion.png)

配置好下方的猫咪资产后，双击 [PlayJump.cmd](PlayJump.cmd)，或者在 UE 中打开 `/Game/Leap/L_HopGarden` 播放。[PlayCat.cmd](PlayCat.cmd) 仍然启动原来的五关扑蝶游戏。

**WASD** 或方向键跟随镜头移动，两键组合可以斜走。按住 **Q / E** 向左或向右环绕小猫，松开即停。**R** 重试当前段并重置镜头，**1 / 2 / 3** 随时选段。落到旗台上按 **回车** 继续。练习场不读写扑蝶存档。

每堵石墙单独判断遮挡。镜头到小猫头部、肩背和髋部的 10 条视线中，同一堵墙挡住至少 6 条才会逐渐打开透明区域。猫咪站在墙顶或完全露出来时，墙面立即恢复。尾巴和爪尖不参与判定。

起跳、二段跳和蹬墙跳都用 **空格**。轻按短跳，按住蓄力，用 WASD 调整方向，松开方向键可保留中间角度，松开空格才起跳。蓄满后还能继续瞄准。二段跳和蹬墙跳瞄准时，小猫和蜜蜂的动作会放慢，镜头和瞄准仍按正常速度响应。

| 数字键 | 练习 | 操作 |
| --- | --- | --- |
| 1 | 二段跳 | 朝旗台起跳，接近最高点时再次按住空格。慢动作中调整方向和距离，松开空格跃出。每次离地可用一次。 |
| 2 | 蹬墙跳 | 跳向石墙，前爪触墙时按住空格。默认向墙外反跳，也能斜着瞄准。到对面后重复操作，左右接力登顶。蹬墙不消耗二段跳。 |
| 3 | 躲蜜蜂 | 黄圈是蜜蜂的警戒区。空中进入圈内会惊动蜜蜂，停留过久会招来追击。直接碰到就会被蛰，短暂失衡后回到本段起点。观察飞行节奏，利用二段跳从上方越过。 |

在练习地图的独立游戏进程里以 `-benchmark -fps=30` 分别运行 `-LeapTest`、`-LeapEdge`、`-LeapFree` 和 `-LeapCover`，将日志依次保存为 `Saved/course.log`、`Saved/edge.log`、`Saved/free.log` 和 `Saved/cover.log`。运行 `python Tools/verify_leap.py Saved/course.log --edge Saved/edge.log --free Saved/free.log --cover Saved/cover.log` 检查通关、蓄力和释放、移动、镜头、蹬墙、蜜蜂及遮挡判定。

用 `-LeapLand -benchmark` 和 `-fps=30`、`-fps=60`、`-fps=240` 分别复现二段跳接右墙、反跳到左侧高台的动作。将三份日志传给上面命令的 `--landing` 参数，可以逐帧核对四只爪子的关节高度和落地回弹。[高台落地实机对比](Preview/JumpLanding.png) 的上排为修复前，下排为修复后。

关卡尺寸和手感参数在 `Tools/leap_layout.py`，玩家蓝图和实机按键测试由 `Tools/leap_play.py` 生成。修改后用本机 Python 依次运行 `Tools/art/leap.py`、`Tools/art/leap_notes.py` 和 `Tools/leap_foley.py`，再用 UE 的 `-run=pythonscript -script=Tools/leap_build.py -AllowCommandletRendering -RenderOffscreen` 重建。单独更新用 `-LeapArt`、`-LeapHUD`、`-LeapPawn` 或 `-LeapMap`。重建地图会替换带有 `LeapPractice` 标签的自动生成物件。

## 首次配置猫咪资产

**默认扑蝶关卡依赖第三方资产包 Stylized Fantasy Creatures Bundle。仓库不含这个包，请在第一次打开工程前完成导入。** 仓库已提供玩家蓝图、动画蓝图、手绘绒毛材质和游戏关卡。只想看不依赖猫咪的邮差场景，可以直接运行 [PlayDemo.cmd](PlayDemo.cmd)。

### 1. 导入资产

准备 Windows 版 UE 5.9 和自己有权使用的 **Stylized Fantasy Creatures Bundle**（N-Hance Studio）。从仓库根目录找到 `TestGame.uproject`，选择下面任意一种导入方式。

- **添加完整包**。关闭目标工程，从 Epic Games Launcher 的 Fab 资源库将资产添加到 TestGame。若目标工程没有出现在列表中，可先把包添加到同版本的空白项目，再按下一条迁移。当前工程禁用了编辑器内的 Fab 插件，运行游戏无须启用它。
- **只迁移猫咪**。在已有此包的 UE 工程里打开内容浏览器，选中下面列出的 `SK_Cat`、`T_Cat_Rd_D` 和 9 段动画，使用 **Asset Actions → Migrate**（资产操作 → 迁移）。也可以分目录迁移。保留依赖清单中的骨骼、物理资产、材质和贴图。目标选本仓库的 **`Content` 根目录**，例如 `D:\Projects\TestGame\Content`，不要再手动创建一层同名子目录。

UE 中的 `/Game/` 对应磁盘上的 `Content/`。迁移后应能找到 `Content/StylizedCreaturesBundle/Meshes/Cat/SK_Cat.uasset`。保留原包的目录和文件名，避免出现 `Content/Content/` 或 `StylizedCreaturesBundle/StylizedCreaturesBundle/`。其他动物、示例地图和原包的猫咪角色蓝图都不需要。

### 2. 核对文件

以下路径都相对于 `Content/StylizedCreaturesBundle/`。表中省略了 `.uasset` 后缀，共 18 个文件。

| 目录 | 资源名 | 用途 |
| --- | --- | --- |
| `Meshes/Cat/` | `SK_Cat`、`SKEL_Cat`、`PA_Cat` | 骨骼网格、骨架与物理资产 |
| `Animations/Cat/` | `A_Cat_idle`、`A_Cat_Idle01` | 待机、休息 |
| `Animations/Cat/` | `A_Cat_Walk_Forward`、`A_Cat_Run_Forward` | 行走、潜行和奔跑 |
| `Animations/Cat/` | `A_Cat_Jump_Start`、`A_Cat_Jump_End` | 压低身体蓄力、飞扑和落地 |
| `Animations/Cat/` | `A_Cat_Combat_Unarmed_Attack`、`A_Cat_Combat_Unarmed_Attack01`、`A_Cat_Combat_Stun` | 左右爪拍击与撞晕 |
| `Textures/Cat/` | `T_Cat_Rd_D`、`T_Cat_E`、`T_Cat_N`、`T_Cat_ORM` | 橘白花纹与原包默认材质引用的贴图 |
| `Materials/` | `M_Base_Master` | 原包母材质 |
| `Materials/Instances/Cat/` | `MI_Cat_Rd` | 网格默认材质实例 |

在项目根目录运行 [检查脚本](Tools/CheckCatAssets.ps1) 可列出缺失或空文件。该脚本只检查磁盘路径和文件大小，不下载或修改资产。

~~~powershell
.\Tools\CheckCatAssets.ps1
~~~

看到 `OK - all 18 cat asset files found` 后再启动。若脚本提示缺失，先核对目录层级及包版本。若在资产缺失时已打开工程，先关闭并避免保存报错的蓝图，补齐资产后再打开。

### 3. 确认引用和运行环境

默认引用已保存在仓库的 UE 资产中。路径吻合时可以直接运行游戏，无需重新生成蓝图、手工绑定每段动画、安装 Python 或编译 C++。

- 在 `/Game/Trail/BP_Kitten` 的 `Tabby` 组件上，`Skeletal Mesh` 应为 `SK_Cat`，`Animation Mode` 应为 `Use Animation Blueprint`，`Anim Class` 为 `ABP_Tabby`。动画蓝图使用 `SKEL_Cat`。
- `/Game/Trail/Tabby/M_TabbyGouache` 使用原包的 `T_Cat_Rd_D`。`Tuft01` 到 `Tuft06` 共用同一网格，分别使用 `MI_Tuft_01` 到 `MI_Tuft_06`，运行时跟随 Tabby 的骨骼姿势。如果猫咪不动，先检查动画蓝图的骨架和缺失引用。如果只显示默认材质，检查橘白贴图路径，并等待着色器编译完成。
- 启动脚本默认使用 `D:\EPIC\UE_5.9\Engine\Binaries\Win64`。若安装在其他位置，可以直接用 UE 5.9 打开 `TestGame.uproject`，也可以在 PowerShell 中用下面的方式指定包含 `UnrealEditor.exe` 的目录。将路径换成实际安装位置。

~~~powershell
$env:UEBIN = 'D:\EPIC\UE_5.9\Engine\Binaries\Win64'
.\PlayCat.cmd
~~~

原包保留在每位开发者的本地工程中。`.gitignore` 已排除资产包和相关示例地图的外部对象。提交改动时请勿强制添加这些目录。

## 开始游戏

1. 配好资产后，双击 **PlayCat.cmd** 或打开 **TestGame.uproject** 后按 **Alt + P**。默认地图是 `/Game/Trail/Maps/L_ButterflyTrail`。
2. 单击游戏窗口获得焦点。按 **A / D** 或左右键选择手账地图上的地点，也可以按主键盘 **1～5** 直接选择。按 **Enter** 出发。五关均可直接游玩。
3. 第一颗星对应通关目标，另外两颗星独立判定。即使超时也可以继续玩。结算时按 **Enter** 进入下一关，最后一关回到地图。**R** 重玩本关，**M** 返回地图重新选关，**B** 翻阅图鉴。

### 第一章 · 五次出游

五关都能近身拍蝶或蓄力飞扑。**Ctrl 只控制潜行**，松开后照样能捕捉。蝴蝶采蜜时飞得慢，适合练习，平时也能出手。

| 地点 | 如何过关 | 额外挑战 ① | 额外挑战 ② |
| --- | --- | --- | --- |
| 01 初遇花径 | 在钟楼附近捕获 3 只蝴蝶，顺序不限 | 45 秒内完成 | 没有扑空 |
| 02 草丛伏击 | 在野餐地捕获 2 只蝴蝶 | 50 秒内完成 | 两只都先潜行接近再捕获 |
| 03 空中猎手 | 在东岸飞扑抓到 2 只蝴蝶 | 至少 1 次完美捕获 | 55 秒内完成 |
| 04 屋脊接力 | 从钟楼、邮局屋顶各捕获 1 只蝴蝶 | 完成一次连续跳跃 | 100 秒内完成 |
| 05 花园来客 | 抓到或赶回花圃，共 3 只 | 55 秒内完成 | 至少赶回 1 只，且从未赶错方向 |

**草丛伏击**　想拿潜行挑战的星，靠近每只蝴蝶时按住 Ctrl，在它 2 米以内潜行几步。之后可以松开 Ctrl 再拍或扑。惊飞哪只，就需要重新潜行接近那只。

![风车下的花圃和三只蝴蝶](Preview/FlowerDrive.png)

**花园来客**　让蝴蝶处在小猫和白色虚线圈住的花圃之间，按住 Shift 向花圃冲。蝴蝶飞到花圃授粉时计入进度。其余蝴蝶可以继续赶，也可以直接捕获。只有亲手捕获才能解锁图鉴。

### 操作

| 按键 | 动作 |
| --- | --- |
| WASD 或方向键 | 上下左右走动，可斜向移动。过河时走木桥 |
| 按住 Shift | 奔跑。接近蝴蝶时容易把它惊飞 |
| 按住 Ctrl | 压低身体潜行，松开退出潜行 |
| 轻按空格 | 蝴蝶低飞且距离约 1 米以内时，松开挥爪。距离较远时是短扑 |
| 按住空格 | 原地蓄力。按住 WASD 或方向键逐渐转向，点按可微调。松开方向键停在当前角度，松开空格起跳 |
| 起跳后左右微调 | 用 WASD 或方向键略微改变落点。跳到狭窄物体时，修正不会越过高度突变的边缘 |
| 飞行中再按空格 | 伸爪一次，扩大短暂的捕捉范围。出爪时机准确会触发完美捕获和慢镜头 |
| 落地后 0.45 秒内按住空格 | 连接下一次跳跃，本次蓄力速度提高 50% |
| 蓄力时按鼠标右键 | 取消蓄力，松开空格后可重新瞄准 |
| 按住 Q | 专注，动作减慢至 35%，高亮最近的目标并显示短时趋势点。放开恢复，隐蔽时恢复更快 |
| M | 返回选关地图，重新出发时从本关起点开始 |
| 按住 C | 拉近镜头看小猫的动作和毛尖，松开恢复 |
| B | 打开或收起扑蝶图鉴。阅读时暂停追逐和计时，打开时取消蓄力 |
| A / D 或 ← / → | 阅读时翻到前一页或后一页 |
| 空格（阅读时） | 重播已收录蝴蝶的贴纸动效 |
| R | 重玩当前关卡，保留最佳星数和已收录品种 |
| N / F | 分别切换日夜和降雪 |
| Esc / Alt + F4 | 分别退出编辑器试玩和独立窗口 |

### 扑蝶技巧

看蝴蝶身边的**金色光圈**。近身亮圈时轻点空格拍蝶，蓄力时亮圈就松开空格飞扑。空中亮圈时可再按一次空格伸爪，争取完美捕获。蓄力时金圈会预估蝴蝶的移动。蝴蝶转向、小猫撞到障碍或临时调整落点，都可能改变结果。[查看金圈提示](Preview/GoldRing.png) · [观看不按 Ctrl 通关第二关的实录](Preview/GoldPounce.mp4)

想斜着跳到两键之间的角度，可以先按住空格，再按住 D 朝右转。抛物线转到目标时松开 D，继续按住空格就能只增加距离。蓄满后依然可以微调方向。[观看平滑瞄准演示](Preview/SmoothAim.mp4)

轻按与蓄力以约 0.23 秒区分。即使离蝴蝶很近，长按也会转为飞扑。蓄满需要 1.12 秒，最长约 4.24 米，保持按住可以等时机。飞扑途中只能小幅修正，空地上可以跳过头。身边有石头时，先看好路线再松手。抛物线按无障碍时的预计轨迹绘制。扑空撞到苔石、钟楼、邮局或风车塔基时，镜头会短暂震动，小猫会弹回障碍外侧，在 1.35 秒的眩晕期间落地。[查看撞击回落与正常落脚实录](Preview/ImpactRecovery.mp4)

![完成挑战的手账明信片](Preview/ChapterResult.png)

### 经典路线 · 从花径到屋顶

仍可用 `.\PlayCat.cmd -Classic` 游玩原先六连捕的路线。以下栖息地与起跳建议对应经典路线。

沿剪纸箭头移动。地上的虚线小圈会标出下一处建议落脚点。蓄力时，橙色是普通飞扑，薄荷绿代表瞄准了高处的支撑面。红色会同时提示目标太高或落点在河里，此时松手取消。虚线不检测整条路径的障碍，注意留出越过墙角的空间。

这六种蝴蝶是为游戏设计的原创品种。你可以先翻到未收录的那页，从剪影、轨迹和栖息地判断下一次该在哪里起跳。

| 品种 | 难度 | 飞法 | 建议路线和时机 |
| --- | --- | --- | --- |
| 薄荷粉蝶 | ★ | 贴地慢绕 | 在钟楼花径按住 Ctrl 潜行，靠近后轻拍 |
| 蜜橘斑蝶 | ★★ | 波浪起伏 | 在西岸草坡提前蓄力，等它飞低再扑 |
| 晴空闪蝶 | ★★★ | 横向 8 字 | 跳上花径下方的苔石，向左瞄准两条路线的交点 |
| 蔷薇凤蝶 | ★★★ | 悬停折返 | 站上野餐地的花藤栅栏，抓住折返前的停顿 |
| 暮紫眼蝶 | ★★★★ | 螺旋升降 | 借苔石跳到钟楼左檐，向右走上屋脊，趁它下旋时向左扑 |
| 金羽燕蝶 | ★★★★★ | 急掠滑翔 | 过桥后借矮栅栏和红邮筒跳上邮局右檐，向左走上屋脊，转身向右拦截滑翔中的蝴蝶 |

小猫落到窄处会短暂停稳。跨上瓦面后可直接行走，走出边缘则会落回地面。自由探索阶段也能提前登上屋顶。第 3 只起高空命中会进入慢动作特写，随后恢复常规视角。

![从苔石飞扑晴空闪蝶](Preview/SkyButterfly.png)

### 手账和 Rive 动效

第一次捕获新品种时，左上角会显示收录提示。按 **B** 打开图鉴，左页是彩色标本贴纸，右页记录栖息地、难度、飞行轨迹和捕捉技巧。未收录的贴纸保留为问号剪影。翻到已收录页时，贴纸会落在纸面、轻轻回弹并闪出星光。

![扑蝶图鉴里的金羽燕蝶](Preview/FieldNotes.png)

图鉴和每关最高星数保存在本地。每次首次收录或刷新星数都会写入 `Saved/SaveGames/WindbellFieldNotes.sav`。按 R 或重新启动游戏都能保留图鉴，当局扑蝶路线仍从头开始。自动测试使用单独的存档。

选关爪印、结算星章、纸页卷起、贴纸落下和计分盖章使用 [Rive 动效源文件](Tools/rive/README.md)。制作时用 Rive 官方 CLI 渲染透明图集并采样贴纸运动曲线，UE 在游戏中按翻页方向和进度播放。正常游玩无需安装 Rive 插件，也不需要联网。

转身、蓄力、出爪和起跳会跟随方向和动作时机。停下四秒后，小猫会坐下整理毛发。试着在出生点按住空格和 A，瞄准西侧第一只蝴蝶，在它快要飞入落点时松开空格。

## 游戏资源

[橘白猫近景](Preview/Tabby.png) · [扑跃姿态](Preview/TabbyLeap.png) · [早期追逐演示](Preview/TabbyChase.mp4)

- 默认关卡 `/Game/Trail/Maps/L_ButterflyTrail`，可行走横向跨度 65.8 米。原版邮差地图仍可从 **PlayDemo.cmd** 启动。
- `/Game/Trail/BP_Kitten` 管理相机、移动、扑跃判定和收集进度。五关的出生点、蝴蝶组合和挑战时间在 `Tools/chapters.py`，每只蝴蝶的行为在 `Tools/flock.py`。经典路线的六只蝴蝶按顺序出现，中心坐标（X、Y、Z，单位为厘米）在 `Tools/catpawn.py` 的 `TARGETS` 中。石头和野餐地栅栏的坐标来自 `Tools/art/hunt_rocks.py`，屋面与邮筒等支撑面及引导路线在 `Tools/hunt.py`。调整按键、速度、过桥限制和判定时机时查看 `Tools/Chase.dsl`。
- `M_TrailInk` 将中文界面叠在画面上，`MPC_Chase` 传递方向、用时和计数。地图中两岸草地使用 Trail 目录里的材质和 `T_TrailRoots`。关卡共享 Meadow 目录里的建筑、风场和天气资源，请一起保留。
- 这是本地单人小游戏，小猫使用透视相机，常规俯角 32.4°，水平视场角约 47.54°。命中高空目标时自动切到特写。保存图鉴和关卡最高星数，无音轨和独立打包的 exe。关卡重建、猫毛材质和扑蝶判定见[流程文档第 11～15 节](HandPainted-UE5.md)。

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

邮差关卡不依赖猫咪资产包。MeadowStudy 目录是单独的材质练习，不影响本场景启动。

## 制作源文件

以下步骤只用于在**项目副本**中重建资源，可能覆盖同名资产，正常打开工程无需执行。

1. 外部 Python 安装 NumPy 和 Pillow 后运行 `Tools/art/generate.py`，在 Saved/Art 中产生几何数据，同时生成 `Tools/art/T_Planting.png`。artkit 的作者坐标系与 UE 的 X、Y 对调，导出时换轴。
2. 用 UE Python 命令行依次运行 `Tools/bake.py`、`Tools/collection.py`、`Tools/palette.py`、`Tools/pawn.py`、`Tools/place.py`。材质编译用 `-AllowCommandletRendering -RenderOffscreen`。全新项目添加资源时不传刷新参数。更新已有模型需传 `-RefreshMeshes`，重新布置已有地图的演示物体需传 `-Restage`。
3. 仅更新植被时，给 bake.py 传入 `-RefreshMeshes -PlantingOnly`，再给 palette.py 传入 `-RefreshPlanting -PlantingOnly`。单独运行 `Tools/grade.py` 可重新应用灯光和后处理。在已加载关卡的完整编辑器中执行 `Tools/frame.py` 可保存编辑视角。
4. 需要自动验证时，给邮差地图的游戏窗口额外传入 `-MeadowVerify`。这个测试模式会在西岸、桥中、东岸各截一张图并自动退出，结果在 Saved/Screenshots/WindowsEditor。额外传入 `-ValleyTwilight` 可从雪夜开始。正常启动不会触发自动测试。
5. 若要重新录制微风，给试玩命令添加 `-DumpMovie -benchmark -fps=30 -benchmarkseconds=12 -noscreenmessages`。使用安装了 OpenCV 和 NumPy 的 Windows Python 执行 `python Tools/reel.py --start 30 --frames 300 --out NewBreeze` 可将画面编码为无声 H.264 视频。此示例假设录制前截图目录中没有 MovieFrame 文件。若已有旧帧，请将原有帧数加到 start 上。编码脚本不影响游戏运行。

仅重建建筑时，先运行 `Tools/art/generate.py` 生成几何数据和对应的 .uv 文件，再给 bake.py 传入 `-RefreshMeshes -Atelier`。只更新建筑材质时，给 palette.py 传入 `-AtlasOnly`。若要一起更新草地和草叶材质，改用 `-Atelier`。

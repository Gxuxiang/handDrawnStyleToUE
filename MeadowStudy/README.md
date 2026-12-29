# UE5 手绘草坡练习

先在一块平面上看清小路，再添加草丛和风。设计参考为先玩再说0513 的[手绘风 Demo 讲解](https://www.bilibili.com/video/BV1Gc2WzXEaY/)。素材和 HLSL 是独立编写的教学示例。原片使用 Blender 和 Godot。正交俯角、叶形组合和每丛六个三角形来自视频。其余颜色、尺寸、波形和速度供 UE 调试时起步。

本包提供源素材与接线步骤。没有预制的 .uasset 或关卡。三个 HLSL 文件是 UE 材质 Custom 节点的 **Code 正文**，不要作为普通资源导入。它们在独立的 DXC 测试着色器中编译通过，尚未在 UE 编辑器实测。

## 1　先把镜头固定下来

1. 在世界原点放一个约 20 m × 20 m 的地面。用普通 Camera Actor，投影改为 Orthographic。相机位置可取 (-1266, 0, 804) cm，Pitch = -32.4°，Yaw = 0°，Roll = 0°。此时镜头朝 +X，看向原点，画面右侧是 +Y。桥沿 Y 延伸，溪流沿 X。
2. 在 16:9 画幅下，把 Ortho Width 设成角色高度的约 9–10 倍。100 cm 高的角色先试 950 cm。角色身材偏宽、头很大时，再按屏幕占比调整。改变正交宽度可以改变取景范围。
3. 放一盏暖色 Directional Light，调整到投影朝画面左下，再用 Sky Light 保留暗部的冷绿色。Post Process Volume 勾选 Infinite Extent (Unbound)，先固定曝光，暂时关闭运动模糊和明显的景深。用同一机位对比各层。

## 2　铺色和笔触 · M_Ground

导入 T_FieldNoise.png 和 T_LeafStrokes.png。两张都关 sRGB，压缩选择 Masks，X/Y 寻址用 Wrap，保留 Mip。Texture Sample 的 Sampler Type 选 Masks，只取 R 通道。前者是连续的周期噪声，后者用 128 灰表示无笔触，亮叶和暗叶分别高于和低于 128。

新建 Surface、Opaque、Default Lit 材质，Roughness 先用 0.9，Metallic 为 0。创建材质函数 MF_MeadowColor 方便草丛复用。也可直接在材质图里先做一遍。

取 Absolute World Position，选择 **Excluding Material Shader Offsets**，ComponentMask 勾 RG 得到二维 P，单位是厘米。以下向量运算用 Add、Divide、Multiply、ComponentMask 和 AppendVector 节点即可。

| Custom 输入名 | 接入的值 | 用途 |
| --- | --- | --- |
| NoiseHere | T_FieldNoise 的 R，UV 取 P / 900 | 每张约 9 米，决定大块深浅 |
| NoiseAhead | 同一纹理的 R，UV 取 (P + float2(6,8)) / 900 | 向光源水平投影方向多走 10 cm 再取一次样 |
| LeafValue | T_LeafStrokes 的 R，UV 取 Append(P.y, -P.x) / 200 | 每张 2 米，叶尖朝画面上方 |
| Lane | 0 至 1 的小路遮罩，白色为路心 | 控制小路偏暖、偏亮 |

**临时小路**　先接常量 0 观察草坡。要得到一条沿 Y 延伸的弯路，用 UE 的 Sine 节点，Period 保持 1。将 P.y 除以 1320 后接 Sine，再乘 75。用 P.x 减去该结果后取 Abs，送入 SmoothStep 的 Value，Min = 55、Max = 155，最后 OneMinus。正式制作可以改为自己画的世界空间遮罩，草和地面用同一张。直接取两个不同网格的顶点色无法自动对齐。

右键创建 Custom，逐个添加上表四个标量输入，大小写保持一致。Output Type 选 Float3，复制 [MeadowColor.hlsl](MeadowColor.hlsl) 内容到 Code。输出接 Base Color。若做成函数，先把输出接 FunctionOutput。

- 扰动前的 tone 已经形成大块明暗。NoiseHere 减 NoiseAhead 近似一个朝光方向的坡度，地面仍是平的。亮暗方向反了就把采样偏移取负。
- border 在 tone 约为 0.51 的过渡处最强。把代码里的 0.19 暂时降为 0，就能比较边缘笔触的贡献。若画面像碎花布，优先降低内部的 0.022 或把叶形平铺从 200 增至 260 cm。
- 这里的笔触属于地表底色，实时投影仍由 UE 计算。移动太阳时，可把采样方向做成参数，再从蓝图传入指向太阳的水平单位向量。

## 3　用六片三角叶补轮廓 · M_Grass

1. 导入 SM_GrassFan.obj 为静态网格。源文件为 Y 朝上、正面朝 +Z、尺寸以厘米计。检查导入后高度约为 24.7 cm、宽度约为 28 cm，根部位于局部原点。若导入器未转换轴向，在导入变换中调整旋转。保留导入法线，先关闭自动碰撞。
2. 材质用 Opaque、Two Sided、Default Lit，Roughness 先取 0.9。草叶由三角形直接形成，不需要透明贴图。先将 TexCoord[0] 的 G 通道接到灰度预览。目标是 **根黑尖白**，如果相反就加 OneMinus。以下把校正后的权重记作 H。
3. 复用地面颜色函数和相同的世界坐标，草叶的 LeafValue 可直接接 0.502，避免把细叶纹再次画到草叶上。底色乘 Lerp(0.85, 1.18, H)，根暗尖亮。若一面发黑，检查模型正反面与法线。固定视角下先让草扇宽面朝镜头，在此基础上轻微随机旋转。
4. 用 Foliage 工具集中刷在水边、路肩和树根，缩放试 0.65–1.15。小路中央留空。先看平视镜头下的边缘遮挡，再回到固定机位。一个三角形只会倾斜，近景需要弧线时再给每片叶加中间一段和中间权重。

## 4　共用一阵风 · MF_FieldGust

创建材质参数集合 MPC_Field。先用下表默认值，把 [FieldGust.hlsl](FieldGust.hlsl) 贴入一个新的 Custom，输出 Float3，封装为材质函数。地面、草丛、树冠都调用它。

| Custom 输入名 | 类型 | 来源或初值 |
| --- | --- | --- |
| FieldXY | Float2 | 上文未偏移的 P |
| WindXY | Float2 | MPC 风向的 RG，先试 (0,1)，从屏幕左侧吹向右侧 |
| ClockSec | Float1 | Time 节点 |
| SpeedCm | Float1 | MPC 标量，210 cm/s |
| SpacingCm | Float1 | MPC 标量，900 cm |
| Gain | Float1 | MPC 标量，0–1，先试 1 |
| LagSec | Float1 | 材质实例参数，地面和草取 0，树冠取 0.18 秒 |

将函数输出记为 G。G.rg 表示平面弯折方向和强度，G.b 是有正负的颜色增量，保留负值。下面是节点运算的简写。

- 地面只做变色。把原来的底色乘 (1 + G.b) 接 Base Color。不要移动地面网格。
- 草丛也乘 (1 + G.b)，把 AppendVector(G.rg × 6, 0) × H 接 World Position Offset。先核对根不动，再调 6 cm 振幅。
- 树冠先用三到五个不同大小的团块，外沿加少量叶片。顶点色 R 在树根为 0、枝内约 0.2、外沿接近 1。把 AppendVector(G.rg × 10, 0) × VertexColor.R 接 WPO。外缘再叠一层短促轻摆即可。
- 需要预览静止状态时，将 Gain 设为 0。视频里的风先压暗，再带出亮边。这个例子用相邻两个波峰近似它。频繁改变风速会令 Time × SpeedCm 的相位跳变，动态变速时可在蓝图中按每帧速度积分累计路程，并用它替代代码里的时间乘速度。

## 5　可选的脚印与天气

### 单角色双脚

在动画中为左右脚分别设置落地与抬脚通知。落地时读取鞋底 Socket，向下射线检测地面，只在命中草地时记录接触点和鞋头朝向。保持落点不动，抬脚后让压力从 1 在约 0.35 秒内衰减到 0，湿地可用 0.7 秒。用时间轴或动画曲线把数据写入 MPC_Field。别在抬脚后把落点跟着悬空的脚移走。

创建输出 Float3 的 Custom，代码取 [BootPress.hlsl](BootPress.hlsl)。做成函数，左右脚各调用一次。FieldXY 接 P，FootXY 接落点世界 XY，FacingXY 接脚尖方向在水平面的单位向量，Pressure 接 0–1 的压力。前三个为 Float2，最后一个为 Float1。未参与踩踏的脚压力保持 0。

两份位移与风相加，整体乘一次 H，再接草的 World Position Offset。若只铺了很稀的草，地面也可用两脚 Z 偏移的较小值除以 -12 并 Saturate 得到踩踏遮罩，让颜色局部变暗约 8%。示例按平地和单角色设计。上下叠层时按高度或地表类型过滤，多角色或长时间足迹可把接触点写入随时间衰减的 Render Target。

### 雪、灯与蝴蝶

- 降雪速率驱动 Niagara，另设 SnowCover 慢慢积累。可用 SmoothStep(NoiseHere × 0.8, NoiseHere × 0.8 + 0.2, SnowCover) 乘以朝上程度，作为雪色混合权重。草用 H 让尖端先白。积雪也可以压低 Gain。
- 天色与灯亮度采用两条独立曲线。先让环境色变冷，随后提升暖色灯罩自发光和小范围点光源。固定曝光有助于判断亮度变化。
- 如果落点是机器人天线的球顶，头部旋转后，取球心 Socket 的世界位置加世界 Z 方向的球半径。角色开始移动时中止待机，让蝴蝶飞离。

## 检查效果

隐藏草丛之后，应该还能看出小路、成团的草色与叶形交界。关闭风的颜色通道后，应仍能看到叶尖依次偏转。把镜头移回游戏距离，如果路被草堵住，先减路中心的密度，再考虑调整镜头。

PNG 可直接使用。需要重做遮罩时，运行同目录下的 make_masks.py，它需要 Python、NumPy 和 Pillow，会重写两张同名 PNG。形状、密度和种子都可以在脚本里调。

可对照 Epic 的[正交摄像机](https://dev.epicgames.com/documentation/zh-cn/unreal-engine/orthographic-camera-in-unreal-engine)、[自定义材质表达式](https://dev.epicgames.com/documentation/zh-cn/unreal-engine/custom-material-expressions-in-unreal-engine)和[材质参数集合](https://dev.epicgames.com/documentation/zh-cn/unreal-engine/using-material-parameter-collections-in-unreal-engine)文档。

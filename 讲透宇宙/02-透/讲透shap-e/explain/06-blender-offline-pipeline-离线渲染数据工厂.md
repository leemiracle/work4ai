# 06 · rendering/blender/ — 离线渲染数据工厂

## 角色定位
`shap_e/rendering/blender/` 是 transmitter 训练数据的**生产车间**：给定任意 mesh（OBJ/PLY/GLB 等 Blender 可读格式），离线渲染成多视角 RGBA+深度+相机位姿数据集，供 `MultiviewTransformerEncoder` 与 `load_or_create_multimodal_batch`（util/data_util.py:19）消费。与仓内其它渲染路径（NeRF/raycast/pytorch3d）不同，它不在训练循环内，是一次性预生产：Blender 进程子进程跑完落 zip，Python 侧只负责驱动与读取。

## 内部结构
- **render.py**（驱动侧）：`render_model`(:18) 主入口——建临时目录、拼命令行、`subprocess` 起 Blender；Linux headless 自动前置 `xvfb-run -a`（Eevee 后端无显示器的必要包装）；`_blender_binary_path`(:134) 读 `BLENDER_PATH` 环境变量定位 Blender 可执行文件，找不到时报错文案明确要求 set the environment variable `BLENDER_PATH`（:144）。另有 `render_mesh` 便捷封装与 `_combine_rgba` RGBA 合成。（注意本文件是 blender/render.py，与 raycast/render.py 同名不同物）
- **blender_script.py**（Blender 进程内，685 行 bpy）：`import_model`(:42) 导入并归一化、`normalize_scene`(:91) 场景居中缩放、`pan_camera`/`place_camera` 相机布置、`create_light` 光照、`create_vertex_color_shaders`/`setup_material_extraction_shaders` 顶点色与材质提取（把材质烘成顶点色，规避训练时跑材质求值）、`setup_nodes` 节点渲染管线、`render_scene`(:469) 主流程、`write_camera_metadata` 相机落盘。
- **constants.py**：均匀光方向与环境光系数——数值与 `pytorch3d_util.py:207 blender_uniform_lights` 共享，保证 Blender 真渲染与 torch 软光栅化分布对齐。
- **view_data.py**：`BlenderViewData` 把产出 zip（info.json+通道 PNG+相机 json）包装成统一 `ViewData` 接口（rendering/view_data.py 的契约）。

## 外部连接
上游：`data_util.load_or_create_multiview`（data_util.py:129）带 `cache_dir` 断点调用——渲染一次后 zip 缓存复用；下游：多视角 batch 进 encoder，或 `mv_to_pc` 转点云。依赖：系统安装的 Blender 二进制（BLENDER_PATH 指向）+ xvfb-run（Linux）。与 `rendering/point_cloud.py:23 PointCloud`（RGBD→点云）和 `pytorch3d_util`（同分布的快速渲染）构成数据链三兄弟。

## 数据流
`render_model(model_path, output_path, num_images, backend="BLENDER_EEVEE", ...)` → 临时目录 → 子进程 `blender -b -P blender_script.py -- --input_path ... --output_path ... --num_images ...` → bpy 脚本内完成导入/归一化/相机光照/材质烘焙/逐视角渲染 → 通道 PNG+相机 json 打 zip → `BlenderViewData`/`load_or_create_multiview` 读取进 batch。`light_mode`/`camera_pose` 参数控制随机化幅度，`extract_material` 开关决定是否烘焙材质。

## 设计决策
（1）**子进程+bpy 脚本而非 Blender Python API 常驻**：Blender 进程状态脏（全局场景单例），每任务新进程最干净；代价是每次启动 ~5s，靠 cache_dir 缓存摊薄。
（2）**材质烘焙成顶点色**（`extract_material`/`create_vertex_color_shaders`）：训练时下游只有简单光照模型，提前把 PBR 材质烘成顶点色既保留外观信息又让 torch 侧渲染器（Lambert/Phong）可用——**数据分布向模型能力妥协**的典型决策。
（3）**光照常数跨渲染器共享**：constants.py 的数值同时被 pytorch3d_util 引用，让「Blender 生产的数据」与「torch 训练/推理时的软光栅」光照一致——否则 encoder 学到的多视角分布与 decoder 渲染分布错位。
（4）**Eevee 而非 Cycles**：实时引擎渲染快一个量级，质量损失对 128×128 训练视角无感。

## 新人提示
跑通第一步：`export BLENDER_PATH=$(which blender)`（或 Flatpak 路径），然后 `render_model("cactus.obj", "/tmp/out", 20)`——注意变量名是 `BLENDER_PATH`，仓内**没有** `BLNDER_BINARY` 之类的别名，报错就检查这个（blender/render.py:135）。读代码从 render.py 的命令行拼接开始，再跳 blender_script.py 的 `render_scene`(:469) 看全流程编排；685 行 bpy 脚本不必通读，`normalize_scene`(:91) 与相机布置两段最值得看。**坑**：macOS 上无需 xvfb-run 分支；Windows 路径含空格时临时目录拼接曾需引号处理。zip 内 PNG 是逐通道分文件（RGBA/R/D 各一层），`BlenderViewData` 负责按前缀组装。

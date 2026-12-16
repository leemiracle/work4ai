# 04 — 工具链：Polygraphy、trex 与 ONNX 可视化

## 角色定位
`cookbook/07-Tool`（276 件，图谱 L08+L09+L10）是 TRT 周边工具的样例全集：Polygraphy 153 件是绝对大头，trex 负责引擎 plan 深解析，OnnxGraphSurgeon/OnnxVisualization 管图手术与可视化，ListAPIs 冻结 API 版本快照——四者合起来构成"调试→分析→手术→考古"的完整工具链闭环。

## 内部结构
Polygraphy 按 CLI 子命令组织目录：API/Check/Convert/Data/Debug/DebugWorkflow/Inspect/More/MultiDevice/Plugin/Run/Surgeon/Template/TensorRTRTX——Debug 逐层定位精度劣化、Run 多后端对拍、Surgeon 图手术，`cookbook/07-Tool/Polygraphy/Help.txt` 快照 CLI 帮助，`More/` 18 个进阶条目；每个子命令都有可直接跑的 main.py。trtexec 侧 `cookbook/07-Tool/trtexec/main.sh` 直接驱动基准 CLI，`parse_export_json.py` 解析其导出 JSON，`model-trained-exportLayerInfo.log` 留有真实 layer-info 样本。OnnxGraphSurgeon 是 `01_create_model.py` 到 `14_fold_exporter_subgraphs.py` 的 14 步图手术进阶教程（含 `11_mark_output_to_bisect.py` 二分定位坏层）。trex 15 个子目录编号 00/01/03..15（**跳过 02**）：`01-ReportCardLatency`/`03-ReportCardConvolution`/`04-ReportCardGEMM`/`05-ReportCardMemory`/`06-ReportCardPrecision` 五类报告卡 + `07-CompareEngines`（两代引擎对比）/`08-LayerLint`/`09-ParseTrtexecLog`（吃 trtexec 日志）/`10-ExportToONNX`/`14-EngineArchive`，`get_data.py` 统一取数。

OnnxVisualization 60 件：`cookbook/07-Tool/OnnxVisualization/01-BasicUsage/main.py:31` 从 tensorrt_cookbook 取 OutlineConfig/outline，`:57` 对六层 transformer 折叠重复子图为 local function，`:69` 演示 strictness 四级旋钮，`:111` 用 `OutlineConfig(preprocess=False, subgraph=...)` 控制折叠窗口；`02-ParallelTopology` 验证分支拓扑下折叠正确性；`04-LoopBackend` 实测 flat/function/loop 三种表示的构建代价。`standalone/onnx_outliner/` 13 文件是独立可发布版，与 `cookbook/tensorrt_cookbook/onnx_outliner/`（`__init__.py:39` 被 `from .onnx_outliner import OutlineConfig, outline` 引用）构成双拷贝，`graph_ir.py` 两边逐字节一致。trex 侧 `cookbook/07-Tool/trex/01-ReportCardLatency/main.py:30` 从 tensorrt_cookbook 取报告卡依赖、`07-CompareEngines/main.py:31` 取 `EnginePlan, group_sum, layer_colormap, precision_colormap, summary_dict`——引擎对比的着色/分组/汇总全由共享包供给。

## 外部连接
Python 侧引擎信息经 `utils_engine.py:78` print_engine_io_information/`:174` print_context_io_information/`:269` export_engine_as_onnx（引擎 JSON→ONNX）；trex 能力源自 `cookbook/tensorrt_cookbook/utils_engine_explorer.py`（TREx 派生，CLAUDE.md 明示，`:38-40` 起即 json/ntpath/re 解析三件套）；`cookbook/07-Tool/EngineVisualization/main.py` 把 trtexec --exportLayerInfo 的 layer-info JSON 转 Graphviz/Dagre/yEd 三种视图；NsightSystems 19 件深潜到 nsys sqlite 导出编程分析；ListAPIs（`cookbook/07-Tool/ListAPIs/main.py:18` from tensorrt_cookbook import list_api，`:22-23` 对 tensorrt 与 tensorrt_rtx 各调一次，`:24` polygraphy 被注释）产出 38 份 .pyi 快照，生成器本体在 `cookbook/tensorrt_cookbook/utils_cookbook.py:299`（list_api 定义处）。

## 数据流
plan 文件 → trex 解析 → layer-info/profile JSON → 报告卡（延迟/卷积/GEMM/内存/精度）；.onnx → outliner（graph_ir 抽象层→discover 重复块→rewrite 折叠→verify 验证关卡）→ 可读模型回灌 TRT；版本考古：pip 装某版 tensorrt → list_api 导出 .pyi → diff 相邻版本。

## 设计决策
① 工具样例与工具本体解耦——Polygraphy 是 pip 包，样例只演示调用姿势不维护代码；② outliner 保留 standalone 与内嵌双拷贝：前者独立发布、后者服务包内 import（`OutlineConfig` 是公开 API）；③ trex 编号跳 02 属历史遗留而非缺件；④ ListAPIs 的 .pyi 是**工具产物**，图鉴里明确"不作源码展开"。

## 新人提示
精度问题从 `Polygraphy/DebugWorkflow` 入手（逐层对拍定位劣化层）；性能问题先 trtexec 拿 profile 再用 trex 报告卡归因；模型太大 Netron 打不开时先跑 `OnnxVisualization/01-BasicUsage` 折叠重复子图；研究 API 演化（如 MoE 从哪个版本引入）直接 diff `ListAPIs/output/` 相邻版本 .pyi，比翻 release note 快。

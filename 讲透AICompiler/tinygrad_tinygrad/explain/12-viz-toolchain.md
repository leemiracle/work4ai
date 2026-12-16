# 12 · viz 工具链与工程收尾：离线前端、双剖析链、tinyspec 与零依赖包

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀（viz 内文件写全路径）。本篇收拢外围与工具链组最后一块：viz 如何把编译器 internals 变成浏览器三张视图，tinyspec.tex 如何给方言立形式规范，pyproject 如何收束全仓。

## 一、角色定位

viz 是 tinygrad 的**自省窗口**：`VIZ=1` 记录每次 graph_rewrite 中间态，`PROFILE=1` 在进程退出时 pickle 全部事件并自动唤起 viz（device.py:456-467 的 atexit 链）——07/08 篇的 `launch_viz` 调用最终都落在这层。它不是外挂：serve.py 直接 import UOp/TrackedGraphRewrite/amd 反汇编器（:43-48），**在服务进程里重构编译现场**。

tinyspec.tex（473 行）是另一极：不给实现给承诺——每个 Ops 的 src/arg 形态、派生属性规则、OptOps、collectives 推导全部表格化，标题即纲领 "a single dialect from Tensor programs to Command Buffers"（:30）。工程收尾三件把全仓"少即是多"落到分发与质量侧。

## 二、内部结构

### 离线 CDN 镜像：URL 伪装成本地路径

前端依赖 d3/dagre/highlight.js/markdown-it 八件，但 viz 要无网可用。方案在 `fetch_assets.sh`：`fetch "cdn.jsdelivr.net/npm/markdown-it@15.0.1/..."` 用**完整域名+路径当本地目录名**（curl `https://$1` 下载到 `assets/$1`），index.html 引用写 `src="assets/cdn.jsdelivr.net/..."`（:10-14）——**URL 字符串原样变文件路径**，线上线下零改动。Handler 静态路由（serve.py:705-710）按前缀拼路径直读、防穿越。ONBOARDING 钉过的 chat.html 跨包耦合正始于此：llm 的 chat 页引用同一路径，镜像只在 viz/assets 下，llm 借 viz Handler 这条路由（llm/serve.py:113）才命中——打包配置同样不对称（viz 打包 `assets/**/*`，llm 只打包 chat.html）。

### Worker Blob 拼接契约

图布局是重活，前端挪进 Web Worker，但 worker 不能跨源加载普通 script。解法在 js/index.js:162-173：`fetch` 两份文本（dagre.min.js 与 worker.js），`join("\n")` 后 `URL.createObjectURL(new Blob([...]))` 造 objectURL，`new Worker` 直接吃。**契约是拼接顺序**：dagre 必须在前（worker.js:1 起直接用 `dagre.graphlib`）；`onmessage`（:10-19）收 `{data, opts}` 布局（`layoutCfg`/`layoutUOp`），`postMessage` 回传序列化图后 `self.close()`；文本测量用 `OffscreenCanvas` 当皮尺（:4-7）。

### 服务端：重写树重构与三视图

`VizData`（serve.py:66 起）持有 all_uops 与 rewrite trace；`get_full_rewrite`（:189-203）**逐条重放**重写序列；重写抛异常也产出 `Ops.REWRITE_ERROR` 节点（:197，traceback 进图）——viz 能展示"编译在第七步崩了"的现场。路由在 `do_GET`（:694-720）：`/ctxs` 出步骤树（:712-713）、`/get_profile` 出 pickle（:714）、其余交 `get_render` 动态分发（含 `/graph-rewrites`、`/uops` :107）。

### 双剖析链：SQTT（AMD）与 PMC（NV）

两链都用**函数级延迟导入**隔离重依赖。AMD SQTT：`sqtt_timeline`（:379-470）import `renderer/amd/sqtt` 解码器（:380-382），先用 `elf_loader`（viz 复用 09 篇自研 loader，:555-556）从 kernel ELF 取 `.text` 反汇编出 pc_map（:386-388），wave 事件映射到指令区间（:395）；静态分析从 `.rodata` 解出 VGPR/LDS/Scratch（:660-668）。NV PMC：`pma_timeline`（:529-543）import `extra/nv_pma.decode`（:530），按 **32 cycle/样本的假设**（:536）铺成 `GPC/TPC/SM/WAVE` 行的 stall-reason 区间（:539-542），`MAX_SQTT_PKTS=50000` 封顶（:538）。两链产物归一成 ProfileRangeEvent 流与通用渲染（:241/:274）对接——**硬件方言不同，事件模型统一**；viz/cli.py 解码 profile.pkl 起 serve。

### tinyspec.tex：方言的形式规范

473 行 LaTeX 给 IR 立法：UOp 是 `(op, src, arg, tag)` 四元组、五个派生属性 dtype/shape/device/addrspace/min_max（:38-41）——**03 篇勘误仍适用：源码 UOp 只有 op/src/arg 三个存储字段，tag 在当前 commit 不存在，真正的第四元是 ucache 缓存键里的 `type(arg)`**；规范与实现有代差，以 ops.py 为准。小节按颜色组织算子家族（Source/Call/Movement/Reduce/Load/Store/Ordering/Elementwise/Marker/Codegen），再加派生属性规则（:260）、OptOps（:304）、Common Ops as Compositions（:349）、Collectives（:388）、@function（:430）、Lowering Pipeline（:455）——Store Ops（:125）标注 "the only op with observable side effects"，Call（:67）自比 lambda calculus。

### 工程收尾：pyproject 三条主张

**零运行时依赖**：`dependencies = []`（pyproject.toml:12）。**extras 三级链**：`testing_minimal`（torch/pytest/z3）→ `testing_unit`（引用 `tinygrad[testing_minimal]` 再加 onnx/gguf 等）→ `testing`（再引用 `testing_unit` 加全家桶），extras 自引用逐级放大（:73-105）；`linting/docs/mesa`（pin `tinymesa==25.2.7.2`）/`autogen` 独立；arm/triton/mlperf 三条注释的历史线留在原地（:56-58）。**mutmut 白名单**：`paths_to_mutate=["tinygrad/"]` 但 `do_not_mutate` 排除 codegen/engine/llm/nn/renderer/runtime/uop/viz/device/dtype（:119-131）——变异测试只打 helpers/tensor/mixin/function 稳定内核；ruff 是 comma.ai 血统 lint-only（ONBOARDING 勘误）。

## 三、外部连接

- **上游**：device.py 的 PROFILE atexit（:456-467）、uop/ops.py 的 launch_viz、08 篇 hcq2:511 的 "View Link-Time Patches" 都汇到 viz。
- **横向复用**：elf.py 被 viz 静态分析消费（serve.py:555）；llm/serve.py 继承 VizHandler（:113）；d3+dagre+highlight.js+markdown-it 全本地镜像，fetch_assets.sh 一键重建。

## 四、数据流

`VIZ=1 PROFILE=1 python test.py`：运行期每次 graph_rewrite 落 RewriteTrace、每个 alloc/kernel/批次落 ProfileEvent（07 篇）→ 退出时 atexit 先 launch_viz 再 finalize_profile pickle 全部事件（device.py:463-467）→ viz/cli.py 读 pickle 建 VizData 起 HTTP → 浏览器加载镜像资产，index.js `initWorker`（:162-173）造 Blob Worker → `/ctxs` 拿步骤树，点开一步触发 `get_full_rewrite` 重放，UOp DAG 交 Worker 布局后 d3 渲染；profiler 页 `/get_profile` 拿归一化事件流画时间线。AMD 用户点开 kernel 源码视图时 `amd_decode` 现场反汇编 ELF `.text` 并叠加 VGPR/LDS 元数据（:660-668）——静态分析与动态 trace 同页合流。

## 五、设计决策

- **URL 即路径的镜像方案**：比改写引用或 npm 打包都轻——离线可用靠目录结构伪装，版本漂移由 pin 死的 URL 版本号兜住；代价是镜像更新要手跑脚本。
- **Worker Blob 拼接而非 importScripts**：绕开 worker 跨源限制且不要求资产服务带 CORS。契约极简（顺序+全局名）但也脆：worker.js 顶部出现 ESM import 或 dagre 改名立即断。
- **重写重放而非快照转储**：viz 存 trace 不存每步全图，按需重放（:189）——存储小、可回放任意步，代价是每步打开都跑一遍重写（通常毫秒级）。
- **剖析链统一事件模型**：SQTT/PMC/profile_marker 三源归一 ProfileRangeEvent，渲染器对硬件无感；硬件方言封闭在两个延迟导入的解码函数里。
- **规范与实现允许代差**：tinyspec 的 tag 字段早于实现演进被删（03 篇勘误），spec 没跟着改——"living definition"（ops_python.py）优先于 LaTeX；spec 是意图记录不是 API 文档。

## 六、新人提示

1. 起 viz 最短路径：`VIZ=1 python -m tinygrad.llm -m llama3.2:1b --benchmark 64,8`——既产重写树又产 profile；或 `python -m tinygrad.viz <profile.pkl>`。
2. 重写树里 REWRITE_ERROR 节点（:197）不是 viz 的 bug，是那次编译真的抛了——点开看 traceback 是调试 codegen 的捷径。
3. 读 tinyspec 先读 Store Ops（:125）与 Lowering Pipeline（:455）两节；对照 ops_python.py 读，不一致信源码。

---
*understand 流水线 explain 工人 · 外围与工具链组 6/6 · 2026-11-18*

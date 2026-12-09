# mergekit 新人上手指南（ONBOARDING）

> 仓：`arcee-ai/mergekit` v0.1.5（pyproject.toml:10），LGPL-3.0-only，本地路径 `/usr-data/data2/aiplus/model-ops/repos/arcee-ai/mergekit`。本指南基于全量源码通读（15 层知识图谱 + 8 篇 explain 精读），行号锚均经 `nl -ba` 核实。

## 1 这是什么项目

mergekit 是 Arcee AI 的**预训练模型合并工具包**：把多个同族 LLM 的权重按数学方法组合成一个模型，产物保持单模型推理成本。README 的核心卖点与代码事实一致——out-of-core 设计（纯 CPU 可跑、最少 ~8GB VRAM）、arithmetic/spherical/task-vector 三大流派 20 个注册方法、支持 100+ 常见架构（62 份 JSON 声明式清单 + auto 推断兜底）、LoRA 输入在加载时先融合、layer 切片拼装、tokenizer 对齐、MoE 上变换、词表外科、进化式合并等衍生工具一应俱全。

定位一句话：**「权重空间的 ETL 管线」**——输入是 HF checkpoint 引用，中间是张量流图，输出是可直接 `from_pretrained` 的标准模型目录。它不训练、不推理（evo 的 lm-eval 评分是唯一例外），只做张量变换。

规模：mergekit/ 主包 60 余文件、约 1.6 万行；测试 5115 行（tests/ 下 20+ 文件）；Python 3.10+（ruff target py310，pyproject.toml:77）。原作者是 cg123（Charles Goddard），后归入 Arcee AI——pyproject.toml:38 的 repository 还指着旧 org `cg123/mergekit`，是改姓痕迹非镜像错。

## 2 五分钟架构

```mermaid
flowchart LR
    YAML["YAML 配置<br/>mergekit-yaml"] --> MERGE["merge.py::run_merge"]
    MERGE --> ARCH["architecture/<br/>62 JSON 清单 + auto 反推"]
    MERGE --> PLAN["plan.py::MergePlanner<br/>逐权重生成任务链"]
    PLAN --> TOK["tokenizer/<br/>并集词表+置换表"]
    PLAN --> GT["GatherTensors<br/>逐模型读张量"]
    TOK --> PV["PermutedVocabulary<br/>词表对齐"]
    GT --> PV
    PV --> EMIT["ExecuteMergeMethodTask<br/>task_adapter"]
    EMIT --> KERNEL["merge_methods/<br/>20 方法内核"]
    EMIT --> SAVE["SaveTensor → TensorWriter<br/>safetensors 落盘"]
    SAVE --> CARD["card.py<br/>模型卡 README"]
```

主链路一段话：`run_merge`（merge.py）先经 `get_architecture_info`（merge.py:42）解析架构清单（JSON 查表→auto 反推，architecture/__init__.py:70-92），再由 `MergePlanner.plan()` 为**每个输出权重**生成「gather→词表对齐→合并→保存」任务链，连同 tokenizer 任务一起交给 `graph.Executor`（线程池调度、按依赖分层执行），最后 `TensorWriter` 流式写盘＋生成模型卡（merge.py:99-109）。

关键认知三条：① **一切皆任务图**——合并是 DAG 上的一批张量任务，方法内核只是图里的一种节点；② **out-of-core 优先**——任何时刻只在内存保留当前张量与 scratch，大模型合并不需要大内存；③ **架构清单是解耦层**——内核不认识 Llama/Qwen，只认识「带词表轴的张量」，架构差异被 WeightInfo 清单吸收。

## 3 目录地图

| 路径 | 职责 | 深读 |
|---|---|---|
| `mergekit/merge.py` | run_merge 主编排、模型输出 config 生成 | explain-02 |
| `mergekit/config.py` | MergeConfiguration/InputSliceDefinition 等 YAML 词汇 | explain-01 |
| `mergekit/options.py` | MergeOptions 全局选项（CLI/代码共用） | explain-01 |
| `mergekit/common.py` | ModelReference、dtype/加速器工具 | explain-01 |
| `mergekit/plan.py` | MergePlanner 任务规划（含 in-memory 变体） | explain-02 |
| `mergekit/graph.py` | Executor/Task DAG 基础设施 | explain-02 |
| `mergekit/io/` | LazyTensorLoader/TensorWriter/ShardedTensorIndex | explain-02 |
| `mergekit/multigpu_executor.py` | 多 GPU 任务调度执行器 | explain-02 |
| `mergekit/architecture/` | WeightInfo 四层词汇+JSON 加载+auto 反推+v5 键折算 | explain-05 |
| `mergekit/_data/architectures/` | 62 份架构 JSON 清单（包数据） | explain-05 |
| `mergekit/tokenizer/` | 并集 tokenizer+置换表+词表重排 | explain-05 |
| `mergekit/vocabulary.py` | 词表轴视图工具（两包共享） | explain-05 |
| `mergekit/merge_methods/` | 方法框架（base/registry/easy_define）+12 内核文件 | explain-03/04 |
| `mergekit/sparsify.py` | GTA 稀疏化后端 | explain-04 |
| `mergekit/tokensurgeon/` | 九种词表嵌入跨空间近似 | explain-06 |
| `mergekit/moe/` | MoE 上变换四输出架构+路由器 | explain-07 |
| `mergekit/evo/` | CMA-ES 进化合并（已弃用） | explain-07 |
| `mergekit/scripts/` | 11 个 CLI 入口（pyproject.toml:41-51） | explain-06/07/08 |
| `mergekit/card.py` | 模型卡/LoRA 卡生成 | explain-08 |
| `mergekit/parameter_resolver.py` | 参数作用域解析（global/conditional/per-tensor） | explain-03 |
| `tests/` | 5115 行 pytest（数值回归+单元） | — |

## 4 核心子系统深读

**方法框架（explain-03/04）**：`merge_methods/base.py` 是词汇表——`MergeMethodSpec`/`InputContract`（min/max_inputs、base 可选性）/`OptionalTensorPolicy`（缺输入怎么办）/`ParameterScope`（SHARED vs NON_BASE，决定 YAML 参数是单值还是 per-model）；`@merge_method` 装饰器（easy_define.py:139-153）从函数签名**推导**参数表，函数体即内核。registry.py:46-133 导入期注册 20 个方法值：12 个单例 + GeneralizedTaskArithmeticMerge 的 8 个实例化变体（linear/task_arithmetic/ties/dare_ties/della 系……）。内核数学四族：加权平均（linear/passthrough）、球面（slerp/nuslerp/multislerp/karcher）、任务向量（GTA 8 实例+sce，共享 sparsify.py）、独立族（model_stock/nearswap/arcee_fusion/ram/ramplus_tl）。

**任务图与 IO（explain-02）**：`graph.Executor` 拓扑分层+线程池，`Task` 协议四方法（arguments/execute/group_label/uses_accelerator）；IO 层 `LazyTensorLoader` 零加载读索引、`TensorWriter` 支持分片/异步写。词表轴对齐是隐形的重头戏：`BuildTokenizer`（tokenizer/build.py:284-301）产出置换表 `p[新id]=旧id`（-1 哨兵），`PermutedVocabulary`（tokenizer/embed.py:21-116）逐 token 重排行、缺词填默认嵌入、pad 行填全词平均——内核看到的永远是已对齐的同形张量。

**架构清单系统（explain-05）**：62 份 JSON 声明式清单覆盖主流架构（`${layer_index}` 模板+±1 算术，json_definitions.py:111-136）；查不到时 `infer_architecture_info`（architecture/auto.py:177-304，lru_cache）从 checkpoint 张量名反推；transformers v5 的改名注册表经 conversion.py 折算非标准 checkpoint 键。新增架构通常只需复制一份 JSON。

**数值契约（explain-03）**：scratch dtype「float64 仅当输入是 float64 否则 float32」贯穿所有内核；批内核（linear/slerp）走 batching.py 打包成 `[output, *shape]` 一次算；组内核逐 TensorGroup 调；三处同款 `torch.where` 提前掩护注释（slerp.py:65-67 等）保 backward 不产 NaN。

**衍生工具线（explain-06/07）**：tokensurgeon 整体换词表（四桶分配+九种跨空间近似）；moe 把 dense 模型装配成 MoE（路由权重=提示词隐状态方向，router.py:72-152）；evo 用 CMA-ES 优化合并超参（已挂 DeprecationWarning，evolve.py:151-155）。

**CLI 层（explain-08）**：10 个安装入口，四薄壳（yaml/legacy/bakllama/layershuffle）只做配置翻译，三厚壳（multimerge/extract_lora/merge_raw_pytorch）直接用 Executor 积木自建任务图，fill_missing_params 未注册入口（张量级 VLM 回填）。

## 5 新人第一周路线

**Day 1**：装环境（`pip install -e ".[dev,test]"`）；跑 README 的最小 slrp 例子过瘾；通读 README 的 YAML 格式节（README.md:150 附近起）与 config.py 对照。
**Day 2**：精读 explain-01/02；用 debugger（或加 print）跟一次 `run_merge`：`get_architecture_info`→`MergePlanner.plan()`→看 `plan` 打印的任务链；理解「每权重一条 gather→merge→save 链」。
**Day 3**：精读 explain-03/04；跑 tests/test_basic_merges.py 看内核怎么被测；用 api.py 的 `merge_state_dicts` 在内存里玩 linear/ties 感受参数作用域（SHARED vs NON_BASE）。
**Day 4**：精读 explain-05；挑一份 `_data/architectures/llama.json` 对照 base.py 词汇读；故意配一个未知 model_type 跑 merge 看 auto 推断日志。
**Day 5+**：按需深入——加新合并方法（CONTRIBUTING.md 有官方流程：内核+registry 注册+文档+测试四件套）、玩 moe/tokensurgeon、读 multimerge 学任务图自建。

日常排错入口：`Unable to load tokenizer` → tokenizer 对齐（explain-05 §6.3）；`No architecture config available` → auto 推断被 filterwarnings 静默（pyproject.toml:89）；词表警告 → embed.py:106-108；GPU OOM → options 的 device/read_to_gpu/low_cpu_memory 组合（explain-01）。

## 6 构建与测试

- **安装**：`pip install -e .`；可选组 dev（ruff==0.14.2+pre-commit）、test（pytest 8）、evolve（ray/cma/lm_eval/wandb）（pyproject.toml:32-35）。
- **测试**：`pytest`——testpaths=tests（pyproject.toml:91），5115 行；核心是 test_basic_merges.py（各方法数值回归，小模型真实跑）与 test_graph/test_batched_merges 等单元面；filterwarnings 压掉 huggingface_hub 弃用噪声与 auto 推断警告（:85-90）。
- **Lint**：ruff，line-length 88、仅开 isort 规则（`select = ["I"]`，pyproject.toml:80-81）——本仓 lint 极宽松，格式不是 review 项。
- **打包**：setuptools；`mergekit/_data/architectures/*.json` 与 `_data/chat_templates/*.jinja`（5 份内置聊天模板，merge.py:188-198 按短名展开）以包数据随 wheel 发布（三枚零字节 `__init__.py` 是标记）。
- **无 CI 魔法**：没有 Makefile/tox，一切就是 pip+pytest+ruff。

## 7 设计哲学与坑

**哲学五条**：① out-of-core 压倒一切——宁可多几次磁盘往返也不整模型驻留；② 声明式优先——架构 JSON、方法注册、参数作用域全是「数据不是代码」；③ 优雅降级——架构查不到就推断、Qwen 输出架构缺依赖就少注册一个（moe/__init__.py:9-21）、未注册方法在模型卡里降级为纯文本（card.py:101-104）；④ 数值诚实——UNSFAE 选项显式命名（`--unsafe-truncate-embeddings`，options.py:20）、防刷榜旗语全文自我讽刺（evolve 的 `--i-understand-the-depths-of-the-evils-i-am-unleashing`）；⑤ 兼容层只翻译不扩散——legacy/bakllama 在门口转成标准配置，内部只有一种配置语言。

**重点设计：merge_methods 的延迟导入破环**。`mergekit/merge_methods/__init__.py:4` 第一件事就是 import 同包的 api.py；而 api.py 与 task_adapter.py 都需要调 `merge_methods.get()`（注册表查找）。若在模块顶层写 `from mergekit import merge_methods`，api.py 会在父包 `__init__` **尚未执行完**时拿到半初始化模块——`get`（在 __init__ 后段才从 registry 绑入）彼时还不存在，import 直接炸。解法是三处函数内延迟导入：task_adapter.py 的 `validate_configured_inputs :69-76`（`:71`）、`uses_accelerator :84-87`（`:85`）、`execute :89-98`（`:92`），以及 api.py 的 `merge_tensors :42-45`（`:43`）、`merge_state_dicts :78-81`（`:79`）——把查找推迟到**调用时**，此时父包必然已完整初始化。代价是每次调用多一次 sys.modules 命中（可忽略），收益是 task_adapter/api 可被任何顺序导入（plan.py:33 就在包外直接 import task_adapter）。改这块时切记：**不要把这些 import 提升到模块顶层**，也别让 base.py 反向 import task_adapter/api，环会立刻回来。

**已知坑（源码实证）**：
1. tokensurgeon 三处潜在 bug：john_hewitt 非 PD 降级分支 `len(int)` 必炸（tokensurgeon.py:274）、STB 方法把 options 对象传给 `k: int` 形参（tokensurgeon.py:466-474 ↔ token_basis.py:75）、estimate_pos_id_best 择优逻辑是死代码（rope_helpers.py:193-235）；CLI 默认 omp 与 Options 默认 common_interpolation 不一致（:590 vs :88）。
2. README 方法表（README.md:344-358）漏 ram/ramplus_tl 两个 2026 新方法——registry.py:19 有导入，直接在 YAML 写方法名可用。
3. 入口名三坑：mergekit-multi 的 click 命令名是 mergekit-multimerge（multimerge.py:63）；bakllama 无前缀；fill_missing_params 无安装入口。
4. multimerge 的 lazy 短路只查文件存在不查完整性（multimerge.py:40-49）——中断重跑前手动清可疑中间目录。
5. multimerge/merge_raw_pytorch 用裸进程内 Executor（cpu/cpu），大模型并不会因为 CLI 层而丢 GPU——加速由内层 run_merge 的 options 控制。
6. moe 的 monkeypatch 无卸载机制且 patch 的是 lm_eval 类本身——同进程后续 lm-eval 评估都被影响。
7. 卡模板两代 org 并存（card.py:20 cg123 vs :46 arcee-ai）+ pyproject.toml:38 repository 指旧 org——上游文档债，本地别误当 fork 证据。

## 8 深入索引

八篇 explain 与 15 层图谱的对应（work4ai/讲透ModelOps/arcee-ai_mergekit/explain/）：

| 篇 | 图谱层 | 内容 |
|---|---|---|
| explain-01 | 项目总览/配方 schema/共享基础工具 | README、config、options、common |
| explain-02 | 合并主流程编排/计算图与张量 IO | merge、plan、graph、io、multigpu |
| explain-03 | 方法框架与 API/数值契约与预处理 | base、registry、easy_define、api、task_adapter、batching 等 10 文件 |
| explain-04 | 合并方法内核 | 12 内核+sparsify，四族分组 |
| explain-05 | 架构定义层/tokenizer 层 | architecture 6+tokenizer 6+vocabulary+62 JSON |
| explain-06 | token 外科 tokensurgeon | CLI 846 行+8 模块，含三 bug 实证 |
| explain-07 | MoE 上变换/进化式合并 evo | moe 10 文件+evo 7 文件+两入口 |
| explain-08 | CLI 脚本层/model card 与数据包 | scripts 8 个+card+_data |

图谱本体在仓内 `.understand-anything/knowledge-graph.json`（15 层/16 步 tour）；本 ONBOARDING 与 explain 系列的所有行号锚均可用 `nl -ba <文件> | sed -n 'a,bp'` 复核。上手指引：先本篇→explain-01/02 建主干→按需跳 03-08。

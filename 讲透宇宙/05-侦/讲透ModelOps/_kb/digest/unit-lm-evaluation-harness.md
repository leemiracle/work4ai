---
unit: unit-lm-evaluation-harness
title: lm-evaluation-harness ONBOARDING（EleutherAI/lm-evaluation-harness @d6de8164）
type: audit
source: ../EleutherAI_lm-evaluation-harness/onboarding/ONBOARDING.md
level: 工程
topics: [LLM 评测, lm-eval, 基准测试, simple_evaluate, 任务即 YAML, 模型后端, 注册表, 请求过滤, 去污染, few-shot]
related: [card-03-understanding, doc-00-overview]
---
# lm-evaluation-harness：任务×后端统一评测管线的图谱单元
EleutherAI/lm-evaluation-harness @d6de8164（包名 `lm_eval`，版本 0.4.14.dev0）的 understand 图谱 ONBOARDING，114 文件入图（L3）。要跑学术基准、加任务 YAML、接模型后端或排查注册名报错时先读。

## 根本价值
事实上的开源 LLM 评测标准框架：把「一组学术基准任务」×「任意模型后端」统一到请求/过滤/聚合一条管线，是 Open LLM Leaderboard 的评测后端（L7）。独特之处：请求四类型、后端三族 32 文件、任务目录行走发现、注册三通道都拆到源码行（L23、L35、L53、L63-67）。

## 关键结论
- 定位：事实上的开源 LLM 评测标准框架、Open LLM Leaderboard 的评测后端（L7）；README 自述支持 60+ 学术基准与 transformers/Megatron/vLLM/商用 API/PEFT 等后端（L7）。
- 双入口汇到同一函数：CLI `lm-eval`/`lm_eval` 双控制台入口都指向 `cli_evaluate`（L11）；Python API `simple_evaluate`（`evaluator.py:55`）由包门面 `__getattr__` 惰性导出（L12）。
- 一次评测七步：CLI 分发 → 收进 `EvaluatorConfig` → `get_model` 经 `MODEL_MAPPING` 37 条惰性路径实例化 → 任务装载产出 `Instance` → `evaluate` 按请求类型分桶 `getattr` 分发 → `apply_filters` 过滤 → 沿组树聚合、`EvaluationTracker` 落盘（L20-26）；`request_type` 仅四种：`loglikelihood`/`loglikelihood_rolling`/`generate_until`/`multiple_choice`（L23）。
- API 契约层：`LM` 抽象三方法、`TemplateLM` 补 tokenize＋打分样板（L51）；YAML 驱动的 `ConfigurableTask` 覆写三关键方法（L52）；`Registry` 六实例＋四个注册器（L53）；`mean`/`weighted_perplexity`/`bits_per_byte` 是带 `@register_aggregation` 的两行函数——「指标名即注册名」（L54）。
- 模型后端三族（HF 系/推理引擎/远端 API 共 32 文件，L35）：注册三条路并存——`@register_model` 装饰器、`MODEL_MAPPING` 惰性路径、entry-point 插件（L63）；`HFLM(TemplateLM)` 是全仓枢纽、八个直接子类（L65）。
- 任务发现不靠注册表而靠目录行走：`TaskManager` 构造时扫描 `lm_eval/tasks/` 建索引、按名/glob/文件路径/内联 dict 实例化（L84）；本版没有 `register_task`/`TASK_REGISTRY`，scripts 两处引用是遗留死引用（L53）；「任务即 YAML」——`TaskConfig` 继承 dict、`!function` 标签让 YAML 挂 Python 函数（L103）。
- 重坑（模型注册类名失配）：`hf-audiolm-qwen` 与 `ipex` 两条惰性路径的类名在模块里不存在，实例化即 `AttributeError`；`neuronx` 能解析但拿到的是上游 optimum 类而非 `NEURON_HF` 包装类（L68、L105）。
- 其余坑（源码现核）：去污染存档存文件名而非 n-gram、清洗脚本 ImportError 死链、`decontaminate` 过滤器存根、wandb assert 后分支不可达、两采样器存根、多模态只认 `hf-multimodal`/`vllm-vlm`（L105）。
- 设计哲学四条：惰性导入贯穿全仓、一切组件走注册表、任务即 YAML、后端只对 `LM`/`TemplateLM` 契约编程（L103）。

## 去哪查
- L1-3 文首：HEAD 钉版／入图范围／行数口径
- L5-15 §1 这是什么项目：定位＋双入口
- L16-27 §2 五分钟架构：一次评测的七步旅程
- L28-41 §3 目录地图：图谱 13 层归并七组
- L42-85 §4 核心子系统深读
- L44-47 ① 包门面与 CLI 入口
- L48-56 ② API 契约层：Instance/LM/Task/Registry/metrics
- L57-60 ③ 评测主循环：simple_evaluate→evaluate
- L61-69 ④ 模型后端三族与注册机制＋类名失配坑
- L70-73 ⑤ 请求过滤与提示库
- L74-77 ⑥ 配置、缓存与结果记录
- L78-81 ⑦ 去污染与数据清洗
- L82-85 ⑧ 任务目录壳：目录行走发现任务
- L86-93 §5 新人第一周路线：14 步导览排 5 天
- L94-100 §6 构建与测试：十四核心依赖＋31 组可选
- L101-108 §7 设计哲学与坑：四哲学＋十一条坑＋图谱口径
- L109-113 §8 深入索引
- explain 12 篇覆盖「仓根配置→门面/主循环→API 契约→三类后端→过滤/提示→配置/缓存/记录→去污染→CLI→任务壳→辅助脚本」全链；图谱在本地克隆 `.understand-anything/knowledge-graph.json`（893 节点/1262 边/13 层/14 步导览）。

## 何时来查
- 问「怎么跑一次评测／加自定义任务」→ 本 digest → L16-27 ＋ L84
- 问「接新模型后端怎么写、注册通道有几条」→ L61-69
- 问「某注册名实例化报错／已知坑」→ L68、L105
- 问「评测工具在模型理解研究线怎么选」→ 本 digest → card-03-understanding

## 局限与勘误
- 图谱口径：`lm_eval/tasks/<task>/` 各任务子目录未入图（图里只有顶层 6 文件）、`tests/` 与 `docs/` 未入图，小函数不建节点；引用未入图内容本文均注明（L3、L99、L107）。
- 坑清单自述「全部源码现核」（L105），各条未运行（见单元 README）；行数口径＝`nl -ba` 末行（与 `wc -l` 一致，均经复核）（L3）。
- 既有 DeepWiki 单元只作背景参考、勿复制断言（L113）。
- 单元 README 验收：全锚 981 个全界内 0 坏（约 980 条整行对读后修订了工人初稿成片锚错位）；行数口径更正 21 处（批工人 `split('\n')` 多算 1）；图谱 validator 0 issues、fingerprints 114 文件全入图（见单元 README）。

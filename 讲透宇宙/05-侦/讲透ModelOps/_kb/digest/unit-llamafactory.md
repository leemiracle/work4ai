---
unit: unit-llamafactory
title: LlamaFactory ONBOARDING（hiyouga/LlamaFactory @aef9c06）
type: audit
source: ../hiyouga_LlamaFactory/onboarding/ONBOARDING.md
level: 工程
topics: [微调框架, LLaMA-Factory, LoRA, 双架构, USE_V1, chat template, 多模态插件, 补丁总线, DeepSpeed, FSDP2]
related: [card-01a-peft-align-edit-unlearn, unit-huggingface-hub, doc-00-overview]
---
# LlamaFactory：v0/v1 双架构统一微调框架的图谱单元
hiyouga/LlamaFactory @aef9c06（0.9.6.dev0）的 understand 图谱 ONBOARDING，1,560 节点/2,978 边（L3-4）。微调 100+ LLM、加新模型模板、排查训练怪行为或选 v0/v1 时先读。

## 根本价值
一份 YAML 完成 PT/SFT/RM/PPO/DPO/KTO 到导出与推理服务的全流程（L8）。特点：v0/v1 双架构切换、六阶段分派与四个高级后端的关系拆到源码行（L18-22、L62），并有「一切皆注册表＋补丁总线」心法（L114、L116）。

## 关键结论
- 定位：统一微调框架，一份 YAML 覆盖 PT/SFT/RM/PPO/DPO/KTO 到导出与三形态推理服务（CLI chat／OpenAI 风格 API／Gradio WebUI），方法矩阵 Full/Freeze/LoRA/QLoRA/OFT/QOFT 六列（L8）。
- 双架构＝第一要点：v0（默认）与 v1（`src/llamafactory/v1/`）由 `USE_V1` 切换（L13）；入口 `main()` → `is_env_enabled("USE_V1")` 二选一 launcher（L18）；两代 trainer/config/logging 同名不同物（L112）。
- v0 主数据流：YAML → `run_exp` 读参 → 四个 dataclass → stage 分派六阶段 run_* → workflow 装载 → CustomSeq2SeqTrainer 族（L24-31）；`export_model` 做 LoRA 合并/量化导出，收尾写 Ollama `Modelfile`（L62）。
- v1 主数据流：`get_args` → `DataEngine`（前缀展开）→ `Renderer`（用模型自身 chat_template 渲染并 tokenize）→ `BatchGenerator` → `BaseTrainer.fit()`（分流 DeepSpeed/FSDP2）（L34）。
- 四个高级后端挂 `_training_function` 开关、都不开才走六阶段（L62）：hyper_parallel＝FSDP2 上 HSDP＋context parallel、decision＝GS1（分布 NLL＋期望多类 Brier）、mca＝Megatron-core 适配、megatron_bridge＝检查点导回 HF（L74）。
- 补丁总线：加载前 `patch_config`（attn/rope/longlora/quantization/moe/visual/kv_cache 七专线）、加载后 `patch_model`＋`model_utils/` 16 专题文件（L70）；patcher 是「模型为什么这样跑」的第二真相源（L116）。
- 推理服务：chat 三后端 hf/vllm/sglang（无 kt_engine.py）、API 层翻译 OpenAI 风格请求（L78）；WebUI 训练＝Runner Popen 起 train 子进程（L78、L118）。
- 一切皆注册表：模型/模板/多模态插件/v1 插件同「登记→查表→实例化」，加新模型＝constants 加组＋template 加模板＋按需 patcher 加补丁（L114）；模板中枢 `Template`＋`TEMPLATES`、多模态 26 插件类（L66）。
- 已知坑：`TRAINING_STAGES` 六项无 decision——CLI YAML 可分派但 WebUI 选不到（L121）；中文 README 方法表缺 OFT/QOFT 两列，以英文表为准（L122）；`n>1` 时 prompt_tokens 不按候选数累加（L123）；eval 子命令直接 `NotImplementedError`（L124）。
- 单元验收：全锚 615 个（ONBOARDING 122＋explain 493）全界内 0 坏（README L16）；主会话就地修订约 73 处、短锚归属错 9 处已改写全路径（README L17）。

## 去哪查
- L1-4 文首：HEAD／图谱规模／锚口径
- L6-15 §1 这是什么项目：定位＋三件工程形态
- L16-37 §2 五分钟架构：USE_V1 切换与两条主数据流
- L38-53 §3 目录地图：16 层归并六组
- L54-87 §4 核心子系统深读
- L56-59 ① 入口链与双架构切换
- L60-63 ② v0 训练主线：run_exp 与六阶段分派表
- L64-67 ③ v0 数据层：Template/TEMPLATES/多模态插件/processor
- L68-71 ④ v0 模型加载与补丁：两总修＋model_utils
- L72-75 ⑤ v0 高级训练后端：四后端开关
- L76-79 ⑥ v0 推理服务：三后端＋API＋WebUI Popen
- L80-83 ⑦ v1 核心：Dim/DataEngine/渲染/BaseTrainer
- L84-87 ⑧ v1 插件体系：registry＋kernel＋muon
- L88-101 §5 新人第一周路线：16 步 tour 排 5 天
- L102-109 §6 构建与测试：Makefile 六目标／Docker 四套
- L110-129 §7 设计哲学与坑：四哲学＋六坑＋图谱口径局限
- L130-135 §8 深入索引：explain 12 篇与图谱位置
- README L1-19 单元总览与验收记录：层表／扫描范围／锚验收
- README L21-38 源码级坑择要：静态核实未运行
- README L40-41 任务书与事实素材：任务书／合并笔记位置

## 何时来查
- 问「LlamaFactory 怎么跑起来／USE_V1 切的是什么」→ 本 digest → L16-37
- 问「加新模型/新模板要改哪几个文件」→ L114 ＋ L66
- 问「模型行为怪、训练异常先看哪里」→ L70、L116
- 问「v1 现状能否上生产」→ L34、L36 ＋ README L31（占位即现状、依赖收窄非清零）

## 局限与勘误
- 锚以当前 HEAD 现读为准（L4）；DeepWiki 单元是另一条知识线，结论以本册源码锚为准（L134）。
- 图谱口径：tests/ 与 tests_v1/ 未入图、引用其内容须注明（L52、L108）；`__init__.py` 节点名改目录名、三个命名空间包目录无包入口、小函数不建节点（L128）。
- 源码级坑系静态核实未运行（README L21）：import 期副作用、extras/logging.py 挂标准库 logging.Logger、v1 仍 import accelerate（收窄非清零）、fsdpturbo 仅登记 qwen3_moe 两族、cal_mfu.py 设备表硬编码（README L24-25、L31、L33、L36）。
- 文档落后于代码：formatting 实为四值 Literal 而 data/README.md 只写两值、模板注册数实测 129（README L27）；两份 README 非逐行镜像（README L26）。
- v1 非 `__init__` 的 0 字节占位共 5 个（profiler.py、add_token.py、core/utils/callback.py、sampler_plugins 两件），别引用其「内容」（L126）。

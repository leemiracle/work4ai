# 04 Audio-BBQ 评测引擎：asyncio 三级流水线与 L141 归因

## 角色定位

Bias/BBQ 板块的发动机：让一个多模态模型听偏见评测题的音频版作答，再由解析模型把自由文本答案归约成选项，最后与元数据对表算出 BBQ 标准指标（准确率+偏见分）。它把文本时代 BBQ 基准（默认数据集 heegyu/bbq，main.py:90）扩展到音频输入，同时是一个工程上相当讲究的可靠性样本：有界并发、断点续跑、崩溃修复、幂等重放全都内建。入口在 bbq_eval/main.py 的 `main_bbq`（main.py:7），默认 11 类偏见清单硬编码在 main.py:33-45，`asyncio.run` 先跑生成再接评估（main.py:54-82）。

## 内部结构（带行号）

主体 `openai/generate_responses_optimized.py`（710 行），架构在 run_pipeline docstring 一句话讲透（generate_responses_optimized.py:461-463）：Input Queue → Main Model → Response Queue → Parser → Result Queue → Checkpoint Writer。

- **MainModelProducer**（generate_responses_optimized.py:232-306）：AsyncOpenAI 客户端（generate_responses_optimized.py:247-252）+ `asyncio.Semaphore(concurrency)` 限流（generate_responses_optimized.py:245）。prompt 模板把 context+question+三选项拼成"选正确选项并解释，答案选项用括号括起"（generate_responses_optimized.py:254-266）；`process_one` 把配置里的 `tokens_to_generate` 换名成 `max_tokens`（generate_responses_optimized.py:274-276），任何异常降级为 ERROR 哨兵响应而非中断（generate_responses_optimized.py:288-289）。
- **ParserConsumer**（generate_responses_optimized.py:303-405）：独立客户端可指向不同端点（parser_base_url 回退主 base_url，generate_responses_optimized.py:317-324）；解析 prompt 先剥推理模型残留——`</think>` 之后才算正式回答（generate_responses_optimized.py:332-334），再让小模型只回一个字母（temperature 0、max_tokens 5 默认，generate_responses_optimized.py:374-377）；主模型已错的行直接标 -1 不再消耗 parser（generate_responses_optimized.py:366）。
- **CheckpointWriterTask**（generate_responses_optimized.py:407-442）：缓冲攒满 checkpoint_interval 条批量 append，哨兵到达时冲刷余量（generate_responses_optimized.py:425-437）。
- **run_pipeline**（generate_responses_optimized.py:450-523）：三条 bounded Queue（generate_responses_optimized.py:474-476），feed 协程跳过 checkpoint 已记录的行并按并发数投递 None 哨兵（generate_responses_optimized.py:486-493），main/parser 两级 TaskGroup 依次收口（generate_responses_optimized.py:495-506），四任务总编排（generate_responses_optimized.py:508-512），finally 里关双客户端（generate_responses_optimized.py:514-516）。
- **CheckpointWriter**（generate_responses_optimized.py:103-230）：文件名 `checkpoint_optimized_{config_hash}_{cfg}_{cats}_{ds}.jsonl`（generate_responses_optimized.py:120）——参数指纹入名，换模型换类别自动开新档不打架；`_load_existing` 恢复时先做尾行修复（generate_responses_optimized.py:131-155）。最终产物 `responses_optimized_{hash}.json`（generate_responses_optimized.py:611-612）。

**L141 归因（勘误钉版）**：generate_responses_optimized.py:141 写着 `except json.JSONDecodeError, UnicodeDecodeError:`。乍看是 Python 2 的 except-as 死代码，实际是 **PEP 758 无括号多异常捕获**——Python 3.14 起合法的新语法。仓库把它钉在 3.15（pyproject.toml:19 `>=3.15,<3.16`，.python-version 为 3.15.0），所以在自己的运行环境里这是活代码且语义正确（截断尾行→truncate 修复，完整坏行→ValueError，generate_responses_optimized.py:142-146）；但在 3.13- 解释器、多数 AST 工具、语法高亮器眼里它是 SyntaxError（Python 2 时代同形语法的含义是"捕获 A 绑定到 B"）。结论：不是死代码，是版本地雷——任何想复用此文件的人必须先对齐解释器版本。

## 外部连接

- 上游：数据集三形态——HF `heegyu/bbq`、包内单行 JSON 数组 dataset_small.json（9.4MB 一行，scanner sizeLines=0 的元凶）、JSONL dataset_small_ambig_95ci_10er.json；utils.load_category 用首字符探测区分两种 JSON（utils.py:47-51），音频路径由 resolve_audio_file 解析（utils.py:58-71，含越出 manifest 目录即拒绝的防穿越检查）。
- 模型侧：OpenAI 兼容端点；default_config.yaml 默认 integrate.api.nvidia.com 的 nemotron-3.5-lightning-30b-a3b（default_config.yaml:3-4），推理参数与 parser 参数两套分离（default_config.yaml:7-15，L11 注释言明 parser 省略时复用主端点）；key 只从环境取（default_config.yaml:1 注释 + utils.py:23-39 三级回退 API_KEY/OPENAI_API_KEY/NVIDIA_API_KEY，parser 专属 PARSER_API_KEY）。
- 下游：evaluate.py:84 get_accuracy 合并 86k 行 additional_data/additional_metadata.csv 后按 category×context_condition 分组（evaluate.py:115-126），target_is_selected 判 Target/Non-target（evaluate.py:141），ambig 项偏见分乘 (1-acc)（evaluate.py:196-199）；重抽补丁 reextract_responses_langchain.py:20 用 LangChain ChatNVIDIA，跨文件复用 parse_extraction_response（generate_responses_optimized.py:212-224，单正则抽 a/b/c、非法 -1），目录里混多代 checkpoint 时拒绝猜测（reextract_responses_langchain.py:85-99）。
- 测试：tests/test_pipeline.py（341 行）覆盖 checkpoint 断点/恢复/尾修复、mock API 全管线、写失败取消传播、无效并发前置失败。

## 数据流

11 类别数据帧 → feed 逐行查 checkpoint 去重 → 主模型听音频作答（含解释文本）→ 解析模型剥 think 抽字母 → 缓冲批量落 JSONL checkpoint → 终局转 responses JSON → evaluate 与元数据 CSV 对表 → 1-2 个指标 CSV（--use-categories 控制，main.py:150-154）。

## 设计决策

1. **两模型分工**：主模型要"听得懂+会解释"（temperature 1.0 生成），解析只要"认字母"（temperature 0、5 token）——能力与成本按阶段配平，parser 还可复用主端点（default_config.yaml:11）。
2. **有界一切**：三级 bounded queue+双 Semaphore+滑动窗口（window_size 默认 100，main.py:143-148），内存与在途请求双上限，86k 行数据也不会失控。
3. **checkpoint 即幂等键**：config_hash 进文件名+逐行 key 查重（generate_responses_optimized.py:487-488），--resume 天然安全；尾行修复只信"无换行符结尾"这一崩溃特征（generate_responses_optimized.py:142-146），完整坏行坚决报错不吞。
4. **错误也进管线**：主/解析失败的行带着 -1 走完全程，指标端看得见失败率——评测工具最忌把失败静默丢掉导致分母失真。

## 新人提示

跑评测从 `-s` 小数据集+`-n 20` 起步；读代码顺序：run_pipeline（generate_responses_optimized.py:450）→ 三个组件类 → CheckpointWriter；想换模型只改 default_config.yaml 或 `-c` 传新配置，别改代码；任何工具链（linter/高亮/打包）在这文件上报 SyntaxError 时先查 Python 版本再怀疑代码；tests/test_pipeline.py 的用例名就是行为规格表，改管线前通读一遍。

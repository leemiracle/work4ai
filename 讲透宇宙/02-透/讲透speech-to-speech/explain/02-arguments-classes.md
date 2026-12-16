# 02 · 参数类——`ModuleArguments` 与 `VADHandlerArguments` 如何被 `HfArgumentParser` 吃进去

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查（两文件均在 `src/speech_to_speech/arguments_classes/`）。

## 角色定位
`arguments_classes/` 共 29 文件：公共两份 + 后端专属 26 份 + `__init__.py`。本篇主角是公共两份：`ModuleArguments`（`module_arguments.py:13`，14 字段）管全局开关与三个后端选择器；`VADHandlerArguments`（`vad_arguments.py:5`，22 字段）管 VAD、端点与回合调度参数（VAD 不走注册表）。后端专属参数按选择器懒加载。

## 内部结构
`module_arguments.py`：`:4` 导入三张注册表；字段分三组——选择器 `stt`/`llm_backend`/`tts`（`:34-56`，默认 parakeet-tdt / responses-api / qwen3）、全局开关五件 `detect_llm_output_language`/`device`/`mac_optimal_settings`/日志两件（`:14-33`、`:57-71`）、运行参数 live-transcription 三件 / `enable_llm_proxy` 两件 / `num_pipelines`（`:72-112`）。
`vad_arguments.py`：检测器 `vad` 三件（`:6-21`，`choices=("silero", "firered")` 在 `:9`）、切分阈值八件 `thresh`…`audio_enhancement`（`:22-69`）、渐进式转写两件（`:70-79`）、回合调度三件 + Smart Turn 六件（`:80-131`）。
两类都是纯 `@dataclass`，无方法无校验，`metadata` 仅供 `HfArgumentParser` 读。所有权：实例由 `parse_arguments` 建一次入 `ParsedArguments`（`s2s_pipeline.py:102`），`prepare_all_args` 原地改写（`:341-352`），每条管线再 `deepcopy` 一份（`:386`）。

## 外部连接
`module_arguments.py` 只依赖 `backend_registry`（`module_arguments.py:4`），被 `s2s_pipeline.py:23` 与 `tests/test_backend_registry.py:12` 导入；`vad_arguments.py` 零 import（`vad_arguments.py:1`），被 `s2s_pipeline.py:28` 与同两组测试导入；`demo/`、`scripts/` 对两者零引用。消费侧：`_build_handlers` 用 `fields(vad_handler_kwargs)` 把 22 个字段整体展开成 `setup_kwargs`（`s2s_pipeline.py:384-388`），`VADHandler.setup` 按关键字签名逐一接收（`vad_handler.py:62-89`）；live-transcription 两件进 `HandlerContext`（`s2s_pipeline.py:406-407`）。

## 数据流
**A. `speech-to-speech serve --thresh 0.5 --no_smart_turn`**（`README.md:296`）
1. `parse_arguments` 先建 `ModuleArguments()` 取默认（`s2s_pipeline.py:181`），预解析器读三个选择器（`:203-205`）。
2. 类清单：`ModuleArguments` + `RealtimeServerArguments`（`local` 加 `LocalAudioArguments`）+ `VADHandlerArguments` + 选中后端 config_type（`:231-243`）→ `HfArgumentParser`（`:244`）→ `_parse_selected_cli_configs`（`:254`）：`--thresh`/`--no_smart_turn` 落进 `VADHandlerArguments`；未选中后端的旗标只识别并警告（`:150-172`）。
3. `by_type` 按类型取回（`:257`），选择器名回写（`:268-270`），包成 `ParsedArguments`（`:271-285`）→ `prepare_all_args` 校验并投影 `device`（`:341-352`）→ 展开进 `VADHandler.setup`（`:384-388`）。
4. handler 侧二次钳制：`min_speech_continuation_ms` 夹到 [100, min_speech_ms]（`vad_handler.py:260-266`，常量 `:43`）、`unanswered_reopen_ms` 取三者最大（`:123-127`）、`short_segment_merge_ms` 下限 0（`:104`）。

**B. JSON 配置**：单个 `.json` 参数走 `parse_dict(allow_extra_keys=True)`（`s2s_pipeline.py:187-191`、`:252`），不经 choices，非法名到 `:218-222` 才报 `ValueError`。

## 设计决策
1. **注册表即 choices**：三个选择器的 `metadata["choices"]` 是 `tuple(STT_BACKENDS)` 等（`module_arguments.py:37`、`:46`、`:53`），测试锁定二者相等（`tests/test_backend_registry.py:62-65`）。
2. **懒加载参数类**：只把选中后端的 config_type 交给解析器（`s2s_pipeline.py:241`），避免后端间字段名碰撞。
3. **mac 预设用 defaults 不用覆盖**：`set_defaults(**_mac_preset_defaults(...))`（`s2s_pipeline.py:247-248`），显式旗标仍优先（`README.md:641`）；非规范拼写 `--mac_optimal_settings` 被摘出选项表（`s2s_pipeline.py:245-246`），测试要求报错（`tests/test_cli_defaults.py:150-153`）。
4. **运行时只开放两个 VAD 参数**：`RuntimeConfig` 的 `turn_detection.threshold`/`silence_duration_ms` 直写迭代器属性（`vad_handler.py:229-234`），其余字段构造后固定。

## 新人提示
- 同一参数三处默认：`speech_pad_ms` 在 dataclass 是 500（`vad_arguments.py:58-59`），`VADHandler.setup` 签名与 `VADIterator.__init__` 都是 30（`vad_handler.py:72`、`vad_iterator.py:13`）；走 CLI 时 dataclass 胜出。
- 旗标保留下划线（`--thresh`，`README.md:296`），布尔取反 `--no_<name>`（`README.md:592`）。
- `num_pipelines` 是池大小兼最大并发会话数，非线程数（`module_arguments.py:107-110`）。

## 附：勘误与未核实项
1. 深读报告 `research/12-hf-speech-to-speech-DEEP.md` L429、L1026 称 `VADHandlerArguments`「20 个字段」——源码 22 个（`vad_arguments.py:6-130`）。
2. `deepwiki/4-configuration-system.md` L27 写「只预解析 `--llm_backend`」且锚 `s2s_pipeline.py:209-228`——源码是三个选择器一起预解析（`s2s_pipeline.py:201-210`）。
3. `deepwiki/3.1-voice-activity-detection-vad.md` L91 锚 `runtime_config.py:14` 指向 `RuntimeConfig`——类在 `runtime_config.py:27`，L14 是 `_apply_update` 的 docstring。
4. 图谱每文件仅 file + class 两节点，summary 与源码一致。
5. 未核实项：`HfArgumentParser` 由字段名生成旗标的内部规则（仓外依赖，`pyproject.toml:51`）。

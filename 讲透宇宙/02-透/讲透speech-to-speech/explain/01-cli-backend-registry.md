# 01 · 命令行入口与后端注册表——三命令分派、旧 `--mode` 兼容与 26 条静态后端表

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查（两文件均在 `src/speech_to_speech/`）。

## 角色定位

`cli.py` 是控制台入口（`pyproject.toml:120`），只拆顶层命令：`talk` 在本文件解析后直接跑 WebSocket 音频客户端（`cli.py:192-197`），`serve` / `local` 原样转给 `run_pipeline_command`（`cli.py:199-201`，定义在 `s2s_pipeline.py:673`）。`backend_registry.py` 是全仓唯一「后端名 → 参数类 → 工厂」表，26 条（STT 14 / LLM 4 / TTS 8），消费者只有 `s2s_pipeline.py:29-37` 与 `module_arguments.py:4`。VAD 不在表里：`s2s_pipeline.py:379` 直接 `VADHandler(...)`（`--vad` 二选一，见 05 篇）。

## 内部结构

`cli.py`：`Command` 三值 Literal（`cli.py:18`）；`_LEGACY_MODE_COMMANDS` 只留 realtime/local（`cli.py:20-23`）；`_command_parser()` 顶层 argparse，子命令全 `add_help=False`（`cli.py:26-35`）；`_extract_legacy_mode()` 手写剥离 `--mode x`/`--mode=x`（`cli.py:38-64`）；`parse_command()` 无参报错/`-h` 打印退出/非命令首参试旧 mode（`cli.py:67-95`）；`parse_talk_arguments()` 建 16 个旗标（`cli.py:98-187`）。

`backend_registry.py` 按源码顺序：`EmptyBackendArguments`/`BackendCapabilities` 四能力位（`backend_registry.py:58-70`）；`HandlerContext` 12 字段打包给工厂（`:73-88`）；`BackendSpec`（`config_prefix` 在 `:103`）+ `normalize()` 先类型断言再剥前缀（`:108-114`）；`normalize_dataclass_config` 剥 `prefix_`、折 `gen_*`（`:136-156`）；`_normalize_facebook_mms_config` 改名字段（`:159-162`）；`build_backend_registry` 导入期查重（`:165-175`）；`_optional_dependency_error`/`create_backend_handler` 改写 `ImportError` 为装 extra 提示（`:187-207`）；`_simple_handler_factory` 四开关（`:220-250`）+ 专属 `_create_audio_input`/`_create_parakeet` 等五个工厂（`:253-341`）；三张表 `:344-494`/`:496-539`/`:541-642`。所有权：三张表模块级、import 时校验完；工厂是闭包，handler 选中才导入；`HandlerContext` 内对象归 `s2s_pipeline`。

## 外部连接

`cli.py` 导入 `audio_client` 三符号与 `transcript_logging`（`transcript_logging.py:35`），不顶层导入 `s2s_pipeline`；被 `s2s_pipeline.py:732`、`tests/test_cli_defaults.py:20` 导入。`backend_registry.py` 导入 23 个参数类（`:12-48`）与 `CancelScope`/`SpeculativeTurnTracker`（`:49-50`）；被 `s2s_pipeline.py:29`、`module_arguments.py:4` 及 `tests/test_backend_registry.py:14` 导入。

## 数据流

**A. `speech-to-speech serve --stt none --llm_backend chat-completions --tts kokoro`**
1. `main()`（`cli.py:190`）→ `parse_command()` 返回命令与其余参数（`cli.py:95`）→ 懒导入并调 `run_pipeline_command`（`cli.py:199-201`）。
2. 预解析器用三张表的键做 `choices`（`s2s_pipeline.py:203-205`）——非法名在此被拒；`HfArgumentParser` 只解析选中配置（`s2s_pipeline.py:136-173`）。
3. 逐 spec `normalize()` 构造 `BackendSelection`（`s2s_pipeline.py:276-284`）→ 建 `HandlerContext`（`s2s_pipeline.py:396`）→ `create_backend_handler`（`backend_registry.py:198`）→ 工厂 → `_load_handler`（`backend_registry.py:210`）；缺依赖时 `ImportError` 在 `:203` 被改写（`:187`）。

**B. `--mode realtime …`**：首参非命令（`cli.py:77`）→ 剥离、查映射、打 stderr 弃用警告（`cli.py:86-90`）→ 返回 `("serve", remaining)`（`cli.py:91`），后续同 A。

## 设计决策

1. **顶层 argparse 只做壳**：子命令 `add_help=False`（`cli.py:32-34`），`serve -h` 交给 `HfArgumentParser` 回答（`README.md:249`）；代价是 `-h` 只在首参时生效（`cli.py:74`）。
2. **旧 `--mode` 手写剥离**：不认识的 token 一律保留（`cli.py:62`）；只留两个值，其他值报错给新写法（`cli.py:82-85`）。
3. **静态清单 + 导入期校验**：`build_backend_registry`（`backend_registry.py:165-175`）加载时拒绝重名与 kind 错位。
4. **能力位管「怎么拼」不管「选哪个」**：`bypasses_transcription_notifier` 定通知器（`s2s_pipeline.py:394`）、`streams_audio_chunks` 定 VAD 直连 STT（`s2s_pipeline.py:410`）、`supports_audio_input`/`supports_llm_proxy` 是前置校验（`s2s_pipeline.py:328-332`）。

## 新人提示

- 加后端三落点：参数类 → import（`backend_registry.py:12-48`）→ 对应表加 spec；重名/kind 错 import 时炸（`backend_registry.py:170-173`）。
- `--llm_backend`/`--llm-backend`（`s2s_pipeline.py:204`）、`--log-transcripts`/`--log_transcripts`（`cli.py:148-149`）双拼写都收。
- `select_backend` 在 `src/` 零调用，`s2s_pipeline.py:212-222` 内联同样查表；CLI 非法名由 argparse `choices` 拦（`s2s_pipeline.py:203-205`），`ValueError` 版只在 JSON 配置路由（`s2s_pipeline.py:189-199`）或测试里出现。

## 附：勘误与未核实项

1. 深读报告 `research/12-hf-speech-to-speech-DEEP.md` L251 称「三处都经 `select_backend()`」——不符：`select_backend`（`backend_registry.py:178`）在 `src/` 零调用。
2. 仓内 `deepwiki/4.2-handler-specific-configuration.md` L62、L86 同样写「经 `select_backend`」，同错。
3. 图谱未给 `BackendSpec`/`HandlerContext`/`select_backend`/`_load_handler` /三张表建节点（已声明局限）。
4. 未核实项：无。

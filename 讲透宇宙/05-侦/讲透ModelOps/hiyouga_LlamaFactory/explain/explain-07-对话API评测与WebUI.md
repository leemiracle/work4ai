# explain-07 · v0 对话、API、评测与 WebUI（图谱层 8＋层 9：14＋19 文件）

> 覆盖 33 个文件级节点：`chat/` 六文件（引擎抽象与三实现）＋ `api/` 五文件（OpenAI 风格服务）＋ `eval/` 三文件＋ `webui/` 十九文件。这一层回答：**训练完的模型怎么被用起来**。

## 1. 角色定位

推理侧是 v0 的「出口」。chat/ 定义了统一引擎接口（`BaseEngine`）并把 HF/vLLM/SGLang 三后端装进同一个 `ChatModel` 门面；api/ 在其上包一层 OpenAI 兼容协议（FastAPI）；eval/ 用同一套引擎跑基准评测；webui/ 则是把整条 train/chat/export/eval 流水线装进 Gradio 的 LlamaBoard。四者共享 `get_infer_args` 参数体系与 explain-03 的模板注册表——训练与推理用的是同一份「模型方言」。

## 2. 内部结构

**chat 引擎族（1,305 行）**：

- `src/llamafactory/chat/base_engine.py`（98 行）：`Response` NamedTuple（`src/llamafactory/chat/base_engine.py:32`）＋`BaseEngine` ABC（`:39`，chat/stream_chat/get_scores 三接口的同步+异步六方法）。
- `src/llamafactory/chat/chat_model.py`（200 行）：`ChatModel` 门面（`src/llamafactory/chat/chat_model.py:39`）——构造时 `get_infer_args`（`:48`）解析参数，按 `infer_backend` 三分派（`:50-75`）：HF 直入、vLLM/SGLang 惰性 import 且 ImportError 文案自带安装指引（`:60-63`/`:70-73`）；未知后端 NotImplementedError（`:75`）。六个委托方法（chat/stream_chat/get_scores＋async 三兄弟）把调用透传给 `self.engine`。
- `src/llamafactory/chat/hf_engine.py`（423 行）：`HuggingfaceEngine`（`src/llamafactory/chat/hf_engine.py:44`）——transformers generate 的全功能包装（LoRA 热加载、多模态、思考链、工具调用），`chat` 异步主入口在 `:346`。
- `src/llamafactory/chat/vllm_engine.py`（273 行）与 `src/llamafactory/chat/sglang_engine.py`（292 行）：`VllmEngine`（`src/llamafactory/chat/vllm_engine.py:46`）与 `SGLangEngine`（`src/llamafactory/chat/sglang_engine.py:46`）——适配各自 LLM 类的采样参数翻译与 LoRA 注入。

**api 五文件（679 行）**：`src/llamafactory/api/app.py`（133 行）——`create_app`（`src/llamafactory/api/app.py:69`）装配 FastAPI 路由（v1/models、v1/chat/completions 等），`run_api`（`:127`）；`src/llamafactory/api/chat.py`（294 行）——`_process_request`（`src/llamafactory/api/chat.py:73`）统一处理消息/tools/stream，`_create_stream_chat_completion_chunk`（`:181`）产 SSE 分片；`src/llamafactory/api/protocol.py`（156 行）——OpenAI 风格 pydantic 模型族（`Role` `:23`、`Finish` `:32`、`ModelCard` `:38`、`Function` 族 `:50-66`、`MultimodalInputItem` `:77` 起）；`src/llamafactory/api/common.py`（96 行）流式输出的 Markdown 预处理；`api/__init__.py` 0 字节。

**eval 三文件（237 行）**：`src/llamafactory/eval/evaluator.py`（158 行）`Evaluator`（`src/llamafactory/eval/evaluator.py:61`）——按 eval_dataset 逐条推理、累计分数（ACC/F1 等按任务类型），`run_eval`（`:157`）总入口；`src/llamafactory/eval/template.py`（79 行）定义评测任务的提示词模板；`eval/__init__.py` 0 字节（`run_eval` 由 `launcher.py` 深路径 import）。

**webui 十九文件（6,106 行）**：

- 骨架：`src/llamafactory/webui/interface.py`（106 行）——`create_ui`（`src/llamafactory/webui/interface.py:38`）组装 LlamaBoard 四 Tab，`create_web_demo`（`:73`）轻量对话页，`run_web_ui`（`:91`）/`run_web_demo`（`:100`）两个启动函数。
- 进程管理：`src/llamafactory/webui/runner.py`（533 行）`Runner` 类（`src/llamafactory/webui/runner.py:61`）——**`Popen` 子进程管理器**（`self.trainer: Popen | None` `:69`）：`_launch`（`:366`）里 `Popen(["llamafactory-cli", "train", save_cmd(args)])`（`:389-390`）把 UI 配置变成命令行、`_build_config_dict`（`:399`）收集组件值、`run_train`/`run_eval`（`:416`/`:419`）对外入口；`src/llamafactory/webui/manager.py`（70 行）`Manager`（`src/llamafactory/webui/manager.py:23`）持有全局 Runner/ChatModel 单例。
- 状态：`src/llamafactory/webui/chatter.py`（248 行）`WebChatModel(ChatModel)`（`src/llamafactory/webui/chatter.py:80`）＋响应格式化（`:46`，thought_words 渲染）；`src/llamafactory/webui/engine.py`（83 行）`Engine` 类（`src/llamafactory/webui/engine.py:28`）缓存异步 ChatModel。
- 交互逻辑：`src/llamafactory/webui/control.py`（224 行）——阶段联动 `change_stage`（`src/llamafactory/webui/control.py:78`）、模板检查 `check_template`（`:96`）、训练进度 `get_trainer_info`（`:107`，读 trainer_state.json 的 LogCallback 数据）、checkpoint/数据集下拉（`src/llamafactory/webui/control.py:160`/`:197`）；`src/llamafactory/webui/common.py`（286 行）——`gen_cmd`（`src/llamafactory/webui/common.py:182`）命令拼装、`save_cmd`（`:202`）、配置读写（`:74`/`:83`）、`load_dataset_info`（`:140`，直接读 dataset_info.json）、`create_ds_config`（`:228`，DeepSpeed 模板）。
- 组件：`src/llamafactory/webui/components/` 八文件——`create_train_tab`（`src/llamafactory/webui/components/train.py`，470 行最大）拼训练表单（与 hparams 字段一一对应）、`create_eval_tab`（`components/eval.py`）、`create_export_tab`（`components/export.py`）、`create_infer_tab`（`components/infer.py`）、`create_chat_box`（`components/chatbot.py`）、`create_top`（`components/top.py`）、`create_footer`（`components/footer.py`）、数据预览 `components/data.py`；`src/llamafactory/webui/components/__init__.py:15-21` 统一导出七个 create_*。
- 样式与文案：`src/llamafactory/webui/css.py`（67 行，Gradio 主题 CSS）＋`src/llamafactory/webui/locales.py`（3,244 行，`LOCALES` 字典 `src/llamafactory/webui/locales.py:15`，中/英/日/韩/俄等多语 UI 文案按 key 组织，是全仓最大的单文件之一——改一处文案要在所有语言列同步）。

**文件量对照**：层 8（chat/api/eval）14 文件共 2,221 行，层 9（webui）19 文件共 6,106 行——WebUI 一层的代码量接近推理核心的三倍，这是「产品化壳比内核厚」的典型样本；但其中 3,244 行是 locales 纯数据，逻辑密度并不高。

## 3. 外部连接

- **上游**：`launcher.py` 的 chat/api/webui/webchat 四命令分别接 `ChatModel`、`run_api`（`src/llamafactory/api/app.py:127`）、`run_web_ui`（`src/llamafactory/webui/interface.py:91`）、`run_web_demo`（`:100`）；`src/api.py`/`src/webui.py` 薄入口（explain-02）。
- **下游**：三引擎全消费 explain-04 的 `load_model`/`load_tokenizer`（is_trainable=False）与 explain-03 的 `get_template_and_fix_tokenizer`；eval 消费 `data/loader.py`；WebUI Runner 起的子进程就是 explain-05 的 `run_exp` 线。
- **横向**：`infer_backend` 的三值合法域来自 `src/llamafactory/extras/constants.py:157` 的 `EngineName` StrEnum（explain-02）；api/protocol 的 `Role` 与 data 层 `Role`（`src/llamafactory/data/data_utils.py:38`）是两个独立定义（API 协议侧 vs 数据侧），迁移代码时别 import 错。PPO 训练中的 rollout 生成走 hf_engine 同源路径（`ppo/trainer.py` 调生成）。
- LlamaBoard 与 v1 的关系：`LLAMABOARD_ENABLED`（`.env.local:45` 注释）是给 v1 侧 LlamaBoard 复用预留的开关，本层代码不读它。

## 4. 数据流

一次 API 流式请求：客户端 POST `/v1/chat/completions`（stream=true）→ `create_app`（`src/llamafactory/api/app.py:69`）的路由 → `_process_request`（`src/llamafactory/api/chat.py:73`）校验消息/工具/生成参数（pydantic 协议层把关）→ `ChatModel.astream_chat`（`src/llamafactory/chat/chat_model.py:129`；门面类 `ChatModel` 在 `:39`）→ 按 `infer_backend` 落到 `HuggingfaceEngine`（`src/llamafactory/chat/hf_engine.py:44`）→ 模板编码（explain-03）→ generate 流式产 token → `_create_stream_chat_completion_chunk`（`src/llamafactory/api/chat.py:181`）包成 SSE chunk 逐段返回。WebUI 训练流：表单值 → `_build_config_dict`（`src/llamafactory/webui/runner.py:399`）→ `gen_cmd`（`src/llamafactory/webui/common.py:182`）在 UI 展示命令 ＋ `save_cmd`（`:202`）落盘 → `Popen(["llamafactory-cli","train",...])`（`src/llamafactory/webui/runner.py:389-390`）子进程 → LogCallback 写 trainer_state → `get_trainer_info`（`src/llamafactory/webui/control.py:107`）轮询渲染进度。

## 5. 设计决策

- **门面+策略**：`ChatModel` 门面（`src/llamafactory/chat/chat_model.py:39`）＋三引擎策略，上层（api/eval/webui）完全不感知后端差异——`infer_backend` 一个 YAML 键切换 HF/vLLM/SGLang，是本仓推理侧最重要的抽象。
- **惰性 import 集中在引擎构造**（`src/llamafactory/chat/chat_model.py:51-73`）：vLLM/SGLang 是重依赖，只在真用时装；ImportError 文案直接给替代方案（"try to use HuggingFace backend"）——报错即文档。
- **WebUI 是子进程架构不是线程**：Runner 用 `Popen` 起独立 CLI 进程（`src/llamafactory/webui/runner.py:389`），训练崩溃不拖垮 UI、abort 直接杀进程树（`src/llamafactory/webui/common.py:46` `abort_process`）——代价是状态靠文件（trainer_state.json）而非内存传递。
- **协议层 pydantic 全量建模**（`src/llamafactory/api/protocol.py:23` 起十余个 BaseModel）：OpenAI API 的字段校验在进引擎前完成，引擎层不用再做防御。
- **locales.py 单文件 3,244 行**：所有 UI 文案集中在 `LOCALES` 一个字典（`src/llamafactory/webui/locales.py:15`）——丑但有效，加语言零代码改动。
- 勘误钉版：任务书与早期笔记曾把 `create_ui` 记在 `src/llamafactory/webui/interface.py:106`——实际 `:38`（`:106` 已在 `run_web_demo` 体内）；`manager.py` 70 行（nl -ba 末行实证，非 71）。

## 6. 新人提示

- 加新推理后端的最小路径：继承 `BaseEngine`（`src/llamafactory/chat/base_engine.py:39`）实现六方法 → `src/llamafactory/chat/chat_model.py:50-75` 加一个 elif → `EngineName`（`src/llamafactory/extras/constants.py:157`）加枚举值——三处即可全链路生效（api/eval/webui 免改）。
- API 报 422 先看 pydantic 校验错（protocol.py 的字段约束），引擎层的错误形态完全不同（500＋traceback）。
- WebUI 训练没起来：看 Runner 的 `gen_cmd` 输出（UI 命令框）能不能手动跑通——子进程架构的好处是命令可复现，九成问题在这一步暴露。
- 调 UI 文案去 `locales.py` 按 key 检索；组件联动逻辑（如阶段切换影响数据集列表）在 `control.py` 的回调函数里，不在 components/ 的布局文件里。
- 评测加新指标：`src/llamafactory/eval/evaluator.py:61` 的 Evaluator 累计逻辑＋`eval/template.py` 的任务模板两处，`eval_task` 的取值域在 `hparams/evaluation_args.py`。注意评测的现状：CLI `eval` 子命令已停用（`src/llamafactory/launcher.py:146-147` 直接 NotImplementedError"Evaluation will be deprecated"），WebUI 的评测 Tab 走的也是 train 子进程（`src/llamafactory/webui/runner.py:390` 固定 `"train"` 命令），`src/llamafactory/eval/evaluator.py:157` 的 `run_eval()` 在 src/ 内已无调用方——`eval/` 三文件是实质上的遗留模块，评测职能已并入训练参数（do_eval/eval_dataset）。
- `webui/components/data.py`（122 行）的数据集预览直接调 `load_dataset_info`（`src/llamafactory/webui/common.py:140`）——想在 UI 里看自己的数据集条目，把它放进 dataset_dir 即可，零配置。

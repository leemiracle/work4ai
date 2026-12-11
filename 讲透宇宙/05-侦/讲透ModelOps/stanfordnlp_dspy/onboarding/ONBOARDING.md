# stanfordnlp/dspy · ONBOARDING（精讲单元）

> 源码钉版：HEAD `ccf375e7e4e98a19425ac74866f175123735a7f8`（提交日期 2026-05-28），版本 `3.3.0b1`（`pyproject.toml:11`）。本单元全部行锚相对仓根；`tests/`、`docs/`、`.github/`、图片与 notebook 未入知识图谱（见第 3 节）。

## 1. 这是什么项目

DSPy 自我定位是「Programming—not prompting」：README 标题即 `DSPy: _Programming_—not prompting—Foundation Models`（`README.md:7`），正文说它是「用编程而非提示词来驱动语言模型」的框架——用可组合的 Python 代码替代脆弱的提示串，再由框架提供的算法去**优化提示与权重**（`README.md:16`）。名字展开是 Declarative Self-improving Python（`README.md:18`）。落到代码上就是三件事：**签名**（Signature）声明一次调用的输入输出、**模块**（Module/Predict 家族）把签名组合成程序、**优化器**（Teleprompter 家族）拿训练集与指标自动改进提示、少样本演示乃至微调权重。

安装只有两条路：`pip install dspy`（`README.md:31`）或从 main 直接装 `pip install git+https://github.com/stanfordnlp/dspy.git`（`README.md:37`）。引用条目给的是 ICLR 2024 的 khattab2024dspy 与 2022 的 DSP 论文（`README.md:66-77`），README 上方另列 GEPA、MIPRO 等 9 篇论文链接（`README.md:49-57`）。仓库只有 `dspy/` 一个顶层包（`pyproject.toml:70-73`），Python 版本要求 `>=3.10, <3.15`（`pyproject.toml:16`）。

## 2. 五分钟架构

一次 `Predict` 调用的完整旅程（同步路径）：

1. **门面**：`dspy/__init__.py` 是全库汇聚点——`dspy/__init__.py:1-5` 星号导入 predict、primitives、retrievers、signatures、teleprompt 五个子包，`dspy/__init__.py:8` 再导入 clients；`dspy/__init__.py:58-60` 把 `configure`／`load_settings`／`context` 挂成 `settings` 单例方法的别名。
2. **配置中心**：全局配置在 `dspy/dsp/utils/settings.py`——`DEFAULT_CONFIG` 二十一键（lm／adapter／rm／trace／callbacks／num_threads=8／max_errors=10／max_history_size=10000 等，`dspy/dsp/utils/settings.py:15-38`），`class Settings`（`dspy/dsp/utils/settings.py:51`）是 `__new__` 单例；`configure`（`dspy/dsp/utils/settings.py:165`）只允许同一个属主线程反复调用，`context`（`dspy/dsp/utils/settings.py:216`）是 ContextVar 级线程局部覆盖、退出自动还原。`dspy/dsp/` 是沿旧项目名（DSP）留下的子包，但 settings、ColBERTv2 都还是活代码。
3. **模块调用**：`Module.__call__`（`dspy/primitives/module.py:94`）把自己压进 `caller_modules` 链再转 `forward`，track_usage 开启时额外包一层 usage 记账（`dspy/primitives/module.py:102-106`）。
4. **预测模块**：`Predict`（`dspy/predict/predict.py:42`）继承 `Module` 与 `Parameter`；`forward`（`dspy/predict/predict.py:250`）先走 `_forward_preprocess`（`dspy/predict/predict.py:141`）——取 LM 的优先级是「本次 kwargs → 模块自身 `self.lm` → 全局 `settings.lm`」（`dspy/predict/predict.py:149`），没有 LM 直接抛带修复建议的 ValueError（`dspy/predict/predict.py:151-155`）；`dspy/predict/predict.py:167-172` 还有一处硬编码策略：温度未设或 ≤0.15 且 n>1 时强制 temperature=0.7。
5. **适配器**：`forward` 取 `settings.adapter or ChatAdapter()`（`dspy/predict/predict.py:253`）后把整件事交给 `Adapter.__call__`（`dspy/adapters/base.py:314`）：内部是 `_call_preprocess → format（渲染消息）→ _render_request（桥成 LMRequest）→ _call_lm（调 LM）→ legacy_outputs_from_lm_response → _call_postprocess（解析回字段值）`六步（`dspy/adapters/base.py:338-347`）；`format`（`dspy/adapters/base.py:366`）产出 system+demos+user 的多轮消息列表。
6. **模型客户端**：`BaseLM`（`dspy/clients/base_lm.py:49`）定契约，实际实现 `LM`（`dspy/clients/lm.py:55`）走 litellm——`forward`（`dspy/clients/lm.py:208`）按 `model_type` 分 chat／text／responses 三路补全函数（`dspy/clients/lm.py:243-248`），并把 provider 异常翻译成 DSPy 自己的异常族。
7. **输出容器**：解析出的字段值经 `Prediction.from_completions`（`dspy/primitives/prediction.py:34`）包成 `Prediction`（继承 `Example`，`dspy/primitives/prediction.py:4`）；`dspy/predict/predict.py:233-240` 的 `_forward_postprocess` 同时把 `(模块, 输入, 输出)` 三元组记进全局 trace——优化器自举演示靠的就是这份 trace。

优化器走的是另一条入口：`Teleprompter`（`dspy/teleprompt/teleprompt.py:6`）只有 `compile` 一个契约方法（`dspy/teleprompt/teleprompt.py:10`）。`BootstrapFewShot.compile`（`dspy/teleprompt/bootstrap.py:84`）四步：准备师生副本（`dspy/teleprompt/bootstrap.py:96-100`）→ `_bootstrap()` 用 teacher 在训练集上采样 trace 并按 metric 过滤 → `_train()` 把演示装回 student → 打上 `_compiled = True`（`dspy/teleprompt/bootstrap.py:92`）。其它优化器（MIPROv2／GEPA／GRPO 等）都直接或间接继承这条 `compile(student, *, trainset, ...)` 协议。

## 3. 目录地图

知识图谱 14 层 155 个文件级节点，归并成六组（层名与文件数取自图谱 layers）：

- **门面与配置**（图谱层 1·5 文件＋图谱层 2·11 文件）：README／pyproject／pre-commit 等仓根五件（图谱层 1），加 `dspy/__init__.py`、配置中心 `dspy/dsp/utils/settings.py`、typed LM 类型中枢 `dspy/core/types.py`（2032 行）与 `dspy/dsp/` 遗存。
- **基础工具**（图谱层 3·20 文件）：`dspy/utils/` 全家——异常族 `dspy/utils/exceptions.py`、回调 `dspy/utils/callback.py`、并行器 `dspy/utils/parallelizer.py` 等，被其余各层回调。
- **声明与原语**（图谱层 4·4 文件＋图谱层 5·10 文件）：签名 `dspy/signatures/signature.py` 与字段 `dspy/signatures/field.py`；原语 `dspy/primitives/`（Example／Prediction／Module／BaseModule＋沙箱与代码解释器五件）。
- **LM 与适配**（图谱层 6·13 文件＋图谱层 7·20 文件）：`dspy/clients/`（BaseLM／LM／缓存／微调供应商）与 `dspy/adapters/`（Adapter 及四个子类＋`dspy/adapters/types/` 消息类型 11 件）。
- **检索、数据与预测**（图谱层 8·5＋图谱层 9·10＋图谱层 10·20 文件）：`dspy/retrievers/`、`dspy/datasets/`、`dspy/predict/`（含 `dspy/predict/avatar/` 子包）。
- **评测、流式与优化**（图谱层 11·4＋图谱层 12·4＋图谱层 13·5＋图谱层 14·24 文件）：`dspy/evaluate/`、`dspy/streaming/`、`dspy/propose/`（指令提议，仅 MIPROv2 消费）与压轴的 `dspy/teleprompt/` 24 件。

注意：`tests/`、`docs/`、`.github/`、notebook 与图片被 `.understandignore` 裁掉未入图（扫描器记为裁掉 324 个文件），`LICENSE`、`uv.lock` 同样不在图里；引用这些内容时本文标注「未入图」。

## 4. 核心子系统深读

**① 包门面与配置中心**。`dspy/__init__.py` 除六子包星号导入外，`dspy/__init__.py:9` 具名导入 adapters 的 15 个类型、`dspy/__init__.py:10-21` 具名导入 core 的 10 个类型、`dspy/__init__.py:23-42` 导入 17 个异常类与 `is_retryable_lm_error`、`dspy/__init__.py:53` 从 `dspy/__metadata__.py` 取版本元数据。`Settings` 的线程模型写在类 docstring：configure 全局生效但只有属主线程可调，context 是线程局部覆盖且会传给 DSPy 自己派生的子线程（`dspy/dsp/utils/settings.py:52-65`）；`save`／`load`（`dspy/dsp/utils/settings.py:264`／`dspy/dsp/utils/settings.py:299`）用 cloudpickle 整包序列化，load 默认拒绝（`allow_pickle=False` 时抛 ValueError）。

**② 原语与签名**。`Example`（`dspy/primitives/example.py:4`）是字典式样例容器，`inputs()/labels()/with_inputs()` 三元组划分输入标签（`dspy/primitives/example.py:223`）；`Prediction` 的八个比较 Dunder 统一按 `float(score)` 计算；`Module`（`dspy/primitives/module.py:40`，元类 `ProgramMeta` 在 `dspy/primitives/module.py:18`）管 `named_predictors`／`set_lm`／`batch`；`BaseModule`（`dspy/primitives/base_module.py:19`）管参数收集（`named_parameters` 用 `isinstance(…, Parameter)` 判型）与保存加载。签名侧：`SignatureMeta`（`dspy/signatures/signature.py:41`）把类式与串式写法归一到 `Signature`（`dspy/signatures/signature.py:271`），`with_instructions`／`prepend`／`append` 等六个类方法是优化器改写提示的通道；`InputField`／`OutputField` 是**函数不是类**（`dspy/signatures/field.py:79`／`dspy/signatures/field.py:84`）。

**③ 预测模块与 agent 式策略**。`Predict` 之外：`ChainOfThought`（`dspy/predict/chain_of_thought.py:12`）加推理字段；`ReAct`（`dspy/predict/react.py:16`）按签名＋工具走多轮决策；`RLM`（`dspy/predict/rlm.py:104`）让 LM 在沙箱里写代码迭代探索长上下文；采样比较家族 `BestOfN`／`MultiChainComparison`／`Refine` 与并行编排 `Parallel` 都在 `dspy/predict/`。

**④ 模型客户端与适配器**。`BaseLM` 定 forward 契约与全局历史，`LM` 走 litellm 并对 OpenAI 推理模型限制 temperature／max_tokens（`dspy/clients/lm.py:124-127`）。typed LM 层的类型中枢在 `dspy/core/types.py`：`LMRequest`（`dspy/core/types.py:623`）、`LMResponse`（`dspy/core/types.py:808`）、`LMStream`（`dspy/core/types.py:1227`）。适配器四子类：`ChatAdapter`（`dspy/adapters/chat_adapter.py:29`）、`JSONAdapter`（`dspy/adapters/json_adapter.py:40`）、`XMLAdapter`（`dspy/adapters/xml_adapter.py:11`）、`TwoStepAdapter`（`dspy/adapters/two_step_adapter.py:22`），另有 `BAMLAdapter`（`dspy/adapters/baml_adapter.py:163`）。

**⑤ 检索与数据集**。`Retrieve`（`dspy/retrievers/retrieve.py:18`）只是全局 `settings.rm` 的薄代理；`Embeddings`（`dspy/retrievers/embeddings.py:13`）是唯一带本地 FAISS 索引的实现；外部向量库看 `dspy/retrievers/weaviate_rm.py`／`dspy/retrievers/databricks_rm.py` 的样子。数据侧 `Dataset`（`dspy/datasets/dataset.py:12`）按种子惰性切分，`DataLoader`（`dspy/datasets/dataloader.py:12`）从 HF 仓／csv／pandas 等六种来源产出 Example；内置 GSM8K 的切分口径是固定种子洗牌后「train 前 200、dev 第 200-500、test 全量」（`dspy/datasets/gsm8k.py:47-49`）。

**⑥ 评测与流式**。`Evaluate`（`dspy/evaluate/evaluate.py:64`）并行跑 metric、支持 csv／json 落盘；指标起点是 `EM`（`dspy/evaluate/metrics.py:11`）／`F1`／`HotPotF1`。流式侧 `streamify`（`dspy/streaming/streamify.py:31`）把任意模块包成流式生成器，`StreamListener`（`dspy/streaming/streaming_listener.py:26`）按签名字段名监听流块。

**⑦ 优化器与指令提议**。三族：少样本引导（`BootstrapFewShot` 及 random_search／knn_fewshot 等）、指令优化（`MIPROv2`，`dspy/teleprompt/mipro_optimizer_v2.py:60`；`COPRO`；外部库桥接的 `GEPA`，`dspy/teleprompt/gepa/gepa.py:156`）、微调（`BootstrapFinetune`／`GRPO`，`dspy/teleprompt/grpo.py:26`）。指令候选由 `GroundedProposer`（`dspy/propose/grounded_proposer.py:249`）按数据集摘要／程序感知等开关生产，仓内只有 MIPROv2 消费。

## 5. 新人第一周路线

按图谱 16 步导览排 5 天（步骤名即图谱 tour 标题）：

- **Day 1（步骤 1-3：总览／配置中心／基础工具）**：读 `README.md:16-18` 与 `pyproject.toml:23-38`；顺着 `dspy/__init__.py` 把六大子包的 `__init__` 扫一遍；精读 `dspy/dsp/utils/settings.py`（323 行，全文）；过 `dspy/utils/exceptions.py` 的异常族与 `dspy/utils/callback.py` 的六对回调。动手项：`uv venv --python 3.10`＋`uv sync --extra dev`（`CONTRIBUTING.md:114`／`CONTRIBUTING.md:119`）、`pre-commit install`（`CONTRIBUTING.md:45`）。
- **Day 2（步骤 4-6：签名／原语／沙箱）**：精读 `dspy/signatures/signature.py` 的 SignatureMeta 与六个字段类方法；对照 `dspy/primitives/example.py`／`dspy/primitives/prediction.py`／`dspy/primitives/module.py`；沙箱线读 `dspy/primitives/code_interpreter.py` 与 `dspy/primitives/python_interpreter.py` 即可，`dspy/primitives/runner.js`（Deno＋Pyodide）了解结构。
- **Day 3（步骤 7-10：模型客户端／供应商／适配器／消息类型）**：`dspy/clients/base_lm.py` → `dspy/clients/lm.py`；`dspy/core/types.py` 只读 LMRequest／LMResponse／LMStream 三个类及其相邻定义；适配器按 ChatAdapter → JSONAdapter → XMLAdapter 顺序读（后两者都继承 ChatAdapter）。
- **Day 4（步骤 11-14：预测模块／agent 策略／检索／数据集）**：`dspy/predict/predict.py` 的 `_forward_preprocess`→`forward` 主线，再看 ChainOfThought／ReAct 增量；检索与数据集扫 `dspy/retrievers/` 与 `dspy/datasets/`。
- **Day 5（步骤 15-16：评测流式／优化器）**：`dspy/evaluate/evaluate.py` 全文＋`dspy/streaming/streamify.py`；优化器从 `dspy/teleprompt/teleprompt.py`（32 行）→ `dspy/teleprompt/bootstrap.py`（272 行）→ `dspy/teleprompt/mipro_optimizer_v2.py`（866 行）递进。

动手验证只写仓库真有的命令：测试在 `tests/`（未入图），pytest 配置见 `pyproject.toml:112-118`；没有 Makefile，别找 `make test`。

## 6. 构建与测试

- **构建后端**：setuptools（`pyproject.toml:2-3`，`requires = ["setuptools>=77.0.1"]`）；包发现只收 `dspy` 与 `dspy.*`、排除 tests（`pyproject.toml:70-73`）；`dspy/primitives/*.js`（runner.js）按 package-data 打进轮子（`pyproject.toml:75-76`）。
- **Python 版本**：`>=3.10, <3.15`（`pyproject.toml:16`）；ruff 的 target-version 是 py310（`pyproject.toml:130`）。
- **运行依赖 14 项**（`pyproject.toml:23-38` 现数）：openai、regex、orjson、tqdm、requests、pydantic、litellm、diskcache、json-repair、tenacity、anyio、cachetools、cloudpickle、gepa[dspy]==0.1.1。tenacity 的注释明说它是 litellm 的未声明运行时依赖（`pyproject.toml:33`）。
- **可选依赖 9 组**（`pyproject.toml:41-68`）：anthropic／weaviate／mcp／langchain／optuna／numpy／litellm／dev／test_extras。
- **lint**：ruff 全套——line-length 120（`pyproject.toml:128`）、select 十组规则（`pyproject.toml:133-144`）、flake8-tidy-imports 禁一切相对导入（`pyproject.toml:174-175`）。
- **pre-commit**：ruff 钩子（rev v0.15.0，`--fix-only`，`.pre-commit-config.yaml:5-13`）＋ pre-commit-hooks 五件（check-yaml／check-toml／check-added-large-files 1MB 上限／check-merge-conflict／debug-statements，`.pre-commit-config.yaml:15-24`）。注意 `types_or` 列了 pyi 但 `files` 正则只认 `.py` 结尾，类型存根实际不会被钩子命中（`.pre-commit-config.yaml:10-11`）。
- **版本替换标记**：`pyproject.toml:6-8` 注释警告 name／version 两行 `=` 两侧不能加空格（发布流程按标记注释替换）；`dspy/__metadata__.py:1-4` 同样以 `#replace_package_name_marker`／`#replace_package_version_marker` 标记构建期替换点。

## 7. 设计哲学与坑

**哲学**：提示词不是手写资产而是编译产物——签名是「函数类型」，模块是「函数体」，Teleprompter 是「编译器」，`dspy/teleprompt/teleprompt.py:10` 的 compile 协议就是编译入口。配置走全局单例＋context 覆盖（`dspy/dsp/utils/settings.py:165`／`dspy/dsp/utils/settings.py:216`），模块默认从 `settings.lm` 取模型（`dspy/predict/predict.py:149`），这让「换模型重编译」不碰程序代码。适配器把「提示长什么样」从模块中剥离，`dspy/adapters/base.py:314` 的调用链是格式可插拔的支点。

**坑（全部源码可证）**：

- 文档与代码不一致：`ReAct` docstring 写 max_iters 缺省 10，签名实际是 20（`dspy/predict/react.py:28` vs `dspy/predict/react.py:17`）。
- `dspy/signatures/signature.py:15` 的模块 docstring 让用 `signature_to_template` 兼容旧格式，全仓没有这个函数。
- `Signature.insert` 的越界检查放行 0 到 `len(lst)`，报错文案却写另一个区间还带多余花括号（`dspy/signatures/signature.py:470-473`）。
- `InputField`／`OutputField` 是函数不是类（`dspy/signatures/field.py:79`／`dspy/signatures/field.py:84`），`isinstance` 判断会踩空。
- `BaseLM.dump_state` 只按精确键名剥掉 `api_key`（另有一个内部类标记键），`api_base` 这类以 `api_` 开头的键会进状态（`dspy/clients/base_lm.py:344`）；`load_state` 拒绝自定义类时的报错文案写 `allow_unsafe_lm_state=True`，实际参数名是 `allow_custom_lm_class`（`dspy/clients/base_lm.py:390`）。
- `Module.batch` 返回注解写 list[Example]，实际装的是 forward 的输出（`dspy/primitives/module.py:269`）；usage 记账按 `if prediction_in_output:` 真值判断，没有输出字段的 Prediction 会被当成假而不挂 usage（`dspy/primitives/module.py:329`）。
- `Example.copy()` 不带 `_input_keys`，`with_inputs(...).copy(...)` 后再调 `.inputs()` 会抛 ValueError（`dspy/primitives/example.py:293-305`）。
- `Completions.__len__` 对空字典抛 StopIteration，而构造允许空（`dspy/primitives/prediction.py:159-162`）。
- `Refine`／`BestOfN` 的 `fail_count` 实际赋值是 `fail_count or N`（传 0 回落 N），失败分支 `idx > fail_count` 才抛——连续失败容忍次数不到名字暗示的 N 次（`dspy/predict/refine.py:91`／`dspy/predict/best_of_n.py:53`）。
- `Avatar` 构造参数 `max_iters=3` 在 forward 里没被读到，循环没有轮数上限（`dspy/predict/avatar/avatar.py:123-125`）；`_call_tool` 找不到工具时隐式返回 None（`dspy/predict/avatar/avatar.py:102-105`）。
- `ChatAdapter` 的 JSON 回退以 `LMError` 为界：LM 自身的错误（含上下文超长）不会被回退吞掉（`dspy/adapters/chat_adapter.py:90`）。
- `dspy/adapters/base.py:603`／`dspy/adapters/base.py:609`／`dspy/adapters/base.py:619` 三个 `_get_*_field_name` 返回注解写 `bool`，实际返回字段名或 None。
- `dspy/predict/retry.py` 整文件是注释掉的 `Retry(Predict)` 历史实现，无有效代码。

## 8. 深入索引

- 本单元精讲 12 篇：`explain/explain-01-repo-config.md`（仓根配置）…`explain/explain-12-teleprompt.md`（优化器与指令提议），逐层分工见各篇首节。
- 知识图谱：`$REPO/.understand-anything/knowledge-graph.json`（1054 节点／1880 边／14 层／16 步导览，validator 0 issues）；精简版 `onboard-input.json` 同目录。
- 既有 DeepWiki 单元：`讲透宇宙/05-侦/讲透AI-10K/stanfordnlp__dspy/`（54 页快照，只作背景，本文不复制其断言）。

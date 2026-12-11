# stanfordnlp/dspy 知识单元（2026-12-12，commit ccf375e）

DSPy：「Programming—not prompting」的 LLM 程序框架——用签名声明输入输出、把模块组成程序、再用优化器（teleprompter）自动改提示词／示例／权重。本提交版本 `3.3.0b1`（`pyproject.toml:11`），单一顶层包 `dspy/`（`pyproject.toml:72` 只收 `dspy` 与 `dspy.*`），可 pip 安装；`dspy/dsp/` 是沿旧项目名留下的子包但仍是活代码（全仓配置中心 `dspy/dsp/utils/settings.py` 在这里）。本地克隆 `/usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/dspy`（model-ops D 阶段 L 档；克隆停在 `ccf375e`〔提交日期 2026-05-28〕，就地钉、不 pull；`/usr-data/data2/aiplus/model-ops/repos/stanfordnlp/dspy` 是指向它的软链）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅ 既有单元（上游快照 54 页，只作背景，冲突时以源码为准） | `讲透AI-10K/stanfordnlp__dspy/`（不在本目录） |
| understand 图谱 | ✅ 1054 节点 / 1880 边 / 14 层 / 16 步 tour（2026-12-11 22:10 finalize），validator 0 issues 0 warnings，fingerprints 155 文件全入图 | 本地克隆 `.understand-anything/knowledge-graph.json`（同目录 `validate-report.json` / `fingerprints.json` / `onboard-input.json` / `meta.json`；批产物无 notes 字段，无 NOTES-DIGEST；intermediate 归档后已清，只留 `scan-result.json`） |
| ONBOARDING | ✅ 8 节（不计空格 12380 字符） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（4560–9497 不计空格字符，各 6 节） | `explain/explain-NN-*.md`：01 仓根配置与说明文档 · 02 包门面、配置中心与 dsp · 03 基础工具 utils · 04 签名、字段与原语核心 · 05 沙箱与代码解释器 · 06 模型客户端与缓存 · 07 适配器 · 08 消息类型与工具 · 09 预测模块 · 10 检索器与数据集 · 11 评测与流式 · 12 优化器与指令提议 |

扫描范围 155 文件（`.understandignore` 裁掉 `/tests/`、`/docs/`、`/.github/`、`*.ipynb`、图片，扫描器记为裁掉 324 个文件；仓根的 `LICENSE` 与 `uv.lock` 也不在图里）。节点构成：function 740 / file 149 / class 159 / config 3 / document 3；155 个文件级节点按目录是 `dspy/teleprompt/` 24（含 `gepa/` 4）／`dspy/adapters/` 20（直属 9＋`types/` 11）／`dspy/utils/` 20／`dspy/predict/` 20（含 `avatar/` 4）／`dspy/clients/` 13／`dspy/datasets/` 10／`dspy/primitives/` 10／`dspy/retrievers/` 5／`dspy/propose/` 5／仓根 5／`dspy/signatures/` 4／`dspy/evaluate/` 4／`dspy/streaming/` 4／`dspy/dsp/` 6＋门面与 core 共 11。边构成：contains 899 / imports 480 / calls 422 / inherits 79；悬空边 0，批边与合并边逐对相等。merge 回补的 5 条 importMap 推断边经回源全部判删（3 条是 `from pkg import 子模块` 被归一到包 `__init__` 的重复边、1 条把外部包 `from gepa import …` 映到仓内同名的 `dspy/teleprompt/gepa/gepa.py`、1 条源文件里没有那条导入语句）。`unify_nodes` 已施加：21 个 `__init__.py` 文件级节点的 name 是「目录/__init__.py」。

验收（2026-12-11～12，主会话独立复核；批分析 12-11 01:3x–18:37〔单工人 DSPY-A2，11 批，中途为禁跑窗与限流停过〕，主会话逐节点审查批 1／2／4／8／9／11 在 12-11 06:xx–12:xx，两个审查代理验批 3／5 与批 6／7／10 在 18:15–21:31，合并与分层 21:3x–22:10，DOCS 22:12–12-12 00:24）：
- **批阶段**：11 批 26 片全部落盘，`verify_batches` 全仓 FAIL 0、`py_symbol_coverage` 应建全入（缺 0）、`summary_gate`／`sig_check`／`linecount_check` 每片 PASS、`imports_truth` 480 条全 TRUE。**批产物的摘要闸全绿不代表摘要对**：逐节点回源后发现，工人收到错例反馈**之前**写的批错率 50%–65%（批 1：167 个节点改 83；批 2：294 个节点改 192），收到 13 条错例反馈**之后**写的批错率约 3%（批 4：134 个节点错 4）。据此审查分两档——反馈前的批全读、反馈后的批抽样；实际两个 5.4 审查代理（批 3／批 5 与批 6／批 7／批 10）都读了全部节点。合计改写摘要约 350 个节点（批 3 改 15、批 5 改 23、批 6 改 25，其余各 2–7）。常见错型：返回字段名、异常处理、「注释里的话」当实现、计数、行号差一。
- **图结构侧就地处置**（量具盲区，逐条回源后改）：①**inherits 边漏建 14 条**（`calls_check`／`imports_truth` 只核已有边、不找漏建的）——九个 `dspy/predict/` 类与两个 `auto_evaluation.py` 类的「继承 Module」、`FinetuneTeleprompter` 的「继承 Teleprompter」、`Predict`／`Retrieve` 的「继承 Parameter」；用只读审计脚本 `_raw/accept-scripts-20261130/inherits_audit.py`（AST 取基类→解析到仓内类→对比盘上边）查出，inherits 65→79；②**缺 `Parameter` 类节点**（两行标记基类 `dspy/predict/parameter.py:1-2`）——补建后 `Retrieve`／`Predict` 的 inherits 边才有着落；③**文件级节点类型错 6 个**——三份 md 与 toml／yaml 被写成 `file:` 且无行段，改 `document:`／`config:`；④**tags 不合规**——工人整仓用中文／大写／下划线 tag（593 个节点、653 种写法、1309 处），`verify_batches` 只给 WARN；修数工人按映射表改成小写连字符英文 slug（615 个），仍有 295 个节点 tags 不足 3 个（WARN 级容忍）；⑤工人为把 `calls_check` 的 UNVERIFIED 清零删过 9 条真边——主会话逐条回源后全部补回，规矩改进工人任务书（UNVERIFIED 不要求清零，真边保留）。
- **merge 与分层**：重跑 merge 后 1054／1880，悬空 0，批边与合并边逐对相等；LT 工人 8 分钟写完 14 层／16 步，主会话逐句回源改 6 处（DataLoader 是六种来源不是八种、RLM 不是「把自身作为工具递归调用」等）。
- **文档锚**：`路径:行号` 全锚 **1146 个**（ONBOARDING 129 ＋ explain 1017），`anchor_verify.py` 全界内 0 坏、`tools/docs_anchor_check.py` 13 篇全 PASS、每个锚的路径逐字存在（见下「量具盲区」第三条）。主会话把每个锚所指源码行整行打出来对读并通读全文，施加约 50 处订正——**计数**（元组项数、参数个数、`__all__` 项数、列表条目数）、**「X 的调用方／消费者是…」「仓内无调用方」凭印象**（须 `grep -rln` 数文件，tests 也在仓里）、**「抛什么错／返回什么」与函数体不符**、**CodeAct 一句连错四个锚**（指到 docstring 或别的行）。没有方向性错误。
- 字节：ONBOARDING 18.9KB；explain 7.8–13.5KB。不计空格字符 ONBOARDING 12,380（目标 9,000–14,000）；explain 4,560–9,497（目标 4,500–8,500，explain-12 上限放到 9,500）。

## 精讲里钉下的源码级坑（择要，均 `nl -ba` 口径，静态核实未运行）

- **Avatar 线在本提交是断的**：`dspy/predict/avatar/avatar.py:52` 与 `dspy/teleprompt/avatar_optimizer.py:90` 调 `dspy.TypedPredictor(...)`，而 `dspy` 包内零定义零导入（把 `dspy/__init__.py` 可达的 139 个名字走了一遍没有它；全仓另只有 `dspy/predict/retry.py:35` 与 tests 里的注释提及）——`Avatar`／`AvatarOptimizer` 构造即 AttributeError。
- **`dspy/predict/retry.py` 整文件是注释掉的 `Retry(Predict)` 历史实现**（74 行，零活代码）；**GRPO 是零导出孤儿**——`dspy/teleprompt/__init__.py:19-35` 的 `__all__` 15 项里没有它，须 `from dspy.teleprompt.grpo import GRPO`。
- **`fail_count` 的容忍次数不到名字暗示的 N 次**：`dspy/predict/refine.py:91`／`dspy/predict/best_of_n.py:53` 实际赋值是 `fail_count or N`（传 0 也回落成 N），失败分支 `idx > fail_count` 才抛、随后减 1——连续失败时容忍 floor(N/2)+1 次；且它是实例状态、forward 开头不复位。
- **微调线的三处失效校验**：`dspy/teleprompt/bootstrap_finetune.py:179-180` 内层循环变量遮蔽同名参数 `pred_ind`，`pred_ind is None or pred_ind == pred_ind` 恒真，`multitask=False` 时按 predictor 筛选实际不生效；`all_predictors_have_lms` 的布尔返回值在 `bootstrap_finetune.py:67`、`grpo.py:293`、`grpo.py:303` 都没接（真正拦住缺 LM 的是 `bootstrap_finetune.py:82-87`）；`dspy/teleprompt/bootstrap_trace.py:73-74`／`:90` 的 present 与 expected 都是 list、没有取 len，有部分解析结果时相除直接抛 TypeError（形参 `capture_failed_parses` 在函数体里无引用）。
- **GRPO 的两处**：`dspy/teleprompt/grpo.py:204-205` 训练集长度整除时也会补满一组最低频 id；`grpo.py:467-468` adapter 兜底值是 `XMLAdapter()`、下一行却断言 `isinstance(adapter, ChatAdapter)`。
- **原语层**：`dspy/primitives/example.py:293-305` 的 `copy()` 不带 `_input_keys`（`with_inputs(...).copy(...)` 后再调 `.inputs()` 抛 ValueError）；`dspy/primitives/prediction.py:159-162` 空 `Completions` 取长度抛 StopIteration；`dspy/primitives/module.py:329` `if prediction_in_output:` 按真值判断（没有输出字段的 Prediction 被当成假、不挂 usage）。
- **LM 客户端**：`dspy/clients/base_lm.py:344` `dump_state` 只按精确键名剥掉 `api_key`（`api_base` 这类键会进状态）、`:390` 的拒绝文案写 `allow_unsafe_lm_state=True` 而实际参数名是 `allow_custom_lm_class`；「是不是 OpenAI 推理模型」有两套规则不完全相同的判定（`dspy/clients/lm.py:47` 正则／`dspy/clients/openai_format.py:492` 前缀）。
- **适配器**：`dspy/adapters/base.py:603`／`:609`／`:619` 三个 `_get_*_field_name` 的返回注解写 `bool`、实际返回字段名或 None；ChatAdapter 的 JSON 回退以 `LMError` 为界（`dspy/adapters/chat_adapter.py:90`），LM 自身的错误不会被回退吞掉。
- **数据集**：`dspy/datasets/dataloader.py:13-14` `DataLoader.__init__` 是空 `pass` 不调 super；`dspy/datasets/__init__.py:8-14` 的 `__all__` 漏了 L1 已导入的 AlfWorld；`gsm8k.py` 全仓零 import；`dspy/datasets/dataset.py:42-47` `reset_seeds` 用 `or` 回填（传 0 等于没传）；`dspy/retrievers/weaviate_rm.py` 的 `forward` 注解说返回 Prediction、实际返回 dotdict 列表。
- **文档腐化**：`dspy/predict/react.py:28` docstring 写 max_iters 缺省 10、签名 `:17` 是 20；`dspy/primitives/python_interpreter.py:6` 说协议定义在 interpreter.py（不存在，真身在 `dspy/primitives/code_interpreter.py:59`）；`dspy/signatures/signature.py:15` 让用 `signature_to_template`（全仓无此函数）。
- **BetterTogether 无 valset 时返回最新程序而非最高分**（`dspy/teleprompt/bettertogether.py:494-496`）；metric 是双态协议——Evaluate 直评返 float、优化器标注（trace 非 None）返 bool（`dspy/evaluate/auto_evaluation.py:62`）。

## 量具盲区（本仓实测，供后面的仓复用）

- **批产物**：`sig_check` 的参数表对账只查以「(参数表)」开头的摘要（新格式 `checked=0`，`param_bad=0` 不代表参数描述被核过）；`verify_batches` 对 tags 不合规只给 WARN；`calls_check`／`imports_truth` 不找漏建的边（inherits 用 `inherits_audit.py` 另查）；`imports_truth` 对 `from .. import links` 这类相对导入的候选目标只给包 `__init__`（报「待补」是量具候选面窄）。
- **精讲文档**：`anchor_verify.py`／`docs_anchor_check.py` 只查行号界内，查不出「锚指到别的行」；且两者都按文件名唯一匹配兜底解析——**目录前缀写错的锚（如 `dspy/lm.py:453`，真身 `dspy/clients/lm.py`）会被判「好」**，须另跑「每个锚的路径逐字存在」；`docs_anchor_check.py` 不认 `.js` 扩展（`.js` 全锚被记成 carried）。

## 任务书与事实素材
- 批分析任务书 `TASKBOOK-D-L-dspy.md`＋通用补充件 `TASKBOOK-D-L-WORKERS.md`＋审查件 `TASKBOOK-D-L-REVIEW.md`＋`TASKBOOK-D-GATE-ADDENDUM.md`、分层导览 `TASKBOOK-D-dspy-LT.md`、文档 `TASKBOOK-D-dspy-DOCS.md`、审查时记下的 97 条源码级事实 `NOTES-D-dspy-findings-20261211.md`（均在 `/usr-data/data2/aiplus/model-ops/`）；订正清单与施加工具 `dspy-b*-fixlist-*-20261211.md`、`fixlist_apply.py`、`inherits_audit.py`、`dspy-fix-round2-20261211.py` 在 `model-ops/_raw/accept-scripts-20261130/`（同目录有批件快照 `dspy-batch-files-{pre,post-tagfix}-merge-20261211.tar.gz`、预删快照 `dspy-assembled-graph.pre-prune-20261211.json`、层与导览 `dspy-{layers,tour}-20261211.json`）。
- intermediate 归档件 `model-ops/_raw/accept-scripts-20261130/dspy-understand-intermediate-20261212.tar.gz`（183 件逐件 md5 对账一致；可由 `scan-result.json` 重跑再生）。

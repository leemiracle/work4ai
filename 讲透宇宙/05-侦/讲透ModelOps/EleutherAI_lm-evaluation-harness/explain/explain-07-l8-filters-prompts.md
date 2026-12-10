# explain-07 · 请求过滤与提示（图谱层 8，7 文件）

## 角色定位

这一层是「模型原始响应到最终答案的后处理带」：生成式任务的后端返回的是自由文本，要经 regex 抽取、大小写归一、多候选投票等过滤器才能变成可比对的答案串。`lm_eval/filters/` 六文件提供 12 个注册过滤器（extraction 4＋selection 3＋transformation 4＋custom 1）与管道组装器；`lm_eval/prompts/__init__.py`（130 行）是提示模板库 `PROMPT_REGISTRY` 的索引层。全部过滤器继承层 4 的 `Filter` 契约（`lm_eval/api/filter.py:8`），由 `ConfigurableTask.apply_filters`（`lm_eval/api/task.py:1160`）在每次评测时调用。

## 内部结构

- **`lm_eval/filters/__init__.py`（33 行）**：`build_filter_ensemble`（`lm_eval/filters/__init__.py:11`）读任务 YAML 的 `filter_list`，按顺序把过滤器名＋参数经 `partial(get_filter, ...)`（`lm_eval/filters/__init__.py:22`）实例化成 `FilterEnsemble`（`lm_eval/api/filter.py:34`）。同名单过滤器可引用多次、参数各自独立。
- **extraction（247 行）**：`RegexFilter`（`lm_eval/filters/extraction.py:16`，装饰器 `lm_eval/filters/extraction.py:15`）按 `regex` 与 `fallback` 从响应抽匹配组；`POSFilter`（`lm_eval/filters/extraction.py:66`，注册名 `regex_pos`）按组序号取部分匹配；`WhitespaceFilter`（`lm_eval/filters/extraction.py:110`，`remove_whitespace`）剥空白；`MultiChoiceRegexFilter(RegexFilter)`（`lm_eval/filters/extraction.py:123`，`multi_choice_regex`）对每个选项跑 regex、命中即判对该选项——多选任务的标配。
- **selection（61 行）**：`TakeFirstFilter`（`lm_eval/filters/selection.py:13`，`take_first`）丢掉重复采样只留第一条；`TakeKFilter`（`lm_eval/filters/selection.py:27`）取前 k 条；`MajorityVoteFilter`（`lm_eval/filters/selection.py:44`）多数投票——`generate_until` 配 `until` 与多次采样时三者常组合使用。
- **transformation（123 行）**：`LowercaseFilter`（`lm_eval/filters/transformation.py:8`）、`UppercaseFilter`（`lm_eval/filters/transformation.py:20`）做大小写归一（判分前消除模型大小写偏好）；`MapFilter`（`lm_eval/filters/transformation.py:32`）按 dict 做字符串映射；`SPANFilter`（`lm_eval/filters/transformation.py:62`，注册名 `format_span`）把抽取片段套进格式串。
- **custom（17 行）**：`CustomFilter`（`lm_eval/filters/custom.py:6`，装饰器 `lm_eval/filters/custom.py:5`）接收任意 callable——任务 YAML 里 `!function` 挂自定义过滤函数的通道。
- **decontamination（25 行）**：注册名 `decontaminate` 的存根——类属性 `name="track_decontamination"` 与注册名不一致（`lm_eval/filters/decontamination.py:11`），构造器 `path` 参数收而不用（`lm_eval/filters/decontamination.py:13`），`apply` 空实现（`lm_eval/filters/decontamination.py:21`）。
- **prompts（130 行）**：`PROMPT_REGISTRY` 是「category→prompt_name→模板串」两级索引 dict（`lm_eval/prompts/__init__.py:15`）；`get_prompt`（`lm_eval/prompts/__init__.py:23`）按 prompt_id/dataset/subset 三级回退查找；`load_prompt_list`（`lm_eval/prompts/__init__.py:72`）批量装载；`PromptString`（`lm_eval/prompts/__init__.py:115`）是模板的类型标签。

## 外部连接

- **上游**：任务 YAML 的 `filter_list` 字段（经 `TaskConfig`，`lm_eval/config/task.py:82`）声明过滤器链；`build_filter_ensemble`（`lm_eval/filters/__init__.py:11`）在 `ConfigurableTask.__init__`（`lm_eval/api/task.py:623`）阶段完成组装。
- **触发点**：主循环执行完请求后调 `apply_filters`（`lm_eval/evaluator.py:615` → `lm_eval/api/task.py:1160`），`FilterEnsemble.apply` 顺序产出 `filtered_resps` 写回 Instance。
- **注册表**：全部过滤器经 `@register_filter`（`lm_eval/api/registry.py:650`）进 filter Registry；`get_filter` 按名取件。
- **下游**：`filtered_resps` 进 `process_results`（`lm_eval/api/task.py:1455`）与 gold 比对——过滤不干净＝分数失真，这一层是「生成式任务分数可信度」的实际守门人。

## 数据流

单条响应的旅程：后端返回文本列表（多次采样）→ `FilterEnsemble.apply`（`lm_eval/api/filter.py:34`）逐过滤器顺序处理 → 每个过滤器对每条响应跑 `apply(resp, doc)` 返回新列表（抽取类一进一出、选择类多条变一条）→ 最终 `filtered_resps` 存回 Instance → `process_results`（`lm_eval/api/task.py:1455`）拿过滤结果与 `doc_to_target` 比对。典型链（数学任务）：`regex`（抽出最终答案）→ `remove_whitespace`（剥空白）→ `take_first`（重复采样取首条）。提示模板流独立：任务 YAML 的 `doc_to_text` 经 `apply_template`（`lm_eval/utils.py:622`）渲染 Jinja 时，可从 `PROMPT_REGISTRY`（`lm_eval/prompts/__init__.py:15`）取标准模板做前缀。

## 设计决策

- **过滤器是数据不是代码**：整条链由 YAML 声明（顺序＋参数），评测框架本身不改——与「任务即 YAML」哲学同构，新任务的答案抽取零 Python。
- **注册名与类名解耦**：`regex_pos`/`format_span`/`take_first_k` 的注册名比类名（`POSFilter`/`SPANFilter`/`TakeKFilter`）更贴用户语义——YAML 作者面对的是动词短语。
- **多条变一条在选择层做**：重复采样（n>1）的聚合被显式建模为 selection 过滤器（`lm_eval/filters/selection.py:44` 的多数投票），而非藏在打分器里——pass@k 与 majority-vote 两种口径都表达得出来。
- **存根诚实化**：`decontamination.py`（`lm_eval/filters/decontamination.py:5`）虽注册但不可用——层 11 的运行时去污染走 `get_train_overlap`（`lm_eval/decontamination/decontaminate.py:37`）另一条路，这个过滤器是未完成的历史接口，读代码时别被它的存在误导。
- **两级提示索引**：`PROMPT_REGISTRY`（`lm_eval/prompts/__init__.py:15`）按 category 分桶而不是平铺，同 ID 不同数据集可覆盖。

## 新人提示

新任务分数异常先打印 `filtered_resps`：九成是 regex 没抽到（走了 `fallback` 默认值 `[invalid]`）。写 regex 注意 `RegexFilter` 的 `group_select` 参数（`lm_eval/filters/extraction.py:16`）决定取第几个匹配组。多选任务直接用 `multi_choice_regex`（`lm_eval/filters/extraction.py:123`），别手工在 `process_results` 里做字符串包含。大小写敏感的判分任务记得评估 `lowercase`（`lm_eval/filters/transformation.py:8`）要不要进链——加它会提高也可能压低分数，属于任务设计决策。`custom` 过滤器（`lm_eval/filters/custom.py:6`）配 `!function` 标签（`lm_eval/tasks/_yaml_loader.py:27`）是逃生舱，但进了它就失去 YAML 纯净性。排查链路问题时记住过滤器是有序管道：`filter_list` 里靠前的过滤器输出会成为后者的输入（`build_filter_ensemble` 的组装顺序即执行顺序，`lm_eval/filters/__init__.py:11`），把 `lowercase` 放在 `regex` 之前可能让大小写敏感的模式失配——顺序错了整条链静默产出空结果，而日志只会显示 `[invalid]`，不会告诉你是哪一环断了。提示模板侧同理：`get_prompt`（`lm_eval/prompts/__init__.py:23`）的三级回退（prompt_id→dataset→subset）意味着同名模板在不同任务里可能解析到不同条目，改模板前先确认自己任务实际命中了哪一级。

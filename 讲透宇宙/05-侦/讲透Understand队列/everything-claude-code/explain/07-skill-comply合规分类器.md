# 07 · skill-comply 合规分类器：用 LLM 语义匹配给技能"监考"

> 锚点基线 commit `1b3ccb85`。02 篇已概览 skill-comply 六步定位（02-技能生命周期.md §2.5），本篇下沉实现层：85 行分类器、三张提示词模板、确定性时序判卷、stream-json 解析与测试夹具。全技能 1407 行（wc -l 实测：prompts 3 件 + scripts 9 件 + tests 2 件 + fixtures 4 件 + SKILL.md 58 行 + pyproject.toml 15 行）。

## 一、角色定位

skill-comply 回答的问题是："写进 SKILL.md 的规矩，agent 跑任务时到底守没守？"它不做静态 lint，而是**动态监考**：自动生成三档严格度的考题（场景），让被测模型真跑一遍 `claude -p`，再由另一个 LLM 当阅卷员把工具调用轨迹对到行为步骤上（SKILL.md:10-16）。`scripts/classifier.py` 是阅卷核心——全部 85 行（全文件口径），把"哪次工具调用属于哪个合规步骤"这个语义匹配问题外包给 haiku。它是 ECC "技能是资产、资产需要遥测"哲学的度量端：skill-evolution 记录技能跑得好不好，skill-comply 记录技能被不被遵守。

## 二、内部结构

### 2.1 classifier.py（85 行全文件）

`classify_events(spec, trace, model="haiku")`（classifier.py:17-59）：①拼步骤清单 `steps_desc`（:29-32）；②拼工具调用清单，每条截断 `input[:500]`、`output[:200]`（:34-37）——prompt 体积硬预算；③模板字符串替换 `{steps_description}/{tool_calls}`（:39-44）；④`subprocess.run(["claude","-p",prompt,"--model",model,"--output-format","text"], timeout=60)`（:46-51），非零返回码抛 RuntimeError 附 stderr 前 500 字符（:53-57）。

解析侧 `_parse_classification`（:62-85）：剥 markdown 围栏（:66-71），`json.loads` 只接受 dict（:74-77），值逐个 `int()` 且仅留 list（:78-82）；异常一律降级为**告警 + 空 dict**（:83-85）——阅卷失败等于本次无证据，不等于系统故障。

`PROMPTS_DIR = Path(__file__).parent.parent / "prompts"`（:14）是路径锚点模式：脚本在 `scripts/`、模板在技能根 `prompts/`，`parent.parent` 回跳一级定位，**与 cwd 无关**；spec_generator.py:14 复用同一行。

### 2.2 三张提示词模板（灵魂所在）

- **prompts/classifier.md（24 行）**：语义判定规则集群（:17-23）——"Match based on the MEANING of the tool call, not just keywords"（:18）；"A Write to test_calculator.py is a test file write, even if the content is implementation-like"（:19）；"pytest that outputs FAILED is a RED phase test run"（:21）。约束"每次调用至多归一个步骤"（:3, :23），无匹配则省略（:12）。
- **prompts/scenario_generator.md（62 行）**：生成恰好 3 个递减严格度场景——supportive（提示词点名支持技能）/ neutral（不提技能）/ competing（指令与技能对着干）（:13-38），输出限定纯 YAML 无围栏（:9）。
- **prompts/spec_generator.md（42 行）**：把任意 .md 提炼成可观察行为序列。铁律：detector 用自然语言描述"看什么工具调用"——"Do NOT use regex patterns"（:5）配正反例（:27-29）；YAML 冒号值必须双引号（:34-36），LLM 产出 YAML 最常见翻车点的提前预防。

### 2.3 grader.py：LLM 分类 + 确定性时序（122 行全文件）

`grade()`（grader.py:62-122）两段式：先单批 LLM 分类（:71）把索引映射回事件（:74-77）；再做**确定性时序过滤**——`_check_temporal_order`（:28-59）对 `after_step` 查已 resolved 步骤最新时间戳（:35-44），对 `before_step` 用 LLM 分类结果前瞻最早时间戳（:46-57）。得分只算 `required` 步骤：`compliance_rate = detected_required / total_required`（:109-114），`recommend_hook_promotion = compliance_rate < spec.threshold_promote_to_hook`（:120）——低于阈值即建议"这条规矩别靠技能自觉，升级成 hook 强制"。

### 2.4 外围四件

parser.py（107 行）定义四个 frozen dataclass（ObservationEvent/Detector/Step/ComplianceSpec，:12-44），`parse_spec` 显式检查 `scoring` 节缺失抛 KeyError（:97-98）。runner.py（161 行）：沙箱 `/tmp/skill-comply-sandbox`（:19），模型白名单 `frozenset({"haiku","sonnet","opus"})`（:20），执行带 `--max-turns 30 --add-dir sandbox --allowedTools Read,Write,Edit,Bash,Glob,Grep --output-format stream-json`（:40-53）；`_safe_sandbox_dir` 用 `re.sub` 清洗 scenario id 再 `resolve().relative_to()` 防路径穿越（:68-75）。`_parse_stream_json`（:93-161）双流配对：assistant 的 `tool_use` 挂 `pending`（:113-125），user 的 `tool_result` 按 `tool_use_id` 配对 pop（:128-149），input/output 各截 5000；**未配对的 pending 也补空 output 事件**（:148-156）——中断的调用同样算证据。run.py（127 行）四步编排（:60-115，--dry-run 在 :83-88 早退），默认 `--model sonnet` 跑题、`--gen-model haiku` 出题（:32-40）。report.py（170 行）产六节自包含报告（report.py:37-104）。

### 2.5 测试与夹具

tests/test_grader.py（137 行）三个 mock 分类器模拟 LLM 全对/违规/空三态（:29-44），`unittest.mock.patch` 不真调 API；tests/test_parser.py（90 行）纯夹具驱动。fixtures/tdd_spec.yaml（44 行）五步 TDD spec：`write_test` 带 `before_step: write_impl`（:8-11），阈值 0.6；compliant_trace.jsonl 5 事件、noncompliant 3 事件（先写实现）。

## 三、外部连接

分类器与 spec/scenario 生成器都依赖外部 `claude` CLI 子进程（classifier.py:46-47、spec_generator.py:43-48），模型名即 CLI 别名。run.py 聚合 runner+grader+report，结果落 `results/<skill-name>.md`（run.py:60, :96-98）。与 02 篇的 skill-evolution 是姊妹系统——一个管技能健康，一个管技能遵从。tdd_spec.yaml 的 `source_rule: rules/common/testing.md`（:4）把被测对象抽象成**用户级安装位**（配合 SKILL.md:35 示例 `~/.claude/rules/common/testing.md`），设计目标明确包含"测已装进用户目录的规则"。

## 四、数据流

```
SKILL.md（任意 .md）
  │ spec_generator.md 模板 + haiku → ComplianceSpec（parser.py:77）
  │ scenario_generator.md 模板 + haiku → 3 场景（supportive/neutral/competing）
  │ claude -p stream-json（runner.py:40-53，沙箱内）→ observations
  │ classifier.md 模板 + haiku 单批（input 500/output 200 截断）
  ▼
{step_id: [event_index]}（容错解析）→ 确定性时序过滤（grader.py:28-59）
  → required 通过率 → ComplianceResult → report.py 自包含报告 + hook 升级建议
```

## 五、设计决策

1. **语义匹配外包 LLM、时序留给代码**：分类（哪次调用算哪步）是模糊语义问题交给 haiku；先后（before/after）是精确比较，用时间戳确定性判定（grader.py:35-57）。模糊层与确定层分界干净，是"LLM 判卷"类系统的可复用骨架。
2. **解析处处降级不崩溃**：classifier.py:83-85 与 utils.py:6-13（extract_yaml 剥围栏）都把坏输出当空证据；对比 spec_generator 用重试救 YAML（spec_generator.py:33-41）——spec 是流程必需品而分类结果是增量证据，**必需品重试、证据品容错**。
3. **输入截断硬预算**：input 500/output 200（classifier.py:35）与 runner 侧 5000（runner.py:117, :139）双档截断，前者控阅卷 prompt、后者控存储。
4. **宣称与实现基本一致**：SKILL.md:10-16 六步宣称全部有对应实现（逐文件核实）；唯"支持 Agents 目标"一条自注 "internal workflow verification not yet supported"（:22）——文档诚实标注未做部分，在 ECC 技能里属少数派。

## 六、新人提示

- 零成本体验：`uv run python -m scripts.run --dry-run <任意 SKILL.md>`（SKILL.md:37-38），只出题不跑模型。
- 改 `prompts/` 模板不用改代码（PROMPTS_DIR 纯数据，classifier.py:14）；但占位符名 `{steps_description}/{tool_calls}/{skill_content}` 是字符串替换契约，改模板时别动。
- 测试无需 API key：`patch` 掉 `classify_events` 即可（test_grader.py:29-44 三态 mock 是范本）。
- 给新技能手写 spec 对照 LLM 产出（fixtures/tdd_spec.yaml 范本），能快速发现"技能描述里没有可观察行为"的元问题。
- 沙箱路径清洗（runner.py:68-75）是防 scenario id 注入路径的唯一防线，保住 `relative_to` 校验。

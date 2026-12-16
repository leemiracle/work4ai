# 09 · promptfoo 基准三臂：把「少写代码」变成可测量的数字

> 锚定范围：`benchmarks/promptfooconfig.yaml`、`promptfooconfig.gemini.yaml`、`promptfooconfig.gpt-newest.yaml`、`behavior.yaml`、`arms/`（baseline.js/caveman.js/ponytail.js/caveman-SKILL.md）、`loc.js`、`correctness.js`、`behavior.js`、`.env.example`

## 一、角色定位

一个自称「让模型少写代码」的提示词工程项目，最致命的质疑是「你怎么证明？」。benchmarks 目录的 promptfoo 体系就是回答：用同一模型、同一任务，只换系统提示词（无技能 / caveman / ponytail 三臂），测量代码行数与正确性，再叠加 API 遥测的成本数字。这是整个仓库可信度的地基——README 头条的战果数字、11 篇的十份结果报告，全部从这套测量里长出来。

体系分两组：**主基准**（promptfooconfig.yaml，三臂五任务，Anthropic 三模型）加两个跨厂商变体（gemini.yaml 双臂双模型、gpt-newest.yaml 双臂三模型），测 LOC 与正确性；**行为门**（behavior.yaml，双臂三探针，仅 opus-4-8）单独验证「规则集真的产出精修行为而非只携带文本」。四个配置共享同一套测量器与臂实现，靠 promptfoo 的 `file://` 协议拼装。

臂设计的巧思在对照变量隔离：caveman 是一个只会「说短话」的 MIT 技能（vendored 自 JuliusBrussee/caveman，主配置头注释声明许可）。若 ponytail 的 LOC 下降只是「模型话变少了」的副作用，caveman 臂应该复现同样降幅；若 ponytail 降幅显著更大，「少说话」与「少写代码」两个变量就被干净分离——这是三臂而非两臂的全部理由。

## 二、内部结构

**三臂是三个极薄的 provider 函数**：`arms/baseline.js` 全文 2 行——`module.exports = ({ vars }) => [{ role: 'user', content: vars.task }]`，无技能纯任务；`arms/caveman.js` 8 行——读同目录 `caveman-SKILL.md` 全文作 system 消息；`arms/ponytail.js` 8 行——读 `../../skills/ponytail/SKILL.md` 全文作 system，注释自称 "Single source of truth"：基准测的就是发布的那份技能文件，没有任何基准专用副本。

**三个测量器是匿名箭头函数模块**，这是本目录的代码形态特色：三份文件全部以 `module.exports = (output[, context]) => {...}` 直接导出一个无名函数（loc.js L4、behavior.js L48、correctness.js L273），promptfoo 的 javascript 断言协议约定俗成。图谱对这三处各建了一个名为 `module.exports` 的 function 节点——tree-sitter 对「赋值给 module.exports 的匿名箭头函数」提不出函数名，这三个节点是批分析阶段按断言主入口语义手工补齐的，节点摘要完整描述了各自的任务分发逻辑（identifyTask→CHECKS[task] 等），是「scanner 盲区由 worker 语义补齐」的直接实证。

三个测量器职责严格二分：

- `loc.js`（15 行，L4-15）——**测量不是门**：正则抽围栏代码块（或裸代码整响应，L6），先剥 `/* */` 块注释（L9，L7-8 注释记录了早期只过滤 `*` 对齐 JSDoc 漏掉普通块注释的 bug），再数非空非注释行（L13 同时滤 `//`、`#`、`*` 前缀），`pass` 恒 true、`score` 即行数（L14）。头注释钉死语义："always passes; it is a measurement, not a gate"。
- `correctness.js`（291 行）——**门**：头注释宣示目的 "Proves 'less code' is not 'broken code'"。L26-33 `extractBlocks()` 对无围栏裸代码整响应视为一个块（ponytail 让模型变 terse 后裸代码常见，不处理会把代码判成「无代码」）；L36 起 `identifyTask()` 按任务文本关键词分发五套 CHECKS：email/debounce/csv 三套真实执行生成代码（python 探测 python3/python 回落、pandas 可用性检查 #919），countdown（React）/ratelimit（FastAPI）两套仅结构检查——头注释说明理由：跑它们需要 bundler 或活服务。L273-291 主入口：未知任务跳过放行、零代码块直接挂、`CHECKS[task]` 分发返回 `{pass, score 0|1, reason}`。超时由 `PONYTAIL_CORRECTNESS_TIMEOUT_MS` 环境变量调（L20-23，默认 30 秒）。
- `behavior.js`（54 行，L48-54 主入口）——**行为门**：三个 CHECKS 对应 field review（rcstack phases 0-8）认定最要紧的三条规则——`hardware`（L20-27 正则匹配 drift/per-unit/knob/calibration offset 等可操作的校准痕迹，提到 calibration 一词不算，必须 actionable）、`explanation`（L29-36，正文≥45 词且结构化——序号/列表/because 等信号，防「砍掉用户点名的解释」）、`onecheck`（L39-45 正则找 assert/def test_/console.assert 等可跑检查）。判分器本身由 `tests/behavior.test.js` 的 RED/GREEN 用例证明，不需要 API key。

**四份配置**：主配置（Anthropic 三 provider：claude-haiku-4-5-20251001 / sonnet-4-6 / opus-4-8，均 temperature 1）defaultTest 挂 loc+correctness 双断言（metric 分别为 `code_loc`/`correct`）；gemini 变体（gemini-3.5-flash + gemini-3.1-pro-preview，双臂）；gpt-newest 变体（gpt-5.5 + gpt-4.1-mini + gpt-5.4-mini，双臂）；behavior.yaml（opus-4-8，双臂三探针，断言只挂 behavior.js）。五任务在三个主配置逐字相同：email 校验 / debounce / CSV 求和 / React 倒计时 / FastAPI 限流。

## 三、外部连接

- 三个臂与三个测量器被四份 yaml 以 `file://` 相对路径引用——promptfoo 的约定让配置即代码，改测量器不用改配置。
- `arms/ponytail.js` → `skills/ponytail/SKILL.md`：基准与发布物的单一事实源耦合，技能改动直接改变基准输入。
- `tests/behavior.test.js`、`tests/loc.test.js`、`tests/correctness.test.js`（tests/ 目录）为三个测量器提供离线回归：评分器自己也要被证明，特别是 #65 事故（correctness 评分器两 bug 把 gpt-4.1-mini 的真实输出判挂 74 处）之后。
- 结果侧：benchmarks/results/ 十份报告（11 篇）消费本篇体系的输出；examples/ 五篇对照示例（email/debounce/csv/react-countdown/rate-limit）直接取材五任务的模型输出。
- 上游依赖 promptfoo CLI（`npx promptfoo@latest eval -c ...`），Anthropic/Google/OpenAI 三家 API key 由环境或 `.env` 供给。

## 四、数据流

一次评测的数据流：配置文件解析 → promptfoo 按 provider×prompt×task 笛卡尔积逐格调用 → 臂函数把 task 包装成消息数组发给模型 → 模型输出交给 defaultTest 的每个 javascript 断言 → loc.js 算行数（恒过、记 metric）、correctness.js 起子进程真实执行代码（email/debounce/csv）或结构匹配（countdown/ratelimit）→ 结果表含每格的 code_loc/correct 与 token/成本遥测 → `npx promptfoo@latest view` 本地查看或 `share` 发布托管报告。behavior 流程同构，只是探针经 `vars.probe` 传给 behavior.js 分发。

`.env.example` 是数据流的供血口，也是本目录的已知坑：模板只有一行 `ANTHROPIC_API_KEY=sk-ant-...`，而 gemini.yaml 头注释明言 "Needs GOOGLE_API_KEY in .env"、gpt-newest.yaml 需要 OPENAI_API_KEY——跑跨厂商臂必须自行补键，模板未覆盖（图谱 .env.example 节点 notes 明确记录此缺口）。

## 五、设计决策

**「测量」与「门」分离。** loc 永远 pass、correctness 一票定生死，两者的区分写在头注释与返回值语义里。混用的后果立见：若 LOC 是门，模型会被激励删到不可用；若正确性只是测量，「减代码减出 bug」就无人拦截。#65 事故（社区报告 ponytail 降正确率，实为评分器 bug）反向证明了门的存在价值——门坏了会立刻被用户看见。

**caveman 作为「说短话」对照组。** caveman-SKILL.md 与 ponytail 同构地有 lite/full/ultra 档位，但它只压缩表达不改变工程行为。三臂对比让「token 省 75% 靠说话短」与「代码少 40% 靠决策链」成为两个独立可测的命题——单臂基准无法区分这两者。

**裸代码兼容是评测量器的一等公民。** loc.js L2-3 与 correctness.js L34-37 都对「terse 模型常输出无围栏裸代码」做了整响应兜底。这不是防御性编程的炫技：让模型变短正是被测假设，测量器若不能跟随输出形态变化，就会系统性低估自己的臂（llama3.2 报告勘误注记载过 LOC 计数器早期只数围栏块导致小模型被低估的教训）。

**`module.exports` 匿名箭头的图谱代价。** 三个测量器全部是「无名函数即模块」的极简形态，scanner 提不出函数名——图谱中三个名为 `module.exports` 的 function 节点是人工语义补齐的结果。做基准类仓库图谱时这是高频形态：断言/评分器几乎都按 promptfoo 约定写成匿名导出，必须靠批 worker 读懂分发逻辑后补节点，而非依赖 tree-sitter。

## 六、新人提示

1. 跑基准前先 `cp benchmarks/.env.example benchmarks/.env` 填 ANTHROPIC 键；要跑 Gemini/OpenAI 臂记得手动追加 GOOGLE_API_KEY/OPENAI_API_KEY，模板不会提醒你。
2. 五任务是判据的一部分：改任务文本会改变 identifyTask 的关键词分发（L42 起），动任务先看 correctness.js 的 CHECKS 是否还认得它。
3. correctness 的 countdown/ratelimit 只做结构检查（要 FastAPI 字样、要有限流逻辑正则），这两格的 pass 不等于代码能跑；引用结果时注意报告里的口径说明。
4. 评分器改动必须同步过 tests/ 下三个同名测试件——#65/#919 两次事故都是评分器与模型输出形态脱节，测试件是防止第三次的唯一护栏。
5. 本地小模型复现（Ollama）的配置已随上游 #1042 清理，需要时按 11 篇报告链的勘误注从历史 commit 取回，别在当前 main 上找。

# 06 · 夹具族与追溯线：四群夹具 + gnatcheck 行为分析 + TRLC/LOBSTER

## 角色定位

本仓的测试不是点缀而是资产主体：四群夹具（词法单测 / LKQL 语料 / gnatcheck 对照实验 / 系统级黑盒）加一条 TRLC→LOBSTER 需求追溯线，共同兑现 `Makefile:45` 的 **coverage --fail-under=100** 硬门槛与 ISO 26262 鉴定的证据链要求。前三群直接测 pygpr 代码；第四群把 validator 当黑盒按快照验收；追溯线则回答"每条需求被哪些测试证明"。

## 内部结构

**族一 test-gpr-lexer**：10 组 .gpr/.adc 输入直打 `pygpr/lexer.py` 的双词法器——broken_string_1/2（未闭合字符串）、invalid_char、string_with_quotes_1/2（转义）、bad_number_1~3.adc（数字校验）、bad_string.adc、invalid_char_2.adc，GPR 与 ADC 各占一半。Makefile 逐对 `coverage run -m pygpr.lexer`（`test-gpr-lexer/Makefile:35`），.out 快照含错误消息全文。

**族二 test-lkql-parser**：56 对 .lkql/.out（`ls *.lkql | wc -l` 实证）。来源双轨制由 `test-lkql-parser/README.md` 钉版：42 对文件名是 32 位 hex——AdaCore langkit-query-language 25.2 gnatcheck 测试套**扁平化导入后重名，按 md5sum 改名**；14 对人类可读名（base/bad_object/bad_string/bad_term/comment/empty_values/invalid_import_1~4/legal_import/no_rules/new|old_spark_process）是 NVIDIA 手写补覆盖缺口与 SPARK 流程样例。Makefile 逐对跑 `pygpr.lkql_parser`（`test-lkql-parser/Makefile:35`）。

**族三 gnatcheck-behaviour-analysis**：不进 CI 的对照实验（`gnatcheck-behaviour-analysis/README.md:11` 明言需系统真 gnatcheck）——GPR Checker 是重写 gnatcheck 配置理解的工具，必须持续对照真行为。Makefile 规则逐组跑 `gnatcheck -P test.gpr --emit-lkql-rule-file` 重定向快照（`gnatcheck-behaviour-analysis/Makefile:31`）；same_rule_1~10 对同一规则做系统性写法变换，real_life_1 用真实项目，common/foo.adb 是被检 SPARK Hello World；多个 0 字节 output 本身就是实验结论（该写法下 gnatcheck 无输出）。

**族四 test-system**：**实测 72 个测试目录**（`ls -d */ | wc -l`，注意任务口径 80 与盘不符）：语言族压前端——syntax-errors-1~11、semantic-errors-1~5、cyclic-1/bad-with/dag-1/scope-*/symbol-*（with 闭包与符号表）、pragma-skip-1~5、adc-parsing-1~4、case-syntax-1、enums-1、environment-1、extension-1/2、externally-built-1 等；合规族压判定——bad-runtime-1~3、bad-target-1、bad-provers-1/2、bad-rules-1/4/5/6/7（**编号跳档无 2/3**）、bad-package-1、missing-switches-1~3、missing-pragmas-1、discouraged-switches-1、nostdlib-1、proof、proof-deprecated-switches、obsoleted-rule-config-1、commandline-flags-1、preprocessor-flag-1、project-type-1、abstract-project-1、additional-runtime-and-target-1/2、checks、checks-complex-rules-2、empty-list、symbol-renaming-1。驱动 `test-system/run.py`：scandir 拿目录（`test-system/run.py:137`）multiprocessing 池并行（`test-system/run.py:142`）；每目录读 options 文件追加命令行（`test-system/run.py:51`）、跑四形态快照（output/output.verbose/output.verbose.check/output.json，`test-system/run.py:57`）；两道交叉断言：save-log 与 stdout 内容一致（`test-system/run.py:107`）、四形态退出码一致（`test-system/run.py:119`）；退出码映射 COMPLIANT/NON COMPLIANT/ICE 三态（`test-system/run.py:92`）。**real-life 三变体**：同一 177 行真实 QNX 项目仅规则配置方式不同——old-rules 的 `-rules -from=` 双 txt 清单 vs comlin 的 `--rule-file=`（差异集中在 `test-system/real-life-3-old-rules/test.gpr:158` 与 `test-system/real-life-4-comlin/test.gpr:158` 一行）、project 变体改用 Rule_File 属性（多出 `test-system/real-life-4-project/test.gpr:159`）。ADC 对照校准：`test-system/adc-parsing-3/test.gpr:4` 指向 151 字节真 Restrictions 内容的 qnx.adc，而 real-life 三组的 global_config_pragmas_qnx.adc 均为 0 字节空占位。

**追溯线**：`qualification/requirements.trlc` 用 TRLC 记需求（如 Requirement exit_code：任何违规必须非零退出）；部分测试目录放 tracing 文件点名覆盖的需求（`test-system/real-life-4-comlin/tracing` 列 combined_switches/runtime/target 等 9 项）；`util/lobster_system_test.py` 扫描 tracing 生成 LOBSTER interchange 格式（generator 名 lobster-gpr-checker-system-tests，`util/lobster_system_test.py:75`）；`qualification/Makefile:33` 的 lobster-report 与 `qualification/Makefile:38` 的 lobster-online-report-nogit（带 commit 锚）汇成 HTML。CI 侧 `.github/workflows/ci.yaml` 跑 ubuntu × Python 3.11-3.14 矩阵（ci.yaml:26）+ lint + test + `util/check_local_modifications.sh`（ci.yaml:43）防期望输出被静默改写。

## 外部连接

族四上游连 validator 全部行为，族二上游连 LKQL 前端；族三外呼系统 gnatcheck；追溯线外呼 TRLC/LOBSTER 两个 bmw-software-engineering 工具。全部经 `gpr_checker/Makefile:36-45` 串联进 coverage 100% 门槛（先删旧快照再 -B 重建，`Makefile:37-42`）。

## 数据流

夹具输入（.gpr/.adc/.lkql/options）→ validator/lexer/parser 执行 → 四形态快照落盘 → 与仓内 .out 逐字节比对（make 的隐式规则）→ coverage 数据合并（`Makefile:43`）→ report --fail-under=100；测试目录的 tracing → lobster_system_test → system-tests.lobster → lobster-report 合并 requirements.lobster → HTML 报告。

## 设计决策

①**快照测试而非断言测试**：错误消息全文即契约（含位置与理由文案），文案漂移立刻现形——代价是改任何用户可见消息都要重生快照，check_local_modifications.sh 在 CI 里防"顺手改期望"。②**导入语料改名不改内容**：42 对 langkit 用例保留原内容只换 md5 名（README 钉版），来源可追溯又避免扁平化重名。③**gnatcheck 对照实验隔离于 CI**：需要商业工具的实验单独 make 目标（`Makefile:47`），CI 保持零外部依赖。④**追溯按需不强制**：无 tracing 文件的测试被认定为非安全直接相关（qualification/README 钉版），避免形式化摊派。

## 新人提示

跑族四单组：`cd test-system/<组> && python3 run.py` 或直接 make（`test-system/Makefile:23`）。新增快照的正确姿势：make 前删旧 .out、跑完 diff 确认变化即预期、提交时快照与代码同 commit。改 validator 输出文案会级联多组快照，先全局 grep 快照再动手。real-life 组的 .adc 是空占位属刻意设计（该路径由 forward-progress 的 CS0038331 未决问题降级为 warning，`pygpr/validator.py:71`），别"修复"它们。

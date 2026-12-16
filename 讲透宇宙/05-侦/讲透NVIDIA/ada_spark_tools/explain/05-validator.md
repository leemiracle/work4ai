# 05 · validator 主校验：validate_gpr（739-870）与 main（873-1008）

## 角色定位

`pygpr/validator.py`（1012 行）是装配总成：把双前端、规则引擎、开关表、消息系统拧成一个 CLI 工具。上半部是按安全手册编号组织的分项校验函数（Builder/Compiler/Prove/Check 四包 + 全局属性），下半部 validate_gpr 与 main 承担编排与入口。全部检查编号（2.2.2~4.3.4）的语义都在 `docs/user_manual.md:97` 一节对账。仓根的 `gpr_checker/validator.py:28-31` 只是安装后的入口垫片。

## 内部结构

**依赖闭包（validate_gpr，`pygpr/validator.py:739`）**：工作表循环——dep_list 与 lim_list 两集合驱动（`pygpr/validator.py:761`），每弹出一个文件就建 GPR_Parser 只跑 parse_context_clause（`pygpr/validator.py:775`）拿 with 依赖，新依赖规范化为绝对路径并入队（`pygpr/validator.py:777`），已解析过的出队（`pygpr/validator.py:784`）。随后 top_down（`pygpr/validator.py:704`）递归：done/in_progress 两集合，命中 in_progress 即报 cyclic dependency 并列出环上全部文件（`pygpr/validator.py:715`）；先递归普通依赖再 parse 自己（`pygpr/validator.py:723`），limited 依赖在主体之后补跑（`pygpr/validator.py:733`）。文件不存在当场报错（`pygpr/validator.py:770`）。

**四包校验**：validate_project（`pygpr/validator.py:559`）先放行两类项目——带 skip pragma（`pygpr/validator.py:565`）与 Externally_Built=true（`pygpr/validator.py:573`）；checked_packages 分派表（`pygpr/validator.py:586`）把 Builder→validate_builder_package（Global_Configuration_Pragmas 检查，`pygpr/validator.py:175`）、Compiler→validate_compiler_package、Prove→validate_prove_package、Check→validate_check_package 各就各位，缺包按各自 check_id 报 issue（`pygpr/validator.py:619`），缺 Check 还追加 "zero gnatcheck rules are enabled"（`pygpr/validator.py:622`）；Naming 包被禁（`pygpr/validator.py:628`）。Runtime 属性用正则 `.*[/\\](.*_runtime)[/\\].*` 从路径提取名字（`pygpr/validator.py:661`）对白名单（`pygpr/validator.py:670`）；Target 同构（`pygpr/validator.py:682`）。

**开关核 validate_switches（`pygpr/validator.py:80`）**：项目开关 ∪ 命令行开关（`pygpr/validator.py:106`，位置表区分来源 ：108）；必需（:113 报缺失）、禁用（:127 报存在）、劝阻（:139 只 warning）三档逐个消费；剩余减合格集（:150）再过谓词（:157），仍剩的按 fallthrough 编号 2.2.6 全部判不合规（:159）。

**Prove 包特例（`pygpr/validator.py:328`）**：Switches 属性已 deprecated——发现即报 issue 并 error 终止（`pygpr/validator.py:354`）；Proof_Switches("Ada") 为基集，其余语言实例是**基集 + 增量**的并集（`pygpr/validator.py:383`），与编译器开关的覆盖语义相反。**Check 包（`pygpr/validator.py:411`）**：+R/-from= 旧式配置报 deprecated（`pygpr/validator.py:474`）；--rule-file= 只许一个（`pygpr/validator.py:492`）；规则文件解析失败报 4.3.4（`pygpr/validator.py:509`）。

**main（`pygpr/validator.py:873`）**：argparse 四组参数——environment 组 -X 与三类 --additional-*-flag（`pygpr/validator.py:878`）、permitted target/runtime 直改 switches 白名单（`pygpr/validator.py:964`）；--validate 才真正执行校验（`pygpr/validator.py:908`、`pygpr/validator.py:797`）；报告器渲染两段 checklist：fully checked 六项 + partially checked 四项（`pygpr/validator.py:819`、`pygpr/validator.py:828`），fmt_findings 把 0 渲染成 VERIFIED（`pygpr/validator.py:842`），总裁决看 issues 是否为空（`pygpr/validator.py:868`）。异常分三档：AssertionError/ICE 打印报 bug 横幅返回 2（`pygpr/validator.py:990`）；普通 Error 返回 1（`pygpr/validator.py:1004`）；干净返回 0（`pygpr/validator.py:985`）。

## 外部连接

上游全仓：parser/ast（项目树）、lkql_parser（规则文件）、adc_parser（`pygpr/validator.py:59`）、rules+switches（判定）、errors（消息）。下游：`test-system/run.py:44` 以固定参数组合调它并抓四形态输出；LOBSTER 追溯线把测试结果挂回需求（`util/lobster_system_test.py:75`）。

## 数据流

main 解析参数 → 注入 externals 与白名单扩展 → validate_gpr：闭包收集（只 parse with）→ top_down 全量 parse+语义执行 → 可选 JSON 序列化（`pygpr/validator.py:793`）→ validate_closure 遍历符号表逐项目校验（`pygpr/validator.py:800`）→ Message_Handler 的 issues 字典渲染报告 → 退出码。

## 设计决策

①**两遍 parse**：闭包遍只读 with 子句（便宜），全量 parse 推迟到拓扑序——依赖项目的属性先求值，继承语义才正确。②**问题聚集不早退**：issue 全部非致命，一次运行报全所有不合规项（鉴定工具要完整清单，不是首个错误）。③**命令行开关与项目开关同权进入校验**（`pygpr/validator.py:106`）但位置标签区分（"Compiler commadline"，:107，原文拼写错误），报告能指出来源。④AssertionError 归 ICE：断言是工具自身的契约，坏输入永远走 Error。

## 新人提示

调试单个夹具最快路径：`cd test-system/<组> && python3 ../../validator.py test.gpr --validate --verbose`（对照 `test-system/run.py:44` 的调用形态）。新增 check_id 时同步四处：validator 报 issue、user_manual checklist、fully/partially_checked 字典（`pygpr/validator.py:819`）与 qualification/requirements.trlc。退出码语义被 run.py 用来标 COMPLIANT/NON COMPLIANT/ICE 三态（`test-system/run.py:92`），勿引入第四态。--no-std-output 必须配 --save-log（`pygpr/validator.py:948`）。

# 04 · 规则引擎（rules.py）与开关策略表（switches.py）

## 角色定位

这两个文件共同回答一个问题："这个项目配置符合安全手册吗？"分工是**逻辑与数据彻底分离**——`pygpr/rules.py`（218 行）实现 gnatcheck 规则的检查策略（对象怎么查、issue 怎么报），`pygpr/switches.py`（363 行）则是纯数据字典：编译器/GNATProve/GNATcheck 三工具的必需、禁用、劝阻、合格开关清单与理由文案。validator 的每个判定都能在这两处找到出处；手册改版通常只动 switches.py。

## 内部结构

**rules.py 类层次**：抽象根 Simple_Rule_Enforcement（`pygpr/rules.py:31`）持 rule_name/scope/message 三元组与固定 issue_id "4.3.4"（`pygpr/rules.py:39`）。核心 dispatch（`pygpr/rules.py:41`）三档分派：成员无值 → perform_simple_check（`pygpr/rules.py:50`，标注 no cover——当前无此形态规则）；值是 List_Literal → 逐实例 perform_complex_check 任一通过即真（`pygpr/rules.py:57`）；否则单实例检查（`pygpr/rules.py:65`）。perform（`pygpr/rules.py:84`）按 common→ada→spark 顺序查三表：common（rules 表）必查，ada_rules 仅当 scope=="ada"（`pygpr/rules.py:92`），spark 分支当前是死代码（`pygpr/rules.py:95`，注释明言留作扩展）——全查空才 flag_issue。中间层 Rule_Enforcement 加属性名概念，其 perform_simple_check 恒 False：带属性的规则无参数即无意义（`pygpr/rules.py:110`）。两个具体策略：**Contains_Enforcement**（`pygpr/rules.py:116`）要求列表型属性含特定字符串，值非列表报非致命错误（`pygpr/rules.py:128`）；**Boolean_Enforcement**（`pygpr/rules.py:152`）要求布尔属性等于期望值。数据点 REQUIRED_GNATCHECK_RULES 只有 4 条（`pygpr/rules.py:184`）：三条 Forbidden_Pragmas contains 检查（Extensions_Allowed/Validity_Checks/Ignore_Pragma，`pygpr/rules.py:187`）+ Goto_Statements 布尔检查（`pygpr/rules.py:211`），后者的理由文案直接引用 ISO 26262-6:2018 Table 6 row 1i。

**switches.py 数据表**（模块级常量，无类）：ALLOWED_ADA_RUNTIMES 两项（`pygpr/switches.py:28`）；ALLOWED_TARGETS 分代注释——24.1 两项、25.1 加 riscv32/64-elf（`pygpr/switches.py:34`）；REQUIRED_ADA_COMPILER_SWITCHES 17 组必需编译开关，键支持元组（同义开关一组）值是理由（`pygpr/switches.py:44`，如 -fcallgraph-info 为 GNATstack 服务 :68、-gnatyr 为唯一 ID 大小写一致 :69）；BANNED_ADA_COMPILER_SWITCHES 大字典（`pygpr/switches.py:73`）——逻辑是"凡压制必需警告的开关都禁"（:107）；DISCOURAGED（`pygpr/switches.py:139`）多为"已被 -gnatwa 覆盖，开了没意义"（:172）；QUALIFIED_ADA_SWITCHES（`pygpr/switches.py:194`，注释标明源自 GNATPro 25.2 SafetyManual v2）；GNATProve 三表：REQUIRED（`pygpr/switches.py:263`，--checks-as-errors=on 等）、BANNED（`pygpr/switches.py:271`，含全部 --mode 降级组合）、QUALIFIED_SPARK_SWITCHES（`pygpr/switches.py:301`）；谓词函数 also_qualified_gnatprove 前缀匹配 --level/--report/--memlimit/--steps/--timeout、--prover= 的白名单集合 {altergo,cvc5,z3}（`pygpr/switches.py:324`）与 -jN 正则（`pygpr/switches.py:329`）；GNATcheck 侧 REQUIRED 只有 -U（`pygpr/switches.py:335`）。

## 外部连接

消费方唯一：validator.py。validate_switches 是通用消费核，接收 switches.py 的表作参数（`pygpr/validator.py:309`）；REQUIRED_GNATCHECK_RULES 在 validate_rule_file 末尾统一执行（`pygpr/validator.py:551`）；Runtime/Target 判定查 ALLOWED_* 两表（`pygpr/validator.py:670`、`pygpr/validator.py:684`）；CLI 的 --additional-permitted-target/runtime 直接往这两表 add（`pygpr/validator.py:964`）——**数据表运行时可扩展**。

## 数据流

LKQL 三表 → enforcement.perform 逐条查询 → 命中静默、未命中 flag_issue（mh.issue 带 4.3.4 编号，`pygpr/rules.py:142`）。开关侧：项目文件的 Default_Switches/Switches 属性求值成集合（`pygpr/validator.py:299`）∪ 命令行开关集合（`pygpr/validator.py:106`）→ validate_switches 三档消费 → 剩余未消费集合减合格集与谓词合格项 → 仍剩按 2.2.6 fallthrough 报 issue（`pygpr/validator.py:153`）。

## 设计决策

①**封闭世界白名单**：开关判定的终局不是"黑名单没查到就放行"，而是"剩余未识别全部报不合规"——安全鉴定的默认否定姿态。②**元组键同义开关**：(-gnatwa, -Wall) 一组键（`pygpr/switches.py:48`）表达"二选一即满足"，避免重复条目。③**策略对象而非 if 链**：新增规则 = 在 REQUIRED_GNATCHECK_RULES 追加一个对象实例，dispatch/issue 框架全复用。④spark 分支留死代码并注释（`pygpr/rules.py:97`）：为将来 spark 专属规则预留接口，100% 覆盖率下用 no cover 标注。

## 新人提示

改 switches.py 要警惕 Python 隐式字符串拼接：QUALIFIED_ADA_SWITCHES 的 -param 系列在 `pygpr/switches.py:211-222` 多处漏逗号，六七个相邻字面量被拼成三条畸形长串（实测 `'-param l1-cache-size=0-param l1-cache-size=2…'` 形态在集合内），单独使用 `-param l1-cache-size=2` 会误中 fallthrough——补逗号即修，但会改快照，需同步重生成。禁用表的键同样支持元组（`pygpr/switches.py:77`）。新增 enforcement 记得 issue 文案要含规则名/属性/期望值三元组（`pygpr/rules.py:142` 的格式），夹具 bad-rules-4~7 是判定行为的活快照。

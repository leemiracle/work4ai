# 讲透 ada_spark_tools（NVIDIA）

> NVIDIA ada_spark_tools——**Ada/SPARK GNAT 项目规则检查器 pygpr**：双前端解析基座（一基座双词法器）→GPR 前端（parser 412 行+ast 34 类 Typed_Entity 真名）+LKQL 前端（15 类）→rules 策略+switches 数据表分离→validator 1012 行四段主校验；TRLC/LOBSTER 资质追溯线+**56 对 hash 语料**（42 langkit 25.2 导入 md5+14 NVIDIA 手写）+test-system 72 目录系统夹具。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**664n/522e/13 层/14 步 tour**，双 validate 0/0，fingerprints 575@53b25e5f |
| onboarding | ✅ 2026-11-18 | `onboarding/ONBOARDING.md`（8 节 6510 字不计空格，115 锚） |
| explain 6 篇 | ✅ 2026-11-18 | `explain/01-06` 合计 **21202 字符**，247 锚 |

## 战况（31 批，跨 1308+冻结窗+宿主重启零损失）

batch-1 三 part（ast 34 类全量节点+32 条 inherits 逐条核实）；56 对语料=42 hash 名（langkit 25.2 导入扁平化重名改 md5sum）+14 手写补覆盖（bad_*/invalid_import 等）。

## 甄别精选（源码级实证）

1. **switches.py:211-222 -param 系列漏逗号**→Python 隐式字符串拼接出 3 条畸形合格项；单独 `-param l1-cache-size=2` 会 fallthrough 误判（运行时验证坐实）
2. **lkql_lexer.py:165 记号名 DOUBLE_EQ 与 KINDS 的 DOUBLE_EX 不匹配**——`!!` 输入走 ICE 而非正常错误
3. lkql_parser.py:42 stab 死字段；Typed_Entity 真名带下划线（ast.py:537）
4. **100% 覆盖率门槛**（gpr_checker/Makefile:45 `--fail-under=100`）
5. test-system 实测 72 目录（任务口径 80 与盘不符）；qnx.adc 空文件对照校准（0 字节的是 global_config_pragmas_qnx 四处占位；adc-parsing-3/qnx.adc 反是 151 字节真内容）
6. real-life 三变体 diff 集中在 test.gpr:158（旧式双 txt 清单 vs --rule-file vs Rule_File 属性三代演进）

## 分层速览（13 层，575 文件节点）

解析基座(4) → GPR 前端(3) → LKQL 前端(2) → 规则引擎(2) → 校验器 CLI(4) → 文档(12) → 构建 CI(10) → 追溯线(7) → 夹具四群(21/114/56/174/166)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 双微仓 XI 终局）*

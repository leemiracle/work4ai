# 讲透 excelize（qax-os/excelize）

> Go 编写的 Office Excel 文档读写库（XLAM/XLSM/XLSX/XLTM/XLTX）。本目录为 understand 全链知识产物归档；
> 图谱在仓内 `.understand-anything/knowledge-graph.json`。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ | 2037 节点 / 3484 边 / 14 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 114 文件 @2966ca59 |
| merge | ✅ | 34 分片（8 逻辑批）合流，0 悬空边；Go 扁平单包 imports=0 为真值（依赖关系由 tested_by 39 + calls 281 + depends_on 38 表达） |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（8 节，约 3800 字，行号锚 30+，全部源码核实） |
| explain | ✅ | `explain/` 6 篇（六节结构，每篇 2000-3500 字符级，行号锚 80/80 终验通过） |

## 产物索引

- `onboarding/ONBOARDING.md` — 8 节上手指南：项目定位/File 部件模型/生命周期/数据网格/公式与格式双核心/富对象域/流式/测试体系
- `explain/01-excelize-go-核心门面与File结构体.md` — File 结构体、Options、NewFile/Save 族与内置模板
- `explain/02-calc-go-公式引擎686节点.md` — 单文件 1.9 万行：token→AST→求值 + 400+ 内置函数，formulaArg 联合体
- `explain/03-adjust-go-插删行列联动调整引擎.md` — adjustHelperFunc 9 元函数表：九类部件坐标联动
- `explain/04-numfmt-styles-数字格式与样式引擎.md` — 207 函数格式引擎（18 token handler）+ 样式双向映射
- `explain/05-stream-go-流式写入器.md` — StreamWriter 恒定内存顺序写、Flush 收尾语义
- `explain/06-drawing-go-图形锚点与Drawing部件.md` — 三种锚点/EMU 换算/读写双 schema

## 层次速览（L01-L14）

工程与社区设施 → 核心门面与文件生命周期 → 工作簿部件与安全（crypt）→ OOXML 骨架模式 → 工作表管理 → 行列单元格与联动调整 → **公式引擎（692 节点，calc.go 686 为主）** → 样式与数字格式 → 流式写入器 → 图表与迷你图 → 图片形状 Drawing → VML 批注表单 → 表格验证透视切片 → 测试基座与夹具（495 节点）。

## 源码级要点（锚均经核实）

- calc.go 19441 行单文件承载公式引擎全部（CalcCellValue @ calc.go:878，tokenToFormulaArg @ :1502）
- adjust.go:33 的 `[9]func` 函数表是插删行列一致性的中枢，改坐标类部件必查
- stream.go 流式表与常规 API 互斥，Flush（stream.go:748）前文件不完整
- drawing 域读写双 schema：xmlDrawing.go（44 类型写）/ xmlDecodeDrawing.go（28 类型读）
- 测试基座 prepareTestBook1（excelize_test.go:1651）被 10+ 测试文件复用；numfmt_test.go 4000+ 行表驱动

# excelize 上手指南（ONBOARDING）

> 基于 understand 知识图谱（2037 节点/3484 边/14 层/16 步 tour，commit `2966ca59`）生成的代码库导览。
> excelize 是 Go 编写的 Office Excel 文档读写库，支持 XLAM/XLSM/XLSX/XLTM/XLTX 全格式。

## 1. 项目定位与全景

excelize（`github.com/xuri/excelize/v2`，本仓 qax-os/excelize 镜像）解决的问题是：**不依赖 Office 运行时与 CGO，用纯 Go 生成与解析 OOXML 格式的 Excel 文档**。它的形态是「扁平单包」——85 个生产 `.go` 文件全部落在包根目录（无子包），仅 `test/` 放夹具；公共 API 以 `File` 结构体的方法族暴露，内部按文件名划分功能域（cell.go/rows.go/chart.go/calc.go……），文件名即模块名。

依赖面极窄：`go.mod` 仅声明 mscfb（CFB 复合文档解析，服务加密工作簿）与 testify（测试断言）两个直接依赖。CI 双工作流：`go.yml` 多版本 Go 矩阵跑 gofmt/vet/test + 多平台交叉编译，`codeql-analysis.yml` 定时静态安全扫描。

**读代码的推荐入口**：`excelize.go`（门面与核心结构体）→ `file.go`（生命周期）→ 任一功能域文件。每个 `*_test.go` 都是同名生产文件的用法样例集。

## 2. 核心数据模型：File 即"内存中的 zip 包"

一切 API 的宿主是 `excelize.go:31` 的 `type File struct`：它以内置 `map[string][]byte`（`xlsxDescriptor` 派生的部件表）持有解包后的全部 OOXML 部件（workbook.xml、worksheets/*.xml、sharedStrings.xml、styles.xml……），外加 `Options` 打开选项（`excelize.go:113`，密码/损坏修复/Unix 时间戳等）与 zip 读写器。**理解这一点的推论**：excelize 的读写单位是「部件」——任何 API 最终都落到「读某部件 XML→改内存结构→写回部件」的三段式上。

- `OpenFile`（`excelize.go:133`）从磁盘装载，`OpenReader`（`excelize.go:192`）从 `io.Reader` 装载；
- 部件级模式（schema）集中在 22 个 `xml*.go` 文件：`xmlWorksheet.go`（82 个类型）映射 worksheet 主部件、`xmlChart.go`（62 类型）映射图表、`xmlDrawing.go`（44 类型）映射 drawing 写路径、`xmlDecodeDrawing.go`（28 类型）是读路径专用解码 schema——**读写两套 drawing schema 并存**是 OOXML 库的常见形态，新人不要试图"统一"它们。

## 3. 新建、保存与内置模板

`file.go:31` 的 `NewFile` 基于内置模板构造最小合法工作簿——模板常量全部在 `templates.go`（各部件的 XML 原型 + 源关系与命名空间清单），这样新建文件不需要从磁盘读任何东西。落盘族四件套：`Save`（`file.go:59`）、`SaveAs`（`file.go:71`）、`Write`（`file.go:111`，流式写 `io.Writer`）、`WriteToBuffer`（`file.go:139`，返回内存 buffer）。`Close` 释放打开模式下的临时文件。

## 4. 数据网格：工作表、行列单元格与联动调整

- **工作表**：`sheet.go:51` `NewSheet` 建表、`sheet.go:376` `SetSheetName` 重命名、`sheet.go:460` `GetSheetMap` 列全部表、`sheet.go:1093` `SearchSheet` 按值搜索；复制/移动/隐藏/页面布局/页眉页脚/分页符/工作表保护同文件。视图与属性在 `sheetview.go`、`sheetpr.go`。
- **单元格**：`cell.go:129` `SetCellValue` 按值类型分发到 SetCellInt/Float/Bool/Str；`cell.go:71` `GetCellValue` 读取（带格式化选项）；`cell.go:789` `SetCellFormula` 写公式；`cell.go:1081` `SetCellHyperLink` 超链接。
- **行列**：`rows.go:61` `GetRows` 一次读全表；`rows.go:85` `type Rows` + `rows.go:99` `Next()` 是惰性迭代器（大文件不整表载入）；插删行/行高/行分级同文件。列操作（宽/可见性/插删/迭代器）在 `col.go`。
- **合并与联动（深水区）**：`merge.go:52` `MergeCell` 合并；真正的工程难点在 `adjust.go:63` `adjustHelper`——插删行列后，合并单元格、自动筛选、表格、计算链、超链接、公式引用、条件格式、数据验证与图形锚点的坐标要**整体联动修正**（`adjust.go:33` 的 `adjustHelperFunc` 是 9 个调整函数的函数表）。这是电子表格库最易出一致性 bug 的域，改动需全量跑 `adjust_test.go`（1339 行回归）。

## 5. 两大计算核心：公式引擎与数字格式

- **公式引擎**：`calc.go` 单文件约 1.9 万行、686 个图谱节点，是全库心脏。`calc.go:878` `CalcCellValue` 是入口：token → AST（`parseToken`/`tokenToFormulaArg`）→ 递归求值（`calcCellValue`），数据模型是 `formulaArg`/`formulaFuncs`；400+ 个 Excel 内置函数（数学/统计/财务/文本/查找/日期/工程/数据库/动态数组）以同名函数实现。公式依赖的维护在 `calcchain.go`（calcChain.xml 惰性读写 + `deleteCalcChain` 清理）。
- **数字格式引擎**：`numfmt.go` 207 个内部函数，负责 GetCellValue 的呈现格式：格式码解析、四段式（正/负/零/文本）节、日期时间/百分比/货币/科学计数/分数渲染（18 个 token handler，如 `fractionHandler`/`dateTimeHandler`）与本地化。`numfmt_test.go` 4000+ 行表驱动用例是行为基准。

## 6. 样式与富对象域

- **样式**：`styles.go:991` `NewStyle` 把 `Style` 对象写进 styles.xml（字体/填充/边框/对齐/保护），`styles.go:1656` `GetStyle` 反向读；主题色经 `hsl.go` 的 HSL/RGB 互转。
- **图表**：`chart.go:1190` `AddChart` 支持 60+ 种图表类型（含组合图），模式在 `xmlChart.go`（62 类型）；图表工作表（chartsheet）单独成文件。迷你图（sparkline.go）按组添加。
- **图片/形状**：`picture.go:195` `AddPicture`、`picture.go:251` `AddPictureFromBytes`（自动扩展内容类型）；`shape.go:288` `AddShape` 文本框/几何形状；锚点计算与坐标↔EMU 换算在 `drawing.go`（两单元格/一单元格/绝对三种锚点）。
- **批注/表单控件（VML）**：`vml.go:50` `GetComments`、`vml.go:124` `AddComment`（写 comments*.xml + VML drawing 双部件）、`DeleteComment`、表单控件与页眉页脚图片（六种格式）同文件；模式在 `vmlDrawing.go`（34 类型）。
- **结构化数据**：`table.go:80` `AddTable` + AutoFilter；`datavalidation.go:111` `NewDataValidation`（下拉列表/范围/提示样式）；`pivotTable.go:160` `AddPivotTable`（缓存定义/字段/区域计算）；`slicer.go:90` `AddSlicer`（表/透视表双源 + 缓存生命周期）。
- **工作簿级**：`workbook.go:25` `SetWorkbookProps`、`workbook.go:128` `ProtectWorkbook`；文档属性四组读写在 `docProps.go:165`；加解密在 `crypt.go`（`Decrypt` at 143 / `Encrypt` at 163），实现 ECMA-376 Agile/Standard 全流程（CFB 解析 + SHA512/AES 密钥派生）。

## 7. 流式写入器与性能设计

`stream.go` 的 `StreamWriter` 面向海量导出场景：`stream.go:114` `NewStreamWriter` 挂到指定工作表后，`stream.go:388` `SetRow` 逐行写入（`stream.go:327` `RowOpts` 行内样式/富文本），`stream.go:748` `Flush` 统一落盘并回写 sharedStrings 计数与部件关系。**设计要点**：写入过程不缓存整个工作表，内存恒定；代价是只能顺序写（不能回头改已写行）。配套测试有 65536 行大数据场景。整个库的性能哲学一致：部件惰性读写（calcChain 惰性、Rows 迭代器惰性、drawing 惰性解析），默认只碰用到的部件。

## 8. 测试体系与上手路径

31 个 `*_test.go` 与生产文件一一对应，共同基座在 `excelize_test.go`：`excelize_test.go:1651` `prepareTestBook1`（另有 3/4/5）构造的基准工作簿被 10+ 个测试文件复用。夹具在 `test/`：`Book1.xlsx`（多表多类型数据，读路径基准）、`BadWorkbook.xlsx`（损坏文件错误路径）、`CalcChain.xlsx`、`MergeCell.xlsx`、`SharedStrings.xlsx`、`encryptAES.xlsx`/`encryptSHA1.xlsx`（加解密样例）、`test/images/` 六种图片格式（bmp/emf/emz/tiff/wmf/wmz）。

**建议上手路径**：①跑通 README 的 quick start（NewFile → SetCellValue → Save）→ ②读 `excelize.go`/`file.go` 理解 File 与部件模型 → ③按需进入功能域（业务是读数据就从 rows.go 的 Rows 迭代器入手；业务是报表生成就从 styles.go + chart.go 入手）→ ④改任何插删行列相关逻辑前，先读懂 `adjust.go` 的 adjustHelper 函数表 → ⑤给公式引擎加函数时对照 `calc.go` 中同族函数的 formulaArg 处理模式，并在 `calc_test.go` 补表驱动用例。

> 图谱导航：14 层从工程设施（L01）到测试夹具（L14），16 步 tour（T01-T16）按"全貌→File→模板→OOXML 骨架→工作表→行列单元格→联动调整→样式数字格式→公式引擎→流式→图表→图片形状→VML→结构化数据→加密→测试"的叙事展开，见 `knowledge-graph.json`。

# 04. numfmt.go + styles.go：数字格式与样式引擎

## 角色定位
这两个文件构成 excelize 的「视觉表达层」。numfmt.go（7865 行、207 个内部函数）是数字格式引擎：把数值按 Excel 格式码（如 `#,##0.00%`、`yyyy-mm-dd`）渲染成展示字符串，服务 GetCellValue 的格式化输出。styles.go（3750 行）管理样式对象与 styles.xml 部件的双向映射：字体/填充/边框/对齐/保护/数字格式 ID，外加条件格式样式与主题色。

## 内部结构
numfmt.go 的核心是 `numberFormat` 结构体（numfmt.go:36）+ 18 个 token handler 组成的解析渲染管线：`prepareNumberic`（numfmt.go:5251）预处理数值串，`getNumberFmtConf`（numfmt.go:5312）解析格式码配置，然后按格式码的四段式节（正数;负数;零;文本）分发到 `positiveHandler`（numfmt.go:5615）、fractionHandler、dateTimeHandler、currencyLanguageHandler 等专项渲染器，alignmentHandler 负责占位对齐。styles.go 侧：`NewStyle`（styles.go:991）把用户侧 Style 结构翻译成 styles.xml 的 numFmt/fonts/fills/borders/cellXfs 记录并返回样式 ID；`GetStyle`（styles.go:1656）反向读；`getThemeColor`（styles.go:1478）处理主题色/索引色到 RGB 的解析（配合 hsl.go 的 HSL/RGB 互转）。

## 外部连接
- numfmt 的消费方：cell.go GetCellValue 的格式化选项、styles.go 的自定义格式码校验；
- styles 的消费方：几乎所有写 API 都接受 styleID 参数（SetCellStyle/SetRow 的 RowOpts/AddTable 的表格样式）；
- xmlStyles.go（33 类型）是部件模式；xmlTheme.go 的主题配色经 getThemeColor 介入；
- 测试：numfmt_test.go 4000+ 行表驱动用例锁住全部格式码渲染行为，styles_test.go 覆盖 NewStyle 全选项与条件格式、主题色、默认字体、样式 ID 读写。

## 数据流
样式写入：用户 Style 对象 → NewStyle 查重/追加 styles.xml 各节 → 返回 cellXfs 索引 → 调用方把 ID 贴到单元格/行/列/表格。格式渲染：单元格原始值 + numFmtId → 取格式码字符串 → numberFormat 引擎逐 token 渲染 → 展示字符串。两条流在「数字格式」处交汇：styles.xml 定义 numFmtId→格式码映射，numfmt.go 负责按码渲染。

## 设计决策
1. **渲染而非存储**：格式化只在读取时发生，单元格内永远是原始值——与 Excel 文件格式语义一致（显示层与数据层分离）。
2. **207 函数的细粒度拆分**：每个 token 类型一个 handler，新增格式 token 只加函数——与 adjust.go 的函数表同款思路，是本库处理「组合爆炸」的统一武器。
3. 4000 行表驱动测试把格式渲染钉成规格说明——渲染行为即契约，防止“顺手优化”改变输出。
4. 样式查重：NewStyle 对等价样式返回同 ID，控制 styles.xml 膨胀。
5. **numberFormat 结构体承载渲染全程状态**（numfmt.go:36）：值、格式码、本地化配置与各 token 的解析进度都在一个结构体上流转，18 个 handler 以方法形态共享上下文——与「函数表+显式传参」的 adjust.go 是两种都成立的组织法，对比读很有味道。

## 新人提示
①调试格式问题的最小复现是「一个格式码 + 一个值」直接进 numfmt_test.go 的表里；②主题色（theme tint）算错先查 getThemeColor 与 hsl.go 的往返，不要怀疑格式引擎；③自定义格式码超过内置 ID 范围时 styles.xml 要写 numFmt 节点，NewStyle 已处理，但手拼 XML 时容易漏；④numfmt.go 的函数名带历史大小写风格（prepareNumberic 拼写如此、7865 行大体量），grep 时注意；⑤四段式节的缺席有默认规则（只有一段时负数带负号复用正数节、零复用正数节、文本原样输出），渲染不符合预期先数分号；⑥6767 行的 numfmt.go 里 token handler 之间有调用链（如 alignmentHandler 包裹 positiveHandler 的输出，numfmt.go:5276 一带可见组合调用），读代码沿调用链走比按行序读快。

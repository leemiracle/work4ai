# 05. stream.go：StreamWriter 流式写入器

## 角色定位
stream.go（866 行）是海量数据导出的专用通道。常规 API（SetCellValue 逐格写）要求整个 worksheet 结构驻留内存，百万行场景不可行；StreamWriter 把写模式改为「顺序单向」：行写完即序列化进 XML 流，内存占用有恒定上限。这是 excelize 在大数据导出场景能对标（乃至胜过）COM 交互方案的关键设计，官方注释给出的示例规模是 102400 行 × 50 列带样式数据。

## 内部结构
`StreamWriter` 结构体（stream.go:27）字段即设计陈述：`file *File` 宿主、`Sheet`/`SheetID` 目标表、`worksheet` 惰性持有的表结构、`rawData bufferedWriter` 行数据缓冲（**内存块超 16MB 自动溢写磁盘临时文件**，见 NewStreamWriter 注释 stream.go:47 一带，初始化在 stream.go:126 挂 TmpDir 选项）、`rows` 已写行计数、`mergeCellsCount` + `mergeCells strings.Builder` 合并区累积、`tableParts` 表格部件引用——全部为顺序写优化。API 族：`NewStreamWriter`（stream.go:114）把流式器挂到指定工作表（该表此后不得再用常规 API 写）；`SetRow`（stream.go:388）写一行——值切片 + `RowOpts`（stream.go:327，行高/样式/富文本），单元格序列化由 writeCell（stream.go:650）完成；`AddTable`（stream.go:170）流式表格；另有列宽、合并单元格、分页符的流式变体；`Flush`（stream.go:748）收尾：写完最后的行、回写 sharedStrings 计数、刷新部件关系，未 Flush 即保存会报错。溢写缓冲的实现在文件尾部的 `bufferedWriter`（注释 stream.go:789、定义 stream.go:793）——一个用临时文件扩展的缓冲写入器。

## 外部连接
- 上游：file.go 的 File 是宿主（NewStreamWriter 是 File 方法）；
- 下游：写出的 worksheet XML 走常规保存管线（Save/Write 打包 zip）；
- 支撑：cell.go 的类型化序列化函数被 SetRow 复用（writeCell @ stream.go:650）；styles.go 的样式 ID 语义不变；File.streams 字段（excelize.go:31 起）记录活跃流式器，是同表互斥的检查依据；
- 测试：stream_test.go 含 65536 行大数据场景、列操作、表格、合并单元格与分页符用例。

## 数据流
NewStreamWriter → （可选）先设定列宽/合并等静态属性 → SetRow 循环（每行：值→XML 行元素→编码器直写；inline string 优先进 sharedStrings 的缓冲策略）→ Flush（flush 行缓冲 + 修正 sharedStrings count 属性 + drawing/rel 收尾）→ 常规 Save。行一旦写入不可回改——流式语义的本质约束。

## 设计决策
1. **单向流换取恒定内存**：明确放弃随机写能力，与常规 API 划清边界（同表互斥），不做「伪流式」的内存缓存妥协。
2. **两级内存策略**：行数据先进内存块，超 16MB 由 bufferedWriter 溢写磁盘临时文件（TmpDir 可经 Options 定制）——「恒定内存」的准确含义是恒定上限而非零磁盘；溢写期间 GetCellValue 不可用（官方注释明示）。
3. **Flush 显式收尾**：部件计数修正（sharedStrings 的 count/uniqueCount）必须等全部行写完，让用户掌控提交点而非自动 flush 造成半成品文件。
4. 行内富文本与样式走 RowOpts 局部定义，不回查 styles.xml——减少流式路径的部件往返。
5. 合并区/表格引用用 strings.Builder 与字符串字段累积（而非切片反复扩容），Flush 时一次性拼进 XML——顺序写的每个数据结构都为追加语义选型。
6. 65536 行测试场景对齐 Excel 老版 sheet 上限，是回归基准而非演示。

## 新人提示
①流式表与常规 API 互斥：NewStreamWriter 之后对该表用 SetCellValue 是未定义行为，代码评审重点盯；②忘记 Flush 是新手第一大坑（保存报错或文件缺尾部）；③超大导出先算 sharedStrings 策略——重复字符串多时流式收益最大；④不要在流式路径里读该表（GetCellValue），读写混用会破坏流状态；⑤web 服务里配合 f.Write 直接输出响应体，避免中间文件落盘。

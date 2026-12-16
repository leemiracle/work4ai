# 03. adjust.go：插删行列的联动调整引擎

## 角色定位
adjust.go（1157 行）解决电子表格库最阴险的一致性问题：插入或删除行列后，**所有按坐标存储的东西都必须联动修正**。它是 excelize 工程成熟度的试金石——多数「能写不能改」的竞品库就死在这一步。入口 `adjustHelper`（adjust.go:63）被 rows.go 的 InsertRows/RemoveRow 与 col.go 的 InsertCols/RemoveCol 共同驱动。

## 内部结构
方向语义先钉住：`adjustDirection` 是布尔自定义类型（adjust.go:25），`columns adjustDirection = false`、`rows = true`（adjust.go:28-29）——一行代码定义的枚举贯穿全部 9 个调整函数。核心是 `adjustHelperFunc`（adjust.go:33）——一个 9 元素的函数表，数组类型 `[9]func(*File, *xlsxWorksheet, string, adjustDirection, int, int, int) error`，每项负责一类部件的坐标调整，参数依次为文件/工作表结构/表名/方向/起始序号/偏移量/表 ID。驱动逻辑 adjustHelper（adjust.go:63）按方向与偏移量逐表执行这组函数，任何一步失败即报错回滚语义（依赖上层不再继续）。9 个调整函数覆盖：合并单元格、自动筛选、表格（table）、计算链（calcChain）、超链接、公式引用、条件格式、数据验证、图形锚点（drawing）——注意公式引用调整与 calcCache 失效的联动，图形锚点调整与 drawing.go 的 from/to 结构共享。

## 外部连接
- 触发方：rows.go / col.go 的插删 API；
- 被调整对象分散在全库：merge.go 的合并区、table.go 的表格区域、datavalidation.go 的验证范围、styles.go 的条件格式、calc.go 的公式引用字符串、drawing.go 的锚点坐标、sheet.go 的超链接与分页符；
- 回归防线：adjust_test.go 1339 行，逐一验证每类部件调整后的行为；
- 调用链上的伙伴：rows.go 的 InsertRows/RemoveRow/DuplicateRow 与 col.go 的 InsertCols/RemoveCol 是仅有的五个触发入口；图形锚点调整直接改 drawing.go 的 from/to 结构；公式引用调整的产出会触发 calcCache 失效（否则下次求值命中旧引用的缓存——隐蔽 bug 温床）；calcchain.go 的 deleteCalcChain 在表结构变化时配合清理。

## 数据流
以 InsertRows(sheet, row, n) 为例：定位 worksheet 结构 → 遍历 adjustHelperFunc 表对 9 类部件依次执行坐标平移（行号 ≥ 插入点的条目 +n；删除点区间内的条目按语义删除或收窄）→ 公式引用重写（A5→A7 类平移，跨删除区的引用按 Excel 规则处理）→ 回写部件。每个调整函数独立处理自己部件的序列化形态，互不感知——这正是函数表解耦的价值。方向语义在函数内部由 dir 参数分支：同一个函数既处理行偏移也处理列偏移，坐标访问器（行号/列号 getter/setter）按 dir 选择——这就是 columns=false/rows=true 单布尔枚举能撑起全部九个函数的原因。删除方向还须处理「区间整体消失」的边界：合并区被删空要整条移除、公式引用指向已删区域按 Excel 行为降级。

## 设计决策
1. **函数表而非 switch**：新增部件类型只需加一个调整函数并扩表，不动驱动逻辑；9 个函数同签名同错误语义，可整体遍历。
2. **接受“全有或全无”的简单性**：不做增量回滚（部件 map 内存态可丢弃重来），错误路径靠上层放弃修改实现。
3. **公式引用重写是最难的一段**：引用形态多（相对/绝对/跨表/R1C1 语义），调整函数与 calc.go 的解析器共享引用工具，避免两套引用理解。
4. 调整只管坐标不管值——值的移动由 worksheet 行结构（row 元素的 r 属性）天然承载，调整器不碰单元格数据本身。

## 新人提示
①改任何「按坐标存储」的新部件（如新增图形类型）时，必须同步在 adjustHelperFunc 表加调整函数，否则插删行列后该部件坐标悬空——这是最容易漏的回归点；②调整函数的参数 (dir, num, offset) 语义在行/列两个方向上是镜像的，测试要双向都写；③debug 时优先对比调整前后的 worksheet XML（f.WriteToBuffer 后解开看 row/c 属性），比读代码快；④adjust_test.go 1339 行是行为基准，任何「优化」造成其用例变化都应视为破坏性变更。

# 02. calc.go：公式引擎（单文件 1.9 万行 / 686 节点）

## 角色定位
calc.go 是 excelize 的心脏，也是图谱中最大的单文件节点群（686 个节点，占全库函数/类节点三分之一强）。它承担三件事：公式解析（token → AST）、求值（AST → 值）、以及 400+ 个 Excel 内置函数的 Go 实现。用户侧入口只有一个：`CalcCellValue`（calc.go:878）——对指定单元格求公式值并返回字符串。

## 内部结构
自顶向下四层：①入口层 CalcCellValue：取单元格公式（必要时经 getDefinedName 展开定义名）驱动计算；②解析层：依赖 excelize 函数解析器产出 token 流，`tokenToFormulaArg`（calc.go:1502）把 token 转成统一求值类型；③求值层：递归下降的 calcCellValue 内部函数族（calcL/calcLe/calcG/calcGe/calcPow 等按运算符拆分的小函数）+ 单元格引用解析（parseRef/parseReference）；④函数库层：DAVERAGE、EXPONDIST、IMSUM 等 400+ 个同名 Go 函数，按 formulaFuncs 类型注册分发。数据模型核心是 `formulaArg`（calc.go:297）：字段全景为 SheetName/Number float64/String/List []formulaArg/Matrix [][]formulaArg/Boolean/Error string/Type ArgType，外加两个私有链表 cellRefs/cellRanges（*list.List）记录求值过程涉及的单元格引用与区域——它是数字/字符串/布尔/错误/引用/数组/矩阵的统一联合体，所有函数的输入输出都是它。File 上的 `calcCache`/`formulaArgCache` 两个 sync.Map（excelize.go:31 起）为求值结果提供并发安全的 memoization，重复引用同一公式单元格不重算。

## 外部连接
- 上游：cell.go 的 SetCellFormula 写入公式字符串，GetCellFormula 读出；calcchain.go 维护 xl/calcChain.xml（计算链部件）的惰性读写，公式依赖变化时 deleteCalcChain 清理；
- 横向：date.go 提供日期序列转换（DATE/EOMONTH 族函数依赖）；lib.go 的引用换算工具支撑 parseRef；
- xmlMetaData.go 承载动态数组公式的元数据；
- 测试：calc_test.go 7076 行，80 个函数组的表驱动用例 + 解析器单测。

## 数据流
读公式（含共享公式 base 引用展开）→ tokenize → AST → 递归求值，叶子节点是单元格引用 → 引用解析回 worksheet 数据（可能递归触发其它公式求值）→ formulaArg 逐层归约 → 最终按目标类型序列化为字符串（数值经 strconv 精度处理，布尔/错误映射回 Excel 字面量）。缓存与计算链的配合决定重算范围：依赖链断裂时删除 calcChain 条目防脏读。求值结果同时回填 calcCache，下次同格求值直接命中。

## 设计决策
1. **单文件巨石**而非按函数族拆包：400+ 函数共享 formulaArg/formulaFuncs 上下文，拆分收益低于聚合——代价是 1.9 万行的导航成本，图谱的 686 节点群（L07 层）就是为了消这个代价。
2. **formulaArg 联合体**：Excel 弱类型语义（"1"+1、TRUE+1）要求所有运算先归一到统一类型再提升，这是对 Excel 语义的忠实而非偷懒。
3. **惰性计算链**：calcChain 部件只在需要时读写，避免无关公式的解析开销。
4. 错误即值：Excel 的 #DIV/0!、#VALUE! 在引擎内是 formulaArg 的错误形态而非 Go error 中断——保证一个坏单元格不污染整表计算。
5. **缓存有开关有失效**：calcCache 加速重复求值，公式写入（SetCellFormula）时对应缓存失效，调整公式依赖（adjustHelper 重写引用）同样触发清理——缓存正确性由写路径主动维护而非 TTL。

## 新人提示
①加新函数：在 formulaFuncs 注册表加条目 + 写同名 Go 函数 + calc_test.go 补表驱动用例，三件套缺一不可；②调试求值问题时先确认是「解析错」还是「求值错」——打印 token 流比直接看返回值有效；③共享公式（shared formula）与数组公式（array formula）走特殊路径，改动 parseRef 前先读对应测试；④不要在公式引擎里做 IO，它被设计为纯内存计算，任何外部依赖都会破坏 CalcCellValue 的可预测性；⑤函数实现的输入校验惯例是「先数参数个数再逐个断类型」，断言失败返回 #VALUE! 形态的 formulaArg 而非 panic——照抄同族函数的防御姿势最稳。

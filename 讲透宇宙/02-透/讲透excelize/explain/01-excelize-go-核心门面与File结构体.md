# 01. excelize.go + file.go：核心门面与文件生命周期

## 角色定位
excelize.go 是整个库的公共门面：它不实现具体功能域，而是定义一切 API 的宿主——`File` 结构体（excelize.go:31）与打开选项 `Options`（excelize.go:113）。file.go 则负责文件生命周期四件事：新建、保存、流式输出、关闭。两文件合计约 1000 行，却是理解全库的钥匙：后续 80+ 个功能文件的所有 API 都是 `func (f *File) ...` 方法。

## 内部结构
`File`（excelize.go:31 起）的字段全景值得逐一看过：`Pkg sync.Map` 是部件字节表的并发安全形态（key 为部件路径）；`WorkBook`/`Styles`/`SharedStrings`/`ContentTypes` 等是已解析的高频部件结构体；`sheetMap` 维护表名→部件路径映射；`streams map[string]*StreamWriter` 追踪流式写入器（互斥检查的依据）；`sharedStringItem`/`sharedStringsMap` 支撑共享字符串去重，`sharedStringTemp *os.File` 是其磁盘溢写通道；`calcCache`/`formulaArgCache` 两个 sync.Map 是公式引擎的结果缓存；`tempFiles sync.Map` 管打开模式的临时文件；导出的 `ZipWriter` 字段是 zip 写入器的注入点（可替换为自定义实现），`CharsetReader` 支持非 UTF-8 编码工作簿。`OpenFile`（excelize.go:133）从磁盘装载、`OpenReader`（excelize.go:192）从 io.Reader 装载，都走「解 zip → 按 [Content_Types].xml 建部件索引 → 惰性保留字节」的管线。file.go 侧：`NewFile`（file.go:31）不从磁盘读任何东西，而是克隆 templates.go 中的内置 OOXML 模板常量（各部件 XML 原型 + 命名空间清单，EMU=9525 等包级常量也定义于此）拼出最小合法工作簿；`Save`（file.go:59）/`SaveAs`（file.go:71）写回磁盘，`Write`（file.go:111）流式写 io.Writer，`WriteToBuffer`（file.go:139）返回内存 buffer。

## 外部连接
- 被 templates.go 支撑（新建路径的模板来源）；
- Options 中的密码字段把打开路径接到 crypt.go 的加解密；
- 部件字节流的解析/序列化由各 xml*.go 模式承担；
- 测试基座 excelize_test.go 的 prepareTestBook1 系列（excelize_test.go:1651 起）全部经 NewFile+SetCellValue 构造基准工作簿。

## 数据流
打开：磁盘/Reader → zip 解包 → 部件 map（字节态，未解析）。使用：某 API 触碰某部件 → 对应 reader（如 worksheetReader）惰性解析成结构体 → 修改 → 写回部件 map。保存：部件 map → zip 打包 → 目的地。整个生命周期里「字节态↔结构态」的转换按需发生，是从 Open 到 Save 全程贯彻的惰性哲学。

## 设计决策
1. **字节态存储而非全结构态**：部件以 []byte 留在 map 里，只解析用到的——大工作簿打开快、未触碰部件零损耗。
2. **扁平单包**：85 个生产文件全在包根、无子包——牺牲物理分层换取「文件名即模块」的极简导航，配合文件名语义前缀（xml* 前缀=模式、*_test 后缀=测试）自组织。
3. **模板内置**：NewFile 零 IO，离线可用且不受模板文件缺失影响。
4. Close 显式管理临时资源（打开模式可能落临时文件），遵循 Go 显式清理惯例。
5. **并发安全靠字段级设计而非大锁**：mu 保护整表操作，Pkg/Sheet/Drawings 等高频结构用 sync.Map，公式缓存独立成 calcCache/formulaArgCache——并发读场景（多 goroutine 同时 GetCellValue）是被测试覆盖的一等公民（cell_test.go 有专门用例）。
6. **ZipWriter/CharsetReader 导出为函数字段**：把环境相关能力做成注入点，库本体保持零平台假设。

## 新人提示
①看任何 API 前先看 File 结构体字段（excelize.go:31 起），想清楚它落在哪个部件上；②Write 与 SaveAs 的区别是流式 vs 落盘，Web 服务场景用 Write 直接响应体输出；③Options 是变长参数而非结构体字段注入——每次调用可传不同选项；④改部件索引逻辑必查 [Content_Types].xml 声明是否同步（xmlContentTypes.go），漏声明是"文件能写打不开"的头号成因。

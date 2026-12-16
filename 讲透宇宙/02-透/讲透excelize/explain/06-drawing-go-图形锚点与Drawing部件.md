# 06. drawing.go + xmlDrawing/xmlDecodeDrawing：图形锚点引擎

## 角色定位
drawing.go（1730 行，全内部函数）是图片、图表、形状共用的落位引擎：任何「浮」在工作表上的对象（picture.go 的图片、chart.go 的图表、shape.go 的形状）都要经它算锚点、写 drawing 部件与关系。它回答的空间问题是：**一个图形如何钉在单元格网格上**。

## 内部结构
三种锚点模式（模式定义在 xmlDrawing.go:283-285 的锚点数组）：twoCellAnchor（从格到格，随网格伸缩）、oneCellAnchor（钉单格、固定大小）、absoluteAnchor（绝对位置）。锚点计算核心在 drawing.go:1525 起的组装逻辑：from/to 的 Col/Row + ColOff/RowOff 偏移按 EMU 单位写入（drawing.go:1529-1536），像素到 EMU 的换算常量 `EMU = 9525`（templates.go:173，即 1 像素=9525 EMU）；磅到 EMU 走 ptToEMUs（chart.go:1340：1pt=12700 EMU，超出 0.25-999pt 范围回退默认 25400）。读写两套 schema：xmlDrawing.go（44 类型）服务写路径（构造新 drawing）；xmlDecodeDrawing.go（28 类型）服务读路径——drawingParser（drawing.go:1462）解析既有工作簿的 shape/graphicFrame，字段更宽松以兼容各家生成器。prepareDrawing（drawing.go:25）负责定位/创建目标表的 drawing 部件并分配 ID，addDrawingChart/addSheetDrawingChart 等按对象类型追加，deleteDrawing/deleteDrawingRels 负责删除与关系清理。

## 外部连接
- 上游消费方：picture.go `AddPicture`（picture.go:195）/`AddPictureFromBytes`（picture.go:251）、shape.go `AddShape`（shape.go:288）、chart.go `AddChart`（chart.go:1190）与图表工作表 prepareChartSheetDrawing；
- 部件关系：drawing 与图片媒体文件、图表部件的关系写在 sheet 的 rels 里，由本引擎统一维护；
- adjust.go 的图形锚点调整函数消费同一套锚点结构（插删行列时平移锚点）；
- vml.go 的 VML drawing 是平行体系（批注/表单控件用），不走本引擎——两套 drawing 并存是 OOXML 历史包袱。

## 数据流
AddPicture(sheet, cell, name, opts) → 计算 opts 给定的宽高/缩放 → drawing.go 取/建该表的 drawing 部件 → 选锚点模式（opts.Positioning）→ 换算 EMU 偏移 → 追加 pic 元素与 rel（媒体文件写入 xl/media/）→ 内容类型扩展。读路径：打开含图形的工作簿 → drawingParser 按宽松 schema 解析 → GetPictures/图形提取按 rel 反查媒体字节。

## 设计决策
1. **EMU 作为统一长度单位**：Excel 内部坐标是 EMU（1 英寸=914400 EMU），库内两套换算入口——像素侧 `EMU = 9525` 常量（templates.go:173）直接乘算（drawing.go:1529-1536 的偏移写入），磅侧 ptToEMUs（chart.go:1340）带 0.25-999pt 值域裁剪与 25400 默认回退；所有用户侧单位在入口处一次换算，内部无单位歧义。
2. **读写双 schema**：写路径严格（生成合法 OOXML）、读路径宽松（容忍野生成器）——比一套 schema 两头凑更稳，是解析器设计的教科书选择。
3. drawing 部件惰性解析：不碰图形就不解析，与全库惰性哲学一致。
4. 锚点结构对 adjust.go 开放：图形随插删行列自动搬家，靠的就是锚点存的是格坐标+偏移而非绝对像素。

## 新人提示
①「图片位置不对」九成是锚点模式选错：要随行高变化用 twoCellAnchor 的默认，要固定尺寸用 oneCellAnchor；②新增图形类型需同步三处：xmlDrawing.go 模式、drawing.go 组装函数、[Content_Types].xml 扩展声明；③debug 锚点先 dump drawing XML 看 from/to 的 EMU 值再对照换算函数；④EMF/WMF 等矢量格式走独立解码路径（测试夹具 test/images/ 六种格式全覆盖：bmp/emf/emz/tiff/wmf/wmz），不要假设所有图片都是位图；⑤图表工作表（chartsheet）的 drawing 走 prepareChartSheetDrawing 独立组装，与普通表的锚点流程有分叉，改锚点逻辑要两处同查。

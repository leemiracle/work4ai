# Band 9 表盘生成器（自包含版）

从零构造华为手环 9（194×368 / HWHD07）可安装的 `.hwt` 表盘包，不依赖任何
厂商设计工具、第三方表盘包或逆向产物。

```bash
pip install pillow numpy
python3 build_face.py
```

产物：`output/简约K3_切换适配.hwt`，预览在 `preview/`，中间图在 `build/`。

## 依赖

- Python 3.9+ / Pillow / NumPy
- 一款中文无衬线字体 + 一款粗体数字字体（由 `fonts.py` 在系统字体目录查找，
  不捆绑字体文件）。缺少中文字体时背景图上的中文标签会显示异常。

## 格式说明

完整的载荷格式、protobuf 字段表、数据项编号、资源槽位约定与踩坑记录见
**[FORMAT.md](FORMAT.md)**。

载荷结构、字段编号、数据项编号、资源槽位约定均为对公开 `.hwt` 包进行二进制
观测后归纳的事实性结论，未包含任何厂商工具的源代码、protobuf 定义或规范原文。

`hwt_format.py` 内的 `ABILITY_XML` / `HASH_TAIL` 是格式要求的固定声明常量，
以字面量内嵌，运行时不读取任何外部表盘文件。

## 许可

本项目代码采用 MIT 许可，见 `LICENSE`。生成的表盘图案为示例，可自由替换。

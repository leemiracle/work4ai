# 讲透turbovec——RyanCodrai/turbovec 全链知识库

> RyanCodrai/turbovec：Google TurboQuant 的开源 Rust/Python 实现（数据无关向量量化检索：随机正交旋转+Lloyd-Max 标量量化+SIMD 位平面检索；Rust crate 0.8.1 / Python 包 0.7.1 双轨发版）。
> 本地仓：/usr-data/data2/repos/ai-trending/turbovec @ fcc1eb8e

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 309n/483e/13 层/12 步 tour，validator 0 issues 0 warnings | 仓内 `.understand-anything/knowledge-graph.json`（fingerprints 115 文件基线@fcc1eb8e） |
| ONBOARDING | ✅ 4900 非空白字符，8 节 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（1965-2216 非空白字符/篇，六节结构，行号锚全源码核实） | `explain/01-06` |

## explain 索引

1. `01-lib-索引门面与生命周期状态机`——TurboQuantIndex 门面、OnceLock 派生缓存、惰性锁维状态机、0.8.0 空首加 TQ+ 冻死 bug 史
2. `02-search-SIMD检索内核的三档平台分叉`——LUT 构建+AVX2/AVX-512/NEON/标量四路内核、运行时探测、mask 块级下推
3. `03-encode-编码管线与TQPlus校准`——五步写入管线、TQ+ 分位数对齐（P5/P95、MIN_SAMPLES=1000）、恒等校准语义
4. `04-codebook-数学基座：旋转与LloydMax码本`——ChaCha8+QR+符号修正的确定性旋转、Beta 分布 Lloyd-Max、Shannon 下界因子 2.7
5. `05-pyo3-PyO3绑定层的最小跨语言面`——双 pyclass、#2 后缀消歧、numpy 进出与错误翻译
6. `06-llama_index-适配器：pydantic生态的接入范本`——PrivateAttr 注入、字符串↔u64 双向映射、级联删除、async 免写

## 本轮流水线备注

- 批产物 10/10 落盘（batch-1/8/9 双片），merge 前剔除 5 个 `.understand-anything/config.json` 流水线残留节点（零边引用，干净剔除）；merge 丢弃 25 条 tested_by 均为方向/配对违规（质检预期，非悬空）。
- scanner 对 Rust cfg 门控同名 SIMD 变体不建节点（encode/search/pack 三处，languageNotes 有说明）；imports 仅 lib.rs 8 条 mod 边，其余 57 条为工人手扫补齐。
- 图谱分层：治理发布(8)/workspace 构建(6)/文档(7)/数学基座(4)/门面生命周期(3)/编码打包(2)/SIMD 内核(2)/Rust 测试(14)/PyO3 发行(5)/适配器(4)/Python 测试(7)/基准脚本(25)/基准数据(23)——110/110 file 节点全覆盖零重叠。

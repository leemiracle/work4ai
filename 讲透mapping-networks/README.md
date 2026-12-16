# 讲透mapping-networks（组索引）

[cxg987/mapping-networks](https://github.com/cxg987/mapping-networks)：《Mapping Networks》论文（arXiv:2602.19134，Lord Sen & Shyamapada Mukherjee，NIT Rourkela，2026-02-22）的 PyTorch 实现与复现仓——不直接训练目标网络权重，只训练低维隐向量 $z$，经固定（正交初始化）映射网络展开成目标网络全部参数（权重生成 / 超网络式，面向小模型低成本适配）。2026-11-26 随 Agentic 方法论战役 P11 入线。

> **勘误（2026-11-28，model-ops 线主会话）**：本行原写"Apple … 从任意无向网络学习双曲/球面等度量嵌入的几何映射"，两处皆错——作者机构与主题均与 arXiv abs 页不符（现场核实 `citation_title=Mapping Networks`、`citation_author=Sen, Lord; Mukherjee, Shyamapada`），也与仓 README 首段（"train a compact latent vector z … map it through a fixed network into the target's full weight set"）及 P11 精读卡 A0 不一致。该仓在"模型操作全景"线归入 Mapping 族的超网络（权重生成）支，见 `/usr-data/data2/aiplus/model-ops/research/02-mapping-family.md`。

## 状态表

| 单元 | 仓 | 本地克隆 | DeepWiki | repo-docs | 论文精读 | understand |
|---|---|---|---|---|---|---|
| mapping-networks | cxg987/mapping-networks | ✅ @995f5ae（2026-07-05 HEAD，/usr-data/data2/repos/agent-repos/cxg987/） | ❌ 未收录 | ✅ 2 文件（README 7.4KB，兜底） | ✅ P11 | ⏳ 未做 |

- 本仓为论文复现仓（~10 py 文件），小仓规格；DeepWiki 未收录 → repo-docs 兜底。
- knowledge asset 的主体在论文侧而非 wiki 侧，走 P11 论文精读卡。

## 提炼卡

| 卡 | 内容 | 路径 |
|---|---|---|
| P11 | 论文精读（含 21 处就地更正的验收记录、代码对照） | `/usr-data/data2/aiplus/agentic-books/papers/mapping-networks-2602.19134-DEEPREAD.md` |
| 论文 PDF | 原文 | `/usr-data/data2/aiplus/agentic-books/papers/mapping-networks-2602.19134.pdf` |

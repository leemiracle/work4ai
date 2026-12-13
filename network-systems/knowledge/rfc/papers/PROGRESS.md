# PROGRESS — RFC 文献层（papers2agent 种群工程）

> 冲刺合同（2026-10-11 用户指令）：为 258 篇精选 RFC 各配**引用量最高的论文群**，逐篇解读、扩展、设计实验。

## 范围与验证标准

- **范围**：SELECTION.md 的 258 篇 RFC；每篇产出到 `rfcNNNN-slug.md` 档案（与 L1 analysis 同 slug，存于本目录）。
- **论文检索（种群构建）**：
  - 主通道：Semantic Scholar Graph API（curl，免费匿名）——`DOI:10.17487/RFC{N}` 的 **citations 端点**取引用该 RFC 的论文，本地按 citationCount 降序取 Top（数据落 `data/rfcNNNN.json`，标注 `[V-s2]`）。
  - 兜底：S2 无 DOI 记录的老 RFC → 标题检索（`paper/search`）+ 精选经典论文逐题核验（每篇一次 search 核 citationCount，标注 `[V-s2(title)]`）；我的记忆名单**必须核验后**方可入档（规则：引用先核）。
  - 禁付费/zhipu；arxiv MCP 白名单备用（网络论文大多不在 arXiv，仅补充）。
- **排除**： predatory/无引用支撑条目；纯 RFC-to-RFC 引用（只要 paper）。
- **每档案三段式（用户要求）**：①论文清单+逐篇解读（贡献/与 RFC 关系/要点）②群体综合与扩展（跨论文主张、开放问题）③实验设计（预注册格式：假设/指标/对照/种子/判读/环境标注 CPU/4060/远程——遵守 labs 纪律：远程不可用时仅本地 smoke）。

## 停止规则（papers2agent A 阶段）

- 每 RFC Top 3-5 篇（≥200 总引用的 RFC 必取 ≥3）；新增论文不再引入新视角即停。
- 批量 fetch 脚本 `tools/rfc/fetch_citations.py`：batch DOI 探测 → citations 抓取（limit=500，含 abstract）→ 本地排序存 JSON；2.5s 间隔+429 指数退避；断点续跑（已存 JSON 跳过）。

## 当前进度

| 批次 | RFC | 状态 |
|---|---|---|
| 数据管线 | 全部 258 | S2 匿名池当日饱和→**降级 Crossref 主通道**（脚本留作 S2 恢复后补抓） |
| T1-1 | 793（TCP 论文群 9 篇） | ✅ |
| T1-2 | 9000（QUIC 论文群 5 篇） | ✅ |
| T1-3 | 1072/3168/4960/6824/7323 | ✅ 5 份 |
| T1-4 | 2140/1644/6528/3135/8684/9260/9002 | ✅ 7 份 |
| T1-5 | 5681/8312（CC 正典线+CUBIC） | ✅ 2 份——**T1 域全收官（16 份档案覆盖 T1 全谱系 RFC）** |
| … | 其余 ~244 | 按域接力（T2 应用 31 篇下一批：896/2018/2883/6675/6298/8985/3390/6928/8311/2309/7567/8289/8290/9330/8257/5682/4782/2474/2475/2597/3246/1633/2205 等） |

- **通道裁决（2026-10-11 实测）**：S2 citations 端点与 batch 端点当日全 429（匿名池饱和）；Crossref bibliographic 查询通畅且为记忆规则优先通道——**经典 RFC（S2 无 DOI 记录者）一律 Crossref 逐篇核验**；S2 管线在额度恢复窗口期补抓（脚本已具备 batch-first+断点续跑）。
- **引用量标注规范**：`[V-cr]`=Crossref is-referenced-by-count（系统性低于 Google Scholar，跨论文相对可比）；`[V-s2]`=S2 citationCount（口径更宽）；档案中必须标通道，禁止无通道的裸数字。

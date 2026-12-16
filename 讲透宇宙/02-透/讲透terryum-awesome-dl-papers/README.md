# 讲透 terryum-awesome-dl-papers

> terryum/awesome-deep-learning-papers —— 2012-2016 最常被引深度学习论文 top-100 清单（2017 年停更的冻结经典）：十大主题节 + 六附录节 + 双配套脚本（批量下载/作者统计）+ BibTeX 库。
> 本地仓：/usr-data/data2/repos/learn/awesome-deep-learning-papers（HEAD 1a0a9dfb）
> 前身产物：[03-查/讲透learn/awesome-deep-learning-papers](../../03-查/讲透learn/awesome-deep-learning-papers/)（2026-11-01 微仓快速通道：3 层/6 步版图谱+讲透.md）；本轮为全链升级（8n/11e/6 层/13 步+onboard+explain 6 篇）。

## 状态（2026-11-12 全链完成 ✅）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**8 节点/11 边/6 层/13 步 tour**，validator 0 issues，fingerprints 6 文件@1a0a9dfb；含 AuthorParser/getPaperNames 两个符号级节点，三仓中唯一） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（2049 汉字/6 节，锚 30+ 全源码核实） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（每篇 1516-2114 字符） |
| DeepWiki | — | 未收录（learn 集群仓，非本任务范围） |

## explain 6 篇索引

| # | 篇 | 主角 |
|---|---|---|
| 01 | [README 分区结构与主题目录学](explain/01-README分区结构与主题目录学.md) | 头部叙事/十节实测条目数/隐藏学者地图/加粗=主榜边界 |
| 02 | [收录门槛与贡献治理](explain/02-收录门槛与贡献治理.md) | 年份递增门槛表/三操作规则/章节冻结令/格式纪律 |
| 03 | [fetch_papers.py](explain/03-fetch_papers.py：加粗正则与断点续传.md) | 加粗正则即 top-100 定义/断点续传/错误页陷阱 |
| 04 | [get_authors.py](explain/04-get_authors.py：状态机与调和加权.md) | AuthorParser 手工状态机/1/k 调和加权/两真 bug |
| 05 | [bib 对账守恒式](explain/05-bib对账守恒式：101=98+2+1.md) | 101=98+2+1 守恒式/漏 2 主榜/三处口径差 |
| 06 | [冻结清单的考古价值](explain/06-冻结清单的考古价值与时间切片.md) | Pre-Transformer 时间切片/维护终局链/三仓对照 |

## 实证勘误（7 条钉版）

1. **bib 对账守恒式 101=98+2+1（正则双向核实）**：多收 2 条附录（DeepPose bib:358↔README:363、character-level bib:408↔README:301）+ 1 条 README 全文没有的 girshick2016region（bib:238，Fast R-CNN TPAMI 版）；同时漏收 2 条主榜——Spatial transformer network（README:108）、Neural Architectures for NER（README:149）。修正旧快速通道"多收 3 附录"表述：girshick2016region 并非来自 README 附录，是无中生有；
2. **get_authors.py 两真 bug**：85 行 replace 返回值丢弃（URL 空格未编码）、105 行 CSV 缺换行（全表一行）；
3. **get_authors.py 整体失效**：47 行 DOM 路径是 2017 年 Semantic Scholar 页面硬编码；
4. **目录与节标题不一致**：README.md:50 目录 "Convolutional Network Models" vs 103 行实际 "Convolutional Neural Network Models"（锚点容错仍可跳转）；
5. **Key researchers 十处隐藏**：80-191 行 HTML 注释，渲染页看不到整张学者地图；
6. **License 是 CC0 非 CC BY 系**：README.md:386-389 公共领域放弃；
7. **SqueezeNet 体积口径**：bib:682 写 0.5MB（论文原题）vs README:202 写 1MB（README 侧笔误）；kalchbrenner 条目 bib 英式 modelling（bib:452）vs README:159 美式 modeling。

## 一句话

"README 即数据库"的清单+工具链混合体：加粗排版当 schema、正则当查询语言、文件存在性当断点状态——够用就好的工程哲学与 top-100 经典定本互相成就，时间切片恰好停在 Transformer 前夜。

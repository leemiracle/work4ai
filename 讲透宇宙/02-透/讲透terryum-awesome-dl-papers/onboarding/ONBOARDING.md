# terryum-awesome-dl-papers 图谱导览（ONBOARDING）

## 1. 这个仓库是什么

terryum/awesome-deep-learning-papers 是 2012-2016 年**最常被引用的深度学习论文 top-100 清单**（README.md:7 一句话定位），2017 年由 Terry Um（当时 KAIST 博士生）发起，是 awesome 系清单里"按引用数策展"的代表。README.md:5 的 [Notice] 明示：**2017 年起因每日论文洪流停止维护**——所以它不是活体清单，而是一份冻结的经典阅读路线图，史料与教学价值大于检索价值。

仓库构成：1 份清单本体（README.md 389 行）+ 1 份贡献指南（Contributing.md 45 行）+ 2 个配套脚本（fetch_papers.py 批量下载 / get_authors.py 作者统计）+ 1 份 BibTeX 库（top100papers.bib 101 条）+ 1 篇未完成读后感（ReadingNotes.md）。后三样全部来自社区贡献者（doodhwala 与 grepinsight，README.md:42 致谢）。

图谱规模：8 节点 / 11 边 / 6 层 / 13 步 tour，validator 0 issues，fingerprints 6 文件基线 @1a0a9dfb。8 节点含 2 个符号级节点（AuthorParser 类与 getPaperNames 函数），是三仓中唯一有代码符号节点的。

## 2. 仓库结构与分层

```
awesome-deep-learning-papers/
├── README.md           389 行，top-100 清单本体（L01）
├── Contributing.md      45 行，引用门槛与贡献规则（L02）
├── fetch_papers.py      39 行，批量下载脚本（L04）
├── get_authors.py      108 行，作者统计脚本（L05）
│   ├── class AuthorParser        L12-57，HTML 解析状态机
│   └── function getPaperNames    L60-78，题名抽取
├── top100papers.bib    730 行，BibTeX 引用库 101 条（L06）
└── ReadingNotes.md      22 行，唯一一篇读后感草稿（L03）
```

图谱边的主轴是 `document:README.md` 作为数据源：两个脚本 depends_on 它（解析其格式），bib 与它 related（同源数据的两种形态）；Contributing.md related 它（治理其变更）；get_authors.py 内部 contains/exports 两个符号节点。**README.md 既是人读的清单又是机器解析的数据源**——这个双重身份是全仓架构的关键。

## 3. 核心内容走读

### 3.1 头部叙事（README.md:1-52）

第 5 行的停更声明是全仓最重要的元信息："This list is not being maintained anymore because of the overwhelming amount of deep learning papers published every day since 2017."。9-10 行是策展哲学：宁收 must-reads 不搞大而全。19-36 行 criteria 节把门槛细则指向 Contributing.md。42 行的 (Update) 段落是工具链的入册点：fetch_papers.py、get_authors.py、top100papers.bib 三件套在此被介绍并致谢贡献者。47 行起 Contents 目录列出十个主题节锚点。

### 3.2 十大主题节（README.md:71-212）

top-100 按主题分十节（条目数经过正则实测）：Understanding/Generalization/Transfer（71 行，7 篇）、Optimization/Training Techniques（82，7）、Unsupervised/Generative Models（93，7）、CNN Models（103，12）、Image: Segmentation/Detection（119，8）、Image/Video/Etc（131，11）、**NLP/RNNs（148，18 篇最大节）**、Speech/Other（170，6）、RL/Robotics（180，9）、More Papers from 2016（193，15）。加粗条目合计恰 100——"加粗"就是 top-100 的形式边界。

每节末尾藏一条被 HTML 注释掉的 **Key researchers 名单**（80/91/102/117/129/144/146/168/178/191 行共 10 处）：Hinton/Bengio/LeCun 三巨头散布多节，NLP 节（168 行）有 Cho/Vinyals/Socher/Mikolov/Manning/Bengio 六人，RL 节（191 行）有 Levine/Mnih/Silver。渲染不可见，但 raw 源码里是一张按领域绘制的学者地图。

**选品品味速读**（加粗条目抽样）：主榜以 2014-2016 CV 与 NLP 为主轴——CV 侧从 AlexNet 后继（CNN Models 节 12 篇）到 YOLO（120 行）、R-CNN（124 行 Rich feature hierarchies）检测双雄齐收；NLP 侧 18 篇从 word2vec 系到 seq2seq/注意力前夜；Understanding 节首条就是知识蒸馏开山作（Hinton distilling，1 万+引用级）；More Papers from 2016 节（193 行）则像"编者正在追的新货清单"。值得注意的是**没有 Transformer（2017-06 发布，晚于清单停更）**——这让本清单恰好卡在"注意力机制革命前夜"的时间切片上，作为 Pre-Transformer 时代经典目录反而更纯粹。

### 3.3 附录六节（README.md:213-381）

主榜之外的圈层：New papers（213 行，MobileNets 等 2017 新作）、Old Papers（233，2012 前经典）、HW/SW/Dataset（253）、Book/Survey/Review（264）、Video Lectures/Tutorials（276）、Appendix: More than Top 100（299）。附录条目**不加粗**——这个排版差异是机器可辨的边界，也是 bib 对账混乱的根源（见 3.6）。

### 3.4 贡献治理（Contributing.md）

补充两处容易被忽略的治理细节：其一，门槛表的时间设计（7-13 行）暗含"引用需要时间发酵"的判断——2012 年的论文要 +800（sparkles 档）才算高引，2016 年的 +50 就够，本质是按论文年龄归一化；其二，30-31 行把删除也定义为正经贡献（"Deletion is also an important contribution to maintain a tractable number of papers"）——策展人在数量可控性上的自觉，与 9-10 行"宁精勿滥"的宣言首尾呼应。

引用门槛按年份递增（7-13 行）：2016 年 +20 至 2010 年 +600，带 :sparkles: 标记的高引档翻倍（如 2016 年 +50）；15 行声明这是"灵活指导非硬线"（跨领域引用密度不同）。增删改三操作规则在 20-35 行：条目格式范例（25 行）、直链 PDF 偏好与"只署第一作者"（27 行）、删除也是贡献（30-31 行）、四类常见修改（34-38 行）。**40 行是唯一禁令：不许新增或修改章节**——保住十节骨架不漂移。

### 3.5 工具链双脚本

**fetch_papers.py（39 行）**：平铺无函数封装。17-23 行遇 `###` 就建 papers/ 子目录（19 行正则清洗 Windows 保留字符），27 行加粗正则 `\*\*(.*?)\*\*.*?\[\[pdf\]\]\((.*?)\)` 只抓 top-100（25-26 行注释自证设计意图），31-32 行已存在即跳过（断点续传），38-39 行异常仅打印。**get_authors.py（108 行）**：getPaperNames（60-78 行）与 fetch_papers 同源复制同款正则；AuthorParser（12-57 行）是继承 HTMLParser 的手工状态机——tail_string 维护 article 起点的点号标签路径栈，m_Stop 保证只解析首个搜索结果，47 行路径精确匹配 `article.header.ul.li.span.span.a.span.span` 时收集作者；主流程（80-96 行）逐篇请求 Semantic Scholar（2017 年 DOM 硬编码，现已失效），90-94 行按署名位次给第 k 作者记 1/k 分，103 行调和累计。

### 3.6 bib 对账守恒式（本批甄别核心发现）

top100papers.bib 自称 top-100 实有 **101 条**，与 README 加粗 100 条的差值构成守恒式 **101 = 98 + 2 + 1**：

- **98**：主榜中确实入 bib 的条目；
- **+2 附录误入**：DeepPose（bib:358 ↔ README:363 附录非加粗行）、character-level decoder（bib:408 ↔ README:301 同区）；
- **+1 无中生有**：girshick2016region（bib:238，Fast R-CNN 的 TPAMI 版原题）——**README 全文根本没有这条**（R-CNN 家族只有 120 行 YOLO 与 124 行 Rich feature hierarchies 入榜）；
- **-2 主榜漏收**：Spatial transformer network（README:108）、Neural Architectures for Named Entity Recognition（README:149）。

另有口径差三处：kalchbrenner 条目 bib 用英式 modelling（bib:452）vs README:159 美式 modeling；SqueezeNet 体积 bib 写 0.5 MB（bib:682，论文原题）vs README:202 写 1MB（README 侧笔误）。

## 4. 数据流：README 作为单一数据源

图谱设计说明：8 节点分 6 层是"文件角色"的自然切分（清单/治理/脚本×2/数据/笔记），两个符号节点（AuthorParser 与 getPaperNames）归入 L05 与宿主文件同层——validator 只强制 file 级节点入层，符号级随宿主归层即可保持层语义完整。13 步 tour 的重心分配：README 占 6 步（头部/十节/学者名单/附录/格式许可/数据源身份），双脚本占 4 步（正则/续传/状态机/评分），bib 对账与读后感各 1 步，入口展望 1 步——与三个产物的知识密度成正比。

```
README.md（人读清单 + 机读数据源，加粗=主榜边界）
   ├─人读→ 读者按十节主题选读 → 附录扩展圈层
   ├─机读→ fetch_papers.py（27 行正则）→ papers/<节名>/*.pdf（断点续传）
   ├─机读→ get_authors.py:getPaperNames（73 行同款正则）
   │         → Semantic Scholar 搜索（9-10 行 URL）
   │         → AuthorParser 抽作者（47 行路径匹配）
   │         → 调和加权评分（103 行）→ author.csv
   └─镜像→ top100papers.bib（同源 BibTeX 形态，但对账有 多3漏2）
治理：Contributing.md 门槛表 + 40 行章节冻结令 → PR 审查
```

关键特征：**全仓无构建、无 CI、无测试**，两个脚本都是一次性贡献的"够用就好"工具；README 的条目格式（加粗+[[pdf]] 直链）本身就是非正式 schema，脚本正确性完全寄生于格式稳定。

## 5. 勘误与坑

1. **bib 对账"多 3 漏 2"**（详见 3.6）：101 ≠ 100 的构成是 98 主榜 + 2 附录误入 + 1 无中生有（girshick2016region），漏 Spatial transformer 与 NER Lample 两条主榜——用 bib 做 LaTeX 引用时先核对这 5 处；
2. **get_authors.py 两个真 bug**：85 行 `paper.replace(" ", "%20")` 返回值被丢弃（str 不可变，URL 空格实际没编码，多词题名搜索必然带空格）；105 行 CSV 写入缺 `\n`（author.csv 全表挤成一行，98-105 行注释自称 example usage 也遮不住）；
3. **get_authors.py 整体已失效**：47 行的 DOM 路径是 2017 年 Semantic Scholar 页面结构的硬编码快照，现页面早已改版；如今应用 Semantic Scholar API 重写；
4. **目录与节标题文字不一致**：README.md:50 目录写 "Convolutional Network Models" 而 103 行实际节标题是 "Convolutional Neural Network Models"（目录少写了 Neural）——锚点仍能跳转是因 GitHub 的 slug 容错；
5. **Key researchers 名单渲染不可见**：10 处 `<!--- --->` 注释（80-191 行），只看渲染页会错过整张学者地图；
6. **License 是 CC0 不是 CC BY 系**：README.md:386-389 公共领域放弃，转载零署名义务——与 e2b-awesome-ai-agents 的 CC BY-NC-SA 形成两个 awesome 清单的许可光谱两端；
7. **ReadingNotes.md 是半成品**：13 行"本文贡献"节留空、16 行 Bibtex 标 to appear，勿当作完整读书笔记引用。

## 6. 上手路线（附三仓对照）

本仓与 e2b-awesome-ai-agents、blader_humanizer 同为微型仓，但形态三异：e2b 仓是单文件内容仓（README 即全部）、blader 仓是纯 Markdown skill 包（提示词即产品）、本仓是清单+工具链混合体（README 即数据库）。三仓共同点：治理全靠单人、无 CI 无构建、格式约定即 schema——这正是微型知识仓的生存通则。



1. **5 分钟版**：读 README.md:1-10（停更声明+策展哲学）→ 按 Contents（47 行）跳到感兴趣主题节 → 照 Contributing.md:25 的格式抓 PDF 直链；
2. **30 分钟版**：走图谱 13 步 tour——T02 头部叙事 → T03 十节巡礼 → T04 隐藏学者名单 → T05 附录圈层 → T07 收录门槛 → T08-T11 双脚本精读 → T12 bib 对账 → T13 读后感；
3. **读书人版**：按引用门槛表（Contributing.md:7-13）理解每条的入选理由；NLP/RNNs 节（148 行）18 篇最厚，配 Key researchers（168 行）一起看最有效率；用 fetch_papers.py 一键拉全部 PDF（papers/ 按节分目录）；
4. **写作者版**：引用这些经典论文时直接用 top100papers.bib，但先修 3.6 节列出的 5 处对账差异；bib 的 key 约定（首作者+年份+题名首词）适合直接进 BibTeX 工作流；
5. **考古者版**：本清单是 2017 年初视角的 DL 经典定本——More Papers from 2016 节（193 行）记录了当时最新的 15 篇，与 2020s 的回望（Transformer 时代）对照能看出"当时被认为重要"与"后来被证明重要"的差集；ReadingNotes.md 的半成品状态是清单停更的人注脚。

（完 · 2026-11-12 · 图谱 8n/11e/6 层/13 步 tour @1a0a9dfb）

# 条目四段式模板与 Category 词汇表

## 角色定位
清单的编目学核心：215 个条目用统一四段式模板组织，使"链接堆"升格为"可检索数据库"。模板以首条目 Adala（README.md:73-97）为标准范本。

## 内部结构
四段式解剖（锚全部来自 Adala 条目）：
1. **H2 标题**（README.md:73）：`## [Adala](https://github.com/HumanSignal/Adala)`——标题即链接，标题文字参与字母序排序；
2. **一句话定位**（README.md:74）：折叠块外裸露的一行，如 "Adala: Autonomous Data (Labeling) Agent framework"——读者快速扫描只读这一行；
3. **`<details>` 折叠块**（README.md:76-96）：logo 图（README.md:78）+ 三个 H3 段；
4. **三段编目**：`### Category`（README.md:80，受控词汇逗号分隔）、`### Description`（README.md:84，bullet 卖点）、`### Links`（README.md:92，Documentation/Discord/GitHub）。

"外 H2 内 H3"的级差是全清单一致约定——折叠块内段落绝不升到 H2（唯一例外见 React Agent 破损条目，README.md:2384）。

## 外部连接
Category 段是横向聚合轴：跨条目 grep 同一词汇（如 Multi-agent）可统计类别分布；部分条目的 Links 段带追踪参数——AutoGPT 条目（README.md:348）的官网链接含 `utm_source=awesome-ai-agents`，其 Twitter/GitHub 链接（README.md:382-383）同款，说明维护者在意从清单流出的流量。

## 数据流
提交者按模板填四段（README.md:56 要求 "keep the alphabetical order and in the correct category"）→ 折叠块保证页面高度可控 → Web UI（README.md:50）另按 Category 建索引二次消费同一数据。

## 设计决策
`<details>` 折叠是关键的浏览性决策：默认收起使 215 条目页面仍可快速滚动，展开才见细节；Category 用自由文本而非枚举列表，靠约定而非 schema 约束——代价是词汇漂移（同一概念不同条目写法可能不一致），收益是零维护成本。

## Description 段的微观修辞
Description bullet 有稳定的修辞模板：`**加粗引导词**: 说明`——如 Adala 条目的 "- **Reliable agents**: Built on ground truth data for consistent, trustworthy results."（README.md:85）。加粗词是项目方自宣的卖点关键词（Reliable/Controllable/Specialized/Autonomous learning 等，README.md:85-90 连续六条），贡献者基本沿用项目 README 的自我介绍再压缩。这意味着 Description 段的可信度约等于项目方自述——清单不背书，选择权留给读者（与 README.md:52 "according to our best knowledge" 的免责声明一致）。Links 段顺序也有惯例：Documentation → Discord → GitHub（README.md:93-95），部分条目追加 Author/Twitter。

## 新人提示
想批量抽取条目：解析 `^## \[(.+?)\]\((.+?)\)$` 拿名称与链接，`### Category` 到 `### Description` 之间拿分类；注意约 8 个功能性 H2（README.md:55/61/65/2384/2404/5516/5547/5556）会混入需排除。找某项目时直接 `grep -n '项目名' README.md` 比浏览更快；对比同类项目时，把两者的 Category 行（`### Category` 后一行）并排看，词汇差异往往就是定位差异。

# README.md：清单的宏观组织与双层分区

## 角色定位
README.md 是本仓唯一实质文件（5591 行），一份由 e2b 维护的 AI Agent 精选清单。它同时承担四个角色：项目数据库（215 条目）、分发页面（GitHub 渲染）、导流入口（e2b Web UI）、收录流程载体（TBD 注释+PR 规则）。

## 内部结构
宏观上是"头部功能区 + 两大分区 + 两个尾部专区"：
- **头部（1-70 行）**：TBD 待办注释块（README.md:1-23，`<!--` 与 `-->` 的边界）→ 徽标与 Web UI 导流（README.md:40 `<h5>` 标签的 "See this list in web UI"）→ 双条目目录（README.md:47-48，仅 Open source / Closed-source 两个锚点）→ 收录声明（README.md:52 "definitely not comprehensive"）；
- **开源区（README.md:71 起）**：`# Open-source projects`，首条目 Adala（README.md:73），字母序排列至 2963 行；
- **闭源区（README.md:2964 起）**：`# Closed-source projects and companies`，首条目 Ability AI（README.md:2966）；
- **尾部专区**：e2b 沙箱集成专区（README.md:5516）+ 商务/社区入口（README.md:5547/5556）。

## 外部连接
目录只有两条（README.md:47-48），因为 H1 分区即目录的全部——不按 Category 建目录是刻意设计：分类检索交给 Web UI（README.md:50 明示 "To filter the products by categories and use-cases, see the web version"），GitHub 侧只提供线性字母序浏览。

## 数据流
候选（TBD 注释块）→ PR/表单提交（README.md:55-56）→ CODEOWNERS 审查 → 落地为 `## [Name](url)` 条目 → 同步 Web UI 分发。

## 设计决策
开/闭源分区的价值在于选型视角分离：开源区服务"想自建的人"（Links 指向 GitHub），闭源区服务"想采购的人"（Links 指向官网/定价）。被注释掉的 `## Who's behind this?`（README.md:60-63）说明维护者淡化个人/公司叙事，让清单以"中立精选"面目出现——尽管尾部专区（README.md:5516）已暴露立场。

## 设计决策的另一面
两大分区内部都是**字母序**而非时间序或热度序（README.md:56 的贡献规则明文要求 "keep the alphabetical order"）。这让清单像词典而非排行榜：不暗示优劣、插入成本低（新条目二分定位）、但牺牲了"最新动态"可见性——想看维护活跃度只能 git log，想看热度只能去 Web UI。头部徽标区（27-40 行）用 HTML center 排版而非 Markdown 表格，是 2023 年前后 awesome 清单的流行式样。BabyAGI 家族三代（README.md:477/506/533）在字母序里被 B 段自然聚拢，是字母序偶得的"编年化石层"。

## 新人提示
读 raw 源码时先建三层意识：可见正文 / HTML 注释层（TBD:1-23、嵌套注释 166/379/183）/ 被注释的段落（60-63）。统计条目数用 `grep -c '^## \['`（=215）而非 `grep -c '^## '`（=223，含 8 个功能性 H2）。快速定位分区：`grep -n '^# ' README.md` 只有两行输出（71 与 2964），是整个文件最稳定的两个锚。

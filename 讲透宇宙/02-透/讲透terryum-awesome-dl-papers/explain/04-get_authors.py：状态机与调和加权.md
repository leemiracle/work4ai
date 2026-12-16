# get_authors.py：AuthorParser 状态机与调和加权评分

## 角色定位
get_authors.py（108 行，贡献者 doodhwala）是清单的作者影响力统计器：对 top-100 每篇论文爬取 Semantic Scholar 搜索页抽作者名单，按署名位次调和加权累计个人得分，产出 author.csv。它今天已整体失效（依赖 2017 年页面 DOM），但作为纯标准库 HTML 解析与学术计量的教学样本仍有价值。

## 内部结构
三个组件（锚均为 get_authors.py）：
- **URL 常量（9-10 行）**：`search_engine="https://www.semanticscholar.org/search?q="` + post_fix 排序参数——直接拼 GET 请求；
- **getPaperNames（60-78 行）**：读 README、跟踪 ### 节（66-68 行把 / 替换为 |）、73 行跑与 fetch_papers.py 同款的加粗正则抽题名——同源复制的解析器，两脚本格式依赖完全绑定；
- **AuthorParser（12-57 行）**：继承 html.parser.HTMLParser 的状态机。tail_string 维护自 article 起的标签路径栈（16-24 行入栈：遇 article 起栈、栈非空时逐 tag 点号追加；26-42 行出栈：endtag 反转列表配对弹出再正回来——手工模拟调用栈）；m_Stop 标志（29-31 行）保证只解析首个搜索结果 article；handle_data（44-49 行）在路径精确等于 `article.header.ul.li.span.span.a.span.span`（47 行）时收集作者名；clean()（54-57 行）重置三状态供下一篇复用。

**主流程（80-96 行）与评分（99-105 行）**：逐篇请求搜索页 → feed 给 parser → 90-94 行按署名位次记 (weight+1, paper) 对 → 103 行 `score += 1.0/weight` 调和累计（第一作者每篇 1 分、第二作者 0.5 分、第三作者 0.33 分…）→ 104-105 行打印并写 author.csv。

## 外部连接
输入依赖 README.md（同款正则），网络依赖 Semantic Scholar 2017 年前后的页面结构；产物 author.csv 是全仓唯一的"派生数据"，但版本库未收录（本地生成）。

## 两个真 bug + 一个时代性失效
1. **85 行 replace 返回值丢弃**：`paper.replace(" ", "%20")` ——str 不可变，返回值没人接，URL 空格实际没编码，多词题名（几乎所有论文）的搜索串都带原始空格（requests 会兜底编码所以当年能跑，但代码意图落空）；
2. **105 行 CSV 缺换行**：`fcsv.write(author+','+"%.2f"%score)` 无 `\n`——author.csv 所有行挤成一行，98 行注释自称 "example usage" 也遮不住；
3. **47 行 DOM 路径硬编码**：页面改版即全灭，如今应改用 Semantic Scholar 官方 API（graph endpoint）。

## 设计决策
调和加权（1/k 而非均一计数）是对署名位次的合理折中：既承认第一作者的贡献权重，又不像只计一作那样抹掉合作者；用 HTMLParser 而非 BeautifulSoup 是零第三方依赖的代价选择，换来的是这段教科书级的手工状态机。

## 新人提示
想复用评分思路：103 行公式可直接抄，配现代 API 把 86 行的 requests.get 换成 Graph API 调用即可复活整个统计；读 26-42 行的出栈逻辑建议手推一遍（reverse-配对-reverse 三步）；修 bug 时 85 行应写 `paper = paper.replace(...)`、105 行补 `\n`。

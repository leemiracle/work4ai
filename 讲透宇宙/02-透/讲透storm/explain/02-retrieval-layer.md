# 02 · 检索层：rm.py / encoder.py / retriever.py 三件套

## 角色定位
LM 负责"想"，这层负责"查"。`knowledge_storm/rm.py` 用 11 个 `dspy.Retrieve` 子类把搜索引擎与自建检索统一成 `retrieve(query) -> Information` 单出口；`encoder.py` 补 embedding 能力；`storm_wiki/modules/retriever.py` 名不副实——不做检索，是 Wikipedia 可靠来源过滤器。三者合成管线的"外部知识进口"，CONTRIBUTING 的另一半扩展契约（"新 RM 加 rm.py"）在此。

## 内部结构
rm.py 的 11 个子类按检索源分三族：
- **托管搜索 API**：`rm.py:13` `YouRM`（默认搭档）、`rm.py:77` `BingSearch`、`rm.py:406` `SerperRM`、`rm.py:570` `BraveRM`、`rm.py:858` `TavilySearchRM`、`rm.py:984` `GoogleSearch`、`rm.py:728` `DuckDuckGoSearchRM`；
- **自托管/私有**：`rm.py:644` `SearXNG`（自建元搜索引擎）、`rm.py:1108` `AzureAISearch`；
- **离线自有语料**：`rm.py:179` `VectorRM`（Qdrant+sentence-transformers，配 `utils.py:60` `QdrantVectorStoreManager`）、`rm.py:340` `StanfordOvalArxivRM`。

`retriever.py` 全文 233 行，主体是三个字典常量：`retriever.py:11` `GENERALLY_UNRELIABLE`、`retriever.py:202` `BLACKLISTED`（另有 DEPRECATED），出口在 `retriever.py:225` `is_valid_wikipedia_source(url)`、`:228` 处三者取并集判定——对 URL 域名做集合成员检查，无任何 LLM 参与。

encoder.py 的 `encoder.py:36` `class Encoder` 是 LiteLLM embedding 封装：按模型名选 batch 大小与最大 chunk 数，`encoder.py:112` `encode(texts, max_workers=5)` 用线程池并发，`encoder.py:124` 单条/批量双路径，`encoder.py:97` `get_total_token_usage` 累计用量；Co-STORM 的知识库树与 VectorRM 共用这一个编码出口。

## 外部连接
上游：两条管线的 engine 构造时注入 rm（如 `collaborative_storm/engine.py` 里默认落 `BingSearch(k=runner_argument.retrieve_top_k)`）；下游：检索产物 `Information`（`interface.py:41`）流进 InformationTable / KnowledgeNode。encoder.py 被知识库树（KnowledgeBase 构造参数）与 VectorRM 共用；examples 里 `run_storm_wiki_gpt_with_VectorRM.py` + Kaggle arXiv 预处理脚本演示整条离线链。

## 数据流
一次典型检索：dspy.Module 的 forward 调 `QuestionToQuery` 把自然问题转成 2-N 条搜索式 → 对每条调 rm.retrieve → 各源 API 返回结果统一翻成 `Information(url, description, snippets, title, meta)`（md5 去重）→ 成文阶段按引用标注回溯。VectorRM 路径则是 query embedding 与库内向量相似度召回。黑名单过滤发生在信息入库前，把不可靠域的 snippet 拦在管线外。

## 设计决策
①**11 个类而非一个统一 Searcher**——各源返回结构差异大（You.com 有 snippet 分组、SearXNG 实例字段各异），子类各自翻译最诚实；②**黑名单用硬编码大字典**而非 LLM 判断，可解释、零成本、可 diff，是论文里"引用质量优先"的实验立场，代价是维护滞后于 Wikipedia 政策更新；③**VectorRM 让"自有语料写百科"成为一等公民**，这是社区 fork 最常用的特性（企业知识库场景）。注意 Tavily/Brave 等新源是社区 PR 长尾，质量参差。

## 新人提示
起步最省事的是 `SerperRM`（一个 key 即通）；想要全离线跑参考 `run_storm_wiki_ollama_with_searxng.py`。读 rm.py 挑一个短类（DuckDuckGoSearchRM）与一个长类（VectorRM）对照即可掌握模板：构造收 key/k/参数，retrieve 内调 API、循环翻译成 Information。改黑名单时注意三个字典是并集判定（`retriever.py:228`），加域要看 Wikipedia 当前列表版本。`utils.py:633` `WebPageHelper` 与 `:597` `FileIOHelper` 是 rm.py 之外的抓页/落盘辅助，VectorRM 建库前先过 WebPageHelper 清洗 HTML。

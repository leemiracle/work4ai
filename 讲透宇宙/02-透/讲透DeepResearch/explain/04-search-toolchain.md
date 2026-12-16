# 04 · 搜索工具链横切 —— 三代同构与凭据地图

## 一、角色定位

搜索/访问工具是这个仓所有 agent 的"手"：主线 ReAct（inference/）、WebWeaver 报告管线、WebSailor 评测、WebWatcher 视觉评测，最终都落到同一件事——把 query 变成网页证据。工具链在仓内演化了三代，且高度同构：全部继承 qwen_agent 的 `BaseTool`、用 `@register_tool` 注册、`call()` 以字符串进字符串出。第一代是 WebWeaver/tool/（搜索→选链→访问三工具分离，再出复合工具）；第二代是各子项目 src/ 内的精简拷贝（WebSailor 等）；第三代收敛为根 inference/ 的公开工具链，凭据统一走 `.env`（`run_react_infer.sh:6` 强制从 `../.env` 加载，缺失即退出）。与之并行的还有一条"私有链"——WebWatcher 内嵌 qwen_agent 的 `tools/private/` 八件套，封装阿里内部搜索/读页服务。

## 二、内部结构

顶层 `inference/` 五件：`tool_search.py` 的 `Search`（`tool_search.py:18` 注册名 search）直连 google.serper.dev；`tool_visit.py` 的 `Visit`（`tool_visit.py:39` 注册名 visit）走 r.jina.ai 抓正文再由摘要模型压缩；`tool_scholar.py` 的 `Scholar`（`tool_scholar.py:13` 注册名 google_scholar）打 serper 的 /scholar 端点（`tool_scholar.py:41`），补充 pdfUrl/citedBy 学术字段；另有 tool_python.py（SandboxFusion 沙箱）与 tool_file.py。工具经 `react_agent.py:20-24` 五个星号 import 完成注册，`run_multi_react.py:169` 以 `function_list=["search", "visit", "google_scholar", "PythonInterpreter"]` 装配。WebWeaver/tool/ 多出两个关键件：`tool_select_url.py` 的 `SelectURL`（LLM 从搜索结果里选相关 URL，`tool_select_url.py:34` 硬指向 localhost:6002 摘要服务）与 `tool_search_and_visit.py:24` 的 `SearchAndVisit` 复合工具——内部顺序调用 Search→SelectURL→Visit（`tool_search_and_visit.py:64-91`），一次工具调用完成全链路。私有链八件：`nlp_web_search.py`（WebSearch，`nlp_web_search.py:37`）、`jialong_visit.py`/`readpage.py`/`visit.py` 三套访问实现、`sfilter.py` 句级过滤（`sfilter.py:12` 的 multi_call_sfilter 多线程打分召回）、`cache_utils.py` 文件锁 JSONL 缓存（`cache_utils.py:6` 的 JSONLCache，fcntl 读写锁）。

## 三、外部连接

外部 API 分三层凭据。公开层全部进 `.env`：serper 双消费的 `SERPER_KEY_ID`（`.env.example:51`）、Jina 的 `JINA_API_KEYS`（`.env.example:55`）、摘要模型的 `API_KEY/API_BASE/SUMMARY_MODEL_NAME`（`.env.example:59-61`，由 `tool_visit.py:100-102` 读取）、文件解析的 `DASHSCOPE_API_KEY`（`.env.example:66`）与沙箱 `SANDBOX_FUSION_ENDPOINT`（`.env.example:78`）。中间层是各子项目的局部变量：WebSailor 用 `GOOGLE_SEARCH_KEY`+`SEARCH_API_URL`（`WebSailor/src/tool_search.py:9-10`，后者定义后从未使用）。私有层最危险：`jialong_visit.py:162-167` 直接硬编码 TopApiClient 的 appkey/app_sercet 明文，`:184` 还有硬编码 aignite token——这部分凭据不走任何 env。跨代还有一个隐式约定：6001 端口=主模型、6002=摘要模型，WebWeaver 的 SelectURL 与 WebSailor 的 run.sh 双服务器布局共用此约定。

## 四、数据流

以根 inference 主线为例：模型吐出 `{"query": [...]}` 数组 → `tool_search.py:113` 的 call 逐条调 serper（中文查询按 `tool_search.py:39-40` 的 CJK 判定切 China/us 区位，`tool_search.py:98` 把 organic 结果拼成编号 markdown 列表）→ 模型选定 URL 后 `tool_visit.py:64` 进 Visit：Jina 抓正文（`tool_visit.py:148` 带 Bearer 头）→ 按 goal 由摘要模型输出 rational/evidence/summary 三段 JSON → 拼回对话上下文。批量 URL 有 900 秒墙钟预算（`tool_visit.py:84`，超时页返回占位文本）。WebWeaver 复合工具在此基础上多一步 page_info 去重：已访问过的 URL 直接复用缓存条目（`tool_search_and_visit.py:82-86`），只有新 URL 才进 Visit。私有链则在 visit 内部再叠 sfilter 句级召回，把长文档压缩成证据句集。

## 五、设计决策

批量 query 数组是贯穿三代的核心设计——一次工具调用带多个互补查询，显著降低 agent 轮次（根链 `MAX_LLM_CALL_PER_RUN` 默认 100，WebSailor 收紧到 40，见 `WebSailor/src/react_agent.py:15`，用满即截断防失控）。SearchAndVisit 是同一思路的极致：把"搜→选→读"三回合压成一回合。批判地看：三代工具是复制粘贴式演化而非抽象复用，同名 search/visit 在五处独立实现，行为细节（截断长度 WEBCONTENT_MAXLENGTH 根链 150000 vs WebWeaver 硬编码 24000）各自漂移；私有链两处 import 断链——`jialong_visit.py:10` 依赖的 uniform_eval 与 `:14` 依赖的 private/topsdk 在仓内都不存在，实际不可运行；且 `@register_tool(allow_overwrite=True)` 让 jialong_visit 的 visit 静默覆盖同名工具，排障时容易踩。

## 六、新人提示

跑通主线只需 `.env` 五个键（SERPER_KEY_ID/JINA_API_KEYS/API_KEY/API_BASE/SUMMARY_MODEL_NAME），先 `cp .env.example .env`；serper 与 jina 都是付费限额服务，调试期建议把 `WEBCONTENT_MAXLENGTH` 调小省钱。读代码别把五套 search 当同一份：先确认你在看哪一代。私有链八件套仅供了解阿里内部服务形态，clone 下来直接 import 必失败；其中硬编码凭据是上游疏漏，复用代码前务必先清洗。

# 05 · dataflows —— 双供应商路由、限流降级与指标计算

## 角色定位
`tradingagents/dataflows/` 是框架的数据地基：interface.py 是供应商路由层（代理世界的唯一入口），y_finance.py + yfinance_news.py + stockstats_utils.py 是主力后端，alpha_vantage 六件套是备援后端。设计目标是代理完全不感知背后是谁在供数，且单一供应商限流时自动降级。

## 内部结构
interface.py 的 `TOOLS_CATEGORIES`（:31-61）把 10 个方法分 4 类（core_stock_apis/technical_indicators/fundamental_data/news_data）；`VENDOR_METHODS`（:69-110）给每个方法登记 yfinance 与 alpha_vantage 两套实现（如 get_stock_data → get_YFin_data_online / get_alpha_vantage_stock）；`get_vendor`（:119-132）两级取配置——tool_vendors 方法级优先、data_vendors 类级兜底；`route_to_vendor`（:134-162）先按配置展开主供应商列表，再把其余可用供应商追加成回退链（:143-148），逐个 try，**只捕获 `AlphaVantageRateLimitError` 继续**（:159-160），其他异常直接炸出，链尽抛 RuntimeError。alpha_vantage_common.py：`AlphaVantageRateLimitError`（:38）、`_make_api_request`（:42-83，请求参数固定带 source=trading_agents:53，解析响应 JSON 检查 Information 字段含 "rate limit"/"api key" 即抛降级异常:75-78）、`_filter_csv_by_date_range`（:87-122）。y_finance.py：`get_YFin_data_online`（:8）在线拉 OHLCV、`get_stock_stats_indicators_window`（:49）内嵌 14 个指标参数说明字典并走 data_cache_dir 缓存（y_finance.py:210-230）。stockstats_utils.py 的 `StockstatsUtils.get_stock_stats`（:24）拉 15 年日线缓存后 `stockstats.wrap` 算指标。

## 外部连接
上游：agents/utils/ 四个 @tool 文件（core_stock_tools.py 等）全部薄委托 route_to_vendor；trading_graph.py:66 经 set_config 把用户配置注入 dataflows/config.py 的模块级单例。下游：yfinance/stockstats/Alpha Vantage HTTP API 三方外部服务。

## 数据流
一次工具调用：分析师 LLM 发 tool_calls（如 get_indicators("AAPL","close_50_sma",...)）→ ToolNode 执行 @tool 包装 → route_to_vendor("get_indicators", ...) → get_vendor 查配置（默认 yfinance）→ get_stock_stats_indicators_window → 命中缓存或拉数据 → 字符串报告返回给 LLM。降级路径：Alpha Vantage 返回限流 JSON → AlphaVantageRateLimitError → route_to_vendor continue 到链上下一家。

## 设计决策
- **只有限流触发降级**（:159）：网络错误、数据缺失等一律不降级——避免把"数据真的没有"误判成"换一家就有"，这是容灾语义的精确圈定。
- **CSV 缓存 15 年日线**：指标计算需要长历史窗口，缓存把重复分析的成本摊平；`_clean_dataframe`（stockstats_utils.py）做日期解析+坏行剔除+价格列前向/后向填充。
- **供应商实现按端点薄封装**：alpha_vantage 四子模块（stock/indicator/fundamentals/news）每个函数就是端点名+参数表，维护成本低。

## 新人提示
换供应商不用改代码：config["data_vendors"]["news_data"]="alpha_vantage" 或 config["tool_vendors"]["get_stock_data"]="alpha_vantage"（方法级覆盖类级，interface.py:126-132）；Alpha Vantage 需要 ALPHA_VANTAGE_API_KEY 环境变量（alpha_vantage_common.py:12）；yfinance 新闻模块兼容新旧两种 yfinance 结构（yfinance_news.py 的 _extract_article_data），升级 yfinance 版本先看这里。test.py 是窗口指标的性能验证脚本，非单元测试。

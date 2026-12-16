<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 9 Stock Data and Web Interface · fetched 2026-11-12 -->

# Stock Data and Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)

</details>



This page provides a high-level overview of the stock data acquisition, synchronization, and web interface experience in TradingAgents-CN. The system is architected to deliver real-time quotes, multi-period K-line historical charts, fundamental factors, and aggregated news across A-share, Hong Kong, and US markets.

For comprehensive technical implementation details, see the child pages:
- [Stock Detail View](#9.1)
- [Real-time Quotes and Synchronization](#9.2)
- [Historical and Financial Data Management](#9.3)
- [News and Sentiment Analysis](#9.4)

---

## 9.1 Stock Detail View

The stock detail interface is anchored by the Vue 3 component `frontend/src/views/Stocks/Detail.vue` [frontend/src/views/Stocks/Detail.vue:1-355](). It serves as the primary user-facing command center for individual securities, integrating real-time price tickers, interactive ECharts K-line charts, financial health diagnostics, factor risk warnings, and news sections.

The view automatically infers market types (A-shares, ETFs, HK, or US stocks) from ticker code patterns and queries corresponding backend API routes under `app/routers/stocks.py` [app/routers/stocks.py:1-643](). Users can inspect detailed analysis reports, launch single-stock AI agent workflows, and manage watchlist favorites directly from this interface.

For details, see [Stock Detail View](#9.1).

Sources: `frontend/src/views/Stocks/Detail.vue:1-355](), [app/routers/stocks.py:1-643]()

---

## 9.2 Real-time Quotes and Synchronization

Real-time market tracking is managed by background ingestion services such as `QuotesIngestionService` in `app/services/quotes_ingestion_service.py` [app/services/quotes_ingestion_service.py:1-582](). This service coordinates periodic polling, rotating across providers like Tushare and AKShare to respect strict rate limits and free-tier quotas.

The ingestion layer handles scheduled snapshots, off-hours fallback close-price backfilling, and automated cache refreshing into MongoDB collections (`market_quotes`) [app/services/quotes_ingestion_service.py:191-298](). Synchronization endpoints in `app/routers/stock_sync.py` [app/routers/stock_sync.py:1-267]() empower users to perform manual single-stock or batch updates on demand.

For details, see [Real-time Quotes and Synchronization](#9.2).

Sources: `app/services/quotes_ingestion_service.py:1-582](), [app/routers/stock_sync.py:1-267]()

---

## 9.3 Historical and Financial Data Management

Historical K-line series and fundamental financial statements are organized through dedicated service layers and data source managers. The system bridges multi-period historical queries (daily, weekly, monthly, and intraday minute intervals) with real-time intraday tick merging to ensure charts remain up-to-date during active trading hours [app/routers/stocks.py:421-621]().

Financial data ingestion handles multi-quarter derivations, balance sheets, income statements, and cash flows. Completeness checks and cache adapters (`mongodb_cache_adapter.py`) ensure robust fallbacks when primary data providers experience network disruptions or latency spikes.

For details, see [Historical and Financial Data Management](#9.3).

Sources: `app/routers/stocks.py:421-621](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py]()

---

## 9.4 News and Sentiment Analysis

Market intelligence, company announcements, and financial news are captured via `NewsDataService` (`app/services/news_data_service.py`) [app/services/news_data_service.py:1-590]() and aggregated across providers using `UnifiedNewsAnalyzer` (`tradingagents/tools/unified_news_tool.py`) [tradingagents/tools/unified_news_tool.py:1-582]().

The news subsystem provides relevance filtering, date-range filtering, and sentiment classification (positive, neutral, negative). Scheduled sync tasks populate the `stock_news` collection, allowing downstream AI analyst agents and the frontend news panel to access contextual sentiment markers for investment research.

For details, see [News and Sentiment Analysis](#9.4).

Sources: `app/services/news_data_service.py:1-590](), [tradingagents/tools/unified_news_tool.py:1-582]()

---


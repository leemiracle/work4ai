<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 10 Chinese Market Features · fetched 2026-11-12 -->

# Chinese Market Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)

</details>



## Purpose and Scope

TradingAgents-CN provides robust, specialized integrations designed for Chinese domestic financial markets (A-shares and Hong Kong stocks), alongside general multi-market capabilities. This parent page outlines the architecture for market-specific data adapters, institutional synchronization channels (such as Tushare, AKShare, BaoStock, and miniQMT), multi-currency routing, and localization/compliance safeguards. 

For comprehensive technical details, implementation specifics, and advanced configurations, refer to the following child pages:
- For A-share conventions and provider specifics, see [A-Share Market Support](#10.1)
- For HK/US sync services and fallback mechanics, see [Hong Kong and US Stock Support](#10.2)
- For miniQMT adapter modes and local execution, see [QMT Integration](#10.3)
- For localization, sanitization, and term mapping, see [Localization and Compliance Terminology](#10.4)

---

## 1. Overview of Chinese Market Specialization

The platform handles mainland Chinese A-shares, Hong Kong equities, and cross-border assets by normalizing stock symbols, managing distinct exchange trading hours, and routing requests through a prioritized multi-source manager (`DataSourceManager`) [tradingagents/dataflows/data_source_manager.py:58-104](). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A1["UserQuery: Analyze 600036 China Merchants Bank"]
    A2["UserQuery: Analyze 00700 Tencent Holdings"]
    end

    subgraph "CodeEntitySpace"
    B1["UnifiedStockService<br/>app/services/unified_stock_service.py"]
    B2["DataSourceManager<br/>tradingagents/dataflows/data_source_manager.py"]
    B3["TushareProvider<br/>tradingagents/dataflows/providers/china/tushare.py"]
    B4["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
    B5["BaoStockProvider<br/>tradingagents/dataflows/providers/china/baostock.py"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> B4
    B2 --> B5
```

**Sources:** [tradingagents/dataflows/data_source_manager.py:58-104](), [app/routers/multi_market_stocks.py:1-76]()

---

## 2. A-Share Market Support

A-share processing involves 6-digit code patterns, single-quarter financial derivation, sector/index tooling, and specialized connectors (`TushareProvider`, `AKShareProvider`, and `BaoStockProvider`). The system handles specific unit transformations (e.g., lots to shares, thousands to units) during data ingestion.

For detailed breakdowns of A-share conventions, historical/financial data sync, and rate-limiting strategies, see [A-Share Market Support](#10.1).

**Sources:** [tradingagents/dataflows/providers/china/tushare.py:44-181](), [tradingagents/dataflows/providers/china/baostock.py:17-40]()

---

## 3. Hong Kong and US Stock Support

Cross-border equities (such as Hong Kong stocks carrying `.HK` suffixes and US tickers) utilize dedicated multi-market API routing and fallback providers. The system resolves codes, maintains currency contexts (HKD, USD, CNY), and automatically computes missing reference fields like previous close prices.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    N1["MultiMarketQuery: HK or US Asset"]
    end

    subgraph "CodeEntitySpace"
    M1["multi_market_stocks.py router<br/>app/routers/multi_market_stocks.py"]
    M2["UnifiedStockService<br/>app/services/unified_stock_service.py"]
    M3["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
    end

    N1 --> M1
    M1 --> M2
    M2 --> M3
```

For complete coverage of HK/US synchronization, name resolution, and fallback ordering, see [Hong Kong and US Stock Support](#10.2).

**Sources:** [app/routers/multi_market_stocks.py:1-76](), [tradingagents/dataflows/providers/china/akshare.py:20-40]()

---

## 4. QMT Integration

TradingAgents-CN integrates with miniQMT adapters to provide institutional-grade, low-latency market data and financial feeds directly from local quantitative trading terminals. Users can toggle between standard public APIs (like Tushare) and QMT modes depending on their operational setup.

For setup guides, execution workflows, and testing harnesses, see [QMT Integration](#10.3).

**Sources:** [tradingagents/dataflows/data_source_manager.py:58-185]()

---

## 5. Localization and Compliance Terminology

To comply with regional financial regulations and user interface conventions, the platform incorporates strict text sanitization rules, multi-currency handling (CNY, HKD, USD), and standardized recommendation terminology mapping (e.g., mapping raw LLM outputs to compliant phrasing for reports and internal messages).

For localization rules, sanitization patterns, and term mappings, see [Localization and Compliance Terminology](#10.4).

**Sources:** [app/services/internal_message_service.py:40-76](), [app/services/news_data_service.py:40-76]()

---


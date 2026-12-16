<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 3 Financial Data Sources · fetched 2026-11-12 -->

# Financial Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_api_keys](config_api_keys)
- [finrobot/data_source/__init__.py](finrobot/data_source/__init__.py)
- [finrobot/data_source/finnlp_utils.py](finrobot/data_source/finnlp_utils.py)
- [finrobot/functional/__init__.py](finrobot/functional/__init__.py)
- [finrobot/utils.py](finrobot/utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the financial data source utilities integrated into the FinRobot platform. It covers the available data providers, integration patterns, and how these sources are registered within the system's `DataOps` layer.

For specific details about working with particular market data APIs, see [Market Data APIs](#3.1). For information about SEC filings integration, see [SEC Filings and Reports](#3.2). For social media and alternative data sources, see [Alternative Data Sources](#3.3).

## Data Source Architecture

The FinRobot platform integrates multiple financial data providers through a consistent utility-based architecture. Each data source is encapsulated in a dedicated utility class within the `finrobot.data_source` package.

### Data Source Integration Model

The following diagram illustrates how data utilities bridge the gap between external APIs and the internal Agent Perception system.

```mermaid
graph TD
    subgraph "External_Data_Providers"
        FHP_API["FinnHub API"]
        YF_API["Yahoo Finance"]
        FMP_API["FMP API"]
        SEC_EDGAR["SEC EDGAR"]
        RED_API["Reddit API"]
    end
    
    subgraph "finrobot.data_source_Entities"
        DS1["FinnHubUtils"]
        DS2["YFinanceUtils"]
        DS3["FMPUtils"]
        DS4["SECUtils"]
        DS5["RedditUtils"]
        DS6["FinNLPUtils"]
    end
    
    subgraph "Internal_Consumers"
        Perception["Agent Perception Module"]
        RA["ReportAnalysisUtils"]
        BT["BackTraderUtils"]
    end
    
    FHP_API --> DS1
    YF_API --> DS2
    FMP_API --> DS3
    SEC_EDGAR --> DS4
    RED_API --> DS5
    
    DS1 --> Perception
    DS2 --> Perception
    DS3 --> Perception
    DS4 --> Perception
    DS5 --> Perception
    DS6 --> Perception
    
    DS1 --> RA
    DS2 --> BT
    DS3 --> RA
    DS4 --> RA
```

Sources: [finrobot/data_source/__init__.py:3-14](), [finrobot/functional/__init__.py:1-4]()

## Available Data Sources

FinRobot integrates with the following financial data sources, most of which are exported via the main data source entry point [finrobot/data_source/__init__.py:10]().

| Data Source | Utility Class | API Key Required | Primary Use Cases |
|-------------|--------------|------------------|-------------------|
| **Finnhub** | `FinnHubUtils` | Yes | Market news, basic financials, company profiles. |
| **Yahoo Finance** | `YFinanceUtils` | No | Historical OHLCV price data and stock info. |
| **Financial Modeling Prep** | `FMPUtils` | Yes | Financial statements (10-K/Q data), ratios, and metrics. |
| **SEC** | `SECUtils` | Yes | Regulatory filings, section extraction, and PDF reports. |
| **Reddit** | `RedditUtils` | Yes | Social sentiment analysis (e.g., r/wallstreetbets). |
| **FinNLP** | `FinNLPUtils` | Varies | Streaming news from CNBC, Yicai, and StockTwits. |

Sources: [finrobot/data_source/__init__.py:3-14](), [finrobot/data_source/finnlp_utils.py:60-65]()

## Configuration and Authentication

Most data sources require API keys. FinRobot centralizes these in a configuration structure that is typically loaded into environment variables using `register_keys_from_json`.

### API Keys Mapping
The system expects keys to be defined in a JSON format as seen in [config_api_keys:2-9](). These are mapped to environment variables used by the utility classes.

```json
{
    "FINNHUB_API_KEY": "YOUR_FINNHUB_API_KEY",
    "FMP_API_KEY": "YOUR_FMP_API_KEY",
    "SEC_API_KEY": "YOUR_SEC_API_KEY",
    "REDDIT_CLIENT_ID": "YOUR_REDDIT_CLIENT_ID",
    "REDDIT_CLIENT_SECRET": "YOUR_REDDIT_CLIENT_SECRET"
}
```

The utility function `register_keys_from_json` in [finrobot/utils.py:31-35]() iterates through this JSON and populates `os.environ` for global access by the data modules.

Sources: [config_api_keys:1-9](), [finrobot/utils.py:31-35]()

## Data Processing Patterns

Data sources in FinRobot often return `pandas.DataFrame` objects. The system provides a `save_output` helper to standardize how this data is persisted to disk for the agents to read later.

### Logic Flow: Natural Language to Code Entity

This diagram shows how a user's request for "news" is resolved through the `FinNLPUtils` streaming logic.

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Utils as "FinNLPUtils"
    participant SD as "streaming_download"
    participant Source as "CNBC_Streaming/Yicai_Streaming"
    participant Save as "save_output"

    User->>Utils: cnbc_news_download(keyword, rounds)
    Utils->>SD: calls streaming_download with CNBC_Streaming
    SD->>Source: downloader.download_streaming_search(keyword)
    Source-->>SD: returns raw dataframe
    SD->>Save: save_output(selected, tag, save_path)
    Save-->>User: returns DataFrame [pandas.DataFrame]
```

Sources: [finrobot/data_source/finnlp_utils.py:32-43](), [finrobot/data_source/finnlp_utils.py:66-72](), [finrobot/utils.py:21-25]()

## Extensibility and Conditional Imports

The platform is designed to be modular. For instance, `FinNLPUtils` is only registered in the `__all__` export list if the `finnlp` package is detected in the environment.

```python
if importlib.util.find_spec("finnlp") is not None:
    from .finnlp_utils import FinNLPUtils
    __all__.append("FinNLPUtils")
```

Sources: [finrobot/data_source/__init__.py:12-14]()

## Summary

Financial data sources in FinRobot provide the "Perception" layer for AI agents. By standardizing diverse APIs into a common set of utility classes (`FinnHubUtils`, `YFinanceUtils`, etc.), the platform allows agents to query complex financial datasets using simple Python method calls.

For details on specific implementations:
- See [Market Data APIs](#3.1) for price and statement data.
- See [SEC Filings and Reports](#3.2) for regulatory document processing.
- See [Alternative Data Sources](#3.3) for sentiment and social media streaming.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · page 2 Data Sources · fetched 2026-11-12 -->

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Data Sources component of FinNLP, which serves as the foundation for collecting financial text data from various sources across different markets. The Data Sources module is responsible for acquiring raw financial data that will be processed by subsequent components in the FinNLP pipeline.

For information about data processing and engineering after collection, see [Data Engineering](#1.1).

## Overview

The Data Sources component enables access to a diverse range of financial information sources including news articles, social media posts, company announcements, and market trends from both US and Chinese markets. This multi-market coverage provides a comprehensive view of financial sentiment and information.

```mermaid
flowchart TD
    subgraph "FinNLP_Data_Sources"
        News["News Sources"]
        SocialMedia["Social Media"]
        CompanyAnnouncements["Company Announcements"]
        Trends["Trends"]
        Datasets["Curated Datasets"]
    end
    
    FinNLP_Data_Sources --> DataEngineering["Data Engineering"]
    DataEngineering --> LLMs["Large Language Models"]
    LLMs --> Applications["Financial Applications"]
    
    News --> |"Financial news articles"| DataEngineering
    SocialMedia --> |"Investor sentiment"| DataEngineering
    CompanyAnnouncements --> |"Official filings"| DataEngineering
    Trends --> |"Search interest data"| DataEngineering
    Datasets --> |"Pre-collected data"| DataEngineering
```

Sources: [README.md:5-16]()

## Data Source Types

FinNLP supports four main categories of data sources, plus curated datasets:

1. **News Sources**: Financial and general news from media outlets
2. **Social Media**: Posts and sentiment from retail investors and discussions
3. **Company Announcements**: Official filings and corporate disclosures
4. **Trends**: Search trend data indicating public interest in financial topics
5. **Datasets**: Curated collections of financial text data for research

```mermaid
classDiagram
    FinNLP_Downloader <|-- News_Downloader
    FinNLP_Downloader <|-- Social_Media_Downloader
    FinNLP_Downloader <|-- Company_Announcement_Downloader
    FinNLP_Downloader <|-- Trend_Downloader
    
    class FinNLP_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
        +dataframe
    }
    
    class News_Downloader {
        +download_date_range()
        +download_streaming()
        +gather_content()
    }
    
    class Social_Media_Downloader {
        +download_date_range_stock()
        +download_streaming_stock()
    }
    
    class Company_Announcement_Downloader {
        +download_date_range_stock()
    }
    
    class Trend_Downloader {
        +download_trend()
    }
```

Sources: [README.md:306-307](), system architecture diagrams

## Common Interface Pattern

All data sources in FinNLP follow a consistent interface pattern through the base `FinNLP_Downloader` class. This standardized approach makes it easy to use different data sources with minimal code changes and facilitates the integration of new data sources.

```mermaid
flowchart LR
    subgraph "Data_Collection_Methods"
        InitDownloader["1. Initialize Downloader with config"]
        DownloadData["2. Call download method"]
        AccessDataframe["3. Access data via .dataframe"]
    end
    
    InitDownloader --> DownloadData
    DownloadData --> AccessDataframe
    
    subgraph "Collection_Strategies"
        DateRange["Date Range Methods"]
        Streaming["Streaming Methods"]
    end
    
    DownloadData --> DateRange
    DownloadData --> Streaming
    
    DateRange --> |"download_date_range_stock()"| AccessDataframe
    Streaming --> |"download_streaming_stock()"| AccessDataframe
```

Sources: [README.md:20-304]() - examples showing consistent pattern

## Data Collection Methods

FinNLP implements several methods to collect data across different sources:

1. **Date Range Collection**: Historical data retrieval within a specified time period
2. **Streaming Collection**: Real-time or latest data retrieval
3. **Web Scraping**: Content extraction when APIs are not available
4. **Proxy Management**: Prevents IP blocking and enables access to geo-restricted content

Each data source implements one or both collection methods (date range or streaming) depending on the capabilities of the underlying data provider.

Sources: [README.md:20-304]() - examples showing both methods

## Supported Data Sources

### News Sources

| Platform | Market | Company-Specific | Collection Method | Status |
|----------|--------|------------------|-------------------|--------|
| Yahoo Finance | US | Yes | Date Range | Supported |
| Finnhub | US | Yes | Date Range | Supported |
| Sina Finance | China | No | Date Range | Supported |
| Eastmoney | China | Yes | Streaming | Supported |
| Reuters | US | No | Date Range | Coming Soon |
| CCTV | China | No | Date Range | Supported |

Sources: [README.md:308-321]()

### Social Media Sources

| Platform | Market | Company-Specific | Collection Method | Status |
|----------|--------|------------------|-------------------|--------|
| Stocktwits | US | Yes | Streaming | Supported |
| Reddit (wallstreetbets) | US | No | Streaming | Supported |
| Twitter/X | US | Yes | Date Range | Supported |
| Weibo | China | Yes | Both | Supported |
| Finnhub Sentiment | US | Yes | Date Range | Supported |

Sources: [README.md:322-333](), [test/Data_Sources_Finnhub_Sentiment.ipynb:27-359]()

### Company Announcement Sources

| Platform | Market | Company-Specific | Collection Method | Status |
|----------|--------|------------------|-------------------|--------|
| SEC | US | Yes | Date Range | Supported |
| Juchao | China | Yes | Date Range | Supported |
| Sina | China | Yes | Latest | Supported |

Sources: [README.md:334-340](), [finnlp/data_sources/company_announcement/juchao.py:11-138]()

### Trend Sources

Trend data sources track search interest and public attention:

* Google Trends (US market)
* Baidu Index (China market)

### Datasets

| Dataset | Type | Coverage | Date Range | Status |
|---------|------|----------|------------|--------|
| AShare | News | 3,680 stocks | 2018-07-01 to 2021-11-30 | Available |
| stocknet-dataset | Tweets | 87 stocks | 2014-01-02 to 2015-12-30 | Available |
| CHRNN | Tweets | 38 stocks | 2017-01-03 to 2017-12-28 | Available |

Sources: [README.md:342-347]()

## Implementation Details

### Class Hierarchy and Code Organization

The data sources are implemented as a hierarchy of downloader classes. Each specific data source inherits from a type-specific downloader (News, Social Media, etc.), which in turn inherits from the base `FinNLP_Downloader` class.

```mermaid
flowchart TD
    subgraph "Code Organization"
        direction LR
        
        FinNLP["finnlp package"]
        DataSources["data_sources module"]
        Categories["news, social_media, company_announcement, trends"]
        Implementors["Source-specific downloaders (e.g., SEC_Announcement)"]
        
        FinNLP --> DataSources
        DataSources --> Categories
        Categories --> Implementors
    end
    
    subgraph "Example: Company Announcement Implementation"
        BaseClass["Company_Announcement_Downloader Base Class"]
        Juchao["Juchao_Announcement Class"]
        SEC["SEC_Announcement Class"]
        
        BaseClass --> Juchao
        BaseClass --> SEC
        
        Juchao --> |"download_date_range_stock()"| JuchaoMethods
        
        subgraph "JuchaoMethods"
            GetOrgId["_get_orgid()"]
            GetPages["_get_open_page()"]
            ProcessData["_process_data()"]
            GetPDFs["_get_pdfs()"]
        end
    end
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:11-138]()

### Common Configuration Options

All data source downloaders accept a common set of configuration options:

- `use_proxy`: Specifies the proxy type to use (e.g., "us_free", "china_free")
- `max_retry`: Maximum number of retry attempts for failed requests
- `proxy_pages`: Number of pages to download per proxy
- Plus source-specific options (e.g., API tokens, cookies)

```python
config = {
    "use_proxy": "us_free",   # or "china_free" for Chinese sources
    "max_retry": 5,           # retry failed requests up to 5 times
    "proxy_pages": 3,         # number of pages per proxy
    "token": "YOUR_API_KEY"   # source-specific authentication
}
```

Sources: [README.md:30-36](), [README.md:69-74]()

## Usage Examples

### News Data Example

```python
# US News: Finnhub
from finnlp.data_sources.news.finnhub_date_range import Finnhub_Date_Range

start_date = "2023-01-01"
end_date = "2023-01-03"
config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 5,
    "token": "YOUR_FINNHUB_TOKEN"
}

news_downloader = Finnhub_Date_Range(config)
news_downloader.download_date_range_stock(start_date, end_date)
news_downloader.gather_content()
df = news_downloader.dataframe
```

Sources: [README.md:24-57]()

### Social Media Example

```python
# US Social Media: Stocktwits
from finnlp.data_sources.social_media.stocktwits_streaming import Stocktwits_Streaming

pages = 3
stock = "AAPL"
config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 2,
}

downloader = Stocktwits_Streaming(config)
downloader.download_date_range_stock(stock, pages)
df = downloader.dataframe
```

Sources: [README.md:132-162]()

### Company Announcement Example

```python
# Chinese Company Announcements: Juchao
from finnlp.data_sources.company_announcement.juchao import Juchao_Announcement

start_date = "2020-01-01"
end_date = "2020-06-01"
stock = "000001"
config = {
    "use_proxy": "china_free",
    "max_retry": 5,
    "proxy_pages": 3,
}

downloader = Juchao_Announcement(config)
downloader.download_date_range_stock(
    start_date, end_date, 
    stock=stock, 
    get_content=True, 
    delate_pdf=True
)
df = downloader.dataframe
```

Sources: [README.md:273-302](), [finnlp/data_sources/company_announcement/juchao.py:17-53]()

## Market Coverage

A key strength of FinNLP's data sources is comprehensive coverage across both US and Chinese financial markets, providing a global perspective on financial sentiment and information.

```mermaid
flowchart TD
    subgraph "US_Market_Sources"
        YahooFinance["Yahoo Finance"]
        Finnhub["Finnhub"]
        Reuters["Reuters"]
        Stocktwits["Stocktwits"]
        Reddit["Reddit"]
        SEC["SEC Filings"]
        GoogleTrends["Google Trends"]
    end
    
    subgraph "Chinese_Market_Sources"
        SinaFinance["Sina Finance"]
        Eastmoney["Eastmoney"]
        Weibo["Weibo"]
        Xueqiu["Xueqiu"]
        Juchao["Juchao Announcements"]
        BaiduIndex["Baidu Index"]
    end
    
    US_Market_Sources --> |"download_*()"| USData["US Market Data"]
    Chinese_Market_Sources --> |"download_*()"| CNData["Chinese Market Data"]
    
    USData --> |"DataFrame"| DataEngineering
    CNData --> |"DataFrame"| DataEngineering
    
    DataEngineering --> NLP["Natural Language Processing"]
```

Sources: [README.md:306-347]()

## Summary

The Data Sources component provides the foundation for FinNLP by collecting financial text data from diverse sources across US and Chinese markets. The system is designed with a consistent interface pattern that makes it easy to use different data sources and integrate new ones. The collected data is structured in DataFrames for subsequent processing by the Data Engineering component.

---


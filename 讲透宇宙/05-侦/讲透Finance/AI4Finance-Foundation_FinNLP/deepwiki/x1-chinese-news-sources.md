<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · extra page Chinese News Sources · fetched 2026-11-12 -->

# Chinese News Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/news/tushare_major_news.py](finnlp/data_sources/news/tushare_major_news.py)
- [test/Data_Sources_Tushare_Finance_News.ipynb](test/Data_Sources_Tushare_Finance_News.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive documentation of Chinese financial news data sources integrated into FinNLP. It covers the available APIs, data formats, and usage patterns for retrieving financial news from Chinese sources like Tushare, Akshare, and Eastmoney. For information about general streaming news sources, see [Streaming News Sources](#2.1.1), and for date range-based news sources, see [Date Range News Sources](#2.1.2).

## Overview

Chinese financial news sources provide critical market intelligence for trading strategies focused on Chinese markets. FinNLP integrates several major Chinese financial data providers through a consistent API, allowing users to easily access and analyze news from Chinese financial media.

```mermaid
flowchart TD
    subgraph "Chinese News Sources"
        TS["Tushare News API"]
        AK["Akshare News API"]
        EM["Eastmoney News API"]
        SF["Sina Finance API"]
    end

    subgraph "FinNLP Integration"
        TM["Tushare_Major_News"]
        ED["Eastmoney_Downloader"]
        SF_D["Sina_Finance_Downloader"]
    end

    TS --> TM
    EM --> ED
    SF --> SF_D

    TM & ED & SF_D --> BD["Base News_Downloader"]
    BD --> PA["Processing & Analysis"]
    PA --> AP["Applications"]
```

Sources: [finnlp/data_sources/news/tushare_major_news.py:1-32]()

## Tushare Integration

Tushare is one of China's leading financial data platforms, providing access to a wide range of financial markets data, including news. FinNLP provides a dedicated downloader for Tushare's major financial news.

### Tushare_Major_News Class

The `Tushare_Major_News` class inherits from the base `News_Downloader` class and provides functionality to access and retrieve financial news from the Tushare API.

```mermaid
classDiagram
    class News_Downloader {
        +download_date_range()
        +download_streaming()
        +clean_data()
    }
    
    class Tushare_Major_News {
        -pro: TusharePro API
        +__init__(args)
        +download_news(start_date, end_date, stock)
        +gather_one_day_news(date, stock, delay)
        +clean_data()
        +transfer_standard_date_to_nonstandard(date)
    }
    
    News_Downloader <|-- Tushare_Major_News
```

Sources: [finnlp/data_sources/news/tushare_major_news.py:4-32]()

### Key Features

1. **API Authentication**: Requires a Tushare API token for authentication
2. **Date Range Retrieval**: Downloads news for a specified date range
3. **Rate Limiting Handling**: Includes delay parameters to avoid hitting API rate limits
4. **Standardized Output**: Returns news in a standardized pandas DataFrame format

### Data Structure

News data from Tushare includes:

| Field | Description |
|-------|-------------|
| title | News headline |
| pub_time | Publication timestamp |
| src | Source of the news (e.g., "同花顺", "新浪财经") |

Sources: [test/Data_Sources_Tushare_Finance_News.ipynb:129-649]()

### Usage Example

To use the Tushare news downloader:

```python
# Initialize the downloader with your Tushare token
news_downloader = Tushare_Major_News(args={"token": "your_tushare_token"})

# Specify date range
start_date = "2022-01-01"
end_date = "2022-01-05"

# Download news for the date range
news_downloader.download_news(start_date, end_date)

# Access the downloaded news data
news_data = news_downloader.dataframe
```

Note: Tushare has API rate limits. The free tier allows approximately 4 requests per hour for certain endpoints.

Sources: [test/Data_Sources_Tushare_Finance_News.ipynb:40-101]()

## Other Chinese News Sources

FinNLP supports other major Chinese financial news sources with similar interfaces. All these sources inherit from the base `News_Downloader` class and follow consistent patterns.

### Eastmoney

Eastmoney (东方财富) is one of China's largest financial information providers. Its integration in FinNLP follows the same pattern as Tushare, providing access to news, research reports, and market analysis.

### Akshare

Akshare is an open-source financial data interface package for Python, specializing in Chinese financial data. It provides a wide range of data sources including news, which can be integrated with FinNLP.

### Sina Finance

Sina Finance (新浪财经) is a major financial news portal in China. FinNLP provides a data range downloader for Sina Finance, allowing retrieval of historical news articles.

## Data Flow Architecture

The following diagram illustrates how Chinese news data flows through the FinNLP system:

```mermaid
flowchart LR
    subgraph "Data Sources"
        CN_S["Chinese News Sources"]
    end
    
    subgraph "Data Collection"
        API["API Access"]
        WS["Web Scraping"]
        Proxy["Proxy Management"]
    end
    
    subgraph "Data Processing"
        Clean["Data Cleaning"]
        DF["DataFrame Conversion"]
        NLP["NLP Processing"]
    end
    
    subgraph "Applications"
        SA["Sentiment Analysis"]
        ER["Event Recognition"]
        QT["Quantitative Trading"]
    end
    
    CN_S --> API & WS
    Proxy --> API & WS
    API & WS --> Clean
    Clean --> DF
    DF --> NLP
    NLP --> SA & ER & QT
```

Sources: [finnlp/data_sources/news/tushare_major_news.py:1-32]()

## Integration Challenges

### API Limitations and Rate Limits

Chinese financial data APIs often have strict rate limits, especially for free tier users. For example, Tushare limits access to certain endpoints to 4 requests per hour on the free tier. FinNLP addresses this by:

1. Implementing delays between requests (configurable via the `delay` parameter)
2. Supporting proxy rotation for IP diversification
3. Batch processing to optimize API usage

### Character Encoding

Chinese text requires proper encoding handling. All Chinese news sources in FinNLP properly handle UTF-8 encoding to ensure Chinese characters are correctly processed.

### Data Standardization

Each Chinese news source has its own data format. FinNLP standardizes outputs across sources to create a consistent interface for downstream processing.

## Best Practices

When working with Chinese news sources in FinNLP:

1. **API Tokens**: Always secure your API tokens and never hardcode them in your scripts
2. **Rate Limiting**: Use appropriate delays between requests to avoid hitting API rate limits
3. **Proxy Management**: For high-volume data collection, consider using proxy rotation
4. **Error Handling**: Implement robust error handling to manage API timeouts and failures
5. **Data Storage**: Consider storing retrieved data for later use to minimize API calls

## Conclusion

Chinese news sources in FinNLP provide valuable data for financial analysis of Chinese markets. The standardized interface allows easy integration with the broader FinNLP ecosystem for sentiment analysis, event detection, and quantitative trading strategies.

---


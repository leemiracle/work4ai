<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · extra page Streaming News Sources · fetched 2026-11-12 -->

# Streaming News Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/news/alliancenews_streaming.py](finnlp/data_sources/news/alliancenews_streaming.py)
- [finnlp/data_sources/news/cnbc_streaming.py](finnlp/data_sources/news/cnbc_streaming.py)
- [finnlp/data_sources/news/gurufocus_streaming.py](finnlp/data_sources/news/gurufocus_streaming.py)
- [finnlp/data_sources/news/investorplace_streaming.py](finnlp/data_sources/news/investorplace_streaming.py)
- [finnlp/data_sources/news/pennystocks_streaming.py](finnlp/data_sources/news/pennystocks_streaming.py)
- [finnlp/data_sources/news/reuters_streaming.py](finnlp/data_sources/news/reuters_streaming.py)
- [finnlp/data_sources/news/talkmarkets_streaming.py](finnlp/data_sources/news/talkmarkets_streaming.py)
- [finnlp/data_sources/news/yicai_streaming.py](finnlp/data_sources/news/yicai_streaming.py)

</details>



## Purpose and Scope

This page documents the streaming news data sources available in FinNLP for retrieving real-time financial news. Streaming news sources provide methods to fetch the latest news articles about stocks, companies, or financial topics through search APIs or web scraping. These sources focus on retrieving recent news without specifying date ranges.

For historical news retrieval using specific date ranges, see [Date Range News Sources](#2.1.2).

## Overview

Streaming news sources in FinNLP enable retrieval of the most recent financial news from various platforms through a consistent interface. These classes support keyword-based searching and pagination of results, returning structured data for further analysis.

```mermaid
classDiagram
    class News_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    class Reuters_Streaming {
        +download_streaming_search()
    }
    class CNBC_Streaming {
        +download_streaming_search()
    }
    class InvestorPlace_Streaming {
        +download_streaming_search()
    }
    class GuruFocus_Streaming {
        +download_streaming_search()
    }
    class PennyStocks_Streaming {
        +download_streaming_search()
        -_connect_session()
        -_download_first_page()
    }
    class TalkMarkets_Streaming {
        +download_streaming_search()
        -_obtain_cx()
        -_obtain_cse_token()
    }
    class AllianceNews_Streaming {
        +download_streaming_search()
    }
    class Yicai_Streaming {
        +download_streaming_search()
    }
    
    News_Downloader <|-- Reuters_Streaming
    News_Downloader <|-- CNBC_Streaming
    News_Downloader <|-- InvestorPlace_Streaming
    News_Downloader <|-- GuruFocus_Streaming
    News_Downloader <|-- PennyStocks_Streaming
    News_Downloader <|-- TalkMarkets_Streaming
    News_Downloader <|-- AllianceNews_Streaming
    News_Downloader <|-- Yicai_Streaming
```

*Diagram: Class hierarchy of streaming news sources in FinNLP*

Sources: [finnlp/data_sources/news/reuters_streaming.py:13-15](), [finnlp/data_sources/news/cnbc_streaming.py:14-18](), [finnlp/data_sources/news/investorplace_streaming.py:14-18](), [finnlp/data_sources/news/gurufocus_streaming.py:15-19](), [finnlp/data_sources/news/pennystocks_streaming.py:13-17](), [finnlp/data_sources/news/talkmarkets_streaming.py:14-18](), [finnlp/data_sources/news/alliancenews_streaming.py:16-20](), [finnlp/data_sources/news/yicai_streaming.py:14-18]()

## Data Flow Architecture

Streaming news sources follow a consistent data flow pattern for retrieving and processing financial news data:

```mermaid
flowchart TD
    A["User Query (keyword, rounds, delay)"] --> B["download_streaming_search()"]
    B --> C["HTTP Request to News Source"]
    C --> D["Response (HTML/JSON)"]
    D --> E{"Response\nValid?"}
    E -->|Yes| F["Parse Response"]
    E -->|No| G["Error Handling"]
    F --> H["Extract Data (title, time, content)"]
    H --> I["Store in DataFrame"]
    I --> J["Return Results"]
    
    subgraph "News_Downloader Base Class"
        K["_request_get()"]
        L["_request_post()"]
        M["_get_proxy()"]
    end
    
    C -.-> K
    K -.-> D
```

*Diagram: Data flow in streaming news sources*

Sources: [finnlp/data_sources/news/reuters_streaming.py:19-55](), [finnlp/data_sources/news/cnbc_streaming.py:20-51]()

## Common Interface

All streaming news sources inherit from the `News_Downloader` base class and implement a common interface for consistency across different data sources.

### Key Method: download_streaming_search

This is the primary method for retrieving streaming news:

| Parameter | Type | Description |
|-----------|------|-------------|
| keyword | string | Search term (company name, ticker symbol, topic) |
| rounds | integer | Number of pages/batches to retrieve (pagination) |
| delay | float | Time interval between requests in seconds (to avoid rate limiting) |

The method returns its results in the instance's `dataframe` attribute as a pandas DataFrame.

Sources: [finnlp/data_sources/news/reuters_streaming.py:19-55](), [finnlp/data_sources/news/cnbc_streaming.py:20-51]()

## Available Streaming News Sources

FinNLP provides access to several financial news sources through a unified interface:

### Reuters Streaming

Fetches financial news from Reuters using their search API.

```python
from finnlp.data_sources.news.reuters_streaming import Reuters_Streaming

reuters = Reuters_Streaming()
reuters.download_streaming_search(keyword="AAPL", rounds=3, delay=0.5)
results_df = reuters.dataframe
```

The implementation sends requests to Reuters' article search API and parses JSON responses.

Sources: [finnlp/data_sources/news/reuters_streaming.py:13-55]()

### CNBC Streaming

Retrieves financial news from CNBC's search API.

```python
from finnlp.data_sources.news.cnbc_streaming import CNBC_Streaming

cnbc = CNBC_Streaming()
cnbc.download_streaming_search(keyword="Tesla", rounds=3, delay=0.5)
results_df = cnbc.dataframe
```

The CNBC implementation uses the Queryly API to retrieve news results sorted by date.

Sources: [finnlp/data_sources/news/cnbc_streaming.py:14-51]()

### InvestorPlace Streaming

Fetches financial news from InvestorPlace, a financial news and research website.

```python
from finnlp.data_sources.news.investorplace_streaming import InvestorPlace_Streaming

investorplace = InvestorPlace_Streaming()
investorplace.download_streaming_search(keyword="Microsoft", rounds=3, delay=0.5)
results_df = investorplace.dataframe
```

This implementation uses HTML parsing to extract article information from search results.

Sources: [finnlp/data_sources/news/investorplace_streaming.py:14-79]()

### GuruFocus Streaming

Retrieves news from GuruFocus, which provides articles about value investing and stock analysis.

```python
from finnlp.data_sources.news.gurufocus_streaming import GuruFocus_Streaming

gurufocus = GuruFocus_Streaming()
gurufocus.download_streaming_search(keyword="AAPL", rounds=1)
results_df = gurufocus.dataframe
```

Currently limited to retrieving the first page of results for a specific stock ticker.

Sources: [finnlp/data_sources/news/gurufocus_streaming.py:15-54]()

### PennyStocks Streaming

Retrieves news from PennyStocks.com, focused on small-cap and penny stocks.

```python
from finnlp.data_sources.news.pennystocks_streaming import PennyStocks_Streaming

pennystocks = PennyStocks_Streaming()
pennystocks.download_streaming_search(keyword="biotech", rounds=1, delay=2)
results_df = pennystocks.dataframe
```

This implementation requires establishing a session before retrieving data and is currently limited to the first page of results.

Sources: [finnlp/data_sources/news/pennystocks_streaming.py:13-80]()

### TalkMarkets Streaming

Retrieves financial news from TalkMarkets using Google Custom Search.

```python
from finnlp.data_sources.news.talkmarkets_streaming import TalkMarkets_Streaming

talkmarkets = TalkMarkets_Streaming()
talkmarkets.download_streaming_search(keyword="Apple", rounds=3, delay=0.5)
results_df = talkmarkets.dataframe
```

This implementation has a more complex flow, obtaining a custom search engine ID and token before retrieving results.

Sources: [finnlp/data_sources/news/talkmarkets_streaming.py:14-94]()

### AllianceNews Streaming

Retrieves news from Alliance News via Interactive Investor.

```python
from finnlp.data_sources.news.alliancenews_streaming import AllianceNews_Streaming

alliancenews = AllianceNews_Streaming()
alliancenews.download_streaming_search(keyword="London markets", rounds=3, delay=0.5)
results_df = alliancenews.dataframe
```

This implementation uses pagination through a "nextId" token in the API response.

Sources: [finnlp/data_sources/news/alliancenews_streaming.py:16-59]()

### Yicai Streaming (Chinese Market)

Retrieves financial news from Yicai, a major Chinese financial news platform.

```python
from finnlp.data_sources.news.yicai_streaming import Yicai_Streaming

yicai = Yicai_Streaming()
yicai.download_streaming_search(keyword="茅台", rounds=3, delay=0.5)  # Searching for "Moutai"
results_df = yicai.dataframe
```

This is one of the Chinese market sources available in FinNLP.

Sources: [finnlp/data_sources/news/yicai_streaming.py:14-47]()

## Implementation Patterns

The streaming news sources follow several common implementation patterns:

```mermaid
flowchart TD
    A["Initialization"] --> B["Create empty DataFrame"]
    B --> C["Implement download_streaming_search()"]
    C --> D["Build API URL and parameters"]
    D --> E["Send HTTP request"]
    E --> F["Parse response (JSON/HTML)"]
    F --> G["Extract relevant fields"]
    G --> H["Store in DataFrame"]
    H --> I["Handle pagination"]
    I --> J["Implement rate limiting"]
    
    subgraph "Authentication Patterns"
        K["Session-based (PennyStocks)"]
        L["API Key-based (CNBC)"]
        M["Token-based (TalkMarkets)"]
    end
    
    D --- K
    D --- L
    D --- M
```

*Diagram: Common implementation patterns across streaming news sources*

Sources: [finnlp/data_sources/news/reuters_streaming.py](), [finnlp/data_sources/news/pennystocks_streaming.py](), [finnlp/data_sources/news/cnbc_streaming.py](), [finnlp/data_sources/news/talkmarkets_streaming.py]()

## Common Properties and Limitations

### Properties

- All implementations return structured data in a pandas DataFrame
- Most support pagination through the `rounds` parameter
- All implement rate limiting through the `delay` parameter
- Most allow keyword-based searching for relevant news

### Current Limitations

- Most implementations do not yet retrieve full article content (marked as TODO in most files)
- Some sources are limited to specific markets (e.g., Yicai for Chinese markets)
- Some implementations have pagination limitations (e.g., GuruFocus and PennyStocks currently only support first page)
- Error handling is basic, primarily checking HTTP status codes

## Integration with Other FinNLP Components

Streaming news data retrieved through these classes can be used with other FinNLP components:

- The structured data can be fed into language models for sentiment analysis
- The text can be tokenized and processed using FinNLP's data engineering utilities
- The data can be used with FinNLP's applications like Quantitative Trading

For more information on language models and their applications, see [Language Models](#4) and [Applications](#5).

---


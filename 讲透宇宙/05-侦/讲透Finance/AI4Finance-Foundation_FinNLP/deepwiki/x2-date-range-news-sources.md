<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · extra page Date Range News Sources · fetched 2026-11-12 -->

# Date Range News Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/datasets/__init__.py](finnlp/data_sources/datasets/__init__.py)
- [finnlp/data_sources/datasets/load_dataset.py](finnlp/data_sources/datasets/load_dataset.py)
- [finnlp/data_sources/news/finnhub_date_range.py](finnlp/data_sources/news/finnhub_date_range.py)
- [finnlp/data_sources/news/yahoo_streaming.py](finnlp/data_sources/news/yahoo_streaming.py)
- [finnlp/data_sources/social_media/reddit_streaming.py](finnlp/data_sources/social_media/reddit_streaming.py)
- [finnlp/data_sources/social_media/stocktwits_streaming.py](finnlp/data_sources/social_media/stocktwits_streaming.py)
- [finnlp/data_sources/social_media/weibo_streaming.py](finnlp/data_sources/social_media/weibo_streaming.py)

</details>



## Purpose and Scope

This page documents the date range news data sources in FinNLP, which allow users to collect historical financial news data for specified date ranges. Unlike streaming news sources that provide real-time updates (see [Streaming News Sources](#2.1.1)), date range sources enable retrieval of historical news articles published during a specific time period for a particular stock or company.

## Overview

Date Range News Sources in FinNLP provide a systematic way to retrieve financial news from specific periods in the past. These classes implement capabilities to download news articles between specified start and end dates, and extract the full content from various financial news providers.

```mermaid
flowchart TD
    A["User Request"] --> B["Date Range<br>News Downloader"]
    B --> C["Finnhub API"]
    C --> D["Raw News Data"]
    D --> E["Content Extraction"]
    E --> F["Structured<br>DataFrame"]
    
    subgraph "Implementation Classes"
        B1["Yahoo_Date_Range"]
        B2["Finnhub_Date_Range"]
        B3["Sina_Finance_Date_Range"]
    end
    
    B --- Implementation Classes
```

Sources: [finnlp/data_sources/news/yahoo_streaming.py:14-223](), [finnlp/data_sources/news/finnhub_date_range.py:14-223]()

## Available Date Range News Sources

FinNLP currently supports the following date range news sources:

| Class Name | Primary Data Source | Markets Covered |
|------------|---------------------|-----------------|
| `Yahoo_Date_Range` | Finnhub API (Yahoo content) | US Markets |
| `Finnhub_Date_Range` | Finnhub API | US Markets |
| `Sina_Finance_Date_Range` | Sina Finance | Chinese Markets |

Sources: [finnlp/data_sources/news/yahoo_streaming.py:14-19](), [finnlp/data_sources/news/finnhub_date_range.py:14-19]()

## Class Hierarchy and Architecture

Date Range News Sources inherit from the base `News_Downloader` class and implement specific methods for retrieving historical news data.

```mermaid
classDiagram
    News_Downloader <|-- Yahoo_Date_Range
    News_Downloader <|-- Finnhub_Date_Range
    News_Downloader <|-- Sina_Finance_Date_Range
    
    class News_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class Yahoo_Date_Range {
        +download_date_range_stock()
        +_gather_one_part()
        +gather_content()
        +_gather_content_apply()
        -dataframe
        -finnhub_client
    }
    
    class Finnhub_Date_Range {
        +download_date_range_stock()
        +_gather_one_part()
        +gather_content()
        +_gather_content_apply()
        -dataframe
        -finnhub_client
    }
    
    class Sina_Finance_Date_Range {
        +download_date_range_stock()
        +gather_content()
        -dataframe
    }
```

Sources: [finnlp/data_sources/news/yahoo_streaming.py:14-223](), [finnlp/data_sources/news/finnhub_date_range.py:14-223]()

## Implementation Details

### Initialization

Date Range News Sources require a Finnhub API token for authentication:

```python
downloader = Yahoo_Date_Range(args={"token": "your_finnhub_token"})
```

The token is used to initialize a Finnhub client that handles API requests.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:15-18](), [finnlp/data_sources/news/finnhub_date_range.py:15-18]()

### Date Range Download Process

The `download_date_range_stock` method retrieves news articles for a specific stock over a date range:

```mermaid
flowchart TD
    A["download_date_range_stock()"] --> B["Create date range list"]
    B --> C["Split into smaller chunks<br>(4 days each)"]
    C --> D["Process each chunk"]
    D --> E["_gather_one_part()"]
    E --> F["Finnhub API Call"]
    F --> G["Append to dataframe"]
    G --> H["Process timestamps"]
    H --> I["Final DataFrame"]
```

The implementation breaks the date range into smaller chunks (4 days each) to handle API limitations and improve reliability. For each chunk, it calls the `_gather_one_part` method to retrieve data from the Finnhub API.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:20-44](), [finnlp/data_sources/news/finnhub_date_range.py:20-44]()

### Content Extraction

After downloading the news metadata, the `gather_content` method can be called to extract the full content of each news article:

```mermaid
flowchart LR
    A["gather_content()"] --> B["Loop through DataFrame"]
    B --> C["_gather_content_apply()"]
    C --> D["Extract Content<br>Based on Source"]
    
    subgraph "Content Sources Handled"
        E1["Yahoo Finance"]
        E2["Reuters"]
        E3["SeekingAlpha"]
        E4["PennyStocks"]
        E5["MarketWatch"]
        E6["CNBC"]
        E7["GuruFocus"]
        E8["InvestorPlace"]
        E9["TipRanks"]
        E10["Other Sources"]
    end
    
    D --- "Content Sources Handled"
```

The content extraction process uses web scraping techniques to extract the full article text from various news sources. The implementation handles different website structures for each source.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:51-221](), [finnlp/data_sources/news/finnhub_date_range.py:51-221]()

## Supported News Sources

The content extraction functionality supports a wide range of financial news sources, including:

1. Yahoo Finance
2. Reuters
3. SeekingAlpha
4. PennyStocks
5. MarketWatch
6. Seeking Alpha
7. Alliance News
8. Thefly.com
9. CNBC
10. GuruFocus
11. InvestorPlace
12. TipRanks

For each source, specific XPath expressions are used to locate and extract the article content from the HTML structure.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:67-218](), [finnlp/data_sources/news/finnhub_date_range.py:67-218]()

## Usage Example

Here's a typical workflow for using date range news sources:

```python
# Initialize the downloader with your Finnhub token
downloader = Yahoo_Date_Range(args={"token": "your_finnhub_token"})

# Download news for a specific stock and date range
downloader.download_date_range_stock(
    start_date="2023-01-01",
    end_date="2023-01-31",
    stock="AAPL"
)

# Optionally gather the full content of each article
downloader.gather_content()

# Access the resulting DataFrame
news_data = downloader.dataframe
```

The resulting DataFrame contains the following columns:
- `category`: News category
- `datetime`: Publication timestamp (converted to pandas datetime)
- `headline`: News headline/title
- `id`: Unique identifier
- `image`: URL to related image
- `related`: Related entities
- `source`: News source (e.g., "Yahoo", "Reuters")
- `summary`: Brief summary of the news
- `url`: URL to the original article
- `content`: Full article content (if `gather_content()` was called)

Sources: [finnlp/data_sources/news/yahoo_streaming.py:14-50](), [finnlp/data_sources/news/finnhub_date_range.py:14-50]()

## Data Flow and Processing

```mermaid
flowchart TD
    A["User Input"] --> B["Date Range<br>Parameters"]
    B --> C["download_date_range_stock()"]
    C --> D["Split Date Range<br>into Chunks"]
    D --> E["API Request<br>for Each Chunk"]
    E --> F["Raw News Data"]
    F --> G["DataFrame<br>Construction"]
    G --> H["gather_content()"]
    H --> I["Web Scraping<br>for Full Content"]
    I --> J["Final Enriched<br>DataFrame"]
    
    subgraph "API Integration"
        E
        F
    end
    
    subgraph "Content Extraction"
        H
        I
    end
```

Sources: [finnlp/data_sources/news/yahoo_streaming.py:20-221](), [finnlp/data_sources/news/finnhub_date_range.py:20-221]()

## Important Implementation Details

1. **Date Chunking**: The implementation splits the requested date range into smaller chunks (4 days each) to handle API limitations and improve reliability.

2. **Rate Limiting**: A delay of 1 second is applied between API requests to avoid rate limiting.

3. **Error Handling**: Content extraction includes error handling to manage cases where the website structure is not as expected or the connection fails.

4. **Source-Specific Logic**: The content extraction logic is tailored to each news source's HTML structure using specific XPath expressions.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:46-49](), [finnlp/data_sources/news/finnhub_date_range.py:46-49]()

## Relationship to Other Components

Date Range News Sources are part of the broader FinNLP data source ecosystem:

```mermaid
flowchart TD
    A["FinNLP_Downloader"] --> B["News_Downloader"]
    B --> C1["Streaming News Sources"]
    B --> C2["Date Range News Sources"]
    
    subgraph "Streaming Sources"
        D1["CNBC_Streaming"]
        D2["Reuters_Streaming"]
        D3["MarketWatch_Streaming"]
        D4["Eastmoney_Streaming"]
    end
    
    subgraph "Date Range Sources"
        E1["Yahoo_Date_Range"]
        E2["Finnhub_Date_Range"]
        E3["Sina_Finance_Date_Range"]
    end
    
    C1 --- "Streaming Sources"
    C2 --- "Date Range Sources"
```

Sources: [finnlp/data_sources/news/yahoo_streaming.py:4](), [finnlp/data_sources/news/finnhub_date_range.py:4]()

## Limitations and Considerations

1. **API Token Required**: Most date range news sources require a Finnhub API token, which may have usage limits.

2. **Content Extraction Reliability**: Web scraping for content extraction is dependent on the structure of the source websites, which may change over time.

3. **Rate Limits**: Excessive requests may trigger rate limiting from the Finnhub API or from news websites during content extraction.

4. **Historical Data Availability**: The availability of historical news data may vary by source and stock.

Sources: [finnlp/data_sources/news/yahoo_streaming.py:17-18](), [finnlp/data_sources/news/finnhub_date_range.py:17-18]()

---


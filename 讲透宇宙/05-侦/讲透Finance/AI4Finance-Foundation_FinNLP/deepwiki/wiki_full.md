# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)

</details>



FinNLP is a framework for applying Large Language Models (LLMs) to financial data from internet-scale sources. It provides a comprehensive pipeline from data collection through processing to application development, enabling researchers and practitioners to leverage natural language processing for financial analysis and decision-making. The framework supports both US and Chinese markets, offering access to a diverse range of financial data sources.

For installation instructions, see [Installation](#1.2).

## System Architecture

FinNLP follows a modular architecture designed to facilitate the flow of data from various sources to end applications.

### High-Level System Architecture

```mermaid
flowchart TD
    A["Data Sources"] --> B["Data Engineering"]
    B --> C["Large Language Models"]
    C --> D["Applications"]
    
    subgraph "Data_Sources"
        DS1["News"]
        DS2["Social Media"]
        DS3["Company Announcements"]
        DS4["Trends"]
        DS5["Datasets"]
    end
    
    subgraph "Data_Engineering"
        DE1["Cleaning"]
        DE2["Tokenization"]
        DE3["Prompt Engineering"]
    end
    
    subgraph "LLMs"
        LLM1["Fine-tuned Models"]
        LLM2["Pre-trained Models"]
        LLM3["LLM APIs"]
    end
    
    subgraph "Applications"
        APP1["Robo Advisor"]
        APP2["Quantitative Trading"]
        APP3["Low-code Development"]
    end
    
    A --- "Data_Sources"
    B --- "Data_Engineering"
    C --- "LLMs"
    D --- "Applications"
```

Sources: [README.md:13-16]()

The architecture consists of four primary components:

1. **Data Sources**: Collection of financial data from various sources including news, social media, company announcements, and trends.
2. **Data Engineering**: Processing of the collected data through cleaning, tokenization, and prompt engineering.
3. **Large Language Models**: Utilization of language models through fine-tuning, pre-trained models, or API access.
4. **Applications**: Development of financial applications like robo advisors, quantitative trading systems, and low-code development tools.

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Data_Collection"
        News["News_Downloader"]
        Social["Social_Media_Downloader"]
        Company["Company_Announcement_Downloader"]
        Trends["Trend_Downloader"]
    end
    
    subgraph "Processing"
        Cleaning["Data Cleaning"]
        Tokenization["Tokenization"]
        Prompt["Prompt Engineering"]
    end
    
    subgraph "Models"
        PreTrained["Pre-trained Models"]
        FineTuned["Fine-tuned Models (LoRA, RLSP)"]
        APIs["LLM APIs (ChatGPT, GPT-4, etc.)"]
    end
    
    subgraph "Applications"
        Robo["Robo Advisor"]
        Trading["Quantitative Trading"]
        LowCode["Low-code Development"]
    end
    
    News --> Cleaning
    Social --> Cleaning
    Company --> Cleaning
    Trends --> Cleaning
    
    Cleaning --> Tokenization
    Tokenization --> Prompt
    
    Prompt --> PreTrained
    Prompt --> FineTuned
    Prompt --> APIs
    
    PreTrained --> Robo
    PreTrained --> Trading
    PreTrained --> LowCode
    
    FineTuned --> Robo
    FineTuned --> Trading
    FineTuned --> LowCode
    
    APIs --> Robo
    APIs --> Trading
    APIs --> LowCode
```

Sources: [README.md:18-362]()

The data flow in FinNLP follows a sequential pattern:

1. Data is collected from various sources using specialized downloader classes
2. The collected data undergoes processing to make it suitable for language models
3. The processed data is used with different types of language models
4. The outputs from the language models power various financial applications

## Data Sources

FinNLP provides comprehensive access to financial data from various sources, covering both US and Chinese markets.

### Data Source Class Hierarchy

```mermaid
classDiagram
    FinNLP_Downloader <|-- News_Downloader
    FinNLP_Downloader <|-- Social_Media_Downloader
    FinNLP_Downloader <|-- Company_Announcement_Downloader
    FinNLP_Downloader <|-- Trend_Downloader
    
    News_Downloader <|-- Finnhub_Date_Range
    News_Downloader <|-- Yahoo_Date_Range
    News_Downloader <|-- Reuters_Streaming
    News_Downloader <|-- Sina_Finance_Date_Range
    News_Downloader <|-- Eastmoney_Streaming
    
    Social_Media_Downloader <|-- Stocktwits_Streaming
    Social_Media_Downloader <|-- Reddit_Streaming
    Social_Media_Downloader <|-- Weibo_Date_Range
    Social_Media_Downloader <|-- Weibo_Streaming
    Social_Media_Downloader <|-- Finnhub_Sentiment
    
    Company_Announcement_Downloader <|-- SEC_Announcement
    Company_Announcement_Downloader <|-- Juchao_Announcement
    
    Trend_Downloader <|-- Google_Trends
    Trend_Downloader <|-- Baidu_Index
    
    class FinNLP_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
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
    
    class SEC_Announcement {
        +download_date_range_stock()
        +_get_entity_name()
        +_gather_one_page()
    }
    
    class Juchao_Announcement {
        +download_date_range_stock()
        +_get_orgid()
        +_get_pdfs()
    }
```

Sources: [README.md:305-339](), [finnlp/data_sources/company_announcement/juchao.py:1-138]()

The data sources in FinNLP are organized in a hierarchical structure:

1. `FinNLP_Downloader`: Base class providing common functionality like HTTP requests and proxy management.
2. Specialized downloaders for different types of financial data:
   - `News_Downloader`: For accessing financial news sources
   - `Social_Media_Downloader`: For retrieving data from social media platforms
   - `Company_Announcement_Downloader`: For collecting company filings and announcements
   - `Trend_Downloader`: For gathering trend data

### News Sources

| Platform | Data Type | Related Market | Specific Company | Range Type | Source Type | Limitations |
|----------|-----------|----------------|------------------|------------|-------------|-------------|
| Yahoo | Financial News | US Stocks | Yes | Date Range | Official | None |
| Reuters | Financial News | US Stocks | No | Date Range | Official | None |
| Sina | Financial News | CN Stocks | No | Date Range | Official | None |
| Eastmoney | Financial News | CN Stocks | Yes | Date Range | Official | None |
| US Mainstream Media | Financial News | US Stocks | Yes | Date Range | Third Party | Account (Free) |
| CN Mainstream Media | Financial News | CN Stocks | No | Date Range | Third Party | Subscription (¥500/year) |

Sources: [README.md:306-321]()

Example usage for retrieving news from Finnhub:

```python
from finnlp.data_sources.news.finnhub_date_range import Finnhub_Date_Range

config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 5,
    "token": "YOUR_FINNHUB_TOKEN"
}

news_downloader = Finnhub_Date_Range(config)
news_downloader.download_date_range_stock("2023-01-01", "2023-01-03")
news_downloader.gather_content()
df = news_downloader.dataframe
```

Sources: [README.md:24-56]()

### Social Media Sources

| Platform | Data Type | Related Market | Specific Company | Range Type | Source Type | Limitations |
|----------|-----------|----------------|------------------|------------|-------------|-------------|
| Twitter | Tweets | US Stocks | Yes | Date Range | Official | None |
| StockTwits | Tweets | US Stocks | Yes | Latest | Official | None |
| Reddit (wallstreetbets) | Threads | US Stocks | No | Latest | Official | None |
| Weibo | Tweets | CN Stocks | Yes | Date Range | Official | Cookies |
| Weibo | Tweets | CN Stocks | Yes | Latest | Official | None |
| Finnhub | Sentiment | US Stocks | Yes | Date Range | Third Party | API Token |

Sources: [README.md:322-333](), [test/Data_Sources_Finnhub_Sentiment.ipynb:1-390]()

Example usage for retrieving social media data from StockTwits:

```python
from finnlp.data_sources.social_media.stocktwits_streaming import Stocktwits_Streaming

config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 2,
}

downloader = Stocktwits_Streaming(config)
downloader.download_date_range_stock("AAPL", 3)
df = downloader.dataframe
```

Sources: [README.md:132-161]()

### Company Announcements

| Platform | Data Type | Related Market | Specific Company | Range Type | Source Type | Limitations |
|----------|-----------|----------------|------------------|------------|-------------|-------------|
| Juchao (Official Website) | Text | CN Stocks | Yes | Date Range | Official | None |
| SEC (Official Website) | Text | US Stocks | Yes | Date Range | Official | None |
| Sina | Text | CN Stocks | Yes | Latest | Third Party | None |

Sources: [README.md:334-340]()

Example usage for retrieving company announcements from SEC:

```python
from finnlp.data_sources.company_announcement.sec import SEC_Announcement

config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 3,
}

downloader = SEC_Announcement(config)
downloader.download_date_range_stock("2020-01-01", "2020-06-01", stock="AAPL")
df = downloader.dataframe
```

Sources: [README.md:238-267]()

### Data Collection Implementation Mapping

```mermaid
flowchart LR
    subgraph "User_Requirements"
        UR1["US Stock News"]
        UR2["Chinese Social Media"]
        UR3["Company Filings"]
        UR4["Market Sentiment"]
    end
    
    subgraph "FinNLP_Classes"
        FC1["Finnhub_Date_Range"]
        FC2["Yahoo_Date_Range"]
        FC3["Weibo_Date_Range"]
        FC4["SEC_Announcement"]
        FC5["Juchao_Announcement"]
        FC6["Finnhub_Sentiment"]
    end
    
    UR1 --> FC1
    UR1 --> FC2
    UR2 --> FC3
    UR3 --> FC4
    UR3 --> FC5
    UR4 --> FC6
```

Sources: [README.md:20-303]()

### Trends and Datasets

FinNLP also provides access to trend data from Google Trends and Baidu Index, as well as several pre-packaged datasets for research and benchmarking.

| Data Source | Type | Stocks | Dates | Availability |
|-------------|------|--------|-------|--------------|
| AShare | News | 3680 | 2018-07-01 to 2021-11-30 | Yes |
| stocknet-dataset | Tweets | 87 | 2014-01-02 to 2015-12-30 | Yes |
| CHRNN | Tweets | 38 | 2017-01-03 to 2017-12-28 | Yes |

Sources: [README.md:342-347]()

## Large Language Models

FinNLP supports various Large Language Models for financial data analysis:

### Supported Models and Their Integration

```mermaid
flowchart TD
    subgraph "LLM_Types"
        API["API-based Models"]
        OSM["Open Source Models"]
        FTM["Fine-tuned Models"]
    end
    
    subgraph "Specific_Models"
        GPT35["ChatGPT (GPT 3.5)"]
        GPT4["GPT 4.0"]
        PALM["PaLM"]
        CGLM["ChatGLM"]
        LLAMA["LLaMA"]
        FBERT["FinBERT"]
        HF["Hugging Face Models"]
    end
    
    subgraph "Fine_Tuning_Methods"
        LORA["LoRA (Low-Rank Adaptation)"]
        RLSP["RLSP (Reinforcement Learning on Stock Prices)"]
    end
    
    API --> GPT35
    API --> GPT4
    API --> PALM
    
    OSM --> CGLM
    OSM --> LLAMA
    OSM --> FBERT
    OSM --> HF
    
    FTM --> LORA
    FTM --> RLSP
```

Sources: [README.md:349-356]()

### Supported LLMs

| Model | Type | Description |
|-------|------|-------------|
| ChatGPT (GPT 3.5) | API | OpenAI's conversational model |
| GPT 4.0 | API | OpenAI's advanced model |
| ChatGLM | Open Source | THUDM's bilingual conversational model |
| PaLM | API | Google's Pathways Language Model |
| LLaMA | Open Source | Meta's Large Language Model |
| FinBERT | Open Source | Financial domain-specific BERT |
| Hugging Face Models | Various | Access to thousands of models |

Sources: [README.md:349-356]()

### Fine-tuning Methods

FinNLP implements two main fine-tuning approaches:

1. **LoRA (Low-Rank Adaptation)**: Reduces trainable parameters from billions to millions by using tensor layers.
2. **RLSP (Reinforcement Learning on Stock Prices)**: Uses stock price movements as reinforcement signals instead of human feedback.

## Applications

FinNLP enables the development of various financial applications:

### Application Architecture

```mermaid
flowchart TD
    DataSources["Data Sources"] --> Sentiment["Sentiment Analysis"]
    DataSources --> TextAnalysis["Text Analysis"]
    DataSources --> NER["Named Entity Recognition"]
    
    Sentiment --> RoboAdvisor["Robo Advisor"]
    Sentiment --> QuantTrading["Quantitative Trading"]
    
    TextAnalysis --> RoboAdvisor
    TextAnalysis --> LowCode["Low-code Development"]
    
    NER --> QuantTrading
    NER --> LowCode
    
    subgraph "Implementation_Classes"
        RA1["chatgpt-robo-advisor-v1"]
        RA2["chatgpt-robo-advisor-v2"]
        QT1["chatgpt-trading-v1"]
        QT2["chatgpt-trading-v2"]
        LC1["chatgpt-low-code-development-v1"]
        LC2["chatgpt-low-code-development-v2"]
    end
    
    RoboAdvisor --> RA1
    RoboAdvisor --> RA2
    
    QuantTrading --> QT1
    QuantTrading --> QT2
    
    LowCode --> LC1
    LowCode --> LC2
```

Sources: [README.md:357-362]()

### Robo Advisor

Automated investment advice based on analysis of financial news and data. The system can analyze news articles and provide investment recommendations.

### Quantitative Trading

Trading signals generated from sentiment analysis of financial text. The framework allows building sentiment factors from news, social media, and company announcements.

### Low-code Development

Tools for quickly creating custom financial applications with minimal coding. LLMs assist in generating code for financial analysis tasks.

## Integration and Extensibility

FinNLP is designed to be modular and extensible. New data sources can be added by inheriting from the appropriate base class, and new models can be integrated through the existing interfaces.

### Multi-market Coverage

```mermaid
flowchart TD
    subgraph "US_Market"
        US_News["News Sources: CNBC, Reuters, Yahoo"]
        US_Social["Social Media: Stocktwits, Reddit"]
        US_Filings["Company Filings: SEC"]
        US_Trends["Trends: Google Trends"]
    end
    
    subgraph "China_Market"
        CN_News["News Sources: Sina, Eastmoney"]
        CN_Social["Social Media: Weibo, Xueqiu"]
        CN_Filings["Company Filings: Juchao"]
        CN_Trends["Trends: Baidu Index"]
    end
    
    US_News --> Processing["Data Processing"]
    US_Social --> Processing
    US_Filings --> Processing
    US_Trends --> Processing
    
    CN_News --> Processing
    CN_Social --> Processing
    CN_Filings --> Processing
    CN_Trends --> Processing
    
    Processing --> Models["LLM Models"]
    Models --> Applications["Financial Applications"]
```

Sources: [README.md:306-340]()

## Summary

FinNLP provides a comprehensive framework for applying Large Language Models to financial data, enabling researchers and practitioners to:

1. Collect data from diverse financial sources across US and Chinese markets
2. Process and prepare the data for language model consumption
3. Utilize various pre-trained, fine-tuned, or API-based language models
4. Develop sophisticated financial applications like robo advisors and trading systems

The modular architecture and extensive documentation make it accessible for both researchers and practitioners in the field of financial technology.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/jupyter/Data_Sources_Social_Media/index.html](docs/FinNLP/site/jupyter/Data_Sources_Social_Media/index.html)
- [docs/FinNLP/site/sitemap.xml](docs/FinNLP/site/sitemap.xml)
- [docs/FinNLP/site/sitemap.xml.gz](docs/FinNLP/site/sitemap.xml.gz)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)

</details>



## Purpose and Scope

This page documents the high-level architecture of FinNLP, describing how the system components interact to enable financial data collection, processing, and analysis using Large Language Models (LLMs). The architecture supports the framework's goal of applying LLMs to financial data for applications like robo advisors, quantitative trading, and low-code development.

For information about installation and setup, please see [Installation](#1.2).

## System Overview

FinNLP follows a four-stage data flow architecture that processes financial information from raw data to actionable insights:

```mermaid
flowchart TD
    A["Data Sources"] --> B["Data Engineering"]
    B --> C["Large Language Models"]
    C --> D["Applications"]
    
    subgraph "Data_Sources"
        DS1["News_Downloader"]
        DS2["Social_Media_Downloader"]
        DS3["Company_Announcement_Downloader"]
        DS4["Trend_Downloader"]
        DS5["Datasets"]
    end
    
    subgraph "Data_Engineering"
        DE1["Cleaning"]
        DE2["Tokenization"]
        DE3["Prompt_Engineering"]
    end
    
    subgraph "LLMs"
        LLM1["Fine_tuned_Models"]
        LLM2["Pre_trained_Models"]
        LLM3["LLM_APIs"]
    end
    
    subgraph "Applications"
        APP1["Robo_Advisor"]
        APP2["Quantitative_Trading"]
        APP3["Low_code_Development"]
    end
    
    A --- Data_Sources
    B --- Data_Engineering
    C --- LLMs
    D --- Applications
```

Sources: [README.md:5-20]()

## Data Source Architecture

The foundation of FinNLP is a hierarchical downloader architecture that abstracts common functionality while providing specialized implementations for different data sources.

```mermaid
classDiagram
    "FinNLP_Downloader" <|-- "News_Downloader"
    "FinNLP_Downloader" <|-- "Social_Media_Downloader"
    "FinNLP_Downloader" <|-- "Company_Announcement_Downloader"
    "FinNLP_Downloader" <|-- "Trend_Downloader"
    
    "News_Downloader" <|-- "CNBC_Streaming"
    "News_Downloader" <|-- "Yahoo_Date_Range"
    "News_Downloader" <|-- "Reuters_Streaming"
    "News_Downloader" <|-- "Finnhub_Date_Range"
    "News_Downloader" <|-- "MarketWatch_Streaming"
    "News_Downloader" <|-- "Sina_Finance_Date_Range"
    "News_Downloader" <|-- "Eastmoney_Streaming"
    
    "Social_Media_Downloader" <|-- "Stocktwits_Streaming"
    "Social_Media_Downloader" <|-- "Reddit_Streaming"
    "Social_Media_Downloader" <|-- "Weibo_Streaming"
    "Social_Media_Downloader" <|-- "Weibo_Date_Range"
    "Social_Media_Downloader" <|-- "Facebook_Streaming"
    "Social_Media_Downloader" <|-- "Xueqiu_Streaming"
    "Social_Media_Downloader" <|-- "Finnhub_Sentiment"
    
    "Company_Announcement_Downloader" <|-- "SEC_Announcement"
    "Company_Announcement_Downloader" <|-- "Juchao_Announcement"
    "Company_Announcement_Downloader" <|-- "Sina_Announcement_Downloader"
    
    "Trend_Downloader" <|-- "Google_Trends"
    "Trend_Downloader" <|-- "Baidu_Index"
    
    class "FinNLP_Downloader" {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class "News_Downloader" {
        +download_date_range()
        +download_streaming()
        +gather_content()
    }
    
    class "Social_Media_Downloader" {
        +download_date_range_stock()
        +download_streaming_stock()
    }
    
    class "Company_Announcement_Downloader" {
        +download_date_range_stock()
    }
    
    class "SEC_Announcement" {
        +download_date_range_stock()
        +_get_entity_name()
        +_gather_one_page()
    }
    
    class "Juchao_Announcement" {
        +download_date_range_stock()
        +_get_orgid()
        +_get_pdfs()
    }
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:1-3]()

### Base Downloader Class

The `FinNLP_Downloader` serves as the base class for all data source implementations, providing common HTTP request and proxy management functionality:

- `_request_get()`: Handles HTTP GET requests with retry logic and proxy rotation
- `_request_post()`: Handles HTTP POST requests with retry logic and proxy rotation  
- `_get_proxy()`: Manages proxy selection and rotation to avoid rate limiting and IP blocking

### Specialized Downloaders

The system implements specialized downloaders for different types of financial data:

1. **News Downloaders**: Classes derived from `News_Downloader` to collect financial news from sources like Yahoo Finance, Reuters, Sina Finance, and Eastmoney.

2. **Social Media Downloaders**: Classes derived from `Social_Media_Downloader` to collect financial discussions from platforms like StockTwits, Reddit, Weibo, and Facebook.

3. **Company Announcement Downloaders**: Classes derived from `Company_Announcement_Downloader` to collect official company filings from sources like SEC (US) and Juchao (China).

4. **Trend Downloaders**: Classes derived from `Trend_Downloader` to collect search trend data from sources like Google Trends and Baidu Index.

## Data Collection Methods

FinNLP implements two primary data collection patterns:

```mermaid
flowchart LR
    subgraph "Data_Collection_Methods"
        "DateRangeAPI"["Date Range API"]
        "StreamingAPI"["Streaming API"]
        "ProxySystem"["Proxy System"]
    end
    
    "DateRangeAPI" --> |"Historical data"| "DataFrames"
    "StreamingAPI" --> |"Real-time data"| "DataFrames"
    "ProxySystem" --> |"IP rotation"| "DateRangeAPI"
    "ProxySystem" --> |"Geo-specific access"| "StreamingAPI"
    
    "DataFrames" --> |"pandas.DataFrame"| "Applications"
```

Sources: [README.md:24-126]()

### Date Range Collection

The Date Range pattern collects historical financial data by specifying start and end dates. It's implemented through methods like `download_date_range()` and `download_date_range_stock()`. This pattern is used by classes like `Juchao_Announcement`:

```python
def download_date_range_stock(self, start_date, end_date, stock="000001", max_page=100, 
                              searchkey="", get_content=False, save_dir="./tmp/", 
                              delate_pdf=False):
    self.org_dict = self._get_orgid()
    # download the first page
    res = self._get_open_page(start_date, end_date, stock, 1, searchkey)
    total_pages = res["totalpages"]+1
    
    if res["announcements"] is None:
        print(f"Nothing related to your searchkey({searchkey}) is found...")
    else:
        tmp_df = self._process_data(res)
        self.dataframe = pd.concat([self.dataframe, tmp_df])
        # Download additional pages...
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:17-54]()

### Streaming Collection

The Streaming pattern collects real-time or latest financial data. It's implemented through methods like `download_streaming()` and `download_streaming_stock()`. This pattern is used by classes such as `Reddit_Streaming` and `Stocktwits_Streaming`.

Example usage:

```python
# Reddit Wallstreetbets
from finnlp.data_sources.social_media.reddit_streaming import Reddit_Streaming

pages = 3
config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 2,
}

downloader = Reddit_Streaming(config)
downloader.download_streaming_all(pages)
selected_columns = ["created", "title"]
downloader.dataframe[selected_columns].head(10)
```

Sources: [README.md:164-193]()

## Proxy Management System

To handle rate limiting and IP blocking, FinNLP implements a proxy management system:

```mermaid
flowchart TD
    "FinNLP_Downloader" --> "_get_proxy()"
    "_get_proxy()" --> "API_Requests"
    
    subgraph "Proxy_Configuration"
        "use_proxy"["use_proxy: us_free/china_free"]
        "max_retry"["max_retry: 5"]
        "proxy_pages"["proxy_pages: 2-5"]
    end
    
    "Proxy_Configuration" --> "_get_proxy()"
    
    subgraph "API_Requests"
        "_request_get()"
        "_request_post()"
    end
```

Configuration example:

```python
config = {
    "use_proxy": "us_free",    # Options: "us_free", "china_free", None
    "max_retry": 5,            # Maximum number of retry attempts
    "proxy_pages": 5,          # Pages per proxy before rotation
    "token": "YOUR_API_TOKEN"  # API token if required
}
```

Sources: [README.md:31-35]()

This system provides:
- Region-specific proxies for accessing geo-restricted content
- Automatic IP rotation to prevent detection and blocking
- Retry logic for handling temporary failures

## Market Coverage

FinNLP provides comprehensive coverage of both US and Chinese financial markets:

```mermaid
flowchart TD
    subgraph "US_Market"
        "US_News"["News: Yahoo, Reuters, CNBC, MarketWatch"]
        "US_Social"["Social Media: StockTwits, Reddit"]
        "US_Filings"["Filings: SEC_Announcement"]
        "US_Trends"["Trends: Google_Trends"]
    end
    
    subgraph "China_Market"
        "CN_News"["News: Sina_Finance, Eastmoney"]
        "CN_Social"["Social Media: Weibo, Xueqiu"]
        "CN_Filings"["Filings: Juchao_Announcement"]
        "CN_Trends"["Trends: Baidu_Index"]
    end
    
    "US_News" --> "Data_Processing"
    "US_Social" --> "Data_Processing"
    "US_Filings" --> "Data_Processing"
    "US_Trends" --> "Data_Processing"
    
    "CN_News" --> "Data_Processing"
    "CN_Social" --> "Data_Processing"
    "CN_Filings" --> "Data_Processing"
    "CN_Trends" --> "Data_Processing"
    
    "Data_Processing" --> "LLM_Integration"
    "LLM_Integration" --> "Financial_Applications"
```

Sources: [README.md:306-340]()

### Market-Specific Downloaders

FinNLP implements market-specific downloaders that handle the nuances of different financial markets:

| Market | News | Social Media | Company Announcements | Trends |
|--------|------|--------------|----------------------|--------|
| US     | Yahoo_Date_Range<br>Reuters_Streaming<br>CNBC_Streaming<br>MarketWatch_Streaming<br>Finnhub_Date_Range | Stocktwits_Streaming<br>Reddit_Streaming<br>Twitter<br>Facebook_Streaming | SEC_Announcement | Google_Trends |
| China  | Sina_Finance_Date_Range<br>Eastmoney_Streaming | Weibo_Date_Range<br>Weibo_Streaming<br>Xueqiu_Streaming | Juchao_Announcement | Baidu_Index |

## LLM Integration

FinNLP integrates with various Large Language Models for financial text analysis:

```mermaid
flowchart LR
    "Data_Sources" --> "Data_Processing"
    "Data_Processing" --> "LLM_Integration"
    "LLM_Integration" --> "Applications"
    
    subgraph "LLM_Integration"
        "Pre_trained_Models"["Pre-trained Models: ChatGPT, GPT4, ChatGLM, PaLM, LLaMA, FinBERT"]
        "Fine_tuning"["Fine-tuning: LoRA, RLSP"]
        "API_Access"["API Access"]
    end
    
    subgraph "Applications"
        "Robo_Advisor"["Robo Advisor"]
        "Quantitative_Trading"["Quantitative Trading"]
        "Low_code_Development"["Low-code Development"]
    end
```

Sources: [README.md:349-356]()

The integration provides:
- Access to pre-trained models like ChatGPT, GPT-4, ChatGLM, PaLM, LLaMA, and FinBERT
- Fine-tuning methods specific to financial data (LoRA, RLSP)
- API interfaces for both open and proprietary models

## Data Flow Pipeline

The complete data flow pipeline in FinNLP connects data sources to applications:

```mermaid
flowchart TD
    "Data_Source_Selection" --> "Downloader_Configuration"
    "Downloader_Configuration" --> "Data_Collection"
    "Data_Collection" --> "Data_Processing"
    "Data_Processing" --> "LLM_Analysis"
    "LLM_Analysis" --> "Application_Integration"
    
    subgraph "Downloader_Configuration"
        "config"["config={
            use_proxy: string,
            max_retry: number,
            proxy_pages: number,
            token: string
        }"]
    end
    
    subgraph "Data_Collection"
        "download_date_range"
        "download_streaming"
        "gather_content"
    end
    
    subgraph "Data_Processing"
        "pandas_DataFrame"["pandas.DataFrame"]
        "cleaning_tokenization"["Cleaning & Tokenization"]
        "prompt_engineering"["Prompt Engineering"]
    end
    
    subgraph "LLM_Analysis"
        "sentiment_analysis"["Sentiment Analysis"]
        "entity_recognition"["Named Entity Recognition"]
        "summarization"["Summarization"]
    end
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:17-54](), [README.md:24-126](), [README.md:349-356]()

## Design Principles

The FinNLP architecture embodies several key design principles:

1. **Modularity**: The system is highly modular with clear separation between data acquisition, processing, modeling, and applications. Each component can be developed and maintained independently.

2. **Abstraction**: Common functionality is abstracted in base classes, with specialized implementations for different data sources and markets.

3. **Multi-market Support**: The architecture provides comprehensive coverage of both US and Chinese financial markets through specialized downloaders.

4. **Consistent Interface**: Despite the diversity of data sources, the system maintains a consistent interface pattern, making it easy to integrate new data sources.

5. **Data-centric Approach**: The architecture emphasizes high-quality financial data collection as the foundation for effective NLP applications.

6. **Proxy Management**: The system includes robust proxy management to handle rate limiting and IP blocking across different regions.

7. **Flexible Model Integration**: The architecture supports various types of language models, allowing adaptation to different requirements and resources.

Sources: [README.md:5-356]()

## Conclusion

The FinNLP architecture provides a comprehensive framework for collecting, processing, and analyzing financial data using Large Language Models. Its modular design, multi-market support, and flexible model integration enable a wide range of financial applications, from robo advisors to quantitative trading and low-code development.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finnlp/data_sources/_base.py](finnlp/data_sources/_base.py)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [finnlp/data_sources/news/eastmoney_streaming.py](finnlp/data_sources/news/eastmoney_streaming.py)
- [finnlp/data_sources/news/sina_finance_date_range.py](finnlp/data_sources/news/sina_finance_date_range.py)
- [finnlp/utils/get_proxy.py](finnlp/utils/get_proxy.py)
- [markdowns/codes.md](markdowns/codes.md)
- [requirements.txt](requirements.txt)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)

</details>



This page provides comprehensive instructions for installing and setting up FinNLP. FinNLP is a framework that allows you to collect, process, and analyze financial text data from various sources for use with Large Language Models.

For an overview of FinNLP's capabilities, see [Overview](#1). For information about the system architecture, see [Architecture](#1.1).

## System Requirements

| Component | Requirement |
|-----------|-------------|
| Python    | 3.6 or higher (as specified in [README.md:9]()) |
| Operating System | Windows, macOS, Linux |
| Internet Connection | Required for data downloading |

## Installation Methods

### Installing from PyPI

The simplest way to install FinNLP is via pip:

```bash
pip install finnlp
```

This will install the latest stable version of FinNLP along with its dependencies.

### Installing from Source

To install the latest development version directly from GitHub:

1. Clone the repository:
```bash
git clone https://github.com/AI4Finance-Foundation/FinNLP.git
```

2. Navigate to the cloned directory:
```bash
cd FinNLP
```

3. Install the package:
```bash
pip install -e .
```

## Installation Process Diagram

```mermaid
flowchart TD
    Start["Begin Installation"] --> InstallMethod{"Choose\nInstallation\nMethod"}
    InstallMethod -->|"pip install finnlp"| PyPIInstall["PyPI Installation"]
    InstallMethod -->|"git clone + pip install -e ."| SourceInstall["Source Installation"]
    
    PyPIInstall --> InstallDeps["Install Dependencies"]
    SourceInstall --> InstallDeps
    
    InstallDeps --> ConfigSetup["Configure Data Source Access"]
    ConfigSetup --> ProxySetup["Configure Proxies (Optional)"]
    ProxySetup --> VerifyInstall["Verify Installation"]
    VerifyInstall --> End["Installation Complete"]
```

Sources: [README.md:7-11]()

## Dependencies

FinNLP relies on several Python packages that will be automatically installed when you install the package. These dependencies are defined in [requirements.txt:1-10]():

### Core Dependencies

* **requests**: For making HTTP requests to data sources
* **pandas**: For data manipulation and structured data storage
* **tqdm**: For displaying progress bars during data downloading
* **pytz**: For timezone handling with date-based queries
* **parsel**: For HTML/XML parsing when extracting content

### Data Source-Specific Dependencies

* **akshare**: For accessing certain financial data sources, particularly for Chinese markets
* **tushare**: For accessing Chinese financial data
* **finnhub-python**: Python client for Finnhub API, used for US financial data

You can also install these dependencies manually:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-10]()

## Dependency Relationship Diagram

```mermaid
classDiagram
    class "FinNLP_Downloader" {
        Base class for data downloaders
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class "News_Downloader" {
        +download_date_range()
        +download_streaming()
        +gather_content()
    }
    
    class "Social_Media_Downloader" {
        +download_date_range_stock()
        +download_streaming_stock()
    }
    
    class "Company_Announcement_Downloader" {
        +download_date_range_stock()
    }
    
    class "Core Dependencies" {
        requests
        pandas
        tqdm
        pytz
        parsel
    }
    
    class "Data Source APIs" {
        akshare
        tushare
        finnhub-python
    }
    
    "Core Dependencies" <-- "FinNLP_Downloader" : uses
    "Data Source APIs" <-- "FinNLP_Downloader" : accesses via
    "FinNLP_Downloader" <|-- "News_Downloader"
    "FinNLP_Downloader" <|-- "Social_Media_Downloader"
    "FinNLP_Downloader" <|-- "Company_Announcement_Downloader"
```

Sources: [finnlp/data_sources/_base.py:1-80](), [markdowns/codes.md:1-82]()

## Data Source Access Configuration

After installation, you'll need to configure access to various data sources. This typically involves creating a configuration dictionary with the necessary parameters.

### API Keys and Authentication

Some data sources used by FinNLP require API keys or authentication:

1. **Finnhub**: Requires a token available at https://finnhub.io/dashboard
2. **Weibo and other Chinese data sources**: May require login cookies

Example configuration for Finnhub:

```python
config = {
    "token": "YOUR_FINNHUB_TOKEN",  # Required for Finnhub
    "max_retry": 5
}
```

Example configuration for Weibo:

```python
config = {
    "cookies": "Your_Login_Cookies",  # Required for Weibo
    "max_retry": 5
}
```

Sources: [README.md:30-35](), [README.md:204-209]()

### Proxy Configuration

FinNLP includes proxy functionality to help avoid rate limiting and IP blocks when downloading data. This is implemented in [finnlp/utils/get_proxy.py:1-116]() and used by the base downloader class in [finnlp/data_sources/_base.py:1-80]().

The proxy system works by:
1. Gathering a list of free proxies from public sources
2. Testing these proxies for availability
3. Rotating through the working proxies to avoid rate limiting

Example configuration for US data sources:

```python
config = {
    "use_proxy": "us_free",  # Use free US proxies
    "max_retry": 5,
    "proxy_pages": 5  # Number of pages of proxies to gather
}
```

Example configuration for Chinese data sources:

```python
config = {
    "use_proxy": "china_free",  # Use free China proxies
    "max_retry": 5,
    "proxy_pages": 5
}
```

For more reliable connections, you can also use a paid proxy service like Kuaidaili:

```python
config = {
    "use_proxy": "kuaidaili",
    "tunnel": "your_tunnel_address",
    "username": "your_username",
    "password": "your_password"
}
```

Sources: [finnlp/utils/get_proxy.py:8-116](), [finnlp/data_sources/_base.py:4-25]()

## Package Structure after Installation

```mermaid
flowchart TB
    FinNLP["finnlp Package"]
    
    FinNLP --> DataSources["data_sources"]
    FinNLP --> Utils["utils"]
    
    DataSources --> BaseDownloader["_base.py\n(FinNLP_Downloader)"]
    DataSources --> News["news"]
    DataSources --> SocialMedia["social_media"]
    DataSources --> CompanyAnnouncement["company_announcement"]
    
    News --> NewsBase["_base.py\n(News_Downloader)"]
    News --> EMSM["eastmoney_streaming.py"]
    News --> SFDR["sina_finance_date_range.py"]
    News --> FHD["finnhub_date_range.py"]
    
    SocialMedia --> SocialBase["_base.py\n(Social_Media_Downloader)"]
    SocialMedia --> STSM["stocktwits_streaming.py"]
    SocialMedia --> RSM["reddit_streaming.py"]
    SocialMedia --> WDR["weibo_date_range.py"]
    SocialMedia --> FS["finnhub_sentiment.py"]
    
    CompanyAnnouncement --> CompanyBase["_base.py\n(Company_Announcement_Downloader)"]
    CompanyAnnouncement --> JA["juchao.py"]
    CompanyAnnouncement --> SEC["sec.py"]
    
    Utils --> GetProxy["get_proxy.py"]
```

Sources: [finnlp/data_sources/_base.py:1-80](), [finnlp/utils/get_proxy.py:1-116](), [finnlp/data_sources/news/eastmoney_streaming.py:1-70](), [finnlp/data_sources/news/sina_finance_date_range.py:1-86](), [finnlp/data_sources/company_announcement/juchao.py:1-138]()

## Verifying Installation

To verify that FinNLP is installed correctly, you can run a simple test:

```python
# Import a data source class
from finnlp.data_sources.news.eastmoney_streaming import Eastmoney_Streaming

# Create a basic configuration
config = {
    "max_retry": 3
}

# Initialize the class (without proxy to simplify initial testing)
news_downloader = Eastmoney_Streaming(config)
# If no errors occur, installation is successful
```

For a more comprehensive test, you can try downloading a small amount of data:

```python
news_downloader.download_streaming_stock(stock="600519", rounds=1)
print(news_downloader.dataframe.head())
```

Sources: [README.md:97-110]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ModuleNotFoundError` | FinNLP not installed properly | Reinstall using `pip install finnlp` |
| Dependency import errors | Missing dependencies | Run `pip install -r requirements.txt` |
| SSL Certificate errors | Network restrictions | Set `verify=None` in `_request_get` method parameters |
| Proxy connection errors | Network restrictions | Try without proxies by omitting `use_proxy` |
| API access errors | Invalid API keys | Check and update your API keys |
| Connection timeouts | Rate limiting or slow network | Increase `max_retry` value in config |

## Troubleshooting

If you encounter issues during installation:

1. **Dependency Errors**: Ensure you have the latest pip version:
```bash
pip install --upgrade pip
```

2. **Version Compatibility**: Check your Python version:
```bash
python --version
```

3. **Dependency Conflicts**: Consider using a virtual environment:
```bash
python -m venv finnlp_env
source finnlp_env/bin/activate  # On Windows, use: finnlp_env\Scripts\activate
pip install finnlp
```

4. **Proxy Issues**: The default free proxies might not always work reliably. If you encounter connection problems:
   - Try without proxies by omitting the `use_proxy` parameter
   - Consider using a paid proxy service for more reliable connections
   - Decrease the `proxy_pages` value to reduce initialization time

5. **Data Source Access**: For API access problems:
   - Verify your API keys are valid
   - Check if you've exceeded rate limits
   - For services requiring login (like Weibo), ensure your cookies are current

Sources: [finnlp/data_sources/_base.py:46-64](), [finnlp/utils/get_proxy.py:38-71]()

## Next Steps

After successfully installing FinNLP, you may want to explore:

1. [Data Sources](#2) documentation to understand the available data sources
2. [News Data Sources](#2.1) for working with financial news
3. [Social Media Data Sources](#2.2) for analyzing social sentiment
4. [Company Announcements](#2.3) for accessing official company filings

---

# Page: Data Sources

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

# Page: News Data Sources

# News Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/jupyter/Data_Sources_News.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_News.ipynb)
- [docs/FinNLP/site/jupyter/Data_Sources_News/index.html](docs/FinNLP/site/jupyter/Data_Sources_News/index.html)
- [finnlp/data_sources/news/_base.py](finnlp/data_sources/news/_base.py)
- [finnlp/data_sources/news/akshare_cctv.py](finnlp/data_sources/news/akshare_cctv.py)
- [finnlp/data_sources/news/marketwatch_date_range.py](finnlp/data_sources/news/marketwatch_date_range.py)
- [finnlp/data_sources/news/marketwatch_streaming.py](finnlp/data_sources/news/marketwatch_streaming.py)
- [finnlp/data_sources/news/thefly_streaming.py](finnlp/data_sources/news/thefly_streaming.py)
- [finnlp/data_sources/news/tipranks_streaming.py](finnlp/data_sources/news/tipranks_streaming.py)
- [test/Data_Sources_News.ipynb](test/Data_Sources_News.ipynb)

</details>



This document provides comprehensive information about the news data source components within the FinNLP framework. These components enable users to collect financial news data from various sources for further analysis and modeling with large language models (LLMs).

News data sources form a critical part of the FinNLP data collection pipeline, serving as one of the primary sources of unstructured financial text data. For information about other types of data sources, see [Social Media Data Sources](#2.2), [Company Announcements](#2.3), and [Trends](#2.4).

## Architecture Overview

The news data sources in FinNLP follow a consistent class hierarchy pattern with specialized implementations for different news providers. All news downloaders inherit from a common base class that provides shared functionality.

```mermaid
classDiagram
    FinNLP_Downloader <|-- News_Downloader
    News_Downloader <|-- CNBC_Streaming
    News_Downloader <|-- Yicai_Streaming
    News_Downloader <|-- InvestorPlace_Streaming
    News_Downloader <|-- MarketWatch_Streaming
    News_Downloader <|-- MarketWatch_Date_Range
    News_Downloader <|-- TheFly_Streaming
    News_Downloader <|-- TipRanks_Streaming
    News_Downloader <|-- Akshare_cctv
    
    class FinNLP_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class News_Downloader {
        +download_date_range()
        +download_streaming()
        +clean_data()
        +_gather_one_part()
        +_gather_content()
    }
    
    class CNBC_Streaming {
        +download_streaming_search()
        +_download_first_page()
    }
    
    class MarketWatch_Streaming {
        +download_streaming_search()
        +download_date_range_search()
        +_download_first_page()
    }
    
    class MarketWatch_Date_Range {
        +download_date_range_search()
        +_download_first_page()
    }
```

Sources: [finnlp/data_sources/news/_base.py](), [finnlp/data_sources/news/marketwatch_streaming.py](), [finnlp/data_sources/news/marketwatch_date_range.py]()

## Data Collection Methods

The news data sources in FinNLP support two primary methods of data collection:

1. **Streaming**: Provides real-time or near real-time news data, typically through API endpoints or web scraping recent news.
2. **Date Range**: Enables fetching historical news data for a specified time period.

```mermaid
flowchart TD
    subgraph "Data Collection Methods"
        Streaming["Streaming API/Scraping"]
        DateRange["Date Range API/Scraping"]
    end
    
    subgraph "News Sources"
        US_News["US News Sources"]
        CN_News["Chinese News Sources"]
    end
    
    subgraph "Data Structures"
        DataFrame["Pandas DataFrame"]
    end
    
    US_News --> Streaming
    US_News --> DateRange
    CN_News --> Streaming
    CN_News --> DateRange
    
    Streaming --> DataFrame
    DateRange --> DataFrame
    
    DataFrame --> Applications["Applications (Sentiment Analysis, etc.)"]
```

Sources: [finnlp/data_sources/news/marketwatch_streaming.py](), [finnlp/data_sources/news/marketwatch_date_range.py](), [test/Data_Sources_News.ipynb]()

## News Downloader Base Class

The `News_Downloader` class serves as the foundation for all news data source implementations. It inherits from `FinNLP_Downloader` and defines the interface that all specialized news downloaders should implement.

Key methods in the base class include:

- `download_date_range`: Retrieve news for a specific date range
- `download_streaming`: Get real-time news data
- `clean_data`: Process and clean the retrieved data
- `_gather_one_part`: Helper method to collect data for a specific date/stock
- `_gather_content`: Helper method to collect detailed content for retrieved articles

Sources: [finnlp/data_sources/news/_base.py]()

## Supported News Sources

FinNLP currently supports a diverse range of news sources covering both US and Chinese markets. Each source is implemented as a specialized downloader class.

### US Market News Sources

| News Source | Class Name | Collection Methods | Key Features |
|-------------|------------|-------------------|-------------|
| CNBC | CNBC_Streaming | Streaming | Financial news with detailed metadata |
| MarketWatch | MarketWatch_Streaming, MarketWatch_Date_Range | Streaming, Date Range | Comprehensive market news |
| InvestorPlace | InvestorPlace_Streaming | Streaming | Investment advice and analysis |
| TheFly | TheFly_Streaming | Streaming | Financial news and stock-specific data |
| TipRanks | TipRanks_Streaming | Streaming | Market analysis and stock ratings |

### Chinese Market News Sources

| News Source | Class Name | Collection Methods | Key Features |
|-------------|------------|-------------------|-------------|
| Yicai/第一财经 | Yicai_Streaming | Streaming | Major Chinese financial news source |
| CCTV (via Akshare) | Akshare_cctv | Date Range | Chinese national news with financial impact |

Sources: [test/Data_Sources_News.ipynb](), [finnlp/data_sources/news/akshare_cctv.py]()

## Implementation Details

### Data Flow Process

The typical data flow for news collection follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Downloader as "News_Downloader"
    participant API as "News API/Website"
    participant DataFrame as "Pandas DataFrame"
    
    User->>Downloader: Create downloader instance
    User->>Downloader: Call download_streaming_search() or download_date_range_search()
    Downloader->>API: _download_first_page() with parameters
    API-->>Downloader: Return raw data
    Downloader->>Downloader: Parse and structure data
    Downloader->>DataFrame: Store in dataframe property
    User->>DataFrame: Access downloader.dataframe
```

Sources: [test/Data_Sources_News.ipynb](), [finnlp/data_sources/news/marketwatch_streaming.py]()

### Common Data Structure

All news downloaders store their results in a pandas DataFrame with common fields, though the exact structure may vary by source. Typical fields include:

- **title**: The headline of the news article
- **time/date**: When the article was published
- **author**: Who wrote the article
- **description/summary**: Brief content description
- **source**: The origin of the news

Some sources provide additional metadata such as tags, categories, or stock symbols mentioned in the article.

Sources: [test/Data_Sources_News.ipynb]()

## Usage Examples

### CNBC News Example

```python
from finnlp.data_sources.news.cnbc_streaming import CNBC_Streaming

# Create a downloader instance
news_downloader = CNBC_Streaming()

# Download news containing the keyword "apple"
news_downloader.download_streaming_search(keyword="apple", rounds=3)

# Access the resulting data
news_df = news_downloader.dataframe

# View the data
print(news_df.shape)  # (30, 30)
print(news_df[["datePublished", "cn:title", "author", "summary"]].head())
```

Sources: [test/Data_Sources_News.ipynb:22-65]()

### Chinese News Example (Yicai)

```python
from finnlp.data_sources.news.yicai_streaming import Yicai_Streaming

# Create a downloader instance
news_downloader = Yicai_Streaming()

# Download news containing the keyword "茅台" (Moutai, a Chinese liquor company)
news_downloader.download_streaming_search(keyword="茅台", rounds=3)

# Access and view the data
news_df = news_downloader.dataframe
print(news_df[["author", "creationDate", "title", "source"]].head())
```

Sources: [test/Data_Sources_News.ipynb:490-538]()

## Market Coverage

The news data sources in FinNLP provide comprehensive coverage across both US and Chinese financial markets, enabling global financial analysis.

```mermaid
flowchart LR
    subgraph "US Market News"
        CNBC["CNBC"]
        MarketWatch["MarketWatch"]
        InvestorPlace["InvestorPlace"]
        TheFly["TheFly"]
        TipRanks["TipRanks"]
    end
    
    subgraph "Chinese Market News"
        Yicai["Yicai/第一财经"]
        CCTV["CCTV (via Akshare)"]
    end
    
    subgraph "Data Processing"
        Clean["Data Cleaning"]
        Structure["Structuring"]
        Analysis["Initial Analysis"]
    end
    
    CNBC --> Collection
    MarketWatch --> Collection
    InvestorPlace --> Collection
    TheFly --> Collection
    TipRanks --> Collection
    Yicai --> Collection
    CCTV --> Collection
    
    Collection["News Collection"] --> Clean
    Clean --> Structure
    Structure --> Analysis
    Analysis --> Applications["Financial Applications"]
```

Sources: [test/Data_Sources_News.ipynb](), [finnlp/data_sources/news/akshare_cctv.py]()

## Implementation-Specific Features

### CNBC Streaming

The CNBC news downloader provides rich metadata including:
- Publication date and time
- News section/category
- Author information
- Summary
- Content type (e.g., news story, video)
- Promotional images

Sources: [test/Data_Sources_News.ipynb:66-137]()

### Yicai Streaming

The Yicai (第一财经) downloader captures:
- Author information
- Creation date
- Article description
- Tags
- Source information

Sources: [test/Data_Sources_News.ipynb:538-601]()

### MarketWatch

MarketWatch supports both streaming and date range collection methods, offering:
- Article titles
- Publication time
- Author information

The implementation currently supports the first page of results, with pagination under development.

Sources: [finnlp/data_sources/news/marketwatch_streaming.py:20-27](), [finnlp/data_sources/news/marketwatch_date_range.py:24-25]()

## Extending News Data Sources

To implement a new news data source, developers should:

1. Create a new class that inherits from `News_Downloader`
2. Implement the required methods (download_streaming_search and/or download_date_range_search)
3. Follow the existing pattern of storing results in a pandas DataFrame

This modular design allows for easy expansion of the supported news sources while maintaining a consistent interface for data consumers.

Sources: [finnlp/data_sources/news/_base.py](), [finnlp/data_sources/news/marketwatch_streaming.py]()

---

# Page: Streaming News Sources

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

# Page: Date Range News Sources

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

# Page: Chinese News Sources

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

# Page: Social Media Data Sources

# Social Media Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FinNLP/docs/jupyter/Data_Sources_Social_Media.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_Social_Media.ipynb)
- [finnlp/data_sources/__init__.py](finnlp/data_sources/__init__.py)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [finnlp/data_sources/social_media/eastmoney_streaming.py](finnlp/data_sources/social_media/eastmoney_streaming.py)
- [finnlp/data_sources/social_media/facebook_streaming.py](finnlp/data_sources/social_media/facebook_streaming.py)
- [finnlp/data_sources/social_media/stealth.min.js](finnlp/data_sources/social_media/stealth.min.js)
- [finnlp/data_sources/social_media/xueqiu_streaming.py](finnlp/data_sources/social_media/xueqiu_streaming.py)
- [finnlp/data_sources/trends/baidu.py](finnlp/data_sources/trends/baidu.py)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)
- [test/Data_Sources_Social_Media.ipynb](test/Data_Sources_Social_Media.ipynb)
- [test/Data_Sources_twitter.ipynb](test/Data_Sources_twitter.ipynb)

</details>



This page documents the social media data sources available in FinNLP for financial text analysis and sentiment mining. These components enable the extraction of investor sentiment, trading discussions, and market opinions from various social media platforms across both US and Chinese markets. For information about news data sources, see [News Data Sources](#2.1).

## Overview

FinNLP provides a comprehensive framework for collecting social media data from multiple platforms, with support for both US and Chinese markets. Social media data is particularly valuable for financial analysis as it captures real-time market sentiment and trading discussions from retail investors and financial professionals.

```mermaid
flowchart TD
    subgraph "Social_Media_Data_Sources"
        direction TB
        
        subgraph "US_Market"
            direction LR
            USStocktwits["Stocktwits_Streaming"]
            USReddit["Reddit_Streaming"]
            USTwitter["Twitter_Downloader"]
            USFacebook["Facebook_Streaming"]
            USFinnhub["Finnhub_Sentiment"]
        end
        
        subgraph "Chinese_Market"
            direction LR
            CNWeibo["Weibo_Streaming\nWeibo_Date_Range"]
            CNXueqiu["Xueqiu_Streaming"]
            CNEastmoney["Eastmoney_Streaming"]
        end
    end
    
    subgraph "Data_Processing"
        direction TB
        DP1["Data Cleaning"]
        DP2["Feature Extraction"]
        DP3["Sentiment Analysis"]
    end
    
    US_Market --> Data_Processing
    Chinese_Market --> Data_Processing
    Data_Processing --> Applications

    subgraph "Applications"
        direction TB
        App1["Quantitative Trading"]
        App2["Robo Advisor"]
        App3["Financial Analysis"]
    end
```

Sources: [README.md:5-357]()

## Architecture

All social media data source classes inherit from the base `Social_Media_Downloader` class, which itself inherits from a common `FinNLP_Downloader` base class. This inheritance structure ensures consistent interfaces and common functionality across different data sources.

```mermaid
classDiagram
    FinNLP_Downloader <|-- Social_Media_Downloader
    Social_Media_Downloader <|-- Stocktwits_Streaming
    Social_Media_Downloader <|-- Reddit_Streaming
    Social_Media_Downloader <|-- Weibo_Date_Range
    Social_Media_Downloader <|-- Weibo_Streaming
    Social_Media_Downloader <|-- Facebook_Streaming
    Social_Media_Downloader <|-- Xueqiu_Streaming
    Social_Media_Downloader <|-- Eastmoney_Streaming
    Social_Media_Downloader <|-- Finnhub_Sentiment
    Social_Media_Downloader <|-- Twitter_Downloader
    
    class FinNLP_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class Social_Media_Downloader {
        +__init__(args)
        +dataframe: pd.DataFrame
    }
    
    class Stocktwits_Streaming {
        +download_date_range_stock(stock, pages)
    }
    
    class Reddit_Streaming {
        +download_streaming_all(pages)
    }
    
    class Weibo_Date_Range {
        +download_date_range_stock(start_date, end_date, stock)
    }
    
    class Weibo_Streaming {
        +download_streaming_stock(stock, pages)
    }
    
    class Facebook_Streaming {
        +download_streaming_stock(keyword, rounds, delay)
        +_init_opt()
    }
    
    class Xueqiu_Streaming {
        +download_streaming_stock(keyword, rounds, delay)
        +_get_cookie(keyword)
    }
    
    class Eastmoney_Streaming {
        +download_streaming_stock(keyword, rounds, delay)
    }
    
    class Finnhub_Sentiment {
        +download_sentiment(start_date, end_date, stock)
        +reddit: pd.DataFrame
        +twitter: pd.DataFrame
    }
    
    class Twitter_Downloader {
        +download(start_date, end_date, stock)
    }
```

Sources: [README.md:128-193](), [finnlp/data_sources/social_media/eastmoney_streaming.py:1-42](), [finnlp/data_sources/social_media/xueqiu_streaming.py:1-67](), [finnlp/data_sources/social_media/facebook_streaming.py:1-103]()

## Supported Platforms

### US Market Platforms

| Platform | Class | Data Type | Specified Company Support | Range Type | Authentication |
|----------|-------|-----------|---------------------------|------------|----------------|
| Stocktwits | `Stocktwits_Streaming` | Social posts | Yes | Streaming | No |
| Reddit (wallstreetbets) | `Reddit_Streaming` | Threads | No | Streaming | No |
| Twitter | `Twitter_Downloader` | Tweets | Yes | Date Range | No |
| Facebook | `Facebook_Streaming` | Posts | Yes | Streaming | Cookies required |
| Finnhub | `Finnhub_Sentiment` | Twitter & Reddit sentiment | Yes | Date Range | API Key required |

#### Stocktwits

Stocktwits is a social media platform specifically for investors and traders. FinNLP provides the `Stocktwits_Streaming` class to download posts for specific stock symbols.

```python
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
selected_columns = ["created_at", "body"]
downloader.dataframe[selected_columns].head(10)
```

Sources: [README.md:132-162]()

#### Reddit

Reddit, particularly the r/wallstreetbets subreddit, has become an important source of retail investor sentiment. FinNLP provides the `Reddit_Streaming` class to download threads from Reddit.

```python
from finnlp.data_sources.social_media.reddit_streaming import Reddit_Streaming

pages = 3
config = {
    "use_proxy": "us_free",
    "max_retry": 5,
    "proxy_pages": 2,
}

downloader = Reddit_Streaming(config)
downloader.download_streaming_all(pages)
selected_columns = ["created", "title"]
downloader.dataframe[selected_columns].head(10)
```

Sources: [README.md:164-193]()

#### Finnhub Sentiment

Finnhub provides pre-processed sentiment data from Twitter and Reddit for stock symbols. The `Finnhub_Sentiment` class in FinNLP allows you to access this sentiment data.

```python
from finnlp.data_sources.social_media.finnhub_sentiment import Finnhub_Sentiment

stock = "AAPL"
start_date = "2023-01-16"
end_date = "2023-02-19"
token = "YOUR_FINNHUB_TOKEN"

downloader = Finnhub_Sentiment({"token": token})
downloader.download_sentiment(start_date, end_date, stock)

# Access Reddit sentiment
downloader.reddit.head(5)

# Access Twitter sentiment
downloader.twitter.head(5)
```

Sources: [test/Data_Sources_Finnhub_Sentiment.ipynb:1-359]()

### Chinese Market Platforms

| Platform | Class | Data Type | Specified Company Support | Range Type | Authentication |
|----------|-------|-----------|---------------------------|------------|----------------|
| Weibo | `Weibo_Date_Range` / `Weibo_Streaming` | Social posts | Yes | Both | Cookies for Date Range |
| Xueqiu | `Xueqiu_Streaming` | Financial discussions | Yes | Streaming | Session cookies |
| Eastmoney | `Eastmoney_Streaming` | Financial forums | Yes | Streaming | No |

#### Weibo

Weibo is a major Chinese social media platform similar to Twitter. FinNLP offers two classes to access Weibo data:
- `Weibo_Date_Range` - For historical data with date filters
- `Weibo_Streaming` - For recent posts

```python
from finnlp.data_sources.social_media.weibo_date_range import Weibo_Date_Range

start_date = "2016-01-01"
end_date = "2016-01-02"
stock = "茅台"
config = {
    "use_proxy": "china_free",
    "max_retry": 5,
    "proxy_pages": 5,
    "cookies": "Your_Login_Cookies",
}

downloader = Weibo_Date_Range(config)
downloader.download_date_range_stock(start_date, end_date, stock = stock)
df = downloader.dataframe
df = df.drop_duplicates()
selected_columns = ["date", "content"]
df[selected_columns].head(10)
```

Sources: [README.md:195-231]()

#### Xueqiu (雪球)

Xueqiu is a specialized Chinese investment community and social media platform. FinNLP provides the `Xueqiu_Streaming` class for accessing Xueqiu posts about specific stocks.

```python
from finnlp.data_sources.social_media.xueqiu_streaming import Xueqiu_Streaming

pages = 3
stock = "茅台"

downloader = Xueqiu_Streaming()
downloader.download_streaming_stock(stock, pages)
```

The implementation automatically handles session cookies through the `_get_cookie` method in [finnlp/data_sources/social_media/xueqiu_streaming.py:51-66]().

Sources: [test/Data_Sources_Social_Media.ipynb:580-750](), [finnlp/data_sources/social_media/xueqiu_streaming.py:1-67]()

#### Eastmoney (东方财富)

Eastmoney is a major Chinese financial information portal with active discussion forums. The `Eastmoney_Streaming` class allows for the retrieval of discussions related to specific stock codes.

```python
from finnlp.data_sources.social_media.eastmoney_streaming import Eastmoney_Streaming

pages = 3
stock = "600519"  # Stock code for Kweichow Moutai

downloader = Eastmoney_Streaming()
downloader.download_streaming_stock(stock, pages)
```

Sources: [test/Data_Sources_Social_Media.ipynb:13-396](), [finnlp/data_sources/social_media/eastmoney_streaming.py:1-42]()

## Data Collection Methods

FinNLP implements two primary methods for social media data collection:

```mermaid
flowchart TD
    subgraph "Collection_Methods"
        direction TB
        
        SM1["Streaming API"]
        SM2["Date Range API"]
        
        subgraph "Common_Features"
            CF1["Proxy Support"]
            CF2["Retry Logic"]
            CF3["Rate Limit Handling"]
        end
        
        SM1 --- Common_Features
        SM2 --- Common_Features
    end
    
    subgraph "Authentication_Types"
        Auth1["No Authentication"]
        Auth2["API Keys"]
        Auth3["Cookies"]
        Auth4["Session Management"]
    end
    
    Collection_Methods --> Output["Output: pandas DataFrame"]
    Authentication_Types --> Collection_Methods
```

### Streaming vs. Date Range

- **Streaming API**: Provides the most recent posts/tweets for a symbol or topic
  - Used by: `Stocktwits_Streaming`, `Reddit_Streaming`, `Facebook_Streaming`, `Xueqiu_Streaming`, `Eastmoney_Streaming`
  - Typically implemented via `download_streaming_stock()` or similar methods
  - Usually accepts a `pages` parameter to control volume

- **Date Range API**: Retrieves historical data within a specific date range
  - Used by: `Weibo_Date_Range`, `Twitter_Downloader`, `Finnhub_Sentiment`
  - Typically implemented via `download_date_range_stock()` or similar methods
  - Requires `start_date` and `end_date` parameters

### Authentication Requirements

Different platforms have different authentication requirements:

- **No Authentication**: `Stocktwits_Streaming`, `Reddit_Streaming`, `Eastmoney_Streaming`
- **API Keys**: `Finnhub_Sentiment` requires a Finnhub API token
- **Cookies**: `Weibo_Date_Range`, `Facebook_Streaming` require browser cookies
- **Session Management**: `Xueqiu_Streaming` handles its own session creation

### Proxy Support

All social media downloaders support proxy configuration through the config parameter:

```python
config = {
    "use_proxy": "us_free",  # or "china_free" for Chinese platforms
    "max_retry": 5,
    "proxy_pages": 2,
}
```

This helps avoid rate limiting and IP blocking when making multiple requests.

Sources: [README.md:132-231](), [finnlp/data_sources/social_media/eastmoney_streaming.py:1-42](), [finnlp/data_sources/social_media/xueqiu_streaming.py:1-67](), [finnlp/data_sources/social_media/facebook_streaming.py:1-103]()

## Output Data Structure

All social media downloaders store their results in a pandas DataFrame, accessible via either:
- The `dataframe` attribute (most downloaders)
- Specific attributes like `reddit` and `twitter` for the `Finnhub_Sentiment` class

While the exact columns vary by platform, common data elements include:

- Post content/body
- Creation timestamp
- User information
- Engagement metrics (likes, comments, shares)
- Platform-specific metadata

## Related Pages

- For news sources, see [News Data Sources](#2.1)
- For specific streaming social media platforms, see [Streaming Social Media](#2.2.1)
- For specific date range social media platforms, see [Date Range Social Media](#2.2.2)
- For company announcement data, see [Company Announcements](#2.3)

---

# Page: Company Announcements

# Company Announcements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/jupyter/Data_Sources_Company_Announcement.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_Company_Announcement.ipynb)
- [finnlp/data_sources/company_announcement/_base.py](finnlp/data_sources/company_announcement/_base.py)
- [finnlp/data_sources/company_announcement/sina.py](finnlp/data_sources/company_announcement/sina.py)
- [finnlp/data_sources/social_media/finnhub_sentiment.py](finnlp/data_sources/social_media/finnhub_sentiment.py)
- [finnlp/data_sources/social_media/twitter_date_range.py](finnlp/data_sources/social_media/twitter_date_range.py)
- [finnlp/data_sources/social_media/weibo_date_range.py](finnlp/data_sources/social_media/weibo_date_range.py)
- [test/Data_Sources_Company_Announcement.ipynb](test/Data_Sources_Company_Announcement.ipynb)

</details>



This document covers the Company Announcement data sources in FinNLP. Company announcements provide critical financial information directly from companies to investors and regulators, including regulatory filings, press releases, and earnings reports. The FinNLP framework supports retrieving announcement data from multiple sources across different markets.

For information about other data sources, see [Data Sources](#2), [News Data Sources](#2.1), or [Social Media Data Sources](#2.2).

## Overview

Company announcements are official statements issued by publicly traded companies that contain material information for investors. These announcements are essential for financial analysis, sentiment evaluation, and event-based trading strategies. The FinNLP framework provides structured access to company announcements from various regulatory bodies across different markets.

```mermaid
flowchart TD
    subgraph "Company_Announcement_Sources"
        SEC["SEC Announcements\n(US Market)"]
        JC["Juchao Announcements\n(Chinese Market)"]
        Sina["Sina Announcements\n(Chinese Market)"]
    end

    subgraph "User_Interface"
        API["download_date_range_stock()"]
    end

    subgraph "Data_Processing"
        ContentExtraction["Content Extraction"]
        PDFProcessing["PDF Processing"]
        Parsing["Data Parsing"]
    end

    User["FinNLP User"] --> API
    API --> SEC
    API --> JC
    API --> Sina
    
    SEC --> ContentExtraction
    JC --> PDFProcessing
    Sina --> Parsing
    
    ContentExtraction --> DataFrame["Pandas DataFrame"]
    PDFProcessing --> DataFrame
    Parsing --> DataFrame
    
    DataFrame --> Analytics["Financial Analytics"]
```

Sources: [finnlp/data_sources/company_announcement/_base.py:1-22](), [test/Data_Sources_Company_Announcement.ipynb:18-367]()

## Architecture

The Company Announcement subsystem follows a hierarchical class structure for consistent interfaces across different data sources. All company announcement downloaders inherit from a common base class and implement standardized methods for data retrieval.

```mermaid
classDiagram
    class FinNLP_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class Company_Announcement_Downloader {
        +download_date_range_all()
        +download_date_range_stock()
        +download_streaming_all()
        +download_streaming_stock()
        +clean_data()
    }
    
    class SEC_Announcement {
        +download_date_range_stock()
        +_get_entity_name()
        +_gather_one_page()
    }
    
    class Juchao_Announcement {
        +download_date_range_stock()
        +_get_orgid()
        +_get_pdfs()
    }
    
    class Sina_Announcement_Downloader {
        +download()
        +get_content()
        +clean_data()
    }
    
    FinNLP_Downloader <|-- Company_Announcement_Downloader
    Company_Announcement_Downloader <|-- SEC_Announcement
    Company_Announcement_Downloader <|-- Juchao_Announcement
    FinNLP_Downloader <|-- Sina_Announcement_Downloader
```

Sources: [finnlp/data_sources/company_announcement/_base.py:1-22](), [finnlp/data_sources/company_announcement/sina.py:1-87]()

## Supported Markets and Data Sources

FinNLP currently supports company announcements from the following sources:

| Market | Data Source | Class Name | Description |
|--------|-------------|------------|-------------|
| US | SEC (Securities and Exchange Commission) | `SEC_Announcement` | Regulatory filings from US public companies |
| China | Juchao Announcements | `Juchao_Announcement` | Official disclosure platform for Chinese listed companies |
| China | Sina Finance | `Sina_Announcement_Downloader` | Financial announcements aggregated by Sina Finance |

Sources: [test/Data_Sources_Company_Announcement.ipynb:18-367](), [finnlp/data_sources/company_announcement/sina.py:1-87]()

## SEC Announcements

The SEC_Announcement class provides access to company filings submitted to the U.S. Securities and Exchange Commission. It supports retrieving various filing types like Form 4 (insider trading), 10-K (annual reports), 10-Q (quarterly reports), and 8-K (significant events).

### Usage

```python
from finnlp.data_sources.company_announcement.sec import SEC_Announcement

# Configuration with proxy settings for reliable data retrieval
config = {
    "use_proxy": "us_free",  # Use free US proxies
    "max_retry": 5,          # Maximum retry attempts
    "proxy_pages": 3         # Number of proxy pages to check
}

# Initialize the downloader
downloader = SEC_Announcement(config)

# Download SEC filings for Apple within a date range
downloader.download_date_range_stock(
    start_date="2020-01-01", 
    end_date="2020-06-01", 
    stock="AAPL"
)

# Access the data as a pandas DataFrame
sec_data = downloader.dataframe
```

### Data Structure

The SEC Announcements data includes the following key fields:

| Field | Description |
|-------|-------------|
| `_id` | Unique identifier for the filing |
| `file_date` | Date when the filing was submitted |
| `display_names` | Names of entities involved in the filing |
| `form` | Form type (e.g., 4, 10-K, 10-Q, 8-K) |
| `content` | Full text content of the filing |
| `ciks` | Central Index Keys identifying the entities |
| `adsh` | Accession number of the filing |
| `biz_locations` | Business locations of the reporting entities |

Sources: [test/Data_Sources_Company_Announcement.ipynb:18-213]()

## Juchao Announcements

The Juchao_Announcement class provides access to official company announcements from the China Securities Regulatory Commission's designated disclosure platform, CNINFO (also known as Juchao). This is the primary source for Chinese company disclosures.

### Usage

```python
from finnlp.data_sources.company_announcement.juchao import Juchao_Announcement

# Configuration with proxy settings for China-based access
config = {
    "use_proxy": "china_free",  # Use free Chinese proxies
    "max_retry": 5,             # Maximum retry attempts
    "proxy_pages": 3            # Number of proxy pages to check
}

# Initialize the downloader
downloader = Juchao_Announcement(config)

# Download announcements for a Chinese company (using stock code)
downloader.download_date_range_stock(
    start_date="2020-01-01", 
    end_date="2020-06-01", 
    stock="000001",          # Ping An Bank stock code
    get_content=True,        # Extract text content from PDFs
    delate_pdf=True          # Delete PDFs after extraction
)

# Access the data as a pandas DataFrame
juchao_data = downloader.dataframe
```

### Data Structure

The Juchao Announcements data includes the following key fields:

| Field | Description |
|-------|-------------|
| `secCode` | Stock code of the company |
| `secName` | Company name (in Chinese) |
| `announcementId` | Unique identifier for the announcement |
| `announcementTitle` | Title of the announcement (in Chinese) |
| `announcementTime` | Publication date |
| `shortTitle` | Short title of the announcement |
| `Content` | Full text content extracted from the PDF |
| `adjunctUrl` | URL to the PDF document |
| `adjunctType` | Type of the attachment (usually PDF) |

Sources: [test/Data_Sources_Company_Announcement.ipynb:367-747]()

## Sina Announcements

The Sina_Announcement_Downloader class provides access to company announcements aggregated by Sina Finance, which is a popular financial information platform in China. This class uses web scraping techniques to extract announcement data.

### Usage

```python
from finnlp.data_sources.company_announcement.sina import Sina_Announcement_Downloader

# Initialize the downloader (no special configuration needed)
downloader = Sina_Announcement_Downloader()

# Download announcements for a specific stock
# "all" retrieves announcements for all companies
sina_data = downloader.download(stock="600000", max_page=10)  # Shanghai Pudong Development Bank
```

### Data Structure

The Sina Announcements data includes the following key fields:

| Field | Description |
|-------|-------------|
| `date` | Publication date of the announcement |
| `headline` | Title of the announcement |
| `url` | URL to the announcement page |
| `content` | Full text content of the announcement |

Sources: [finnlp/data_sources/company_announcement/sina.py:1-87]()

## Data Flow Process

The following diagram illustrates the data flow process when retrieving and processing company announcements using FinNLP:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Downloader as "Company_Announcement_Downloader"
    participant Proxy as "Proxy Manager"
    participant Source as "Data Source (SEC/Juchao/Sina)"
    participant Processor as "Content Processor"
    participant DataFrame as "Pandas DataFrame"
    
    User->>Downloader: download_date_range_stock(start_date, end_date, stock)
    Downloader->>Proxy: _get_proxy()
    Proxy-->>Downloader: working_proxies
    
    loop For each data request
        Downloader->>Source: _request_get() with proxy
        Source-->>Downloader: raw_data
        
        alt SEC source
            Downloader->>Processor: _gather_one_page()
        else Juchao source
            Downloader->>Processor: _get_pdfs()
        else Sina source
            Downloader->>Processor: get_content()
        end
        
        Processor-->>Downloader: processed_content
        Downloader->>DataFrame: append data
    end
    
    Downloader->>User: Return DataFrame
```

Sources: [test/Data_Sources_Company_Announcement.ipynb:22-78](), [test/Data_Sources_Company_Announcement.ipynb:378-453](), [finnlp/data_sources/company_announcement/sina.py:12-57]()

## Integration with Other Data Sources

Company announcements can be combined with other data sources in FinNLP for comprehensive financial analysis. This integration enables the development of more sophisticated financial NLP applications.

```mermaid
flowchart LR
    subgraph "FinNLP_Data_Sources"
        News["News Sources\n(See News Data Sources)"]
        Social["Social Media\n(See Social Media Data Sources)"]
        Company["Company Announcements"]
        Trends["Trends\n(See Trends)"]
    end
    
    subgraph "Company_Announcements"
        SEC["SEC_Announcement"]
        Juchao["Juchao_Announcement"]
        Sina["Sina_Announcement_Downloader"]
    end
    
    subgraph "Analysis_Pipelines"
        Sentiment["Sentiment Analysis"]
        EventExtraction["Event Extraction"]
        RelationshipMapping["Relationship Mapping"]
    end
    
    News --> Sentiment
    Social --> Sentiment
    Company --> Sentiment
    
    Company --> EventExtraction
    News --> EventExtraction
    
    Company --> RelationshipMapping
    Social --> RelationshipMapping
    
    Company --- SEC
    Company --- Juchao
    Company --- Sina
    
    Sentiment --> Trading["Trading Signals"]
    EventExtraction --> Risk["Risk Assessment"]
    RelationshipMapping --> Network["Network Analysis"]
```

Sources: [test/Data_Sources_Company_Announcement.ipynb:1-784]()

## Proxy Configuration

Both SEC and Juchao downloaders use proxy configuration to avoid IP blocking and rate limiting. The proxy system is an important component for reliable data collection.

### Proxy Configuration Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `use_proxy` | Type of proxy to use | `"us_free"`, `"china_free"` |
| `max_retry` | Maximum number of retry attempts | `5` |
| `proxy_pages` | Number of proxy pages to check | `3` |

Sources: [test/Data_Sources_Company_Announcement.ipynb:35-43](), [test/Data_Sources_Company_Announcement.ipynb:390-397]()

## Limitations and Best Practices

When working with company announcement data sources, consider the following best practices:

1. **Proxy Usage**: Always configure proxies for reliable data retrieval, especially for international sources.
2. **Rate Limiting**: Implement appropriate delays between requests to avoid being blocked.
3. **Error Handling**: The downloaders may encounter network issues or changes in website structure; implement robust error handling.
4. **Data Validation**: Verify the completeness and accuracy of downloaded data before analysis.
5. **Language Processing**: Be aware that Chinese announcements (Juchao, Sina) will require Chinese language processing capabilities.

Sources: [test/Data_Sources_Company_Announcement.ipynb:404-419]()

## Related Pages

- For detailed information about SEC filings, see [SEC Filings](#2.3.1)
- For detailed information about Juchao announcements, see [Juchao Announcements](#2.3.2)
- For information about other data sources, see [Data Sources](#2)

---

# Page: SEC Filings

# SEC Filings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb)
- [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb)
- [finnlp/data_sources/earning_calls/__init__.py](finnlp/data_sources/earning_calls/__init__.py)
- [finnlp/data_sources/earning_calls/main.py](finnlp/data_sources/earning_calls/main.py)
- [finnlp/data_sources/earning_calls/utils.py](finnlp/data_sources/earning_calls/utils.py)
- [finnlp/data_sources/sec_filings/README.md](finnlp/data_sources/sec_filings/README.md)
- [finnlp/data_sources/sec_filings/__init__.py](finnlp/data_sources/sec_filings/__init__.py)
- [finnlp/data_sources/sec_filings/main.py](finnlp/data_sources/sec_filings/main.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/api/__init__.py](finnlp/data_sources/sec_filings/prepline_sec_filings/api/__init__.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/api/app.py](finnlp/data_sources/sec_filings/prepline_sec_filings/api/app.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/api/section.py](finnlp/data_sources/sec_filings/prepline_sec_filings/api/section.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/fetch.py](finnlp/data_sources/sec_filings/prepline_sec_filings/fetch.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/sec_document.py](finnlp/data_sources/sec_filings/prepline_sec_filings/sec_document.py)
- [finnlp/data_sources/sec_filings/prepline_sec_filings/sections.py](finnlp/data_sources/sec_filings/prepline_sec_filings/sections.py)
- [finnlp/data_sources/sec_filings/sec_filings.py](finnlp/data_sources/sec_filings/sec_filings.py)

</details>



The SEC Filings component in FinNLP provides functionality to download and process Securities and Exchange Commission (SEC) filings for U.S. companies. This module focuses specifically on retrieving, parsing, and organizing filing documents such as 10-K (annual reports) and 10-Q (quarterly reports), which contain valuable financial information that can be used for analysis and modeling.

## Overview

The SEC Filings module allows users to:
- Download SEC filing documents by ticker symbol
- Process and extract text from filing sections
- Save structured data in JSON format for further analysis
- Utilize parallel processing for efficient retrieval of multiple filings

This component is part of the larger Company Announcement Downloader subsystem within FinNLP and serves as a crucial data source for analyzing U.S. market companies' official disclosures.

## System Architecture

### SEC Filings System Diagram

```mermaid
flowchart TD
    User["API User"] --> |"Provides tickers, amount,\nfiling_type, etc."| SECFilingsLoader
    
    subgraph "SEC Filings Component"
        SECFilingsLoader["SECFilingsLoader"] --> |"Creates extractor\nwith parameters"| SECExtractor["SECExtractor"]
        SECFilingsLoader --> |"Manages parallel processing"| ThreadPool["ThreadPool Executor"]
        ThreadPool --> |"Processes by ticker"| ProcessPool["ProcessPool Executor"]
        ProcessPool --> |"Processes by year"| SECExtractor
        SECExtractor --> |"Gets accession numbers"| AccessionNumbers["get_accession_numbers()"]
        SECExtractor --> |"Gets text from URL"| GetText["get_text_from_url()"]
        SECExtractor --> |"Extracts sections"| PipelineAPI["pipeline_api()"]
    end
    
    subgraph "External Systems"
        SECExtractor --> |"API requests"| SECEDGAR["SEC EDGAR Archives"]
        SECExtractor --> |"Uses"| SECDocument["SECDocument\nParser"]
    end
    
    subgraph "Storage"
        SECFilingsLoader --> |"Writes JSON files"| FileSystem["File System\n(Organized by ticker/year)"]
    end
```

Sources: [finnlp/data_sources/sec_filings/main.py:9-99](), [finnlp/data_sources/sec_filings/sec_filings.py:42-296]()

### Data Flow Diagram

```mermaid
flowchart LR
    User([User]) --> |"Initialize"| Loader["SECFilingsLoader"]
    
    Loader --> |"1. load_data()"| GetAccNum["Get Accession Numbers"]
    GetAccNum --> |"2. For each ticker"| DownloadFiles["Download Files"]
    DownloadFiles --> |"3. Extract text\nfrom filings"| ParseSections["Parse Sections"]
    ParseSections --> |"4. Process sections\nby document type"| Structure["Structure Data"]
    Structure --> |"5. Save as JSON"| Storage[("JSON Files\nTicker/Year/Type")]
    
    subgraph "Parallel Processing"
        Thread["Thread Pool\n(Ticker Level)"]
        Process["Process Pool\n(Year Level)"]
    end
    
    Loader --> Thread
    Thread --> Process
    Process --> DownloadFiles
```

Sources: [finnlp/data_sources/sec_filings/main.py:40-99](), [finnlp/data_sources/sec_filings/sec_filings.py:119-213]()

## Usage

The SEC Filings module is designed to be simple to use. Here's how to get started:

1. Import the `SECFilingsLoader` class
2. Initialize it with appropriate parameters
3. Call the `load_data()` method to download and process filings

```python
from finnlp.data_sources.sec_filings import SECFilingsLoader

# Initialize the loader
sec_data = SECFilingsLoader(
    ['AAPL'],  # List of ticker symbols
    1,         # Number of documents to download
    '10-K',    # Filing type ('10-K' or '10-Q')
    include_amends=True,  # Whether to include amended filings
    num_workers=1         # Number of workers for parallel processing
)

# Download and process filings
sec_data.load_data()
```

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb:30-79]()

## Key Parameters

The `SECFilingsLoader` accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `tickers` | List[str] | List of valid ticker symbols | Required |
| `amount` | int | Number of documents to download | Required |
| `filing_type` | str | Type of filing ('10-K' or '10-Q') | '10-K' |
| `num_workers` | int | Number of workers for parallel processing | 2 |
| `include_amends` | bool | Whether to include amended filings | False |
| `folder_name` | str | Directory to store downloaded files | 'data' |

Sources: [finnlp/data_sources/sec_filings/main.py:15-23](), [finnlp/data_sources/sec_filings/README.md:13-19]()

## Output Structure

The SEC Filings module saves downloaded filings in a directory structure organized by ticker symbol and year. For 10-K filings, the structure is:

```
- data/
  - AAPL/
    - 2018/
      - 10-K.json
    - 2019/
      - 10-K.json
    - ...
  - GOOGL/
    - ...
```

For 10-Q filings, the structure includes the quarter information:

```
- data/
  - AAPL/
    - 2023/
      - 10-Q_03.json  # Q1 (March)
      - 10-Q_06.json  # Q2 (June)
      - 10-Q_09.json  # Q3 (September)
    - ...
```

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb:85-140](), [finnlp/data_sources/sec_filings/main.py:74-97]()

## JSON File Structure

Each JSON file contains the following key information:

```json
{
  "year": "2023",
  "ticker": "AAPL",
  "all_texts": {
    "BUSINESS": "Full text of business section...",
    "RISK_FACTORS": "Full text of risk factors section...",
    "MANAGEMENT_DISCUSSION": "Full text of MD&A section..."
    // Other sections...
  },
  "filing_type": "10-K"
}
```

The `all_texts` field contains different sections of the filing, which are extracted and organized according to the standard SEC filing structure.

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb:157-170]()

## Internal Implementation

### Class Hierarchy

```mermaid
classDiagram
    class SECFilingsLoader {
        +tickers: List[str]
        +amount: int
        +filing_type: str
        +num_workers: int
        +include_amends: bool
        +folder_name: str
        +__init__(tickers, amount, filing_type, num_workers, include_amends, folder_name)
        +multiprocess_run(tic)
        +load_data()
    }
    
    class SECExtractor {
        +tickers: List[str]
        +amount: int
        +filing_type: str
        +start_date: str
        +end_date: str
        +sections: List[str]
        +include_amends: bool
        +__init__(tickers, amount, filing_type, start_date, end_date, sections, include_amends)
        +get_accession_numbers(tic)
        +get_year(filing_details)
        +get_all_text(section, all_narratives)
        +get_text_from_url(url)
        +pipeline_api(text, m_section, m_section_regex)
        +get_filing(url, company, email)
        +_get_session(company, email)
    }
    
    class SECDocument {
        +filing_type: str
        +get_table_of_contents()
        +get_section_narrative(section)
        +get_section_narrative_no_toc(section)
        +get_risk_narrative()
    }
    
    SECFilingsLoader --> SECExtractor : uses
    SECExtractor --> SECDocument : uses for parsing
```

Sources: [finnlp/data_sources/sec_filings/main.py:9-99](), [finnlp/data_sources/sec_filings/sec_filings.py:42-296](), [finnlp/data_sources/sec_filings/prepline_sec_filings/sec_document.py:62-264]()

### Parallel Processing Strategy

The SEC Filings module implements a two-level parallel processing strategy:

1. **Thread-level parallelism**: Processes different ticker symbols concurrently using Python's `ThreadPoolExecutor`
2. **Process-level parallelism**: For each ticker, processes different years/documents concurrently using Python's `ProcessPoolExecutor`

This approach maximizes efficiency when downloading multiple filings for multiple companies.

```python
# Thread level (ticker level)
with concurrent.futures.ThreadPoolExecutor(max_workers=thread_workers) as executor:
    results = executor.map(self.multiprocess_run, self.tickers)

# Process level (year/document level)
with concurrent.futures.ProcessPoolExecutor(max_workers=self.num_workers) as executor:
    results = executor.map(self.se.get_text_from_url, field_urls)
```

Sources: [finnlp/data_sources/sec_filings/main.py:41-54](), [finnlp/data_sources/sec_filings/main.py:67-73]()

## Section Extraction

The SEC Filings module uses a sophisticated approach to extract meaningful sections from SEC filings:

```mermaid
flowchart TD
    Filing["Raw SEC Filing"] --> SECDocument["SECDocument Class"]
    SECDocument --> TOC["Extract Table of Contents"]
    SECDocument --> Sections["Identify Section Patterns"]
    TOC --> |"Map TOC entries to sections"| Extraction["Extract Section Content"]
    Sections --> |"Use regex patterns"| Extraction
    Extraction --> |"Clean and format"| Output["Structured Text by Section"]
    
    subgraph "Section Types"
        BUSINESS["BUSINESS"]
        RISK["RISK_FACTORS"]
        MD["MANAGEMENT_DISCUSSION"]
        FS["FINANCIAL_STATEMENTS"]
        OTHER["Other Sections..."]
    end
    
    Output --> BUSINESS
    Output --> RISK
    Output --> MD
    Output --> FS
    Output --> OTHER
```

The system uses the `SECSection` enum which defines regex patterns for identifying different sections in SEC filings. These include standard sections like "BUSINESS", "RISK_FACTORS", "MANAGEMENT_DISCUSSION", etc.

Sources: [finnlp/data_sources/sec_filings/prepline_sec_filings/sections.py:7-62](), [finnlp/data_sources/sec_filings/prepline_sec_filings/sec_document.py:135-244]()

## Rate Limiting and Compliance

The SEC Filings module implements rate limiting to comply with SEC EDGAR's access guidelines:

```python
@sleep_and_retry
@limits(calls=10, period=1)
def get_filing(self, url: str, company: str, email: str) -> str:
    """Fetches the specified filing from the SEC EDGAR Archives. Conforms to the rate
    limits specified on the SEC website.
    ref: https://www.sec.gov/os/accessing-edgar-data"""
    session = self._get_session(company, email)
    response = session.get(url)
    response.raise_for_status()
    return response.text
```

The module ensures that no more than 10 requests are made per second to the SEC EDGAR service, in compliance with their guidelines. It also includes proper user agent headers with organization and email information.

Sources: [finnlp/data_sources/sec_filings/sec_filings.py:266-296](), [finnlp/data_sources/sec_filings/prepline_sec_filings/fetch.py:50-59]()

## Limitations and Considerations

1. **Currently Supported Filing Types**: Only 10-K (annual reports) and 10-Q (quarterly reports) are supported.
2. **Rate Limits**: SEC EDGAR has rate limits that may affect large-scale downloading.
3. **Document Structure Variability**: SEC filings can vary in structure, which may affect section extraction in some cases.
4. **Resource Intensive**: Downloading and processing multiple filings can be resource-intensive, especially for memory.

## Example: Reading Downloaded Data

After downloading SEC filings, you can read the data as follows:

```python
import json

# Read a specific filing
with open('data/AAPL/2023/10-K.json', 'r') as f:
  data = json.load(f)

# Access specific sections
business_section = data['all_texts']['BUSINESS']
risk_factors = data['all_texts']['RISK_FACTORS']
```

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb:156-161]()

## Integration with Other FinNLP Components

The SEC Filings component is part of the larger FinNLP ecosystem and can be used in conjunction with other components:

- **Language Models**: The extracted text can be fed into language models for financial text analysis
- **Sentiment Analysis**: Analyze sentiment in different sections of filings
- **Named Entity Recognition**: Extract companies, products, and other entities mentioned in filings
- **Embeddings**: Create embeddings of filing sections for similarity analysis or clustering

This component serves as a valuable data source for various financial NLP applications that require access to official company disclosures.

---

# Page: Juchao Announcements

# Juchao Announcements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FinNLP/docs/jupyter/Data_Sources_Company_Announcement.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_Company_Announcement.ipynb)
- [finnlp/data_sources/company_announcement/juchao.py](finnlp/data_sources/company_announcement/juchao.py)
- [finnlp/data_sources/company_announcement/sina.py](finnlp/data_sources/company_announcement/sina.py)
- [test/Data_Sources_Company_Announcement.ipynb](test/Data_Sources_Company_Announcement.ipynb)
- [test/Data_Sources_Finnhub_Sentiment.ipynb](test/Data_Sources_Finnhub_Sentiment.ipynb)

</details>



## Purpose and Overview

The Juchao Announcements module provides access to company announcements from the China Securities Regulatory Commission's official disclosure platform "Juchao Information Disclosure" (巨潮信息披露). It enables users to download, process, and extract content from corporate announcements filed by Chinese publicly traded companies. This module is part of the FinNLP's Company Announcement data sources, specifically serving the Chinese stock market. For SEC filings (US market), refer to [SEC Filings](#2.3.1).

Sources: [README.md:270-303](), [finnlp/data_sources/company_announcement/juchao.py:1-12]()

## System Architecture

### Class Hierarchy

```mermaid
classDiagram
    class Company_Announcement_Downloader {
        +_request_get()
        +_request_post()
        +_get_proxy()
    }
    
    class Juchao_Announcement {
        -dataframe: DataFrame
        +__init__(args)
        +download_date_range_stock(start_date, end_date, stock, max_page, searchkey, get_content, save_dir, delate_pdf)
        -_get_open_page(start_date, end_date, stock, page, searchkey)
        -_process_data(res)
        -_get_pdfs(x, save_dir, delate_pdf, pbar)
        -_get_orgid()
    }
    
    Company_Announcement_Downloader <|-- Juchao_Announcement
```

The `Juchao_Announcement` class inherits from the base `Company_Announcement_Downloader` class, which provides common functionality for downloading company announcements, such as making HTTP requests and managing proxy connections.

Sources: [finnlp/data_sources/company_announcement/juchao.py:1-2](), [finnlp/data_sources/company_announcement/juchao.py:11-15]()

### Data Flow Process

```mermaid
flowchart LR
    subgraph User["User Application"]
        config["Config Parameters"]
        call["download_date_range_stock()"]
        result["Processed DataFrame"]
    end
    
    subgraph Juchao_Announcement["Juchao_Announcement Class"]
        get_orgid["_get_orgid()"]
        get_page["_get_open_page()"]
        process["_process_data()"]
        get_pdfs["_get_pdfs()"]
    end
    
    subgraph External["External Systems"]
        juchaoAPI["Juchao API"]
        pdfFiles["PDF Documents"]
    end
    
    config --> call
    call --> get_orgid
    get_orgid --> get_page
    get_page --> juchaoAPI
    juchaoAPI --> process
    process --> result
    
    get_page --> pdfFiles
    pdfFiles --> get_pdfs
    get_pdfs --> result
```

This diagram illustrates the flow of data through the Juchao Announcements system, from the initial user configuration to the final processed DataFrame.

Sources: [finnlp/data_sources/company_announcement/juchao.py:17-54]()

## Implementation Details

### Key Methods

1. **download_date_range_stock**: The main method for downloading announcements. It accepts parameters for date range, stock code, and content retrieval options.

2. **_get_orgid**: Retrieves the organization ID mapping from stock codes, which is required for API calls.

3. **_get_open_page**: Makes API requests to retrieve announcement metadata for a specific page.

4. **_process_data**: Processes the JSON response from the API into a pandas DataFrame.

5. **_get_pdfs**: Downloads and extracts text content from PDF announcements.

Sources: [finnlp/data_sources/company_announcement/juchao.py:17-138]()

### Data Retrieval Process

The Juchao Announcements downloader follows a multi-step process:

1. First, it obtains organization IDs for stock codes
2. Retrieves announcement metadata from the first page
3. Iteratively requests additional pages based on pagination info
4. Optionally downloads and extracts text from PDF files
5. Processes all data into a structured DataFrame

The system uses a proxy rotation mechanism to avoid rate limiting when making multiple requests to the Juchao API.

Sources: [finnlp/data_sources/company_announcement/juchao.py:17-54](), [finnlp/data_sources/company_announcement/juchao.py:90-129]()

### PDF Content Extraction

When `get_content` is set to `True`, the system downloads PDF files for each announcement and extracts their text content using the PyPDF2 library. This process:

1. Obtains the PDF URL from the announcement metadata
2. Downloads the PDF file using proxies if configured
3. Uses PyPDF2 to extract text content
4. Optionally deletes the PDF file after extraction
5. Adds the extracted content to the DataFrame

Sources: [finnlp/data_sources/company_announcement/juchao.py:90-129]()

## Usage Guide

### Basic Example

```python
from finnlp.data_sources.company_announcement.juchao import Juchao_Announcement

# Configuration
start_date = "2020-01-01"
end_date = "2020-06-01"
stock = "000001"  # Ping An Bank
config = {
    "use_proxy": "china_free",  # Use free Chinese proxies
    "max_retry": 5,             # Maximum retry attempts
    "proxy_pages": 3,           # Number of proxy pages to fetch
}

# Initialize and download
downloader = Juchao_Announcement(config)
downloader.download_date_range_stock(
    start_date, 
    end_date, 
    stock=stock, 
    get_content=True,  # Extract text from PDFs
    delate_pdf=True    # Delete PDFs after extraction
)

# Access the results
df = downloader.dataframe
selected_columns = ["announcementTime", "shortTitle", "Content"]
result = df[selected_columns].head(10)
```

Sources: [README.md:273-302](), [test/Data_Sources_Company_Announcement.ipynb:380-397](), [test/Data_Sources_Company_Announcement.ipynb:451-452]()

### Configuration Options

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| use_proxy | Proxy strategy to use | "china_free", None |
| max_retry | Maximum retry attempts for failed requests | 5, 10 |
| proxy_pages | Number of proxy pages to fetch | 3, 5 |

### Method Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| start_date | str | Beginning date for announcements (YYYY-MM-DD) | Required |
| end_date | str | End date for announcements (YYYY-MM-DD) | Required |
| stock | str | Stock code (e.g., "000001") | "000001" |
| max_page | int | Maximum number of pages to retrieve | 100 |
| searchkey | str | Keyword to filter announcements | "" |
| get_content | bool | Whether to extract text from PDFs | False |
| save_dir | str | Directory to save PDFs | "./tmp/" |
| delate_pdf | bool | Whether to delete PDFs after extraction | False |

Sources: [finnlp/data_sources/company_announcement/juchao.py:17](), [test/Data_Sources_Company_Announcement.ipynb:390-397]()

## Output Data Format

The system returns a pandas DataFrame with the following key columns:

| Column | Description | Example |
|--------|-------------|---------|
| announcementTime | Publication date/time | 2020-05-27 |
| secCode | Stock code | 000001 |
| secName | Stock name | 平安银行 (Ping An Bank) |
| announcementTitle | Full announcement title | 关于2020年第一期小型微型企业贷款专项金融债券发行完毕的公告 |
| shortTitle | Short announcement title | 关于2020年第一期小型微型企业贷款专项金融债券发行完毕的公告 |
| adjunctUrl | PDF file URL path | finalpage/2020-05-27/1207862647.PDF |
| PDF_path | Local path or status of PDF | "removed" (if deleted) |
| Content | Extracted text content | 证券代码：000001 证券简称：平安银行... |

Sources: [test/Data_Sources_Company_Announcement.ipynb:592-593](), [test/Data_Sources_Company_Announcement.ipynb:622-745]()

## API Implementation Details

### HTTP Request Details

The downloader makes POST requests to the Juchao API endpoint with specific parameters:

```
URL: http://www.cninfo.com.cn/new/hisAnnouncement/query
Method: POST
Headers:
  - Referer: http://www.cninfo.com.cn/new/commonUrl/pageOfSearch?url=disclosure/list/search&lastPage=index
  - User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36
Parameters:
  - pageNum: Current page number
  - pageSize: Number of items per page (30)
  - column: Market (szse for Shenzhen Stock Exchange)
  - tabName: fulltext
  - stock: Stock code and organization ID
  - searchkey: Optional keyword filter
  - seDate: Date range in format "YYYY-MM-DD~YYYY-MM-DD"
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:55-82]()

### Organization ID Retrieval

Before querying announcements, the system retrieves a mapping of stock codes to organization IDs from the Juchao API. This mapping is necessary for constructing the stock parameter in subsequent API requests:

```python
def _get_orgid(self):
    org_dict = {}
    org_json = self._request_get("http://www.cninfo.com.cn/new/data/szse_stock.json").json()["stockList"]

    for i in range(len(org_json)):
        org_dict[org_json[i]["code"]] = org_json[i]["orgId"]

    return org_dict
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:131-138]()

## Handling PDF Documents

### PDF Processing Pipeline

```mermaid
flowchart TD
    A["Get PDF URL from metadata"] --> B["Download PDF file"]
    B --> C["Open PDF with PyPDF2"]
    C --> D["Extract text from each page"]
    D --> E["Concatenate all page text"]
    E --> F["Add to DataFrame"]
    
    subgraph "Optional cleanup"
        F --> G{"delate_pdf=True?"}
        G -->|Yes| H["Delete PDF file"]
        G -->|No| I["Keep PDF file"]
    end
```

Sources: [finnlp/data_sources/company_announcement/juchao.py:90-129]()

### PDF Text Extraction

The system uses PyPDF2 to extract text from PDF files:

```python
with open(file_path, "rb") as filehandle:
    pdf = PdfReader(filehandle)
    text_all = ""
    for page in pdf.pages:
        text = page.extract_text()
        text = "".join(text.split("\n"))
        text_all += text
```

This process removes newline characters to create cleaner text output, though it may affect the readability of structured content like tables.

Sources: [finnlp/data_sources/company_announcement/juchao.py:116-123]()

## Error Handling and Limitations

1. **Rate Limiting**: The system uses proxies to avoid rate limiting by the Juchao API, but may still face issues with frequent requests.

2. **PDF Processing**: Text extraction from PDFs may not perfectly preserve formatting, especially for complex documents with tables or charts.

3. **Language Support**: The content is primarily in Chinese, so appropriate text encoding and font support is necessary for display.

4. **Market Coverage**: Limited to Chinese companies listed on Chinese stock exchanges.

Sources: [finnlp/data_sources/company_announcement/juchao.py:56-82](), [README.md:335-339]()

---

# Page: Trends

# Trends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/social_media/_base.py](finnlp/data_sources/social_media/_base.py)
- [finnlp/data_sources/trends/_base.py](finnlp/data_sources/trends/_base.py)
- [finnlp/data_sources/trends/google.py](finnlp/data_sources/trends/google.py)

</details>



## Purpose and Scope

This document covers the Trends data sources in FinNLP, which provide time-series data regarding search popularity and interest in financial entities like companies, products, or market terms. Trend data serves as a valuable proxy for public interest and can be a leading indicator of market movements. This page focuses on the supported trend data sources (Google Trends and Baidu Index) and their implementation within the FinNLP framework.

For information about other data sources, see [Data Sources](#2), [News Data Sources](#2.1), [Social Media Data Sources](#2.2), or [Company Announcements](#2.3).

## Architecture Overview

The Trends component fits into the broader FinNLP architecture as one of the core data sources, providing a unique perspective on public interest in financial entities over time.

```mermaid
flowchart TD
    subgraph "FinNLP_Data_Sources"
        News["News Sources"]
        Social["Social Media"]
        Company["Company Announcements"]
        Trends["Trends Component"]
    end
    
    subgraph "Trends_Implementations"
        Trends --> GT["Google_Trends"]
        Trends --> BI["Baidu_Index"]
    end
    
    Trends_Implementations --> DataProcessing["Data Processing"]
    DataProcessing --> LLM["Language Models"]
    LLM --> Applications["Financial Applications"]
```

Sources: [finnlp/data_sources/trends/_base.py:1-16](), [finnlp/data_sources/trends/google.py:1-17]()

## Trend_Downloader Base Class

The `Trend_Downloader` class serves as the base class for all trend data sources in FinNLP. It defines the common interface and functionality that specific trend data source implementations should provide.

```mermaid
classDiagram
    class Trend_Downloader {
        +__init__(args: dict)
        +download(start_date, end_date, stock)
        +clean_data()
        +gather_one_day(date, stock, delay)
        +transfer_standard_date_to_nonstandard(date)
    }
    
    Trend_Downloader <|-- Google_Trends
    Trend_Downloader <|-- Baidu_Index
    
    class Google_Trends {
        +pytrends: TrendReq
        +__init__(args: dict)
        +download(start_date, end_date, stock)
    }
    
    class Baidu_Index {
        +__init__(args: dict)
        +download(start_date, end_date, stock)
    }
```

The base class defines these key methods:

| Method | Purpose |
|--------|---------|
| `download` | Retrieves trend data for a specified date range and financial entity |
| `clean_data` | Performs data cleaning and preprocessing |
| `gather_one_day` | Collects trend data for a single day |
| `transfer_standard_date_to_nonstandard` | Converts between date formats as needed |

Sources: [finnlp/data_sources/trends/_base.py:1-16]()

## Google Trends Implementation

The `Google_Trends` class implements the interface for accessing Google Trends data. It utilizes the `pytrends` library to interact with Google's Trends API.

```mermaid
flowchart LR
    User["User Code"] --> GT["Google_Trends"]
    GT --> PT["pytrends.TrendReq"]
    PT --> GTApi["Google Trends API"]
    GTApi --> RawData["Raw Interest Data"]
    RawData --> GT
    GT --> CleanData["Processed DataFrame"]
```

### Implementation Details

The `Google_Trends` class initialization establishes a connection to the Google Trends service:

```python
def __init__(self, args = {}):
    # https://github.com/GeneralMills/pytrends
    self.pytrends = TrendReq(hl='en-US', tz=360)
```

The `download` method builds and executes a query to retrieve time-series interest data:

```python
def download(self, start_date, end_date, stock = 'apple'):
    self.date_list = pd.date_range(start_date, end_date)
    timeframe = [f"{start_date} {end_date}"]
    kw_list = [stock]
    self.pytrends.build_payload(kw_list=kw_list, timeframe=timeframe)
    res = self.pytrends.interest_over_time()
    return res
```

### Data Format

The Google Trends implementation returns a pandas DataFrame with:
- Date as the index
- Interest values (0-100) for the specified keyword
- Columns named after the search terms

Sources: [finnlp/data_sources/trends/google.py:1-17]()

## Baidu Index

While not explicitly visible in the provided files, the system architecture indicates support for Baidu Index as a trend data source. Baidu Index provides search popularity data for the Chinese market, similar to Google Trends for global markets.

Baidu Index likely follows a similar implementation pattern to Google Trends, implementing the `Trend_Downloader` interface with specific adaptations for Baidu's API requirements and data format.

## Usage Patterns

The typical usage pattern for trend data sources in FinNLP is as follows:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trend as "Trend_Downloader Implementation"
    participant API as "External API"
    
    User->>Trend: Initialize(args)
    User->>Trend: download(start_date, end_date, stock)
    Trend->>API: Query for trend data
    API-->>Trend: Raw trend data
    Trend->>Trend: Process data
    Trend-->>User: Return DataFrame
```

### Example Usage

```python
# For Google Trends
from finnlp.data_sources.trends.google import Google_Trends

# Initialize the downloader
gt = Google_Trends()

# Download trend data for a specific company
trend_data = gt.download(
    start_date="2023-01-01", 
    end_date="2023-01-31", 
    stock="AAPL"
)

# Analyze or visualize the data
print(trend_data.head())
```

## Integration with FinNLP Ecosystem

Trend data serves as a valuable complement to other financial data sources in the FinNLP ecosystem:

```mermaid
flowchart TD
    subgraph "Data_Sources"
        News["News Sources"]
        Social["Social Media"]
        Company["Company Announcements"]
        Trends["Trend Data"]
    end
    
    subgraph "Data_Processing"
        Cleaning["Data Cleaning"]
        Sentiment["Sentiment Analysis"]
        Feature["Feature Engineering"]
    end
    
    subgraph "Applications"
        Trading["Trading Signals"]
        Analysis["Market Analysis"]
        Research["Financial Research"]
    end
    
    Trends --> Cleaning
    Trends --> Feature
    News --> Cleaning
    Social --> Cleaning
    Company --> Cleaning
    
    Cleaning --> Sentiment
    Cleaning --> Feature
    
    Sentiment --> Trading
    Feature --> Trading
    Feature --> Analysis
    Sentiment --> Research
```

### Key Use Cases for Trend Data

| Use Case | Description |
|----------|-------------|
| Market Sentiment | Gauge public interest and sentiment around financial entities |
| Anomaly Detection | Identify unusual spikes in search interest that may indicate market-moving events |
| Correlation Analysis | Study relationships between search interest and stock price movements |
| Predictive Modeling | Use trend data as features in predictive financial models |

Sources: [finnlp/data_sources/trends/_base.py:1-16](), [finnlp/data_sources/trends/google.py:1-17]()

## Limitations and Considerations

When working with trend data sources, consider these important factors:

1. **Data Normalization**: Both Google Trends and Baidu Index provide relative (not absolute) interest values
2. **API Rate Limits**: External API services may impose query limitations
3. **Regional Differences**: Google Trends and Baidu Index cover different geographical regions and user bases
4. **Temporal Resolution**: Data granularity varies based on the timeframe requested

## Summary

The Trends component of FinNLP provides access to valuable time-series data about public interest in financial entities. Through implementations like `Google_Trends` and Baidu Index, users can incorporate this unique dataset into their financial analysis workflows, complementing traditional financial data with insights about public attention and interest.

---

# Page: Earning Calls

# Earning Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb)
- [docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb](docs/FinNLP/docs/jupyter/Data_Sources_SEC_Filings.ipynb)
- [finnlp/data_sources/earning_calls/__init__.py](finnlp/data_sources/earning_calls/__init__.py)
- [finnlp/data_sources/earning_calls/main.py](finnlp/data_sources/earning_calls/main.py)
- [finnlp/data_sources/earning_calls/utils.py](finnlp/data_sources/earning_calls/utils.py)

</details>



## Purpose and Scope

This document describes the Earning Calls module in FinNLP, which provides access to company earning call transcripts. Earning calls are quarterly events where company executives present financial results to investors and analysts. These transcripts serve as valuable data sources for financial sentiment analysis, market prediction, and other NLP tasks in finance.

The Earning Calls module allows users to retrieve complete transcripts with speaker information for a specified company, year, and quarter.

Sources: [finnlp/data_sources/earning_calls/main.py:1-46](), [finnlp/data_sources/earning_calls/utils.py:1-59]()

## Architecture

The Earning Calls module is part of the Data Sources subsystem within FinNLP's architecture. It enables access to company earning call transcripts, which can be processed by other FinNLP components for sentiment analysis, entity recognition, and other NLP tasks.

### Earning Calls in FinNLP Architecture

```mermaid
flowchart TD
    subgraph "Data_Sources"
        News["News Downloader"]
        Social["Social Media Downloader"]
        Company["Company Announcement Downloader"]
        Trend["Trend Downloader"]
        Earning["EarningCallTranscripts"]
    end
    
    subgraph "Data_Engineering"
        Process["Text Processing"]
        Tokenize["Tokenization"]
        Prompt["Prompt Engineering"]
    end
    
    subgraph "LLMs"
        FineTune["Fine-tuned Models"]
        Pretrained["Pre-trained Models"]
        API["LLM APIs"]
    end
    
    subgraph "Applications"
        Sentiment["Sentiment Analysis"]
        Trading["Trading Signals"]
        Advisor["Robo Advisor"]
    end
    
    Earning --> Process
    Process --> FineTune
    Process --> Pretrained
    Process --> API
    FineTune --> Sentiment
    FineTune --> Trading
    FineTune --> Advisor
    Pretrained --> Sentiment
    Pretrained --> Trading
    Pretrained --> Advisor
    API --> Sentiment
    API --> Trading
    API --> Advisor
```

Sources: [finnlp/data_sources/earning_calls/__init__.py:1-2]()

### Module Structure

```mermaid
classDiagram
    class EarningCallTranscripts {
        +int year
        +str ticker
        +str quarter
        +__init__(year, ticker, quarter)
        +load_data()
    }
    
    class Utils {
        +correct_date(yr, dt)
        +extract_speakers(cont)
        +get_earning_transcripts(quarter, ticker, year)
    }
    
    EarningCallTranscripts --> Utils : uses
```

Sources: [finnlp/data_sources/earning_calls/main.py:10-46](), [finnlp/data_sources/earning_calls/utils.py:9-59]()

## Implementation Details

### EarningCallTranscripts Class

The main class for accessing earning call transcripts is `EarningCallTranscripts`. It takes three parameters:

- `year`: The fiscal year of the earnings call (integer)
- `ticker`: The stock ticker symbol (string)
- `quarter`: The fiscal quarter (string, must be one of "Q1", "Q2", "Q3", "Q4")

The class provides a `load_data()` method that returns the transcript and metadata.

```mermaid
sequenceDiagram
    participant User
    participant ECT as "EarningCallTranscripts"
    participant Utils as "Utility Functions"
    participant API as "External API"
    
    User->>ECT: Create instance(year, ticker, quarter)
    User->>ECT: load_data()
    ECT->>Utils: get_earning_transcripts(quarter, ticker, year)
    Utils->>API: HTTP request
    API-->>Utils: JSON response
    Utils->>Utils: extract_speakers(content)
    Utils->>Utils: correct_date(year, date)
    Utils-->>ECT: processed data
    ECT-->>User: transcript and metadata
```

Sources: [finnlp/data_sources/earning_calls/main.py:10-46](), [finnlp/data_sources/earning_calls/utils.py:39-59]()

### Data Flow and Processing

The module fetches data from an external API (`discountingcashflows.com`) and applies several processing steps:

1. Makes an HTTP request to the API with the ticker, quarter, and year
2. Extracts speaker names using regex pattern matching
3. Corrects the date if necessary
4. Structures the data into a dictionary with text and metadata

### Error Handling and Resilience

The module uses the `tenacity` library to implement a retry mechanism for API requests. If a request fails, it will automatically retry with exponential backoff:

- Waits between 1 and 5 seconds before retrying
- Stops after 2 attempts

Sources: [finnlp/data_sources/earning_calls/utils.py:1-7](), [finnlp/data_sources/earning_calls/utils.py:40-41]()

## Usage Example

Here's how to use the Earning Calls module to retrieve a transcript:

1. Import the `EarningCallTranscripts` class
2. Create an instance with the desired year, ticker, and quarter
3. Call the `load_data()` method

```python
from finnlp.data_sources.earning_calls import EarningCallTranscripts

# Get Apple's Q3 2023 earnings call transcript
loader = EarningCallTranscripts(2023, 'AAPL', 'Q3')
transcript_data = loader.load_data()

# Access the full transcript text
transcript_text = transcript_data['text']

# Access metadata
metadata = transcript_data['metadata']
speakers = metadata['speakers_list']
quarter = metadata['quarter']
date = metadata['date_time']
```

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb:15-42]()

## Output Format

The `load_data()` method returns a dictionary with two main keys:

1. `text`: The full transcript text (string)
2. `metadata`: A dictionary containing:
   - `ticker`: The stock ticker symbol
   - `quarter`: The fiscal quarter (e.g., "Q3")
   - `date_time`: The date and time of the earnings call
   - `speakers_list`: A list of all speakers in the transcript

Example output structure:

```
{
    'text': 'Operator: Good day, and welcome to the...',
    'metadata': {
        'ticker': 'AAPL',
        'quarter': 'Q3',
        'date_time': '2023-08-03 21:47:09',
        'speakers_list': ['Tim Cook', 'Luca Maestri', 'Operator', ...]
    }
}
```

Sources: [finnlp/data_sources/earning_calls/main.py:32-45](), [docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb:43-59]()

## Technical Architecture

### API Integration

```mermaid
flowchart LR
    subgraph "FinNLP_Client"
        ECT["EarningCallTranscripts"]
    end
    
    subgraph "Utility_Layer"
        Retry["@retry decorator"]
        GetTranscripts["get_earning_transcripts()"]
        Extract["extract_speakers()"]
        Correct["correct_date()"]
    end
    
    subgraph "External_API"
        Endpoint["discountingcashflows.com/api/transcript/{ticker}/{quarter}/{year}/"]
    end
    
    ECT --> GetTranscripts
    GetTranscripts --> Retry
    Retry --> Endpoint
    Endpoint --> GetTranscripts
    GetTranscripts --> Extract
    GetTranscripts --> Correct
    GetTranscripts --> ECT
```

Sources: [finnlp/data_sources/earning_calls/utils.py:39-59]()

### Data Transformation

```mermaid
flowchart TD
    API["API Response (JSON)"] --> Process["Process Response"]
    Process --> Extract["Extract Speakers (Regex)"]
    Process --> CorrectDate["Correct Date if Needed"]
    Extract --> Format["Format Output"]
    CorrectDate --> Format
    Format --> Result["Final Result: 
    {
        text: string,
        metadata: {
            ticker: string,
            quarter: string,
            date_time: string,
            speakers_list: string[]
        }
    }"]
```

Sources: [finnlp/data_sources/earning_calls/main.py:32-45](), [finnlp/data_sources/earning_calls/utils.py:9-38]()

## Example Content

Earning calls typically include:

1. **Opening remarks** by the operator
2. **Introduction** by an Investor Relations representative
3. **Management commentary** (CEO, CFO, etc.)
4. **Q&A session** with analysts
5. **Closing remarks**

The module preserves the full text with speaker identification, making it easy to segment by speaker or section for further analysis.

| Speaker Type | Role in Call | Example Analysis Use Case |
|--------------|--------------|---------------------------|
| CEO | Strategic vision, broad business performance | Sentiment about company direction |
| CFO | Financial details, guidance | Quantitative analysis, future outlook |
| Analysts | Questions about specific areas | Identify market concerns |
| Operator | Logistics, introductions | Session segmentation |

Sources: [docs/FinNLP/docs/jupyter/Data_Sources_EarningCalls.ipynb:61-73]()

## Related Modules

The Earning Calls module complements other data sources in FinNLP:

- For SEC Filings data, see [SEC Filings](#2.3.1)
- For company announcements, see [Company Announcements](#2.3)
- For news data, see [News Data Sources](#2.1)

Together, these provide a comprehensive view of company communications for financial analysis.

Sources: [finnlp/data_sources/earning_calls/__init__.py:1-2]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/_base.py](finnlp/data_sources/_base.py)
- [finnlp/data_sources/news/eastmoney_streaming.py](finnlp/data_sources/news/eastmoney_streaming.py)
- [finnlp/data_sources/news/sina_finance_date_range.py](finnlp/data_sources/news/sina_finance_date_range.py)
- [finnlp/utils/get_proxy.py](finnlp/utils/get_proxy.py)
- [markdowns/codes.md](markdowns/codes.md)

</details>



The Utilities module in FinNLP provides foundational infrastructure to support data acquisition from various financial sources. This module primarily focuses on proxy management and HTTP request handling to overcome rate limits, IP blocking, and geolocation restrictions when accessing financial data sources. These utilities work in conjunction with the data source classes to ensure reliable data retrieval from both US and Chinese financial markets.

For information about specific data sources that utilize these utilities, see [Data Sources](#2).

## Proxy Management System

The proxy management system enables FinNLP to reliably access various financial data sources by rotating IP addresses and managing connections. This is particularly important for high-volume data collection where rate limiting and IP blocking are common obstacles.

```mermaid
flowchart TD
    A["FinNLP_Downloader"] --> B["Proxy Management"]
    B --> C["Free Proxies"]
    B --> D["Paid Proxies (Kuaidaili)"]
    
    C --> E["China Proxies"]
    C --> F["US Proxies"]
    
    E --> G["get_china_free_proxy()"]
    F --> H["get_us_free_proxy()"]
    
    G --> I["check_china_ips()"]
    H --> J["check_us_ips()"]
    
    D --> K["Kuaidaili Class"]
    
    A --> L["HTTP Request Methods"]
    L --> M["_request_get()"]
    L --> N["_request_post()"]
    
    M --> O["Proxy Rotation"]
    N --> O
    O --> P["Retry Logic"]
```

Sources: [finnlp/utils/get_proxy.py:1-117](), [finnlp/data_sources/_base.py:1-81]()

### Free Proxy Collection

The system provides methods to collect and validate free proxies for both US and Chinese markets:

| Function | Purpose | Market | Validation |
|----------|---------|--------|------------|
| `get_china_free_proxy()` | Collects free proxies from Kuaidaili's public listing | China | Tests against Baidu.com |
| `get_us_free_proxy()` | Collects free proxies from openproxy.space | US/Global | Tests against Google.com |
| `check_china_ips()` | Validates proxies work for Chinese sites | China | - |
| `check_us_ips()` | Validates proxies work for US sites | US/Global | - |

Both proxy collection functions follow a similar process:
1. Fetch proxy listings from a source
2. Parse the listings to extract IP addresses and ports
3. Validate each proxy against a relevant test site
4. Return only working proxies

Sources: [finnlp/utils/get_proxy.py:8-104]()

### Paid Proxy Integration

For more reliable connections, FinNLP supports paid proxy services through the `Kuaidaili` class:

```mermaid
classDiagram
    class Kuaidaili {
        +tunnel: string
        +username: string
        +password: string
        +__init__(tunnel, username, password)
        +get_kuaidaili_tunnel_proxy()
    }
```

The `Kuaidaili` class provides authentication and integration with the paid Kuaidaili proxy service, returning properly formatted proxy configurations for HTTP requests.

Sources: [finnlp/utils/get_proxy.py:106-117]()

## HTTP Request Wrapper System

The `FinNLP_Downloader` class serves as the base class for all data downloaders and provides robust HTTP request handling with proxy integration:

```mermaid
flowchart LR
    A["Client Code"] --> B["FinNLP_Downloader"]
    B --> C["_request_get()"]
    B --> D["_request_post()"]
    
    C --> E["_get_proxy()"]
    D --> E
    
    E --> F["Proxy Rotation Logic"]
    F --> G["Kuaidaili Proxy"]
    F --> H["Free Proxy List"]
    
    C --> I["Request with Retry"]
    D --> I
    
    subgraph "Concrete Implementations"
        J["News_Downloader"]
        K["Social_Media_Downloader"]
        L["Company_Announcement_Downloader"]
    end
    
    B --> J
    B --> K
    B --> L
```

Sources: [finnlp/data_sources/_base.py:1-81]()

### Request Methods

The `FinNLP_Downloader` class provides two key methods for HTTP requests:

1. `_request_get()` - Handles GET requests with proxy rotation and retry logic
2. `_request_post()` - Handles POST requests with proxy rotation and retry logic

Both methods:
- Automatically select and rotate proxies
- Implement retry logic for failed requests
- Handle error conditions gracefully
- Return standardized responses

Sources: [finnlp/data_sources/_base.py:46-80]()

### Proxy Selection and Rotation

The proxy selection and rotation system handles the dynamic assignment of proxies to outgoing requests:

```mermaid
flowchart TD
    A["_get_proxy()"] --> B{"Is proxy enabled?"}
    B -->|"No"| C["Return None"]
    B -->|"Yes"| D{"Using Kuaidaili?"}
    D -->|"Yes"| E["Return Kuaidaili proxy"]
    D -->|"No"| F{"Free proxy list available?"}
    F -->|"No"| C
    F -->|"Yes"| G["Get proxy from list"]
    G --> H["Increment proxy_id"]
    H --> I{"Reached end of list?"}
    I -->|"Yes"| J["Reset proxy_id to 0"]
    I -->|"No"| K["Return proxy"]
    J --> K
```

The proxy rotation logic ensures that:
1. Requests are distributed across multiple proxies
2. The system cycles through available proxies
3. Different data sources can use independent proxy settings
4. Both free and paid proxies are supported

Sources: [finnlp/data_sources/_base.py:26-38]()

## Base Class Hierarchy

The utility functions support a hierarchy of data source classes in FinNLP:

```mermaid
classDiagram
    FinNLP_Downloader <|-- News_Downloader
    FinNLP_Downloader <|-- Social_Media_Downloader
    FinNLP_Downloader <|-- Company_Announcement_Downloader
    
    News_Downloader <|-- Eastmoney_Streaming
    News_Downloader <|-- Sina_Finance_Date_Range
    
    class FinNLP_Downloader {
        +use_proxy: bool
        +country: string
        +max_retry: int
        +proxy_pages: int
        +proxy_list: list/Kuaidaili
        +proxy_id: int
        +__init__(args)
        +_get_proxy()
        +_update_proxy()
        +_request_get(url, headers, verify, params)
        +_request_post(url, headers, json)
    }
    
    class News_Downloader {
        +download_date_range_all(start_date, end_date)
        +download_date_range_stock(start_date, end_date, stock)
        +download_streaming_all(rounds)
        +download_streaming_stock(stock, rounds)
        +clean_data()
        +gather_content(delay)
    }
    
    class Eastmoney_Streaming {
        +dataframe: DataFrame
        +download_streaming_stock(stock, rounds)
        +_gather_pages(stock, page)
    }
    
    class Sina_Finance_Date_Range {
        +dataframe: DataFrame
        +download_date_range_all(start_date, end_date)
        +_gather_one_day(date, delay)
        +gather_content(delay)
        +_gather_content_apply(x, pbar, delay)
    }
```

This class structure allows all data source implementations to leverage the utility functions for proxy management and HTTP requests through inheritance.

Sources: [finnlp/data_sources/_base.py:1-81](), [finnlp/data_sources/news/eastmoney_streaming.py:1-70](), [finnlp/data_sources/news/sina_finance_date_range.py:1-86](), [markdowns/codes.md:1-82]()

## Usage Examples

### Initializing a Downloader with Proxy Support

```python
# Example of creating a downloader with proxy support
downloader = Sina_Finance_Date_Range({
    "use_proxy": "china",  # Use proxies for China
    "max_retry": 3,        # Retry failed requests up to 3 times
    "proxy_pages": 10      # Collect proxies from 10 pages
})
```

### Using Paid Proxy Service

```python
# Example of using Kuaidaili paid proxy service
downloader = Eastmoney_Streaming({
    "use_proxy": "kuaidaili",
    "tunnel": "tunnel.kuaidaili.com:9999",
    "username": "your_username",
    "password": "your_password"
})
```

Sources: [finnlp/data_sources/_base.py:4-24]()

## Integration with Data Collection

The utility functions are designed to seamlessly integrate with data collection processes in FinNLP:

```mermaid
sequenceDiagram
    participant User
    participant Downloader as "Downloader Class"
    participant Base as "FinNLP_Downloader"
    participant ProxyManager as "Proxy Management"
    participant DataSource as "External Data Source"
    
    User->>Downloader: Initialize with proxy settings
    Downloader->>Base: Call constructor with args
    Base->>ProxyManager: Initialize proxy system
    ProxyManager-->>Base: Return proxy list
    
    User->>Downloader: Call download method
    Downloader->>Base: Call _request_get()
    Base->>ProxyManager: Get proxy from rotation
    ProxyManager-->>Base: Return current proxy
    Base->>DataSource: Make HTTP request with proxy
    DataSource-->>Base: Return response
    Base->>Downloader: Return processed response
    Downloader->>User: Return structured data
```

This sequence demonstrates how the proxy utilities work in concert with the data collection process to ensure reliable access to financial data sources.

Sources: [finnlp/data_sources/news/eastmoney_streaming.py:9-69](), [finnlp/data_sources/news/sina_finance_date_range.py:11-85]()

For more detailed information about specific data sources that utilize these utilities, see the [News Data Sources](#2.1), [Social Media Data Sources](#2.2), and [Company Announcements](#2.3) documentation.

---

# Page: Proxy Management

# Proxy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/data_sources/_base.py](finnlp/data_sources/_base.py)
- [finnlp/data_sources/news/eastmoney_streaming.py](finnlp/data_sources/news/eastmoney_streaming.py)
- [finnlp/data_sources/news/sina_finance_date_range.py](finnlp/data_sources/news/sina_finance_date_range.py)
- [finnlp/utils/get_proxy.py](finnlp/utils/get_proxy.py)
- [markdowns/codes.md](markdowns/codes.md)

</details>



## Purpose and Scope

The Proxy Management system in FinNLP provides mechanisms to avoid rate limiting, IP blocks, and geo-restrictions when accessing financial data sources. This is particularly important for high-volume data collection from news sites, social media platforms, and financial data providers that may restrict access based on IP address or request frequency.

This document covers the proxy configuration, proxy sources, and request handling mechanisms in FinNLP. For information about data sources that utilize proxies, see [Data Sources](#2).

Sources: [finnlp/utils/get_proxy.py:8-116](), [finnlp/data_sources/_base.py:1-80]()

## Proxy Management Architecture

The Proxy Management system integrates with the FinNLP data collection architecture to provide transparent proxy support across all data downloaders.

### Proxy System Overview

```mermaid
flowchart TD
    subgraph "FinNLP_Downloader"
        A["_get_proxy()"] --> B["_update_proxy()"]
        A --> C["_request_get()"]
        A --> D["_request_post()"]
    end
    
    subgraph "Proxy Sources"
        E["Free Proxies"] --> F["get_china_free_proxy()"]
        E --> G["get_us_free_proxy()"]
        H["Paid Proxies"] --> I["Kuaidaili"]
    end
    
    subgraph "Data Sources"
        J["News_Downloader"] --> K["CNBC/Reuters/etc."]
        L["Social_Media_Downloader"] --> M["Stocktwits/Reddit/etc."]
        N["Company_Announcement_Downloader"] --> O["SEC/Juchao"]
    end
    
    B --> F
    B --> G
    C --> P["HTTP GET Requests"]
    D --> Q["HTTP POST Requests"]
    F --> A
    G --> A
    I --> A
    P --> R["Financial Data Sources"]
    Q --> R
    FinNLP_Downloader --> J
    FinNLP_Downloader --> L
    FinNLP_Downloader --> N
```

Sources: [finnlp/data_sources/_base.py:1-80](), [finnlp/utils/get_proxy.py:8-116]()

## Proxy Configuration

Proxy management is configured through the `args` dictionary passed to FinNLP downloader classes. The base `FinNLP_Downloader` class handles the proxy configuration and provides proxy functionality to all derived data source classes.

### Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `use_proxy` | string or boolean | Enable proxy usage ("china", "us", "kuaidaili_china", "kuaidaili_us", or True) | False |
| `max_retry` | integer | Maximum number of retry attempts for failed requests | 1 |
| `proxy_pages` | integer | Number of pages to scrape for free proxies | 5 |
| `tunnel` | string | Tunnel address for Kuaidaili paid proxy (required if using Kuaidaili) | None |
| `username` | string | Username for Kuaidaili paid proxy | None |
| `password` | string | Password for Kuaidaili paid proxy | None |

### Configuration Example

```python
# Configure with free proxies for China
args = {
    "use_proxy": "china", 
    "max_retry": 3,
    "proxy_pages": 10
}

# Configure with paid Kuaidaili proxy
args = {
    "use_proxy": "kuaidaili_china",
    "tunnel": "tps136.kdlapi.com:15818",
    "username": "your_username",
    "password": "your_password"
}

# Create downloader with proxy configuration
downloader = Sina_Finance_Date_Range(args)
```

Sources: [finnlp/data_sources/_base.py:4-24]()

## Proxy Sources

FinNLP supports both free public proxies and paid proxy services.

### Free Proxy Sources

```mermaid
flowchart LR
    A["Free Proxy Sources"] --> B["China Proxies"]
    A --> C["US Proxies"]
    
    B --> D["Kuaidaili.com\n(Free tier)"]
    C --> E["openproxy.space"]
    
    D --> F["check_china_ips()"]
    E --> G["check_us_ips()"]
    
    F --> H["Validated China Proxies"]
    G --> I["Validated US Proxies"]
```

#### China Proxies

The `get_china_free_proxy()` function scrapes free proxies from Kuaidaili.com, a Chinese proxy provider. It:
1. Scrapes multiple pages (default 10) of proxy listings
2. Extracts IP addresses and ports
3. Validates each proxy by testing a connection to Baidu.com
4. Returns only working proxies

#### US Proxies

The `get_us_free_proxy()` function scrapes free proxies from openproxy.space. It:
1. Extracts proxy information from the website's JavaScript data
2. Validates each proxy by testing a connection to Google.com
3. Returns only working proxies

Sources: [finnlp/utils/get_proxy.py:8-104]()

### Paid Proxy Service

FinNLP supports Kuaidaili's paid proxy service through the `Kuaidaili` class. This provides more reliable and stable proxy connections compared to free proxies.

```python
# Kuaidaili configuration
tunnel = "tps136.kdlapi.com:15818"
username = "your_username"
password = "your_password"

# Create Kuaidaili proxy instance
proxy_service = Kuaidaili(tunnel, username, password)

# Get proxy for HTTP requests
proxy = proxy_service.get_kuaidaili_tunnel_proxy()
```

Sources: [finnlp/utils/get_proxy.py:106-116]()

## Proxy Request Flow

The proxy request flow in FinNLP is designed to be transparent to the data sources, with the base `FinNLP_Downloader` class handling all proxy-related functionality.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant DataSource as "Data Source Classes"
    participant BaseDownloader as "FinNLP_Downloader"
    participant ProxyManager as "Proxy Management"
    participant ExternalAPI as "External API/Website"
    
    DataSource->>BaseDownloader: Call _request_get() or _request_post()
    BaseDownloader->>ProxyManager: Call _get_proxy()
    
    alt Using Kuaidaili paid proxy
        ProxyManager->>ProxyManager: Get authenticated proxy
    else Using free proxies
        ProxyManager->>ProxyManager: Select next proxy from rotation
    end
    
    ProxyManager-->>BaseDownloader: Return proxy
    
    loop Max retry times
        BaseDownloader->>ExternalAPI: Send HTTP request with proxy
        alt Request successful
            ExternalAPI-->>BaseDownloader: Return response (status 200)
            BaseDownloader-->>DataSource: Return response
            break
        else Request failed
            ExternalAPI-->>BaseDownloader: Error or non-200 status
            Note over BaseDownloader: Try next attempt
        end
    end
    
    alt All attempts failed
        BaseDownloader-->>DataSource: Return None
    end
```

Sources: [finnlp/data_sources/_base.py:46-80]()

## Implementation Details

### Proxy Rotation

The `_get_proxy()` method in `FinNLP_Downloader` handles proxy rotation:

```python
def _get_proxy(self):
    if self.use_proxy:
        if "kuaidaili" in self.country:
            proxy = self.proxy_list.get_kuaidaili_tunnel_proxy()
            return proxy
        elif len(self.proxy_list) > 0:
            proxy = self.proxy_list[self.proxy_id]
            self.proxy_id += 1
            if self.proxy_id == len(self.proxy_list):
                self.proxy_id = 0 
            return proxy
    else:
        return None
```

This method:
1. Returns `None` if proxies are disabled
2. Returns a Kuaidaili authenticated proxy if using paid proxies
3. Otherwise rotates through the list of free proxies, cycling back to the beginning when reaching the end

Sources: [finnlp/data_sources/_base.py:26-38]()

### HTTP Request Handling

FinNLP implements two methods for making HTTP requests with proxies:

1. `_request_get()`: For HTTP GET requests
2. `_request_post()`: For HTTP POST requests

Both methods:
- Get a proxy from the proxy rotation
- Attempt the request up to the configured maximum retry limit
- Return the response if successful (status code 200)
- Return `None` if all retry attempts fail

```python
def _request_get(self, url, headers=None, verify=None, params=None):
    if headers is None:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/112.0"
        }
    max_retry = self.max_retry
    proxies = self._get_proxy()
    for _ in range(max_retry):
        try:
            response = requests.get(url=url, proxies=proxies, headers=headers, verify=verify, params=params)
            if response.status_code == 200:
                break
        except:
            response = None

    if response is not None and response.status_code != 200:
        response = None

    return response
```

Sources: [finnlp/data_sources/_base.py:46-80]()

## Integration with Data Sources

All data source classes in FinNLP inherit from the `FinNLP_Downloader` base class, gaining access to proxy management functionality.

### Class Hierarchy

```mermaid
classDiagram
    FinNLP_Downloader <|-- News_Downloader
    FinNLP_Downloader <|-- Social_Media_Downloader
    FinNLP_Downloader <|-- Company_Announcement_Downloader
    
    News_Downloader <|-- Eastmoney_Streaming
    News_Downloader <|-- Sina_Finance_Date_Range
    
    class FinNLP_Downloader {
        +_get_proxy()
        +_update_proxy()
        +_request_get()
        +_request_post()
    }
    
    class News_Downloader {
        +download_date_range_all()
        +download_date_range_stock()
        +download_streaming_all()
        +download_streaming_stock()
        +gather_content()
    }
    
    class Eastmoney_Streaming {
        +download_streaming_stock()
        -_gather_pages()
    }
    
    class Sina_Finance_Date_Range {
        +download_date_range_all()
        -_gather_one_day()
        +gather_content()
    }
```

Sources: [finnlp/data_sources/_base.py:4-80](), [markdowns/codes.md:9-82]()

### Usage Example

Here's an example of how proxies are used in the Eastmoney news streaming data source:

```python
# Create Eastmoney downloader with China proxies
args = {"use_proxy": "china", "max_retry": 3}
downloader = Eastmoney_Streaming(args)

# Download streaming stock data
downloader.download_streaming_stock(stock="600519", rounds=3)

# Internally uses proxies through the base class methods:
response = self._request_get(url, headers=headers)
```

In this example, `_request_get()` handles all proxy management internally, including proxy selection, request retries, and error handling.

Sources: [finnlp/data_sources/news/eastmoney_streaming.py:8-70](), [finnlp/data_sources/news/sina_finance_date_range.py:11-86]()

## Best Practices

1. **Use Paid Proxies for Production**: Free proxies may be unreliable and frequently become unavailable. For production systems, consider using paid proxy services like Kuaidaili.

2. **Adjust Max Retries**: Increase the `max_retry` parameter for critical data collection to improve the chance of successful requests.

3. **Geo-Specific Proxies**: Use China-based proxies for Chinese financial sources and US-based proxies for US sources to improve access and avoid geo-restrictions.

4. **Proxy Refresh Strategy**: For long-running data collection jobs, implement periodic proxy list refreshing to replace unavailable proxies.

Sources: [finnlp/data_sources/_base.py:4-80]()

---

# Page: Language Models

# Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)
- [finnlp/large_language_models/embeddings/__init__.py](finnlp/large_language_models/embeddings/__init__.py)
- [finnlp/large_language_models/embeddings/bert.py](finnlp/large_language_models/embeddings/bert.py)

</details>



This page provides documentation on the language models component of FinNLP, detailing how natural language processing models are integrated, fine-tuned, and applied to financial data. This serves as the bridge between raw financial data and actionable financial applications.

For information about specific embedding models like BERT and FinBERT, see [Embeddings](#4.1).
For benchmarking and evaluation of language models, see [Benchmarks](#4.2).
For detailed implementation of fine-tuning techniques, see [Fine-tuning Methods](#4.3).

## Overview of Language Models in FinNLP

FinNLP's language model architecture supports multiple approaches to working with large language models (LLMs) in the financial domain. The system is designed for flexibility, allowing users to leverage pre-trained models, fine-tune models specifically for financial tasks, or integrate with external LLM APIs.

### Language Model Processing Flow

```mermaid
flowchart TB
    subgraph "Data_Sources"
        fin_news["Financial News"]
        soc_media["Social Media"]
        comp_filing["Company Filings"]
        trends["Market Trends"]
    end

    subgraph "Data_Engineering"
        clean["DataCleaning"]
        token["Tokenization"]
        prompt["PromptEngineering"]
    end

    subgraph "LLM_Component"
        subgraph "PreTrainedModels"
            llama["LLaMA"]
            gpt["GPT Models"]
            chatglm["ChatGLM"]
        end
        
        subgraph "FineTuning"
            lora["LoRAAdapter"]
            rlsp["RLSPTrainer"]
        end
        
        subgraph "LLMAPIs"
            openai["OpenAIClient"]
            anthropic["AnthropicClient"]
            huggingface["HuggingFaceClient"]
        end
    end

    subgraph "Applications"
        robo["RoboAdvisor"]
        quant["QuantitativeTrading"]
        lowcode["LowCodeDevelopment"]
    end

    fin_news --> clean
    soc_media --> clean
    comp_filing --> clean
    trends --> clean
    
    clean --> token
    token --> prompt
    
    prompt --> PreTrainedModels
    prompt --> LLMAPIs
    
    PreTrainedModels --> FineTuning
    FineTuning --> Applications
    LLMAPIs --> Applications
```

Sources: 
- The documentation shows the overall data flow in the system architecture

## Types of Language Models

FinNLP incorporates three main types of language models to serve different use cases and computational requirements:

### 1. Pre-trained Models

Base models that have been trained on large general text corpora, serving as foundations for financial applications:

- **Open-source models**: LLaMA, Falcon, ChatGLM
- **Foundational encoders**: BERT variants for financial text understanding
- **Generative models**: GPT-style models for text generation

### 2. Fine-tuned Models 

Models specifically adapted to financial tasks through additional training on financial data:

- **Domain-adapted models**: Base models fine-tuned on financial corpus
- **Task-specific models**: Models optimized for sentiment analysis, entity recognition, or other specific financial NLP tasks
- **Lightweight adaptations**: Models enhanced via techniques like LoRA that preserve most pre-trained weights while adapting for financial tasks

### 3. LLM APIs

External API services that provide access to state-of-the-art models without requiring local infrastructure:

- **Commercial APIs**: OpenAI GPT, Anthropic Claude, Cohere
- **Hosted open-source models**: Models accessible through providers like HuggingFace

Sources:
- Documentation sections on Models (Ⅲ. Models section in index files)

## Fine-tuning Approaches

FinNLP implements specialized fine-tuning approaches designed specifically for financial applications:

### Fine-tuning Architecture

```mermaid
flowchart LR
    subgraph "Data_Preparation"
        fin_news["FinancialNews"]
        soc_media["SocialMedia"]
        price_data["StockPriceData"]
        sent_labels["SentimentLabels"]
    end

    subgraph "Base_Models"
        base_llm["PreTrainedLLM"]
    end

    subgraph "Fine_Tuning_Methods"
        lora_module["LoRA_Adapter"]
        rlsp_module["RLSP_Trainer"]
    end

    subgraph "Training_Signals"
        market_feedback["MarketFeedback"]
        sent_feedback["SentimentFeedback"]
    end

    subgraph "Fine_Tuned_Models"
        fin_llm["FinancialLLM"]
        trading_llm["TradingOptimizedLLM"]
    end

    fin_news --> sent_labels
    soc_media --> sent_labels
    price_data --> market_feedback

    base_llm --> lora_module
    sent_labels --> lora_module
    lora_module --> fin_llm

    fin_llm --> rlsp_module
    market_feedback --> rlsp_module
    rlsp_module --> trading_llm
```

### 1. Low-Rank Adaptation (LoRA)

LoRA is a parameter-efficient fine-tuning technique that significantly reduces computational requirements while maintaining performance:

- **Efficient adaptation**: Reduces trainable parameters from billions (6.17B) to millions (3.67M)
- **Market-driven labeling**: Uses stock price movements to create automatic sentiment labels
- **Focused improvement**: Specifically enhances model performance for financial sentiment analysis

The LoRA approach uses the following workflow:
1. Collect financial news and corresponding stock price movements
2. Apply thresholds to categorize price changes into positive, negative, or neutral labels
3. Fine-tune base models using these labels with low-rank matrix adaptations
4. Evaluate on financial sentiment benchmarks

### 2. Reinforcement Learning on Stock Prices (RLSP)

RLSP is an innovative approach that uses market performance as a feedback signal:

- **Market-based optimization**: Replaces human feedback with stock price movements
- **Autonomous learning**: Models learn to generate analysis that correlates with actual market behavior
- **Trading alignment**: Optimizes model outputs for financial decision-making effectiveness

The RLSP workflow:
1. Start with a fine-tuned language model
2. Generate text predictions about financial instruments
3. Use subsequent stock price movements as reward signals
4. Update the model to maximize expected returns

Sources:
- Documentation sections on Fine-tuning Methods (Ⅲ.1 and Ⅲ.2 in index files)

## Model Performance and Evaluation

FinNLP language models are evaluated on several financial NLP benchmarks:

| Benchmark | Description | Metrics |
|-----------|-------------|---------|
| Twitter Financial News Sentiment (TFNS) | Sentiment analysis of financial tweets | Accuracy, F1 Score |
| News with GPT Instructions (NWGI) | Financial news analysis with specific instructions | Accuracy, F1 Score |
| FiQA-2018 | Financial opinion mining and question answering | Accuracy, F1 Score |
| Financial Phrasebank | Sentiment analysis of financial news | Accuracy, F1 Score |

Performance improvement after fine-tuning:

| Model | Base Performance | After LoRA Fine-tuning | After RLSP |
|-------|------------------|------------------------|------------|
| ChatGLM | Mostly neutral predictions | Improved positive/negative detection | Trading-optimized outputs |
| GPT Models | General financial knowledge | Domain-specific financial analysis | Market-aligned predictions |

Sources:
- Documentation sections on Models and Applications (Ⅲ and Ⅳ)

## Applications of Language Models

The language models in FinNLP power three main application categories:

### 1. Robo Advisor

Language models analyze financial news, trends, and company data to provide investment recommendations:

- News content analysis for investment implications
- Automatic generation of investment rationales
- Portfolio recommendations based on natural language understanding

### 2. Quantitative Trading

Models generate trading signals from textual data:

- Sentiment factor construction from news and social media
- Trading signal generation from language model outputs
- Integration of text-based signals with price-based factors

### 3. Low-code Development

Models assist in generating financial analysis code:

- Code generation for financial data analysis
- Assistance in factor development
- Automated documentation generation

Sources:
- Documentation sections on Applications (Ⅳ.1, Ⅳ.2, and Ⅳ.3 in index files)

## Integration with Other Components

Language models in FinNLP interface with other system components:

```mermaid
flowchart TD
    subgraph "Data_Sources_Module"
        news_downloader["NewsDownloader"]
        social_downloader["SocialMediaDownloader"]
        company_downloader["CompanyAnnouncementDownloader"]
        trend_downloader["TrendDownloader"]
    end

    subgraph "Data_Engineering_Module"
        cleaning["DataCleaning"]
        tokens["Tokenization"]
        prompts["PromptEngineering"]
    end

    subgraph "LLM_Module"
        embeddings["EmbeddingsService"]
        fine_tuning["FineTuningService"]
        benchmarks["BenchmarkService"]
        inference["InferenceService"]
    end

    subgraph "Applications_Module"
        robo_advisor["RoboAdvisorService"]
        quant_trading["QuantTradingService"]
        code_gen["CodeGenerationService"]
    end

    Data_Sources_Module --> Data_Engineering_Module
    Data_Engineering_Module --> LLM_Module
    LLM_Module --> Applications_Module
```

The language model component maintains clear interfaces with:

1. **Data Engineering**: Receives processed text and prompt templates
2. **Applications**: Provides language understanding and generation capabilities
3. **Data Sources**: Indirectly consumes various financial data types

Sources:
- The high-level system architecture diagrams in the documentation

## Current Limitations and Future Directions

The current language model implementation in FinNLP has some limitations:

1. **Model performance**: Models often default to neutral predictions for financial news
2. **Domain adaptation**: General-purpose LLMs require significant adaptation for finance
3. **Real-time processing**: Processing streaming data presents latency challenges

Future development directions include:

1. Integration of more specialized financial language models
2. Enhanced multimodal capabilities combining text with price data
3. Improved explainability for financial predictions
4. More parameter-efficient fine-tuning methods

Sources:
- Documentation sections on models and their performance (Ⅲ)

---

# Page: Embeddings

# Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/large_language_models/embeddings/__init__.py](finnlp/large_language_models/embeddings/__init__.py)
- [finnlp/large_language_models/embeddings/bert.py](finnlp/large_language_models/embeddings/bert.py)

</details>



## Purpose and Scope

This document covers the embedding models implemented in FinNLP, focusing on how text data from financial sources is transformed into numerical vector representations that can be processed by machine learning models. Embeddings serve as the critical bridge between raw financial text and more sophisticated language model operations in the system architecture.

For information about benchmarking these embeddings on financial datasets, see [Benchmarks](#4.2). For fine-tuning methods to adapt these embedding models to financial tasks, see [Fine-tuning Methods](#4.3).

## Embedding Models in FinNLP

FinNLP provides a structured approach to generating and utilizing embeddings from financial text data. This section documents the embedding models available in the system.

### Architecture Overview

```mermaid
flowchart LR
    subgraph "Data Sources"
        News["News Data"]
        Social["Social Media Data"]
        Filings["Company Filings"]
        Trends["Market Trends"]
    end
    
    subgraph "Text Processing"
        Cleaning["Text Cleaning"]
        Tokenization["Tokenization"]
    end
    
    subgraph "Embedding Generation"
        BERT["BERT Encoder"]
        FinBERT["FinBERT Encoder"]
    end
    
    subgraph "Vector Representations"
        WordEmbeddings["Word Embeddings"]
        SentenceEmbeddings["Sentence Embeddings"]
        DocumentEmbeddings["Document Embeddings"]
    end
    
    subgraph "Applications"
        SentimentAnalysis["Sentiment Analysis"]
        NER["Named Entity Recognition"]
        TextClassification["Text Classification"]
    end
    
    Data Sources --> Text Processing
    Text Processing --> Embedding Generation
    Embedding Generation --> Vector Representations
    Vector Representations --> Applications
```

Sources: [finnlp/large_language_models/embeddings/bert.py](), [finnlp/large_language_models/embeddings/__init__.py]()

### BERT Embedding Implementation

The BERT embedding model in FinNLP transforms financial text into contextualized vector representations that capture semantic relationships between financial terms and concepts.

```mermaid
classDiagram
    class BERTEmbedding {
        -model: PreTrainedModel
        -tokenizer: PreTrainedTokenizer
        -max_length: int
        -device: str
        +__init__(model_name, max_length, device)
        +encode_sentences(sentences): tensor
        +encode_documents(documents): tensor
        +similarity(text1, text2): float
        +batch_encode(texts): tensor
    }
    
    class FinBERT {
        +__init__(max_length, device)
        +encode_financial_text(text): tensor
        +get_sentiment(text): dict
    }
    
    BERTEmbedding <|-- FinBERT
```

Sources: [finnlp/large_language_models/embeddings/bert.py]()

## Text to Embedding Process

This diagram illustrates the process of converting financial text into embeddings and how these embeddings are used in downstream tasks.

```mermaid
flowchart TD
    Input["Financial Text Input"]
    Tokens["Tokenized Text"]
    Embeddings["Vector Embeddings"]
    Output["Financial Analysis"]
    
    subgraph "Tokenization Process"
        Clean["Text Cleaning"]
        Split["Word Splitting"]
        Tokenize["BERT Tokenizer"]
    end
    
    subgraph "Embedding Generation"
        BERT_Model["BERT.encode_sentences()"]
        Pooling["Pooling Layer"]
    end
    
    subgraph "Downstream Applications"
        Sentiment["Sentiment Analysis"]
        Classification["Financial Text Classification"]
        Similarity["Semantic Similarity"]
    end
    
    Input --> Tokenization Process
    Clean --> Split
    Split --> Tokenize
    Tokenization Process --> Tokens
    Tokens --> Embedding Generation
    BERT_Model --> Pooling
    Embedding Generation --> Embeddings
    Embeddings --> Downstream Applications
    Sentiment --> Output
    Classification --> Output
    Similarity --> Output
```

Sources: [finnlp/large_language_models/embeddings/bert.py]()

## Using Embeddings in FinNLP

The embedding models in FinNLP can be used to transform financial text data into vector representations that capture semantic meaning. These embeddings serve as input features for downstream tasks such as sentiment analysis, named entity recognition, and text classification.

### Basic Usage

To use the BERT embedding model in FinNLP:

1. Import the necessary classes
2. Initialize the embedding model
3. Pass financial text data to the model to obtain embeddings
4. Use these embeddings in downstream tasks

### Embedding Types

FinNLP supports multiple types of embeddings depending on the granularity required:

| Embedding Type | Description | Use Cases | Output Dimension |
|----------------|-------------|-----------|------------------|
| Word Embeddings | Vector representation of individual words | Token-level tasks, NER | 768 per token |
| Sentence Embeddings | Vector representation of entire sentences | Sentiment analysis, sentence classification | 768 per sentence |
| Document Embeddings | Vector representation of documents | Document classification, financial report analysis | 768 per document |

Sources: [finnlp/large_language_models/embeddings/bert.py]()

## Integration with FinNLP Pipeline

The following diagram illustrates how embeddings integrate with the broader FinNLP pipeline:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        News_Downloader["News_Downloader"]
        Social_Media_Downloader["Social_Media_Downloader"]
        Company_Announcement_Downloader["Company_Announcement_Downloader"]
    end
    
    subgraph "Text Processing"
        Clean["Text Cleaning"]
        Tokenize["Tokenizer"]
    end
    
    subgraph "Embedding Models"
        BERT["BERTEmbedding"]
        FinBERT["FinBERT"]
    end
    
    subgraph "LLM Integration"
        FineTuning["Model Fine-tuning"]
        InferenceEngine["Inference Engine"]
    end
    
    subgraph "Applications"
        RoboAdvisor["Robo Advisor"]
        QuantTrading["Quantitative Trading"]
        LowCode["Low-code Development"]
    end
    
    Data Acquisition --> Text Processing
    Text Processing --> Embedding Models
    Embedding Models --> LLM Integration
    LLM Integration --> Applications
```

Sources: [finnlp/large_language_models/embeddings/bert.py](), [finnlp/large_language_models/embeddings/__init__.py]()

## Embedding Vector Space Visualization

This diagram represents how financial terms are mapped to the embedding vector space, capturing semantic relationships between financial concepts:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Term1["Bullish"]
        Term2["Uptrend"]
        Term3["Growth"]
        Term4["Bearish"]
        Term5["Downtrend"]
        Term6["Recession"]
    end
    
    subgraph "Embedding Vector Space"
        Vector1["Vector [0.2, 0.8, ...]"]
        Vector2["Vector [0.25, 0.75, ...]"]
        Vector3["Vector [0.3, 0.7, ...]"]
        Vector4["Vector [-0.2, -0.8, ...]"]
        Vector5["Vector [-0.25, -0.75, ...]"]
        Vector6["Vector [-0.3, -0.7, ...]"]
    end
    
    Term1 --> Vector1
    Term2 --> Vector2
    Term3 --> Vector3
    Term4 --> Vector4
    Term5 --> Vector5
    Term6 --> Vector6
    
    Vector1 --- Vector2
    Vector2 --- Vector3
    Vector1 --- Vector3
    Vector4 --- Vector5
    Vector5 --- Vector6
    Vector4 --- Vector6
```

Sources: [finnlp/large_language_models/embeddings/bert.py]()

## Technical Implementation Details

The embedding functionality in FinNLP is implemented in the `finnlp/large_language_models/embeddings/` directory, with the primary implementation in the `bert.py` file. The system leverages pre-trained BERT models and their financial domain-specific variants to generate high-quality embeddings for financial text.

The implementation relies on established transformer-based models, which provide the following advantages for financial NLP tasks:

1. **Contextual understanding**: Captures the meaning of financial terms based on their context
2. **Transfer learning**: Leverages knowledge from pre-trained models
3. **Adaptability**: Can be fine-tuned for specific financial tasks

Sources: [finnlp/large_language_models/embeddings/bert.py](), [finnlp/large_language_models/embeddings/__init__.py]()

## Performance Considerations

When working with embeddings in FinNLP, consider the following performance aspects:

| Consideration | Description | Recommendation |
|---------------|-------------|----------------|
| Model Size | Larger models provide better accuracy but require more computational resources | Use smaller models for resource-constrained environments |
| Batch Processing | Processing text in batches improves throughput | Implement batch processing for large datasets |
| GPU Acceleration | Embedding generation is significantly faster on GPU | Use GPU when available, especially for large-scale processing |
| Dimensionality Reduction | Full embeddings (768 dimensions) may be unnecessarily large for some applications | Consider applying dimensionality reduction techniques for storage efficiency |

Sources: [finnlp/large_language_models/embeddings/bert.py]()

## Conclusion

Embeddings serve as the foundation for many financial NLP tasks in the FinNLP framework. By converting financial text into vector representations, they enable sophisticated analysis of financial language, capturing nuances and contextual relationships that are critical for accurate financial analysis. The embedding models provided in FinNLP allow users to leverage state-of-the-art NLP techniques specifically tailored for financial applications.

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finnlp/benchmarks/fiqa.py](finnlp/benchmarks/fiqa.py)
- [finnlp/benchmarks/fpb.py](finnlp/benchmarks/fpb.py)
- [finnlp/benchmarks/nwgi.py](finnlp/benchmarks/nwgi.py)
- [finnlp/benchmarks/tfns.py](finnlp/benchmarks/tfns.py)

</details>



## Purpose and Scope

The Benchmarks module in FinNLP provides standardized evaluation methods for assessing the performance of language models on financial natural language processing tasks. This module focuses primarily on sentiment analysis across various financial text sources, allowing consistent comparison between different models. If you're looking for information about embedding models used in FinNLP, see [Embeddings](#4.1).

## Overview of Benchmark Datasets

FinNLP includes four primary financial benchmarking datasets, each serving different aspects of financial sentiment analysis:

| Dataset | Description | Text Source | Size | Labels |
|---------|-------------|-------------|------|--------|
| TFNS | Twitter Financial News Sentiment | Financial tweets | Validation set | Positive, Negative, Neutral |
| NWGI | News with GPT Instructions | Financial news articles | Test set | Positive, Negative, Neutral |
| FiQA | FiQA-2018 | Mixed financial texts | 22.6% split for testing | Positive, Negative, Neutral |
| FPB | Financial Phrasebank | Financial news | Test split with 50% annotator agreement | Positive, Negative, Neutral |

Sources: [finnlp/benchmarks/tfns.py](), [finnlp/benchmarks/nwgi.py](), [finnlp/benchmarks/fiqa.py](), [finnlp/benchmarks/fpb.py]()

## Benchmarking Architecture

### Benchmark Data Flow

```mermaid
flowchart TD
    A["Financial Dataset Loading"] --> B["Prompt Engineering"]
    B --> C["Formatting for Inference"]
    C --> D["Model Inference"]
    D --> E["Output Parsing"]
    E --> F["Label Standardization"]
    F --> G["Metrics Calculation"]
    
    subgraph "Input Processing"
    A
    B
    C
    end
    
    subgraph "Model Evaluation"
    D
    E
    F
    G
    end
    
    H["test_tfns(model, tokenizer)"] --> A
    I["test_nwgi(model, tokenizer)"] --> A
    J["test_fiqa(model, tokenizer)"] --> A
    K["test_fpb(model, tokenizer)"] --> A
```

Sources: [finnlp/benchmarks/tfns.py:32-79](), [finnlp/benchmarks/nwgi.py:36-83](), [finnlp/benchmarks/fiqa.py:37-85](), [finnlp/benchmarks/fpb.py:32-80]()

### Integration with Language Models

```mermaid
classDiagram
    class Benchmark {
        +test_dataset(model, tokenizer, batch_size, prompt_fun)
        +format_example(example)
        +change_target(text)
    }
    
    class TFNS {
        +load_twitter_financial_news_sentiment()
        +test_tfns(model, tokenizer, batch_size, prompt_fun)
    }
    
    class NWGI {
        +load_news_with_gpt_instructions()
        +test_nwgi(model, tokenizer, batch_size, prompt_fun)
    }
    
    class FiQA {
        +load_fiqa_2018()
        +test_fiqa(model, tokenizer, batch_size, prompt_fun)
    }
    
    class FPB {
        +load_financial_phrasebank()
        +test_fpb(model, tokenizer, batch_size, prompt_fun)
    }
    
    class ModelInterface {
        +generate()
    }
    
    class TokenizerInterface {
        +encode()
        +decode()
    }
    
    Benchmark <|-- TFNS
    Benchmark <|-- NWGI
    Benchmark <|-- FiQA
    Benchmark <|-- FPB
    
    TFNS --> ModelInterface: evaluates
    NWGI --> ModelInterface: evaluates
    FiQA --> ModelInterface: evaluates
    FPB --> ModelInterface: evaluates
    
    TFNS --> TokenizerInterface: uses
    NWGI --> TokenizerInterface: uses
    FiQA --> TokenizerInterface: uses
    FPB --> TokenizerInterface: uses
```

Sources: [finnlp/benchmarks/tfns.py](), [finnlp/benchmarks/nwgi.py](), [finnlp/benchmarks/fiqa.py](), [finnlp/benchmarks/fpb.py]()

## Dataset Details

### TFNS (Twitter Financial News Sentiment)

The TFNS benchmark uses the validation set from the `zeroshot/twitter-financial-news-sentiment` dataset to evaluate model performance on financial tweets. It standardizes sentiment labels into three categories:

```
{0: "negative", 1: "positive", 2: "neutral"}
```

The default prompt for this benchmark is:
```
"What is the sentiment of this tweet? Please choose an answer from {negative/neutral/positive}."
```

Sources: [finnlp/benchmarks/tfns.py:10-14](), [finnlp/benchmarks/tfns.py:32-39]()

### NWGI (News with GPT Instructions)

The NWGI benchmark uses the test set from the `oliverwang15/news_with_gpt_instructions` dataset. It maps more granular sentiment labels into three categories:

```
{
    'strong negative': "negative",
    'moderately negative': "negative",
    'mildly negative': "neutral",
    'strong positive': "positive",
    'moderately positive': "positive",
    'mildly positive': 'neutral',
    'neutral': 'neutral',
}
```

The default prompt for this benchmark is:
```
"What is the sentiment of this news? Please choose an answer from {negative/neutral/positive}."
```

Sources: [finnlp/benchmarks/nwgi.py:10-18](), [finnlp/benchmarks/nwgi.py:36-42]()

### FiQA (FiQA-2018)

The FiQA benchmark uses the `pauri32/fiqa-2018` dataset, combining train, validation, and test sets and then splitting to use 22.6% for testing. It converts numerical sentiment scores to categorical labels:

```
< -0.1: "negative"
>= -0.1 and < 0.1: "neutral"
>= 0.1: "positive"
```

The default prompt for this benchmark is:
```
"What is the sentiment of this news? Please choose an answer from {negative/neutral/positive}."
```

Sources: [finnlp/benchmarks/fiqa.py:24-27](), [finnlp/benchmarks/fiqa.py:37-44]()

### FPB (Financial Phrasebank)

The FPB benchmark uses the "sentences_50agree" subset of the `financial_phrasebank` dataset, which includes sentences where at least 50% of annotators agreed on the sentiment. It maps numerical labels to text categories:

```
{0: "negative", 1: "neutral", 2: "positive"}
```

The default prompt for this benchmark is:
```
"What is the sentiment of this news? Please choose an answer from {negative/neutral/positive}."
```

Sources: [finnlp/benchmarks/fpb.py:10-14](), [finnlp/benchmarks/fpb.py:32-41]()

## Benchmark Evaluation Process

### Input Processing and Evaluation Flow

```mermaid
flowchart LR
    A["Dataset Loading"] --> B["Prompt Engineering"]
    B --> C["Example Formatting"]
    C --> D["format_example() Function"]
    D --> E["Batch Processing"]
    E --> F["Model Inference"]
    F --> G["Output Parsing"]
    G --> H["Sentiment Standardization"]
    H --> I["change_target() Function"]
    I --> J["Metrics Calculation"]
    
    K["Accuracy"] --> J
    L["F1 Macro"] --> J
    M["F1 Micro"] --> J
    N["F1 Weighted"] --> J
```

Sources: [finnlp/benchmarks/tfns.py:16-30](), [finnlp/benchmarks/nwgi.py:20-34](), [finnlp/benchmarks/fiqa.py:10-35](), [finnlp/benchmarks/fpb.py:16-30]()

### Standardization Process

All benchmarks standardize model outputs to three sentiment categories (positive, negative, neutral) using the `change_target()` function, which applies the following rules:

1. If the text contains "positive" or "Positive": classify as "positive"
2. If the text contains "negative" or "Negative": classify as "negative"
3. Otherwise: classify as "neutral"

Sources: [finnlp/benchmarks/tfns.py:24-30](), [finnlp/benchmarks/nwgi.py:28-34](), [finnlp/benchmarks/fiqa.py:29-35](), [finnlp/benchmarks/fpb.py:24-30]()

## Evaluation Metrics

All benchmarks use the same set of evaluation metrics:

1. **Accuracy**: The proportion of correct predictions among the total number of cases examined
2. **F1 Macro**: Average of per-class F1 scores, giving equal weight to each class
3. **F1 Micro**: Calculated by counting global true positives, false negatives, and false positives
4. **F1 Weighted**: Average of per-class F1 scores, weighted by class support (number of instances)

Sources: [finnlp/benchmarks/tfns.py:72-77](), [finnlp/benchmarks/nwgi.py:76-81](), [finnlp/benchmarks/fiqa.py:78-83](), [finnlp/benchmarks/fpb.py:73-78]()

## Using the Benchmark Module

### Common Parameters for All Test Functions

Each benchmark test function accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| model | LLM | The language model to evaluate | Required |
| tokenizer | Tokenizer | The tokenizer for the model | Required |
| batch_size | int | Number of examples to process in each batch | 8 |
| prompt_fun | function | Custom function for generating prompts | None |

Sources: [finnlp/benchmarks/tfns.py:32](), [finnlp/benchmarks/nwgi.py:36](), [finnlp/benchmarks/fiqa.py:37](), [finnlp/benchmarks/fpb.py:32]()

### Example Usage

To evaluate a model on the TFNS benchmark:

```python
from finnlp.benchmarks.tfns import test_tfns
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("financial-model-name").cuda()
tokenizer = AutoTokenizer.from_pretrained("financial-model-name")

# Run benchmark
results = test_tfns(model, tokenizer, batch_size=16)
```

Similarly for other benchmarks:

```python
from finnlp.benchmarks.nwgi import test_nwgi
from finnlp.benchmarks.fiqa import test_fiqa
from finnlp.benchmarks.fpb import test_fpb

# Run other benchmarks
nwgi_results = test_nwgi(model, tokenizer)
fiqa_results = test_fiqa(model, tokenizer)
fpb_results = test_fpb(model, tokenizer)
```

### Custom Prompts

You can provide a custom prompt function to generate dataset-specific instructions:

```python
def custom_prompt(row):
    return f"Analyze the sentiment of this financial text: '{row['input']}'. Respond with positive, negative, or neutral."

results = test_tfns(model, tokenizer, prompt_fun=custom_prompt)
```

Sources: [finnlp/benchmarks/tfns.py:38-41](), [finnlp/benchmarks/nwgi.py:41-44](), [finnlp/benchmarks/fiqa.py:43-46](), [finnlp/benchmarks/fpb.py:40-43]()

## Relationship to Other FinNLP Components

```mermaid
flowchart TD
    subgraph "Language Models (#4)"
        LLM["LLM Capabilities"]
        Embeddings["Embeddings (#4.1)"]
        Benchmarks["Benchmarks (#4.2)"]
        FineTuning["Fine-tuning Methods (#4.3)"]
    end
    
    subgraph "Data Sources (#2)"
        News["News Sources"]
        Social["Social Media"]
        Filings["Company Announcements"]
    end
    
    subgraph "Applications (#5)"
        Advisor["Robo Advisor"]
        Trading["Quantitative Trading"]
        Development["Low-code Development"]
    end
    
    News --> train["Training Data"]
    Social --> train
    Filings --> train
    
    train --> FineTuning
    FineTuning --> LLM
    
    LLM --> Benchmarks
    Benchmarks --> evaluation["Performance Evaluation"]
    evaluation --> model_selection["Model Selection"]
    
    model_selection --> Advisor
    model_selection --> Trading
    model_selection --> Development
    
    Embeddings --> LLM
```

## Implementation Details

### Batch Processing for Efficiency

All benchmarks implement batch processing to efficiently evaluate models on datasets. The batch size can be configured through the `batch_size` parameter, with a default of 8. The implementation:

1. Divides the dataset into batches
2. Tokenizes each batch
3. Moves tokens to CUDA for GPU acceleration
4. Generates predictions for the batch
5. Parses and processes the results
6. Clears CUDA cache to manage memory

Sources: [finnlp/benchmarks/tfns.py:55-66](), [finnlp/benchmarks/nwgi.py:59-70](), [finnlp/benchmarks/fiqa.py:60-67](), [finnlp/benchmarks/fpb.py:57-67]()

### Prompt Engineering

Each benchmark uses prompt engineering to format instructions for the language model. The default instruction templates are designed for zero-shot sentiment classification, but custom prompting strategies can be implemented by providing a `prompt_fun` parameter.

Sources: [finnlp/benchmarks/tfns.py:38-41](), [finnlp/benchmarks/nwgi.py:41-44](), [finnlp/benchmarks/fiqa.py:43-46](), [finnlp/benchmarks/fpb.py:40-43]()

---

# Page: Fine-tuning Methods

# Fine-tuning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)

</details>



## Introduction

This document outlines the methods used in FinNLP for fine-tuning Large Language Models (LLMs) specifically for financial applications. Fine-tuning is a critical process that adapts pre-trained models to perform specialized financial tasks with greater accuracy. In FinNLP, we focus on lightweight, efficient fine-tuning approaches rather than training models from scratch.

For information about pre-trained language models and embeddings, see [Embeddings](#4.1). For benchmarking fine-tuned models, see [Benchmarks](#4.2).

## Overview of Fine-tuning in FinNLP

FinNLP employs a data-centric approach to natural language processing. Instead of training models from scratch, we utilize existing pre-trained models and apply specialized fine-tuning techniques to adapt them to financial domain tasks such as sentiment analysis, market prediction, and financial text generation.

```mermaid
flowchart TD
    subgraph "FinNLP Fine-tuning Process"
        A["Pre-trained LLM"]
        B["Financial Data"]
        C["Fine-tuning Method"]
        D["Financial Domain Fine-tuned Model"]
        
        A --> C
        B --> C
        C --> D
    end
    
    subgraph "Fine-tuning Methods"
        C1["Low-Rank Adaptation (LoRA)"]
        C2["Reinforcement Learning on Stock Prices (RLSP)"]
        
        C --- C1
        C --- C2
    end
    
    subgraph "Applications"
        D1["Robo Advisor"]
        D2["Quantitative Trading"]
        D3["Low-code Development"]
        
        D --> D1
        D --> D2
        D --> D3
    end
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Low-Rank Adaptation (LoRA)

LoRA is a parameter-efficient fine-tuning technique that significantly reduces the number of trainable parameters while maintaining model performance. In FinNLP, LoRA is used to adapt large language models to financial text analysis tasks.

### Market-based Labeling Approach

A key innovation in FinNLP's implementation of LoRA is using market data for automatic labeling, eliminating the need for costly manual annotation.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        A["Financial News/Text"]
        B["Stock Price Changes"]
        C["Labeling Function"]
        D["Training Dataset"]
        E["Pre-trained LLM"]
        F["LoRA Adapter"]
        G["Fine-tuned Financial LLM"]
        
        A --> C
        B --> C
        C --> |"Labels: Positive/Negative/Neutral"| D
        D --> F
        E --> F
        F --> G
    end
    
    subgraph "Parameter Reduction"
        H["Full Model: 6.17B parameters"]
        I["LoRA: 3.67M trainable parameters"]
        
        H --> |"Reduces to"| I
    end
```

### Technical Implementation Details

1. **Automatic Labeling**: Stock price change percentages associated with news events are used as labels:
   - Positive price change → Positive sentiment label
   - Negative price change → Negative sentiment label
   - Minimal price change → Neutral sentiment label

2. **Parameter Efficiency**: LoRA reduces trainable parameters from 6.17B to 3.67M by training low-rank adaptations to the pre-trained weight matrices.

3. **Prompt Engineering**: The model is asked to classify text as positive, negative, or neutral, making use of the pre-trained knowledge while adapting to financial contexts.

4. **Performance Improvements**: Fine-tuning significantly improves the model's ability to predict positive and negative labels, which are crucial for quantitative trading applications.

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Reinforcement Learning on Stock Prices (RLSP)

RLSP is an alternative to Reinforcement Learning from Human Feedback (RLHF) that uses stock price movements as the reinforcement signal. This approach aligns language model outputs with actual market performance.

```mermaid
flowchart LR
    subgraph "RLSP Architecture"
        A["Financial Text Inputs"]
        B["Initial LLM"]
        C["Sentiment Predictions"]
        D["Stock Market"]
        E["Price Movements"]
        F["Reward Function"]
        G["Policy Optimization"]
        H["Improved LLM"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H --> |"Feedback Loop"| B
    end
    
    subgraph "Comparison"
        I["RLHF: Human Feedback"]
        J["RLSP: Stock Price Feedback"]
        
        I --> |"Replaced by"| J
    end
```

### Technical Implementation

1. **Reinforcement Signal**: Instead of human feedback on model outputs, RLSP uses subsequent stock price movements to evaluate the quality of model predictions.

2. **Training Process**:
   - The model makes predictions based on financial texts
   - Real market outcomes provide the reinforcement signal
   - The model is updated to maximize alignment with market movements

3. **Advantages**:
   - Eliminates need for human annotators
   - Directly aligns with financial outcomes
   - Continuous learning from market feedback

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Fine-tuning Pipeline Integration

The fine-tuning methods are integrated into the broader FinNLP data pipeline, connecting data sources to applications through a series of processing steps.

```mermaid
flowchart TD
    subgraph "Data Sources"
        DS1["News Data"]
        DS2["Social Media Data"]
        DS3["Company Announcements"]
        DS4["Market Data"]
    end
    
    subgraph "Data Engineering"
        DE1["Cleaning"]
        DE2["Tokenization"]
        DE3["Prompt Engineering"]
    end
    
    subgraph "Fine-tuning"
        FT1["LoRA Fine-tuning"]
        FT2["RLSP Fine-tuning"]
    end
    
    subgraph "Models"
        M1["Sentiment Analysis Model"]
        M2["Market Prediction Model"]
        M3["Financial Text Generation Model"]
    end
    
    subgraph "Applications"
        A1["Robo Advisor"]
        A2["Quantitative Trading"]
        A3["Low-code Development"]
    end
    
    DS1 --> DE1
    DS2 --> DE1
    DS3 --> DE1
    DE1 --> DE2
    DE2 --> DE3
    DE3 --> FT1
    DE3 --> FT2
    DS4 --> FT1
    DS4 --> FT2
    FT1 --> M1
    FT1 --> M2
    FT2 --> M2
    FT2 --> M3
    M1 --> A1
    M1 --> A2
    M2 --> A2
    M3 --> A3
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Performance Evaluation

Fine-tuned models in FinNLP demonstrate significant improvements over baseline pre-trained models, particularly in financial sentiment analysis tasks.

### Performance Metrics for LoRA Fine-tuning

| Metric | Pre-trained Model | LoRA Fine-tuned Model | Improvement |
|--------|-------------------|------------------------|-------------|
| Overall Accuracy | Moderate | Significantly improved | ✓ |
| Positive Class F1 | Poor | Greatly improved | ✓✓ |
| Negative Class F1 | Poor | Greatly improved | ✓✓ |
| Neutral Class F1 | Good | Slightly improved | ✓ |
| Trading Signal Quality | N/A | Positive results | ✓ |

The improvements in positive and negative sentiment prediction are particularly valuable for quantitative trading applications, as these signals translate more directly into actionable trading decisions.

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Market-Specific Fine-tuning

FinNLP supports fine-tuning for different financial markets, adapting models to the unique characteristics of each market.

```mermaid
flowchart TD
    subgraph "Market-Specific Data"
        D1["US Market Data"]
        D2["Chinese Market Data"]
    end
    
    subgraph "Pre-trained LLMs"
        M1["English LLMs"]
        M2["Chinese LLMs"]
    end
    
    subgraph "Fine-tuning Processes"
        F1["US Market Fine-tuning"]
        F2["Chinese Market Fine-tuning"]
    end
    
    subgraph "Market-Adapted Models"
        R1["US Market Model"]
        R2["Chinese Market Model"]
    end
    
    D1 --> F1
    M1 --> F1
    F1 --> R1
    
    D2 --> F2
    M2 --> F2
    F2 --> R2
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Summary

FinNLP's fine-tuning methods represent a data-centric approach to adapting large language models for financial applications. Key innovations include:

1. **Market-Based Labeling**: Using stock price movements to generate labels for supervised fine-tuning
2. **Parameter Efficiency**: Employing LoRA to reduce trainable parameters by orders of magnitude
3. **Market Reinforcement**: Using RLSP to align model behavior with actual market outcomes
4. **Cross-Market Support**: Fine-tuning models for different financial markets with localized data

These techniques enable FinNLP to deliver accurate, domain-specific language models for financial applications without the prohibitive costs of manual data annotation or full model retraining.

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/mkdocs.yml](docs/FinNLP/mkdocs.yml)
- [docs/FinNLP/site/404.html](docs/FinNLP/site/404.html)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/jupyter/Data_Sources_Company_Announcement/index.html](docs/FinNLP/site/jupyter/Data_Sources_Company_Announcement/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)

</details>



## Overview

This document provides a detailed explanation of the financial applications built using the FinNLP framework. Applications represent the final layer in the FinNLP architecture, leveraging the data collection, processing, and language model capabilities to deliver practical financial tools. These applications demonstrate the real-world utility of applying large language models to financial data.

For information about the data sources that feed these applications, see [Data Sources](#2). For details about the language models used, see [Language Models](#4).

## Applications Architecture

The FinNLP applications layer transforms processed financial data and language model outputs into actionable financial tools. The applications are designed to operate on top of the core FinNLP infrastructure, consuming the outputs of language models that have processed financial data.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        DS["Data Sources"] --> DE["Data Engineering"]
        DE --> LLMs["Large Language Models"]
    end
    
    LLMs --> Apps["Applications Layer"]
    
    subgraph "Applications"
        Apps --> RA["Robo Advisor"]
        Apps --> QT["Quantitative Trading"]
        Apps --> LCD["Low-code Development"]
    end
    
    subgraph "End Users"
        RA --> Investors["Investors"]
        QT --> Traders["Traders"]
        LCD --> Developers["Financial Developers"]
    end
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Robo Advisor

### Purpose and Functionality

The Robo Advisor application provides automated investment advice by analyzing financial news, company announcements, and market trends using large language models. It can produce investment recommendations, portfolio analyses, and market insights without human intervention.

```mermaid
flowchart TD
    subgraph "Robo Advisor System"
        News["News Data"] --> SA["Sentiment Analysis"]
        Social["Social Media"] --> SA
        Filings["Company Filings"] --> FA["Financial Analysis"]
        Market["Market Data"] --> FA
        
        SA --> NLP["LLM Processing"]
        FA --> NLP
        
        NLP --> RS["Recommendation System"]
        
        RS --> IR["Investment Recommendations"]
        RS --> PA["Portfolio Analysis"]
        RS --> MI["Market Insights"]
    end
    
    subgraph "Implementation Versions"
        RV1["chatgpt-robo-advisor-v1"]
        RV2["chatgpt-robo-advisor-v2"]
    end
    
    IR --> UI["User Interface"]
    PA --> UI
    MI --> UI
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md, docs/FinNLP/mkdocs.yml

### Implementation

The Robo Advisor is implemented in two versions:

1. **chatgpt-robo-advisor-v1**: Initial implementation focusing on basic investment advice
2. **chatgpt-robo-advisor-v2**: Enhanced implementation with more sophisticated recommendation capabilities

The Robo Advisor processes financial news and can analyze their impact on stock prices, providing investment recommendations. As demonstrated in the documentation, the system has successfully predicted stock price movements by analyzing news about companies such as Apple.

### Use Case Example

In a typical use case, the Robo Advisor:
1. Ingests financial news about a company
2. Analyzes the sentiment and potential impact on stock price
3. Generates investment advice based on this analysis
4. Presents recommendations to the investor

## Quantitative Trading

### Purpose and Functionality

The Quantitative Trading application leverages natural language processing to develop trading signals and strategies based on financial text data. It transforms text data from news, social media, and company announcements into sentiment factors that can be used for algorithmic trading.

```mermaid
flowchart TD
    subgraph "Quantitative Trading System"
        FinText["Financial Text Data"] --> NLP["LLM Processing"]
        
        NLP --> SF["Sentiment Factors"]
        MarketData["Market Data"] --> PF["Price Factors"]
        
        SF --> TS["Trading Signals"]
        PF --> TS
        
        TS --> BT["Backtesting"]
        TS --> RT["Real-time Trading"]
        
        BT --> Perf["Performance Analytics"]
        RT --> Perf
    end
    
    subgraph "Implementation Versions"
        TV1["chatgpt-trading-v1"]
        TV2["chatgpt-trading-v2"]
    end
    
    FinText --> |"Sources"| News["News"]
    FinText --> |"Sources"| Social["Social Media"]
    FinText --> |"Sources"| Filings["Company Filings"]
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md, docs/FinNLP/mkdocs.yml

### Implementation

The Quantitative Trading application is implemented in two versions:

1. **chatgpt-trading-v1**: Initial implementation focusing on basic sentiment analysis for trading
2. **chatgpt-trading-v2**: Enhanced implementation with more sophisticated factor creation and strategy development

The application has demonstrated promising results, with trading signals generated from sentiment analysis of social media data (particularly Twitter/stocknet-dataset) showing positive performance. The documentation indicates that combining sentiment factors with traditional price factors can yield even better trading results.

### Sentiment Factor Creation

The system creates sentiment factors by:
1. Collecting text data from various sources (news, social media, filings)
2. Processing the text using large language models to extract sentiment
3. Transforming sentiment into numerical factors usable in trading algorithms
4. Combining sentiment factors with traditional market factors for enhanced strategies

## Low-code Development

### Purpose and Functionality

The Low-code Development application enables financial analysts and developers to quickly create and deploy financial models and applications with minimal coding. It leverages large language models to generate code based on high-level specifications, accelerating the development of financial software.

```mermaid
flowchart TD
    subgraph "Low-code Development System"
        Req["Requirements Specification"] --> NLU["Natural Language Understanding"]
        
        NLU --> CG["Code Generation"]
        
        CG --> FC["Factor Creation Code"]
        CG --> AC["Analysis Code"]
        CG --> TC["Trading Algorithm Code"]
        
        FC --> Testing["Testing & Validation"]
        AC --> Testing
        TC --> Testing
        
        Testing --> Deployment["Deployment"]
    end
    
    subgraph "Implementation Versions"
        LV1["chatgpt-low-code-development-v1"]
        LV2["chatgpt-low-code-development-v2"]
    end
    
    Templates["Code Templates"] --> CG
    Libraries["Financial Libraries"] --> CG
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md, docs/FinNLP/mkdocs.yml

### Implementation

The Low-code Development application is implemented in two versions:

1. **chatgpt-low-code-development-v1**: Initial implementation focusing on basic code generation
2. **chatgpt-low-code-development-v2**: Enhanced implementation with more sophisticated code generation capabilities

### Use Cases

The Low-code Development application supports various financial development scenarios:

1. **Factor Development**: Generate code for creating and testing trading factors
2. **Data Analysis**: Create analysis scripts for financial data processing
3. **Trading Algorithms**: Develop trading strategy implementations
4. **Visualization**: Generate code for financial data visualization

This application significantly accelerates development time, allowing financial professionals to focus more on strategy and less on coding details.

## Integration with FinNLP Ecosystem

The applications layer integrates with the broader FinNLP ecosystem as shown in the following diagram:

```mermaid
flowchart TD
    subgraph "Data Sources Layer"
        News["News Sources"]
        Social["Social Media"]
        Filings["Company Filings"]
        Trends["Market Trends"]
    end
    
    subgraph "Data Engineering Layer"
        Cleaning["Data Cleaning"]
        TokenProc["Tokenization Processing"]
        PromptEng["Prompt Engineering"]
    end
    
    subgraph "LLM Layer"
        FineTuned["Fine-tuned Models"]
        PreTrained["Pre-trained Models"]
        API["LLM APIs"]
    end
    
    subgraph "Applications Layer"
        RoboAdv["Robo Advisor"]
        QuantTrade["Quantitative Trading"]
        LowCode["Low-code Development"]
    end
    
    News --> Cleaning
    Social --> Cleaning
    Filings --> Cleaning
    Trends --> Cleaning
    
    Cleaning --> TokenProc
    TokenProc --> PromptEng
    
    PromptEng --> FineTuned
    PromptEng --> PreTrained
    PromptEng --> API
    
    FineTuned --> RoboAdv
    PreTrained --> RoboAdv
    API --> RoboAdv
    
    FineTuned --> QuantTrade
    PreTrained --> QuantTrade
    API --> QuantTrade
    
    FineTuned --> LowCode
    PreTrained --> LowCode
    API --> LowCode
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/mkdocs.yml

## Implementation Details

The applications are built using modular architecture that allows them to leverage various components of the FinNLP ecosystem. They can utilize different language models depending on the specific requirements and constraints of each use case.

The application layer connects to the rest of the FinNLP system as follows:

1. **Data Input**: Applications consume processed data from the Data Engineering layer, which has been cleaned, tokenized, and formatted with appropriate prompts.

2. **Model Integration**: Applications leverage the outputs of language models, which can be either fine-tuned models specifically trained for financial tasks, pre-trained models, or external LLM APIs.

3. **Output Generation**: Applications transform model outputs into actionable insights, recommendations, trading signals, or code, depending on the specific application.

## Future Development

The Applications layer of FinNLP is designed to be extensible, allowing for the development of additional financial applications beyond the three core applications described in this document. Potential future applications could include:

1. **Risk Management Tools**: Applications for assessing and managing financial risk
2. **Regulatory Compliance**: Tools for ensuring compliance with financial regulations
3. **Personalized Financial Planning**: Systems for individual financial planning and advice
4. **Market Simulation**: Tools for simulating market conditions and testing strategies

## Conclusion

The Applications layer represents the culmination of the FinNLP pipeline, demonstrating practical uses of large language models in finance. By combining data from various sources, processing it appropriately, and applying sophisticated language models, these applications provide valuable tools for investors, traders, and financial developers.

The modular architecture of the system allows for continuous improvement and extension of the applications as language model technology and financial data processing techniques advance.

---

# Page: Robo Advisor

# Robo Advisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)

</details>



The Robo Advisor is a financial advisory application built on top of the FinNLP framework that leverages Large Language Models (LLMs) to analyze financial news and social media data, providing investment recommendations similar to human financial advisors. This document describes the architecture, components, and functionality of the Robo Advisor system within the FinNLP ecosystem.

For information about quantitative trading applications that use similar underlying technology, see [Quantitative Trading](#5.2). For low-code development that enables rapid implementation of financial applications, see [Low-code Development](#5.3).

## 1. Overview and Purpose

The Robo Advisor serves as an automated investment advisor that can analyze financial news, market trends, and company announcements to make investment recommendations. Unlike traditional robo-advisors that typically focus on portfolio allocation based on predefined rules, the FinNLP Robo Advisor uses natural language understanding to interpret financial news and predict market movements.

Key capabilities of the Robo Advisor include:
- Analysis of news articles to identify potential market impacts
- Interpretation of financial data in natural language
- Generation of investment recommendations with supporting rationale
- Processing of user queries about financial markets in natural language

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        News["Financial News Sources"]
        SocialMedia["Social Media Data"]
        UserQuery["User Investment Queries"]
    end
    
    subgraph "FinNLP Processing"
        DataCollection["Data Collection Layer"]
        NLP["NLP Processing & Analysis"]
        LLM["LLM-based Reasoning"]
    end
    
    subgraph "Robo Advisor Output"
        Analysis["Market Analysis"]
        Recommendation["Investment Recommendations"]
        Explanation["Explanations & Rationale"]
    end
    
    News --> DataCollection
    SocialMedia --> DataCollection
    UserQuery --> NLP
    
    DataCollection --> NLP
    NLP --> LLM
    LLM --> Analysis
    LLM --> Recommendation
    LLM --> Explanation
```

Sources: [docs/FinNLP/docs/index.md:108-113](), [docs/FinNLP/docs/zh/index.md:107-112]()

## 2. System Architecture

The Robo Advisor is built as an application layer on top of the FinNLP framework. It integrates with the data collection, processing, and language model components to provide financial advice.

```mermaid
flowchart TD
    subgraph "Data Sources"
        News["News Downloaders"]
        Social["Social Media Downloaders"]
        Filings["Company Filings"]
        Trends["Market Trends"]
    end
    
    subgraph "Data Engineering"
        Cleaning["Data Cleaning"]
        Tokenization["Tokenization"]
        PromptEng["Prompt Engineering"]
    end
    
    subgraph "Language Models"
        API["LLM APIs"]
        FineTuned["Fine-tuned Models"]
        LoRA["LoRA Fine-tuning"]
        RLSP["RLSP Fine-tuning"]
    end
    
    subgraph "Robo Advisor Application"
        NLUnderstanding["Natural Language Understanding"]
        FinancialAnalysis["Financial Data Analysis"]
        RecommendationGen["Recommendation Generation"]
        UserInterface["User Interaction Layer"]
    end
    
    News --> Cleaning
    Social --> Cleaning
    Filings --> Cleaning
    Trends --> Cleaning
    
    Cleaning --> Tokenization
    Tokenization --> PromptEng
    
    PromptEng --> API
    PromptEng --> FineTuned
    
    API --> NLUnderstanding
    FineTuned --> NLUnderstanding
    
    NLUnderstanding --> FinancialAnalysis
    FinancialAnalysis --> RecommendationGen
    RecommendationGen --> UserInterface
```

Sources: [docs/FinNLP/docs/index.md:10-20](), [docs/FinNLP/docs/zh/index.md:7-19]()

## 3. Data Flow and Processing

The Robo Advisor processes data through multiple stages, from collection to recommendation generation:

1. **Data Collection**: Gathers relevant financial news, social media posts, and market data
2. **Text Processing**: Cleans and tokenizes the collected text data
3. **Prompt Engineering**: Formulates effective prompts for the LLM to generate useful responses
4. **LLM Analysis**: Processes the data through a large language model to extract insights
5. **Recommendation Generation**: Formulates investment advice based on the analysis
6. **User Presentation**: Presents the advice in a user-friendly format with explanations

```mermaid
sequenceDiagram
    participant DS as "Data Sources"
    participant DC as "Data Collector"
    participant DP as "Data Processor"
    participant PE as "Prompt Engineer"
    participant LLM as "Large Language Model"
    participant RG as "Recommendation Generator"
    participant UI as "User Interface"
    
    DS->>DC: Raw financial news & data
    DC->>DP: Collected data
    DP->>PE: Processed & cleaned data
    PE->>LLM: Engineered prompts with data
    LLM->>RG: Analysis & insights
    RG->>UI: Investment recommendations
    UI->>User: Presented advice with rationale
```

Sources: [docs/FinNLP/docs/index.md:10-20](), [docs/FinNLP/site/index.html:317-339]()

## 4. Integration with FinNLP Ecosystem

The Robo Advisor is tightly integrated with the FinNLP ecosystem, leveraging various components:

### 4.1 Data Sources Utilized

The Robo Advisor can process data from multiple sources supported by FinNLP:

| Data Source Type | Examples | Purpose in Robo Advisor |
|------------------|----------|-------------------------|
| News Sources | Yahoo Finance, Reuters, CNBC | Obtain financial news for market analysis |
| Social Media | StockTwits, Reddit, Twitter | Gauge market sentiment |
| Company Filings | SEC Filings, Juchao Announcements | Analyze company fundamentals |
| Market Trends | Google Trends, Baidu Index | Track interest in companies/products |

### 4.2 Language Models Integration

The Robo Advisor can utilize different language model approaches depending on deployment requirements:

1. **API-based Models**: Uses external APIs like ChatGPT for analysis
2. **Fine-tuned Models**: Employs models specifically tuned for financial text
3. **LoRA Fine-tuning**: Leverages low-rank adaptation for efficient model customization

```mermaid
flowchart LR
    subgraph "Model Types"
        API["API-based Models"]
        FineTuned["Fine-tuned Models"]
    end
    
    subgraph "Fine-tuning Methods"
        LoRA["Low-Rank Adaptation (LoRA)"]
        RLSP["Reinforcement Learning on Stock Prices"]
    end
    
    subgraph "Robo Advisor Components"
        Analyzer["Financial Text Analyzer"]
        Predictor["Market Predictor"]
        Recommender["Investment Recommender"]
    end
    
    API --> Analyzer
    FineTuned --> Analyzer
    
    LoRA --> FineTuned
    RLSP --> FineTuned
    
    Analyzer --> Predictor
    Predictor --> Recommender
```

Sources: [docs/FinNLP/docs/index.md:79-98](), [docs/FinNLP/docs/zh/index.md:78-97]()

## 5. Versions and Implementation

The Robo Advisor has multiple versions with increasing capabilities:

### 5.1 Robo Advisor v1

The first version focuses on basic news analysis and simple investment recommendations. It primarily uses ChatGPT to process financial news and generate investment advice for specific stocks.

### 5.2 Robo Advisor v2

The enhanced version incorporates more data sources and improved analysis capabilities. It can process multiple data types (news, social media, filings) and provides more nuanced investment recommendations.

```mermaid
flowchart TB
    subgraph "v1 Capabilities"
        NewsAnalysis_v1["News Analysis"]
        SimpleRecommendation["Simple Recommendations"]
        SingleStock["Single Stock Focus"]
    end
    
    subgraph "v2 Enhancements"
        MultiSourceAnalysis["Multi-Source Analysis"]
        SentimentIntegration["Sentiment Integration"]
        PortfolioAdvice["Portfolio-level Advice"]
        DetailedRationale["Detailed Rationale"]
    end
    
    v1["Robo Advisor v1"] --> NewsAnalysis_v1
    v1 --> SimpleRecommendation
    v1 --> SingleStock
    
    v2["Robo Advisor v2"] --> MultiSourceAnalysis
    v2 --> SentimentIntegration
    v2 --> PortfolioAdvice
    v2 --> DetailedRationale
```

Sources: [docs/FinNLP/site/index.html:317-354]()

## 6. Example Use Case

A typical use case of the Robo Advisor involves analyzing recent news about a company like Apple and providing investment recommendations based on that analysis.

### 6.1 News Analysis Process

```mermaid
flowchart LR
    subgraph "Input Data"
        News["Recent News Articles"]
        HistoricalData["Historical Market Data"]
        CompanyInfo["Company Information"]
    end
    
    subgraph "Processing Steps"
        Aggregation["Data Aggregation"]
        Cleaning["Text Cleaning"]
        Analysis["Sentiment & Content Analysis"]
        Correlation["Historical Correlation Check"]
        Prediction["Market Impact Prediction"]
    end
    
    subgraph "Output"
        Recommendation["Investment Recommendation"]
        Explanation["Detailed Explanation"]
        RiskAssessment["Risk Assessment"]
    end
    
    News --> Aggregation
    HistoricalData --> Aggregation
    CompanyInfo --> Aggregation
    
    Aggregation --> Cleaning
    Cleaning --> Analysis
    Analysis --> Correlation
    Correlation --> Prediction
    
    Prediction --> Recommendation
    Prediction --> Explanation
    Prediction --> RiskAssessment
```

### 6.2 Example Recommendation Flow

1. User queries about investment potential for Apple stock
2. System collects recent news articles about Apple
3. LLM analyzes the content and sentiment of the articles
4. System correlates news patterns with historical stock movements
5. LLM generates investment recommendation with supporting rationale
6. User receives personalized investment advice with explanation

Sources: [docs/FinNLP/docs/index.md:108-113](), [docs/FinNLP/docs/zh/index.md:107-112]()

## 7. Key Advantages

The LLM-powered Robo Advisor offers several advantages over traditional rule-based systems:

1. **Natural language understanding**: Can process unstructured text data from multiple sources
2. **Nuanced analysis**: Captures subtle implications in financial news that rule-based systems might miss
3. **Explainable recommendations**: Provides reasoning behind investment advice in natural language
4. **Adaptability**: Can quickly adapt to new types of financial information and market conditions
5. **Personalization**: Can tailor recommendations based on user preferences and risk tolerance

## 8. Limitations and Considerations

Despite its capabilities, users should be aware of certain limitations:

1. **Model limitations**: LLMs may occasionally generate plausible-sounding but incorrect analyses
2. **Market unpredictability**: Financial markets are inherently unpredictable, and no advisor (human or AI) can guarantee results
3. **Data dependency**: Quality of recommendations depends on the quality and recency of input data
4. **Regulatory considerations**: Automated financial advice may be subject to regulatory requirements in different jurisdictions

**Disclaimer**: As noted in the project documentation, the Robo Advisor is shared for academic purposes under MIT education license. It does not constitute financial advice, and is not a recommendation to trade real money. Users should consult financial professionals before making investment decisions.

Sources: [docs/FinNLP/docs/index.md:6-7](), [docs/FinNLP/docs/zh/index.md:3-5]()

---

# Page: Quantitative Trading

# Quantitative Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)

</details>



## Purpose and Scope

This document covers the Quantitative Trading application within the FinNLP framework. It explains how financial natural language processing capabilities can be leveraged to create trading signals and implement trading strategies based on sentiment analysis from various financial text sources. For related applications such as investment advice, see [Robo Advisor](#5.1), and for tools to develop trading algorithms more efficiently, see [Low-code Development](#5.3).

## Overview

The Quantitative Trading module transforms text-based financial information into actionable trading signals through sentiment analysis. By analyzing news, social media posts, and company announcements, the system generates sentiment factors that can be used alone or combined with traditional price factors to inform trading decisions.

```mermaid
flowchart TD
    subgraph "Data Sources"
        News["News Sources"]
        Social["Social Media"]
        Filings["Company Filings"]
    end
    
    subgraph "Sentiment Analysis"
        LLMs["Large Language Models"]
        FinTuned["Fine-tuned Financial Models"]
    end
    
    subgraph "Signal Generation"
        SentimentFactors["Sentiment Factors"]
        PriceFactors["Price Factors"]
        CombinedSignals["Combined Trading Signals"]
    end
    
    subgraph "Trading Execution"
        Strategy["Trading Strategy"]
        Backtesting["Backtesting"]
        LiveTrading["Live Trading"]
    end
    
    News --> LLMs
    Social --> LLMs
    Filings --> LLMs
    
    LLMs --> FinTuned
    FinTuned --> SentimentFactors
    PriceFactors --> CombinedSignals
    SentimentFactors --> CombinedSignals
    
    CombinedSignals --> Strategy
    Strategy --> Backtesting
    Strategy --> LiveTrading
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Architecture

The Quantitative Trading system in FinNLP creates a pipeline from text data to trading signals through several processing stages. It leverages sentiment analysis on financial texts to generate trading signals that can be used independently or combined with traditional price-based factors.

```mermaid
classDiagram
    class "Data_Collection" {
        +download_data()
        +process_text()
        +create_dataframe()
    }
    
    class "Sentiment_Analysis" {
        +analyze_sentiment()
        +calculate_scores()
        +generate_labels()
    }
    
    class "Factor_Construction" {
        +build_sentiment_factor()
        +build_price_factor()
        +combine_factors()
    }
    
    class "Signal_Generation" {
        +generate_signals()
        +apply_thresholds()
        +optimize_parameters()
    }
    
    class "Strategy_Implementation" {
        +execute_trades()
        +calculate_returns()
        +evaluate_performance()
    }
    
    Data_Collection --> Sentiment_Analysis
    Sentiment_Analysis --> Factor_Construction
    Factor_Construction --> Signal_Generation
    Signal_Generation --> Strategy_Implementation
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/site/index.html

### Data Flow

The quantitative trading module processes data through the following stages:

1. **Data Collection**: Gathering financial texts from various sources including news, social media, and company announcements
2. **Text Preprocessing**: Cleaning and formatting texts for sentiment analysis
3. **Sentiment Analysis**: Using LLMs to analyze text sentiment (positive, negative, or neutral)
4. **Factor Construction**: Building sentiment factors from analysis results
5. **Signal Generation**: Converting sentiment factors into actionable trading signals
6. **Strategy Execution**: Implementing trading rules based on the generated signals

### Sentiment Analysis Methods

Two primary approaches are used for sentiment analysis in the quantitative trading module:

1. **Fine-tuned LLMs with LoRA**: Using Low-Rank Adaptation to fine-tune language models on financial data, reducing trainable parameters from 6.17B to 3.67M
2. **Reinforcement Learning on Stock Prices (RLSP)**: Using price movements as feedback signals to train the model

## Implementation Details

The implementation of the quantitative trading module involves several specialized components that work together to transform financial text data into trading signals.

### Trading Signal Generation

The system generates trading signals through the following process:

1. Text data is collected from various sources
2. Sentiment analysis is performed using fine-tuned models
3. Sentiment scores are converted to factors
4. Trading signals are generated based on sentiment factors and/or price factors

This process can be customized with different thresholds, time windows, and combination methods.

### Performance Results

The documentation mentions positive results from signals generated by ChatGPT when applied to the stocknet-dataset, which contains Twitter data for 87 stocks from 2014 to 2015.

| Strategy Type | Description | Performance |
|---------------|-------------|-------------|
| Twitter Sentiment Only | Trading based only on sentiment from Twitter data | Good results |
| ChatGPT Signals | Trading signals generated by ChatGPT analysis | Excellent results |
| Combined Factors | Sentiment factors combined with price factors | Better results |

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/site/index.html

## Case Study: Twitter Sentiment Trading

The documentation highlights a case study using the stocknet-dataset, demonstrating how Twitter sentiment can be used to generate effective trading signals.

```mermaid
flowchart LR
    subgraph "Data Processing"
        TD["Twitter Data"]
        PP["Text Preprocessing"]
        SA["Sentiment Analysis"]
    end
    
    subgraph "Signal Generation"
        SF["Sentiment Factor"]
        PF["Price Factor"]
        CS["Combined Signal"]
    end
    
    subgraph "Trading Results"
        ST["Sentiment-Only Trading"]
        CT["Combined-Factor Trading"]
        PM["Performance Metrics"]
    end
    
    TD --> PP
    PP --> SA
    SA --> SF
    SF --> CS
    PF --> CS
    
    SF --> ST
    CS --> CT
    ST --> PM
    CT --> PM
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/site/index.html

### Sentiment vs Price Factors

The trading results indicate that:

1. LLM-generated sentiment factors alone can produce good trading results
2. Combined factors (sentiment + price) can achieve better results
3. Original LLM outputs tend to be neutral, but fine-tuning improves classification of positive and negative sentiments, which are more useful for trading

## Fine-Tuning for Quantitative Trading

The system employs specialized fine-tuning methods to improve sentiment analysis for trading applications:

1. **Market-based Labeling**: Using stock price changes after news events as labels for sentiment training data
2. **Threshold-based Classification**: Dividing price changes into positive, negative, and neutral categories based on thresholds
3. **LoRA Fine-tuning**: Applying Low-Rank Adaptation technique to efficiently fine-tune large language models

This approach shows significant improvements in sentiment classification accuracy, particularly for positive and negative labels, which are most valuable for trading.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        FN["Financial News"]
        SP["Stock Prices"]
        PriceChange["Price Change Calculation"]
        Labels["Sentiment Labels"]
    end
    
    subgraph "Model Fine-Tuning"
        PT["Pre-trained LLM"]
        Lora["LoRA Adaptation"]
        FineTuned["Fine-tuned Model"]
        Eval["Performance Evaluation"]
    end
    
    subgraph "Trading Application"
        LiveText["New Financial Text"]
        SentimentAnalysis["Sentiment Analysis"]
        TradingSignals["Trading Signals"]
    end
    
    FN --> PriceChange
    SP --> PriceChange
    PriceChange --> Labels
    
    Labels --> Lora
    PT --> Lora
    Lora --> FineTuned
    FineTuned --> Eval
    
    LiveText --> SentimentAnalysis
    FineTuned --> SentimentAnalysis
    SentimentAnalysis --> TradingSignals
```

Sources: docs/FinNLP/docs/index.md, docs/FinNLP/docs/zh/index.md

## Alternative Approach: Reinforcement Learning

The system also implements a Reinforcement Learning on Stock Prices (RLSP) approach as an alternative to traditional supervised fine-tuning:

1. Instead of human feedback (as in RLHF), stock price movements serve as the reinforcement signal
2. The model learns to generate predictions that align with subsequent price movements
3. This creates a self-improving system that adapts to market conditions

This approach replaces the need for manual labeling of sentiment data, allowing the model to learn directly from market outcomes.

## Practical Usage

To use the Quantitative Trading module effectively:

1. **Data Collection**: Gather relevant financial text data for your target stocks
2. **Model Selection**: Choose between pre-trained, API-based, or fine-tuned models
3. **Factor Construction**: Build sentiment factors based on model outputs
4. **Signal Generation**: Convert sentiment factors to trading signals
5. **Strategy Implementation**: Apply signals to create trading rules
6. **Backtesting**: Test strategies on historical data before live deployment

The documentation references specific implementation modules:
- chatgpt-trading-v1
- chatgpt-trading-v2

These modules likely contain example implementations and tools to facilitate the development of sentiment-based trading strategies.

## Conclusion

The Quantitative Trading module in FinNLP demonstrates how large language models can be effectively applied to financial markets through sentiment analysis. By extracting trading signals from various text sources, the system provides a novel approach to quantitative trading that complements traditional price-based methods.

Key advantages include:
- Access to market sentiment that may not be fully reflected in price data
- Ability to process diverse text sources (news, social media, filings)
- Options to combine sentiment factors with traditional price factors
- Specialized fine-tuning methods that optimize models for financial applications

The documented results suggest that LLM-generated signals can be valuable components of trading strategies, potentially offering improved performance when combined with traditional approaches.

---

# Page: Low-code Development

# Low-code Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)

</details>



## Purpose and Scope

This document describes the Low-code Development application within the FinNLP framework. The Low-code Development system enables financial professionals and developers to leverage Large Language Models (LLMs) to generate code for financial applications with minimal manual coding effort. This system allows users to express their requirements in natural language and obtain functional code for tasks such as factor development, data processing, and algorithmic trading strategies.

For information about other applications built with FinNLP, see [Robo Advisor](#5.1) and [Quantitative Trading](#5.2).

## Architecture Overview

Low-code Development is positioned as one of the primary applications in the FinNLP ecosystem. It leverages the LLMs that have been trained or fine-tuned on financial data to translate natural language descriptions into executable code.

### Position in FinNLP System

```mermaid
flowchart TD
    subgraph "FinNLP Framework"
        DataSources["Data Sources"]
        DataEngineering["Data Engineering"]
        LLMs["Large Language Models"]
        
        DataSources --> DataEngineering
        DataEngineering --> LLMs
        
        subgraph "Applications"
            RoboAdvisor["Robo Advisor"]
            QuantTrading["Quantitative Trading"]
            LowCode["Low-code Development"]
            
            LLMs --> RoboAdvisor
            LLMs --> QuantTrading
            LLMs --> LowCode
        end
    end

    User["Financial Professional/Developer"] --> |"Provides natural language requirements"| LowCode
    LowCode --> |"Generates code"| CodeOutput["Executable Financial Code"]
```

Sources: The diagram is based on the system architecture overview provided in the document introduction.

## Low-code Development Workflow

The Low-code Development workflow involves translating natural language descriptions of financial code requirements into executable code using LLMs trained on financial data.

```mermaid
sequenceDiagram
    participant User as "Financial Professional"
    participant Interface as "Low-code Interface"
    participant LLM as "Financial LLMs"
    participant Executor as "Code Executor/Evaluator"
    
    User->>Interface: Input natural language requirement
    Interface->>LLM: Process requirement
    LLM->>Interface: Generate code
    Interface->>User: Display generated code
    User->>Interface: Adjust/refine requirement
    Interface->>LLM: Process refined requirement
    LLM->>Interface: Update generated code
    User->>Interface: Accept code
    Interface->>Executor: Execute code
    Executor->>User: Return results
```

Sources: This workflow diagram is derived from the general description of Low-code Development in the documentation.

## Natural Language to Code Translation

The core capability of the Low-code Development system is its ability to translate natural language requirements into executable code. The following diagram illustrates this translation process.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL1["Factor description"]
        NL2["Trading strategy description"]
        NL3["Data processing request"]
    end
    
    subgraph "LLM Processing"
        Tokenization["Tokenization and Embedding"]
        ContextRetrieval["Financial Context Retrieval"]
        CodeGeneration["Code Generation"]
    end
    
    subgraph "Code Entity Space"
        CE1["Factor class/function"]
        CE2["Trading strategy function"]
        CE3["Data processing pipeline"]
    end
    
    NL1 --> Tokenization
    NL2 --> Tokenization
    NL3 --> Tokenization
    
    Tokenization --> ContextRetrieval
    ContextRetrieval --> CodeGeneration
    
    CodeGeneration --> CE1
    CodeGeneration --> CE2
    CodeGeneration --> CE3
```

Sources: This diagram represents the conceptual process of translating natural language to code in the Low-code Development system.

## Use Cases and Examples

### Factor Development

One of the primary use cases for Low-code Development in FinNLP is the creation of financial factors for quantitative trading models.

```mermaid
flowchart LR
    subgraph "User Input"
        NL["Create a momentum factor that calculates the 20-day return and normalize it by the 60-day volatility"]
    end
    
    subgraph "Generated Code"
        Code["def momentum_factor(price_data):
    # Calculate 20-day returns
    returns_20d = price_data.pct_change(20)
    
    # Calculate 60-day volatility
    volatility_60d = price_data.pct_change().rolling(60).std()
    
    # Normalize returns by volatility
    normalized_momentum = returns_20d / volatility_60d
    
    return normalized_momentum"]
    end
    
    NL --> LLM["Financial LLM"] --> Code
```

Sources: This example is based on the general capabilities described for Low-code Development in the documentation.

### Trading Strategy Development

Another important use case is the development of trading strategies.

```mermaid
flowchart LR
    subgraph "User Input"
        NL["Create a mean reversion strategy that buys when the price is below the 30-day moving average by more than 2 standard deviations and sells when it crosses back above the moving average"]
    end
    
    subgraph "Generated Code"
        Code["def mean_reversion_strategy(price_data):
    # Calculate 30-day moving average
    ma_30d = price_data.rolling(30).mean()
    
    # Calculate standard deviation
    std_30d = price_data.rolling(30).std()
    
    # Generate buy signals
    buy_signals = price_data < (ma_30d - 2 * std_30d)
    
    # Generate sell signals
    sell_signals = price_data > ma_30d
    
    return buy_signals, sell_signals"]
    end
    
    NL --> LLM["Financial LLM"] --> Code
```

Sources: This example illustrates the code generation capabilities for trading strategies.

## Components of the Low-code Development System

The Low-code Development system consists of several key components that work together to translate natural language into executable code.

```mermaid
flowchart TD
    subgraph "Low-code Development System"
        UserInterface["User Interface"]
        NLProcessor["Natural Language Processor"]
        CodeGenerator["Code Generator"]
        CodeExecutor["Code Executor"]
        FeedbackSystem["Feedback System"]
    end
    
    subgraph "FinNLP Components"
        FinancialLLMs["Financial LLMs"]
        DataSources["Financial Data Sources"]
    end
    
    User["User"] --> UserInterface
    UserInterface --> NLProcessor
    NLProcessor --> FinancialLLMs
    FinancialLLMs --> CodeGenerator
    CodeGenerator --> UserInterface
    UserInterface --> CodeExecutor
    CodeExecutor --> DataSources
    DataSources --> CodeExecutor
    CodeExecutor --> UserInterface
    UserInterface --> FeedbackSystem
    FeedbackSystem --> FinancialLLMs
```

Sources: This component diagram is derived from common patterns in low-code development systems using LLMs, applied to the FinNLP context.

## Integration with Financial Data Sources

The Low-code Development system integrates with various financial data sources provided by FinNLP to enable the generated code to access and process financial data.

```mermaid
flowchart TD
    subgraph "Low-code Development"
        CodeGenerator["Code Generator"]
        GeneratedCode["Generated Code"]
    end
    
    subgraph "Financial Data Sources"
        News["News APIs"]
        SocialMedia["Social Media APIs"]
        CompanyAnnouncements["Company Announcements"]
        Trends["Market Trends"]
    end
    
    CodeGenerator --> GeneratedCode
    GeneratedCode --> News
    GeneratedCode --> SocialMedia
    GeneratedCode --> CompanyAnnouncements
    GeneratedCode --> Trends
```

Sources: This integration diagram is based on the data sources documented in the FinNLP system.

## Technical Implementation Details

The Low-code Development system's implementation consists of several key components that work together to provide a seamless code generation experience for financial applications.

| Component | Description | Responsibility |
|-----------|-------------|----------------|
| User Interface | Web-based or API interface for users to input requirements | Receives natural language inputs and displays generated code |
| Natural Language Processor | Component for processing natural language requirements | Extracts key features and intents from user requirements |
| Code Generator | LLM-based code generation engine | Translates processed requirements into executable code |
| Code Executor | Runtime environment for executing generated code | Executes the generated code against financial data |
| Feedback System | Mechanism for refining generated code | Collects user feedback to improve code generation |

Sources: These components are inferred from the general architecture of Low-code Development systems using LLMs.

## Version Evolution

The Low-code Development system in FinNLP has evolved over time, with two main versions available.

| Version | Features | Improvements |
|---------|----------|--------------|
| v1 | Basic code generation for common financial tasks | Initial implementation with support for factor development |
| v2 | Enhanced code generation with more complex financial logic | Improved context understanding and code quality |

Sources: The existence of two versions is indicated by the links to chatgpt-low-code-development-v1 and chatgpt-low-code-development-v2 in the documentation.

## Benefits of Low-code Development in Finance

The Low-code Development system provides several benefits for financial professionals and developers:

1. **Increased Development Speed**: Generate working code in seconds rather than hours or days
2. **Reduced Technical Barrier**: Allow financial experts without deep programming knowledge to create sophisticated analyses
3. **Standardization**: Generate code that follows best practices and consistent patterns
4. **Iterative Refinement**: Quickly refine code through natural language feedback
5. **Knowledge Transfer**: Learn coding techniques through the generated examples

Sources: These benefits are derived from the general capabilities of Low-code Development systems using LLMs in financial contexts.

## Limitations and Considerations

While the Low-code Development system provides powerful capabilities, users should be aware of certain limitations:

1. Generated code should be reviewed before use in production systems
2. Complex or highly specialized financial algorithms may require manual refinement
3. The quality of generated code depends on the clarity of the natural language description
4. Generated code performance should be evaluated against financial benchmarks
5. Some financial regulatory requirements may necessitate human oversight

Sources: These considerations represent standard best practices when using LLM-generated code in financial applications.

## Conclusion

The Low-code Development application in FinNLP provides a powerful tool for financial professionals and developers to rapidly create code for financial applications. By leveraging LLMs trained on financial data, it enables users to express their requirements in natural language and obtain functional code with minimal manual coding effort. This capability accelerates development, reduces technical barriers, and enables more financial experts to harness the power of algorithmic analysis and trading.
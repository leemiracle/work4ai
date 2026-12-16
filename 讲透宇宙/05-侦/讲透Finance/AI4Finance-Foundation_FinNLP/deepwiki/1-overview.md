<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · page 1 Overview · fetched 2026-11-12 -->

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


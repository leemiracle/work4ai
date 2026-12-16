<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 5 Data Pipeline · fetched 2026-11-12 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



The FinMem-LLM-StockTrading data pipeline is responsible for acquiring, processing, and preparing financial data for use by the trading agent. This document explains the components and workflow of the data pipeline, focusing on how SEC filings and market data are processed to create structured inputs for the LLMAgent.

For information on how the agent uses this data to make trading decisions, see [Agent System](#3).

## Overview of the Data Pipeline

The data pipeline in FinMem consists of two primary components:
1. SEC Filings Collection and Processing
2. Market Data Integration

These components work together to provide the necessary financial information to the trading agent, enabling it to make informed decisions based on both quantitative market data and qualitative information from company filings.

```mermaid
flowchart TD
    subgraph "Data Pipeline Architecture"
        A["SEC API"] --> B["SEC_API_10k10q_download.py"]
        B --> C["get_index()"]
        C --> D["request_content()"]
        D --> E["Data Cleaning"]
        E --> F["Parquet Files"]
        
        G["Market Data Sources"] --> H["Market Environment"]
        F --> H
        
        H --> I["Date-indexed Financial Data"]
        I --> J["LLMAgent Input"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:1-321]()

## SEC Filings Collection

The SEC filings collection process starts with the `01_SEC_API_10k10q_download.py` script, which interacts with the SEC API to download and process financial filings. The script focuses on retrieving specific sections from 10-K (annual) and 10-Q (quarterly) reports that contain financial discussion and analysis.

### SEC API Integration

The system uses two main API endpoints:
- Index endpoint for querying filing metadata
- Extractor endpoint for retrieving specific sections from filings

```mermaid
sequenceDiagram
    participant Client as "FinMem System"
    participant API as "SEC API"
    participant DB as "Local Storage"
    
    Client->>API: Query for filing metadata (get_index)
    API->>Client: Return filing URLs and metadata
    
    loop For each filing URL
        Client->>API: Extract specific sections (request_content)
        API->>Client: Return section content
        Client->>Client: Clean text data
    end
    
    Client->>DB: Store as Parquet file
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:127-194](), [data-pipeline/01_SEC_API_10k10q_download.py:212-238]()

### Filing Types and Section Extraction

The system focuses on specific sections of SEC filings that contain the most relevant information for financial analysis:

| Filing Type | Target Sections | Description |
|------------|----------------|-------------|
| 10-K | Item 7 | Management's Discussion and Analysis of Financial Condition and Results of Operations |
| 10-Q | Part 1 Item 2 | Management's Discussion and Analysis of Financial Condition and Results of Operations |

The system is also configured to potentially extract sections from 8-K filings (current reports), but this functionality is commented out in the current implementation.

```mermaid
flowchart TD
    subgraph "SEC Filing Section Extraction"
        A["SEC Filings"] --> B{"Filing Type"}
        B -->|"10-K"| C["Extract Item 7 (Management Discussion)"]
        B -->|"10-Q"| D["Extract Part 1 Item 2 (Management Discussion)"]
        B -->|"8-K (Commented Out)"| E["Various Items (Current Reports)"]
        
        C --> F["Text Cleaning"]
        D --> F
        E --> F
        
        F --> G["Structured Data (Parquet)"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:7-76]()

## Processing Pipeline Flow

The data processing pipeline follows these key steps:

1. **Index Retrieval**: For each specified ticker symbol, the system queries the SEC API to get metadata about available filings
2. **Content Extraction**: For each filing, specific sections are extracted via the SEC API's extractor endpoint
3. **Text Cleaning**: The extracted text is cleaned and normalized
4. **Data Storage**: The processed data is stored as a Parquet file for efficient access

### Code Implementation Details

The pipeline is implemented with several key functions:

```mermaid
classDiagram
    class get_index_single {
        +str symbol
        +str type
        -httpx.Client client
        +pl.DataFrame returns
    }
    
    class get_index {
        +List[str] symbols
        +str type
        -ThreadPoolExecutor executor
        +pl.DataFrame returns
    }
    
    class request_content_single {
        +str section
        +str file_url
        -httpx.Client client
        +str returns
    }
    
    class request_content {
        +List[str] filings
        +List[str] sections
        -ThreadPoolExecutor executor
        +List[str] returns
    }
    
    get_index --> get_index_single : calls
    request_content --> request_content_single : calls
```

These functions work together to:
1. `get_index`: Retrieve index data for multiple company symbols
2. `get_index_single`: Process a single company's filings
3. `request_content`: Extract specific sections from multiple filings
4. `request_content_single`: Process a single filing section

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:127-194](), [data-pipeline/01_SEC_API_10k10q_download.py:196-209](), [data-pipeline/01_SEC_API_10k10q_download.py:212-238](), [data-pipeline/01_SEC_API_10k10q_download.py:240-253]()

## Parallel Processing Design

The data pipeline uses ThreadPoolExecutor for parallel processing to improve download efficiency:

```mermaid
flowchart TD
    subgraph "Parallel Processing Architecture"
        A["Main Thread"] --> B["ThreadPoolExecutor"]
        B --> C["Worker Thread 1"]
        B --> D["Worker Thread 2"]
        B --> E["Worker Thread N"]
        
        C --> F["get_index_single / request_content_single"]
        D --> F
        E --> F
        
        F --> G["API Requests"]
        G --> H["Results Collection"]
        H --> I["DataFrame Construction"]
    end
```

The number of parallel workers is controlled by the `NUM_WORKERS` parameter, which is set to 1 in the current implementation but can be increased for better performance on systems with good network connectivity.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:196-209](), [data-pipeline/01_SEC_API_10k10q_download.py:240-253]()

## Data Cleaning

Text data extracted from SEC filings requires cleaning before it can be effectively used by the LLM agent. The system uses the `clean-text` library to:

1. Fix Unicode characters
2. Convert to ASCII
3. Convert to lowercase
4. Remove line breaks

```python
clean(
    text,
    fix_unicode=True,
    to_ascii=True,
    lower=True,
    no_line_breaks=True,
)
```

This cleaning process standardizes the text format, making it more suitable for language model processing.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:228-234]()

## Data Storage and Integration

The processed filing data is stored in Parquet format, which offers efficient storage and fast querying capabilities. The final output combines data from multiple filing types into a single dataset.

```mermaid
flowchart TD
    subgraph "Data Storage and Integration"
        A["10-K Data"] --> D["Concat"]
        B["10-Q Data"] --> D
        C["8-K Data (Commented Out)"] --> D
        
        D --> E["filing_data.parquet"]
        E --> F["MarketEnvironment"]
        F --> G["LLMAgent"]
    end
```

The output Parquet file contains the following columns:
- `document_url`: URL of the SEC filing
- `content`: Cleaned text content of the relevant section
- `ticker`: Company ticker symbol
- `cik`: SEC Central Index Key
- `utc_timestamp`: Filing timestamp in UTC
- `est_timestamp`: Filing timestamp in Eastern Time
- `type`: Filing type (10-K, 10-Q, 8-K)

This structured data is then used by the MarketEnvironment component to provide context for the trading agent's decisions.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:266-320]()

## Integration with Market Environment

The data pipeline's outputs are integrated with the Market Environment component, which provides a comprehensive view of the market at each time step. This includes:

1. Filing data from the data pipeline
2. Price data
3. News data
4. Other market indicators

Together, these data sources give the LLMAgent the information it needs to make informed trading decisions.

```mermaid
flowchart LR
    subgraph "Market Environment Integration"
        A["filing_data.parquet"] --> B["MarketEnvironment"]
        C["Price Data"] --> B
        D["News Data"] --> B
        E["Other Market Indicators"] --> B
        
        B --> F["Date-indexed Market Information"]
        F --> G["step(date)"]
        G --> H["market_info Dict"]
        H --> I["LLMAgent.step(market_info)"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:316-320]()

## Error Handling and Rate Limiting

The data pipeline includes mechanisms for handling API errors and rate limiting:

1. **Error Logging**: Failed requests are logged to a file
2. **Rate Limit Handling**: If a rate limit is encountered (HTTP 429), the system waits before retrying
3. **Exception Handling**: Different types of errors are handled appropriately

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        A["API Request"] --> B{"Status Code?"}
        B -->|"200 (Success)"| C["Process Response"]
        B -->|"429 (Rate Limit)"| D["Sleep/Wait"]
        B -->|"Other Error"| E["Log Error"]
        
        D --> F["Retry Request"]
        F --> B
        
        E --> G["Return None"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:150-161](), [data-pipeline/01_SEC_API_10k10q_download.py:220-227](), [data-pipeline/01_SEC_API_10k10q_download.py:235-237]()

## Configuration and Customization

The data pipeline can be customized through several configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `NUM_WORKERS` | Number of parallel worker threads | 1 |
| `SIZE` | Number of records to retrieve per API call | 50 |
| `START_DATE` | Start date for data retrieval | "2021-08-15" |
| `END_DATE` | End date for data retrieval | "2023-04-25" |
| `SLEEP_TIME` | Time to wait after hitting rate limit (seconds) | 10 |
| `TEN_K_ITEM_CODE` | Sections to extract from 10-K filings | ["7"] |
| `TEN_Q_ITEM_CODE` | Sections to extract from 10-Q filings | ["part1item2"] |

These parameters can be adjusted to modify the behavior of the data pipeline according to specific requirements.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:3-81]()

## Further Details

For more information on how the SEC filings API is used, see [SEC Filings API](#5.1).

For details on how the Market Environment integrates this data, see [Market Environment](#4).

---


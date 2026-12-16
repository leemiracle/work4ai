<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · extra page SEC Filings · fetched 2026-11-12 -->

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


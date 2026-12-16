<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · extra page Juchao Announcements · fetched 2026-11-12 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · page 3 Utilities · fetched 2026-11-12 -->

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


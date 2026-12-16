<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 7 Quote Data Retrieval · fetched 2026-11-12 -->

# Quote Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java)

</details>



## 1. Overview and Purpose

This document details the Quote Data Retrieval system in Portfolio Performance, which is responsible for obtaining security price data from various online sources and incorporating it into the portfolio model. The system supports retrieving both historical quotes and the latest quotes for securities.

The Quote Data Retrieval system provides a flexible architecture that allows different data sources to be used as quote feeds, including Yahoo Finance, HTML tables on websites, and manual entry. This enables users to track prices for a wide range of financial instruments, including stocks, funds, cryptocurrencies, and more.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java]()

## 2. System Architecture

The Quote Data Retrieval system is built around the `QuoteFeed` interface, with multiple implementations for different data sources. The following diagram illustrates the high-level architecture:

```mermaid
classDiagram
    class QuoteFeed {
        <<interface>>
        +String getId()
        +String getName()
        +Optional~String~ getHelpURL()
        +Optional~LatestSecurityPrice~ getLatestQuote(Security)
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
        +QuoteFeedData previewHistoricalQuotes(Security)
        +List~Exchange~ getExchanges(Security, List~Exception~)
    }
    
    QuoteFeed <|-- YahooFinanceQuoteFeed
    QuoteFeed <|-- HTMLTableQuoteFeed
    QuoteFeed <|-- ManualQuoteFeed
    
    YahooFinanceQuoteFeed <|-- YahooFinanceAdjustedCloseQuoteFeed
    
    class YahooFinanceQuoteFeed {
        +String rpcLatestQuote(Security)
        -String requestData(Security, LocalDate)
        #QuoteFeedData extractQuotes(String)
    }
    
    class HTMLTableQuoteFeed {
        -PageCache cache
        -Column[] COLUMNS
        +Pair~String,List~ parseFromURL(String, boolean, QuoteFeedData)
        +List~LatestSecurityPrice~ parseFromHTML(String, QuoteFeedData)
    }
    
    class ManualQuoteFeed {
        +String getId()
        +String getName()
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
    }
    
    class YahooFinanceAdjustedCloseQuoteFeed {
        #JSONArray extractQuotesArray(JSONObject)
    }
    
    class Security {
        +String name
        +String isin
        +String tickerSymbol
        +String feedURL
        +String latestFeed
        +String latestFeedURL
        +List~SecurityPrice~ prices
    }
    
    class LatestSecurityPrice {
        +LocalDate date
        +long value
        +long high
        +long low
        +long volume
    }
    
    QuoteFeed ..> Security : uses
    QuoteFeed --> LatestSecurityPrice : creates
```

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java]() 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java]()

## 3. Quote Retrieval Process

The following sequence diagram illustrates the process of retrieving quotes from online sources:

```mermaid
sequenceDiagram
    participant Client
    participant Security
    participant QuoteFeed
    participant DataSource
    
    Client->>Security: Get quotes
    Security->>QuoteFeed: getHistoricalQuotes(security, collectRawResponse)
    alt Yahoo Finance Feed
        QuoteFeed->>DataSource: requestData(security, startDate)
        DataSource-->>QuoteFeed: JSON response
        QuoteFeed->>QuoteFeed: extractQuotes(responseBody)
    else HTML Table Feed
        QuoteFeed->>DataSource: getHtml(url)
        DataSource-->>QuoteFeed: HTML response
        QuoteFeed->>QuoteFeed: parse(url, document, data)
    end
    QuoteFeed-->>Security: QuoteFeedData with prices
    Security-->>Client: Updated security
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:128-168]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:374-461]()

## 4. QuoteFeed Interface

The `QuoteFeed` interface defines the contract for all quote feed implementations. It provides methods for retrieving both the latest quote and historical quotes for a security.

### Key Methods

- **getId()**: Returns the technical identifier of the quote feed
- **getName()**: Returns the display name of the quote feed
- **getLatestQuote(Security)**: Retrieves the latest quote for a security
- **getHistoricalQuotes(Security, boolean)**: Retrieves historical quotes for a security
- **previewHistoricalQuotes(Security)**: Retrieves a sample of historical quotes for preview purposes
- **getExchanges(Security, List<Exception>)**: Returns available exchanges for a security

The interface also defines a constant `MANUAL` which is used to identify manually entered quotes.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java:13-84]()

## 5. Quote Feed Implementations

### 5.1 Yahoo Finance Quote Feed

The `YahooFinanceQuoteFeed` implements the `QuoteFeed` interface to retrieve quotes from Yahoo Finance. It uses Yahoo's JSON API to fetch both latest and historical quotes.

#### Key Features

- Retrieves data using Yahoo Finance's v8 API
- Supports both latest quotes and historical quotes
- Handles timezone conversion
- Manages different date ranges based on the requested period
- Converts between GBP and GBX currency formats when needed

#### Data Extraction Process

The Yahoo Finance Quote Feed follows these steps to extract quotes:

1. Determine the appropriate date range based on the requested start date
2. Build the API URL with the security's ticker symbol and date range
3. Make an HTTP request to the Yahoo Finance API
4. Parse the JSON response to extract quote data
5. Convert the extracted data into `LatestSecurityPrice` objects

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:42-380]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java:27-186]()

### 5.2 Yahoo Finance Adjusted Close Quote Feed

The `YahooFinanceAdjustedCloseQuoteFeed` extends the `YahooFinanceQuoteFeed` to use adjusted close prices instead of regular close prices. It overrides the `extractQuotesArray` method to extract the "adjclose" values from the response instead of the regular "close" values.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java:10-42]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java:140-168]()

### 5.3 HTML Table Quote Feed

The `HTMLTableQuoteFeed` implements the `QuoteFeed` interface to extract quotes from HTML tables on websites. It uses JSoup to parse HTML and locate tables containing price data.

#### Key Features

- Generic implementation that can extract data from various HTML table formats
- Uses regular expressions to identify table columns
- Supports different date formats and locales
- Handles different number formats (decimal separators, thousands separators)
- Includes caching to avoid repeated web requests

#### Data Extraction Process

The HTML Table Quote Feed follows these steps:

1. Load the HTML from the provided URL
2. Parse the HTML using JSoup
3. Identify tables that may contain quote data
4. Analyze table headers to determine which columns contain date, price, high, low, etc.
5. Extract data from the table rows
6. Convert the extracted data into `LatestSecurityPrice` objects

The following diagram illustrates the column extraction process:

```mermaid
flowchart TD
    A["HTML Document"] --> B["Locate HTML Tables"]
    B --> C["Identify Table Headers"]
    C --> D["Match Column Patterns"]
    D --> E{Is Valid?}
    E -- Yes --> F["Extract Data from Rows"]
    E -- No --> G["Try Next Table"]
    F --> H["Convert to LatestSecurityPrice"]
    
    subgraph "Column Types"
        I["DateColumn"]
        J["TimeColumn"]
        K["CloseColumn"]
        L["HighColumn"]
        M["LowColumn"]
    end
    
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:54-771]()

### 5.4 Manual Quote Feed

The `ManualQuoteFeed` is a minimal implementation of the `QuoteFeed` interface for manually entered quotes. It returns empty results for `getHistoricalQuotes` since the prices are manually entered by the user rather than automatically retrieved.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java:8-28]()

## 6. Data Model

The Quote Data Retrieval system interacts with several key classes in the Portfolio Performance data model:

### 6.1 Security

The `Security` class represents a financial instrument that can have quotes. It includes properties like:

- Name
- ISIN
- Ticker Symbol
- Feed URL (for retrieving quotes)
- Latest Feed (which feed to use for latest quotes)
- Latest Feed URL (specific URL for latest quotes)
- List of prices

### 6.2 LatestSecurityPrice

The `LatestSecurityPrice` class represents a security price at a specific date. It includes:

- Date
- Value (price)
- High (highest price of the day)
- Low (lowest price of the day)
- Volume (trading volume)

The price values are stored as long integers, typically multiplied by a factor (e.g., 10000) to avoid floating point issues.

### 6.3 QuoteFeedData

The `QuoteFeedData` class serves as a container for retrieved quotes and related data:

- List of `LatestSecurityPrice` objects
- List of error messages
- Raw responses from the data sources

## 7. Integration with Client Model

The Quote Data Retrieval system integrates with the client model as illustrated in the following diagram:

```mermaid
flowchart TB
    A["Client"] --> B["Security"]
    B --> C["FeedURL"]
    B --> D["LatestFeed"]
    B --> E["LatestFeedURL"]
    
    C --> F["QuoteFeed Implementation"]
    D --> F
    E --> F
    
    F --> G["getHistoricalQuotes()"]
    F --> H["getLatestQuote()"]
    
    G --> I["QuoteFeedData"]
    H --> J["LatestSecurityPrice"]
    
    I --> K["SecurityPrice List"]
    J --> K
    
    K --> B
    B --> A
```

When a user wants to update the quotes for a security:

1. The application determines which quote feed to use based on the security's feed configuration
2. It calls the appropriate quote feed methods to retrieve the data
3. The quote feed makes web requests to the data source (Yahoo Finance, HTML tables, etc.)
4. The retrieved data is parsed and converted into `LatestSecurityPrice` objects
5. These prices are then added to the security's price list
6. The client model is updated with the new price data

## 8. Error Handling

The Quote Data Retrieval system includes robust error handling mechanisms:

- Each quote feed implementation captures and reports errors during the data retrieval process
- Errors are collected in the `QuoteFeedData` object and can be displayed to the user
- The system attempts to continue processing even if some errors occur
- For HTML table parsing, the system will try multiple tables and column patterns before giving up

## 9. Cache Management

The HTML Table Quote Feed implements caching to improve performance and reduce the number of web requests:

- Successfully retrieved pages are cached using a `PageCache` object
- Subsequent requests for the same URL will use the cached data instead of making a new request
- This reduces load on the source websites and improves application performance

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:352]()

## 10. Configuration and Extension

The Quote Data Retrieval system is designed to be extensible. New quote feed implementations can be added by implementing the `QuoteFeed` interface. The system also allows for configuration at multiple levels:

- Global configuration for which quote feed to use by default
- Per-security configuration for which feed to use for a specific security
- Separate configuration for historical quotes and latest quotes

This flexibility allows users to configure the system to meet their specific needs and to work with various data sources.

---


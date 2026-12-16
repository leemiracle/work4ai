<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 5 Data Acquisition System · fetched 2026-11-12 -->

# Data Acquisition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/redis-cache/redis-cache.module.ts](apps/api/src/app/redis-cache/redis-cache.module.ts)
- [apps/api/src/app/redis-cache/redis-cache.service.ts](apps/api/src/app/redis-cache/redis-cache.service.ts)
- [apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts](apps/api/src/services/data-provider/alpha-vantage/alpha-vantage.service.ts)
- [apps/api/src/services/data-provider/coingecko/coingecko.service.ts](apps/api/src/services/data-provider/coingecko/coingecko.service.ts)
- [apps/api/src/services/data-provider/data-provider.service.ts](apps/api/src/services/data-provider/data-provider.service.ts)
- [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts](apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts)
- [apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts](apps/api/src/services/data-provider/financial-modeling-prep/financial-modeling-prep.service.ts)
- [apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts](apps/api/src/services/data-provider/google-sheets/google-sheets.service.ts)
- [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts](apps/api/src/services/data-provider/interfaces/data-provider.interface.ts)
- [apps/api/src/services/data-provider/manual/manual.service.ts](apps/api/src/services/data-provider/manual/manual.service.ts)
- [apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts](apps/api/src/services/data-provider/rapid-api/rapid-api.service.ts)
- [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts](apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts)

</details>



The Data Acquisition System in Ghostfolio is responsible for retrieving financial market data from various external providers and making it available throughout the application in a standardized format. This system handles historical pricing, current quotes, asset profiles, dividends, and search functionality through a unified interface, regardless of the underlying data source.

For detailed information on the orchestration and individual source implementations, see the following child pages:
*   [Data Provider Architecture](#5.1) — Explains `DataProviderService` orchestration, the common interface, caching strategy, and data source routing.
*   [Market Data Sources](#5.2) — Documents individual data provider implementations such as Yahoo Finance, Financial Modeling Prep, EOD, and CoinGecko.

## System Overview

The Data Acquisition System provides market data for portfolio calculations, asset lookups, and dashboard visualizations. It implements an abstraction layer over multiple data providers and handles caching, fallbacks, and standardization of data formats.

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph DataAcquisitionSystem["Data Acquisition System"]
        DPS["DataProviderService<br/>(data-provider.service.ts)"]
        DPS --> |"@Inject('DataProviderInterfaces')"| Implementations["Provider Implementations"]
        DPS --> |"RedisCacheService"| RedisCache["Redis Cache<br/>(quote caching)"]
        DPS --> |"MarketDataService"| MarketDataDB[("MarketData Table<br/>(PostgreSQL)")]
        
        subgraph Implementations["DataProviderInterface Implementations"]
            DPI["<<interface>><br/>DataProviderInterface"]
            YFS["YahooFinanceService"]
            EODS["EodHistoricalDataService"]
            CGS["CoinGeckoService"]
            FMPS["FinancialModelingPrepService"]
            MS["ManualService"]
            GS["GoogleSheetsService"]
            RAS["RapidApiService"]
            AVS["AlphaVantageService"]
        end
    end
    
    subgraph ExternalAPIs["External Data Sources"]
        YahooAPI["Yahoo Finance API<br/>(yahoo-finance2 lib)"]
        EODAPI["EOD Historical Data API<br/>(REST)"]
        CoinGeckoAPI["CoinGecko API<br/>(REST)"]
        FMPAPI["Financial Modeling Prep API<br/>(REST)"]
        ManualData["Manual/Scraped Data<br/>(cheerio/jsonpath)"]
        GoogleAPI["Google Sheets API<br/>(google-spreadsheet lib)"]
        RapidAPI["Rapid API<br/>(Fear & Greed Index)"]
        AlphaAPI["Alpha Vantage API<br/>(alphavantage lib)"]
    end
    
    YFS --> YahooAPI
    EODS --> EODAPI
    CGS --> CoinGeckoAPI
    FMPS --> FMPAPI
    MS --> ManualData
    GS --> GoogleAPI
    RAS --> RapidAPI
    AVS --> AlphaAPI
    
    subgraph Consumers["System Consumers"]
        PortfolioService["PortfolioService"]
        SymbolService["SymbolService"]
        DataGatheringService["DataGatheringService"]
        AdminService["AdminService"]
    end
    
    PortfolioService --> DPS
    SymbolService --> DPS
    DataGatheringService --> DPS
    AdminService --> DPS
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:42-53](), [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:43-51](), [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:36-45]()

## Architecture and Components

The system is built around the central `DataProviderService` and a common `DataProviderInterface` that all providers must implement. This design enables seamless switching between providers and adding new ones with minimal changes to the rest of the application.

**Core Interface and Service Class Diagram**

```mermaid
classDiagram
    class DataProviderService {
        -dataProviderInterfaces: DataProviderInterface[]
        -dataProviderMapping: Map~string,string~
        -redisCacheService: RedisCacheService
        -marketDataService: MarketDataService
        -prismaService: PrismaService
        -propertyService: PropertyService
        +onModuleInit() void
        +getQuotes(params) Promise
        +getHistorical(params) Promise
        +getDividends(params) Promise
        +getAssetProfiles(items) Promise
        +search(params) Promise~LookupResponse~
        +getDataProvider(providerName) DataProviderInterface
        +getDataSources() Promise~DataSource[]~
        +checkQuote(dataSource) Promise~boolean~
    }
    
    class DataProviderInterface {
        <<interface>>
        +canHandle(symbol: string) boolean
        +getAssetProfile(params) Promise~Partial~SymbolProfile~~
        +getHistorical(params) Promise~Object~
        +getQuotes(params) Promise~Object~
        +getDividends(params) Promise~Object~
        +search(params) Promise~LookupResponse~
        +getName() DataSource
        +getDataProviderInfo() DataProviderInfo
        +getMaxNumberOfSymbolsPerRequest?() number
        +getTestSymbol() string
    }
    
    class YahooFinanceService {
        -yahooFinance: YahooFinance
        +getAssetProfile(params) Promise
        +getHistorical(params) Promise
        +getQuotes(params) Promise
        +getName() DataSource.YAHOO
    }
    
    class EodHistoricalDataService {
        -apiKey: string
        +getAssetProfile(params) Promise
        +getHistorical(params) Promise
        +getQuotes(params) Promise
        +getName() DataSource.EOD_HISTORICAL_DATA
    }
    
    DataProviderService --> "*" DataProviderInterface : "@Inject('DataProviderInterfaces')"
    DataProviderInterface <|.. YahooFinanceService : implements
    DataProviderInterface <|.. EodHistoricalDataService : implements
```

Sources: [apps/api/src/services/data-provider/data-provider.service.ts:42-53](), [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52](), [apps/api/src/services/data-provider/yahoo-finance/yahoo-finance.service.ts:43-51](), [apps/api/src/services/data-provider/eod-historical-data/eod-historical-data.service.ts:36-45]()

## Data Provider Interface

The `DataProviderInterface` defines the standard contract for all financial data retrieval in Ghostfolio.

### Key Interface Methods

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `getAssetProfile` | Retrieves detailed asset info (name, currency, class) | `GetAssetProfileParams` | `Promise<Partial<SymbolProfile>>` |
| `getHistorical` | Fetches historical price data for date range | `GetHistoricalParams` | `Promise<{[symbol: string]: {[date: string]: DataProviderHistoricalResponse}}>` |
| `getQuotes` | Retrieves current market prices for symbols | `GetQuotesParams` | `Promise<{[symbol: string]: DataProviderResponse}>` |
| `getDividends` | Gets dividend payment history | `GetDividendsParams` | `Promise<{[date: string]: DataProviderHistoricalResponse}>` |
| `search` | Searches for symbols matching query | `GetSearchParams` | `Promise<LookupResponse>` |
| `getName` | Returns the `DataSource` enum identifier | none | `DataSource` |

For more details on the interface and orchestration, see [Data Provider Architecture](#5.1).

Sources: [apps/api/src/services/data-provider/interfaces/data-provider.interface.ts:11-52]()

## Market Data Sources

Ghostfolio supports a wide range of data providers, each specialized for different asset classes or regions.

| Provider | Type | Key Features |
|----------|------|--------------|
| **Yahoo Finance** | General | Default provider; handles stocks, ETFs, indices, and crypto. [yahoo-finance.service.ts:43]() |
| **Financial Modeling Prep** | Premium | Detailed asset profiles, sectors, and top holdings for ETFs. [financial-modeling-prep.service.ts:47]() |
| **EOD Historical Data** | Premium | Reliable historical data and dividends. [eod-historical-data.service.ts:36]() |
| **CoinGecko** | Crypto | Specialized for comprehensive cryptocurrency data. [coingecko.service.ts:30]() |
| **Manual** | Custom | Supports web scraping and static price overrides. [manual.service.ts:32]() |
| **Google Sheets** | Custom | Allows fetching prices directly from user-managed spreadsheets. [google-sheets.service.ts:26]() |
| **Rapid API** | Niche | Used specifically for the Fear & Greed Index. [rapid-api.service.ts:27]() |
| **Alpha Vantage** | General | Alternative source for stocks and crypto. [alpha-vantage.service.ts:27]() |

For implementation details of these sources, see [Market Data Sources](#5.2).

## Caching and Performance

To minimize external API calls and improve performance, the system employs a robust caching strategy using `RedisCacheService`.

*   **Quote Caching**: Real-time quotes are cached in Redis with a configurable TTL (defaulting to `CACHE_TTL`). [apps/api/src/app/redis-cache/redis-cache.service.ts:73-75]()
*   **Historical Data**: Historical data is persisted in the `MarketData` database table, serving as a permanent cache for past prices.
*   **Batching**: The `DataProviderService` chunks requests based on the provider's `getMaxNumberOfSymbolsPerRequest` limit to optimize network traffic. [apps/api/src/services/data-provider/data-provider.service.ts:174-176]() (interface method)

Sources: [apps/api/src/app/redis-cache/redis-cache.service.ts:12-32](), [apps/api/src/services/data-provider/data-provider.service.ts:42-53]()

---


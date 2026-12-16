<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 3 Data Pipeline · fetched 2026-11-12 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data_pipeline/providers/base.py](data_pipeline/providers/base.py)
- [data_pipeline/providers/birdeye.py](data_pipeline/providers/birdeye.py)
- [data_pipeline/providers/dexscreener.py](data_pipeline/providers/dexscreener.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

The Data Pipeline layer is responsible for ingesting market data from external APIs and persisting it into PostgreSQL/TimescaleDB for consumption by both the training system and production execution. This document covers:

- Provider abstraction pattern (`DataProvider` ABC)
- API integrations (Birdeye, DexScreener)
- Data normalization and storage
- Async data fetching strategies

For information about how this data is transformed into features for model training, see [Feature Engineering and Market Indicators](#4.2). For production consumption of stored data, see [Production Execution System](#6).

**Sources:** [data_pipeline/providers/base.py:1-10](), [requirements.txt:1-50]()

---

## System Overview

The data pipeline implements a provider abstraction pattern that decouples external API specifics from the rest of the system. Multiple data sources are unified under a common interface, with all data flowing into a centralized PostgreSQL database.

### Provider Architecture

```mermaid
classDiagram
    class DataProvider {
        <<abstract>>
        +get_trending_tokens(limit: int)*
        +get_token_history(session, address: str, days: int)*
    }
    
    class BirdeyeProvider {
        -base_url: str
        -headers: dict
        -semaphore: Semaphore
        +get_trending_tokens(limit: int)
        +get_token_history(session, address: str, days: int)
    }
    
    class DexScreenerProvider {
        -base_url: str
        +get_trending_tokens(limit: int)
        +get_token_details_batch(session, addresses: list)
        +get_token_history(session, address: str, days: int)
    }
    
    class Config {
        +BIRDEYE_API_KEY: str
        +CHAIN: str
        +CONCURRENCY: int
        +HISTORY_DAYS: int
        +TIMEFRAME: str
    }
    
    DataProvider <|-- BirdeyeProvider
    DataProvider <|-- DexScreenerProvider
    BirdeyeProvider --> Config
    DexScreenerProvider --> Config
```

**Sources:** [data_pipeline/providers/base.py:1-10](), [data_pipeline/providers/birdeye.py:1-94](), [data_pipeline/providers/dexscreener.py:1-51]()

---

## Provider Abstraction Layer

### DataProvider Base Class

The `DataProvider` abstract base class defines the contract that all data providers must implement:

| Method | Parameters | Return Type | Purpose |
|--------|------------|-------------|---------|
| `get_trending_tokens` | `limit: int` | `List[Dict]` | Retrieve trending tokens with metadata |
| `get_token_history` | `session, address: str, days: int` | `List[Tuple]` | Fetch historical OHLCV data |

The abstraction allows the system to swap data sources or use multiple providers simultaneously without changing downstream code.

**Implementation:** [data_pipeline/providers/base.py:3-10]()

**Sources:** [data_pipeline/providers/base.py:1-10]()

---

## Birdeye Provider Implementation

### BirdeyeProvider Class

`BirdeyeProvider` integrates with the Birdeye public API to retrieve Solana token market data. It implements rate limiting via `asyncio.Semaphore` and automatic retry logic for 429 (rate limit) responses.

**Class Structure:** [data_pipeline/providers/birdeye.py:8-94]()

### Key Components

| Attribute | Type | Purpose |
|-----------|------|---------|
| `base_url` | `str` | Base API endpoint: `"https://public-api.birdeye.so"` |
| `headers` | `dict` | Contains `X-API-KEY` from `Config.BIRDEYE_API_KEY` |
| `semaphore` | `asyncio.Semaphore` | Limits concurrent requests to `Config.CONCURRENCY` |

### Trending Tokens Retrieval

```mermaid
sequenceDiagram
    participant Client
    participant BirdeyeProvider
    participant BirdeyeAPI as "Birdeye API"
    
    Client->>BirdeyeProvider: get_trending_tokens(limit=100)
    BirdeyeProvider->>BirdeyeAPI: GET /defi/token_trending
    Note over BirdeyeProvider,BirdeyeAPI: params: sort_by=rank, limit=100
    BirdeyeAPI-->>BirdeyeProvider: {"data": {"tokens": [...]}}
    BirdeyeProvider->>BirdeyeProvider: Parse tokens array
    BirdeyeProvider-->>Client: List[{address, symbol, name, decimals, liquidity, fdv}]
```

**Implementation:** [data_pipeline/providers/birdeye.py:17-49]()

The method queries the `/defi/token_trending` endpoint with parameters:
- `sort_by`: `"rank"`
- `sort_type`: `"asc"`
- `offset`: `"0"`
- `limit`: Configurable (default 100)

Returns normalized token metadata including `address`, `symbol`, `name`, `decimals`, `liquidity`, and `fdv` (fully diluted valuation).

### Historical OHLCV Retrieval

```mermaid
flowchart TD
    Start["get_token_history(session, address, days)"] --> CalcTime["Calculate time_from and time_to<br/>(Unix timestamps)"]
    CalcTime --> Semaphore["Acquire semaphore<br/>(rate limiting)"]
    Semaphore --> Request["GET /defi/ohlcv<br/>params: address, type, time_from, time_to"]
    Request --> Check{Response Status}
    Check -->|200 OK| Parse["Parse items array"]
    Check -->|429 Rate Limit| Retry["Sleep 2 seconds<br/>Recursive retry"]
    Check -->|Other Error| Empty["Return empty list"]
    Parse --> Format["Format as tuples:<br/>(time, address, o, h, l, c, v, liq, fdv, source)"]
    Format --> Return["Return List[Tuple]"]
    Retry --> Start
    Empty --> End
    Return --> End
```

**Implementation:** [data_pipeline/providers/birdeye.py:51-94]()

The method:
1. Calculates time range based on `days` parameter (default: `Config.HISTORY_DAYS`)
2. Uses `self.semaphore` to limit concurrent requests
3. Queries `/defi/ohlcv` endpoint with `type=Config.TIMEFRAME` (e.g., "15m", "1H", "1D")
4. Implements exponential backoff for 429 errors [birdeye.py:86-89]()
5. Returns list of tuples with fields: `(time, address, open, high, low, close, volume, liquidity, fdv, source)`

**Sources:** [data_pipeline/providers/birdeye.py:1-94]()

---

## DexScreener Provider Implementation

### DexScreenerProvider Class

`DexScreenerProvider` serves as a complementary data source, primarily used for enriching token metadata rather than historical OHLCV data. It specializes in batch operations for efficiency.

**Class Structure:** [data_pipeline/providers/dexscreener.py:6-51]()

### Batch Token Details Retrieval

The `get_token_details_batch` method (not part of the abstract interface but a provider-specific extension) fetches metadata for multiple tokens in a single request:

**Implementation:** [data_pipeline/providers/dexscreener.py:14-48]()

```mermaid
flowchart LR
    Input["addresses: List[str]"] --> Chunk["Split into chunks of 30"]
    Chunk --> Loop["For each chunk"]
    Loop --> Concat["Join addresses with comma"]
    Concat --> Request["GET /tokens/{addr1,addr2,...}"]
    Request --> Filter["Filter pairs by chainId"]
    Filter --> Select["Select best pair per token<br/>(highest liquidity)"]
    Select --> Collect["Collect token metadata"]
    Collect --> Aggregate["Aggregate all chunks"]
    Aggregate --> Return["Return List[Dict]"]
```

Key logic:
- Processes addresses in chunks of 30 [dexscreener.py:16-19]()
- Constructs comma-separated address string [dexscreener.py:20]()
- Filters pairs by `chainId` matching `Config.CHAIN` [dexscreener.py:31]()
- Selects highest liquidity pair per token [dexscreener.py:35]()
- Returns normalized metadata: `{address, symbol, name, liquidity, fdv, decimals}`

### Interface Method Stubs

Both `get_trending_tokens` and `get_token_history` return empty lists [dexscreener.py:10-12, 50-51](), as DexScreener is primarily used for metadata enrichment rather than trending signals or historical data.

**Sources:** [data_pipeline/providers/dexscreener.py:1-51]()

---

## Data Storage Layer

### PostgreSQL/TimescaleDB Schema

The pipeline stores data in PostgreSQL with TimescaleDB extensions for efficient time-series queries. While the schema definitions are not in the provided files, the data format can be inferred from the tuple structure returned by providers:

| Column | Type | Source | Description |
|--------|------|--------|-------------|
| `time` | `TIMESTAMP` | [birdeye.py:74]() | Unix timestamp converted to datetime |
| `address` | `VARCHAR` | [birdeye.py:75]() | Token contract address |
| `open` | `FLOAT` | [birdeye.py:76]() | Opening price |
| `high` | `FLOAT` | [birdeye.py:77]() | Highest price in period |
| `low` | `FLOAT` | [birdeye.py:78]() | Lowest price in period |
| `close` | `FLOAT` | [birdeye.py:79]() | Closing price |
| `volume` | `FLOAT` | [birdeye.py:80]() | Trading volume |
| `liquidity` | `FLOAT` | [birdeye.py:81]() | Available liquidity (USD) |
| `fdv` | `FLOAT` | [birdeye.py:82]() | Fully diluted valuation |
| `source` | `VARCHAR` | [birdeye.py:83]() | Data provider identifier |

**Table Reference:** From Diagram 1, the database is identified as `ohlcv` table and `tokens` table.

### Database Technologies

| Component | Purpose | Evidence |
|-----------|---------|----------|
| PostgreSQL | Primary database | [requirements.txt:44]() - `psycopg2-binary>=2.9.10` |
| asyncpg | Async PostgreSQL driver | [requirements.txt:21]() - `asyncpg>=0.28.0` |
| SQLAlchemy | ORM layer | [requirements.txt:20]() - `sqlalchemy>=2.0.0` |
| TimescaleDB | Time-series optimization | Mentioned in Diagram 1 - "PostgreSQL/TimescaleDB" |

**Sources:** [requirements.txt:18-22](), [requirements.txt:43-44]()

---

## Data Flow Architecture

### End-to-End Pipeline Flow

```mermaid
graph TB
    subgraph External["External APIs"]
        BE["Birdeye API<br/>/defi/token_trending<br/>/defi/ohlcv"]
        DS["DexScreener API<br/>/tokens/{addresses}"]
    end
    
    subgraph Providers["Provider Layer"]
        BEP["BirdeyeProvider<br/>get_trending_tokens()<br/>get_token_history()"]
        DSP["DexScreenerProvider<br/>get_token_details_batch()"]
    end
    
    subgraph Network["Network Layer"]
        AIOHTTP["aiohttp.ClientSession<br/>Async HTTP requests"]
        SEM["asyncio.Semaphore<br/>Rate limiting"]
    end
    
    subgraph Database["Storage Layer"]
        PG[("PostgreSQL/TimescaleDB<br/>ohlcv table<br/>tokens table")]
    end
    
    subgraph Consumers["Data Consumers"]
        TRAIN["Training System<br/>model_core/"]
        PROD["Production Execution<br/>strategy_manager/"]
        DASH["Dashboard<br/>dashboard/"]
    end
    
    BE --> AIOHTTP
    DS --> AIOHTTP
    AIOHTTP --> BEP
    AIOHTTP --> DSP
    SEM --> BEP
    
    BEP -->|"INSERT tuples<br/>(time, address, o, h, l, c, v, liq, fdv)"| PG
    DSP -->|"UPSERT metadata<br/>(address, symbol, name)"| PG
    
    PG -->|"SELECT * FROM ohlcv<br/>WHERE time >= ?"| TRAIN
    PG -->|"SELECT * FROM ohlcv<br/>ORDER BY time DESC<br/>LIMIT 1"| PROD
    PG -->|"Historical queries"| DASH
```

**Sources:** [data_pipeline/providers/birdeye.py:1-94](), [data_pipeline/providers/dexscreener.py:1-51](), [requirements.txt:23-24]()

### Async Request Management

The pipeline uses `aiohttp` for async HTTP operations and `asyncio.Semaphore` for rate limiting:

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Session as "aiohttp.ClientSession"
    participant Semaphore as "asyncio.Semaphore<br/>(CONCURRENCY)"
    participant Provider as "BirdeyeProvider"
    participant API as "Birdeye API"
    
    Main->>Session: Create session with headers
    loop For each token address
        Main->>Provider: get_token_history(session, address, days)
        Provider->>Semaphore: Acquire (wait if limit reached)
        Semaphore-->>Provider: Granted
        Provider->>API: GET /defi/ohlcv
        API-->>Provider: Response
        Provider->>Semaphore: Release
        Provider-->>Main: Return OHLCV data
    end
    Main->>Session: Close session
```

**Key Implementation Details:**
- Semaphore initialized with `Config.CONCURRENCY` [birdeye.py:15]()
- Async context manager ensures semaphore release [birdeye.py:63]()
- Session headers include API key [birdeye.py:11-14]()
- Automatic retry logic for rate limits [birdeye.py:86-89]()

**Sources:** [data_pipeline/providers/birdeye.py:8-94](), [requirements.txt:23-24]()

---

## Configuration and Dependencies

### Configuration Class

While the `Config` class definition is not in the provided files, it is referenced throughout the provider code:

| Config Parameter | Type | Used In | Purpose |
|------------------|------|---------|---------|
| `BIRDEYE_API_KEY` | `str` | [birdeye.py:12]() | API authentication |
| `CHAIN` | `str` | [dexscreener.py:31]() | Blockchain filter (e.g., "solana") |
| `CONCURRENCY` | `int` | [birdeye.py:15]() | Max concurrent API requests |
| `HISTORY_DAYS` | `int` | [birdeye.py:51]() | Historical data lookback period |
| `TIMEFRAME` | `str` | [birdeye.py:58]() | OHLCV interval (e.g., "15m", "1H") |

**Sources:** [data_pipeline/providers/birdeye.py:1-94](), [data_pipeline/providers/dexscreener.py:1-51]()

### Required Dependencies

The data pipeline requires the following packages:

```
# Async HTTP
aiohttp>=3.9.0

# Database
asyncpg>=0.28.0
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.10

# Data Processing
pandas>=2.0.0

# Configuration
python-dotenv>=1.0.0

# Logging
loguru>=0.7.0
```

**Source:** [requirements.txt:12-44]()

---

## Data Normalization

Both providers normalize their API responses into consistent formats:

### Trending Tokens Format

```python
{
    'address': str,      # Solana contract address
    'symbol': str,       # Token ticker (e.g., "BONK")
    'name': str,         # Full token name
    'decimals': int,     # Token decimals (default: 6)
    'liquidity': float,  # USD liquidity
    'fdv': float         # Fully diluted valuation (USD)
}
```

**Sources:** [data_pipeline/providers/birdeye.py:35-42](), [data_pipeline/providers/dexscreener.py:36-43]()

### Historical OHLCV Format

```python
(
    datetime,   # Timestamp as datetime object
    str,        # Token address
    float,      # Open price
    float,      # High price
    float,      # Low price
    float,      # Close price
    float,      # Volume
    float,      # Liquidity (USD)
    float,      # FDV (USD)
    str         # Source identifier ("birdeye")
)
```

**Source:** [data_pipeline/providers/birdeye.py:73-84]()

---

## Error Handling and Resilience

The pipeline implements multiple error handling strategies:

| Error Condition | Strategy | Implementation |
|-----------------|----------|----------------|
| Rate limiting (429) | Exponential backoff with retry | [birdeye.py:86-89]() |
| Network errors | Log and return empty list | [birdeye.py:92-94]() |
| Invalid response | Log and continue | [dexscreener.py:45-46]() |
| Missing data | Return empty list | [birdeye.py:69]() |

The use of `loguru` for structured logging provides observability:

```python
logger.error(f"Birdeye Fetch Error {address}: {e}")
logger.warning(f"Birdeye 429 for {address}, retrying...")
```

**Sources:** [data_pipeline/providers/birdeye.py:45-94](), [data_pipeline/providers/dexscreener.py:45-46](), [requirements.txt:29-30]()

---


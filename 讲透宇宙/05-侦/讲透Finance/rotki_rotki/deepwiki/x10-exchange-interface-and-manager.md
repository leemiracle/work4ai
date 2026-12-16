<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Exchange Interface and Manager · fetched 2026-11-12 -->

# Exchange Interface and Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/public/assets/images/protocols/coinex.svg](frontend/app/public/assets/images/protocols/coinex.svg)
- [frontend/app/public/assets/images/protocols/robinhood.svg](frontend/app/public/assets/images/protocols/robinhood.svg)
- [rotkehlchen/constants/location_details.py](rotkehlchen/constants/location_details.py)
- [rotkehlchen/exchanges/binance.py](rotkehlchen/exchanges/binance.py)
- [rotkehlchen/exchanges/bitcoinde.py](rotkehlchen/exchanges/bitcoinde.py)
- [rotkehlchen/exchanges/bitfinex.py](rotkehlchen/exchanges/bitfinex.py)
- [rotkehlchen/exchanges/bitmex.py](rotkehlchen/exchanges/bitmex.py)
- [rotkehlchen/exchanges/bitpanda.py](rotkehlchen/exchanges/bitpanda.py)
- [rotkehlchen/exchanges/bitstamp.py](rotkehlchen/exchanges/bitstamp.py)
- [rotkehlchen/exchanges/bybit.py](rotkehlchen/exchanges/bybit.py)
- [rotkehlchen/exchanges/coinbase.py](rotkehlchen/exchanges/coinbase.py)
- [rotkehlchen/exchanges/coinex.py](rotkehlchen/exchanges/coinex.py)
- [rotkehlchen/exchanges/constants.py](rotkehlchen/exchanges/constants.py)
- [rotkehlchen/exchanges/exchange.py](rotkehlchen/exchanges/exchange.py)
- [rotkehlchen/exchanges/gemini.py](rotkehlchen/exchanges/gemini.py)
- [rotkehlchen/exchanges/iconomi.py](rotkehlchen/exchanges/iconomi.py)
- [rotkehlchen/exchanges/independentreserve.py](rotkehlchen/exchanges/independentreserve.py)
- [rotkehlchen/exchanges/kraken.py](rotkehlchen/exchanges/kraken.py)
- [rotkehlchen/exchanges/kucoin.py](rotkehlchen/exchanges/kucoin.py)
- [rotkehlchen/exchanges/manager.py](rotkehlchen/exchanges/manager.py)
- [rotkehlchen/exchanges/okx.py](rotkehlchen/exchanges/okx.py)
- [rotkehlchen/exchanges/poloniex.py](rotkehlchen/exchanges/poloniex.py)
- [rotkehlchen/exchanges/woo.py](rotkehlchen/exchanges/woo.py)
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
- [rotkehlchen/tests/api/test_hyperliquid_core_refetch.py](rotkehlchen/tests/api/test_hyperliquid_core_refetch.py)
- [rotkehlchen/tests/exchanges/test_binance.py](rotkehlchen/tests/exchanges/test_binance.py)
- [rotkehlchen/tests/exchanges/test_binance_us.py](rotkehlchen/tests/exchanges/test_binance_us.py)
- [rotkehlchen/tests/exchanges/test_bitcoinde.py](rotkehlchen/tests/exchanges/test_bitcoinde.py)
- [rotkehlchen/tests/exchanges/test_bitfinex.py](rotkehlchen/tests/exchanges/test_bitfinex.py)
- [rotkehlchen/tests/exchanges/test_bitmex.py](rotkehlchen/tests/exchanges/test_bitmex.py)
- [rotkehlchen/tests/exchanges/test_bitstamp.py](rotkehlchen/tests/exchanges/test_bitstamp.py)
- [rotkehlchen/tests/exchanges/test_bybit.py](rotkehlchen/tests/exchanges/test_bybit.py)
- [rotkehlchen/tests/exchanges/test_coinbase.py](rotkehlchen/tests/exchanges/test_coinbase.py)
- [rotkehlchen/tests/exchanges/test_coinex.py](rotkehlchen/tests/exchanges/test_coinex.py)
- [rotkehlchen/tests/exchanges/test_gemini.py](rotkehlchen/tests/exchanges/test_gemini.py)
- [rotkehlchen/tests/exchanges/test_iconomi.py](rotkehlchen/tests/exchanges/test_iconomi.py)
- [rotkehlchen/tests/exchanges/test_independentreserve.py](rotkehlchen/tests/exchanges/test_independentreserve.py)
- [rotkehlchen/tests/exchanges/test_kraken.py](rotkehlchen/tests/exchanges/test_kraken.py)
- [rotkehlchen/tests/exchanges/test_kucoin.py](rotkehlchen/tests/exchanges/test_kucoin.py)
- [rotkehlchen/tests/exchanges/test_okx.py](rotkehlchen/tests/exchanges/test_okx.py)
- [rotkehlchen/tests/exchanges/test_poloniex.py](rotkehlchen/tests/exchanges/test_poloniex.py)
- [rotkehlchen/tests/exchanges/test_woo.py](rotkehlchen/tests/exchanges/test_woo.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/exchanges/__init__.py](rotkehlchen/tests/fixtures/exchanges/__init__.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/pylint/conftest.py](rotkehlchen/tests/pylint/conftest.py)
- [rotkehlchen/tests/unit/accounting/test_exchanges.py](rotkehlchen/tests/unit/accounting/test_exchanges.py)
- [rotkehlchen/tests/unit/test_location.py](rotkehlchen/tests/unit/test_location.py)
- [rotkehlchen/tests/unit/test_server.py](rotkehlchen/tests/unit/test_server.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)

</details>



## Purpose and Scope

This document explains the design and implementation of Rotki's exchange integration system. It focuses on two core components:

- **ExchangeInterface**: The abstract base class defining the unified interface for exchange integrations. It abstracts interactions such as API authentication, querying balances, fetching trade and asset movement histories, and handling error states.

- **ExchangeManager**: The orchestrator managing all connected exchange instances, handling creation, credential editing, and lifecycle of multiple exchange connections across various supported exchanges.

Additionally, we describe per-exchange implementations that extend these abstractions with exchange-specific logic and features.

This system supports over 20 centralized cryptocurrency exchanges, ensuring modular extensibility and consistent data acquisition for portfolio tracking.

---

## Architecture Overview

The exchange integration system can be logically divided into these layers and components:

```mermaid
graph TB
    subgraph "Manager Layer"
        EM[ExchangeManager]
    end
    
    subgraph "Base Interfaces"
        EI[ExchangeInterface]
        EWE[ExchangeWithExtras (optional interface)]
        EWAS[ExchangeWithoutApiSecret]
        SGM[SignatureGeneratorMixin]
    end
    
    subgraph "Concrete Implementations"
        Kraken["Kraken<br/>+ KrakenAccountType"]
        Binance["Binance<br/>+ selected_trade_pairs"]
        Coinbase["Coinbase<br/>+ CoinbaseKeyType"]
        Poloniex["Poloniex"]
        Bitstamp["Bitstamp"]
        Gemini["Gemini"]
        Others["15+ more exchanges..."]
    end
    
    subgraph "Shared Utilities"
        CM[CacheableMixIn]
        LQM[LockableQueryMixIn]
        Session[requests.Session]
    end
    
    subgraph "Data Layer"
        DB[(DBHandler<br/>Encrypted user DB)]
        DBH[DBHistoryEvents<br/>Persisted trade/movement events]
        DBR[DBQueryRanges<br/>History query progress tracking]
    end
    
    EM -->|manages| EI
    EI -->|extends| EWAS
    EI -->|inherits| CM
    EI -->|inherits| LQM
    EWE -.->|optional interface| EI
    
    Kraken -->|extends| EI
    Kraken -->|implements| EWE
    Kraken -->|uses| SGM
    Binance -->|extends| EI
    Binance -->|implements| EWE
    Binance -->|uses| SGM
    Coinbase -->|extends| EI
    Poloniex -->|extends| EI
    Poloniex -->|uses| SGM
    Bitstamp -->|extends| EI
    Bitstamp -->|uses| SGM
    Gemini -->|extends| EI
    Gemini -->|uses| SGM
    Others -->|extends| EI
    
    EI -->|uses| Session
    EI -->|writes to| DB
    EI -->|writes to| DBH
    EI -->|tracks with| DBR
```

This layered architecture enables decoupling of:

- Manager responsibilities (connection lifecycle)
- Exchange-specific implementations and API interaction
- Shared concurrency, authentication, and caching utilities
- Database persistence of credentials and events

**Sources**: [rotkehlchen/exchanges/exchange.py:1-168](), [rotkehlchen/exchanges/manager.py:1-250](), [rotkehlchen/exchanges/kraken.py:172-189](), [rotkehlchen/exchanges/binance.py:184-219]()

---

## ExchangeInterface Hierarchy

Rotki defines a three-tier inheritance hierarchy for exchange objects to support different capability levels:

| Class                     | Purpose                                            | Key Methods                                                        |
|---------------------------|----------------------------------------------------|-------------------------------------------------------------------|
| `ExchangeWithoutApiSecret` | Base for exchanges that may not require an API secret. Stores API key & minimal state. | `edit_exchange_credentials()`, `location_id()`                    |
| `ExchangeInterface`        | Full exchange interface implementing querying and data fetching. | `query_balances()`, `validate_api_key()`, `query_online_history_events()`, `query_history_events()`, `send_history_events_status_msg()` |
| `ExchangeWithExtras`       | Optional interface for exchanges requiring extra configuration beyond API credentials. | `edit_exchange_extras()`, `reset_to_db_extras()`                  |
| `SignatureGeneratorMixin`  | Mixin providing HMAC signature generation utilities for request signing. | `generate_hmac_signature()`, `generate_hmac_b64_signature()`, `generate_hmac_digest()` |

### Class Hierarchy Diagram

```mermaid
classDiagram
    class ExchangeWithoutApiSecret {
        +str name
        +Location location
        +ApiKey api_key
        +DBHandler db
        +requests.Session session
        +bool first_connection_made
        +edit_exchange_credentials()
        +location_id() ExchangeLocationID
    }

    class ExchangeInterface {
        +query_balances() ExchangeQueryBalances
        +validate_api_key() tuple[bool, str]
        +first_connection() None
        +query_online_history_events(...) tuple
        +query_history_events() None
        +send_history_events_status_msg() None
    }

    class ExchangeWithExtras {
        <<interface>>
        +edit_exchange_extras(extras: dict) tuple[bool, str]
        +reset_to_db_extras() None
    }

    class SignatureGeneratorMixin {
        +ApiSecret secret
        +generate_hmac_signature() str
        +generate_hmac_b64_signature() str
        +generate_hmac_digest() bytes
    }

    ExchangeWithoutApiSecret <|-- ExchangeInterface
    ExchangeInterface ..|> ExchangeWithExtras : optional implements
    ExchangeInterface <|-- Kraken
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- Coinbase
    ExchangeInterface <|-- Poloniex
    ExchangeInterface <|-- Bitstamp
    ExchangeInterface <|-- Gemini

    SignatureGeneratorMixin <|-- Kraken
    SignatureGeneratorMixin <|-- Binance
    SignatureGeneratorMixin <|-- Poloniex

    ExchangeWithExtras <|.. Kraken
    ExchangeWithExtras <|.. Binance
```

This design modularizes features while maintaining a uniform interface for interacting with exchanges.

**Sources**: [rotkehlchen/exchanges/exchange.py:59-168]()

---

## ExchangeManager

The `ExchangeManager` class manages all connected exchanges, allowing multiple accounts per exchange location.

### Core Data Structure

```python
connected_exchanges: dict[Location, list[ExchangeInterface]]
```

It also coordinates thread-safe modifications to the registry with a lock to avoid race conditions during concurrent API modifications.

### Key Methods and Responsibilities

| Method           | Purpose                                                  | Database Impact                                         |
|------------------|----------------------------------------------------------|---------------------------------------------------------|
| `get_exchange()` | Retrieve specific exchange instance by name and location | Read                                                    |
| `iterate_exchanges()` | Yield all connected and syncing exchanges (excludes disabled) | Read (from cached settings)                             |
| `edit_exchange()` | Edit credentials and extras for a particular exchange    | Write (updates credentials and extras tables)            |
| `delete_exchange()` | Remove exchange instance and its persisted data          | Write (deletes credentials, clears related query ranges) |
| `setup_exchange()` | Instantiate new exchange object, validate credentials, and register | Write (adds credentials), validates connectivity        |

### Exchange Setup Flow

The following diagram illustrates the steps when a new exchange is created and connected:

```mermaid
sequenceDiagram
    participant API as "REST API"
    participant EM as "ExchangeManager"
    participant Factory as "Exchange Factory Method"
    participant Exchange as "ExchangeInstance"
    participant DB as "DBHandler"
    
    API->>EM: setup_exchange(location, name, api_key, api_secret, ...)
    EM->>Factory: _get_exchange_module_name(location)
    Factory-->>EM: module_name
    EM->>Factory: import_module(module_name)
    Factory-->>EM: exchange_module
    
    EM->>Exchange: __init__(name, api_key, secret, db, msg_agg)
    Exchange->>Exchange: first_connection()
    Exchange->>Exchange: validate_api_key()
    
    alt Credentials valid
        Exchange-->>EM: (True, "")
        EM->>DB: add_exchange_credentials()
        DB-->>EM: success
        EM->>EM: connected_exchanges[location].append(exchange)
        EM-->>API: (True, "")
    else Credentials invalid
        Exchange-->>EM: (False, error_msg)
        EM-->>API: (False, error_msg)
    end
```

This flow ensures that only validated exchanges are registered and persisted.

### Editing Exchange Credentials

The `edit_exchange()` function edits both the in-memory exchange instance and the database:

- Calls `edit_exchange_credentials()` on the exchange instance.
- Validates new credentials with `validate_api_key()`.
- Reverts to original credentials if validation fails.
- For exchanges implementing `ExchangeWithExtras`, edits extras via `edit_exchange_extras()`, reverting on failure.
- Updates the database atomically.

### Concurrency Control

A locking mechanism (`registry_lock`) guarantees serialized updates to the `connected_exchanges` and database state, preventing race conditions on concurrent REST API calls.

**Sources**: [rotkehlchen/exchanges/manager.py:36-250]()

---

## Exchange Implementation Pattern

While each exchange is unique, implementations follow a shared pattern exemplified below with the Kraken exchange.

### Initialization and Configuration

The exchange constructor typically:

- Stores identifying properties (name, location).
- Decodes and stores API secrets (e.g., base64 decoding for Kraken).
- Configures HTTP session headers and timeouts.
- Establishes rate limits based on account type (e.g., `STARTER`, `INTERMEDIATE`, `PRO` for Kraken).

Example diagram for Kraken initialization interplay:

```mermaid
graph LR
    subgraph "Kraken Exchange Initialization"
        Init[__init__ method]
        SetAccount[set_account_type]
        SetRateLimits[Configure call limits, rate reduction interval]
        Validate[validate_api_key (test multiple permission scopes)]
        FirstConn[first_connection (set flag)]
    end
    
    Init --> SetAccount
    SetAccount --> SetRateLimits
    Init --> Validate
    Init --> FirstConn
```

Rate limits differ by account type, influencing API call allowance and backoff behavior.

**Sources**: [rotkehlchen/exchanges/kraken.py:163-211]()

### API Query with Retry and Rate Limiting

Most exchanges implement a robust `api_query()` method or variant that:

- Checks current request rate limits.
- Applies backoff and call counter adjustments to satisfy exchange rate limits.
- Constructs HTTP requests, including signatures/nonces for authentication.
- Retries on transient HTTP errors like 418, 429, 504.
- Parses JSON responses and handles API-supplied errors.

The flow is:

```mermaid
graph TB
    Start[api_query method]
    CheckRate{At rate limit?}
    CalculateBackoff[Calculate backoff and reduce call counters]
    Sleep[cancellable_sleep]
    BuildRequest[Build HTTP request, add signature, nonce]
    SendRequest[Send HTTP POST/GET]
    CheckStatus{HTTP status?}
    ParseJSON[Parse JSON response]
    CheckAPIError{API error field?}
    ReturnResult[Return data]
    RaiseError[Raise RemoteError or custom]
    
    Start --> CheckRate
    CheckRate -->|Yes| CalculateBackoff
    CalculateBackoff --> Sleep
    Sleep --> CheckRate
    CheckRate -->|No| BuildRequest
    BuildRequest --> SendRequest
    SendRequest --> CheckStatus
    CheckStatus -->|200| ParseJSON
    CheckStatus -->|418/429/504| SleepAndRetry
    CheckStatus -->|Other| RaiseError
    SleepAndRetry --> Start
    ParseJSON --> CheckAPIError
    CheckAPIError -->|No| ReturnResult
    CheckAPIError -->|Yes| RaiseError
```

**Sources**: [rotkehlchen/exchanges/kraken.py:290-343](), [rotkehlchen/exchanges/binance.py:395-418](), [rotkehlchen/exchanges/poloniex.py:249-301]()

---

## API Authentication Methods

### HMAC-Based Authentication (Kraken, Binance, Poloniex)

Most exchanges use HMAC signatures:

```mermaid
graph LR
    Nonce[Generate nonce (timestamp_ms)]
    PostData[URL encode POST data]
    Message[Construct message: urlpath + SHA256(nonce + post_data)]
    HMAC[HMAC-SHA512 with secret]
    B64Encode[Base64 encode signature]
    Header[Insert signature into headers, e.g. API-Sign]
    
    Nonce --> PostData
    PostData --> Message
    Message --> HMAC
    HMAC --> B64Encode
    B64Encode --> Header
```

This pattern ensures request authentication and integrity.

**Sources**: [rotkehlchen/exchanges/kraken.py:345-379](), [rotkehlchen/exchanges/binance.py:306-347](), [rotkehlchen/exchanges/poloniex.py:186-236]()

### JWT-Based Authentication (Coinbase)

Coinbase uses JWT authentication with ECDSA or EdDSA keys:

```mermaid
graph TB
    DetectKeyType[Detect key type: ECDSA or ED25519]
    LoadPrivateKey[Load private key from secret]
    BuildPayload[Build JWT claims: sub, iss, nbf, exp, uri]
    SignJWT[Sign JWT with ES256 or EdDSA alg]
    AddNonce[Add nonce to JWT header]
    SendRequest[Add JWT Bearer token to authorization header]
    
    DetectKeyType --> LoadPrivateKey
    LoadPrivateKey --> BuildPayload
    BuildPayload --> SignJWT
    SignJWT --> AddNonce
    AddNonce --> SendRequest
```

This mechanism provides strong cryptographic authentication.

**Sources**: [rotkehlchen/exchanges/coinbase.py:88-224]()

---

## Balance Querying

All exchanges implement the `query_balances()` method which returns a tuple `(balances_dict, error_string)` where:

- `balances_dict`: Maps `AssetWithOracles` to `Balance` objects representing asset amounts and their USD values.
- `error_string`: Empty if successful, else an error message.

### Balance Query Flow

```mermaid
sequenceDiagram
    participant Client as "Caller"
    participant Exchange as "ExchangeInterface Instance"
    participant Cache as "@cache_response_timewise Decorator"
    participant Lock as "@protect_with_lock Decorator"
    participant RemoteAPI as "Exchange API endpoint"
    participant Inquirer as "Price Inquirer"
    participant DB as "Database/Cache"
    
    Client->>Exchange: query_balances()
    Exchange->>Lock: acquire lock
    Lock->>Cache: check cached balances
    
    alt Cache valid
        Cache-->>Exchange: return cached balances
    else Cache invalid
        Exchange->>RemoteAPI: query balance endpoint
        RemoteAPI-->>Exchange: raw balance response
        
        loop for each asset in balances
            Exchange->>Exchange: convert symbol to AssetWithOracles
            Exchange->>Inquirer: get USD price for asset
            Inquirer-->>Exchange: USD price
            Exchange->>Exchange: create Balance(amount, usd_value)
        end
        
        Exchange->>Cache: update cached balances
        Cache-->>Exchange: new balances dictionary
    end
    
    Exchange->>Lock: release lock
    Exchange-->>Client: (balances, "")
```

### Exchange-Specific Balance Handling

- **Kraken**: Handles special cases such as staking assets with '.S' suffix and Kraken fees (KFEE) that have price zero. Balances are carefully filtered and converted.  
  *[rotkehlchen/exchanges/kraken.py:382-449]*

- **Binance**: Queries multiple wallets (spot, funding, lending, futures) separately and aggregates balances.  
  *[rotkehlchen/exchanges/binance.py:482-683]*

- **Coinbase**: Filters out zero balances and handles vault wallet balances distinctively.  
  *[rotkehlchen/exchanges/coinbase.py:349-419]*

**Sources**: [rotkehlchen/exchanges/exchange.py:124-144](), [rotkehlchen/exchanges/kraken.py:382-449](), [rotkehlchen/exchanges/binance.py:482-683](), [rotkehlchen/exchanges/coinbase.py:349-419]()

---

## History Events Processing

Exchanges support querying complete asset movement and trade histories via the `query_online_history_events()` method, which is called iteratively during `query_history_events()`.

### History Events Architecture Flow

```mermaid
graph TB
    subgraph "History Query Workflow"
        Start[query_history_events]
        GetRanges[DBQueryRanges.get_location_query_ranges]
        Loop{Iterate over time ranges}
        QueryAPI[query_online_history_events(start_ts, end_ts)]
        ProcessRaw[Process raw exchange API data]
        Convert[Convert to HistoryBaseEntry instances]
        SaveDB[DBHistoryEvents.add_history_events]
        UpdateRange[Update query ranges in DB]
        
        Start --> GetRanges
        GetRanges --> Loop
        Loop -->|Has ranges| QueryAPI
        QueryAPI --> ProcessRaw
        ProcessRaw --> Convert
        Convert --> SaveDB
        SaveDB --> UpdateRange
        UpdateRange --> Loop
        Loop -->|No ranges left| End[Done]
    end
    
    subgraph "Supported Event Types"
        AssetMovement[AssetMovement<br/>Deposits, Withdrawals]
        SwapEvent[SwapEvent<br/>Trades]
        HistoryEvent[Staking, Rewards, Transfers]
    end
    
    Convert --> AssetMovement
    Convert --> SwapEvent
    Convert --> HistoryEvent
```

Each exchange processes its API data into these canonical event types for unified accounting downstream.

**Sources**: [rotkehlchen/exchanges/exchange.py:281-320](), [rotkehlchen/exchanges/kraken.py:556-851]()

### Example: Kraken Trade Processing

Kraken aggregates ledger events by `refid` and filters spend/receive pairs, converting them into swap events. Complex ledger handling includes removing canceling ledger legs and handling futures logs.

```mermaid
graph TB
    QueryLedger[query_until_finished Ledger API]
    GroupByRefID[Group entries by refid]
    EventTypeDecision{Event type (trade, deposit, withdrawal, etc.)}
    
    Trade[type=trade/receive/spend]
    Movement[type=deposit/withdrawal]
    Staking[type=staking]
    Adjustment[type=adjustment]
    
    ProcessTrade[process_kraken_events_for_trade]
    MatchLegs[Match spend/receive event pairs]
    CreateSwap[create_swap_events_multi_fee]
    
    QueryLedger --> GroupByRefID
    GroupByRefID --> EventTypeDecision
    EventTypeDecision --> Trade
    EventTypeDecision --> Movement
    EventTypeDecision --> Staking
    EventTypeDecision --> Adjustment
    Trade --> ProcessTrade
    ProcessTrade --> MatchLegs
    MatchLegs --> CreateSwap
```

**Sources**: [rotkehlchen/exchanges/kraken.py:556-851]()

---

## Rate Limiting and Retry Logic

Each exchange implements a rate limiting mechanism consistent with its API guidelines, helping prevent bans.

### Kraken Rate Limiting

Kraken maintains a call counter and reduces it periodically based on account type specifications:

```mermaid
graph TB
    CheckCounter{call_counter + max_increase > call_limit?}
    CalculateReduction[Calculate reduction based on last query timestamp]
    UpdateCounter[Decrease call_counter accordingly]
    StillLimited{Still at limit?}
    Backoff[Sleep for reduction_every_secs * 2]
    RetryTries[tries -= 1]
    MakeCall[Perform API call]
    UpdateTS[Update last query timestamp]
    IncreaseCounter[Increment call_counter by 1 or 2]

    CheckCounter -->|Yes| CalculateReduction
    CalculateReduction --> UpdateCounter
    UpdateCounter --> StillLimited
    StillLimited -->|Yes| Backoff
    Backoff --> RetryTries
    RetryTries --> CheckCounter
    StillLimited -->|No| MakeCall
    CheckCounter -->|No| MakeCall
    MakeCall --> UpdateTS
    UpdateTS --> IncreaseCounter
```

**Rate Limits by Account Type:**

| Account Type  | call_limit | reduction_every_secs |
|---------------|------------|---------------------|
| STARTER       | 15         | 3                   |
| INTERMEDIATE  | 20         | 2                   |
| PRO           | 20         | 1                   |

**Sources**: [rotkehlchen/exchanges/kraken.py:163-170](), [rotkehlchen/exchanges/kraken.py:290-343]()

### Binance Retry Logic

Binance uses an exponential backoff for HTTP 418 or 429 errors:

```mermaid
graph LR
    APIcall[Make API call]
    CheckStatus{HTTP Status code?}
    Success[Parse JSON, Return Data]
    RateLimit[418/429 Error]
    Backoff[Sleep, exponential backoff]
    RetryDec[Decrease retries]
    RetryCheck{Retries left?}
    RaiseError[Raise RemoteError]

    APIcall --> CheckStatus
    CheckStatus -->|200| Success
    CheckStatus -->|418/429| RateLimit
    RateLimit --> RetryCheck
    RetryCheck -->|Yes| Backoff
    Backoff --> RetryDec
    RetryDec --> APIcall
    RetryCheck -->|No| RaiseError
```

**Sources**: [rotkehlchen/exchanges/binance.py:395-418]()

---

## Credential Management

### Storage and Encryption

Exchange API credentials are stored securely encrypted in the user's SQLCipher-protected database. The schema includes:

- `user_credentials` table: stores exchange location, account name, API key, secret, and passphrase if applicable.
- `user_credentials_extras` table: stores additional exchange-specific properties keyed by exchange and name.

```mermaid
graph TB
    subgraph UserDB
        CredentialsTable[(user_credentials)]
        CredentialsSchema["location TEXT<br/>name TEXT<br/>api_key TEXT<br/>api_secret TEXT<br/>passphrase TEXT"]
    end

    subgraph ExtrasDB
        ExtrasTable[(user_credentials_extras)]
        ExtrasSchema["location TEXT<br/>name TEXT<br/>key TEXT<br/>value TEXT"]
    end
    
    UserDB --> CredentialsTable
    ExtrasDB --> ExtrasTable
```

### Editing Exchange Credentials Flow

```mermaid
sequenceDiagram
    participant API as "REST API"
    participant EM as "ExchangeManager"
    participant ExchangeInstance as "Exchange"
    participant DB as "DBHandler"
    
    API->>EM: edit_exchange(name, location, new_credentials, extras)
    EM->>ExchangeInstance: get_exchange(name, location)
    
    alt Credentials changed
        ExchangeInstance->>ExchangeInstance: edit_exchange_credentials(new_credentials)
        ExchangeInstance->>ExchangeInstance: validate_api_key()
        alt Validation fails
            ExchangeInstance->>ExchangeInstance: reset_to_db_credentials()
            ExchangeInstance-->>EM: (False, "Invalid credentials")
        end
    end
    
    alt Extras changed
        ExchangeInstance->>ExchangeInstance: edit_exchange_extras(extras)
        alt Edit fails
            ExchangeInstance->>ExchangeInstance: reset_to_db_credentials()
            ExchangeInstance->>ExchangeInstance: reset_to_db_extras()
            ExchangeInstance-->>EM: (False, "Invalid extras")
        end
    end
    
    EM->>DB: update_exchange_credentials_and_extras()
    DB-->>EM: success
    
    alt Name changed
        ExchangeInstance->>ExchangeInstance: update name property
    end
    
    EM-->>API: (True, "")
```

This flows ensures consistent state both in-memory and in DB.

**Sources**: [rotkehlchen/exchanges/manager.py:77-149](), [rotkehlchen/exchanges/exchange.py:90-120]()

---

## Exchange-Specific Features (ExchangeWithExtras)

Certain exchanges require additional runtime-editable parameters beyond API keys.

| Exchange | Extra Property         | Type              | Purpose                             | Source               |
| -------- | --------------------- | ----------------- | --------------------------------- | -------------------- |
| Kraken   | `kraken_account_type` | `KrakenAccountType` | Influences rate limiting, query endpoints | [rotkehlchen/exchanges/kraken.py:198-230]() |
| Binance  | `binance_markets`     | `list[str]`       | Selected trading pairs for querying | [rotkehlchen/exchanges/binance.py:254-261]() |
| OKX      | `okx_location`        | `OkxLocation`     | Distinguish between unified and classic accounts | Not in provided files |

### Interface

```python
class ExchangeWithExtras:
    """Interface for exchanges with extra properties to edit."""

    @abstractmethod
    def edit_exchange_extras(self, extras: dict) -> tuple[bool, str]:
        """Edit exchange-specific extras such as account types or trading pairs."""

    def reset_to_db_extras(self) -> None:
        """Revert extras to the original database values."""
```

This interface ensures that exchanges able to customize extra settings do so in a consistent way integrated with the manager.

**Sources**: [rotkehlchen/exchanges/exchange.py:48-67](), [rotkehlchen/exchanges/kraken.py:213-230](), [rotkehlchen/exchanges/binance.py:254-261]()

---

## Error Handling

Exchanges apply consistent handling for various error categories encountered during queries:

```mermaid
graph TB
    subgraph "Exchange Query Error Handling"
        APIRequest[Try API query]
        ExceptionCheck{Exception type?}
        
        RemoteError[RemoteError<br/>Network/API failure]
        DeserializationError[DeserializationError<br/>Invalid format]
        UnknownAsset[UnknownAsset]
        UnsupportedAsset[UnsupportedAsset]
        
        LogError[log.error]
        SendMsg[msg_aggregator.add_error]
        SendUnknownAsset[send_unknown_asset_message]
        Continue[Continue with partial results]
        ReturnPartial[Return partial/empty result]
    end
    
    APIRequest --> ExceptionCheck
    ExceptionCheck --> RemoteError
    ExceptionCheck --> DeserializationError
    ExceptionCheck --> UnknownAsset
    ExceptionCheck --> UnsupportedAsset
    
    RemoteError --> LogError
    DeserializationError --> LogError
    UnknownAsset --> SendUnknownAsset
    UnsupportedAsset --> LogError
    
    LogError --> SendMsg
    SendMsg --> Continue
    SendUnknownAsset --> Continue
    Continue --> ReturnPartial
```

### Exchange-Specific Error Cases

- **Kraken**:  
  - Missing `"result"` key in response returns empty balances without failure.  
  - Rate limit exceeded errors trigger retries with backoff.  
  - Unknown assets in history events report user messages but processing continues.  
  *[rotkehlchen/exchanges/kraken.py:121-160]()*  

- **Binance**:  
  - Permission error code `-2015` (`REJECTED_MBX_KEY`) raises `BinancePermissionError`.  
  *[rotkehlchen/exchanges/binance.py:380-393]()*  

- **Coinbase**:  
  - HTTP 403 errors raise `CoinbasePermissionError`.  
  *[rotkehlchen/exchanges/coinbase.py:300-312]()*  

This consistent strategy ensures smooth API interaction without losing useful data or silently failing.

**Sources**: [rotkehlchen/exchanges/kraken.py:121-160](), [rotkehlchen/exchanges/binance.py:120-124](), [rotkehlchen/exchanges/coinbase.py:126-128]()

---

# Summary

Rotki’s exchange integration subsystem provides a layered, modular architecture that:

- Abstracts diverse exchange APIs behind a unified interface.
- Manages multiple concurrent exchange instances with thread-safe token and settings management.
- Implements robust error handling, retry, and rate limiting.
- Supports advanced authentication schemes including HMAC and JWT.
- Provides extension points via `ExchangeWithExtras` for exchange-specific settings.
- Persists credentials and query progress securely in an encrypted database.
- Facilitates consistent data acquisition for portfolio and tax calculation features.

This design allows Rotki to support more than 20 exchanges with consistent interfaces, solid error resilience, and easy extensibility for new integrations.

---

**Sources**:  
- [rotkehlchen/exchanges/exchange.py:1-168]()  
- [rotkehlchen/exchanges/manager.py:1-250]()  
- [rotkehlchen/exchanges/kraken.py:163-211, 290-343, 382-449, 556-851]()  
- [rotkehlchen/exchanges/binance.py:184-219, 395-418, 482-683]()  
- [rotkehlchen/exchanges/poloniex.py:125-189, 249-301]()  
- [rotkehlchen/exchanges/coinbase.py:88-224, 300-419]()

---


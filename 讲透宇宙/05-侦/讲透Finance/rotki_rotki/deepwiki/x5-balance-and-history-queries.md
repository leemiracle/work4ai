<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Balance and History Queries · fetched 2026-11-12 -->

# Balance and History Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/exchanges/binance.py](rotkehlchen/exchanges/binance.py)
- [rotkehlchen/exchanges/bitcoinde.py](rotkehlchen/exchanges/bitcoinde.py)
- [rotkehlchen/exchanges/bitfinex.py](rotkehlchen/exchanges/bitfinex.py)
- [rotkehlchen/exchanges/bitmex.py](rotkehlchen/exchanges/bitmex.py)
- [rotkehlchen/exchanges/bitpanda.py](rotkehlchen/exchanges/bitpanda.py)
- [rotkehlchen/exchanges/bitstamp.py](rotkehlchen/exchanges/bitstamp.py)
- [rotkehlchen/exchanges/bybit.py](rotkehlchen/exchanges/bybit.py)
- [rotkehlchen/exchanges/coinbase.py](rotkehlchen/exchanges/coinbase.py)
- [rotkehlchen/exchanges/exchange.py](rotkehlchen/exchanges/exchange.py)
- [rotkehlchen/exchanges/gemini.py](rotkehlchen/exchanges/gemini.py)
- [rotkehlchen/exchanges/iconomi.py](rotkehlchen/exchanges/iconomi.py)
- [rotkehlchen/exchanges/independentreserve.py](rotkehlchen/exchanges/independentreserve.py)
- [rotkehlchen/exchanges/kraken.py](rotkehlchen/exchanges/kraken.py)
- [rotkehlchen/exchanges/kraken_futures.py](rotkehlchen/exchanges/kraken_futures.py)
- [rotkehlchen/exchanges/kucoin.py](rotkehlchen/exchanges/kucoin.py)
- [rotkehlchen/exchanges/manager.py](rotkehlchen/exchanges/manager.py)
- [rotkehlchen/exchanges/okx.py](rotkehlchen/exchanges/okx.py)
- [rotkehlchen/exchanges/poloniex.py](rotkehlchen/exchanges/poloniex.py)
- [rotkehlchen/exchanges/woo.py](rotkehlchen/exchanges/woo.py)
- [rotkehlchen/history/events/structures/asset_movement.py](rotkehlchen/history/events/structures/asset_movement.py)
- [rotkehlchen/history/events/structures/swap.py](rotkehlchen/history/events/structures/swap.py)
- [rotkehlchen/history/skipped.py](rotkehlchen/history/skipped.py)
- [rotkehlchen/tests/api/test_exchanges.py](rotkehlchen/tests/api/test_exchanges.py)
- [rotkehlchen/tests/api/test_history.py](rotkehlchen/tests/api/test_history.py)
- [rotkehlchen/tests/api/test_skipped_events.py](rotkehlchen/tests/api/test_skipped_events.py)
- [rotkehlchen/tests/exchanges/test_binance.py](rotkehlchen/tests/exchanges/test_binance.py)
- [rotkehlchen/tests/exchanges/test_binance_us.py](rotkehlchen/tests/exchanges/test_binance_us.py)
- [rotkehlchen/tests/exchanges/test_bitcoinde.py](rotkehlchen/tests/exchanges/test_bitcoinde.py)
- [rotkehlchen/tests/exchanges/test_bitfinex.py](rotkehlchen/tests/exchanges/test_bitfinex.py)
- [rotkehlchen/tests/exchanges/test_bitmex.py](rotkehlchen/tests/exchanges/test_bitmex.py)
- [rotkehlchen/tests/exchanges/test_bitstamp.py](rotkehlchen/tests/exchanges/test_bitstamp.py)
- [rotkehlchen/tests/exchanges/test_bybit.py](rotkehlchen/tests/exchanges/test_bybit.py)
- [rotkehlchen/tests/exchanges/test_coinbase.py](rotkehlchen/tests/exchanges/test_coinbase.py)
- [rotkehlchen/tests/exchanges/test_gemini.py](rotkehlchen/tests/exchanges/test_gemini.py)
- [rotkehlchen/tests/exchanges/test_iconomi.py](rotkehlchen/tests/exchanges/test_iconomi.py)
- [rotkehlchen/tests/exchanges/test_independentreserve.py](rotkehlchen/tests/exchanges/test_independentreserve.py)
- [rotkehlchen/tests/exchanges/test_kraken.py](rotkehlchen/tests/exchanges/test_kraken.py)
- [rotkehlchen/tests/exchanges/test_kucoin.py](rotkehlchen/tests/exchanges/test_kucoin.py)
- [rotkehlchen/tests/exchanges/test_okx.py](rotkehlchen/tests/exchanges/test_okx.py)
- [rotkehlchen/tests/exchanges/test_poloniex.py](rotkehlchen/tests/exchanges/test_poloniex.py)
- [rotkehlchen/tests/exchanges/test_woo.py](rotkehlchen/tests/exchanges/test_woo.py)
- [rotkehlchen/tests/fixtures/__init__.py](rotkehlchen/tests/fixtures/__init__.py)
- [rotkehlchen/tests/fixtures/exchanges/kucoin.py](rotkehlchen/tests/fixtures/exchanges/kucoin.py)
- [rotkehlchen/tests/pylint/conftest.py](rotkehlchen/tests/pylint/conftest.py)
- [rotkehlchen/tests/unit/accounting/test_exchanges.py](rotkehlchen/tests/unit/accounting/test_exchanges.py)
- [rotkehlchen/tests/utils/constants.py](rotkehlchen/tests/utils/constants.py)
- [rotkehlchen/tests/utils/exchanges.py](rotkehlchen/tests/utils/exchanges.py)
- [rotkehlchen/tests/utils/history.py](rotkehlchen/tests/utils/history.py)
- [rotkehlchen/tests/utils/kraken.py](rotkehlchen/tests/utils/kraken.py)

</details>



This document describes how Rotki queries balances and historical events (trades, deposits, withdrawals) from centralized exchanges. It covers the common interface, query patterns, caching strategies, pagination handling, and exchange-specific implementations.

For blockchain balance queries, see [Blockchain Data Collection](#4.2). For balance aggregation across all sources, see [Balance Aggregation](#5.3). For the high-level exchange interface, see [Exchange Interface and Manager](#4.1.1).

---

## Overview

Exchange balance and history queries follow a standardized interface defined in `ExchangeInterface` but are implemented differently by each exchange based on their API capabilities. The system handles:

- **Balance Queries**: Current holdings across spot, margin, futures, lending, and other wallet types
- **History Event Queries**: Trades, deposits, withdrawals, and other historical activities
- **Rate Limiting**: Exchange-specific backoff and retry logic
- **Caching**: Time-based caching to avoid redundant API calls
- **Pagination**: Handling large result sets across multiple API requests
- **Event Normalization**: Converting exchange-specific formats to Rotki's internal event structures

---

## Balance Query System

### Interface Definition

All exchanges implement the `query_balances()` method from the `ExchangeInterface` base class:

```python
def query_balances(self, **kwargs: Any) -> ExchangeQueryBalances
```

The return type `ExchangeQueryBalances` is a tuple:
- `dict[AssetWithOracles, Balance] | None`: Map of assets to their balances, or `None` on error
- `str`: Empty string on success, error message on failure

**Sources:** [rotkehlchen/exchanges/exchange.py:52-104]()

### Balance Query Flow

```mermaid
graph TB
    API["API Endpoint<br/>(e.g., /balances)"]
    QueryBalances["query_balances()"]
    Cache["@cache_response_timewise()"]
    Lock["@protect_with_lock()"]
    
    APIQuery["Exchange API Query<br/>(api_query, _api_query, etc.)"]
    RateLimit["Rate Limit Check"]
    Retry["Retry Logic"]
    
    AssetConvert["Asset Conversion<br/>asset_from_exchange()"]
    PriceQuery["Inquirer.find_usd_price()"]
    Balance["Balance(amount, usd_value)"]
    
    Result["dict[AssetWithOracles, Balance]"]
    Error["Error Handling"]
    
    API --> QueryBalances
    QueryBalances --> Cache
    Cache --> Lock
    Lock --> APIQuery
    
    APIQuery --> RateLimit
    RateLimit --> Retry
    Retry --> APIQuery
    Retry --> AssetConvert
    
    AssetConvert --> PriceQuery
    PriceQuery --> Balance
    Balance --> Result
    
    APIQuery --> Error
    AssetConvert --> Error
    PriceQuery --> Error
    Error --> Result
```

**Sources:** [rotkehlchen/exchanges/exchange.py:137-144](), [rotkehlchen/exchanges/kraken.py:381-448](), [rotkehlchen/exchanges/binance.py:481-545]()

### Caching Strategy

Balance queries use the `@cache_response_timewise()` decorator to prevent excessive API calls:

| Exchange | Cache TTL | Notes |
|----------|-----------|-------|
| Default | 5 minutes | Defined in `CacheableMixIn` |
| Kraken | Configurable via `cache_ttl_secs` | Can be set to 0 for testing |
| Binance | 5 minutes | Standard caching |

The cache is keyed by the exchange instance, so multiple exchange accounts maintain separate caches. The `@protect_with_lock()` decorator ensures thread-safe access.

**Sources:** [rotkehlchen/utils/mixins/cacheable.py](), [rotkehlchen/exchanges/kraken.py:381-383]()

### Exchange-Specific Balance Implementations

#### Kraken Balance Query

Kraken queries a single `Balance` endpoint and aggregates results:

```mermaid
graph LR
    Query["api_query('Balance')"]
    Parse["Parse kraken_balances"]
    Convert["asset_from_kraken()"]
    Price["Inquirer.find_usd_price()"]
    Aggregate["assets_balance[asset] += Balance"]
    Return["Return dict"]
    
    Query --> Parse
    Parse --> Convert
    Convert --> Price
    Price --> Aggregate
    Aggregate --> Return
```

Special handling:
- **Staking assets**: `.S` suffix (e.g., `ETH2.S`) mapped to base asset
- **Margin assets**: `.M` suffix (e.g., `EUR.M`) mapped to base asset
- **KFEE**: No USD price lookup (fee rebate asset with no market value)

**Sources:** [rotkehlchen/exchanges/kraken.py:381-448]()

#### Binance Balance Query

Binance queries multiple wallet types and aggregates them:

```mermaid
graph TB
    QueryBalances["query_balances()"]
    
    Spot["_query_spot_balances()<br/>api_query_dict('account')"]
    Funding["_query_funding_balances()<br/>api_query_list('asset/get-funding-asset')"]
    Lending["_query_lending_balances()<br/>Simple Earn positions"]
    CrossCollateral["Cross-collateral margins"]
    Futures["USDT/Coin futures<br/>(if enabled)"]
    
    AddBalances["_add_balances()<br/>Aggregate results"]
    Result["Return combined balances"]
    
    QueryBalances --> Spot
    QueryBalances --> Funding
    QueryBalances --> Lending
    QueryBalances --> CrossCollateral
    QueryBalances --> Futures
    
    Spot --> AddBalances
    Funding --> AddBalances
    Lending --> AddBalances
    CrossCollateral --> AddBalances
    Futures --> AddBalances
    
    AddBalances --> Result
```

Special handling:
- **LD prefix**: Lending Daily assets (e.g., `LDUSDT`) are queried separately from Simple Earn endpoints and not included in spot balances
- **Flexible positions**: Query `simple-earn/flexible/position` with pagination
- **Locked positions**: Query `simple-earn/locked/position` with pagination
- **Futures wallets**: Queried only if the API key has futures permissions

**Sources:** [rotkehlchen/exchanges/binance.py:481-683]()

#### Coinbase Balance Query

Coinbase queries all accounts and filters active ones:

- Calls `/accounts` endpoint and filters accounts with non-zero balance or open flags
- Maps Coinbase-specific asset symbols to internal assets
- Handles unknown assets with error messages
- Aggregates balances across all accounts

**Sources:** [rotkehlchen/exchanges/coinbase.py:349-419]()

---

## History Events Query System

### Event Types

History events are represented by three main types in Rotki's internal data structures:

| Event Type        | Description                   | Key Fields                             |
|-------------------|-------------------------------|--------------------------------------|
| `HistoryEvent`    | Generic events (rewards, fees, transfers) | `event_type`, `event_subtype`, `asset`, `amount` |
| `SwapEvent`       | Trades/swaps between assets    | Extends `HistoryEvent` with swap-specific fields |
| `AssetMovement`   | Deposits and withdrawals       | Extends `HistoryEvent` with `address`, `tx_id` |

All events inherit from `HistoryBaseEntry` and share common fields:
- `timestamp`: When the event occurred
- `location`: Exchange identifier (e.g., `Location.KRAKEN`)
- `location_label`: Specific exchange account name (e.g., API key label)
- `group_identifier`: Links related events (e.g., trade spend/receive/fee)
- `notes`: Human-readable description of the event

**Sources:** [rotkehlchen/history/events/structures/base.py:53-120](), [rotkehlchen/history/events/structures/swap.py:13-122](), [rotkehlchen/history/events/structures/asset_movement.py:9-62]()

### Query Interface

The base interface defines two key methods for event history retrieval (`ExchangeInterface`):

```python
def query_online_history_events(
    self,
    start_ts: Timestamp,
    end_ts: Timestamp,
    force_refresh: bool = False,
) -> tuple[Sequence['HistoryBaseEntry'], Timestamp]:
    """Query exchange API for history events"""

def query_history_events(self) -> None:
    """Orchestrate querying with DB range management"""
```

`query_history_events()` is implemented by the base exchange class and performs the following steps:

1. Determine unqueried time ranges using `DBQueryRanges.get_location_query_ranges()` for `history_events`
2. For each time range, call `query_online_history_events()` implemented by each exchange, to fetch events
3. Save new events to the database using `DBHistoryEvents.add_history_events()`
4. Update local and DB cached queried time ranges with `update_used_query_range()`
5. Send progress and status updates via WebSocket messages

**Sources:** [rotkehlchen/exchanges/exchange.py:180-320]()

### History Query Flow

```mermaid
graph TB
    Start["query_history_events()"]
    WS1["WebSocket: QUERYING_EVENTS_STARTED"]
    
    DBRanges["DBQueryRanges.get_location_query_ranges()<br/>Determine unqueried periods"]
    
    Loop["For each (start_ts, end_ts)"]
    WS2["WebSocket: STATUS_UPDATE"]
    
    OnlineQuery["query_online_history_events()<br/>Exchange-specific implementation"]
    
    Parse["Parse & Deserialize Events"]
    Transform["Transform to HistoryEvent/<br/>SwapEvent/AssetMovement"]
    
    DBWrite["db.add_history_events()<br/>Write to database"]
    UpdateRange["ranges.update_used_query_range()<br/>Mark period as queried"]
    
    CheckError["actual_end_ts == query_end_ts?"]
    WS3["WebSocket: QUERYING_EVENTS_FINISHED"]
    
    Start --> WS1
    WS1 --> DBRanges
    DBRanges --> Loop
    Loop --> WS2
    WS2 --> OnlineQuery
    OnlineQuery --> Parse
    Parse --> Transform
    Transform --> DBWrite
    DBWrite --> UpdateRange
    UpdateRange --> CheckError
    CheckError -->|No| WS3
    CheckError -->|Yes| Loop
    Loop --> WS3
```

**Sources:** [rotkehlchen/exchanges/exchange.py:281-320]()

### Kraken History Query Implementation

Kraken uses the unified `Ledgers` endpoint which returns all types of events in a single format. The implemented flow includes:

- Use `query_until_finished('Ledgers')` helper to handle offset-based pagination
- Group raw ledger entries by `refid` to combine related entries representing one event
- Map Kraken ledger types to internal history event types using `kraken_ledger_entry_type_to_ours()`
- Special treatment for tokenized asset trades to remove offsetting ledger legs
- Convert trades into `SwapEvent`s; deposits/withdrawals into `AssetMovement`s
- Use `process_kraken_raw_events()` and `process_kraken_trades()` functions for this

```mermaid
graph TB
    QueryOnline["query_online_history_events()"]
    
    QueryUntilFinished["query_until_finished('Ledgers')<br/>Handle pagination"]
    
    ProcessRaw["process_kraken_raw_events()<br/>Group by refid"]
    
    HistoryEventFromKraken["history_event_from_kraken()<br/>Per event group"]
    
    LedgerType{{"Ledger Entry Type"}}
    
    Trade["type='trade'<br/>Create HistoryEvent"]
    Deposit["type='deposit'<br/>Create AssetMovement"]
    Withdrawal["type='withdrawal'<br/>Create AssetMovement"]
    Transfer["type='transfer'<br/>Handle staking/spot transfers"]
    Staking["type='staking'<br/>Create HistoryEvent"]
    
    ProcessTrades["process_kraken_trades()<br/>Convert to SwapEvent"]
    
    Result["Return events, max_ts"]
    
    QueryOnline --> QueryUntilFinished
    QueryUntilFinished --> ProcessRaw
    ProcessRaw --> HistoryEventFromKraken
    HistoryEventFromKraken --> LedgerType
    
    LedgerType -->|"trade"| Trade
    LedgerType -->|"deposit"| Deposit
    LedgerType -->|"withdrawal"| Withdrawal
    LedgerType -->|"transfer"| Transfer
    LedgerType -->|"staking"| Staking
    
    Trade --> ProcessTrades
    
    ProcessTrades --> Result
    Deposit --> Result
    Withdrawal --> Result
    Transfer --> Result
    Staking --> Result
```

Key implementation details:

- Pagination is via offset and count inside `query_until_finished()` which repeatedly queries with `offset`
- Ledger entries with the same `refid` are grouped, associating spend and receive legs of trades and other complex events
- Trades are converted to SwapEvents using `process_kraken_trades()`
- Non-trade ledger entries produce HistoryEvents or AssetMovements

**Sources:** [rotkehlchen/exchanges/kraken.py:448-530](), [rotkehlchen/exchanges/kraken.py:678-742](), [rotkehlchen/exchanges/kraken.py:790-850]()

### Binance History Query Implementation

Binance implements history queries by splitting event categories and querying them separately:

- **Trades**: Use `myTrades` endpoint per selected trade pairs (configured via `binance_selected_trade_pairs`)
  - Trades converted to `SwapEvent`s by `trade_from_binance()`
  - Pagination managed by timestamp ranges
- **Deposits and Withdrawals**: Use `capital/deposit/hisrec` and `capital/withdraw/history` endpoints
- **Fiat orders**: Use `fiat/orders` endpoint for fiat deposits/withdrawals
- **Simple Earn (Lending) Events**: Query flexible and locked savings via paginated endpoints and accumulate reward events

History events are assembled by aggregating event lists from these queries.

**Sources:** [rotkehlchen/exchanges/binance.py:684-828]()

### Coinbase History Query Implementation

Coinbase uses a transaction-centric approach with a per-account history query, including pagination:

- Query `/accounts` API to retrieve active accounts
- For each account:
  - Check per-account cache keys in `DBCacheDynamic` (LAST_QUERY_TS and LAST_QUERY_ID) to avoid redundant queries
  - Query `/accounts/{id}/transactions` endpoint in a paginated fashion using `next_uri` cursor
  - Group conversion transactions (`trade` type) into pairs using a temporary store for trade IDs, later converted to `SwapEvent`s
  - Other transaction types (staking, interest, send) converted to generic HistoryEvents or AssetMovements
- After processing, update cache keys to mark progress

```mermaid
graph TB
    QueryTransactions["_query_transactions()"]
    
    GetAccounts["_api_query('accounts')<br/>Get active accounts"]
    GetAccountInfo["_get_active_account_info()<br/>Filter accounts"]
    
    LoopAccounts["For each account_id"]
    
    CheckCache["Check DBCacheDynamic<br/>LAST_QUERY_TS, LAST_QUERY_ID"]
    
    QuerySingle["_query_single_account_transactions()<br/>GET /accounts/{id}/transactions"]
    
    Pagination["Handle pagination<br/>via 'next_uri'"]
    
    ProcessTx{{"Transaction Type"}}
    
    Trade["type='trade'<br/>Conversion (sell)"]
    BuySell["type='buy'/'sell'<br/>Fiat exchange"]
    AdvancedTrade["type='advanced_trade_fill'<br/>Advanced trading"]
    Interest["type='interest'/'staking_reward'<br/>Earn events"]
    Send["type='send' from user<br/>Withdrawal"]
    
    ProcessConversion["_process_trades_from_conversion()<br/>Create SwapEvent"]
    ProcessTrade["_process_coinbase_trade()<br/>Create SwapEvent"]
    DeserializeHistory["_deserialize_history_event()<br/>Create HistoryEvent"]
    
    UpdateCache["Update DBCacheDynamic<br/>LAST_QUERY_TS"]
    
    QueryTransactions --> GetAccounts
    GetAccounts --> GetAccountInfo
    GetAccountInfo --> LoopAccounts
    LoopAccounts --> CheckCache
    CheckCache --> QuerySingle
    QuerySingle --> Pagination
    Pagination --> ProcessTx
    
    ProcessTx -->|"trade"| ProcessConversion
    ProcessTx -->|"buy/sell"| ProcessTrade
    ProcessTx -->|"advanced_trade_fill"| ProcessTrade
    ProcessTx -->|"interest/staking"| DeserializeHistory
    ProcessTx -->|"send"| DeserializeHistory
    
    ProcessConversion --> UpdateCache
    ProcessTrade --> UpdateCache
    DeserializeHistory --> UpdateCache
```

**Sources:** [rotkehlchen/exchanges/coinbase.py:276-346](), [rotkehlchen/exchanges/coinbase.py:421-489]()

---

## Rate Limiting and Error Handling

### Rate Limiting Strategies

Each exchange implements its own rate limiting based on API constraints:

#### Kraken Rate Limiting

```mermaid
graph TB
    APIQuery["api_query(method, req)"]
    CheckCounter["call_counter + 2 > call_limit?"]
    
    CalcReduction["Reduce counter based on<br/>time since last query"]
    
    StillLimit["Still at limit?"]
    Backoff["gevent.sleep(reduction_every_secs * 2)"]
    
    MakeRequest["_query_private(method, req)"]
    
    Response{{"Response"}}
    
    Recoverable["Recoverable error<br/>(504, rate limit)"]
    Success["Return result"]
    
    UpdateCounter["_manage_call_counter()<br/>Increment counter"]
    
    RetryLogic["Retry with backoff"]
    
    APIQuery --> CheckCounter
    CheckCounter -->|Yes| CalcReduction
    CheckCounter -->|No| MakeRequest
    CalcReduction --> StillLimit
    StillLimit -->|Yes| Backoff
    StillLimit -->|No| MakeRequest
    Backoff --> APIQuery
    
    MakeRequest --> UpdateCounter
    UpdateCounter --> Response
    
    Response -->|Error| Recoverable
    Response -->|Success| Success
    
    Recoverable --> RetryLogic
    RetryLogic --> APIQuery
```

- Account types with call limits and reduction intervals:
  - **Starter**: 15 calls, reduce counter every 3 seconds
  - **Intermediate**: 20 calls, reduction every 2 seconds  
  - **Pro**: 20 calls, reduction every 1 second
- Weighted endpoints: `Ledgers` and `TradesHistory` cost two call points
- Implements backoff and retries on API failures or rate limiting errors

**Sources:** [rotkehlchen/exchanges/kraken.py:78-82](), [rotkehlchen/exchanges/kraken.py:197-212](), [rotkehlchen/exchanges/kraken.py:290-343]()

#### Binance Rate Limiting

Checks for HTTP status codes `418` or `429` for rate limiting:

```python
if response.status_code in {418, 429}:
    if tries_left >= 1:
        backoff_seconds = 10 / tries_left
        gevent.sleep(backoff_seconds)
        tries_left -= 1
        continue
```

Backoff time increases exponentially as retries reduce.

**Sources:** [rotkehlchen/exchanges/binance.py:394-417]()

#### Poloniex Rate Limiting

Poloniex handles 504 errors by retrying with an incremental backoff delay:

```python
tries = CachedSettings().get_query_retry_limit()
while tries >= 0:
    response = self._single_query(command, req)
    if response is None and tries >= 1:
        backoff_seconds = 20 / tries
        gevent.sleep(backoff_seconds)
        tries -= 1
```

**Sources:** [rotkehlchen/exchanges/poloniex.py:248-286]()

### Error Handling Patterns

#### Unknown Assets

When an exchange returns an asset not known to Rotki, the system logs an error and notifies the frontend to allow manual resolution:

```python
try:
    asset = asset_from_exchange(exchange_symbol)
except UnknownAsset as e:
    self.send_unknown_asset_message(
        asset_identifier=e.identifier,
        details='balance query',
    )
    continue  # Skip this balance entry
```

**Sources:** [rotkehlchen/exchanges/kraken.py:406-412](), [rotkehlchen/exchanges/binance.py:521-526]()

#### Price Query Failures

If unable to query the USD price for an asset, the event or balance entry is skipped, and an error is logged:

```python
try:
    usd_price = Inquirer.find_usd_price(asset)
except RemoteError as e:
    self.msg_aggregator.add_error(
        f'Error processing balance entry due to inability to '
        f'query USD price: {e!s}. Skipping balance entry',
    )
    continue
```

**Sources:** [rotkehlchen/exchanges/kraken.py:429-438]()

#### API Permission Errors

Exchanges detect permission-related errors and present clear messages to users, e.g., for Kraken:

```python
if 'EGeneral:Permission denied' in error:
    msg = (
        'Provided API Key does not have appropriate permissions. Make '
        'sure that the "Query Funds", "Query Open/Closed Order and Trades"'
        'and "Query Ledger Entries" actions are allowed for your Kraken API Key.'
    )
    return False, msg
```

**Sources:** [rotkehlchen/exchanges/kraken.py:270-276](), [rotkehlchen/exchanges/binance.py:283-302]()

---

## Pagination Handling

### Kraken Pagination

Kraken uses offset-based pagination implemented via `query_until_finished()`:

- Initial query returns total `count` and initial results
- Loop queries with an increasing `offset` until `offset >= count`

```python
def query_until_finished(
    self,
    endpoint: Literal['Ledgers'],
    keyname: str,
    start_ts: Timestamp,
    end_ts: Timestamp,
    extra_dict: dict | None = None,
) -> tuple[list, bool]:
    result: list = []
    response = self._query_endpoint_for_period(
        endpoint=endpoint,
        start_ts=start_ts,
        end_ts=end_ts,
        extra_dict=extra_dict,
    )
    count = response['count']
    offset = len(response[keyname])
    result.extend(response[keyname].values())
    
    while offset < count:
        response = self._query_endpoint_for_period(
            endpoint=endpoint,
            start_ts=start_ts,
            end_ts=end_ts,
            offset=offset,
            extra_dict=extra_dict,
        )
        offset += len(response[keyname])
        result.extend(response[keyname].values())
    
    return result, with_errors
```

**Sources:** [rotkehlchen/exchanges/kraken.py:448-530]()

### Binance Pagination

Binance Simple Earn endpoints use page-based pagination:

```python
current = 1
while True:
    if len(positions := self.api_query_list(
        api_type='sapi',
        method='simple-earn/flexible/position',
        options={
            'timestamp': timestamp,
            'current': current,
            'size': BINANCE_SIMPLE_EARN_HISTORY_PAGE_SIZE,
        },
    )) > 0:
        all_positions.append(('totalAmount', positions))
        current += 1
    else:
        break
```

**Sources:** [rotkehlchen/exchanges/binance.py:603-633]()

### Coinbase Pagination

Coinbase uses cursor-based pagination via `next_uri`:

```python
next_uri = f'/{self.apiversion}/{endpoint}'
while True:
    response = self.session.get(self.base_uri + next_uri)
    json_ret = jsonloads_dict(response.text)
    all_items.extend(json_ret['data'])
    
    if ignore_pagination or 'pagination' not in json_ret:
        break
    
    next_uri = json_ret['pagination']['next_uri']
    if not next_uri:
        break
```

**Sources:** [rotkehlchen/exchanges/coinbase.py:276-346]()

### Poloniex Pagination

Poloniex handles trades with time-based pagination and duplicates removal:

```python
start_ms = start * 1000
end_ms = end * 1000
current_start_ms = start_ms

while current_start_ms < end_ms:
    new_data = self.api_query_list('/trades', {
        'startTime': current_start_ms,
        'endTime': (current_end_ms := min(current_start_ms + TRADES_MAX_INTERVAL, end_ms)),
        'limit': TRADES_LIMIT,
    })
    
    if len(new_data) < TRADES_LIMIT:
        current_start_ms = current_end_ms
        continue
    
    # Handle case where more results exist
    existing_ids = {x['id'] for x in data}
    for trade in new_data:
        if trade['id'] not in existing_ids:
            data.append(trade)
    
    current_start_ms = latest_ts_ms  # Resume from last seen timestamp
```

**Sources:** [rotkehlchen/exchanges/poloniex.py:305-359]()

---

## Database Integration

### Query Range Management

The `DBQueryRanges` class tracks queried time ranges per exchange to avoid redundant event queries:

- Query for unqueried periods using:

```python
location_string = f'{self.location!s}_history_events_{self.name}'
ranges_to_query = ranges.get_location_query_ranges(
    cursor=cursor,
    location_string=location_string,
    start_ts=Timestamp(0),
    end_ts=ts_now(),
)
```

- After successful query, update the ranges:

```python
ranges.update_used_query_range(
    write_cursor=write_cursor,
    location_string=location_string,
    queried_ranges=[(query_start_ts, actual_end_ts)],
)
```

This caching of queried time ranges helps only query new or missed events.

**Sources:** [rotkehlchen/exchanges/exchange.py:286-311]()

### Event Storage

History events are stored in the encrypted user database via `DBHistoryEvents`:

```python
if len(new_events) != 0:
    db.add_history_events(write_cursor=write_cursor, history=new_events)
```

The database supports filtered queries for events by location, type, and time.

**Sources:** [rotkehlchen/exchanges/exchange.py:305-307](), [rotkehlchen/db/history_events.py]()

### Cache Management

Certain exchanges (e.g., Coinbase) maintain dynamic cache per account for history queries to skip duplicative queries:

- Store last query timestamp and entry ID per account with:

```python
self.db.set_dynamic_cache(
    write_cursor=write_cursor,
    name=DBCacheDynamic.LAST_QUERY_TS,
    value=ts_now(),
    location=self.location.serialize(),
    location_name=self.name,
    account_id=account_id,
)
self.db.set_dynamic_cache(
    write_cursor=write_cursor,
    name=DBCacheDynamic.LAST_QUERY_ID,
    value=last_tx_id,
    location=self.location.serialize(),
    location_name=self.name,
    account_id=account_id,
)
```

**Sources:** [rotkehlchen/exchanges/coinbase.py:478-487]()

---

# Mermaid Diagram: Exchange System (Natural Language ↔ Code Entities)

```mermaid
graph TD
  UIClient["Frontend Client"]
  APIServer["Rotki API Server"]
  ExchangeManager["ExchangeManager (manager.py:46-174)"]
  ExchangeInterface["ExchangeInterface (exchange.py:29-160)"]
  KrakenImpl["Kraken (kraken.py:40-270)"]
  BinanceImpl["Binance (binance.py:27-260)"]
  CoinbaseImpl["Coinbase (coinbase.py:144-510)"]
  DBHandler["DBHandler (database abstraction)"]
  DBHistoryEvents["DBHistoryEvents (db/history_events.py)"]
  DBQueryRanges["DBQueryRanges (db/ranges.py)"]
  MessageAggregator["MessagesAggregator"]

  UIClient -->|REST JSON| APIServer
  APIServer --> ExchangeManager
  ExchangeManager --> ExchangeInterface
  ExchangeInterface --> KrakenImpl
  ExchangeInterface --> BinanceImpl
  ExchangeInterface --> CoinbaseImpl

  ExchangeInterface --> DBHandler
  ExchangeInterface --> MessageAggregator
  DBHandler --> DBHistoryEvents
  DBHandler --> DBQueryRanges

  classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class ExchangeManager,ExchangeInterface,KrakenImpl,BinanceImpl,CoinbaseImpl,DBHandler,DBHistoryEvents,DBQueryRanges,MessageAggregator codeEntity;
```

**Sources:** Multiple exchange files including `exchange.py`, `manager.py`, `kraken.py`, `binance.py`, `coinbase.py`

---

# Mermaid Diagram: History Events Query Flow (Natural Language ↔ Code Entities)

```mermaid
graph LR
  QueryHistory["query_history_events() (exchange.py)"]
  DBRanges["DBQueryRanges.get_location_query_ranges()"]
  QueryOnline["query_online_history_events()"]
  ProcessRaw["process_kraken_raw_events() / trade_from_binance() / _query_transactions()"]
  DeserializeEvents["Deserialize to<br/> HistoryEvent / SwapEvent / AssetMovement"]
  SaveEvents["DBHistoryEvents.add_history_events()"]
  UpdateRanges["DBQueryRanges.update_used_query_range()"]
  WSUpdates["WebSocket Status Updates"]

  QueryHistory --> WSUpdates
  QueryHistory --> DBRanges
  DBRanges --> QueryOnline
  QueryOnline --> ProcessRaw
  ProcessRaw --> DeserializeEvents
  DeserializeEvents --> SaveEvents
  SaveEvents --> UpdateRanges
  UpdateRanges --> WSUpdates

  classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class QueryHistory,DBRanges,QueryOnline,ProcessRaw,DeserializeEvents,SaveEvents,UpdateRanges,WSUpdates codeEntity;
```

**Sources:** [rotkehlchen/exchanges/exchange.py:180-320](), [rotkehlchen/exchanges/kraken.py:400-530](), [rotkehlchen/exchanges/binance.py:700-828](), [rotkehlchen/exchanges/coinbase.py:250-490]()

---

# Summary

Rotki implements a unified but extensible system for querying exchange balances and histories. Each exchange has its own implementation details, including API nuances, pagination styles, and event formatting. The balance query subsystem returns current wallet balances with value estimates while the history query system retrieves and normalizes trade, deposit, withdrawal, and other events to internal unified event types.

Efficient querying is achieved by managing queried time ranges per exchange, caching results, and carefully handling rate limits and API errors. Event deserialization and transformation to internal event structures ensures consistent downstream processing for accounting, portfolio analytics, and reporting.

---

# Sources

- rotkehlchen/exchanges/exchange.py:40-104, 180-320  
- rotkehlchen/exchanges/kraken.py:380-530, 670-750, 770-850  
- rotkehlchen/exchanges/binance.py:480-830  
- rotkehlchen/exchanges/coinbase.py:270-490  
- rotkehlchen/exchanges/poloniex.py:240-360  
- rotkehlchen/db/history_events.py  
- rotkehlchen/db/ranges.py  
- rotkehlchen/utils/mixins/cacheable.py  
- rotkehlchen/utils/mixins/lockable.py

---


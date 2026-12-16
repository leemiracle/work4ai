<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Coinank & Derivatives Data · fetched 2026-11-19 -->

# Coinank & Derivatives Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/coinank/base_coin.go](provider/coinank/base_coin.go)
- [provider/coinank/coinank_api/base_coin.go](provider/coinank/coinank_api/base_coin.go)
- [provider/coinank/coinank_api/base_coin_test.go](provider/coinank/coinank_api/base_coin_test.go)
- [provider/coinank/coinank_api/depth_ws.go](provider/coinank/coinank_api/depth_ws.go)
- [provider/coinank/coinank_api/depth_ws_test.go](provider/coinank/coinank_api/depth_ws_test.go)
- [provider/coinank/coinank_api/kline.go](provider/coinank/coinank_api/kline.go)
- [provider/coinank/coinank_api/kline_test.go](provider/coinank/coinank_api/kline_test.go)
- [provider/coinank/coinank_api/kline_ws.go](provider/coinank/coinank_api/kline_ws.go)
- [provider/coinank/coinank_api/kline_ws_test.go](provider/coinank/coinank_api/kline_ws_test.go)
- [provider/coinank/coinank_enum/exchange.go](provider/coinank/coinank_enum/exchange.go)
- [provider/coinank/coinank_enum/instrument_agg_sort_by.go](provider/coinank/coinank_enum/instrument_agg_sort_by.go)
- [provider/coinank/coinank_enum/interval.go](provider/coinank/coinank_enum/interval.go)
- [provider/coinank/coinank_enum/product_type.go](provider/coinank/coinank_enum/product_type.go)
- [provider/coinank/coinank_enum/side.go](provider/coinank/coinank_enum/side.go)
- [provider/coinank/coinank_enum/sort_type.go](provider/coinank/coinank_enum/sort_type.go)
- [provider/coinank/coinank_enum/url.go](provider/coinank/coinank_enum/url.go)
- [provider/coinank/coinank_http.go](provider/coinank/coinank_http.go)
- [provider/coinank/instrument_agg_rank.go](provider/coinank/instrument_agg_rank.go)
- [provider/coinank/instruments.go](provider/coinank/instruments.go)
- [provider/coinank/open_interest.go](provider/coinank/open_interest.go)

</details>



The `provider/coinank/` package and its sub-package `provider/coinank/coinank_api/` form the derivatives data integration layer within NOFX. This subsystem connects NOFX to Coinank's REST and WebSocket Application Programming Interfaces, providing real-time and historical klines, order book depth, open interest metrics, funding rates, instrument rankings, and exchange enumerations. These market aggregates feed both manual monitoring dashboards and the `kernel/` AI decision engines.

---

## 1. Core HTTP Client & Response Envelopes

The base HTTP transport layer is managed by `CoinankClient`, which handles authentication via API keys, query parameter serialization, and unified response unmarshaling for all REST calls.

```go
type CoinankClient struct {
	Url    string
	Apikey string
}

type CoinankResponse[T any] struct {
	Success bool   `json:"success"`
	Code    string `json:"code"`
	Data    T      `json:"data"`
}
```

Clients are instantiated using `NewCoinankClient`, which accepts the base URL and API key. Requests are signed by injecting the `apikey` header into outbound `http.Request` objects with a default client timeout of 30 seconds.

Sources:
- `provider/coinank/coinank_http.go:16-43` [provider/coinank/coinank_http.go]()

---

## 2. REST Data Clients & Endpoints

The REST API exposes specialized modules for klines, symbol configurations, and open interest metrics.

### Klines and Base Coin Symbols
Historical klines are retrieved via `Kline`, which queries Coinank's open endpoint and maps raw float arrays into structured `KlineResult` structs containing start/end timestamps, open, high, low, close prices, volume, quantity, and trade counts.

```go
func Kline(ctx context.Context, symbol string, exchange coinank_enum.Exchange, ts int64, side coinank_enum.Side, size int, interval coinank_enum.Interval) ([]coinank.KlineResult, error)
```

Asset metadata and filterable instrument lists are retrieved through `BaseCoinSymbols`, which queries supported exchanges, products, and price precisions.

```go
func BaseCoinSymbols(ctx context.Context, exchangeName coinank_enum.Exchange, symbol string, baseCoin string) ([]BaseCoinResponse, error)
```

Sources:
- `provider/coinank/coinank_api/kline.go:18-53` [provider/coinank/coinank_api/kline.go]()
- `provider/coinank/coinank_api/base_coin.go:10-35` [provider/coinank/coinank_api/base_coin.go]()

### Open Interest & Market Analytics
The Open Interest subsystem (`provider/coinank/open_interest.go`) provides access to aggregated and exchange-specific derivatives data:
- `OpenInterestAll`: Retrieves global asset holdings grouped by exchange.
- `OpenInterestChartV2`: Fetches historical exchange charts for specific base coins and intervals.
- `OpenInterestSymbolChart`: Queries trading pair open interest with pagination and boundary timestamps (`endTime`).
- `OpenInterestKline`: Provides open interest candlestick data.
- `OpenInterestAggKline`: Aggregated open interest klines across multiple venues.
- `TickersTopOIByEx`: Real-time top open interest trackers by exchange.
- `InstrumentsOiVsMc`: Tracks Open Interest to Market Cap ratios over time.

Sources:
- `provider/coinank/open_interest.go:11-179` [provider/coinank/open_interest.go]()

```mermaid
sequenceDiagram
    participant Caller as "Strategy / Kernel"
    participant API as "provider/coinank/coinank_api/kline.go:Kline"
    participant Client as "provider/coinank/coinank_http.go:CoinankClient"
    participant Remote as "Coinank REST API"

    Caller->>API: Kline(ctx, "BTCUSDT", Binance, ts, To, 10, Hour1)
    API->>Client: get(ctx, "/api/kline/list/open", paramsMap)
    Client->>Remote: GET /api/kline/list/open?symbol=BTCUSDT&...
    Remote-->>Client: HTTP Response (JSON)
    Client-->>API: Raw JSON String
    API-->>Caller: []coinank.KlineResult
```
Sources:
- `provider/coinank/coinank_http.go:46-67` [provider/coinank/coinank_http.go]()
- `provider/coinank/coinank_api/kline.go:18-53` [provider/coinank/coinank_api/kline.go]()

---

## 3. WebSocket Real-Time Streaming Clients

For low-latency applications, Coinank provides WebSocket feeds for klines, tickers, and order book depth.

### Kline & Ticker WebSocket (`KlineWs`)
Managed in `provider/coinank/coinank_api/kline_ws.go`, `KlineWs` connects to `MainWsUrl` (`wss://ws.coinank.com/ws`), multiplexing incoming streams into Go channels (`KlineCh` and `TickersCh`).

```go
type KlineWs struct {
	conn      *websocket.Conn
	KlineCh   <-chan *WsResult[coinank.KlineResult]
	TickersCh <-chan *WsResult[KlineTickers]
}
```

Subscriptions are performed by sending JSON payloads with `"op": "subscribe"` and formatted argument strings like `kline@BTCUSDT@Binance@1m`.

Sources:
- `provider/coinank/coinank_api/kline_ws.go:14-35` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/kline_ws.go:37-76` [provider/coinank/coinank_api/kline_ws.go]()

### Order Book Depth WebSocket (`DepthWs`)
Managed in `provider/coinank/coinank_api/depth_ws.go`, `DepthWs` connects to `MainDepthWsUrl` (`wss://ws.coinank.com/wsDepth/wsKline`) to stream granular order book depth data via `DepthV3Ch`.

```go
type DepthWs struct {
	conn      *websocket.Conn
	DepthV3Ch <-chan *WsResult[DepthV3]
}

type DepthV3 struct {
	Type string     `json:"type"`
	Ts   uint64     `json:"ts"`
	Asks [][]string `json:"asks"`
	Bids [][]string `json:"bids"`
}
```

Sources:
- `provider/coinank/coinank_api/depth_ws.go:11-29` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:31-70` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:103-108` [provider/coinank/coinank_api/depth_ws.go]()

```mermaid
graph TD
    sub1[""External Coinank WebSocket Feed""] -->|"wss://ws.coinank.com/ws"| sub2[""provider/coinank/coinank_api/kline_ws.go:KlineWs""]
    sub1 -->|"wss://ws.coinank.com/wsDepth/wsKline"| sub3[""provider/coinank/coinank_api/depth_ws.go:DepthWs""]
    
    sub2 -->|"handleResponse()"| sub4[""provider/coinank/coinank_api/kline_ws.go:KlineCh""]
    sub2 -->|"handleResponse()"| sub5[""provider/coinank/coinank_api/kline_ws.go:TickersCh""]
    
    sub3 -->|"depth_read()"| sub6[""provider/coinank/coinank_api/depth_ws.go:DepthV3Ch""]
```
Sources:
- `provider/coinank/coinank_api/kline_ws.go:14-35` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/kline_ws.go:105-152` [provider/coinank/coinank_api/kline_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:11-29` [provider/coinank/coinank_api/depth_ws.go]()
- `provider/coinank/coinank_api/depth_ws.go:72-101` [provider/coinank/coinank_api/depth_ws.go]()

---

## 4. Enums and Parameter Constants

The `provider/coinank/coinank_enum/` package defines type-safe constants used across REST queries and WebSocket subscriptions:

- **Intervals**: Timeframes ranging from `Second1` (`1s`) to `Year1` (`1y`), defined in `provider/coinank/coinank_enum/interval.go`.
- **Sides**: Historical search directions (`To` and `From`), defined in `provider/coinank/coinank_enum/side.go`.
- **Exchanges & Product Types**: Identifiers for centralized and decentralized venues (e.g., `Binance`, `OKX`, `Bybit`, `Hyperliquid`) and product types (`SWAP`, `SPOT`).

Sources:
- `provider/coinank/coinank_enum/interval.go:1-34` [provider/coinank/coinank_enum/interval.go]()
- `provider/coinank/coinank_enum/side.go:1-9` [provider/coinank/coinank_enum/side.go]()

---


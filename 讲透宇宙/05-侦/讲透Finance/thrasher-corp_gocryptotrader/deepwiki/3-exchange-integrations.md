<!-- source: DeepWiki mcp.deepwiki.com · repo thrasher-corp/gocryptotrader · page 3 Exchange Integrations · fetched 2026-11-12 -->

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config_example.json](config_example.json)
- [exchanges/binance/binance.go](exchanges/binance/binance.go)
- [exchanges/binance/binance_cfutures.go](exchanges/binance/binance_cfutures.go)
- [exchanges/binance/binance_test.go](exchanges/binance/binance_test.go)
- [exchanges/binance/binance_types.go](exchanges/binance/binance_types.go)
- [exchanges/binance/binance_ufutures.go](exchanges/binance/binance_ufutures.go)
- [exchanges/binance/binance_websocket.go](exchanges/binance/binance_websocket.go)
- [exchanges/binance/binance_wrapper.go](exchanges/binance/binance_wrapper.go)
- [exchanges/binance/cfutures_types.go](exchanges/binance/cfutures_types.go)
- [exchanges/binance/ufutures_types.go](exchanges/binance/ufutures_types.go)
- [exchanges/bitfinex/bitfinex_wrapper.go](exchanges/bitfinex/bitfinex_wrapper.go)
- [exchanges/bithumb/bithumb_wrapper.go](exchanges/bithumb/bithumb_wrapper.go)
- [exchanges/bitmex/bitmex_wrapper.go](exchanges/bitmex/bitmex_wrapper.go)
- [exchanges/bitstamp/bitstamp_wrapper.go](exchanges/bitstamp/bitstamp_wrapper.go)
- [exchanges/btcmarkets/btcmarkets_wrapper.go](exchanges/btcmarkets/btcmarkets_wrapper.go)
- [exchanges/coinbasepro/coinbasepro_wrapper.go](exchanges/coinbasepro/coinbasepro_wrapper.go)
- [exchanges/coinut/coinut_wrapper.go](exchanges/coinut/coinut_wrapper.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [exchanges/gemini/gemini_wrapper.go](exchanges/gemini/gemini_wrapper.go)
- [exchanges/hitbtc/hitbtc_wrapper.go](exchanges/hitbtc/hitbtc_wrapper.go)
- [exchanges/huobi/huobi_wrapper.go](exchanges/huobi/huobi_wrapper.go)
- [exchanges/kraken/kraken_wrapper.go](exchanges/kraken/kraken_wrapper.go)
- [exchanges/poloniex/poloniex_wrapper.go](exchanges/poloniex/poloniex_wrapper.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



The Exchange Integrations component forms the core infrastructure of GoCryptoTrader, providing a unified interface for interacting with multiple cryptocurrency exchanges. This document explains the architecture, implementation details, and how to work with the exchange integration system.

For information about specific exchange implementations like Binance or Kraken, see the respective exchange documentation pages such as [Binance Integration](#3.4) and [Huobi Integration](#3.5).

## Architecture Overview

The exchange integration system uses a modular architecture with a common interface that all exchange implementations must adhere to. This ensures consistent behavior while allowing for exchange-specific functionality.

```mermaid
graph TB
    subgraph "Core Components"
        IBotExchange["IBotExchange Interface"]
        Base["Base Struct"]
        Config["Exchange Config"]
    end

    subgraph "Exchange Implementation"
        ExMain["Exchange Main File\n(e.g., binance.go)"]
        ExWrapper["Exchange Wrapper\n(e.g., binance_wrapper.go)"]
        ExTypes["Exchange Types\n(e.g., binance_types.go)"]
        ExWS["Exchange WebSocket\n(e.g., binance_websocket.go)"]
    end

    subgraph "Protocol Implementations"
        REST["REST API Client"]
        WebSocket["WebSocket Client"]
    end

    IBotExchange --> Base
    Base --> ExWrapper
    Config --> ExWrapper
    ExWrapper --> ExMain
    ExMain --> ExTypes
    ExMain --> REST
    ExWS --> WebSocket
    ExWrapper --> ExWS
```

Sources: [exchanges/exchange.go](/exchanges/exchange.go), [exchanges/binance/binance_wrapper.go](/exchanges/binance/binance_wrapper.go)

## Base Exchange Interface

All exchanges implement a common interface (`IBotExchange`) defined in the exchange package. The `Base` struct provides default implementations that can be embedded by exchange-specific implementations.

Key components of the base interface include:

- Exchange metadata (name, enabled status)
- Feature support flags
- API endpoint management
- Asset type support (spot, margin, futures)
- Common trading operations

```mermaid
classDiagram
    class IBotExchange {
        +Setup(config) error
        +Start() error
        +SetDefaults()
        +GetName() string
        +IsEnabled() bool
        +GetAssetTypes() asset.Items
        +FetchTradablePairs() currency.Pairs
        +UpdateTicker() *ticker.Price
        +UpdateOrderbook() *orderbook.Base
        +FetchOrderbook() *orderbook.Base
        +GetOrderbookContext() orderbook.Provider
        +UpdateTrades() []trade.Data
        +SubmitOrder() *order.SubmitResponse
        +ModifyOrder() *order.ModifyResponse
        +CancelOrder() error
        +CancelAllOrders() *order.CancelAllResponse
        +GetOrderInfo() *order.Detail
        +GetActiveOrders() ([]order.Detail, error)
        +GetOrderHistory() ([]order.Detail, error)
        +GetHistoricCandles() (kline.Item, error)
        +GetHistoricCandlesExtended() (kline.Item, error)
        +GetFundingRates() ([]fundingrate.Rate, error)
        +GetLatestFundingRate() (fundingrate.Rate, error)
        +GetMarginLeverage() (float64, error)
        +GetMarginRates() (margin.Rate, error)
        +UpdateAccountInfo() (account.Holdings, error)
        +FetchDepositInfo() (deposit.Info, error)
        +WithdrawCryptocurrencyFunds() (*withdraw.Response, error)
        +WithdrawFiatFunds() (*withdraw.Response, error)
        +WithdrawFiatFundsToInternationalBank() (*withdraw.Response, error)
        +SetCredentials(key, secret, clientID, pinCode string)
    }
    
    class Base {
        +Name string
        +Enabled bool
        +Verbose bool
        +Websocket websocket.Manager
        +API API
        +Requester *request.Requester
        +Config *config.Exchange
        +Features Features
    }

    IBotExchange <|-- Base
```

Sources: [exchanges/exchange.go:60-386](/exchanges/exchange.go:60-386)

## Exchange Configuration

Exchange configurations are managed through the `config` package. The system loads exchange configurations from a JSON file and makes them available to the exchange implementations.

Each exchange has its own configuration section that includes:

- Basic settings (name, enabled status)
- API credentials and endpoints
- WebSocket settings
- Supported currency pairs
- Feature flags

Here's a simplified example of the exchange configuration structure:

```
{
  "name": "Binance",
  "enabled": true,
  "verbose": false,
  "httpTimeout": 15000000000,
  "websocketResponseCheckTimeout": 30000000,
  "websocketResponseMaxLimit": 7000000000,
  "websocketTrafficTimeout": 30000000000,
  "websocketOrderbookBufferLimit": 5,
  "baseCurrencies": "USD",
  "currencyPairs": {
    "requestFormat": {
      "uppercase": true
    },
    "configFormat": {
      "uppercase": true,
      "delimiter": "-"
    },
    "useGlobalFormat": true,
    "pairs": {
      "spot": {
        "enabled": "BTC-USDT,ETH-USDT",
        "available": "ETH-BTC,LTC-BTC,BNB-BTC,NEO-BTC,..."
      }
    }
  },
  "api": {
    "authenticatedSupport": false,
    "authenticatedWebsocketApiSupport": false,
    "endpoints": {
      "url": "https://api.binance.com",
      "websocketURL": "wss://stream.binance.com:9443/stream"
    },
    "credentials": {
      "key": "Key",
      "secret": "Secret"
    }
  },
  "features": {
    "supports": {
      "restAPI": true,
      "restCapabilities": {
        "tickerBatching": true,
        "autoPairUpdates": true
      },
      "websocketAPI": true,
      "websocketCapabilities": {}
    },
    "enabled": {
      "autoPairUpdates": true,
      "websocketAPI": false
    }
  }
}
```

Sources: [config/config.go:840-876](/config/config.go:840-876), [config_example.json:278-511](/config_example.json:278-511)

## Exchange Implementation Pattern

Each exchange follows a common implementation pattern with the following key files:

1. **Exchange Main File** (`[exchange].go`): Contains the primary exchange struct and API methods
2. **Exchange Wrapper** (`[exchange]_wrapper.go`): Implements the `IBotExchange` interface
3. **Exchange Types** (`[exchange]_types.go`): Defines exchange-specific data structures
4. **Exchange WebSocket** (`[exchange]_websocket.go`): Implements WebSocket functionality

Let's look at these components in detail:

### Exchange Wrapper

The exchange wrapper implements the `IBotExchange` interface, providing the bridge between the common interface and exchange-specific implementation. Key functions include:

- `SetDefaults()`: Initializes default settings for the exchange
- `Setup()`: Configures the exchange based on the user's configuration
- `FetchTradablePairs()`: Gets available currency pairs from the exchange
- `UpdateTradablePairs()`: Updates the exchange's available pairs
- `UpdateTicker()`: Updates ticker information for a currency pair
- `UpdateOrderbook()`: Updates the orderbook for a currency pair

Example from Binance implementation:

```go
// SetDefaults sets the basic defaults for Binance
func (b *Binance) SetDefaults() {
    b.Name = "Binance"
    b.Enabled = true
    b.Verbose = true
    b.API.CredentialsValidator.RequiresKey = true
    b.API.CredentialsValidator.RequiresSecret = true
    
    // Set asset formats for different markets
    for a, ps := range defaultAssetPairStores {
        if err := b.SetAssetPairStore(a, ps); err != nil {
            log.Errorf(log.ExchangeSys, "%s error storing `%s` default asset formats: %s", b.Name, a, err)
        }
    }
    
    // Set supported features
    b.Features = exchange.Features{
        Supports: exchange.FeaturesSupported{
            REST: true,
            Websocket: true,
            // ...other supported features
        },
        Enabled: exchange.FeaturesEnabled{
            AutoPairUpdates: true,
            // ...other enabled features
        },
    }
    
    // Configure requester and endpoints
    b.Requester, err = request.New(b.Name,
        common.NewHTTPClientWithTimeout(exchange.DefaultHTTPTimeout),
        request.WithLimiter(GetRateLimits()))
    // ...
}
```

Sources: [exchanges/binance/binance_wrapper.go:62-202](/exchanges/binance/binance_wrapper.go:62-202)

### Exchange Main File

The exchange main file contains the primary struct and API methods for interacting with the exchange. It typically handles:

- API endpoint definitions 
- REST API request construction
- Response parsing
- Authentication logic

Example from Binance implementation:

```go
// Binance is the overarching type across the Binance package
type Binance struct {
    exchange.Base
    obm *orderbookManager
}

// GetExchangeInfo returns exchange information
func (b *Binance) GetExchangeInfo(ctx context.Context) (ExchangeInfo, error) {
    var resp ExchangeInfo
    path := exchangeInfo
    return resp, b.SendHTTPRequest(ctx, http.MethodGet, path, &resp, exchangeExchangeInfo)
}

// GetOrderbook returns orderbook for requested symbol
func (b *Binance) GetOrderbook(ctx context.Context, symbol currency.Pair, limit int) (*OrderBook, error) {
    symbolValue, err := b.FormatSymbol(symbol, asset.Spot)
    if err != nil {
        return nil, err
    }

    params := url.Values{}
    params.Set("symbol", symbolValue)
    if limit > 0 && limit <= 5000 {
        params.Set("limit", strconv.Itoa(limit))
    }

    var orderbookData OrderBook
    path := orderBookDepth + params.Encode()
    return &orderbookData, b.SendHTTPRequest(ctx, http.MethodGet, path, &orderbookData, orderBookWeight)
}
```

Sources: [exchanges/binance/binance.go:26-54](/exchanges/binance/binance.go:26-54)

### Exchange Types

The exchange types file defines data structures specific to the exchange, including:

- Request and response structures
- Enumerations for order types, status codes, etc.
- Constants and helper functions

Example from Binance types:

```go
// withdrawals status codes description
const (
    EmailSent = iota
    Cancelled
    AwaitingApproval
    Rejected
    Processing
    Failure
    Completed
)

// FilterType defines the type of filter
type filterType string

// Exchange filter types
const (
    priceFilter              filterType = "PRICE_FILTER"
    lotSizeFilter            filterType = "LOT_SIZE"
    icebergPartsFilter       filterType = "ICEBERG_PARTS"
    marketLotSizeFilter      filterType = "MARKET_LOT_SIZE"
    // ... other filter types
)

// ExchangeInfo represents exchange information response
type ExchangeInfo struct {
    Timezone        string        `json:"timezone"`
    ServerTime      int64         `json:"serverTime"`
    RateLimits      []RateLimit   `json:"rateLimits"`
    Symbols         []Symbol      `json:"symbols"`
    ExchangeFilters []interface{} `json:"exchangeFilters"`
}

// Symbol contains market symbol information
type Symbol struct {
    Symbol                  string                   `json:"symbol"`
    Status                  string                   `json:"status"`
    BaseAsset               string                   `json:"baseAsset"`
    BaseAssetPrecision      int                      `json:"baseAssetPrecision"`
    QuoteAsset              string                   `json:"quoteAsset"`
    QuotePrecision          int                      `json:"quotePrecision"`
    OrderTypes              []string                 `json:"orderTypes"`
    IcebergAllowed          bool                     `json:"icebergAllowed"`
    OcoAllowed              bool                     `json:"ocoAllowed"`
    IsSpotTradingAllowed    bool                     `json:"isSpotTradingAllowed"`
    IsMarginTradingAllowed  bool                     `json:"isMarginTradingAllowed"`
    Filters                 []interface{}            `json:"filters"`
    Permissions             []string                 `json:"permissions"`
    DefaultSelfTradePreventionMode string            `json:"defaultSelfTradePreventionMode"`
    AllowedSelfTradePreventionModes []string         `json:"allowedSelfTradePreventionModes"`
}
```

Sources: [exchanges/binance/binance_types.go:13-35](/exchanges/binance/binance_types.go:13-35)

### Exchange WebSocket

The exchange WebSocket file handles real-time data streaming, including:

- Connection management
- Subscription handling
- Message parsing
- Reconnection logic

Example from Binance WebSocket implementation:

```go
const (
    binanceDefaultWebsocketURL = "wss://stream.binance.com:9443/stream"
    pingDelay                  = time.Minute * 9
    wsSubscribeMethod          = "SUBSCRIBE"
    wsUnsubscribeMethod        = "UNSUBSCRIBE"
    wsListSubscriptionsMethod  = "LIST_SUBSCRIPTIONS"
)

// WsConnect connects to the websocket API
func (b *Binance) WsConnect() error {
    if !b.Websocket.IsEnabled() || !b.IsEnabled() {
        return errors.New(exchange.WebsocketNotEnabled)
    }

    var dialer *gws.Dialer
    err := b.Websocket.Conn.Dial(&dialer, http.Header{})
    if err != nil {
        return err
    }

    b.Websocket.Conn.SetupPingHandler(websocket.PingHandler{
        MessageType: gws.PingMessage,
        Delay:       pingDelay,
    })

    b.Websocket.Wg.Add(1)
    go b.wsReadData()
    return nil
}

// Subscribe sends a websocket message to receive data from the channel
func (b *Binance) Subscribe(subs []subscription.Subscribe) error {
    channels := make([]string, 0, len(subs))
    for i := range subs {
        // ... format subscription channels
    }
    
    subscribe := wsCmd{
        Method: wsSubscribeMethod,
        Params: channels,
        ID:     b.Websocket.Conn.GenerateMessageID(false),
    }
    
    resp, err := b.Websocket.Conn.SendMessageReturnResponse(subscribe.ID, subscribe)
    if err != nil {
        return err
    }
    
    var sub wsSubscribeResp
    err = json.Unmarshal(resp, &sub)
    if err != nil {
        return err
    }
    
    if sub.Result == nil {
        return fmt.Errorf("unexpected response: %v", string(resp))
    }
    return nil
}
```

Sources: [exchanges/binance/binance_websocket.go:29-106](/exchanges/binance/binance_websocket.go:29-106)

## Exchange Management Flow

The following diagram illustrates the process flow for initializing and using exchanges in GoCryptoTrader:

```mermaid
sequenceDiagram
    participant App as Application
    participant EM as Exchange Manager
    participant EX as Exchange Implementation
    participant API as Exchange API

    App->>EM: Initialize exchanges
    loop For each enabled exchange
        EM->>EX: SetDefaults()
        EM->>EX: Setup(config)
        EX->>EX: Initialize components
        EM->>EX: Start()
        EX->>API: Connect WebSocket (if enabled)
        EX->>API: Fetch initial market data
    end
    
    App->>EM: Request market data
    EM->>EX: Process request
    EX->>API: Send API request
    API-->>EX: Return response
    EX-->>EM: Process response
    EM-->>App: Return data
    
    App->>EM: Submit order
    EM->>EX: Process order
    EX->>API: Send order request
    API-->>EX: Return order response
    EX-->>EM: Process order response
    EM-->>App: Return order confirmation
```

Sources: [main.go:136-154](/main.go:136-154)

## Working with Currency Pairs

GoCryptoTrader uses a standardized approach to handle currency pairs across different exchanges. Each exchange can have its own format for currency pairs (e.g., "BTC-USDT" vs "BTCUSDT"), and the system handles the conversion between these formats.

Key functions for working with currency pairs include:

- `FormatExchangeCurrency()`: Formats a currency pair for exchange-specific API requests
- `FormatSymbol()`: Formats a currency pair as a string for an exchange
- `GetPairFormat()`: Gets the exchange's currency pair format
- `GetAvailablePairs()`: Gets the exchange's available currency pairs
- `GetEnabledPairs()`: Gets the exchange's enabled currency pairs

Example of currency pair handling:

```go
// FormatExchangeCurrency formats a currency pair for exchange API requests
func (b *Base) FormatExchangeCurrency(p currency.Pair, a asset.Item) (currency.Pair, error) {
    if p.IsEmpty() {
        return p, currency.ErrCurrencyPairEmpty
    }
    
    pairFmt, err := b.GetPairFormat(a, false)
    if err != nil {
        return p, err
    }
    
    if b.Config.Currency.Convention == nil || *b.Config.Currency.Convention == "" {
        return p.Format(pairFmt.Delimiter, pairFmt.Uppercase), nil
    }
    
    // Additional convention handling logic
    return p, nil
}
```

Sources: [exchanges/exchange.go:2146-2189](/exchanges/exchange.go:2146-2189)

## Supported Exchanges

GoCryptoTrader supports a wide range of cryptocurrency exchanges. The following table shows the major supported exchanges and their supported features:

| Exchange | REST API | Streaming API | Authentication | Order Submission |
|----------|---------|--------------|----------------|-----------------|
| Alphapoint | Yes | Yes | Yes | Yes |
| Binance | Yes | Yes | Yes | Yes |
| Binance.US | Yes | Yes | Yes | Yes |
| Bitfinex | Yes | Yes | Yes | Yes |
| Bitflyer | Yes | No | Yes | Yes |
| Bithumb | Yes | Yes | Yes | Yes |
| BitMEX | Yes | Yes | Yes | Yes |
| Bitstamp | Yes | Yes | Yes | Yes |
| BTCMarkets | Yes | Yes | Yes | Yes |
| BTSE | Yes | Yes | Yes | Yes |
| Bybit | Yes | Yes | Yes | Yes |
| CoinbasePro | Yes | Yes | Yes | Yes |
| COINUT | Yes | Yes | Yes | Yes |
| Deribit | Yes | Yes | Yes | Yes |
| Exmo | Yes | No | Yes | Yes |
| GateIO | Yes | Yes | Yes | Yes |
| Gemini | Yes | Yes | Yes | Yes |
| HitBTC | Yes | Yes | Yes | Yes |
| Huobi.Pro | Yes | Yes | Yes | Yes |
| Kraken | Yes | Yes | Yes | Yes |
| Kucoin | Yes | Yes | Yes | Yes |
| Lbank | Yes | No | Yes | Yes |
| Okx | Yes | Yes | Yes | Yes |
| Poloniex | Yes | Yes | Yes | Yes |
| Yobit | Yes | No | Yes | Yes |

Sources: [README.md:17-47](/README.md:17-47)

## Asset Type Support

GoCryptoTrader supports various asset types, including:

- `asset.Spot`: Standard spot trading
- `asset.Margin`: Margin trading
- `asset.CoinMarginedFutures`: Futures contracts settled in cryptocurrencies
- `asset.USDTMarginedFutures`: Futures contracts settled in USDT
- `asset.MarginFunding`: Margin funding and lending

Each exchange implementation specifies which asset types it supports through the `GetAssetTypes()` method.

```mermaid
graph TD
    subgraph "Asset Types"
        Spot["asset.Spot"]
        Margin["asset.Margin"]
        CoinFutures["asset.CoinMarginedFutures"]
        USDTFutures["asset.USDTMarginedFutures"]
        MarginFunding["asset.MarginFunding"]
    end
    
    subgraph "Exchange Support"
        Binance --> Spot
        Binance --> Margin
        Binance --> CoinFutures
        Binance --> USDTFutures
        
        Bitfinex --> Spot
        Bitfinex --> Margin
        Bitfinex --> MarginFunding
        
        Kraken --> Spot
        Kraken --> Futures
    end
```

Sources: [exchanges/binance/binance_wrapper.go:38-60](/exchanges/binance/binance_wrapper.go:38-60), [exchanges/bitfinex/bitfinex_wrapper.go:44-53](/exchanges/bitfinex/bitfinex_wrapper.go:44-53)

## Adding a New Exchange

To add a new exchange to GoCryptoTrader, follow these steps:

1. **Create the Exchange Package**:
   - Create a new directory under `exchanges/` for your exchange
   - Create the main files: `[exchange].go`, `[exchange]_wrapper.go`, `[exchange]_types.go`
   - Add WebSocket support if applicable: `[exchange]_websocket.go`

2. **Implement the Exchange Interface**:
   - Implement the `IBotExchange` interface in the wrapper file
   - Start by embedding the `exchange.Base` struct
   - Implement required methods like `SetDefaults()` and `Setup()`

3. **Implement Exchange-Specific Logic**:
   - Add API endpoint definitions
   - Implement request/response handling
   - Add authentication logic
   - Implement WebSocket functionality if supported

4. **Update Configuration**:
   - Add the exchange to the default configuration
   - Define supported features and default settings

5. **Testing**:
   - Add tests for the exchange implementation
   - Test with real API credentials if available

Example skeleton for a new exchange:

```go
// newexchange/newexchange_wrapper.go
package newexchange

import (
    // Import required packages
    "github.com/thrasher-corp/gocryptotrader/exchange"
    // Other imports
)

// NewExchange represents the NewExchange exchange
type NewExchange struct {
    exchange.Base
    // Exchange-specific fields
}

// SetDefaults sets default values for the exchange
func (n *NewExchange) SetDefaults() {
    n.Name = "NewExchange"
    n.Enabled = true
    n.Verbose = true
    n.API.CredentialsValidator.RequiresKey = true
    n.API.CredentialsValidator.RequiresSecret = true
    
    // Configure asset types, features, etc.
}

// Setup sets user configuration
func (n *NewExchange) Setup(exch *config.Exchange) error {
    // Implement setup logic
}

// FetchTradablePairs gets available pairs
func (n *NewExchange) FetchTradablePairs(ctx context.Context, a asset.Item) (currency.Pairs, error) {
    // Implement fetching tradable pairs
}

// Other required interface methods
```

Sources: [exchanges/binance/binance_wrapper.go:62-202](/exchanges/binance/binance_wrapper.go:62-202), [exchanges/huobi/huobi_wrapper.go:37-173](/exchanges/huobi/huobi_wrapper.go:37-173)

## Conclusion

The Exchange Integrations component is a core part of GoCryptoTrader, providing a standardized way to interact with numerous cryptocurrency exchanges. By abstracting away exchange-specific details, it allows the rest of the application to work with a common API, simplifying development and maintenance.

The modular architecture, with a common interface and exchange-specific implementations, makes it easy to add support for new exchanges and extend functionality for existing ones.

Sources: [exchanges/exchange.go](/exchanges/exchange.go), [config/config.go](/config/config.go), [main.go](/main.go)

---


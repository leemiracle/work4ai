<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 7 Business Entities and Domain Model · fetched 2026-11-12 -->

# Business Entities and Domain Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedInfoStorageMessageAdapter.cs](Algo/ExtendedInfoStorageMessageAdapter.cs)
- [Algo/SecurityMappingMessageAdapter.cs](Algo/SecurityMappingMessageAdapter.cs)
- [Algo/SecurityNativeIdMessageAdapter.cs](Algo/SecurityNativeIdMessageAdapter.cs)
- [Algo/Storages/Csv/CsvEntityList.cs](Algo/Storages/Csv/CsvEntityList.cs)
- [Algo/Storages/Csv/CsvEntityRegistry.cs](Algo/Storages/Csv/CsvEntityRegistry.cs)
- [Algo/Storages/IExtendedInfoStorage.cs](Algo/Storages/IExtendedInfoStorage.cs)
- [Algo/Storages/INativeIdStorage.cs](Algo/Storages/INativeIdStorage.cs)
- [Algo/Storages/IPortfolioMessageAdapterProvider.cs](Algo/Storages/IPortfolioMessageAdapterProvider.cs)
- [Algo/Storages/ISecurityMappingStorage.cs](Algo/Storages/ISecurityMappingStorage.cs)
- [Algo/Storages/ISecurityMessageAdapterProvider.cs](Algo/Storages/ISecurityMessageAdapterProvider.cs)
- [Algo/Storages/IStorageEntityList.cs](Algo/Storages/IStorageEntityList.cs)
- [BusinessEntities/ExchangeBoard_Instances.cs](BusinessEntities/ExchangeBoard_Instances.cs)
- [BusinessEntities/Exchange_Instances.cs](BusinessEntities/Exchange_Instances.cs)
- [Media/logos/Alor_logo.svg](Media/logos/Alor_logo.svg)
- [Media/logos/Tinkoff_logo.svg](Media/logos/Tinkoff_logo.svg)
- [Media/logos/bybit_logo.svg](Media/logos/bybit_logo.svg)
- [Media/logos/ctrader_logo.svg](Media/logos/ctrader_logo.svg)
- [Media/logos/devexperts_logo.svg](Media/logos/devexperts_logo.svg)
- [Media/logos/gaincapital_logo.svg](Media/logos/gaincapital_logo.svg)
- [Media/logos/rithmic_logo.svg](Media/logos/rithmic_logo.svg)
- [Media/logos/tradier_logo.svg](Media/logos/tradier_logo.svg)
- [Media/logos/trading_technologies_logo.svg](Media/logos/trading_technologies_logo.svg)
- [Messages/BoardCodes.cs](Messages/BoardCodes.cs)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh.md](README.zh.md)

</details>



The StockSharp domain model consists of business entities that represent trading concepts including exchanges, securities, orders, trades, portfolios, and market data. These entities are persisted in CSV files via [Algo/Storages/Csv/CsvEntityRegistry.cs]() and converted to/from messages for communication with exchanges.

The domain model provides type-safe abstractions over the underlying message system, making it easier to work with trading data in application code. This page documents the core entities, their storage, and identifier management systems.

## Overview

The domain model sits between the message layer and application code. Key components include:

**Entity Registry**: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]() provides `CsvEntityRegistry` which manages CSV-based storage for `Exchange`, `ExchangeBoard`, `Security`, `Portfolio`, `Position`, and subscription entities.

**Identifier Management**: Multiple systems handle security identification:
- `SecurityNativeIdMessageAdapter` [Algo/SecurityNativeIdMessageAdapter.cs:6-612]() - Maps native exchange IDs to StockSharp IDs
- `SecurityMappingMessageAdapter` [Algo/SecurityMappingMessageAdapter.cs:11-132]() - Maps adapter-specific IDs
- `INativeIdStorage` [Algo/Storages/INativeIdStorage.cs:6-497]() - Stores native ID mappings
- `IExtendedInfoStorage` [Algo/Storages/IExtendedInfoStorage.cs:6-401]() - Stores custom metadata
</old_str>

<old_str>
## Orders and Executions

### Order Entity
</old_str>

<new_str>
**Domain Model Architecture**

```mermaid
flowchart TB
    subgraph "CSV Storage"
        ExchangeCSV["exchange.csv"]
        BoardCSV["exchangeboard.csv"]
        SecurityCSV["security.csv"]
        PortfolioCSV["portfolio.csv"]
        PositionCSV["position.csv"]
        SubscriptionCSV["subscription.csv"]
    end
    
    subgraph "CsvEntityRegistry"
        ExchangeList["ExchangeCsvList"]
        BoardList["ExchangeBoardCsvList"]
        SecurityList["SecurityCsvList"]
        PortfolioList["PortfolioCsvList"]
        PositionList["PositionCsvList"]
        SubscriptionList["SubscriptionCsvList"]
    end
    
    subgraph "Business Entities"
        Exchange["Exchange"]
        ExchangeBoard["ExchangeBoard"]
        Security["Security"]
        Portfolio["Portfolio"]
        Position["Position"]
    end
    
    subgraph "Messages"
        SecurityMessage["SecurityMessage"]
        PositionChangeMessage["PositionChangeMessage"]
        ExecutionMessage["ExecutionMessage"]
    end
    
    ExchangeCSV --> ExchangeList
    BoardCSV --> BoardList
    SecurityCSV --> SecurityList
    PortfolioCSV --> PortfolioList
    PositionCSV --> PositionList
    
    ExchangeList --> Exchange
    BoardList --> ExchangeBoard
    SecurityList --> Security
    PortfolioList --> Portfolio
    PositionList --> Position
    
    SecurityMessage --> Security
    PositionChangeMessage --> Position
    PositionChangeMessage --> Portfolio
    ExecutionMessage --> Position
```

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]()

## Exchanges and Boards

### Exchange Entity

The `Exchange` class represents trading venues such as NYSE, NASDAQ, MOEX, etc. Static instances are defined in [BusinessEntities/Exchange_Instances.cs:4-1020]().

**Key Exchanges**

| Exchange | Code | Country | Description |
|----------|------|---------|-------------|
| `Exchange.Moex` | MOEX | RU | Moscow Exchange |
| `Exchange.Spb` | SPB | RU | Saint Petersburg Exchange |
| `Exchange.Nyse` | NYSE | US | New York Stock Exchange |
| `Exchange.Nasdaq` | NASDAQ | US | NASDAQ |
| `Exchange.Cme` | CME | US | Chicago Mercantile Exchange |
| `Exchange.Binance` | BNB | - | Binance crypto exchange |
| `Exchange.Test` | TEST | - | Testing exchange |

**Exchange Properties**

```mermaid
classDiagram
    class Exchange {
        +Name: string
        +FullNameLoc: string
        +CountryCode: CountryCodes?
    }
```

Sources: [BusinessEntities/Exchange_Instances.cs:4-1020](), [Algo/Storages/Csv/CsvEntityRegistry.cs:8-46]()

### ExchangeBoard Entity

The `ExchangeBoard` class represents specific trading boards within an exchange, with working time schedules and timezone information. Instances are defined in [BusinessEntities/ExchangeBoard_Instances.cs:4-2144]().

**ExchangeBoard Structure**

```mermaid
classDiagram
    class ExchangeBoard {
        +Code: string
        +Exchange: Exchange
        +WorkingTime: WorkingTime
        +TimeZone: TimeZoneInfo
        +ExpiryTime: TimeSpan
    }
    
    class WorkingTime {
        +IsEnabled: bool
        +Periods: WorkingTimePeriod[]
        +SpecialWorkingDays: DateTime[]
        +SpecialHolidays: DateTime[]
    }
    
    ExchangeBoard --> Exchange
    ExchangeBoard --> WorkingTime
```

**Russian Exchange Boards**

The MOEX exchange has many specialized boards defined in [Messages/BoardCodes.cs:6-1063]():

| Board Code | Description | Usage |
|------------|-------------|-------|
| `BoardCodes.Forts` | FORTS | Futures and Options |
| `BoardCodes.Micex` | MICEX | Main stock market |
| `BoardCodes.MicexTqbr` | TQBR | T+ Equities and Bonds |
| `BoardCodes.MicexEqbr` | EQBR | Main Equities |
| `BoardCodes.MicexTqbs` | TQBS | T+ Foreign Stocks |

**Working Time Configuration**

The `WorkingTime` class defines trading hours and special days. Example from FORTS board [BusinessEntities/ExchangeBoard_Instances.cs:367-393]():

```
WorkingTime:
  IsEnabled: true
  Periods:
    - Till: DateTime.MaxValue
      Times:
        - 10:00:00 - 14:00:00
        - 14:03:00 - 18:45:00
        - 19:00:00 - 23:50:00
  SpecialWorkingDays: [2001-03-11, 2001-04-28, ...]
  SpecialHolidays: [2001-01-01, 2001-01-02, ...]
  ExpiryTime: 18:45:00
  TimeZone: Moscow Standard Time
```

Russian special working days and holidays are maintained in arrays [BusinessEntities/ExchangeBoard_Instances.cs:5-302]() with historical data from 2001 onwards.

**CSV Storage Format**

Exchanges and boards are stored in CSV files managed by `CsvEntityRegistry`:

`exchange.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:35-45]():
- Name
- CountryCode
- (Empty legacy field)
- (Empty legacy field)
- FullNameLoc

`exchangeboard.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:69-87]():
- Code
- Exchange Name
- ExpiryTime
- TimeZone ID
- Working Periods (encoded)
- Special Days (encoded)
- (Empty field)
- IsEnabled

Sources: [BusinessEntities/ExchangeBoard_Instances.cs:4-2144](), [BusinessEntities/Exchange_Instances.cs:4-1020](), [Messages/BoardCodes.cs:6-1063](), [Algo/Storages/Csv/CsvEntityRegistry.cs:8-88]()

## Securities and Identifiers

### Security Entity

The `Security` class represents tradable financial instruments. Securities are stored in `security.csv` [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]().

**Security Properties**

```mermaid
classDiagram
    class Security {
        +Id: string
        +Code: string
        +Name: string
        +Class: string
        +ShortName: string
        +Board: ExchangeBoard
        +UnderlyingSecurityId: string
        +PriceStep: decimal?
        +VolumeStep: decimal?
        +MinVolume: decimal?
        +MaxVolume: decimal?
        +Multiplier: decimal?
        +Decimals: int?
        +Type: SecurityTypes?
        +ExpiryDate: DateTimeOffset?
        +SettlementDate: DateTimeOffset?
        +Strike: decimal?
        +OptionType: OptionTypes?
        +Currency: CurrencyTypes?
        +ExternalId: SecurityExternalId
        +UnderlyingSecurityType: SecurityTypes?
        +UnderlyingSecurityMinVolume: decimal?
        +BinaryOptionType: string
        +CfiCode: string
        +IssueDate: DateTimeOffset?
        +IssueSize: decimal?
        +Shortable: bool?
        +BasketCode: string
        +BasketExpression: string
        +PrimaryId: string
        +OptionStyle: OptionStyles?
        +SettlementType: SettlementTypes?
    }
```

**CSV Storage**

The `SecurityCsvList` [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]() stores securities with 38+ columns including security code, board, name, type, price/volume steps, external IDs (ISIN, CUSIP, Bloomberg, etc.), and derivatives properties.

The storage maintains an in-memory cache [Algo/Storages/Csv/CsvEntityRegistry.cs:203-353]() and implements change detection to avoid unnecessary writes [Algo/Storages/Csv/CsvEntityRegistry.cs:222-331]().

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]()

### SecurityId Structure

`SecurityId` is the primary identifier for securities, containing:
- `SecurityCode`: Instrument code (e.g., "AAPL")
- `BoardCode`: Exchange board code (e.g., "NASDAQ")
- `Native`: Native exchange identifier (optional, object type)

### Identifier Management Systems

StockSharp uses multiple adapter layers to manage security identifiers across different exchange formats.

**Native ID Mapping**

`SecurityNativeIdMessageAdapter` [Algo/SecurityNativeIdMessageAdapter.cs:6-612]() maps between StockSharp `SecurityId` (SecurityCode + BoardCode) and exchange-specific native IDs.

```mermaid
flowchart LR
    subgraph "Incoming from Exchange"
        NativeMsg["SecurityMessage<br/>Native ID: 12345"]
    end
    
    subgraph "SecurityNativeIdMessageAdapter"
        Storage["INativeIdStorage"]
        Mapping["Native ID → SecurityId<br/>12345 → AAPL@NASDAQ"]
    end
    
    subgraph "Outgoing to App"
        StockSharpMsg["SecurityMessage<br/>SecurityId: AAPL@NASDAQ"]
    end
    
    NativeMsg --> Mapping
    Mapping --> Storage
    Storage --> StockSharpMsg
```

The adapter maintains bidirectional mappings [Algo/SecurityNativeIdMessageAdapter.cs:8-12]():
- `_securityIds`: Native ID → SecurityId
- `_suspendedInMessages`: Messages waiting for ID resolution
- `_suspendedOutMessages`: Messages suspended due to missing mappings

**Storage Interface**

`INativeIdStorage` [Algo/Storages/INativeIdStorage.cs:6-75]() defines the interface for persisting native ID mappings:

```mermaid
classDiagram
    class INativeIdStorage {
        <<interface>>
        +Init() IDictionary
        +Get(storageName) (SecurityId, object)[]
        +TryAdd(storageName, securityId, nativeId, isPersistable) bool
        +TryGetByNativeId(storageName, nativeId) SecurityId?
        +TryGetBySecurityId(storageName, securityId) object
        +Clear(storageName)
        +RemoveBySecurityId(storageName, securityId, isPersistable) bool
        +RemoveByNativeId(storageName, nativeId, isPersistable) bool
        +Added event
    }
    
    class CsvNativeIdStorage {
        -_inMemory: InMemoryNativeIdStorage
        -_buffer: SynchronizedDictionary
        -_path: string
        +DelayAction: DelayAction
    }
    
    class InMemoryNativeIdStorage {
        -_nativeIds: Dictionary
    }
    
    INativeIdStorage <|.. CsvNativeIdStorage
    INativeIdStorage <|.. InMemoryNativeIdStorage
    CsvNativeIdStorage --> InMemoryNativeIdStorage
```

`CsvNativeIdStorage` [Algo/Storages/INativeIdStorage.cs:80-373]() persists mappings to CSV files with schema:
- SecurityCode
- BoardCode  
- Native ID type(s)
- Native ID value(s) (supports tuples for composite IDs)

**Security Mapping**

`SecurityMappingMessageAdapter` [Algo/SecurityMappingMessageAdapter.cs:11-132]() provides adapter-level ID mapping, allowing different adapters to use different ID formats for the same security.

```mermaid
flowchart TB
    subgraph "Application"
        StockSharpId["SecurityId<br/>AAPL@NASDAQ"]
    end
    
    subgraph "SecurityMappingMessageAdapter"
        MappingStorage["ISecurityMappingStorage"]
    end
    
    subgraph "Adapter A"
        AdapterIdA["SecurityId<br/>AAPL.NAS"]
    end
    
    subgraph "Adapter B"
        AdapterIdB["SecurityId<br/>AAPL@XNAS"]
    end
    
    StockSharpId --> MappingStorage
    MappingStorage --> AdapterIdA
    MappingStorage --> AdapterIdB
```

`ISecurityMappingStorage` [Algo/Storages/ISecurityMappingStorage.cs:6-341]() stores `SecurityIdMapping` pairs:
- `StockSharpId`: Platform identifier
- `AdapterId`: Adapter-specific identifier

**Extended Info Storage**

`IExtendedInfoStorage` [Algo/Storages/IExtendedInfoStorage.cs:6-401]() provides custom metadata storage for securities with user-defined fields.

```mermaid
classDiagram
    class IExtendedInfoStorage {
        <<interface>>
        +Storages: IExtendedInfoStorageItem[]
        +Init() IDictionary
        +Get(storageName) IExtendedInfoStorageItem
        +Create(storageName, fields) IExtendedInfoStorageItem
        +Delete(storage)
        +Created event
        +Deleted event
    }
    
    class IExtendedInfoStorageItem {
        <<interface>>
        +Fields: Tuple~string,Type~[]
        +Securities: SecurityId[]
        +StorageName: string
        +Init()
        +Add(securityId, extensionInfo)
        +Load() Tuple~SecurityId,IDictionary~[]
        +Load(securityId) IDictionary
        +Delete(securityId)
    }
    
    class CsvExtendedInfoStorage {
        -_items: CachedSynchronizedDictionary
        -_path: string
        +DelayAction: DelayAction
    }
    
    IExtendedInfoStorage <|.. CsvExtendedInfoStorage
    CsvExtendedInfoStorage --> IExtendedInfoStorageItem
```

Sources: [Algo/SecurityNativeIdMessageAdapter.cs:6-612](), [Algo/Storages/INativeIdStorage.cs:6-497](), [Algo/SecurityMappingMessageAdapter.cs:11-132](), [Algo/Storages/ISecurityMappingStorage.cs:6-341](), [Algo/Storages/IExtendedInfoStorage.cs:6-401]()

```mermaid
flowchart TB
    subgraph "Business Entities Layer"
        Security["Security<br>(Financial Instrument)"]
        Order["Order<br>(Trading Instruction)"]
        Trade["Trade<br>(Market Transaction)"]
        Position["Position<br>(Security Holdings)"]
        Portfolio["Portfolio<br>(Trading Account)"]
        MarketDepth["MarketDepth<br>(Order Book)"]
        MyTrade["MyTrade<br>(Own Trade)"]
        News["News<br>(Market News)"]
    end
    
    subgraph "Messaging Layer"
        SecurityMsg["SecurityMessage"]
        ExecutionMsg["ExecutionMessage"]
        Level1Msg["Level1ChangeMessage"]
        PositionMsg["PositionChangeMessage"]
        OrderMsg["OrderMessage"]
        QuoteMsg["QuoteChangeMessage"]
        NewsMsg["NewsMessage"]
    end
    
    SecurityMsg --> Security
    ExecutionMsg --> Order
    ExecutionMsg --> Trade
    ExecutionMsg --> MyTrade
    PositionMsg --> Position
    PositionMsg --> Portfolio
    QuoteMsg --> MarketDepth
    Level1Msg --> Security
    NewsMsg --> News
```

Sources: [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/Portfolio.cs](BusinessEntities/Portfolio.cs), [BusinessEntities/Position.cs](BusinessEntities/Position.cs), [BusinessEntities/MarketDepth.cs](BusinessEntities/MarketDepth.cs), [Messages/ExecutionMessage.cs](Messages/ExecutionMessage.cs)

Sources: [BusinessEntities/Order.cs](), [Messages/OrderRegisterMessage.cs]()

### Trade Entity

The `Trade` class represents market transactions. Trades are communicated via `ExecutionMessage` with `ExecutionType.Tick`.

```mermaid
classDiagram
    class Trade {
        +Id: long?
        +StringId: string
        +Security: Security
        +ServerTime: DateTimeOffset
        +Price: decimal
        +Volume: decimal
        +OriginSide: Sides?
        +OpenInterest: decimal?
        +IsUpTick: bool?
    }
```

Sources: [BusinessEntities/Trade.cs](), [Messages/ExecutionMessage.cs]()

### MyTrade Entity

`MyTrade` represents trades executed against user orders, linking `Order` and `Trade` with commission information.

```mermaid
classDiagram
    class MyTrade {
        +Order: Order
        +Trade: Trade
        +Commission: decimal?
        +CommissionCurrency: string
    }
    
    MyTrade --> Order
    MyTrade --> Trade
```

Sources: [BusinessEntities/MyTrade.cs]()

### Execution Messages

`ExecutionMessage` serves multiple purposes based on `ExecutionType`:

| ExecutionType | Purpose | Data |
|---------------|---------|------|
| `Transaction` | Order state updates | Order ID, state, price, volume, balance |
| `Tick` | Market trades | Trade ID, price, volume, side |
| `OrderLog` | Order log entries | Order ID, action, price, volume |

**Order Lifecycle via ExecutionMessage**

```mermaid
stateDiagram-v2
    [*] --> Pending : OrderRegisterMessage
    Pending --> Active : ExecutionMessage(OrderState.Active)
    Active --> PartFilled : ExecutionMessage(OrderState.Active, Balance reduced)
    PartFilled --> Done : ExecutionMessage(OrderState.Done)
    Active --> Done : ExecutionMessage(OrderState.Done)
    Active --> Failed : ExecutionMessage(OrderState.Failed)
    Done --> [*]
    Failed --> [*]
```

Sources: [Messages/ExecutionMessage.cs](), [BusinessEntities/Order.cs]()

### Portfolio and Position Entities

The `Order` class represents trading instructions to buy or sell securities in the market.

```mermaid
classDiagram
    class Order {
        +Id: long?
        +StringId: string
        +TransactionId: long
        +Time: DateTimeOffset
        +ServerTime: DateTimeOffset
        +Security: Security
        +Portfolio: Portfolio
        +Price: decimal
        +Volume: decimal
        +Balance: decimal
        +Side: Sides
        +State: OrderStates
        +Type: OrderTypes?
        +TimeInForce: TimeInForce?
        +ExpiryDate: DateTimeOffset?
        +Comment: string
        +Condition: OrderCondition
    }
```

An `Order` holds all information about a trade instruction, including what security to trade, at what price, in what quantity, and on which side of the market (buy or sell). It also tracks the execution state and remaining balance of the order.

The `Portfolio` class represents trading accounts and extends `Position`. Both are stored in CSV files.

Sources: [BusinessEntities/Portfolio.cs]()

### Position Storage

The `Portfolio` class represents a trading account that can hold positions in multiple securities.

```mermaid
classDiagram
    class Portfolio {
        +Name: string
        +Board: ExchangeBoard
        +BeginValue: decimal?
        +CurrentValue: decimal?
        +BlockedValue: decimal?
        +State: PortfolioStates?
    }
    Portfolio --|> Position
```

A `Portfolio` extends the `Position` class and adds additional properties specific to trading accounts. It represents the overall trading account, with properties for account value, margin, and other account-level information.

The `PositionCsvList` [Algo/Storages/Csv/CsvEntityRegistry.cs:545-674]() stores positions with composite key `(Portfolio, Security, StrategyId, Side?)`.

`portfolio.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:518-542]():
- Name, Board, Leverage, BeginValue, CurrentValue, BlockedValue, VariationMargin, Commission, Currency, State, Description, ServerTime, LocalTime, ClientCode, ExpirationDate, CommissionMaker, CommissionTaker

`position.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:629-667]():
- Portfolio Name, Security ID, DepoName, LimitType, BeginValue, CurrentValue, BlockedValue, VariationMargin, Commission, Description, ServerTime, LocalTime, ClientCode, Currency, ExpirationDate, Leverage, CommissionMaker, CommissionTaker, AveragePrice, RealizedPnL, UnrealizedPnL, CurrentPrice, SettlementPrice, BuyOrdersCount, SellOrdersCount, BuyOrdersMargin, SellOrdersMargin, OrdersMargin, OrdersCount, TradesCount, StrategyId, Side, LiquidationPrice

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:466-674](), [BusinessEntities/Position.cs](), [Messages/PositionChangeMessage.cs]()

## Market Data Types

### MarketDepth (Order Book)

The `Position` class represents the holdings of a specific security within a portfolio.

```mermaid
classDiagram
    class Position {
        +Security: Security
        +BeginValue: decimal?
        +CurrentValue: decimal?
        +BlockedValue: decimal?
        +CurrentPrice: decimal?
        +AveragePrice: decimal?
        +UnrealizedPnL: decimal?
        +RealizedPnL: decimal?
        +Commission: decimal?
    }
```

A `Position` tracks the quantity of a security held in a portfolio, along with the average purchase price, current market value, and profit/loss calculations.

Sources: [BusinessEntities/MarketDepth.cs]()

### Level1ChangeMessage

`Level1ChangeMessage` provides real-time market data updates for securities:

| Level1 Field | Description |
|--------------|-------------|
| `LastTradePrice` | Last trade price |
| `BestBidPrice` | Best bid price |
| `BestAskPrice` | Best ask price |
| `BestBidVolume` | Best bid volume |
| `BestAskVolume` | Best ask volume |
| `OpenPrice` | Opening price |
| `HighPrice` | Highest price |
| `LowPrice` | Lowest price |
| `ClosePrice` | Closing price |
| `Volume` | Total volume |
| `OpenInterest` | Open interest (futures/options) |
| `ImpliedVolatility` | Implied volatility (options) |
| `HistoricalVolatility` | Historical volatility |
| `TheorPrice` | Theoretical price (options) |
| `Delta` | Delta (options) |
| `Gamma` | Gamma (options) |
| `Vega` | Vega (options) |
| `Theta` | Theta (options) |
| `Rho` | Rho (options) |

Sources: [Messages/Level1ChangeMessage.cs]()

### QuoteChangeMessage

`QuoteChangeMessage` updates the order book (market depth):

```mermaid
classDiagram
    class QuoteChangeMessage {
        +SecurityId: SecurityId
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +ServerTime: DateTimeOffset
        +IsSorted: bool
        +State: QuoteChangeStates?
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
        +Condition: QuoteConditions
    }
    
    QuoteChangeMessage --> QuoteChange
```

Sources: [Messages/QuoteChangeMessage.cs]()

### PositionChangeMessage

`PositionChangeMessage` communicates position updates:

| Change Type | Description |
|-------------|-------------|
| `BeginValue` | Initial position quantity |
| `CurrentValue` | Current position quantity |
| `BlockedValue` | Blocked/reserved quantity |
| `CurrentPrice` | Current market price |
| `AveragePrice` | Average entry price |
| `UnrealizedPnL` | Unrealized profit/loss |
| `RealizedPnL` | Realized profit/loss |
| `VariationMargin` | Variation margin (futures) |
| `Commission` | Total commission |
| `CommissionMaker` | Maker commission |
| `CommissionTaker` | Taker commission |
| `Leverage` | Position leverage |

Sources: [Messages/PositionChangeMessage.cs]()

### Subscription Storage

Market data subscriptions are persisted in `subscription.csv` [Algo/Storages/Csv/CsvEntityRegistry.cs:676-787]() via `SubscriptionCsvList`.

The storage saves `MarketDataMessage` objects with properties:
- SecurityId (code + board)
- DataType2 (type + argument)
- IsCalcVolumeProfile, AllowBuildFromSmallerTimeFrame, IsRegularTradingHours
- MaxDepth, NewsId
- From, To, Count (historical request parameters)
- BuildMode, BuildField, BuildFrom
- IsFinishedOnly, DoNotBuildOrderBookIncrement
- Fields (Level1 fields filter)
- FillGaps

This enables restoring subscriptions after restart.

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:676-787]()

## CSV Entity Registry

The `CsvEntityRegistry` [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]() is the central component for entity persistence.

**Initialization Flow**

```mermaid
flowchart TB
    Start["Application Start"]
    Registry["CsvEntityRegistry(path)"]
    Init["Init()"]
    
    subgraph "Load CSV Files"
        LoadExchanges["Load exchange.csv"]
        LoadBoards["Load exchangeboard.csv"]
        LoadSecurities["Load security.csv"]
        LoadPortfolios["Load portfolio.csv"]
        LoadPositions["Load position.csv"]
        LoadSubscriptions["Load subscription.csv"]
    end
    
    Ready["Registry Ready"]
    
    Start --> Registry
    Registry --> Init
    Init --> LoadExchanges
    LoadExchanges --> LoadBoards
    LoadBoards --> LoadSecurities
    LoadSecurities --> LoadPortfolios
    LoadPortfolios --> LoadPositions
    LoadPositions --> LoadSubscriptions
    LoadSubscriptions --> Ready
```

**DelayAction Mechanism**

Entity lists use `DelayAction` [Algo/Storages/Csv/CsvEntityList.cs:123-153]() for delayed batch writes:
- Changes are queued in memory
- Writes are batched to reduce file I/O
- `DelayAction.DefaultGroup` provides configurable delay
- On shutdown, `WaitFlush()` ensures all data is written

**Caching Strategy**

`SecurityCsvList` maintains two caches [Algo/Storages/Csv/CsvEntityRegistry.cs:203-353]():
1. `_items` dictionary for fast lookup by SecurityId
2. `_cache` dictionary for change detection (avoids unnecessary writes)

The `IsChanged` method [Algo/Storages/Csv/CsvEntityRegistry.cs:222-331]() compares 30+ fields between cached and new values to determine if a write is needed.

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936](), [Algo/Storages/Csv/CsvEntityList.cs:1-485]()

The `MarketDepth` class represents the order book for a security, showing buy and sell orders at different price levels.

```mermaid
classDiagram
    class MarketDepth {
        +Security: Security
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +ServerTime: DateTimeOffset
        +BestBid: QuoteChange?
        +BestAsk: QuoteChange?
        +GetQuote(side, depth): QuoteChange?
        +GetPair(depth): MarketDepthPair
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
    }
    
    MarketDepth --> QuoteChange
```

A `MarketDepth` holds the current state of the order book for a security, with arrays of bid and ask quotes at different price levels. It provides methods to access and manipulate this order book data.

Sources: [BusinessEntities/MarketDepth.cs:15-623](BusinessEntities/MarketDepth.cs:15-623)

### MyTrade

The `MyTrade` class represents trades that have been executed against the user's orders.

```mermaid
classDiagram
    class MyTrade {
        +Order: Order
        +Trade: Trade
        +Commission: decimal?
        +CommissionCurrency: string
        +OpenOrderTime: DateTimeOffset
        +ClosingOrderTime: DateTimeOffset?
    }
    
    MyTrade --> Order
    MyTrade --> Trade
```

A `MyTrade` connects a user's order with the resulting trade, adding information specific to the user's execution like commission and order times.

Sources: [BusinessEntities/MyTrade.cs:12-127](BusinessEntities/MyTrade.cs:12-127)

## Entity Relationships

The business entities in StockSharp form a network of relationships that model real-world trading concepts:

```mermaid
flowchart TB
    Security["Security<br>(Financial Instrument)"]
    Order["Order<br>(Trading Instruction)"]
    Trade["Trade<br>(Market Transaction)"]
    MyTrade["MyTrade<br>(Own Trade)"]
    Position["Position<br>(Security Holdings)"]
    Portfolio["Portfolio<br>(Trading Account)"]
    MarketDepth["MarketDepth<br>(Order Book)"]
    
    Security --> |"used in"| Order
    Security --> |"referenced by"| Position
    Security --> |"has"| MarketDepth
    
    Order --> |"results in"| MyTrade
    Trade --> |"referenced by"| MyTrade
    
    Portfolio --> |"places"| Order
    Portfolio --> |"contains"| Position
    
    Position --> |"tracks"| Security
```

Sources: [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/MyTrade.cs](BusinessEntities/MyTrade.cs), [BusinessEntities/Portfolio.cs](BusinessEntities/Portfolio.cs), [BusinessEntities/Position.cs](BusinessEntities/Position.cs), [BusinessEntities/MarketDepth.cs](BusinessEntities/MarketDepth.cs)

## Entity Lifecycle Flows

### Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Creating Order" : Create order object
    "Creating Order" --> "Registering" : Register with connector
    "Registering" --> "Pending" : Sent to exchange
    "Pending" --> "Active" : Accepted by exchange
    "Active" --> "PartFilled" : Partial execution
    "PartFilled" --> "Active" : Waiting for more execution
    "Active" --> "Filled" : Complete execution
    "PartFilled" --> "Filled" : Complete execution
    "Active" --> "Canceled" : Manual cancellation
    "PartFilled" --> "Canceled" : Manual cancellation
    "Pending" --> "Failed" : Rejected
    "Failed" --> [*]
    "Filled" --> [*]
    "Canceled" --> [*]
```

Sources: [BusinessEntities/Order.cs:224-248](BusinessEntities/Order.cs:224-248), [Messages/ExecutionMessage.cs:277-285](Messages/ExecutionMessage.cs:277-285)

### Trade Processing Flow

```mermaid
flowchart TB
    subgraph "Market Data"
        ExecutionMsg["ExecutionMessage<br>(Tick Trade)"]
    end
    
    subgraph "Order Processing"
        OrderMsg["OrderMessage<br>(Order Instruction)"]
        OrderState["Order State Update<br>(ExecutionMessage)"]
        MyTradeMsg["Execution<br>(ExecutionMessage)"]
    end
    
    subgraph "Business Entities"
        TradeEntity["Trade Object"]
        OrderEntity["Order Object"]
        MyTradeEntity["MyTrade Object"]
        PositionEntity["Position Update"]
    end
    
    ExecutionMsg --> TradeEntity
    OrderMsg --> OrderEntity
    OrderState --> OrderEntity
    MyTradeMsg --> MyTradeEntity
    MyTradeEntity --> PositionEntity
    OrderEntity --> MyTradeEntity
    TradeEntity --> MyTradeEntity
```

Sources: [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/MyTrade.cs](BusinessEntities/MyTrade.cs), [Messages/ExecutionMessage.cs](Messages/ExecutionMessage.cs)

## Message-Entity Conversion

The business entity model in StockSharp is built on top of a message system. Messages are converted to business entities for application code, and entities are converted back to messages for transmission. This table shows the primary mappings:

| Message Type | Business Entity | Description |
|--------------|-----------------|-------------|
| `SecurityMessage` | `Security` | Instrument definition |
| `ExecutionMessage` (Transaction) | `Order` | Order state and execution |
| `ExecutionMessage` (Tick) | `Trade` | Market trade |
| `ExecutionMessage` (OrderLog) | - | Order log entry |
| `QuoteChangeMessage` | `MarketDepth` | Order book |
| `Level1ChangeMessage` | - | Level 1 market data |
| `PositionChangeMessage` | `Position`, `Portfolio` | Position updates |
| `NewsMessage` | `News` | Market news |

Sources: [Messages/ExecutionMessage.cs:39-45](Messages/ExecutionMessage.cs:39-45), [Messages/SecurityMessage.cs](Messages/SecurityMessage.cs), [Messages/PositionChangeMessage.cs](Messages/PositionChangeMessage.cs), [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs)

## Data Import and Export

StockSharp provides robust mechanisms for importing and exporting business entity data in various formats.

### Export Formats

```mermaid
flowchart TB
    Entities["Business Entities<br>(Securities, Trades, Orders, etc.)"]
    
    Entities --> XML["XML Export<br>(XmlExporter)"]
    Entities --> Excel["Excel Export<br>(ExcelExporter)"]
    Entities --> JSON["JSON Export<br>(JsonExporter)"]
    Entities --> Database["Database Export<br>(DatabaseExporter)"]
    
    XML --> XMLFile["XML Files"]
    Excel --> ExcelFile["Excel Files"]
    JSON --> JSONFile["JSON Files"]
    Database --> DatabaseFile["SQL Database"]
```

Sources: [Algo/Export/XmlExporter.cs](Algo/Export/XmlExporter.cs), [Algo/Export/ExcelExporter.cs](Algo/Export/ExcelExporter.cs), [Algo/Export/JsonExporter.cs](Algo/Export/JsonExporter.cs), [Algo.Export/DatabaseExporter.cs](Algo.Export/DatabaseExporter.cs)

### Import Field Mapping

The `FieldMappingRegistry` facilitates mapping between external data formats and StockSharp business entities:

```mermaid
flowchart LR
    ExternalData["External Data<br>(CSV, XML, etc.)"]
    FieldMapping["Field Mapping<br>(FieldMappingRegistry)"]
    BusinessEntities["Business Entities<br>(Securities, Trades, etc.)"]
    
    ExternalData --> FieldMapping
    FieldMapping --> BusinessEntities
```

The import system supports mapping fields for various entity types:

| Entity Type | Supported Fields |
|-------------|------------------|
| Securities | Code, Board, Name, PriceStep, VolumeStep, etc. |
| Trades | TradeId, Time, Price, Volume, Side, etc. |
| Orders | OrderId, Time, Price, Volume, Side, State, etc. |
| Order Log | OrderId, Time, Price, Volume, Side, OrderState, etc. |
| Level 1 | Time, LastTradePrice, BestBid, BestAsk, OpenPrice, etc. |

Sources: [Algo/Import/FieldMappingRegistry.cs:14-428](Algo/Import/FieldMappingRegistry.cs:14-428)

## Serialization

Business entities can be serialized to various binary and text formats for storage and transmission:

```mermaid
flowchart TB
    Entities["Business Entities"]
    
    Entities --> Binary["Binary Serialization<br>(PositionBinarySerializer, etc.)"]
    Entities --> Text["Text Serialization<br>(XmlExporter, JsonExporter)"]
    
    Binary --> Storage["Binary Storage"]
    Text --> Files["Text Files"]
```

Sources: [Algo/Storages/Binary/PositionBinarySerializer.cs](Algo/Storages/Binary/PositionBinarySerializer.cs), [Algo/Export/XmlExporter.cs](Algo/Export/XmlExporter.cs), [Algo/Export/JsonExporter.cs](Algo/Export/JsonExporter.cs)

## Level 1 Market Data

Level 1 market data contains key pricing and statistical information about a security. In StockSharp, this is represented by the `Level1ChangeMessage` class, which maps to various properties of the `Security` class:

| Level1 Field | Description | Security Property |
|--------------|-------------|-------------------|
| `LastTradePrice` | Last trade price | `LastTrade.Price` |
| `BestBidPrice` | Best bid price | `BestBid.Price` |
| `BestAskPrice` | Best ask price | `BestAsk.Price` |
| `OpenPrice` | Opening price | `OpenPrice` |
| `HighPrice` | Highest price | `HighPrice` |
| `LowPrice` | Lowest price | `LowPrice` |
| `ClosePrice` | Closing price | `ClosePrice` |
| `OpenInterest` | Open interest | `OpenInterest` |
| `ImpliedVolatility` | Implied volatility | `ImpliedVolatility` |
| `HistoricalVolatility` | Historical volatility | `HistoricalVolatility` |

Sources: [Messages/Level1ChangeMessage.cs:8-200](Messages/Level1ChangeMessage.cs:8-200), [BusinessEntities/Security.cs:686-799](BusinessEntities/Security.cs:686-799)

## Position Changes

Position changes are communicated through the `PositionChangeMessage` class, which can update various aspects of a position:

| Position Change Type | Description | Position Property |
|----------------------|-------------|-------------------|
| `BeginValue` | Initial position | `BeginValue` |
| `CurrentValue` | Current position | `CurrentValue` |
| `BlockedValue` | Blocked position | `BlockedValue` |
| `CurrentPrice` | Position price | `CurrentPrice` |
| `AveragePrice` | Average price | `AveragePrice` |
| `UnrealizedPnL` | Unrealized profit/loss | `UnrealizedPnL` |
| `RealizedPnL` | Realized profit/loss | `RealizedPnL` |
| `Commission` | Commission | `Commission` |

Sources: [Messages/PositionChangeMessage.cs:8-200](Messages/PositionChangeMessage.cs:8-200), [BusinessEntities/Position.cs:33-170](BusinessEntities/Position.cs:33-170)

## Conclusion

Business Entities in StockSharp provide a comprehensive object model for representing financial markets, trading activities, and account information. They abstract away the complexities of the underlying message system, providing a domain-specific interface that is easier to work with for trading application development.

These entities form the foundation of trading algorithms, strategy development, and user interfaces in the StockSharp platform. Understanding their structure, relationships, and lifecycle is essential for effectively working with the StockSharp API.

---


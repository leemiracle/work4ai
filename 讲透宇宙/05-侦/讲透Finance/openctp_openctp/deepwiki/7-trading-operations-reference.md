<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 7 Trading Operations Reference · fetched 2026-11-12 -->

# Trading Operations Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all trading operations available through the CTPAPI interface. It documents the request-response patterns, callback mechanisms, data structures, and operational sequences used for trading activities. This reference covers:

- Authentication and connection establishment
- Order submission, modification, and cancellation
- Market data and position queries
- Account information retrieval
- Bank-futures fund transfers

For detailed information on specific operation types, see:
- Authentication procedures: [Authentication and Connection](#7.1)
- Order lifecycle management: [Order Management](#7.2)
- Query operation details: [Query Operations](#7.3)
- Transfer operations: [Bank-Futures Transfer Operations](#7.4)

For interactive testing of these operations, see [Interactive CLI Tools](#5.1).

---

## Operation Categories

The CTPAPI organizes trading operations into the following categories:

| Category | Operations | Request Methods | Callback Handlers |
|----------|-----------|-----------------|-------------------|
| **Authentication** | Client authentication, User login/logout | `ReqAuthenticate()`, `ReqUserLogin()`, `ReqUserLogout()` | `OnRspAuthenticate()`, `OnRspUserLogin()`, `OnRspUserLogout()` |
| **Order Management** | Order insertion, Order action (cancel/modify) | `ReqOrderInsert()`, `ReqOrderAction()` | `OnRspOrderInsert()`, `OnRspOrderAction()`, `OnRtnOrder()`, `OnRtnTrade()` |
| **Market Queries** | Instruments, Exchanges, Products, Depth data | `ReqQryInstrument()`, `ReqQryExchange()`, `ReqQryProduct()`, `ReqQryDepthMarketData()` | `OnRspQryInstrument()`, `OnRspQryExchange()`, `OnRspQryProduct()`, `OnRspQryDepthMarketData()` |
| **Account Queries** | Trading account, Positions, Orders, Trades | `ReqQryTradingAccount()`, `ReqQryInvestorPosition()`, `ReqQryOrder()`, `ReqQryTrade()` | `OnRspQryTradingAccount()`, `OnRspQryInvestorPosition()`, `OnRspQryOrder()`, `OnRspQryTrade()` |
| **Fee/Margin Queries** | Commission rates, Margin rates, Order fees | `ReqQryInstrumentCommissionRate()`, `ReqQryInstrumentMarginRate()`, `ReqQryInstrumentOrderCommRate()` | `OnRspQryInstrumentCommissionRate()`, `OnRspQryInstrumentMarginRate()`, `OnRspQryInstrumentOrderCommRate()` |
| **Settlement** | Settlement info, Confirmation | `ReqQrySettlementInfo()`, `ReqSettlementInfoConfirm()` | `OnRspQrySettlementInfo()`, `OnRspSettlementInfoConfirm()` |
| **Bank Transfers** | Fund transfers, Bank queries, Registration | `ReqFromBankToFutureByFuture()`, `ReqFromFutureToBankByFuture()`, `ReqQueryBankAccountMoneyByFuture()` | `OnRspFromBankToFutureByFuture()`, `OnRtnFromBankToFutureByFuture()`, `OnRtnQueryBankBalanceByFuture()` |

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-1179](), [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

---

## CTPAPI Request-Response Pattern

The CTPAPI follows a consistent asynchronous request-response pattern based on the FTD protocol. All operations use this pattern:

```mermaid
graph TB
    subgraph "Application Code"
        APP["Application<br/>(inherits CThostFtdcTraderSpi)"]
    end
    
    subgraph "CTPAPI Layer"
        API["CThostFtdcTraderApi"]
        SPI["CThostFtdcTraderSpi<br/>Callback Interface"]
    end
    
    subgraph "Request Types"
        REQ["Req* Packages<br/>ReqOrderInsert<br/>ReqQryInstrument<br/>ReqFromBankToFutureByFuture"]
    end
    
    subgraph "Response Types"
        RSP["Rsp* Packages<br/>RspOrderInsert<br/>RspQryInstrument<br/>RspFromBankToFutureByFuture"]
        RTN["Rtn* Packages<br/>RtnOrder<br/>RtnTrade<br/>RtnFromBankToFutureByFuture"]
        ERR["ErrRtn* Packages<br/>ErrRtnOrderInsert<br/>ErrRtnOrderAction<br/>ErrRtnBankToFutureByFuture"]
    end
    
    APP -->|"1. Calls Req*() method"| API
    API -->|"2. Sends request"| REQ
    REQ -->|"3. Response"| RSP
    REQ -->|"3. Error response"| ERR
    REQ -->|"3. Notifications"| RTN
    
    RSP -->|"4. OnRsp*() callback"| SPI
    ERR -->|"4. OnErrRtn*() callback"| SPI
    RTN -->|"4. OnRtn*() callback"| SPI
    
    SPI -->|"5. Application handles"| APP
    
    style API fill:#f9f9f9
    style SPI fill:#f9f9f9
    style APP fill:#e8e8e8
```

**Key Components:**

- **`CThostFtdcTraderApi`**: Request interface with methods like `ReqOrderInsert()`, `ReqQryInstrument()`, etc.
- **`CThostFtdcTraderSpi`**: Callback interface that applications inherit to receive responses
- **`Req*` packages**: Request structures defined in FTD protocol (e.g., `ReqOrderInsert`, `ReqQryOrder`)
- **`Rsp*` packages**: Synchronous response to queries (e.g., `RspQryOrder`)
- **`Rtn*` packages**: Asynchronous notifications (e.g., `RtnOrder`, `RtnTrade`)
- **`ErrRtn*` packages**: Error notifications for failed operations (e.g., `ErrRtnOrderInsert`)
- **`CThostFtdcRspInfoField`**: Present in all responses, contains `ErrorID` and `ErrorMsg`

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/FTD-XML/ctp-6.6.7.xml:3-746]()

---

## Complete Trading Session Flow

The following diagram shows a typical trading session from connection to cleanup:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "CThostFtdcTraderApi"
    participant Spi as "CThostFtdcTraderSpi"
    participant Server as "Trading Server"
    
    Note over App,Server: 1. Initialization
    App->>API: CreateFtdcTraderApi()
    App->>API: RegisterSpi(spi)
    App->>API: RegisterFront(host)
    App->>API: Init()
    
    Note over App,Server: 2. Connection & Authentication
    Server-->>Spi: OnFrontConnected()
    App->>API: ReqAuthenticate(appid, authcode)
    Server-->>Spi: OnRspAuthenticate(success)
    
    Note over App,Server: 3. Login
    App->>API: ReqUserLogin(user, password)
    Server-->>Spi: OnRspUserLogin(FrontID, SessionID, MaxOrderRef)
    Note over App: Store FrontID, SessionID, OrderRef
    
    Note over App,Server: 4. Settlement Confirmation
    App->>API: ReqQrySettlementInfo(TradingDay)
    Server-->>Spi: OnRspQrySettlementInfo(Content)
    App->>API: ReqSettlementInfoConfirm()
    Server-->>Spi: OnRspSettlementInfoConfirm()
    
    Note over App,Server: 5. Market Data Queries
    App->>API: ReqQryInstrument(InstrumentID)
    Server-->>Spi: OnRspQryInstrument(Instrument, bIsLast)
    App->>API: ReqQryDepthMarketData(InstrumentID)
    Server-->>Spi: OnRspQryDepthMarketData(MarketData, bIsLast)
    
    Note over App,Server: 6. Account Queries
    App->>API: ReqQryTradingAccount()
    Server-->>Spi: OnRspQryTradingAccount(Available, Balance)
    App->>API: ReqQryInvestorPosition(InstrumentID)
    Server-->>Spi: OnRspQryInvestorPosition(Position, bIsLast)
    
    Note over App,Server: 7. Order Submission
    App->>API: ReqOrderInsert(InputOrder)
    Server-->>Spi: OnRspOrderInsert(InputOrder, RspInfo)
    Server-->>Spi: OnRtnOrder(Order: Submitted)
    Server-->>Spi: OnRtnOrder(Order: AllTraded)
    Server-->>Spi: OnRtnTrade(Trade)
    
    Note over App,Server: 8. Order Cancellation
    App->>API: ReqOrderAction(OrderSysID)
    Server-->>Spi: OnRspOrderAction(InputOrderAction, RspInfo)
    Server-->>Spi: OnRtnOrder(Order: Canceled)
    
    Note over App,Server: 9. Bank Transfer (Optional)
    App->>API: ReqQryAccountregister()
    Server-->>Spi: OnRspQryAccountregister(Accountregister)
    App->>API: ReqFromBankToFutureByFuture(Amount, Password)
    Server-->>Spi: OnRspFromBankToFutureByFuture(ReqTransfer, RspInfo)
    Server-->>Spi: OnRtnFromBankToFutureByFuture(RspTransfer)
    
    Note over App,Server: 10. Logout
    App->>API: ReqUserLogout()
    Server-->>Spi: OnRspUserLogout()
    Server-->>Spi: OnFrontDisconnected(nReason)
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:270-315](), [tools/ctpoptcommand/ctpoptcommand.py:1214-1233]()

---

## Key API Classes and Methods

### CThostFtdcTraderApi

The main API interface for trading operations:

```cpp
class CThostFtdcTraderApi {
public:
    static CThostFtdcTraderApi* CreateFtdcTraderApi(const char* pszFlowPath = "");
    virtual void RegisterFront(char* pszFrontAddress) = 0;
    virtual void RegisterSpi(CThostFtdcTraderSpi* pSpi) = 0;
    virtual void Init() = 0;
    virtual void Join() = 0;
    virtual void Release() = 0;
    
    // Authentication & Login
    virtual int ReqAuthenticate(CThostFtdcReqAuthenticateField* pReqAuthenticateField, int nRequestID) = 0;
    virtual int ReqUserLogin(CThostFtdcReqUserLoginField* pReqUserLoginField, int nRequestID) = 0;
    virtual int ReqUserLogout(CThostFtdcUserLogoutField* pUserLogout, int nRequestID) = 0;
    
    // Order Operations
    virtual int ReqOrderInsert(CThostFtdcInputOrderField* pInputOrder, int nRequestID) = 0;
    virtual int ReqOrderAction(CThostFtdcInputOrderActionField* pInputOrderAction, int nRequestID) = 0;
    
    // Query Operations
    virtual int ReqQryInstrument(CThostFtdcQryInstrumentField* pQryInstrument, int nRequestID) = 0;
    virtual int ReqQryTradingAccount(CThostFtdcQryTradingAccountField* pQryTradingAccount, int nRequestID) = 0;
    virtual int ReqQryInvestorPosition(CThostFtdcQryInvestorPositionField* pQryInvestorPosition, int nRequestID) = 0;
    // ... many more query methods
    
    // Bank Transfer Operations
    virtual int ReqFromBankToFutureByFuture(CThostFtdcReqTransferField* pReqTransfer, int nRequestID) = 0;
    virtual int ReqFromFutureToBankByFuture(CThostFtdcReqTransferField* pReqTransfer, int nRequestID) = 0;
    virtual int ReqQueryBankAccountMoneyByFuture(CThostFtdcReqQueryAccountField* pReqQueryAccount, int nRequestID) = 0;
};
```

### CThostFtdcTraderSpi

The callback interface that applications must inherit:

```cpp
class CThostFtdcTraderSpi {
public:
    // Connection Callbacks
    virtual void OnFrontConnected() {};
    virtual void OnFrontDisconnected(int nReason) {};
    
    // Authentication & Login Callbacks
    virtual void OnRspAuthenticate(CThostFtdcRspAuthenticateField* pRspAuthenticateField, 
                                   CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspUserLogin(CThostFtdcRspUserLoginField* pRspUserLogin, 
                                CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    
    // Order Response Callbacks
    virtual void OnRspOrderInsert(CThostFtdcInputOrderField* pInputOrder, 
                                  CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspOrderAction(CThostFtdcInputOrderActionField* pInputOrderAction, 
                                  CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    
    // Order Notification Callbacks
    virtual void OnRtnOrder(CThostFtdcOrderField* pOrder) {};
    virtual void OnRtnTrade(CThostFtdcTradeField* pTrade) {};
    virtual void OnErrRtnOrderInsert(CThostFtdcInputOrderField* pInputOrder, 
                                     CThostFtdcRspInfoField* pRspInfo) {};
    virtual void OnErrRtnOrderAction(CThostFtdcOrderActionField* pOrderAction, 
                                     CThostFtdcRspInfoField* pRspInfo) {};
    
    // Query Response Callbacks
    virtual void OnRspQryInstrument(CThostFtdcInstrumentField* pInstrument, 
                                    CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspQryTradingAccount(CThostFtdcTradingAccountField* pTradingAccount, 
                                        CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspQryInvestorPosition(CThostFtdcInvestorPositionField* pInvestorPosition, 
                                          CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    // ... many more query response callbacks
    
    // Bank Transfer Callbacks
    virtual void OnRspFromBankToFutureByFuture(CThostFtdcReqTransferField* pReqTransfer, 
                                               CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRtnFromBankToFutureByFuture(CThostFtdcRspTransferField* pRspTransfer) {};
    virtual void OnRtnQueryBankBalanceByFuture(CThostFtdcNotifyQueryAccountField* pNotifyQueryAccount) {};
    // ... more transfer callbacks
};
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/ctpoptcommand/ctpoptcommand.py:270-1179]()

---

## Core Data Structures

### CThostFtdcRspInfoField

Present in all response callbacks to indicate success or failure:

| Field | Type | Description |
|-------|------|-------------|
| `ErrorID` | `int` | Error code (0 = success) |
| `ErrorMsg` | `char[81]` | Error message in Chinese |

**Usage Pattern:**
```python
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Order insert failed: {pRspInfo.ErrorMsg}")
```

### CThostFtdcInputOrderField

Order submission structure:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `InstrumentID` | `char[81]` | Instrument code |
| `OrderRef` | `char[13]` | Order reference (auto-increment) |
| `UserID` | `char[16]` | User ID |
| `OrderPriceType` | `char` | Price type (Limit/Market/etc) |
| `Direction` | `char` | Buy/Sell direction |
| `CombOffsetFlag` | `char[5]` | Open/Close offset flag |
| `CombHedgeFlag` | `char[5]` | Speculation/Hedge/Arbitrage |
| `LimitPrice` | `double` | Limit price |
| `VolumeTotalOriginal` | `int` | Order volume |
| `TimeCondition` | `char` | IOC/GFD/GTC |
| `VolumeCondition` | `char` | AV/MV/CV |
| `MinVolume` | `int` | Minimum volume |
| `ContingentCondition` | `char` | Immediately/Touch/etc |
| `StopPrice` | `double` | Stop price |
| `ForceCloseReason` | `char` | Force close reason |
| `IsAutoSuspend` | `int` | Auto suspend flag |
| `ExchangeID` | `char[9]` | Exchange ID |
| `InvestUnitID` | `char[17]` | Investment unit ID |

### CThostFtdcOrderField

Order state information:

| Field | Type | Description |
|-------|------|-------------|
| All fields from `CThostFtdcInputOrderField` | | Plus: |
| `OrderSysID` | `char[21]` | Exchange order ID |
| `OrderStatus` | `char` | NoTradeQueueing/PartTradedQueueing/AllTraded/Canceled/etc |
| `OrderSubmitStatus` | `char` | InsertSubmitted/Accepted/InsertRejected/etc |
| `StatusMsg` | `char[81]` | Status message |
| `VolumeTraded` | `int` | Traded volume |
| `VolumeTotal` | `int` | Remaining volume |
| `InsertDate` | `char[9]` | Insert date |
| `InsertTime` | `char[9]` | Insert time |
| `UpdateTime` | `char[9]` | Last update time |
| `CancelTime` | `char[9]` | Cancel time |
| `TradingDay` | `char[9]` | Trading day |
| `FrontID` | `int` | Front ID |
| `SessionID` | `int` | Session ID |

### CThostFtdcTradeField

Trade/fill information:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `InstrumentID` | `char[81]` | Instrument code |
| `OrderRef` | `char[13]` | Order reference |
| `UserID` | `char[16]` | User ID |
| `ExchangeID` | `char[9]` | Exchange ID |
| `TradeID` | `char[21]` | Trade ID |
| `Direction` | `char` | Buy/Sell |
| `OrderSysID` | `char[21]` | Exchange order ID |
| `Price` | `double` | Trade price |
| `Volume` | `int` | Trade volume |
| `TradeDate` | `char[9]` | Trade date |
| `TradeTime` | `char[9]` | Trade time |
| `TradeType` | `char` | Common/Options execution/etc |
| `OffsetFlag` | `char` | Open/Close/ForceClose/etc |
| `HedgeFlag` | `char` | Speculation/Hedge/Arbitrage |

### CThostFtdcInstrumentField

Instrument information:

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | `char[81]` | Instrument code |
| `ExchangeID` | `char[9]` | Exchange ID |
| `InstrumentName` | `char[21]` | Instrument name |
| `ExchangeInstID` | `char[81]` | Exchange instrument ID |
| `ProductID` | `char[81]` | Product ID |
| `ProductClass` | `char` | Futures/Options/Combination/etc |
| `DeliveryYear` | `int` | Delivery year |
| `DeliveryMonth` | `int` | Delivery month |
| `VolumeMultiple` | `int` | Contract multiplier |
| `PriceTick` | `double` | Minimum price tick |
| `CreateDate` | `char[9]` | Creation date |
| `OpenDate` | `char[9]` | Open date |
| `ExpireDate` | `char[9]` | Expiration date |
| `StartDelivDate` | `char[9]` | Start delivery date |
| `EndDelivDate` | `char[9]` | End delivery date |
| `InstLifePhase` | `char` | NotStart/Started/Pause/Expired |
| `IsTrading` | `int` | Is trading (0/1) |
| `PositionType` | `char` | Net/Gross |
| `PositionDateType` | `char` | UseHistory/NoUseHistory |
| `LongMarginRatio` | `double` | Long margin ratio |
| `ShortMarginRatio` | `double` | Short margin ratio |
| `MaxMarginSideAlgorithm` | `char` | No/Yes |
| `UnderlyingInstrID` | `char[81]` | Underlying instrument |
| `StrikePrice` | `double` | Strike price (options) |
| `OptionsType` | `char` | Call/Put |
| `UnderlyingMultiple` | `double` | Underlying multiplier |
| `CombinationType` | `char` | Combination type |

### CThostFtdcTradingAccountField

Trading account information:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `AccountID` | `char[13]` | Account ID |
| `PreBalance` | `double` | Previous balance |
| `PreMargin` | `double` | Previous margin |
| `Deposit` | `double` | Deposit amount |
| `Withdraw` | `double` | Withdraw amount |
| `FrozenMargin` | `double` | Frozen margin |
| `FrozenCash` | `double` | Frozen cash |
| `FrozenCommission` | `double` | Frozen commission |
| `CurrMargin` | `double` | Current margin |
| `Commission` | `double` | Commission |
| `CloseProfit` | `double` | Close profit |
| `PositionProfit` | `double` | Position profit |
| `Balance` | `double` | Balance |
| `Available` | `double` | Available funds |
| `WithdrawQuota` | `double` | Withdraw quota |
| `CurrencyID` | `char[4]` | Currency ID |

### CThostFtdcInvestorPositionField

Position information:

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | `char[81]` | Instrument code |
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `PosiDirection` | `char` | Net/Long/Short |
| `HedgeFlag` | `char` | Speculation/Hedge/Arbitrage |
| `PositionDate` | `char` | Today/History |
| `YdPosition` | `int` | Yesterday position |
| `Position` | `int` | Current position |
| `TodayPosition` | `int` | Today position |
| `LongFrozen` | `int` | Long frozen |
| `ShortFrozen` | `int` | Short frozen |
| `OpenVolume` | `int` | Open volume |
| `CloseVolume` | `int` | Close volume |
| `OpenAmount` | `double` | Open amount |
| `CloseAmount` | `double` | Close amount |
| `PositionCost` | `double` | Position cost |
| `UseMargin` | `double` | Used margin |
| `FrozenMargin` | `double` | Frozen margin |
| `Commission` | `double` | Commission |
| `CloseProfit` | `double` | Close profit |
| `PositionProfit` | `double` | Position profit |
| `PreSettlementPrice` | `double` | Previous settlement price |
| `SettlementPrice` | `double` | Settlement price |
| `ExchangeID` | `char[9]` | Exchange ID |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-1305](), [tools/ctpoptcommand/ctpoptcommand.py:157-197]()

---

## Operation Flow Patterns

### Query Operations Pattern

All query operations follow this pattern:

```mermaid
graph LR
    subgraph "Application"
        APP["Call ReqQry*()"]
    end
    
    subgraph "Response Pattern"
        FIRST["OnRspQry*()<br/>bIsLast=false<br/>First record"]
        MORE["OnRspQry*()<br/>bIsLast=false<br/>More records..."]
        LAST["OnRspQry*()<br/>bIsLast=true<br/>Last record"]
    end
    
    APP --> FIRST
    FIRST --> MORE
    MORE --> LAST
    
    style LAST fill:#e8e8e8
```

**Key Points:**
- Query responses may return multiple records
- Each record triggers the callback once
- `bIsLast` parameter indicates the final record
- Application must accumulate results across multiple callbacks
- Empty result set returns one callback with `bIsLast=true` and null data

**Example Implementation:**
```python
# tools/ctpoptcommand/ctpoptcommand.py:429-471
def OnRspQryInstrument(self, pInstrument, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Query failed: {pRspInfo.ErrorMsg}")
        return
    
    if pInstrument is not None:
        # Process this record
        print(f"Instrument: {pInstrument.InstrumentID}")
    
    if bIsLast == True:
        print("Completed.")
```

### Order Notification Pattern

Order operations generate multiple callbacks:

```mermaid
graph TB
    subgraph "Application Submits Order"
        APP["ReqOrderInsert()"]
    end
    
    subgraph "Immediate Response"
        SYNC["OnRspOrderInsert()<br/>Synchronous response<br/>Indicates acceptance"]
        ERR["OnErrRtnOrderInsert()<br/>Immediate rejection"]
    end
    
    subgraph "Asynchronous Notifications"
        RTN1["OnRtnOrder()<br/>OrderStatus: NoTradeQueueing"]
        RTN2["OnRtnOrder()<br/>OrderStatus: PartTradedQueueing"]
        TRADE1["OnRtnTrade()<br/>Partial fill"]
        RTN3["OnRtnOrder()<br/>OrderStatus: AllTraded"]
        TRADE2["OnRtnTrade()<br/>Final fill"]
    end
    
    APP -->|Success path| SYNC
    APP -->|Reject path| ERR
    SYNC --> RTN1
    RTN1 --> RTN2
    RTN2 --> TRADE1
    TRADE1 --> RTN3
    RTN3 --> TRADE2
    
    style ERR fill:#f5f5f5
    style SYNC fill:#f5f5f5
```

**Key Points:**
- `OnRspOrderInsert()` returns immediately (validation result)
- `OnRtnOrder()` may be called multiple times as order state changes
- `OnRtnTrade()` called for each fill (can be partial)
- Must track orders by `OrderRef` (locally) and `OrderSysID` (exchange)
- `FrontID` and `SessionID` identify the session that created the order

### Bank Transfer Multi-Path Callbacks

Bank transfer operations can trigger multiple callbacks through different paths:

```mermaid
graph TB
    subgraph "Application Initiates Transfer"
        APP["ReqFromBankToFutureByFuture()"]
    end
    
    subgraph "Primary Response Path"
        RSP["OnRspFromBankToFutureByFuture()<br/>Request accepted/rejected"]
    end
    
    subgraph "Notification Paths"
        RTN_FUTURE["OnRtnFromBankToFutureByFuture()<br/>Futures system notification"]
        RTN_BANK["OnRtnFromBankToFutureByBank()<br/>Bank system notification"]
    end
    
    subgraph "Error Paths"
        ERR_FUTURE["OnErrRtnBankToFutureByFuture()<br/>Futures error"]
    end
    
    APP --> RSP
    RSP -->|"Success"| RTN_FUTURE
    RSP -->|"Success"| RTN_BANK
    RSP -->|"Failure"| ERR_FUTURE
    
    style ERR_FUTURE fill:#f5f5f5
```

**Key Points:**
- Response (`OnRsp*`) indicates request acceptance, not completion
- Notifications (`OnRtn*`) confirm actual transfer completion
- Can receive notifications from both futures and bank systems
- Must query `Accountregister` information before transfers
- Trade codes: `202001` (bank→futures), `202002` (futures→bank), `204002` (query balance)

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:230-268](), [tools/ctpoptcommand/ctpoptcommand.py:1000-1179](), [tools/FTD-XML/ctp-6.6.7.xml:552-736]()

---

## Complete API Reference Table

| Operation Category | Request Method | Request Structure | Response Callback | Notification Callback | Error Callback |
|-------------------|----------------|-------------------|-------------------|-----------------------|----------------|
| **Authentication** | `ReqAuthenticate()` | `CThostFtdcReqAuthenticateField` | `OnRspAuthenticate()` | - | - |
| **Login** | `ReqUserLogin()` | `CThostFtdcReqUserLoginField` | `OnRspUserLogin()` | - | - |
| **Logout** | `ReqUserLogout()` | `CThostFtdcUserLogoutField` | `OnRspUserLogout()` | - | - |
| **Order Insert** | `ReqOrderInsert()` | `CThostFtdcInputOrderField` | `OnRspOrderInsert()` | `OnRtnOrder()` | `OnErrRtnOrderInsert()` |
| **Order Cancel** | `ReqOrderAction()` | `CThostFtdcInputOrderActionField` | `OnRspOrderAction()` | `OnRtnOrder()` | `OnErrRtnOrderAction()` |
| **Query Instrument** | `ReqQryInstrument()` | `CThostFtdcQryInstrumentField` | `OnRspQryInstrument()` | - | - |
| **Query Exchange** | `ReqQryExchange()` | `CThostFtdcQryExchangeField` | `OnRspQryExchange()` | - | - |
| **Query Product** | `ReqQryProduct()` | `CThostFtdcQryProductField` | `OnRspQryProduct()` | - | - |
| **Query Depth Market** | `ReqQryDepthMarketData()` | `CThostFtdcQryDepthMarketDataField` | `OnRspQryDepthMarketData()` | - | - |
| **Query Account** | `ReqQryTradingAccount()` | `CThostFtdcQryTradingAccountField` | `OnRspQryTradingAccount()` | - | - |
| **Query Position** | `ReqQryInvestorPosition()` | `CThostFtdcQryInvestorPositionField` | `OnRspQryInvestorPosition()` | - | - |
| **Query Position Detail** | `ReqQryInvestorPositionDetail()` | `CThostFtdcQryInvestorPositionDetailField` | `OnRspQryInvestorPositionDetail()` | - | - |
| **Query Order** | `ReqQryOrder()` | `CThostFtdcQryOrderField` | `OnRspQryOrder()` | - | - |
| **Query Trade** | `ReqQryTrade()` | `CThostFtdcQryTradeField` | `OnRspQryTrade()` | - | - |
| **Query Commission Rate** | `ReqQryInstrumentCommissionRate()` | `CThostFtdcQryInstrumentCommissionRateField` | `OnRspQryInstrumentCommissionRate()` | - | - |
| **Query Margin Rate** | `ReqQryInstrumentMarginRate()` | `CThostFtdcQryInstrumentMarginRateField` | `OnRspQryInstrumentMarginRate()` | - | - |
| **Query Order Comm Rate** | `ReqQryInstrumentOrderCommRate()` | `CThostFtdcQryInstrumentOrderCommRateField` | `OnRspQryInstrumentOrderCommRate()` | - | - |
| **Query Option Comm Rate** | `ReqQryOptionInstrCommRate()` | `CThostFtdcQryOptionInstrCommRateField` | `OnRspQryOptionInstrCommRate()` | - | - |
| **Query Option Trade Cost** | `ReqQryOptionInstrTradeCost()` | `CThostFtdcQryOptionInstrTradeCostField` | `OnRspQryOptionInstrTradeCost()` | - | - |
| **Query Investor** | `ReqQryInvestor()` | `CThostFtdcQryInvestorField` | `OnRspQryInvestor()` | - | - |
| **Query Trading Code** | `ReqQryTradingCode()` | `CThostFtdcQryTradingCodeField` | `OnRspQryTradingCode()` | - | - |
| **Query Settlement** | `ReqQrySettlementInfo()` | `CThostFtdcQrySettlementInfoField` | `OnRspQrySettlementInfo()` | - | - |
| **Confirm Settlement** | `ReqSettlementInfoConfirm()` | `CThostFtdcSettlementInfoConfirmField` | `OnRspSettlementInfoConfirm()` | - | - |
| **Query Contract Bank** | `ReqQryContractBank()` | `CThostFtdcQryContractBankField` | `OnRspQryContractBank()` | - | - |
| **Query Transfer Serial** | `ReqQryTransferSerial()` | `CThostFtdcQryTransferSerialField` | `OnRspQryTransferSerial()` | - | - |
| **Query Account Register** | `ReqQryAccountregister()` | `CThostFtdcQryAccountregisterField` | `OnRspQryAccountregister()` | - | - |
| **Bank→Futures** | `ReqFromBankToFutureByFuture()` | `CThostFtdcReqTransferField` | `OnRspFromBankToFutureByFuture()` | `OnRtnFromBankToFutureByFuture()` | `OnErrRtnBankToFutureByFuture()` |
| **Futures→Bank** | `ReqFromFutureToBankByFuture()` | `CThostFtdcReqTransferField` | `OnRspFromFutureToBankByFuture()` | `OnRtnFromFutureToBankByFuture()` | `OnErrRtnFutureToBankByFuture()` |
| **Query Bank Balance** | `ReqQueryBankAccountMoneyByFuture()` | `CThostFtdcReqQueryAccountField` | `OnRspQueryBankAccountMoneyByFuture()` | `OnRtnQueryBankBalanceByFuture()` | `OnErrRtnQueryBankBalanceByFuture()` |

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:38-268](), [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

---

## Error Handling

All response callbacks include a `CThostFtdcRspInfoField` parameter that contains error information:

```cpp
struct CThostFtdcRspInfoField {
    int ErrorID;      // 0 = success, non-zero = error code
    char ErrorMsg[81]; // Error message (Chinese)
};
```

**Common Error Codes:**

| ErrorID | Description | Common Cause |
|---------|-------------|--------------|
| 0 | Success | - |
| 3 | Not logged in | Must login first |
| 22 | Duplicate order reference | OrderRef must be unique per session |
| 36 | Instrument not found | Invalid InstrumentID |
| 50 | Query frequency exceeded | Too many queries in short time |
| 51 | Settlement not confirmed | Must confirm settlement before trading |
| 63 | Insufficient margin | Account balance too low |
| 90 | Order not found | Invalid OrderSysID for cancellation |

**Standard Error Handling Pattern:**
```python
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Error {pRspInfo.ErrorID}: {pRspInfo.ErrorMsg}")
        return
    # Success handling
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:291-293](), [tools/ctpoptcommand/ctpoptcommand.py:306-309](), [tools/FTD-XML/ctp-6.6.7.xml:913-916]()

---

## Code Example: Basic Trading Application

The following example from `ctpoptcommand.py` demonstrates a complete trading application:

```python
# Initialize API
api = thosttraderapi.CThostFtdcTraderApi.CreateFtdcTraderApi()
api.RegisterSpi(self)
api.RegisterFront("tcp://114.94.59.94:46666")
api.SubscribePrivateTopic(tdapi.THOST_TERT_QUICK)
api.SubscribePublicTopic(tdapi.THOST_TERT_QUICK)
api.Init()

# Connection callback
def OnFrontConnected(self):
    req = tdapi.CThostFtdcReqAuthenticateField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.AppID = self.appid
    req.AuthCode = self.authcode
    self.api.ReqAuthenticate(req, 0)

# Authentication callback
def OnRspAuthenticate(self, pRspAuthenticateField, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Auth failed: {pRspInfo.ErrorMsg}")
        return
    
    # Login after authentication
    req = tdapi.CThostFtdcReqUserLoginField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.Password = self.password
    self.api.ReqUserLogin(req, 0)

# Login callback
def OnRspUserLogin(self, pRspUserLogin, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Login failed: {pRspInfo.ErrorMsg}")
        return
    
    print(f"Login OK. TradingDay: {pRspUserLogin.TradingDay}")
    self.FrontID = pRspUserLogin.FrontID
    self.SessionID = pRspUserLogin.SessionID
    self.OrderRef = 1  # Initialize order reference

# Submit order
def OrderInsert(self, ExchangeID, InstrumentID, Direction, Offset, 
                PriceType, Price, Volume, TimeCondition, VolumeCondition, MinVolume):
    req = tdapi.CThostFtdcInputOrderField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.InvestorID = self.user
    req.ExchangeID = ExchangeID
    req.InstrumentID = InstrumentID
    req.Direction = Direction
    req.CombOffsetFlag = Offset
    req.CombHedgeFlag = tdapi.THOST_FTDC_HF_Speculation
    req.OrderPriceType = PriceType
    req.LimitPrice = float(Price) if Price else 0
    req.VolumeTotalOriginal = int(Volume) if Volume else 0
    req.TimeCondition = TimeCondition
    req.VolumeCondition = VolumeCondition
    req.MinVolume = int(MinVolume) if MinVolume else 1
    req.OrderRef = str(self.OrderRef)
    self.OrderRef += 1
    req.ForceCloseReason = tdapi.THOST_FTDC_FCC_NotForceClose
    req.ContingentCondition = tdapi.THOST_FTDC_CC_Immediately
    self.api.ReqOrderInsert(req, 0)

# Order response
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Order rejected: {pRspInfo.ErrorMsg}")
        return
    print(f"Order accepted: {pInputOrder.InstrumentID}")

# Order notification
def OnRtnOrder(self, pOrder):
    print(f"Order {pOrder.OrderRef} status: {pOrder.OrderStatus}")

# Trade notification
def OnRtnTrade(self, pTrade):
    print(f"Trade: {pTrade.InstrumentID} {pTrade.Direction} "
          f"{pTrade.Volume}@{pTrade.Price}")
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/ctpoptcommand/ctpoptcommand.py:270-315](), [tools/ctpoptcommand/ctpoptcommand.py:157-180](), [tools/ctpoptcommand/ctpoptcommand.py:323-375](), [tools/ctpoptcommand/ctpoptcommand.py:503-573]()

---

For detailed information on specific operation types:
- Authentication procedures: [Authentication and Connection](#7.1)
- Order lifecycle details: [Order Management](#7.2)
- Complete query reference: [Query Operations](#7.3)
- Transfer procedures: [Bank-Futures Transfer Operations](#7.4)

---


<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 6 Portfolio Management · fetched 2026-11-19 -->

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/TrainingExampleAlgorithm.cs](Algorithm.CSharp/TrainingExampleAlgorithm.cs)
- [Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs](Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs)
- [Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs](Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs)
- [Common/Currencies.cs](Common/Currencies.cs)
- [Common/Data/SubscriptionDataConfig.cs](Common/Data/SubscriptionDataConfig.cs)
- [Common/Data/SubscriptionManager.cs](Common/Data/SubscriptionManager.cs)
- [Common/Interfaces/IAlgorithmSubscriptionManager.cs](Common/Interfaces/IAlgorithmSubscriptionManager.cs)
- [Common/Securities/Cash.cs](Common/Securities/Cash.cs)
- [Common/Securities/CashBook.cs](Common/Securities/CashBook.cs)
- [Common/Securities/SecurityManager.cs](Common/Securities/SecurityManager.cs)
- [Common/Securities/SecurityPortfolioManager.cs](Common/Securities/SecurityPortfolioManager.cs)
- [Engine/DataFeeds/DataManager.cs](Engine/DataFeeds/DataManager.cs)
- [Tests/Common/CurrenciesTests.cs](Tests/Common/CurrenciesTests.cs)
- [Tests/Common/Data/SubscriptionManagerTests.cs](Tests/Common/Data/SubscriptionManagerTests.cs)
- [Tests/Common/Securities/CashBookTests.cs](Tests/Common/Securities/CashBookTests.cs)
- [Tests/Common/Securities/CashTests.cs](Tests/Common/Securities/CashTests.cs)
- [Tests/Common/Securities/SecurityManagerTests.cs](Tests/Common/Securities/SecurityManagerTests.cs)
- [Tests/Common/Securities/SecurityPortfolioManagerTests.cs](Tests/Common/Securities/SecurityPortfolioManagerTests.cs)

</details>



The LEAN portfolio management system tracks security holdings, cash balances, and portfolio values across multiple currencies and asset types. The system is accessible through three main properties on the `QCAlgorithm` class: `Portfolio`, `Securities`, and `Transactions`. These components work together to maintain an accurate view of the algorithm's financial state during both backtesting and live trading.

**Child Pages:**
- See [Security Management](#6.1) for details on `SecurityManager`, `Security` classes, and security types.
- See [Portfolio and Cash Management](#6.2) for `SecurityPortfolioManager`, holdings, cash book operations, and margin calculations.
- See [Buying Power and Margin Models](#6.3) for `IBuyingPowerModel`, margin models, and margin calls.
- See [Options Modelling and Strategies](#6.4) for option pricing models, Greeks, and strategies.

## Architecture Overview

The portfolio management system is built around three main components accessible from `QCAlgorithm`:

| Property | Type | Purpose |
|----------|------|---------|
| `Portfolio` | `SecurityPortfolioManager` | Tracks holdings, cash, portfolio value, and margin. |
| `Securities` | `SecurityManager` | Collection of tradeable securities (equities, options, futures, etc.). |
| `Transactions` | `SecurityTransactionManager` | Manages order submission, fills, and order state. |

### Component Interaction Diagram
The following diagram illustrates how the core management entities relate to their underlying data structures.

```mermaid
graph TB
    subgraph "QCAlgorithm_Entity_Space"
        Portfolio["SecurityPortfolioManager"]
        Securities["SecurityManager"]
        Transactions["SecurityTransactionManager"]
    end
    
    subgraph "Portfolio_Components"
        CashBook["CashBook"]
        Holdings["SecurityHolding"]
        Positions["SecurityPositionGroupModel"]
    end
    
    subgraph "Securities_Components"
        Security["Security"]
        DataSubs["SubscriptionDataConfig"]
    end
    
    Portfolio -->|"contains"| CashBook
    Portfolio -->|"indexes"| Holdings
    Portfolio -->|"manages"| Positions
    Portfolio -->|"references"| Securities
    Portfolio -->|"references"| Transactions
    
    Securities -->|"contains"| Security
    Security -->|"defines"| DataSubs
```
Sources: [Common/Securities/SecurityPortfolioManager.cs:35-72](), [Common/Securities/SecurityManager.cs:30-46]()

## Initialization and Data Integration

Portfolio initialization ensures that the engine has the necessary capital and data feeds to value assets. A critical part of this is the `CashBook`, which manages multi-currency balances and ensures that the `SubscriptionManager` provides the necessary currency conversion data.

### Data Feed Synchronization
The system automatically ensures that conversion rates are updated by creating internal data subscriptions for currency pairs that are not explicitly traded by the user.

```mermaid
sequenceDiagram
    participant CB as "CashBook"
    participant C as "Cash"
    participant SM as "SubscriptionManager"
    participant DM as "DataManager"
    participant SEC as "SecurityManager"

    Note over CB,SEC: "EnsureCurrencyDataFeeds Workflow"
    CB->>C: "EnsureCurrencyDataFeed()"
    C->>SM: "Add()"
    SM->>DM: "SubscriptionDataConfigService.Add()"
    DM->>SEC: "Add(internalSecurity)"
    Note right of SEC: "Security is marked IsInternalFeed = true"
    SEC->>C: "SetLocalTimeKeeper()"
    C->>C: "Update ConversionRate"
```
Sources: [Common/Securities/CashBook.cs:117-146](), [Common/Securities/Cash.cs:165-184](), [Common/Data/SubscriptionManager.cs:42-51]()

## Runtime Update Flow

During algorithm execution, the portfolio is updated through two main pathways: order fills and market data updates.

1.  **Order Fills**: When an `OrderEvent` is generated, portfolio update methods process the fill, updating the `SecurityHolding` and adjusting `Cash` balances in the `CashBook`.
2.  **Price Updates**: As new data arrives, prices are updated, invalidating the cached total portfolio value and forcing a recalculation across all holdings and cash values in the account currency.

### Portfolio State Update Sequence

```mermaid
sequenceDiagram
    participant AM as "AlgorithmManager"
    participant SEC as "Security"
    participant HOLD as "SecurityHolding"
    participant PORT as "SecurityPortfolioManager"
    participant CB as "CashBook"

    rect rgb(240, 240, 240)
    Note over AM,CB: "Market Data Update"
    AM->>SEC: "SetMarketPrice(data)"
    SEC->>HOLD: "Update price properties"
    HOLD->>PORT: "InvalidateTotalPortfolioValue()"
    end

    rect rgb(240, 240, 240)
    Note over AM,CB: "Transaction Fill Update"
    AM->>PORT: "ProcessFills(OrderEvents)"
    PORT->>HOLD: "ApplyFill(fill)"
    PORT->>CB: "AddAmount(settledCash)"
    PORT->>PORT: "InvalidateTotalPortfolioValue()"
    end
```
Sources: [Common/Securities/SecurityPortfolioManager.cs:120-124](), [Common/Securities/Cash.cs:176-184]()

## Position and Margin Management

The portfolio system tracks positions and margin requirements through the `SecurityPositionGroupModel`, which groups related positions for more accurate margin calculations.

For details on security management classes, see [Security Management](#6.1).
For details on holdings, cash book calculations, and trade statistics, see [Portfolio and Cash Management](#6.2).
For details on buying power models, margin requirements, and margin calls, see [Buying Power and Margin Models](#6.3).
For details on option pricing models, Greeks, and strategies, see [Options Modelling and Strategies](#6.4).

Sources: [Common/Securities/SecurityPortfolioManager.cs:45-72]()

---


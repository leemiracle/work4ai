<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 4 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js](app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js)
- [app/cronjob/trailingTrade/step/place-buy-order.js](app/cronjob/trailingTrade/step/place-buy-order.js)
- [app/cronjob/trailingTradeHelper/__tests__/common.test.js](app/cronjob/trailingTradeHelper/__tests__/common.test.js)
- [app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json](app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json)
- [app/cronjob/trailingTradeHelper/common.js](app/cronjob/trailingTradeHelper/common.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)

</details>



This document explains the core trading strategies implemented in the Binance Trading Bot. It covers how the bot makes buy and sell decisions, implements grid trading, and integrates with TradingView for technical analysis. For information about the overall system architecture, see [Core Architecture](#3).

## Overview of Trading Strategies

The Binance Trading Bot primarily implements two complementary strategies:

1. **Trailing Trade Strategy** - A dynamic approach that follows price movements to achieve better entry and exit points.
2. **Grid Trading** - A methodology for placing multiple buy and sell orders at different price levels to capitalize on price volatility.

These strategies are combined with risk management features and optional TradingView technical analysis integration to create a comprehensive trading system.

```mermaid
flowchart TD
    subgraph "Trading Strategies"
        TT["Trailing Trade Strategy"] --> BUY["Trailing Buy"]
        TT --> SELL["Trailing Sell"]
        
        GT["Grid Trading"] --> BUYGRID["Buy Grid Levels"]
        GT --> SELLGRID["Sell Grid Levels"]
        
        RM["Risk Management"] --> SL["Stop Loss"]
        RM --> ATH["ATH Restriction"]
        RM --> CSM["Conservative Sell Mode"]
        
        TV["TradingView Integration"] --> TA["Technical Analysis"]
        TA --> SIGNAL["Buy/Sell Signal Validation"]
    end
    
    BUY --> PBO["Place Buy Order"]
    SELL --> PSO["Place Sell Order"]
    BUYGRID --> PBO
    SELLGRID --> PSO
    
    SL --> DECISION["Trading Decision"]
    ATH --> DECISION
    CSM --> DECISION
    SIGNAL --> DECISION
    
    DECISION --> ACTION["Execute Trade Action"]
```

Sources: [README.md:34-59](), [config/default.json:96-158]()

## Trailing Trade Strategy Explained

The trailing trade strategy is designed to follow price movements, allowing the bot to buy at lower prices during downtrends and sell at higher prices during uptrends. This is achieved through the use of STOP-LOSS-LIMIT orders that are continuously adjusted as prices change.

### How Trailing Buy Works

When the price starts falling, the bot places a STOP-LOSS-LIMIT order at a certain percentage above the current price. If the price continues to fall, the bot cancels the previous order and places a new one at the adjusted price. This process continues until the price reverses and triggers the buy order.

```mermaid
sequenceDiagram
    participant Market as "Market Price"
    participant Bot as "Trading Bot"
    participant Binance as "Binance Exchange"
    
    Market->>Bot: Price falls to $100
    Bot->>Bot: Calculate stop price: $100 * 1.05 = $105
    Bot->>Bot: Calculate limit price: $100 * 1.051 = $105.1
    Bot->>Binance: Place STOP-LOSS-LIMIT buy order
    
    Market->>Bot: Price falls further to $95
    Bot->>Binance: Cancel previous order
    Bot->>Bot: Calculate new stop price: $95 * 1.05 = $99.75
    Bot->>Bot: Calculate new limit price: $95 * 1.051 = $99.845
    Bot->>Binance: Place new STOP-LOSS-LIMIT buy order
    
    Market->>Bot: Price rises to $100
    Binance->>Bot: Order executed at $99.845
    Bot->>Bot: Record last buy price as $99.845
```

Sources: [README.md:51-108](), [app/cronjob/trailingTrade/step/place-buy-order.js:39-341]()

### How Trailing Sell Works

Similarly, when the price rises above the sell trigger price (based on the last buy price), the bot places a STOP-LOSS-LIMIT order at a certain percentage below the current price. If the price continues to rise, the bot adjusts the order upward to capture a better selling price.

```mermaid
sequenceDiagram
    participant Market as "Market Price"
    participant Bot as "Trading Bot"
    participant Binance as "Binance Exchange"
    
    Note over Bot: Last buy price: $83.80
    Note over Bot: Sell trigger: 1.05 (5% profit)
    
    Market->>Bot: Price rises to $88
    Bot->>Bot: Check if $88 > $83.80 * 1.05 ($87.99)
    Bot->>Bot: Calculate stop price: $88 * 0.97 = $85.36
    Bot->>Bot: Calculate limit price: $88 * 0.969 = $85.272
    Bot->>Binance: Place STOP-LOSS-LIMIT sell order
    
    Market->>Bot: Price rises further to $90
    Bot->>Binance: Cancel previous order
    Bot->>Bot: Calculate new stop price: $90 * 0.97 = $87.30
    Bot->>Bot: Calculate new limit price: $90 * 0.969 = $87.21
    Bot->>Binance: Place new STOP-LOSS-LIMIT sell order
    
    Market->>Bot: Price falls to $87
    Binance->>Bot: Order executed at $87.21
```

Sources: [README.md:149-197](), [app/cronjob/trailingTradeHelper/common.js:285-318]()

## Grid Trading Implementation

Grid trading enhances the trailing trade strategy by allowing multiple buy and sell levels. This creates a grid of orders that can capture profits at different price points and average down during downtrends.

### Grid Trading Configuration

The bot supports configuring multiple grid levels for both buying and selling. Each grid level has its own trigger percentage, stop percentage, limit percentage, and purchase/sell amount.

```mermaid
graph TD
    subgraph "Buy Grid Configuration"
        B1["Grid 1: Trigger: 1%<br>Stop: 1.02%<br>Limit: 1.021%"]
        B2["Grid 2: Trigger: 0.8%<br>Stop: 1.03%<br>Limit: 1.031%"]
        B3["Grid 3: Trigger: 0.7%<br>Stop: 1.04%<br>Limit: 1.041%"]
        
        CurrentPrice["Current Price"] --> |"Falls to"|TriggerPrice["Trigger Price"]
        TriggerPrice --> |"Activates"|B1
        B1 --> |"Price continues to fall to<br>Last Buy Price * 0.8"|B2
        B2 --> |"Price continues to fall to<br>Last Buy Price * 0.7"|B3
    end
    
    subgraph "Sell Grid Configuration"
        S1["Grid 1: Trigger: 1.05%<br>Stop: 0.97%<br>Limit: 0.969%<br>Quantity: 50%"]
        S2["Grid 2: Trigger: 1.08%<br>Stop: 0.95%<br>Limit: 0.949%<br>Quantity: 100%"]
        
        LastBuyPrice["Last Buy Price"] --> |"Current price is 5% higher"|S1
        S1 --> |"After partial sell, price rises 8%<br>above Last Buy Price"|S2
    end
```

Sources: [README.md:56-70](), [README.md:157-165](), [config/default.json:113-157]()

### Buy Grid Strategy

The buy grid strategy allows for multiple entry points as the price falls, helping to average down the cost basis. Each grid is triggered when the price falls to a specific percentage below the previous entry point.

```mermaid
flowchart TD
    subgraph "Buy Grid Trading Process"
        Start["Monitor Price"] --> FirstBuy{First Grid?}
        
        FirstBuy -->|Yes| FLT["Monitor Lowest Price"]
        FirstBuy -->|No| MLP["Monitor Based on Last Buy Price"]
        
        FLT --> TP1["Current Price Reaches Lowest"]
        TP1 --> CP1{"ATH Restriction<br>Passed?"}
        CP1 -->|Yes| P1["Place STOP-LOSS-LIMIT Order"]
        CP1 -->|No| Start
        
        MLP --> TP2["Price Falls to Trigger Point<br>(e.g., 20% below last buy)"]
        TP2 --> P2["Place STOP-LOSS-LIMIT Order"]
        
        P1 --> EXE1["Order Executed"]
        P2 --> EXE2["Order Executed"]
        
        EXE1 --> CALC1["Record Last Buy Price"]
        EXE2 --> CALC2["Recalculate Last Buy Price<br>Based on Average"]
        
        CALC1 --> Start
        CALC2 --> Start
    end
```

Sources: [README.md:51-123](), [app/cronjob/trailingTrade/step/place-buy-order.js:39-341]()

### Sell Grid Strategy

The sell grid strategy enables partial profit-taking at different price levels. Each grid can be configured to sell a percentage of the total holding, allowing for incremental profit-taking as the price increases.

```mermaid
flowchart TD
    subgraph "Sell Grid Trading Process"
        Start["Monitor Price"] --> Check["Check if Current Price > Trigger Price"]
        
        Check --> Yes{"Above Trigger<br>(e.g., 5% profit)"}
        Yes -->|Yes| Place["Place STOP-LOSS-LIMIT<br>Sell Order"]
        Yes -->|No| Start
        
        Place --> PriceRise{"Price<br>Continues<br>Rising?"}
        PriceRise -->|Yes| Cancel["Cancel Previous Order"]
        PriceRise -->|No| Execute["Order Executed"]
        
        Cancel --> NewOrder["Place New Order<br>at Higher Price"]
        NewOrder --> PriceRise
        
        Execute --> PartialSell{"Partial Sell<br>Completed?"}
        PartialSell -->|Yes| NextGrid["Monitor Next Grid<br>Trigger Price"]
        PartialSell -->|No| RemoveBuy["Remove Last Buy Price"]
        
        NextGrid --> Start
        RemoveBuy --> Start
    end
```

Sources: [README.md:149-197](), [app/cronjob/trailingTradeHelper/common.js:319-330]()

## Detailed Buy Order Process

The buy order process involves several steps from determining the action to placing the actual order on the exchange.

```mermaid
flowchart TD
    Start["Determine Action"] --> BuyAction{"Action = Buy?"}
    BuyAction -->|No| End["Skip Buy Process"]
    BuyAction -->|Yes| OpenOrders{"Open Orders Exist?"}
    
    OpenOrders -->|Yes| End
    OpenOrders -->|No| GridTrade{"Current Grid<br>Trade Defined?"}
    
    GridTrade -->|No| End
    GridTrade -->|Yes| TVCheck{"TradingView<br>Check Passed?"}
    
    TVCheck -->|No| QueueAction["Queue Buy Action<br>Check Later"]
    TVCheck -->|Yes| Params["Get Purchase Params:<br>- Min/Max Amount<br>- Stop/Limit Percentages"]
    
    QueueAction --> End
    
    Params --> Balance{"Sufficient<br>Balance?"}
    Balance -->|No| End
    Balance -->|Yes| Calculate["Calculate:<br>- Stop Price<br>- Limit Price<br>- Order Quantity"]
    
    Calculate --> OrderAmount{"Order Amount ><br>Minimum Notional?"}
    OrderAmount -->|No| End
    OrderAmount -->|Yes| TradingEnabled{"Trading<br>Enabled?"}
    
    TradingEnabled -->|No| End
    TradingEnabled -->|Yes| APILimit{"API Limit<br>Exceeded?"}
    
    APILimit -->|Yes| End
    APILimit -->|No| PlaceOrder["Place STOP-LOSS-LIMIT<br>Buy Order"]
    
    PlaceOrder --> SaveOrder["Save Grid Trade Order<br>Information"]
    SaveOrder --> UpdateStats["Update Order Stats"]
    UpdateStats --> RefreshInfo["Refresh Orders &<br>Account Info"]
    RefreshInfo --> End
```

Sources: [app/cronjob/trailingTrade/step/place-buy-order.js:39-341](), [app/cronjob/trailingTradeHelper/common.js:636-675]()

The calculation of buy orders involves determining the order quantity based on available balance and the configured limit price, while ensuring the order meets exchange requirements:

1. Calculate the stop price: `currentPrice * stopPercentage`
2. Calculate the limit price: `currentPrice * limitPercentage`
3. Calculate order quantity: `availableBalance / limitPrice`
4. Adjust for commission: `orderQuantity - (orderQuantity * 0.1/100)`
5. Verify the order meets the minimum notional value: `orderQuantity * limitPrice >= minNotional`

Sources: [app/cronjob/trailingTrade/step/place-buy-order.js:166-214]()

## Detailed Sell Order Process

The sell process is triggered when the current price exceeds the trigger price calculated from the last buy price. Similar to the buy process, it involves checking several conditions before placing the actual sell order.

### Sell Order Calculation

When placing a sell order, the bot:

1. Calculates the trigger price: `lastBuyPrice * triggerPercentage`
2. Verifies the current price is above the trigger price 
3. Calculates the stop price: `currentPrice * stopPercentage`
4. Calculates the limit price: `currentPrice * limitPercentage`
5. Determines the quantity to sell based on `quantityPercentage` setting

### Conservative Sell Mode

The conservative sell mode is a feature that reduces the sell trigger price as the grid gets deeper. This allows securing smaller profits in bear market conditions rather than waiting for higher gains that may not be reached.

```mermaid
flowchart TD
    subgraph "Conservative Sell Mode"
        Start["Monitor Sell Signal"] --> Check{"Conservative<br>Mode Enabled?"}
        
        Check -->|No| Normal["Use Standard<br>Trigger Percentage"]
        Check -->|Yes| GridCount{"Multiple Buy<br>Grids Executed?"}
        
        GridCount -->|No| Normal
        GridCount -->|Yes| Reduce["Reduce Trigger Percentage<br>Based on Factor"]
        
        Reduce --> NewTrigger["Calculate New<br>Trigger Price"]
        Normal --> StandardTrigger["Use Configured<br>Trigger Price"]
        
        NewTrigger --> PlaceOrder["Place Sell Order<br>at Conservative Price"]
        StandardTrigger --> PlaceStandard["Place Sell Order<br>at Standard Price"]
    end
```

Sources: [config/custom-environment-variables.json:280-290](), [CHANGELOG.md:32-32]()

## Risk Management Features

The bot includes several risk management features to protect against excessive losses and optimize trading performance.

### Stop-Loss Feature

The stop-loss feature allows the bot to automatically sell a position if the price falls below a certain threshold (defined as a percentage of the last buy price).

```mermaid
flowchart TD
    subgraph "Stop-Loss Implementation"
        Start["Monitor Price"] --> Enabled{"Stop-Loss<br>Enabled?"}
        
        Enabled -->|No| Continue["Continue<br>Normal Trading"]
        Enabled -->|Yes| Check["Check Current Price<br>vs Last Buy Price"]
        
        Check --> Threshold{"Price Below<br>Max Loss %?"}
        Threshold -->|No| Continue
        Threshold -->|Yes| Execute["Execute Stop-Loss<br>Order"]
        
        Execute --> OrderType{"Order<br>Type?"}
        OrderType -->|Market| Market["Place Market Order<br>for Immediate Execution"]
        OrderType -->|Limit| Limit["Place Limit Order<br>at Current Price"]
        
        Market --> Disable["Disable Buy for<br>Configured Period"]
        Limit --> Disable
        
        Disable --> Log["Log Stop-Loss<br>Execution"]
        Log --> Continue
    end
```

Sources: [config/default.json:148-153](), [README.md:254-254]()

### ATH (All-Time High) Restriction

The ATH restriction prevents the bot from buying when the current price is too close to the all-time high, reducing the risk of buying at peak prices.

```mermaid
flowchart TD
    subgraph "ATH Restriction"
        Start["Get Candle Data"] --> Enabled{"ATH Restriction<br>Enabled?"}
        
        Enabled -->|No| Allow["Allow Buy Decision"]
        Enabled -->|Yes| Calculate["Calculate ATH from<br>Historical Candles"]
        
        Calculate --> Restrict["Calculate Restriction<br>Price = ATH * restrictionPercentage"]
        Restrict --> Compare{"Current Price ><br>Restriction Price?"}
        
        Compare -->|Yes| Block["Block Buy Decision"]
        Compare -->|No| Allow
    end
```

Sources: [config/default.json:128-135](), [README.md:255-255](), [CHANGELOG.md:213-214]()

## TradingView Integration

The bot can integrate with TradingView technical analysis to validate buy and sell signals, providing an additional layer of decision-making.

```mermaid
flowchart TD
    subgraph "TradingView Integration"
        Start["Trading Decision"] --> Enabled{"TradingView<br>Integration Enabled?"}
        
        Enabled -->|No| Continue["Continue with<br>Standard Decision"]
        Enabled -->|Yes| Request["Request Technical Analysis<br>from TradingView"]
        
        Request --> Received{"Analysis<br>Received?"}
        Received -->|No| CheckExpiry["Check Expiry<br>Configuration"]
        Received -->|Yes| CheckTime{"Analysis within<br>useOnlyWithin Period?"}
        
        CheckExpiry --> ExpAction{"If Expires<br>Action?"}
        ExpAction -->|Ignore| Continue
        ExpAction -->|"Do Not Buy"| Block["Block Buy Decision"]
        
        CheckTime -->|No| CheckExpiry
        CheckTime -->|Yes| Analyze["Analyze TradingView<br>Recommendation"]
        
        Analyze --> BuyAction{"Buy?"}
        BuyAction -->|Yes| CheckConfig{"Configuration<br>Allows Buy?"}
        BuyAction -->|No| SellAction{"Sell?"}
        
        CheckConfig -->|Yes| Continue
        CheckConfig -->|No| Block
        
        SellAction -->|Yes| CheckSellConfig{"Configuration<br>Allows Sell?"}
        SellAction -->|No| Continue
        
        CheckSellConfig -->|Yes| ForceSell["Force Sell if<br>Configured"]
        CheckSellConfig -->|No| Continue
        
        ForceSell --> Continue
    end
```

Sources: [config/default.json:84-104](), [README.md:257-257](), [app/cronjob/trailingTrade/step/place-buy-order.js:86-104]()

### TradingView Configuration Options

The bot allows configuring how TradingView recommendations affect trading decisions:

1. **Multiple Intervals**: Configure different time intervals (e.g., 5m, 15m, 1h)
2. **Buy Conditions**: Configure when to buy based on TradingView recommendations
   - When Strong Buy
   - When Buy
3. **Sell Conditions**: Configure when to sell based on TradingView recommendations
4. **Validity Period**: Define how long TradingView data is considered valid
5. **Expiry Action**: Define what to do when TradingView data expires

Sources: [config/default.json:84-104](), [config/custom-environment-variables.json:181-196](), [CHANGELOG.md:11-11]()

## Summary

The Binance Trading Bot implements a sophisticated combination of trailing trade and grid trading strategies, enhanced with risk management features and optional TradingView integration. This provides a flexible and customizable trading system that can adapt to different market conditions.

Key components of the trading strategy include:

1. **Trailing buy/sell orders**: Dynamically adjusting orders to follow price movements
2. **Grid trading**: Multiple entry and exit points to capitalize on volatility
3. **Risk management**: Stop-loss, ATH restriction, and conservative sell mode
4. **TradingView integration**: Technical analysis validation for trade decisions

These strategies work together to automate trading decisions while allowing for extensive customization to suit individual trading preferences and risk tolerance.

Sources: [README.md:34-248](), [config/default.json:60-167]()

---


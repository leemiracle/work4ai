<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 4 Quoting Engine · fetched 2026-11-12 -->

# Quoting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/fair-value.ts](src/service/fair-value.ts)
- [src/service/quoter.ts](src/service/quoter.ts)
- [src/service/quoting-engine.ts](src/service/quoting-engine.ts)
- [src/service/utils.ts](src/service/utils.ts)

</details>



## Purpose and Scope

The Quoting Engine is a core component of the Tribeca cryptocurrency market making bot. It is responsible for calculating and generating price quotes for both buy (bid) and sell (ask) sides of the market. The engine takes market data, fair values, position information, and configurable parameters as inputs to produce optimal quotes that maximize profit while managing risk according to configured strategies.

This document focuses on the Quoting Engine's architecture, quote generation process, and integration with other system components. For information about Fair Value calculation, see [Fair Value Calculation](#4.1), and for information about Trade Safety mechanisms, see [Trade Safety](#4.2).

Sources: [src/service/quoting-engine.ts:36-220]()

## Architecture Overview

The Quoting Engine sits at the heart of Tribeca's trading logic, consuming data from multiple sources and producing quotes that drive the trading strategy.

```mermaid
flowchart TD
    subgraph "Inputs"
        FM["MarketFiltration"]
        FVE["FairValueEngine"]
        QP["QuotingParameters"]
        EWMA["EWMA Calculator"]
        TBP["TargetBasePositionManager"]
        SC["SafetyCalculator"]
    end

    subgraph "Quoting Engine"
        QE["QuotingEngine"]
        QSR["QuotingStyleRegistry"]
        QC["Quote Computation"]
    end

    subgraph "Output"
        QB["QuotePublisher"]
    end

    FM -->|"FilteredMarket"| QE
    FVE -->|"FairValue"| QE
    QP -->|"Parameters"| QE
    EWMA -->|"Moving Averages"| QE
    TBP -->|"Position Targets"| QE
    SC -->|"Safety Limits"| QE

    QE -->|"Quote Request"| QSR
    QSR -->|"Style-specific Quote"| QC
    QC -->|"Adjusted Quote"| QE
    QE -->|"TwoSidedQuote"| QB
```

The Quoting Engine receives filtered market data, fair values, and various parameters as input, and produces quotes that are published to the rest of the system. The engine uses different quoting styles based on the configured parameters, and adjusts quotes based on position management rules, safety checks, and other factors.

Sources: [src/service/quoting-engine.ts:52-76]()

## Core Components

### QuotingEngine Class

The `QuotingEngine` class is the main implementation of the quoting engine. It handles the quote generation logic, adjusts quotes based on various factors, and publishes the resulting quotes.

```mermaid
classDiagram
    class QuotingEngine {
        +QuoteChanged: Evt<TwoSidedQuote>
        -_latest: TwoSidedQuote
        +latestQuote: TwoSidedQuote
        +recalcQuote(t: Date)
        -computeQuote(filteredMkt, fv)
        -quotesAreSame(newQ, prevTwoSided, side)
    }

    class QuotingStyleRegistry {
        +Get(mode): QuotingStyle
    }

    class QuoteInput {
        +market: Market
        +fv: FairValue
        +params: QuotingParameters
        +minTick: number
    }

    QuotingEngine --> QuotingStyleRegistry: uses
    QuotingEngine --> QuoteInput: creates
```

The `QuotingEngine` interacts with multiple components:

- **QuotingStyleRegistry**: Provides access to different quoting strategies
- **MarketFiltration**: Supplies filtered market data
- **FairValueEngine**: Provides fair value calculations
- **QuotingParametersRepository**: Supplies configurable parameters
- **PositionManagement**: Provides position targets
- **SafetyCalculator**: Supplies safety constraints

Sources: [src/service/quoting-engine.ts:36-76](), [src/service/quoting-engine.ts:165-190]()

### Quoter Classes

The `Quoter` and `ExchangeQuoter` classes handle the translation of generated quotes into actual orders sent to exchanges.

```mermaid
classDiagram
    class Quoter {
        -_bidQuoter: ExchangeQuoter
        -_askQuoter: ExchangeQuoter
        +updateQuote(q, side)
        +cancelQuote(s)
        +quotesSent(s)
    }

    class ExchangeQuoter {
        -_activeQuote: QuoteOrder
        -_exchange: Exchange
        +quotesSent: QuoteOrder[]
        +updateQuote(q)
        +cancelQuote(t)
        -handleOrderUpdate(o)
        -modify(q)
        -start(q)
        -stop(t)
    }

    class QuoteOrder {
        +quote: Quote
        +orderId: string
    }

    Quoter --> ExchangeQuoter: contains
    ExchangeQuoter --> QuoteOrder: manages
```

The `Quoter` class manages separate quoters for the bid and ask sides, while `ExchangeQuoter` handles the actual interaction with the order broker to place and manage orders that represent the quotes.

Sources: [src/service/quoter.ts:17-53](), [src/service/quoter.ts:56-130]()

## Quote Generation Process

The quote generation process is a core function of the Quoting Engine and follows these steps:

```mermaid
sequenceDiagram
    participant External as "External Events"
    participant QE as "QuotingEngine"
    participant FVE as "FairValueEngine"
    participant MF as "MarketFiltration"
    participant QSR as "QuotingStyleRegistry"
    participant QB as "QuotePublisher"

    External->>QE: Trigger Quote Recalculation
    QE->>FVE: Get Latest FairValue
    QE->>MF: Get Latest FilteredMarket
    QE->>QE: computeQuote(filteredMkt, fv)
    QE->>QSR: Get(mode).GenerateQuote(input)
    QE->>QE: Apply EWMA Protection
    QE->>QE: Apply Position Management
    QE->>QE: Apply Safety Constraints
    QE->>QE: Round Prices and Sizes
    QE->>QE: Apply Flickering Prevention
    QE->>QB: Publish Quote
```

The quote generation process is triggered by various events:
1. Market data changes
2. Parameter changes
3. Order execution
4. EWMA updates
5. Target position changes
6. Safety value changes
7. Regular time intervals

The engine then retrieves the latest fair value and filtered market data, computes a quote using the appropriate quoting style, and applies various adjustments before publishing the result.

Sources: [src/service/quoting-engine.ts:165-190](), [src/service/quoting-engine.ts:65-75]()

## Quote Calculation Logic

The `computeQuote` method in the `QuotingEngine` class implements the core quote calculation logic:

1. **Base Quote Generation**: Obtain a basic quote from the appropriate quoting style based on the configured mode
2. **EWMA Protection**: Adjust quotes based on exponentially weighted moving averages if enabled
3. **Position Management**: Modify quotes based on current position relative to target
4. **Safety Constraints**: Apply trade safety limits
5. **PingPong Mode Adjustment**: Special handling for PingPong quoting mode
6. **Price Rounding**: Ensure prices conform to exchange tick size
7. **Size Rounding**: Ensure sizes meet minimum requirements

```mermaid
flowchart TD
    A["Start Quote Computation"] --> B["Get Quoting Style from Registry"]
    B --> C["Generate Base Quote"]
    C --> D["Apply EWMA Protection?"]
    D -- "Yes" --> E["Adjust Prices Based on EWMA"]
    D -- "No" --> F["Check Position vs Target"]
    E --> F
    F -- "Below Target" --> G["Null Ask Quote\nPossibly Increase Bid Size"]
    F -- "Above Target" --> H["Null Bid Quote\nPossibly Increase Ask Size"]
    F -- "Within Range" --> I["Apply Safety Constraints"]
    G --> I
    H --> I
    I --> J["Apply PingPong Adjustments if Needed"]
    J --> K["Round Prices and Sizes"]
    K --> L["Return Final Quote"]
```

This calculation process ensures that quotes are optimized for the current market conditions while respecting position limits, safety constraints, and exchange requirements.

Sources: [src/service/quoting-engine.ts:78-163]()

## Position Management in Quoting

The Quoting Engine adjusts quotes based on the current position relative to the target position:

1. When the current position is below the target position (minus a divergence tolerance):
   - The ask side quote is nullified (no selling)
   - If aggressive position rebalancing is enabled, the bid size is increased

2. When the current position is above the target position (plus a divergence tolerance):
   - The bid side quote is nullified (no buying)
   - If aggressive position rebalancing is enabled, the ask size is increased

This mechanism helps maintain the desired inventory level for the trading strategy.

Sources: [src/service/quoting-engine.ts:97-119]()

## Safety Constraints

The Quoting Engine applies safety constraints to prevent excessive trading:

1. The engine retrieves safety values from the SafetyCalculator
2. If trades per minute on the sell side exceeds the configured limit, the ask quote is nullified
3. If trades per minute on the buy side exceeds the configured limit, the bid quote is nullified

These constraints help prevent the system from trading too aggressively in rapidly changing market conditions.

Sources: [src/service/quoting-engine.ts:121-140]()

## Quote Execution

Once the Quoting Engine has generated a quote, it must be translated into actual orders on the exchange. This is handled by the `Quoter` and `ExchangeQuoter` classes.

The process follows these steps:

```mermaid
sequenceDiagram
    participant QE as "QuotingEngine"
    participant Q as "Quoter"
    participant EQ as "ExchangeQuoter"
    participant OB as "OrderBroker"
    
    QE->>Q: updateQuote(quote, side)
    Q->>EQ: updateQuote(quote)
    
    alt Has Active Quote
        EQ->>EQ: modify(quote)
        EQ->>EQ: stop(time)
        EQ->>OB: cancelOrder(orderId)
        EQ->>EQ: start(quote)
        EQ->>OB: sendOrder(newOrder)
    else No Active Quote
        EQ->>EQ: start(quote)
        EQ->>OB: sendOrder(newOrder)
    end
    
    OB-->>EQ: OrderUpdate events
    EQ->>EQ: handleOrderUpdate(report)
```

The `Quoter` class maintains separate quoters for the bid and ask sides, and the `ExchangeQuoter` class handles the actual interaction with the order broker to place and manage orders that represent the quotes.

Sources: [src/service/quoter.ts:17-53](), [src/service/quoter.ts:56-130]()

## Quote Change Detection

The Quoting Engine implements logic to detect meaningful changes in quotes and prevent unnecessary updates:

1. **Price Threshold**: Changes smaller than the minimum tick increment are ignored
2. **Size Threshold**: Size changes smaller than 0.001 are ignored
3. **Flickering Prevention**: Quotes that "widen" (worse prices) within 300ms of the previous quote are ignored

This ensures that only significant quote changes trigger updates to the exchange, reducing unnecessary network traffic and potential exchange fees.

Sources: [src/service/quoting-engine.ts:192-219](), [src/service/quoting-engine.ts:222-243]()

## Integration with Other Components

The Quoting Engine integrates with several other system components:

| Component | Interaction |
|-----------|-------------|
| **MarketFiltration** | Provides filtered market data for quote calculation |
| **FairValueEngine** | Supplies fair value calculations that serve as the basis for quotes |
| **QuotingParametersRepository** | Provides configurable parameters that control quoting behavior |
| **OrderBroker** | Executes the generated quotes as actual orders |
| **PositionBroker** | Provides current position information for position management |
| **SafetyCalculator** | Supplies safety constraints to prevent excessive trading |
| **TargetPositionManager** | Provides position targets for position management |
| **EWMA Calculator** | Supplies moving averages for EWMA protection |

The engine subscribes to events from these components to trigger recalculation of quotes when relevant data changes.

Sources: [src/service/quoting-engine.ts:52-76](), [src/service/quoting-engine.ts:65-75]()

## Summary

The Quoting Engine is a central component of the Tribeca market making system, responsible for generating optimal quotes based on market conditions, fair values, position targets, and various constraints. It implements sophisticated logic for quote calculation, position management, safety enforcement, and change detection to optimize the market making strategy. The engine integrates with multiple system components to create a comprehensive market making solution.

---


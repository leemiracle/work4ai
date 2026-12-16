<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 8 Backtesting · fetched 2026-11-12 -->

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/backtest.ts](src/service/backtest.ts)

</details>



## Introduction

The backtesting system in Tribeca allows traders to evaluate trading strategies using historical market data without risking actual funds. This page documents the architecture and components of the backtesting functionality, explaining how it simulates market conditions, order execution, and position management to provide realistic performance metrics for strategy evaluation.

For information about the actual trading execution, see [Core Trading Service](#2.1) and [Quoting Engine](#4).

Sources: [src/service/backtest.ts:1-406]()

## Backtesting Architecture

The backtesting system in Tribeca simulates the entire trading environment, including market data feeds, order execution, and time progression. It replaces the live exchange gateways with simulated versions that process historical data and simulate order matching.

```mermaid
flowchart TD
    subgraph "Backtesting Components"
        BTP["BacktestTimeProvider"]
        BGW["BacktestGateway"]
        BGD["BacktestGatewayDetails"]
        BE["BacktestExchange"]
        BP["BacktestParameters"]
        BPR["BacktestPersister"]
    end
    
    subgraph "Interfaces"
        TP["IBacktestingTimeProvider"]
        IMDG["IMarketDataGateway"]
        IOEG["IOrderEntryGateway"]
        IPG["IPositionGateway"]
        IEDG["IExchangeDetailsGateway"]
    end
    
    subgraph "Trading System"
        QE["QuotingEngine"]
        FVE["FairValueEngine"]
        TB["Trading Broker"]
    end
    
    MD["Historical Market Data"] --> BGW
    BP --> BE
    
    BTP -.implements.-> TP
    BGW -.implements.-> IMDG
    BGW -.implements.-> IOEG
    BGW -.implements.-> IPG
    BGD -.implements.-> IEDG
    
    BE -->|combines| BGW
    BE -->|combines| BGD
    
    QE --> TB
    FVE --> QE
    TB --> BE
    
    BE -->|provides time simulation| BTP
```

Sources: [src/service/backtest.ts:33-322]()

## Time Simulation

The backtesting system uses a specialized time provider (`BacktestTimeProvider`) that simulates the passage of time. This allows the trading algorithms to operate in a controlled environment where time can be advanced as needed to process historical data.

```mermaid
sequenceDiagram
    participant BD as "Backtest Driver"
    participant BTP as "BacktestTimeProvider"
    participant BGW as "BacktestGateway"
    participant TS as "Trading System"
    
    BD->>BTP: create(startTime, endTime)
    loop For each historical data point
        BD->>BTP: scrollTimeTo(dataPointTime)
        BTP->>BTP: process immediates
        BTP->>BTP: process due timeouts
        BTP->>BGW: process market data
        BGW->>TS: trigger market data events
        TS->>BGW: send orders
        BGW->>BGW: match orders against market data
        BGW->>TS: trigger order updates
    end
```

The `BacktestTimeProvider` implements methods like `setTimeout`, `setInterval`, and `setImmediate` that mimic their standard JavaScript counterparts but operate in simulated time. When `scrollTimeTo()` is called, the provider executes any scheduled actions that would have occurred by that time.

Sources: [src/service/backtest.ts:33-81]()

## Market Simulation

The `BacktestGateway` simulates an exchange by:

1. Processing historical market data
2. Simulating order execution by matching against historical data
3. Tracking positions and holdings
4. Generating appropriate events for the trading system

### Order Matching Simulation

```mermaid
flowchart TD
    subgraph "Order Matching Process"
        MD["Market Data Input"]
        MT["Market Trade Input"]
        
        OM["tryToMatch()"]
        
        OB["Open Bid Orders"]
        OA["Open Ask Orders"]
        
        MD -->|for each market update| OM
        MT -->|for each trade| OM
        
        OB -->|orders to match| OM
        OA -->|orders to match| OM
        
        OM -->|unmatched orders| OB
        OM -->|unmatched orders| OA
        
        OM -->|order updates| OU["OrderUpdate Events"]
        OM -->|position changes| PC["Position Calculation"]
    end
```

The simulated order matching:
- Compares open orders against incoming market data
- Executes trades when price conditions are met
- Updates positions and generates order status updates
- Simulates partial fills when appropriate

Sources: [src/service/backtest.ts:83-252](), [src/service/backtest.ts:158-203]()

## Position Management

The `BacktestGateway` tracks simulated positions in both base and quote currencies through the backtest process:

| Position Component | Description |
|-------------------|-------------|
| `_baseAmount` | Available base currency (e.g., BTC) |
| `_baseHeld` | Base currency reserved in open orders |
| `_quoteAmount` | Available quote currency (e.g., USD) |
| `_quoteHeld` | Quote currency reserved in open orders |

These values are updated when:
- Orders are placed (currency is moved from available to held)
- Orders are canceled (held currency is returned to available)
- Orders are executed (currency is exchanged based on the trade)

The `recomputePosition()` method periodically triggers position updates to the trading system.

Sources: [src/service/backtest.ts:212-216](), [src/service/backtest.ts:218-219]()

## Backtest Configuration

Backtests are configured using `BacktestParameters`:

```mermaid
classDiagram
    class BacktestParameters {
        +startingBasePosition: number
        +startingQuotePosition: number
        +quotingParameters: QuotingParameters
        +id: string
    }
    
    class QuotingParameters {
        +mode: QuotingMode
        +fvModel: FairValueModel
        +width: number
        +size: number
        ... (other strategy parameters)
    }
    
    BacktestParameters --> QuotingParameters
```

The parameters define:
- Starting positions in base and quote currencies
- Strategy parameters via `quotingParameters`
- A unique identifier for the backtest run

Sources: [src/service/backtest.ts:278-283]()

## Backtest Execution Flow

```mermaid
flowchart TB
    subgraph "Backtest Execution"
        direction TB
        
        HD["Load Historical Data"] --> BP["Configure Backtest Parameters"]
        BP --> BE["Create BacktestExchange"]
        BE --> BTP["Create BacktestTimeProvider"]
        BE --> BGW["Create BacktestGateway"]
        
        BGW --> Run["Run Backtest"]
        Run --> Process["Process All Historical Data Points"]
        Process --> Results["Collect Results"]
    end
    
    subgraph "For Each Data Point"
        direction TB
        
        ST["Scroll Time to Data Point Time"] --> PMD["Process Market Data/Trades"] 
        PMD --> MO["Match Orders"]
        MO --> UP["Update Positions"]
    end
    
    Process --> "For Each Data Point"
```

During execution:
1. Historical data is loaded
2. A simulated exchange environment is created
3. The system processes each historical data point sequentially
4. Orders are matched against market data
5. Positions are updated
6. Results are collected

Sources: [src/service/backtest.ts:227-251]()

## Distributed Backtesting Server

Tribeca includes a dedicated server for running distributed backtests, allowing multiple parameter combinations to be evaluated in parallel.

```mermaid
flowchart TD
    subgraph "Backtest Server"
        EP["Express Server (Port 5001)"]
        
        Params["Load Parameter File"]
        Data["Load Market Data File"]
        
        EP -->|"/inputData" GET| ServeData["Serve Market Data"]
        EP -->|"/nextParameters" GET| ServeParams["Serve Next Parameter Set"]
        EP -->|"/result" POST| CollectResults["Collect & Save Results"]
        
        Params --> ServeParams
        Data --> ServeData
        CollectResults --> ResultFile["Results File"]
    end
    
    subgraph "Backtest Client 1"
        C1["Tribeca Backtest"]
    end
    
    subgraph "Backtest Client 2"
        C2["Tribeca Backtest"]
    end
    
    C1 -->|request data| ServeData
    C1 -->|request parameters| ServeParams
    C1 -->|submit results| CollectResults
    
    C2 -->|request data| ServeData
    C2 -->|request parameters| ServeParams
    C2 -->|submit results| CollectResults
```

### Server API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/inputData` | GET | Provides historical market data to clients |
| `/nextParameters` | GET | Serves the next parameter set for testing |
| `/result` | POST | Collects backtest results from clients |

The server tracks progress to allow resuming interrupted backtest batches and collects results in the specified result file.

Sources: [src/service/backtest.ts:329-402]()

## Persistence Simulation

The `BacktestPersister` class simulates data persistence during backtesting, implementing the same interfaces as the live system's persistence components. This allows the trading system to function normally while using pre-loaded historical data instead of database queries.

Sources: [src/service/backtest.ts:285-314]()

## Usage Example

To run a backtest:

1. Prepare historical market data file
2. Create a parameters file with strategy configurations to test
3. Start the backtest server with environment variables:
   - `MD_FILE`: path to market data file
   - `PARAM_FILE`: path to parameters file
   - `RESULT_FILE`: path to save results (optional)
   - `PROGRESS_FILE`: path to track progress (optional)
4. Connect backtest clients to the server to run tests
5. Analyze the collected results

Sources: [src/service/backtest.ts:329-402]()

---


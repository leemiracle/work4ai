<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · extra page Interest Rate Environment · fetched 2026-12-07 -->

# Interest Rate Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/interest_rate/__init__.py](market_gym/envs/interest_rate/__init__.py)
- [market_gym/envs/interest_rate/environment.py](market_gym/envs/interest_rate/environment.py)

</details>



This page documents the `YieldCrvEnv` class and related components that implement the interest rate futures trading environment within the market_gym framework. This environment specifically handles Brazilian DI1 (Depósito Interfinanceiro) interest rate futures contracts, providing market simulation capabilities for reinforcement learning agents.

For general environment concepts and the base `Env` class, see [Core Classes](#3.1). For the broader environment system architecture, see [Environment System](#3.2).

## Purpose and Architecture

The `YieldCrvEnv` class extends the base `Env` class to create a specialized environment for yield curve trading using Brazilian interest rate futures. It manages multiple instruments simultaneously, handles complex position management across the yield curve, and provides market-specific state representations and reward calculations.

```mermaid
graph TD
    subgraph "Environment Layer"
        YieldCrvEnv["YieldCrvEnv<br/>Main Interest Rate Environment"]
        BaseEnv["Env<br/>Base Environment Class"]
    end
    
    subgraph "Market Data Layer"
        FileMatching["BvmfFileMatching<br/>Order Book Processing"]
        OrderBooks["Order Book Objects<br/>Per Instrument"]
        PriceData["Settlement Prices<br/>l_pu, l_price_adj"]
    end
    
    subgraph "Agent Interface"
        StateRep["sense()<br/>Market State Representation"]
        RewardCalc["_update_agent_pnl()<br/>PnL & Reward Calculation"]
        PositionMgmt["_carry_position()<br/>Position Management"]
    end
    
    subgraph "Configuration Data"
        Instruments["l_instrument<br/>Contract Names"]
        Maturity["l_du<br/>Days to Maturity"]
        IQR["d_iqr<br/>Size Normalization"]
    end
    
    YieldCrvEnv --> BaseEnv
    YieldCrvEnv --> FileMatching
    FileMatching --> OrderBooks
    YieldCrvEnv --> StateRep
    YieldCrvEnv --> RewardCalc
    YieldCrvEnv --> PositionMgmt
    
    Instruments --> YieldCrvEnv
    Maturity --> YieldCrvEnv
    PriceData --> YieldCrvEnv
    IQR --> StateRep
    
    OrderBooks --> StateRep
    StateRep --> RewardCalc
```

Sources: [market_gym/envs/interest_rate/environment.py:65-97]()

## Initialization and Configuration

The `YieldCrvEnv` constructor accepts several key parameters that define the trading universe and market characteristics:

| Parameter | Type | Description |
|-----------|------|-------------|
| `l_fname` | list | Container zip files for simulation data |
| `l_instrument` | list | List of instrument symbols (e.g., 'DI1F19', 'DI1F21') |
| `s_main_intrument` | string | Primary trading instrument |
| `l_du` | list of lists | Days to maturity for each contract |
| `l_pu` | list | Settlement prices for position valuation |
| `l_price_adj` | list | Settlement rates for price adjustments |

The environment also sets up interquartile range (IQR) values for size normalization via the `set_iqr_of_size()` method, which provides market-specific scaling factors for order quantities.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Constructor["YieldCrvEnv.__init__()"]
        SuperInit["super().__init__()"]
        RewardSetup["reward_fun.set_func('pnl')"]
        IQRSetup["set_iqr_of_size()"]
    end
    
    Constructor --> SuperInit
    Constructor --> RewardSetup
    Constructor --> IQRSetup
    
    subgraph "Default IQR Values"
        IQRDict["d_iqr = {<br/>'DI1F25': 283.75,<br/>'DI1F20': 800.,<br/>'DI1F21': 995.,<br/>...}"]
    end
    
    IQRSetup --> IQRDict
```

Sources: [market_gym/envs/interest_rate/environment.py:70-111]()

## Market State Representation

The `sense()` method provides agents with a comprehensive view of the market state across all instruments in the yield curve. The state includes both raw market data and derived features calculated from order book statistics.

### State Components

The environment state returned by `sense()` contains the following key components:

| Component | Description | Data Type |
|-----------|-------------|-----------|
| `midPrice` | Mid prices for all instruments | dict[str, float] |
| `TOB` | Top of book (best bid/ask prices and quantities) | dict[str, dict] |
| `spread` | Bid-ask spreads in basis points | dict[str, float] |
| `OFI` | Order Flow Imbalance for each instrument | dict[str, float] |
| `dOFI` | Delta Order Flow Imbalance | dict[str, float] |
| `size` | Normalized order sizes | dict[str, dict] |
| `ratio` | Bid-ask quantity ratios | dict[str, dict] |
| `HighLow` | High-low price ranges | dict[str, float] |
| `deltaMid2` | Mid price changes | dict[str, float] |
| `agentOrders` | Agent's current best bid/ask prices | dict |

```mermaid
graph TD
    subgraph "Order Book Data Flow"
        OrderBook["Order Book Objects<br/>per Instrument"]
        BookStats["book_aux.stats<br/>Statistical Calculations"]
        Features["Market Features<br/>OFI, High/Low, Price Changes"]
    end
    
    subgraph "State Calculation"
        MidPrice["f_mid_aux = (best_ask + best_bid) / 2"]
        Spread["f_spread = (best_ask - best_bid) * 100"]
        SizeNorm["f_size = quantity / d_iqr[instrument]"]
        Ratio["f_ratio = (bid_qty - ask_qty) / (bid_qty + ask_qty)"]
    end
    
    subgraph "sense() Output"
        StateDict["Dictionary with:<br/>- midPrice<br/>- TOB<br/>- OFI<br/>- spread<br/>- size<br/>- ratio"]
    end
    
    OrderBook --> BookStats
    BookStats --> Features
    OrderBook --> MidPrice
    OrderBook --> Spread
    OrderBook --> SizeNorm
    OrderBook --> Ratio
    
    Features --> StateDict
    MidPrice --> StateDict
    Spread --> StateDict
    SizeNorm --> StateDict
    Ratio --> StateDict
```

Sources: [market_gym/envs/interest_rate/environment.py:193-280]()

## Position Management and PnL Calculation

The environment handles complex position management across multiple interest rate instruments with different maturities. The `_update_agent_pnl()` method calculates mark-to-market PnL using present value calculations specific to interest rate futures.

### PnL Calculation Formula

For each instrument, the PnL calculation follows these steps:

1. **Convert rates to present values**: `PV = 10^5 * (1 + rate/100)^(-days_to_maturity/252)`
2. **Calculate position PnL**: Sum of (quantity × present_value) for all positions  
3. **Apply transaction costs**: Subtract 0.80 per contract traded
4. **Mark-to-market**: Use settlement prices or current mid prices for valuation

```mermaid
graph TD
    subgraph "PnL Components"
        BidPnL["Bid Position PnL<br/>f_pu_bid * qBid"]
        AskPnL["Ask Position PnL<br/>f_pu_ask * qAsk"]
        PosPnL["Net Position PnL<br/>-Position * f_pu_mid"]
        Costs["Transaction Costs<br/>-f_qty * 0.80"]
    end
    
    subgraph "Present Value Calculation"
        RateConv["Rate → PV Conversion<br/>10^5 * (1+rate/100)^(-du/252)"]
        Settlement["Settlement Prices<br/>l_pu (if closing)"]
        MidPrice["Current Mid Price<br/>sense['midPrice']"]
    end
    
    subgraph "Final PnL"
        TotalPnL["state['Pnl'] = <br/>BidPnL - AskPnL + PosPnL - Costs"]
    end
    
    RateConv --> BidPnL
    RateConv --> AskPnL
    Settlement --> PosPnL
    MidPrice --> PosPnL
    
    BidPnL --> TotalPnL
    AskPnL --> TotalPnL
    PosPnL --> TotalPnL
    Costs --> TotalPnL
```

Sources: [market_gym/envs/interest_rate/environment.py:154-191]()

## Position Carrying and Session Management

The `_carry_position()` method handles position transitions between trading sessions, allowing agents to maintain positions across multiple episodes. This is crucial for multi-day strategies in interest rate markets.

The method calculates net positions for each instrument and prepares position data for the next episode:

```mermaid
graph LR
    subgraph "Position Calculation"
        CurrentPos["f_pos = qBid - qAsk"]
        InitialPos["+ d_initial_pos[instrument]['Q']"]
        NetPos["Net Position per Instrument"]
    end
    
    subgraph "Position Carrying"
        CarryCheck["if carry_pos and f_pos != 0"]
        PosDict["d_pos[instrument] = {<br/>'Q': f_pos,<br/>'P': f_price_adj}"]
        StateReset["Reset agent_states to zero"]
    end
    
    CurrentPos --> InitialPos
    InitialPos --> NetPos
    NetPos --> CarryCheck
    CarryCheck --> PosDict
    CarryCheck --> StateReset
```

Sources: [market_gym/envs/interest_rate/environment.py:112-143]()

## Trial Logging and Performance Tracking

The `log_trial()` method provides comprehensive logging of trading performance, including PnL statistics, position details, and learning parameters. The logging system tracks both training and testing phases with detailed metrics.

### Logged Metrics

| Metric Category | Components |
|----------------|------------|
| **PnL Statistics** | Final PnL, min/max PnL, Maximum Drawdown (MDD), first PnL |
| **Duration Stats** | Last, maximum, minimum, and average durations |
| **Trading Activity** | Total traded quantity, buy/sell breakdown |
| **Risk Metrics** | Position limits, spread settings, minimum time constraints |
| **Learning Params** | Alpha, gamma, epsilon, reward function, decay function |

The system outputs trial results to JSON files with structured data for analysis:

```mermaid
graph TD
    subgraph "Performance Calculation"
        PnLHist["d_info['pnl_hist']<br/>Historical PnL Values"]
        FilterOutliers["filterout_outliers()<br/>Remove Extreme Values"]
        MDDCalc["Maximum Drawdown<br/>max(running_max - current)"]
        Percentiles["Q1, Q3, Median<br/>PnL Percentiles"]
    end
    
    subgraph "Output Generation"
        JSONStruct["OrderedDict Structure"]
        FileWrite["results_{date}.json<br/>Append Mode"]
        TrialData["Environment Trial Storage<br/>d_trial_data"]
    end
    
    subgraph "Logged Elements"
        BasicInfo["Agent, File_Date, Reward, PnL"]
        TradeInfo["Position, Trades, Total_Traded"]
        LearningInfo["parameters: alpha, gamma, epsilon"]
        RiskInfo["Risk_Model, spread, min_time"]
    end
    
    PnLHist --> FilterOutliers
    FilterOutliers --> MDDCalc
    FilterOutliers --> Percentiles
    
    MDDCalc --> JSONStruct
    Percentiles --> JSONStruct
    BasicInfo --> JSONStruct
    TradeInfo --> JSONStruct
    LearningInfo --> JSONStruct
    RiskInfo --> JSONStruct
    
    JSONStruct --> FileWrite
    JSONStruct --> TrialData
```

Sources: [market_gym/envs/interest_rate/environment.py:282-411]()

## Integration with Order Matching System

The `YieldCrvEnv` integrates with the `BvmfFileMatching` system to process real market data from Brazilian futures exchange (B3/BVMF). The environment accesses order book objects through `self.order_matching.get_order_book_obj(s_instr)` to retrieve current market state for each instrument.

The integration provides:
- Real-time order book updates
- Trade execution simulation
- Market statistics calculation (OFI, price changes, volatility metrics)
- Historical data replay capabilities

Sources: [market_gym/envs/interest_rate/environment.py:18-23](), [market_gym/envs/interest_rate/environment.py:217-252]()

---


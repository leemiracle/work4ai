<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 8 Portfolio Management · fetched 2026-11-12 -->

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This document provides a high-level overview of PyBroker's portfolio management system, which handles order execution, position tracking, cash management, fee calculations, slippage models, and leverage accounting during strategy backtesting. The `Portfolio` class serves as the central orchestration engine for managing capital and positions.

For detailed technical implementations and deep dives, refer to the child pages:
- **Orders and Positions**: See [Orders and Positions](#8.1) for order types (market/limit/stop), position tracking (long/short), entries, FIFO accounting, and the trade lifecycle.
- **Stop Orders**: See [Stop Orders](#8.2) for the stop order system (`BAR`, `LOSS`, `PROFIT`, `TRAILING`), exit conditions, and limit prices.
- **Portfolio State Tracking**: See [Portfolio State Tracking](#8.3) for `PortfolioBar` and `PositionBar` snapshots, MAE/MFE tracking, and cash/equity calculations.
- **Fees and Slippage**: See [Fees and Slippage](#8.4) for fee calculation modes, `FeeInfo`, and slippage models (`FixedSlippageModel`, `VolumeSlippageModel`, `VolatilitySlippageModel`, `SlippageContext`).
- **Margin and Leverage**: See [Margin and Leverage](#8.5) for margin loans, buying power, interest accrual, and leverage-aware target share calculations.

Sources: [src/pybroker/portfolio.py:1-422]()

---

## Portfolio Core Architecture

The portfolio management system centers around the `Portfolio` class, which interacts with `Position`, `Entry`, `Order`, and `Trade` data structures to maintain accurate accounting throughout backtesting.

Title: "Portfolio Management Code Entity Architecture"
```mermaid
graph TB
    subgraph "Portfolio Engine"
        Portfolio["Portfolio"]
    end
    
    subgraph "Holdings & Queues"
        LongPositions["long_positions<br/>dict[str, Position]"]
        ShortPositions["short_positions<br/>dict[str, Position]"]
        Orders["orders<br/>deque[Order]"]
        Trades["trades<br/>deque[Trade]"]
    end
    
    subgraph "Position & Entry Components"
        Position["Position<br/>- symbol: str<br/>- shares: Decimal<br/>- type: str<br/>- entries: deque[Entry]"]
        Entry["Entry<br/>- id: int<br/>- shares: Decimal<br/>- price: Decimal<br/>- mae: Decimal<br/>- mfe: Decimal<br/>- stops: list[Stop]"]
        Stop["Stop<br/>- id: int<br/>- stop_type: StopType<br/>- percent: Decimal<br/>- points: Decimal<br/>- bars: int"]
    end

    Portfolio --> LongPositions
    Portfolio --> ShortPositions
    Portfolio --> Orders
    Portfolio --> Trades
    
    LongPositions --> Position
    ShortPositions --> Position
    Position --> Entry
    Entry --> Stop
```

Sources: [src/pybroker/portfolio.py:79-245](), [src/pybroker/portfolio.py:334-422]()

---

## Orders and Positions

PyBroker tracks long and short positions separately using FIFO (First-In-First-Out) accounting [src/pybroker/portfolio.py:152-180](). When buy or sell executions occur, the `Portfolio` class validates cash or margin constraints, creates `Order` records, and updates `Position` instances containing `Entry` objects [src/pybroker/portfolio.py:605-827]().

For detailed information on order creation, execution semantics, FIFO queue management, and the trade lifecycle, see [Orders and Positions](#8.1).

Sources: [src/pybroker/portfolio.py:152-245](), [src/pybroker/portfolio.py:605-827]()

---

## Stop Orders

Stop orders are attached directly to individual `Entry` objects [src/pybroker/portfolio.py:175]() and are evaluated on every bar via `Portfolio.check_stops()` [src/pybroker/portfolio.py:1131-1151](). PyBroker supports multiple stop types including time-based (`BAR`), absolute or percentage adverse price movement (`LOSS`), favorable price targets (`PROFIT`), and dynamic tracking (`TRAILING`).

Title: "Stop Order Evaluation Workflow"
```mermaid
graph TD
    CheckStops["Portfolio.check_stops()"]
    IterateEntries["Iterate Position Entries"]
    EvaluateStops["Evaluate Stop Conditions"]
    Triggered{"Stop Triggered?"}
    ExitPosition["Exit Position / Close Entry"]
    RecordTrade["Generate Trade Record"]
    
    CheckStops --> IterateEntries
    IterateEntries --> EvaluateStops
    EvaluateStops --> Triggered
    Triggered -->|Yes| ExitPosition
    Triggered -->|No| IterateEntries
    ExitPosition --> RecordTrade
```

For detailed specifications on stop triggers, limit fill prices, and per-bar recording, see [Stop Orders](#8.2).

Sources: [src/pybroker/portfolio.py:79-152](), [src/pybroker/portfolio.py:1131-1311]()

---

## Portfolio State Tracking

Throughout a backtest, the portfolio records historical performance and risk metrics via `PortfolioBar` and `PositionBar` snapshots [src/pybroker/portfolio.py:975-1065](). This includes tracking Maximum Adverse Excursion (MAE) and Maximum Favorable Excursion (MFE) for open entries, alongside cash, equity, market value, and unrealized profit-and-loss calculations.

For details on state snapshot generation, metric formulas, and MAE/MFE tracking, see [Portfolio State Tracking](#8.3).

Sources: [src/pybroker/portfolio.py:377-421](), [src/pybroker/portfolio.py:975-1065]()

---

## Fees and Slippage

Execution costs are managed via configurable fee modes (`FeeMode`) and fee amounts encapsulated in `FeeInfo` [src/pybroker/common.py:17-18](). Additionally, realistic execution prices can be modeled using pluggable slippage classes such as `FixedSlippageModel`, `VolumeSlippageModel`, and `VolatilitySlippageModel` accessed through `SlippageContext` [src/pybroker/slippage.py:101-107]().

For details on fee structures, calculation modes, and custom slippage implementations, see [Fees and Slippage](#8.4).

Sources: [src/pybroker/portfolio.py:350-375](), [src/pybroker/slippage.py:101-107]()

---

## Margin and Leverage

PyBroker supports margin trading, borrowing costs, buying power checks, and leverage-aware position sizing [src/pybroker/portfolio.py:350-422](). When trading with leverage exceeding 1.0, the portfolio calculates margin requirements for short and long positions, accruing interest and enforcing leverage limits during target share calculations.

For details on leverage mechanics, margin calculations, and buying power limits, see [Margin and Leverage](#8.5).

Sources: [src/pybroker/portfolio.py:350-422]()

---


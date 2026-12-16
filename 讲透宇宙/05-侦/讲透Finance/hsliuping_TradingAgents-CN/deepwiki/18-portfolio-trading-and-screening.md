<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 18 Portfolio, Trading and Screening · fetched 2026-11-12 -->

# Portfolio, Trading and Screening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/views/Portfolio/components/AccountCard.vue](frontend/src/views/Portfolio/components/AccountCard.vue)
- [frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue](frontend/src/views/Portfolio/components/AnalysisResultDialog.vue)
- [frontend/src/views/Portfolio/components/CurrencyAccount.vue](frontend/src/views/Portfolio/components/CurrencyAccount.vue)
- [frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue](frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/PositionChangesDialog.vue](frontend/src/views/Portfolio/components/PositionChangesDialog.vue)
- [frontend/src/views/Portfolio/components/PositionDetailsDialog.vue](frontend/src/views/Portfolio/components/PositionDetailsDialog.vue)
- [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue](frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue)
- [frontend/src/views/TradeReview/components/NewReviewDialog.vue](frontend/src/views/TradeReview/components/NewReviewDialog.vue)
- [frontend/src/views/TradeReview/components/PositionReviewDialog.vue](frontend/src/views/TradeReview/components/PositionReviewDialog.vue)

</details>



This page provides a high-level overview of the portfolio tracking, paper trading, trade review, and stock screening features in TradingAgents-CN. These capabilities allow users to manage capital accounts, track open positions and historical trades, perform multi-dimensional AI-driven trade reviews, and execute factor-based stock screening. 

As a parent page, this section introduces the core architectural components and routes to detailed child pages for deeper technical reference.

---

## Portfolio and Paper Trading

The portfolio and paper trading subsystem manages capital accounts across currencies (such as CNY for A-shares), maintains position snapshots, tracks position changes, and initiates agent-driven position and portfolio risk analyses [frontend/src/views/Portfolio/components/AccountCard.vue:1-18](), [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-40](). Users can initialize funds, execute deposits and withdrawals, view detailed operation histories, and run AI health checks on their portfolios [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue:1-42](), [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue:1-35]().

For detailed implementation of the paper trading API, account and position data models, position analysis agents, and Portfolio Vue dialog components, see [Portfolio and Paper Trading](#18.1).

### Portfolio Management Component Flow

```mermaid
graph TD
  subgraph "UserInterface"
    A["AccountCard"] --> B["CurrencyAccount"]
    C["PositionAnalysisDialog"] --> D["PositionAnalysisDetailDialog"]
    E["StockOperationHistoryDialog"] --> F["PositionChangesDialog"]
  end
  subgraph "APIClientSpace"
    B --> G["portfolioApi"]
    D --> G
    F --> G
  end
  G --> H["FastAPIBackendEndpoints"]
  
  style A fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:1px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style G fill:#fff,stroke:#333,stroke-width:1px
  style H fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `frontend/src/views/Portfolio/components/AccountCard.vue:1-18`, `frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-40`, `frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue:1-42`

---

## Trade Review

The trade review subsystem provides structured post-trade analysis across multiple evaluation dimensions: market timing, position sizing, emotional discipline, and return attribution [frontend/src/views/TradeReview/components/PositionReviewDialog.vue:1-38](). Users can select completed or active trades, link specific trading plans for execution consistency checks, and generate AI-driven review reports [frontend/src/views/TradeReview/components/NewReviewDialog.vue:1-20]().

For detailed coverage of `TradeReviewService`, specialized review agents, review managers, and TradeReview UI tables, see [Trade Review](#18.2).

### Trade Review Execution Flow

```mermaid
graph TD
  subgraph "FrontendViewSpace"
    A["NewReviewDialog"] --> B["PositionReviewDialog"]
  end
  subgraph "APIServiceSpace"
    B --> C["reviewApi"]
  end
  subgraph "BackendEngineSpace"
    C --> D["TradeReviewService"]
    D --> E["ReviewManagerV2"]
    E --> F["TimingAgent"]
    E --> G["PositionAgent"]
    E --> H["EmotionAgent"]
    E --> I["AttributionAgent"]
  end

  style A fill:#fff,stroke:#333,stroke-width:1px
  style B fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:1px
  style D fill:#fff,stroke:#333,stroke-width:1px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style F fill:#fff,stroke:#333,stroke-width:1px
  style G fill:#fff,stroke:#333,stroke-width:1px
  style H fill:#fff,stroke:#333,stroke-width:1px
  style I fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `frontend/src/views/TradeReview/components/PositionReviewDialog.vue:1-38`, `frontend/src/views/TradeReview/components/NewReviewDialog.vue:1-20`

---

## Stock Screening

Stock screening features enable users to filter equities and ETFs based on quantitative technical, fundamental, and custom factor expressions. The screening infrastructure integrates enhanced database services with factor registries to quickly narrow down investment universes.

For detailed information on enhanced/database screening services, factor registries, screening models, and the Screening user interface, see [Stock Screening](#18.3).

Sources: `core/` (conceptual reference)

---

## Backtesting and Valuation Deliverables

Quantitative validation is supported through dedicated backtesting modules and valuation model generators. These components allow strategies to be evaluated against historical market data and export structured Excel or specification deliverables for quantitative auditing.

For implementation details on core backtesting modules and valuation Excel/specification generators, see [Backtesting and Valuation Deliverables](#18.4).

Sources: `core/backtest/` (conceptual reference)

---


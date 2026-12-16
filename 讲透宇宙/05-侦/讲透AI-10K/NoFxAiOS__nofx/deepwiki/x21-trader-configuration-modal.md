<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Trader Configuration Modal · fetched 2026-11-19 -->

# Trader Configuration Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_trader.go](api/handler_trader.go)
- [api/strategy.go](api/strategy.go)
- [store/ai_model.go](store/ai_model.go)
- [store/strategy_schema_test.go](store/strategy_schema_test.go)
- [store/user.go](store/user.go)
- [web/src/components/trader/TraderConfigModal.tsx](web/src/components/trader/TraderConfigModal.tsx)
- [web/src/lib/launch/launch.test.ts](web/src/lib/launch/launch.test.ts)
- [web/src/lib/launch/launchAutopilot.test.ts](web/src/lib/launch/launchAutopilot.test.ts)
- [web/src/lib/launch/launchAutopilot.ts](web/src/lib/launch/launchAutopilot.ts)
- [web/src/lib/launch/preflight.ts](web/src/lib/launch/preflight.ts)
- [web/src/lib/launch/resolve.ts](web/src/lib/launch/resolve.ts)
- [web/src/lib/launch/types.ts](web/src/lib/launch/types.ts)

</details>



The Trader Configuration Modal is a React component that provides a comprehensive form interface for creating new AI traders and editing existing trader configurations. This modal serves as the primary user interface for configuring trader parameters including AI model selection, exchange account selection, strategy assignment, and trading parameters.

**Scope**: This document covers the modal's architecture, form structure, data flow, and integration with the trader management system. For the parent trader management interface, see [5.4.1 Traders Grid & Overview](). For the underlying exchange and AI model configuration systems, see [5.4.3 Exchange Configuration]() and [5.4.4 AI Model Configuration](). For strategy management, see [5.4.5 Strategy Configuration]().

---

## Component Architecture

The `TraderConfigModal` component is implemented as a controlled modal dialog that manages its own form state and communicates with the parent component through callback props. It operates in two modes: **create mode** for new traders and **edit mode** for modifying existing configurations.

### Component Props Interface

| Prop | Type | Purpose |
|------|------|---------|
| `isOpen` | `boolean` | Controls modal visibility |
| `onClose` | `() => void` | Callback to close the modal |
| `traderData` | `TraderConfigData \| null` | Pre-populated data for edit mode |
| `isEditMode` | `boolean` | Determines create vs. edit behavior |
| `availableModels` | `AIModel[]` | List of configured AI models |
| `availableExchanges` | `Exchange[]` | List of configured exchange accounts |
| `onSave` | `(data: CreateTraderRequest) => Promise<void>` | Callback to persist changes |

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:76-84](), [web/src/types/trader.ts:1-13]() (implied by imports in [web/src/components/trader/TraderConfigModal.tsx:2-8]())

### Component Hierarchy and Data Flow

```mermaid
graph TB
    AITradersPage["AITradersPage"]
    TraderConfigModal["TraderConfigModal"]
    FormState["formData: FormState"]
    StrategiesState["strategies: Strategy[]"]
    LoadingState["isSaving: boolean"]
    
    StrategyAPI["httpClient.get<br/>('/api/strategies')"]
    SaveCallback["onSave(saveData)"]
    
    AITradersPage -->|"Props: isOpen, onClose,<br/>traderData?, isEditMode, onSave"| TraderConfigModal
    
    TraderConfigModal -->|"useEffect on isOpen"| StrategyAPI
    StrategyAPI -->|"{ strategies: Strategy[] }"| StrategiesState
    
    TraderConfigModal -->|"User input events"| FormState
    
    FormState -->|"handleSave() transforms<br/>FormState → CreateTraderRequest"| SaveCallback
    
    LoadingState -.->|"Controls button state"| TraderConfigModal
```

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:96-105](), [web/src/components/trader/TraderConfigModal.tsx:109-141](), [web/src/components/trader/TraderConfigModal.tsx:172-193]()

---

## Form Structure and Sections

### Section 1: Basic Configuration

Captures fundamental trader identification and resource allocation:
- **Trader Name**: Text input mapped to `formData.trader_name`.
- **AI Model**: Selection from `availableModels`.
- **Exchange**: Selection from `availableExchanges`.

The exchange selection logic is enhanced by a conditional registration link configuration (`EXCHANGE_REGISTRATION_LINKS`) that provides referral URLs for major exchanges like Binance, OKX, and Hyperliquid.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:41-63](), [web/src/components/trader/TraderConfigModal.tsx:96-104]()

### Section 2: Strategy Selection

Users select from strategies fetched from the backend.
- **Auto-selection**: On initial load, the modal automatically selects the user's active strategy (`is_active`) or the first available strategy.
- **Strategy Preview**: When a strategy is selected, the modal identifies strategy metadata, such as `ai_config` or specific `risk_control` parameters, to inform the user.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:28-38](), [web/src/components/trader/TraderConfigModal.tsx:119-132]()

### Section 3: Trading Parameters

Configures runtime behavior and display settings:

| Parameter | Field Name | Description |
|-----------|-----------|-------------|
| **Margin Mode** | `is_cross_margin` | Toggle between Cross and Isolated margin. |
| **Scan Interval** | `scan_interval_minutes` | AI decision cycle frequency (Default 15 minutes). |
| **Competition** | `show_in_competition` | Controls visibility on the public leaderboard. |

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:65-74](), [web/src/components/trader/TraderConfigModal.tsx:103-104]()

---

## Data Flow and State Management

### Form State Type Definition

The modal maintains an internal `FormState` to track user input before submission:

```typescript
interface FormState {
  trader_id?: string
  trader_name: string
  ai_model: string
  exchange_id: string
  strategy_id: string
  is_cross_margin: boolean
  show_in_competition: boolean
  scan_interval_minutes: number
}
```

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:65-74]()

### Strategy Retrieval

Strategies are fetched from the `/api/strategies` endpoint. The backend handles default strategy creation for new users based on their language preference.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:112-114](), [api/strategy.go:102-147]()

---

## Backend Integration & Persistence

### Strategy Configuration Validation

Before a trader is created or a strategy is assigned, the backend validates the `StrategyConfig`. For instance, it checks if a `NofxOSAPIKey` is required for advanced indicators.

**Sources**: [api/strategy.go:22-36]()

### Competition and Equity Tracking

Traders configured with `show_in_competition: true` have their equity snapshots exposed via public endpoints. The system tracks `TotalEquity`, `AvailableBalance`, and `TotalPnL` over time to generate return curves.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CompFlag[""Show in Competition" Toggle"]
        PerfCurve["Performance Curve"]
    end
    
    subgraph "Code Entity Space"
        TraderField["store.Trader.ShowInCompetition"]
        EquityTable["store.EquitySnapshot (trader_equity_snapshots)"]
        API["handleEquityHistory (api/handler_competition.go)"]
    end
    
    CompFlag --> TraderField
    TraderField --> API
    API --> EquityTable
    EquityTable --> PerfCurve
```

**Sources**: [api/handler_competition.go:127-143](), [store/equity.go:16-27](), [api/handler_competition.go:158-166]()

---

## Visual Design Patterns

The modal uses the NOFX design system:
- **Select Components**: Custom `NofxSelect` for consistent styling across model, exchange, and strategy selection.
- **Short Names**: Utility function `getShortName` is used to clean up display names (e.g., removing prefixes from model IDs).
- **Referral Integration**: Links include a `hasReferral` badge to encourage users to use supported exchange accounts for better integration.

**Sources**: [web/src/components/trader/TraderConfigModal.tsx:20-20](), [web/src/components/trader/TraderConfigModal.tsx:23-26](), [web/src/components/trader/TraderConfigModal.tsx:41-63]()

---


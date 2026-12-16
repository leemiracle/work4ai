<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Traders Grid & Overview · fetched 2026-11-19 -->

# Traders Grid & Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [store/equity.go](store/equity.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [web/src/components/terminal/TerminalDashboard.tsx](web/src/components/terminal/TerminalDashboard.tsx)
- [web/src/components/trader/AITradersPage.tsx](web/src/components/trader/AITradersPage.tsx)
- [web/src/components/trader/AutopilotLaunchPanel.tsx](web/src/components/trader/AutopilotLaunchPanel.tsx)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)
- [web/src/components/trader/TraderLaunchGuestPage.tsx](web/src/components/trader/TraderLaunchGuestPage.tsx)
- [web/src/lib/api/traders.ts](web/src/lib/api/traders.ts)
- [web/src/lib/httpClient.ts](web/src/lib/httpClient.ts)
- [web/src/types/trading.ts](web/src/types/trading.ts)

</details>



## Purpose and Scope

This document covers the `AITradersPage` React component (`web/src/components/trader/AITradersPage.tsx`), which serves as the central management interface for viewing, configuring, and orchestrating AI trading agents in NOFX. Users configure AI models, exchange API keys, and manage trader instance lifecycles from this dashboard view.

Sources: [web/src/components/trader/AITradersPage.tsx:1-33]()

---

## Component Architecture

The `AITradersPage` component orchestrates several child subcomponents, including background wrappers, onboarding panels, configuration status grids, and trader listings. 

### Component Hierarchy Diagram

```mermaid
graph TB
    subgraph "React Components"
        AITradersPage["AITradersPage"]
        DeepVoidBackground["DeepVoidBackground"]
        AutopilotLaunchPanel["AutopilotLaunchPanel"]
        ConfigStatusGrid["ConfigStatusGrid"]
        TradersList["TradersList"]
        TraderConfigModal["TraderConfigModal"]
        ExchangeConfigModal["ExchangeConfigModal"]
        ModelConfigModal["ModelConfigModal"]
        TelegramConfigModal["TelegramConfigModal"]
    end

    AITradersPage --> DeepVoidBackground
    DeepVoidBackground --> AutopilotLaunchPanel
    DeepVoidBackground --> ConfigStatusGrid
    DeepVoidBackground --> TradersList
    
    AITradersPage --> TraderConfigModal
    AITradersPage --> ExchangeConfigModal
    AITradersPage --> ModelConfigModal
    AITradersPage --> TelegramConfigModal
```

Sources: [web/src/components/trader/AITradersPage.tsx:17-24](), [web/src/components/trader/AITradersPage.tsx:755-805]()

### Natural Language Space to Code Entity Space

The following diagram maps user-facing management actions to their concrete underlying TypeScript and Go code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserStart["Start/Stop Trader"]
        UserCreate["Create Trader Instance"]
        UserConfig["Check Model/Exchange Health"]
        UserList["View Trader Dashboard"]
    end

    subgraph "Code Entity Space"
        ApiStart["traderApi.startTrader / stopTrader<br/>web/src/lib/api/traders.ts"]
        ApiCreate["traderApi.createTrader<br/>web/src/lib/api/traders.ts"]
        ConfigGrid["ConfigStatusGrid<br/>web/src/components/trader/ConfigStatusGrid.tsx"]
        UseTraders["useSWR('traders', api.getTraders)<br/>web/src/components/trader/AITradersPage.tsx"]
    end

    UserStart --> ApiStart
    UserCreate --> ApiCreate
    UserConfig --> ConfigGrid
    UserList --> UseTraders
```

Sources: [web/src/components/trader/AITradersPage.tsx:128-134](), [web/src/components/trader/ConfigStatusGrid.tsx:41-55](), [web/src/lib/api/traders.ts:25-83]()

---

## Data Flow & State Management

The page manages data fetching using `useSWR` hooks with automated polling intervals alongside local React state variables for modal visibility and form editing.

### SWR Data Fetching Flow

```mermaid
graph LR
    Component["AITradersPage"]
    SWR["useSWR('traders')"]
    API["traderApi.getTraders()"]
    Backend["Gin /api/my-traders"]
    
    Component -->|"Mounts"| SWR
    SWR -->|"Initial fetch"| API
    API -->|"GET request"| Backend
    Backend -->|"TraderInfo[]"| API
    API -->|"data"| SWR
    SWR -->|"traders state"| Component
    
    SWR -.->|"refreshInterval: 5000ms"| API
```

Sources: [web/src/components/trader/AITradersPage.tsx:128-135](), [web/src/lib/api/traders.ts:26-33]()

### State Management Matrix

| State Variable | Type | Purpose | Refresh Strategy |
|---------------|------|---------|-----------------|
| `traders` | `TraderInfo[]` | User's active/inactive trader instances | SWR auto-refresh every 5s |
| `allModels` | `AIModel[]` | Configured AI model credentials | Manual via `loadConfigs()` |
| `allExchanges` | `Exchange[]` | Configured exchange API endpoints | Manual via `loadConfigs()` |
| `exchangeAccountStates` | `Record<string, ExchangeAccountState>` | Real-time balance and API health statuses | Manual via `loadConfigs()` |
| `visibleExchangeAddresses` | `Set<string>` | Wallet address redaction toggle per exchange | User interaction |
| `editingTrader` | `any` | Data payload for active configuration modal | Set on modal open |

Sources: [web/src/components/trader/AITradersPage.tsx:38-64]()

---

## UI Sections Breakdown

### Autopilot Launch Panel
The `AutopilotLaunchPanel` provides a streamlined initialization wizard allowing users to deploy autonomous trading instances using pre-configured AI models (such as Claw402) and perpetual exchanges.

Sources: [web/src/components/trader/AITradersPage.tsx:24](), [web/src/components/trader/AutopilotLaunchPanel.tsx:79-110]()

### AI Models & Exchanges Grid
The `ConfigStatusGrid` displays active model and exchange connections. It aggregates usage counts indicating how many running traders rely on each provider configuration.

| Element | Logic / Data Source | File Reference |
|---------|-------------------|----------------|
| **Model Usage** | `getModelUsageInfo(modelId)` | [web/src/components/trader/AITradersPage.tsx:176-181]() |
| **Exchange Usage** | `getExchangeUsageInfo(exchangeId)` | [web/src/components/trader/AITradersPage.tsx:183-189]() |
| **Exchange Status** | `getExchangeStateMeta(state)` | [web/src/components/trader/ConfigStatusGrid.tsx:56-96]() |

Sources: [web/src/components/trader/ConfigStatusGrid.tsx:41-55]()

### Exchange Account States & Status Mapping
The backend probes exchange balance and credential validity via `api.getExchangeAccountState()`. The UI maps these states to color-coded badges:
- `ok`: Displays `display_balance` (e.g., green `$1,234.56`).
- `invalid_credentials`: Rose-colored `INVALID KEYS` badge.
- `missing_credentials`: Gold `INCOMPLETE` badge.
- `permission_denied`: Gold `NO PERMISSION` badge.

Sources: [web/src/components/trader/AITradersPage.tsx:80-84](), [web/src/components/trader/ConfigStatusGrid.tsx:64-95]()

---

## Configuration Data Filtering

The component separates raw model and exchange records into "configured" (displayed in dashboard cards) and "enabled" (selectable for trader creation).

### Filtering Logic

```mermaid
graph TB
    AllModels["allModels (API Response)"]
    ConfiguredFilter["configuredModels Filter"]
    EnabledFilter["enabledModels Filter"]
    
    AllModels --> ConfiguredFilter
    AllModels --> EnabledFilter
    
    ConfiguredFilter --> OutConfig["Display in UI Grid"]
    EnabledFilter --> OutEnabled["Available for Trader Creation"]
    
    ConfiguredFilter -.->|"Criteria"| Check1["enabled OR customApiUrl present"]
    EnabledFilter -.->|"Criteria"| Check2["enabled === true"]
```

Sources: [web/src/components/trader/AITradersPage.tsx:142-174]()

---

## Trader Lifecycle & API Operations

Lifecycle actions (create, start, stop, delete) are routed through `traderApi` (`web/src/lib/api/traders.ts`). Because starting a trader or validating credentials on upstream exchanges can take up to 35 seconds, API calls enforce an extended timeout ceiling of 120 seconds (`TRADER_LIFECYCLE_TIMEOUT_MS`).

| Action | API Function | Description |
|--------|-----------------|-------------|
| **Create Trader** | `traderApi.createTrader` | Submits configuration to `/api/traders` with extended timeout. |
| **Start Trader** | `traderApi.startTrader` | Triggers background run loop execution. |
| **Stop Trader** | `traderApi.stopTrader` | Halts execution gracefully after the current decision cycle. |
| **Delete Trader** | `traderApi.deleteTrader` | Removes trader persistence records. |

Sources: [web/src/lib/api/traders.ts:9-142]()

---


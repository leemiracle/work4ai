<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Strategy List and Details · fetched 2026-11-12 -->

# Strategy List and Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx](frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx)
- [frontend/src/app/agent/components/strategy-items/index.tsx](frontend/src/app/agent/components/strategy-items/index.tsx)
- [frontend/src/app/agent/components/strategy-items/modals/share-portfolio-modal.tsx](frontend/src/app/agent/components/strategy-items/modals/share-portfolio-modal.tsx)
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx](frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx)
- [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx](frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx)
- [frontend/src/lib/time.ts](frontend/src/lib/time.ts)
- [frontend/src/types/strategy.ts](frontend/src/types/strategy.ts)

</details>



This document describes the frontend components responsible for displaying, selecting, and managing trading strategies through list and detail views. These components render strategy cards with key metrics, provide action menus for lifecycle operations, and handle the display of detailed strategy information through modal dialogs.

For information about creating new strategies, see [Strategy Creation Workflow](#4.3.1). For portfolio monitoring and position tracking, see [Portfolio Views and Monitoring](#4.3.2).

## Overview

The strategy list and details system consists of two primary components: `TradeStrategyGroup` for rendering the list of strategy cards, and `TradeStrategyCard` for individual strategy representations. Each card displays essential strategy information and provides access to detail views, duplication, and lifecycle controls (stop/delete).

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:1-317]()

## Component Architecture

### Component Hierarchy

```mermaid
graph TB
    StrategyAgentArea["StrategyAgentArea"]
    TradeStrategyGroup["TradeStrategyGroup"]
    TradeStrategyCard["TradeStrategyCard"]
    StrategyDetailModal["StrategyDetailModal"]
    CopyStrategyModal["CopyStrategyModal"]
    AlertDialog1["AlertDialog (Stop)"]
    AlertDialog2["AlertDialog (Delete)"]
    DropdownMenu["DropdownMenu"]
    
    StrategyAgentArea --> TradeStrategyGroup
    TradeStrategyGroup --> TradeStrategyCard
    TradeStrategyCard --> StrategyDetailModal
    TradeStrategyCard --> CopyStrategyModal
    TradeStrategyCard --> AlertDialog1
    TradeStrategyCard --> AlertDialog2
    TradeStrategyCard --> DropdownMenu
    
    DropdownMenu --> |"Eye icon"| StrategyDetailModal
    DropdownMenu --> |"Copy icon"| CopyStrategyModal
    DropdownMenu --> |"Delete icon"| AlertDialog2
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:49-316](), [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:22-147]()

### Data Flow

```mermaid
sequenceDiagram
    participant SAA as StrategyAgentArea
    participant API as API Hooks
    participant TSG as TradeStrategyGroup
    participant TSC as TradeStrategyCard
    participant Modal as StrategyDetailModal
    
    SAA->>API: useGetStrategyList()
    API-->>SAA: strategies[]
    SAA->>TSG: strategies prop
    TSG->>TSC: strategy prop (map)
    
    Note over TSC: User clicks dropdown
    TSC->>TSC: strategyDetailModalRef.current?.open()
    TSC->>API: refetchStrategyPerformance()
    API-->>TSC: strategy details
    TSC->>Modal: open(strategy_id)
    Modal-->>TSC: Display modal
```

**Sources:** [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:36-96](), [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:57-254]()

## TradeStrategyGroup Component

### Component Interface

The `TradeStrategyGroup` component accepts the following props:

| Prop | Type | Description |
|------|------|-------------|
| `strategies` | `Strategy[]` | Array of strategy objects to display |
| `selectedStrategy` | `Strategy \| null` | Currently selected strategy (optional) |
| `onStrategySelect` | `(strategy: Strategy) => void` | Callback when strategy is clicked |
| `onStrategyStop` | `(strategyId: number) => void` | Callback to stop a strategy |
| `onStrategyDelete` | `(strategyId: number) => void` | Callback to delete a strategy |

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:49-55]()

### Empty State Rendering

When no strategies exist, the component displays an empty state illustration with a call-to-action:

```mermaid
graph LR
    Check{"strategies.length > 0?"}
    StrategyList["Render strategy cards"]
    EmptyState["Empty state UI"]
    CreateButton["CreateStrategyModal trigger"]
    
    Check -->|Yes| StrategyList
    Check -->|No| EmptyState
    EmptyState --> CreateButton
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:264-299]()

The empty state renders:
- A `TrendingUp` icon in a gray circular background
- Text: "No trading strategies" and "Create your first strategy to start trading"
- A `CreateStrategyModal` trigger button with "Add trading strategy" text

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:284-298]()

### Strategy List Rendering

When strategies exist, each is rendered as a `TradeStrategyCard` component:

```typescript
{strategies.map((strategy) => (
  <TradeStrategyCard
    key={strategy.strategy_id}
    strategy={strategy}
    isSelected={selectedStrategy?.strategy_id === strategy.strategy_id}
    onClick={() => onStrategySelect?.(strategy)}
    onStop={() => onStrategyStop?.(strategy.strategy_id)}
    onDelete={() => onStrategyDelete?.(strategy.strategy_id)}
  />
))}
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:270-281]()

## TradeStrategyCard Component

### Card Layout Structure

Each strategy card displays information in a vertical layout with four main sections:

```mermaid
graph TB
    Card["TradeStrategyCard"]
    Header["Header Section"]
    Badges["Badges Section"]
    ModelExchange["Model & Exchange"]
    Footer["Footer Section"]
    
    Card --> Header
    Card --> Badges
    Card --> ModelExchange
    Card --> Footer
    
    Header --> |"strategy_name"| Name
    Header --> |"created_at"| Time
    
    Badges --> |"strategy_type"| TypeBadge
    Badges --> |"trading_mode"| ModeBadge
    
    ModelExchange --> |"model_id"| Model
    ModelExchange --> |"exchange_id"| Exchange
    
    Footer --> |"total_pnl, total_pnl_pct"| PnL
    Footer --> Status
    Footer --> Actions
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:76-254]()

### Card Content Details

#### Header Section
- **Strategy Name**: `strategy.strategy_name` displayed in medium weight, base size text
- **Created Time**: Formatted as `DATETIME_SHORT` using `TimeUtils.formatUTC()`

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:82-92]()

#### Badge Section
Displays two badges:
1. **Strategy Type Badge** (if present): `strategy.strategy_type` in gray background
2. **Trading Mode Badge**: "Live" or "Virtual" based on `strategy.trading_mode`

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:94-103]()

#### Model and Exchange Information
Displayed in gray text with medium weight:
- `strategy.model_id` (e.g., "deepseek-ai/deepseek-v3.1")
- `strategy.exchange_id` (e.g., "okx", "binance")

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:105-110]()

#### Footer Section
Contains three elements:
1. **PnL Display**: Shows absolute and percentage PnL with color coding
2. **Status Indicator**: Running/Stopped badge or tooltip
3. **Actions Menu**: Dropdown with Details/Duplicate/Delete options

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:111-230]()

### PnL Color Coding

PnL values are color-coded using the `useStockColors` hook and `getChangeType` utility:

```typescript
const changeType = getChangeType(strategy.total_pnl_pct);
// Returns 'positive', 'negative', or 'neutral'

// Applied to color:
style={{ color: stockColors[changeType] }}
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:64-66, 113-119]()

### Status Handling

The status section handles two scenarios:

| Status | Display | Behavior |
|--------|---------|----------|
| `stopped` with `stop_reason` | Gray "Stopped" text with tooltip | Tooltip shows `strategy.stop_reason` on hover |
| `running` or no reason | Button with status badge | Opens stop confirmation dialog |

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:123-166]()

#### Stop Confirmation Dialog

```mermaid
graph LR
    StatusButton["Status Button"]
    AlertDialog["AlertDialog"]
    Cancel["Cancel"]
    Confirm["Confirm Stop"]
    
    StatusButton --> AlertDialog
    AlertDialog --> Cancel
    AlertDialog --> Confirm
    Confirm --> |"onStop()"| Callback
```

The dialog displays:
- **Title**: "Stop Trading Strategy?"
- **Description**: Warning about forced liquidation
- **Actions**: Cancel or Confirm Stop

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:133-166]()

## Actions Menu

### DropdownMenu Structure

The actions menu provides three operations:

```mermaid
graph TB
    MoreVertical["MoreVertical Icon"]
    DropdownMenu["DropdownMenu"]
    Details["Details MenuItem"]
    Duplicate["Duplicate MenuItem"]
    Delete["Delete MenuItem"]
    
    MoreVertical --> DropdownMenu
    DropdownMenu --> Details
    DropdownMenu --> Duplicate
    DropdownMenu --> Delete
    
    Details --> |"Eye icon"| OpenDetailModal
    Duplicate --> |"Copy icon"| OpenCopyModal
    Delete --> |"Delete icon"| OpenDeleteDialog
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:168-228]()

### Action Implementations

#### Details Action

Opens `StrategyDetailModal` with the strategy ID:

```typescript
<DropdownMenuItem
  onClick={() =>
    strategyDetailModalRef.current?.open(strategy.strategy_id)
  }
>
  <Eye className="ml-1 size-5" />
  Details
</DropdownMenuItem>
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:175-182]()

#### Duplicate Action

Fetches full strategy details and opens `CopyStrategyModal` with pre-filled configuration:

```mermaid
sequenceDiagram
    participant Menu as DropdownMenuItem
    participant API as useStrategyPerformance
    participant Modal as CopyStrategyModal
    
    Menu->>API: refetchStrategyPerformance()
    API-->>Menu: strategyDetail
    Menu->>Menu: Transform data
    Menu->>Modal: open({llm_model_config, exchange_config, trading_config})
    Modal-->>Menu: Display modal
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:183-219]()

The duplicated configuration includes:
- **LLM Model Config**: `provider`, `model_id`, empty `api_key`
- **Exchange Config**: `exchange_id`, `trading_mode`, empty credentials
- **Trading Config**: All original settings except `strategy_name` (empty)

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:188-214]()

#### Delete Action

Opens a confirmation dialog with forced liquidation warning:

```typescript
<DropdownMenuItem onClick={() => setIsDeleting(true)}>
  <SvgIcon name={DeleteStrategy} className="size-6 text-red-500" />
  <span className="text-red-500">Delete</span>
</DropdownMenuItem>
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:220-226]()

The delete dialog structure:

```mermaid
graph LR
    DeleteItem["Delete MenuItem"]
    State["isDeleting state"]
    Dialog["AlertDialog"]
    Cancel["Cancel"]
    Confirm["Confirm Delete"]
    
    DeleteItem --> |"setIsDeleting(true)"| State
    State --> Dialog
    Dialog --> Cancel
    Dialog --> Confirm
    Confirm --> |"onDelete()"| Callback
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:232-249]()

## Ref-based Modal Management

Both `StrategyDetailModal` and `CopyStrategyModal` are controlled via ref imperative handles:

```typescript
// Refs definition
const strategyDetailModalRef = useRef<StrategyDetailModalRef>(null);
const copyStrategyModalRef = useRef<CopyStrategyModelRef>(null);

// Modal components with refs
<StrategyDetailModal ref={strategyDetailModalRef} />
<CopyStrategyModal ref={copyStrategyModalRef} />
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:68-69, 251-252]()

### Modal Ref Interfaces

The modal refs expose an `open` method:

```typescript
// StrategyDetailModalRef
interface StrategyDetailModalRef {
  open: (strategyId: number) => void;
}

// CopyStrategyModelRef
interface CopyStrategyModelRef {
  open: (data: CopyStrategy) => void;
}
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:29-31, 37-39]()

## API Integration

### Hooks Used

The `TradeStrategyCard` component uses the following API hooks:

| Hook | Purpose | Usage |
|------|---------|-------|
| `useStrategyPerformance` | Fetch detailed strategy performance data | Called before opening duplicate modal |
| `useStockColors` | Get color scheme for PnL display | Applied to PnL text color |

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:64, 71-73]()

### Parent Component Integration

The parent `StrategyAgentArea` component provides the action handlers:

```typescript
<TradeStrategyGroup
  strategies={strategies}
  selectedStrategy={selectedStrategy}
  onStrategySelect={setSelectedStrategy}
  onStrategyStop={async (strategyId) =>
    await stopStrategy(strategyId)
  }
  onStrategyDelete={async (strategyId) => {
    await deleteStrategy(strategyId);
  }}
/>
```

**Sources:** [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:86-96]()

These handlers use:
- `useStopStrategy()` mutation hook for stopping strategies
- `useDeleteStrategy()` mutation hook for deleting strategies

**Sources:** [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:57-58]()

## Strategy Type Definitions

### Strategy Interface

The core `Strategy` type used throughout the components:

```typescript
interface Strategy {
  strategy_id: number;
  strategy_name: string;
  strategy_type: "PromptBasedStrategy" | "GridStrategy";
  status: "running" | "stopped";
  stop_reason?: string;
  trading_mode: "live" | "virtual";
  total_pnl: number;
  total_pnl_pct: number;
  created_at: string;
  exchange_id: string;
  model_id: string;
}
```

**Sources:** [frontend/src/types/strategy.ts:3-15]()

### CopyStrategy Interface

Used when duplicating strategies via the copy modal:

```typescript
interface CopyStrategy {
  llm_model_config: {
    provider: string;
    model_id: string;
    api_key: string;
  };
  exchange_config: {
    exchange_id: string;
    trading_mode: "live" | "virtual";
    api_key: string;
    secret_key: string;
    passphrase: string;
    wallet_address: string;
    private_key: string;
  };
  trading_config: {
    strategy_name: string;
    initial_capital: number;
    max_leverage: number;
    symbols: string[];
    decide_interval: number;
    strategy_type: Strategy["strategy_type"];
    prompt_name: string;
    prompt: string;
  };
}
```

**Sources:** [frontend/src/types/strategy.ts:114-144]()

## Styling and Visual Design

### Selection State

Selected strategies receive a `data-active` attribute that can be styled:

```typescript
<div
  onClick={onClick}
  data-active={isSelected}
  className="flex cursor-pointer flex-col gap-2 rounded-lg border border-gradient border-solid px-3 py-4"
>
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:76-80]()

### Empty State Visual

The empty state uses a centered layout with:
- Dashed border (`border-dashed`)
- Gray background (`bg-gray-50/50`)
- Fixed width (`w-80`)
- Icon in circular background
- Descriptive text with spacing

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:284-298]()

## Time Formatting

Strategy creation timestamps are formatted using the `TimeUtils` utility:

```typescript
TimeUtils.formatUTC(
  strategy.created_at,
  TIME_FORMATS.DATETIME_SHORT,
)
// Output: "2024-01-15 14:30"
```

**Sources:** [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:87-90](), [frontend/src/lib/time.ts:60-65]()

The `TIME_FORMATS.DATETIME_SHORT` format is defined as `"YYYY-MM-DD HH:mm"`.

**Sources:** [frontend/src/lib/time.ts:16]()

## Component Export

The `TradeStrategyGroup` component is exported from the strategy-items module:

```typescript
export { default as TradeStrategyGroup } from "./trade-strategy-group";
```

**Sources:** [frontend/src/app/agent/components/strategy-items/index.tsx:3]()

---


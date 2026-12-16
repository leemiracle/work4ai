<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Portfolio Views and Monitoring · fetched 2026-11-12 -->

# Portfolio Views and Monitoring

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



## Purpose and Scope

This document describes the `PortfolioPositionsGroup` component and related portfolio visualization features in ValueCell. This component provides real-time visibility into trading strategy performance through portfolio value charts, position tables, and summary metrics.

The portfolio view is displayed in the right panel of the Strategy Agent area (see page 4.3.3 for strategy list details) and updates automatically via polling. Users can also share portfolio performance snapshots to social media or the public leaderboard through the publish feature.

**Related Pages:**
- Page 4.3.1: Strategy Creation Workflow
- Page 4.3.3: Strategy List and Details
- Page 3.4.2: Strategy Service and API (backend)

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:98-290]()
- [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:119-133]()

---

## Component Architecture

### PortfolioPositionsGroup Component Structure

```mermaid
graph TB
    subgraph PortfolioPositionsGroup["PortfolioPositionsGroup Component"]
        Props["Props Interface:<br/>priceCurve: Array&lt;Array&lt;number|string&gt;&gt;<br/>positions: Position[]<br/>summary?: PortfolioSummary<br/>strategy: Strategy"]
        
        Header["Section Header<br/>+ Publish Button"]
        
        ValueSection["Portfolio Value History Section"]
        PositionsSection["Positions Section"]
    end
    
    subgraph ValueHistory["Portfolio Value History"]
        MetricsGrid["3-Column Metrics Grid<br/>rounded-lg bg-gray-50"]
        
        TotalEquity["Total Equity<br/>summary.total_value"]
        AvailBalance["Available Balance<br/>summary.cash"]
        TotalPnL["Total P&L<br/>summary.total_pnl<br/>colored via stockColors"]
        
        ChartContainer["min-h-[400px] Chart Container"]
        MultiLineChart["MultiLineChart<br/>from @/components/valuecell/charts"]
        ChartEmpty["Empty State:<br/>LineChart icon"]
    end
    
    subgraph PositionsTable["Positions Table"]
        TableComponent["shadcn/ui Table<br/>max-h-[260px] scroll"]
        
        PositionRow["PositionRow:<br/>symbol, type badge<br/>leverage, quantity<br/>unrealized_pnl"]
        
        PosEmpty["Empty State:<br/>Wallet icon"]
    end
    
    subgraph PublishFeature["Publish Dropdown"]
        ShareModal["SharePortfolioModal"]
        RankPublish["usePublishStrategy mutation"]
    end
    
    Props --> Header
    Props --> ValueSection
    Props --> PositionsSection
    
    ValueSection --> MetricsGrid
    MetricsGrid --> TotalEquity
    MetricsGrid --> AvailBalance
    MetricsGrid --> TotalPnL
    
    ValueSection --> ChartContainer
    ChartContainer -->|"priceCurve.length > 0"| MultiLineChart
    ChartContainer -->|"priceCurve.length === 0"| ChartEmpty
    
    PositionsSection --> TableComponent
    TableComponent -->|"positions.length > 0"| PositionRow
    TableComponent -->|"positions.length === 0"| PosEmpty
    
    Header --> PublishFeature
    PublishFeature --> ShareModal
    PublishFeature --> RankPublish
```

**Component Location:** [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:98-290]()

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:98-290]()
- [frontend/src/types/strategy.ts:34-43]()
- [frontend/src/types/strategy.ts:146-151]()

---

## Data Flow and API Integration

### Component Props Interface

The `PortfolioPositionsGroup` component receives four props from its parent container:

```typescript
interface PortfolioPositionsGroupProps {
  priceCurve: Array<Array<number | string>>;
  positions: Position[];
  summary?: PortfolioSummary;
  strategy: Strategy;
}
```

**Prop Sources:**

| Prop | Hook | Endpoint | Update Frequency |
|------|------|----------|------------------|
| `priceCurve` | `useGetStrategyPriceCurve()` | `/strategies/holding_price_curve?id={id}` | 15 seconds |
| `positions` | `useGetStrategyHoldings()` | `/strategies/holding?id={id}` | 15 seconds |
| `summary` | `useGetStrategyPortfolioSummary()` | `/strategies/portfolio_summary?id={id}` | 15 seconds |
| `strategy` | `selectedStrategy` state | Derived from `useGetStrategyList()` | 15 seconds |

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:41-46]()
- [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:43-55]()
- [frontend/src/api/strategy.ts:37-78]()

### Data Fetching Flow

**Diagram: API Data Flow to Portfolio Component**

```mermaid
sequenceDiagram
    participant StrategyAgentArea
    participant ReactQuery as "React Query Hooks"
    participant FastAPI as "/strategies/* endpoints"
    participant StrategyService as "StrategyService"
    participant DB as "SQLite DB"
    
    Note over StrategyAgentArea,DB: User Selects Strategy
    StrategyAgentArea->>StrategyAgentArea: setSelectedStrategy(strategy)
    
    Note over StrategyAgentArea,DB: Parallel Data Fetching
    
    par useGetStrategyPriceCurve
        StrategyAgentArea->>ReactQuery: useGetStrategyPriceCurve(strategy_id)
        ReactQuery->>FastAPI: GET /holding_price_curve?id={id}
        FastAPI->>StrategyService: get_strategy_price_curve(strategy_id)
        StrategyService->>DB: SELECT * FROM strategy_portfolio<br/>WHERE strategy_id={id}<br/>ORDER BY created_at
        DB-->>StrategyService: Portfolio snapshots
        StrategyService-->>FastAPI: priceCurve[]
        FastAPI-->>ReactQuery: priceCurve data
        ReactQuery-->>StrategyAgentArea: priceCurve prop
    and useGetStrategyHoldings
        StrategyAgentArea->>ReactQuery: useGetStrategyHoldings(strategy_id)
        ReactQuery->>FastAPI: GET /holding?id={id}
        FastAPI->>StrategyService: get_strategy_holdings(strategy_id)
        StrategyService->>DB: SELECT * FROM strategy_holdings<br/>WHERE strategy_id={id}
        DB-->>StrategyService: Position records
        StrategyService-->>FastAPI: Position[]
        FastAPI-->>ReactQuery: positions data
        ReactQuery-->>StrategyAgentArea: positions prop
    and useGetStrategyPortfolioSummary
        StrategyAgentArea->>ReactQuery: useGetStrategyPortfolioSummary(strategy_id)
        ReactQuery->>FastAPI: GET /portfolio_summary?id={id}
        FastAPI->>StrategyService: get_portfolio_summary(strategy_id)
        StrategyService->>DB: Calculate from holdings + cash
        DB-->>StrategyService: Summary data
        StrategyService-->>FastAPI: PortfolioSummary
        FastAPI-->>ReactQuery: summary data
        ReactQuery-->>StrategyAgentArea: summary prop
    end
    
    StrategyAgentArea->>PortfolioPositionsGroup: Render with props
    
    Note over StrategyAgentArea,DB: Auto-Refetch (every 15s)
    loop Every 15 seconds
        ReactQuery->>FastAPI: Refetch all queries
        FastAPI->>DB: Get latest data
        DB-->>ReactQuery: Updated data
        ReactQuery->>PortfolioPositionsGroup: Re-render
    end
```

**Sources:**
- [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:37-55]()
- [frontend/src/api/strategy.ts:37-78]()

---

## Portfolio Value History Section

### Summary Metrics Grid

The component displays three key metrics in a grid layout using the `PortfolioSummary` interface:

```typescript
// Type definition from types/strategy.ts
interface PortfolioSummary {
  cash: number;          // Available balance
  total_value: number;   // Total equity (cash + positions)
  total_pnl: number;     // Cumulative profit/loss
}
```

**Metrics Card Rendering:**

| Metric | Field | Format Function | Styling |
|--------|-------|----------------|---------|
| Total Equity | `summary?.total_value` | `numberFixed(value, 4)` | `font-semibold text-gray-900` |
| Available Balance | `summary?.cash` | `numberFixed(value, 4)` | `font-semibold text-gray-900` |
| Total P&L | `summary?.total_pnl` | `numberFixed(value, 4)` | Colored via `stockColors[changeType]` |

**Implementation Details:**
- Grid Layout: `grid-cols-3 gap-4`
- Card Container: `rounded-lg bg-gray-50 p-4`
- Change Type: Determined by `getChangeType(summary?.total_pnl)`
- Color Mapping: Uses `useStockColors()` hook from settings store

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:188-210]()
- [frontend/src/types/strategy.ts:146-151]()
- [frontend/src/lib/utils.ts:56-63]()

### Price Curve Chart

**Component:** `MultiLineChart` from [frontend/src/components/valuecell/charts/model-multi-line]()

**Data Format:**
```typescript
// priceCurve: Array<Array<number | string>>
// Example:
[
  ["2024-01-01 00:00:00", 1000],
  ["2024-01-01 01:00:00", 1050],
  ["2024-01-01 02:00:00", 1030],
  // ... time series data
]
```

**Rendering Logic:**

```mermaid
graph LR
    CheckData{{"priceCurve.length > 0"}}
    
    RenderChart["MultiLineChart Component<br/>showLegend=false<br/>min-h-[400px]"]
    
    EmptyState["Empty State Container<br/>rounded-xl bg-gray-50"]
    
    EmptyIcon["LineChart Icon<br/>size-14 rounded-full<br/>bg-gray-100"]
    
    EmptyText["'No portfolio value data'<br/>'Portfolio value chart will<br/>appear once trading begins'"]
    
    CheckData -->|"true"| RenderChart
    CheckData -->|"false"| EmptyState
    EmptyState --> EmptyIcon
    EmptyState --> EmptyText
```

**Chart Container Styling:**
- Min Height: `min-h-[400px]`
- Flex: `flex-1` (expands to fill available space)
- Legend: Hidden via `showLegend={false}` prop

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:212-233]()
- [frontend/src/components/valuecell/charts/model-multi-line]()

---

## Positions Table Section

### Position Data Structure

The positions table displays open trading positions using the `Position` interface:

```typescript
// From types/strategy.ts
interface Position {
  symbol: string;                 // e.g., "BTC", "ETH"
  type: "LONG" | "SHORT";        // Position direction
  leverage: number;               // Leverage multiplier
  entry_price: number;            // Entry price (not displayed)
  quantity: number;               // Position size
  unrealized_pnl: number;        // Current P&L amount
  unrealized_pnl_pct: number;    // Current P&L percentage
}
```

**Sources:**
- [frontend/src/types/strategy.ts:34-43]()

### PositionRow Component

**Diagram: Position Row Rendering**

```mermaid
graph LR
    PositionData["Position Object"]
    
    SymbolCell["TableCell 1:<br/>PngIcon + symbol text"]
    TypeCell["TableCell 2:<br/>Badge with type<br/>LONG=rose-600<br/>SHORT=emerald-600"]
    LeverageCell["TableCell 3:<br/>leverage + 'X'"]
    QuantityCell["TableCell 4:<br/>quantity number"]
    PnLCell["TableCell 5:<br/>unrealized_pnl<br/>+ unrealized_pnl_pct<br/>colored by changeType"]
    
    PositionData --> SymbolCell
    PositionData --> TypeCell
    PositionData --> LeverageCell
    PositionData --> QuantityCell
    PositionData --> PnLCell
    
    SymbolCell --> getCoinCapIcon["getCoinCapIcon(symbol)"]
    PnLCell --> useStockColors["useStockColors()"]
    PnLCell --> getChangeType["getChangeType(pnl)"]
```

**Table Column Specifications:**

| Column | Data Source | Component | Styling |
|--------|-------------|-----------|---------|
| Symbol | `position.symbol` | `PngIcon` + text | `font-medium text-gray-950` |
| Type | `position.type` | `Badge` | `text-rose-600` (LONG), `text-emerald-600` (SHORT) |
| Leverage | `position.leverage` | Text | `font-medium text-gray-950` + "X" suffix |
| Quantity | `position.quantity` | Text | `font-medium text-gray-950` |
| P&L | `position.unrealized_pnl`, `position.unrealized_pnl_pct` | Formatted text | Colored via `stockColors[changeType]` |

**Icon Resolution:**
- Function: `getCoinCapIcon(symbol)` from [frontend/src/lib/utils.ts]()
- Fallback: `ValueCellAgentPng` if icon fetch fails
- Implementation: `<PngIcon src={getCoinCapIcon(position.symbol)} callback={ValueCellAgentPng} />`

**P&L Formatting:**
```typescript
// Format: "{pnl_amount} ({pnl_percentage}%)"
{formatChange(position.unrealized_pnl, "", 2)} (
{formatChange(position.unrealized_pnl_pct, "", 2)}%)
```

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:52-96]()
- [frontend/src/lib/utils.ts:31-41]()

### Table Container

**Component:** shadcn/ui `Table` with scrollable container

**Container Styling:**
- Class: `scroll-container max-h-[260px]`
- Scrollable: Vertical scroll when positions exceed 260px height
- Border: None (inherits from parent)

**Empty State:**
- Condition: `positions.length === 0`
- Display: `Wallet` icon (size-12) + "No open positions" + description text
- Container: `min-h-[240px] rounded-xl bg-gray-50`

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:236-285]()

---

## Publish and Share Features

### Publish Dropdown Menu

The portfolio view includes a publish feature (Tauri app only) that allows users to share their strategy performance:

**Diagram: Publish Feature Components**

```mermaid
graph TB
    PublishButton["Publish Button<br/>DropdownMenuTrigger"]
    
    LoginCheck{{"isLogin"}}
    
    LoginModal["LoginModal<br/>Wrapper"]
    
    DropdownMenu["DropdownMenuContent"]
    
    ShareSocial["Share to Social<br/>onClick: handleSharePortfolio"]
    ShareRanking["Share to Ranking<br/>onClick: handlePublishToRankBoard"]
    
    SharePortfolioModal["SharePortfolioModal<br/>ref: sharePortfolioModalRef"]
    
    usePublishStrategy["usePublishStrategy()<br/>mutation hook"]
    
    refetchPerformance["refetchPerformance()<br/>from useStrategyPerformance"]
    
    PublishButton --> LoginCheck
    LoginCheck -->|"false"| LoginModal
    LoginCheck -->|"true"| DropdownMenu
    
    DropdownMenu --> ShareSocial
    DropdownMenu --> ShareRanking
    
    ShareSocial --> refetchPerformance
    refetchPerformance --> SharePortfolioModal
    
    ShareRanking --> refetchPerformance
    refetchPerformance --> usePublishStrategy
```

**Button Visibility:**
- Condition: `isTauriApp && (isLogin or show LoginModal)`
- Location: Top-right of Portfolio Value History section
- Icon: `Send` SVG icon

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:154-186]()
- [frontend/src/hooks/use-tauri-info]()

### Share to Social

**Flow:**
1. User clicks "Share to Social" menu item
2. Calls `handleSharePortfolio()` function
3. Refetches strategy performance data via `refetchPerformance()`
4. Opens `SharePortfolioModal` with data

**Data Preparation:**
```typescript
const handleSharePortfolio = async () => {
  const { data } = await refetchPerformance();
  if (!data) return;

  sharePortfolioModalRef.current?.open({
    ...data,
    total_pnl: summary?.total_pnl ?? 0,
    created_at: strategy.created_at,
  });
};
```

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:135-144]()

### Share to Ranking

**Flow:**
1. User clicks "Share to Ranking" menu item
2. Calls `handlePublishToRankBoard()` function
3. Refetches strategy performance data
4. Submits to `usePublishStrategy()` mutation with user info

**Implementation:**
```typescript
const handlePublishToRankBoard = async () => {
  const { data } = await refetchPerformance();
  if (!data) return;
  const { exchange_id, ...rest } = data;

  publishStrategy({
    ...rest,
    exchange_id: exchange_id || "virtual",
    name,      // From useSystemInfo()
    avatar,    // From useSystemInfo()
  });
};
```

**Mutation Hook:** `usePublishStrategy()` from [frontend/src/api/system]()

**Loading State:** Shows `Spinner` component when `isPublishing === true`

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:122-133]()
- [frontend/src/api/system]()

### SharePortfolioModal Component

This modal generates a shareable image card of strategy performance.

**Modal Features:**
- **Dimensions:** 434px × 600px
- **Background:** Gradient with radial effects
- **Content:**
  - ValueCell logo and timestamp
  - ROI percentage (large, colored)
  - P&L, Model, Exchange, Strategy Type
  - Publisher name and ValueCell.ai branding

**Image Export:**
1. Uses `@zumer/snapdom` to capture modal content as PNG
2. Scale: 2x for high resolution
3. Format: PNG with white background
4. Download: Via Tauri file system API (`writeFile`)
5. Success Toast: Includes "open file" action button

**Download Implementation:**
```typescript
const capture = await snapdom(cardRef.current, {
  scale: 2,
  outerTransforms: true,
  outerShadows: true,
  backgroundColor: "#ffffff",
});

const arrayBuffer = await (
  await capture.toBlob({ type: "png" })
).arrayBuffer();

// Tauri save dialog
const path = await save({
  defaultPath: await join(await downloadDir(), `valuecell-${Date.now()}.png`),
  filters: [{ name: "Image", extensions: ["png"] }],
});

// Write file
await writeFile(path, new Uint8Array(arrayBuffer));
```

**Sources:**
- [frontend/src/app/agent/components/strategy-items/modals/share-portfolio-modal.tsx:38-226]()

---

## Real-time Data Updates

### Polling Mechanism

React Query hooks implement automatic polling with 15-second intervals:

```typescript
// From api/strategy.ts
export const useGetStrategyPriceCurve = (strategyId?: number) => {
  return useQuery({
    queryKey: [STRATEGY.strategyPriceCurve, strategyId],
    queryFn: () => getStrategyPriceCurve(strategyId as number),
    enabled: !!strategyId,
    refetchInterval: 15 * 1000,  // 15 seconds
  });
};
```

**Polling Configuration:**

| Query Hook | Query Key | Enabled Condition | Refetch Interval |
|------------|-----------|-------------------|------------------|
| `useGetStrategyPriceCurve()` | `STRATEGY.strategyPriceCurve` | `!!strategyId` | 15s |
| `useGetStrategyHoldings()` | `STRATEGY.strategyHoldings` | `!!strategyId` | 15s |
| `useGetStrategyPortfolioSummary()` | `STRATEGY.strategyPortfolioSummary` | `!!strategyId` | 15s |

**Automatic Re-rendering:**
- Query refetch triggers React Query's cache update
- Component automatically re-renders with new data
- No manual state management required

**Sources:**
- [frontend/src/api/strategy.ts:37-78]()

### Performance Data Hook

The `useStrategyPerformance()` hook provides manual refetch capability:

```typescript
const { refetch: refetchStrategyPerformance } = useStrategyPerformance(
  strategy.strategy_id,
);

// Manual refetch for publish actions
const { data } = await refetchStrategyPerformance();
```

**Use Cases:**
1. Fetching fresh data before publishing to ranking
2. Getting latest data before opening share modal
3. Refreshing performance metrics on demand

**Query Key:** `STRATEGY.strategyPerformance`  
**Endpoint:** `/strategies/performance?id={id}`

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:118-120]()
- [frontend/src/api/strategy.ts:30-35]()

---

## Empty States and Loading Behavior

### No Price Curve Data

**Condition:** `priceCurve.length === 0`

**Display Components:**
- Container: `flex h-full items-center justify-center rounded-xl bg-gray-50`
- Icon: `LineChart` from lucide-react, `size-14 rounded-full bg-gray-100`
- Heading: "No portfolio value data"
- Description: "Portfolio value chart will appear once trading begins"

**Layout:**
```
┌─────────────────────────────────────┐
│    min-h-[400px] flex-1 container   │
│                                      │
│         ┌───────────────┐           │
│         │  LineChart    │           │
│         │     Icon      │           │
│         └───────────────┘           │
│                                      │
│   No portfolio value data           │
│   Portfolio value chart will        │
│   appear once trading begins        │
│                                      │
└─────────────────────────────────────┘
```

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:216-231]()

### No Open Positions

**Condition:** `positions.length === 0`

**Display Components:**
- Container: `min-h-[240px] rounded-xl bg-gray-50`
- Icon: `Wallet` from lucide-react, `size-12 rounded-full bg-gray-100`
- Heading: "No open positions"
- Description: "Positions will appear here when trades are opened"

**Layout:**
```
┌─────────────────────────────────────┐
│    min-h-[240px] container          │
│                                      │
│         ┌─────────────┐             │
│         │   Wallet    │             │
│         │    Icon     │             │
│         └─────────────┘             │
│                                      │
│      No open positions              │
│   Positions will appear here        │
│   when trades are opened            │
│                                      │
└─────────────────────────────────────┘
```

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:269-283]()

### Loading States

**Query Loading:**
- Parent component (`StrategyAgentArea`) handles loading state
- Returns `null` when `isLoadingStrategies === true`
- Individual queries do not show loading spinners
- Relies on React Query's cached data during refetch

**Publish Loading:**
- Mutation: `usePublishStrategy()` provides `isPending` state
- Button: Shows `Spinner` component when `isPublishing === true`
- Button: Disabled during mutation via `disabled={isPublishing}` prop

**Sources:**
- [frontend/src/app/agent/components/agent-view/strategy-agent-area.tsx:77]()
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:166-172]()

---

## Color Coding and Visual Feedback

### Stock Color System

The `useStockColors()` hook from `settings-store` provides consistent color coding for P&L values:

```typescript
// Returns color map based on user preference
const stockColors = useStockColors();
// Used with getChangeType() to determine color
const changeType = getChangeType(pnl_value);
// Applied via style prop
style={{ color: stockColors[changeType] }}
```

**Change Type Logic** (from `lib/utils.ts`):
- `positive`: P&L > 0
- `negative`: P&L < 0
- `neutral`: P&L === 0 or undefined

**Applied To**:
- Unrealized P&L in strategy cards
- Realized P&L in action items
- Total P&L in portfolio summary
- Position P&L in positions table

**Sources:**
- [frontend/src/lib/utils.ts:56-63]()
- [frontend/src/app/agent/components/strategy-items/trade-strategy-group.tsx:47-48]()
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:36-37]()

### Badge Color Conventions

Position type badges use Tailwind color classes:
- **LONG**: `text-rose-600` (red)
- **SHORT**: `text-emerald-600` (green)

**Sources:**
- [frontend/src/app/agent/components/strategy-items/portfolio-positions-group.tsx:51-58]()

---


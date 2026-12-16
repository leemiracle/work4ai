<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Charts and Financial Visualization · fetched 2026-11-17 -->

# Charts and Financial Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/setup.ts](apps/api/src/__tests__/setup.ts)
- [apps/api/src/__tests__/trpc/reports.test.ts](apps/api/src/__tests__/trpc/reports.test.ts)
- [apps/api/src/mcp/tools/reports.ts](apps/api/src/mcp/tools/reports.ts)
- [apps/api/src/schemas/reports.ts](apps/api/src/schemas/reports.ts)
- [apps/dashboard/src/components/charts/base-charts.tsx](apps/dashboard/src/components/charts/base-charts.tsx)
- [apps/dashboard/src/components/charts/burn-rate-chart.tsx](apps/dashboard/src/components/charts/burn-rate-chart.tsx)
- [apps/dashboard/src/components/charts/category-expense-donut-chart.tsx](apps/dashboard/src/components/charts/category-expense-donut-chart.tsx)
- [apps/dashboard/src/components/charts/chart-utils.ts](apps/dashboard/src/components/charts/chart-utils.ts)
- [apps/dashboard/src/components/charts/monthly-revenue-chart.tsx](apps/dashboard/src/components/charts/monthly-revenue-chart.tsx)
- [apps/dashboard/src/components/charts/profit-chart.tsx](apps/dashboard/src/components/charts/profit-chart.tsx)
- [apps/dashboard/src/components/charts/revenue-forecast-chart.tsx](apps/dashboard/src/components/charts/revenue-forecast-chart.tsx)
- [apps/dashboard/src/components/charts/runway-chart.tsx](apps/dashboard/src/components/charts/runway-chart.tsx)
- [apps/dashboard/src/components/charts/stacked-bar-chart.tsx](apps/dashboard/src/components/charts/stacked-bar-chart.tsx)
- [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx](apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx)
- [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx](apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx)
- [apps/dashboard/src/components/metrics/cards/expenses-card.tsx](apps/dashboard/src/components/metrics/cards/expenses-card.tsx)
- [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx](apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx)
- [apps/dashboard/src/components/metrics/cards/profit-card.tsx](apps/dashboard/src/components/metrics/cards/profit-card.tsx)
- [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx](apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx)
- [apps/dashboard/src/components/metrics/cards/runway-card.tsx](apps/dashboard/src/components/metrics/cards/runway-card.tsx)
- [apps/dashboard/src/components/metrics/components/metrics-settings.tsx](apps/dashboard/src/components/metrics/components/metrics-settings.tsx)
- [apps/dashboard/src/components/metrics/metrics-view.tsx](apps/dashboard/src/components/metrics/metrics-view.tsx)
- [apps/dashboard/src/components/public-metric-view.tsx](apps/dashboard/src/components/public-metric-view.tsx)
- [apps/website/src/app/docs/content/check-runway.mdx](apps/website/src/app/docs/content/check-runway.mdx)
- [docs/runway-burn-rate-analysis.md](docs/runway-burn-rate-analysis.md)
- [packages/categories/src/index.ts](packages/categories/src/index.ts)
- [packages/db/src/queries/overview.ts](packages/db/src/queries/overview.ts)
- [packages/insights/src/index.ts](packages/insights/src/index.ts)

</details>



## Purpose and Scope

This document describes the chart component system and financial visualization infrastructure in Midday. The system provides a theme-aware abstraction layer over the Recharts library, enabling consistent data visualization across the Dashboard application. This includes reusable chart components, configuration patterns, and integration with financial widgets that consume data from the reporting engine via tRPC and MCP tools.

## Chart Infrastructure Overview

The chart system is built around a context-based architecture that provides configuration and theming to all chart components within a container.

```mermaid
graph TB
    ChartContainer["ChartContainer<br/>(Wrapper Component)"]
    ChartContext["ChartContext<br/>(React Context)"]
    ChartConfig["ChartConfig<br/>(Type Definition)"]
    ChartStyle["ChartStyle<br/>(CSS Variables)"]
    ResponsiveContainer["ResponsiveContainer<br/>(Recharts Primitive)"]
    ChartChildren["Chart Components<br/>(LineChart, BarChart, etc)"]
    
    ChartContainer -->|"provides"| ChartContext
    ChartContainer -->|"accepts"| ChartConfig
    ChartContainer -->|"renders"| ChartStyle
    ChartContainer -->|"wraps"| ResponsiveContainer
    ResponsiveContainer -->|"contains"| ChartChildren
    ChartContext -->|"accessed by"| ChartTooltip["ChartTooltipContent"]
    ChartContext -->|"accessed by"| ChartLegend["ChartLegendContent"]
    ChartConfig -->|"defines colors for"| ChartStyle
    ChartStyle -->|"sets CSS vars for"| ChartChildren
    
    subgraph "packages/ui/src/components/chart.tsx"
        ChartContainer
        ChartContext
        ChartConfig
        ChartStyle
        ChartTooltip
        ChartLegend
    end
```

Sources: [packages/ui/src/components/chart.tsx:1-402]()

### ChartContainer Component

The `ChartContainer` is the root component that wraps all chart visualizations. It establishes the chart context, applies responsive sizing, and injects theme-specific CSS variables.

**Key Responsibilities:**
- Creates a unique chart ID for scoped CSS variables [packages/ui/src/components/chart.tsx:43-45]().
- Provides `ChartConfig` through React Context via `ChartContext.Provider` [packages/ui/src/components/chart.tsx:50-67]().
- Wraps content in `ResponsiveContainer` from Recharts [packages/ui/src/components/chart.tsx:60-62]().
- Applies extensive CSS class overrides for consistent styling across chart elements [packages/ui/src/components/chart.tsx:53-56]().

Sources: [packages/ui/src/components/chart.tsx:36-67]()

### ChartConfig Type Definition

The `ChartConfig` type defines the shape of chart configuration objects. It maps string keys to configuration objects that specify labels, colors, and optional icons for chart data series [packages/ui/src/components/chart.tsx:10-18]().

**Type Definition:**
```typescript
type ChartConfig = {
  [k in string]: {
    label?: React.ReactNode;
    icon?: React.ComponentType;
  } & (
    | { color?: string; theme?: never }
    | { color?: never; theme: Record<keyof typeof THEMES, string> }
  );
};
```

Sources: [packages/ui/src/components/chart.tsx:10-18]()

## Theme System and Color Configuration

The chart system implements a theme-aware color system using CSS variables, enabling automatic color adaptation between light and dark modes.

```mermaid
graph LR
    ChartConfig["ChartConfig Object<br/>{revenue: {theme: {light: '#000', dark: '#fff'}}}"]
    ChartStyle["ChartStyle Component<br/>Generates CSS"]
    CSSVars["CSS Variables<br/>--color-revenue"]
    DOMElement["DOM Element<br/>[data-chart='chart-id']"]
    RechartsElement["Recharts Element<br/>Uses var(--color-revenue)"]
    
    ChartConfig -->|"input to"| ChartStyle
    ChartStyle -->|"generates"| CSSVars
    CSSVars -->|"scoped to"| DOMElement
    DOMElement -->|"provides vars to"| RechartsElement
    
    ThemeToggle["Theme Toggle<br/>.dark class"]
    ThemeToggle -.->|"switches"| CSSVars
```

Sources: [packages/ui/src/components/chart.tsx:69-100]()

### CSS Variable Generation

The `ChartStyle` component generates scoped CSS variables for each color configuration by iterating over the `THEMES` constant (`{ light: "", dark: ".dark" }`) and creating `--color-{key}` variables scoped to the chart ID [packages/ui/src/components/chart.tsx:69-100]().

Sources: [packages/ui/src/components/chart.tsx:7-8](), [packages/ui/src/components/chart.tsx:69-100]()

## Financial Metric Components

Midday provides specialized components for financial metrics in `apps/dashboard/src/components/metrics/cards/`. These components use tRPC to fetch data and transform it for underlying Recharts-based components.

### Metric Card Architecture

```mermaid
graph TD
    MetricCard["MetricCard (e.g. BurnRateCard)"]
    useTRPC["useTRPC()"]
    useQuery["useQuery"]
    DataTransform["useMemo (Data Transformation)"]
    SpecificChart["SpecificChart (e.g. BurnRateChart)"]
    ShareMetric["ShareMetricButton"]

    MetricCard --> useTRPC
    MetricCard --> useQuery
    useQuery -->|"reports Router"| trpc_reports["trpc.reports.*"]
    MetricCard --> DataTransform
    MetricCard --> SpecificChart
    MetricCard --> ShareMetric
    
    subgraph "apps/dashboard/src/components/metrics/cards/"
        MetricCard
        DataTransform
    end
    
    subgraph "apps/dashboard/src/components/charts/"
        SpecificChart
    end
```

Sources: [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:30-36](), [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx:32-39](), [apps/dashboard/src/components/metrics/cards/runway-card.tsx:42-52]()

### Key Financial Charts

| Component | Chart Type | Data Source | Key Features |
|-----------|------------|-------------|--------------|
| `BurnRateChart` | `ComposedChart` | `trpc.reports.burnRate` | Area for actuals with SVG patterns, dashed line for average [apps/dashboard/src/components/charts/burn-rate-chart.tsx:93-176](). |
| `RunwayChart` | `ComposedChart` | `trpc.reports.runway` | Visualizes months of cash remaining; calculates monthly projections [apps/dashboard/src/components/metrics/cards/runway-card.tsx:57-116](). |
| `MonthlyRevenueChart` | `BarChart` | `trpc.reports.revenue` | Compares current period vs. previous period using custom bar fills [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx:125-131](). |
| `RevenueForecastChart` | `ComposedChart` | `trpc.reports.revenueForecast` | Combines historical actuals with projected data and confidence scores [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx:44-75](). |
| `CategoryExpenseDonutChart`| `PieChart` | `trpc.reports.spending` | Breakdown of expenses by category using a predefined gray scale [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx:42-55](). |

Sources: [apps/dashboard/src/components/charts/burn-rate-chart.tsx:93-176](), [apps/dashboard/src/components/metrics/cards/runway-card.tsx:57-116](), [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx:44-75](), [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx:42-55]()

## Data Flow and Reporting

Data visualization relies on the `reports` router and shared utilities for formatting and data manipulation.

### Chart Utilities and Formatting

The `chart-utils.ts` file provides centralized logic for styling and formatting:
- **Tick Formatters**: `createCompactTickFormatter` handles large numbers (e.g., "1.2M", "600k") [apps/dashboard/src/components/charts/chart-utils.ts:44-57]().
- **Dynamic Margins**: `useChartMargin` calculates the required left margin based on the maximum text length of the Y-axis ticks [apps/dashboard/src/components/charts/chart-utils.ts:151-186]().
- **X-Axis Formatting**: `formatChartMonth` adds the year (e.g., "Jan '23") if the dataset spans more than 12 months [apps/dashboard/src/components/charts/chart-utils.ts:193-195]().

Sources: [apps/dashboard/src/components/charts/chart-utils.ts:44-195]()

### Natural Language to Code Entity Space

This diagram maps the high-level reporting concepts and schemas used by the Model Context Protocol (MCP) to the specific code entities responsible for fetching and processing the data.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Revenue["'Show me my revenue'"]
        NL_Burn["'What is my burn rate?'"]
        NL_Runway["'How much runway do I have?'"]
    end
    
    subgraph "MCP Tool Layer (apps/api/src/mcp/tools/reports.ts)"
        Tool_Rev["reports_revenue"]
        Tool_Burn["reports_burn_rate"]
        Tool_Runway["reports_runway"]
    end

    subgraph "Schema Layer (apps/api/src/schemas/reports.ts)"
        Sch_Rev["getRevenueSchema"]
        Sch_Burn["getBurnRateSchema"]
        Sch_Runway["getRunwaySchema"]
    end
    
    subgraph "Database Query Layer (packages/db/src/queries/)"
        Query_Rev["getReports(db, { type: 'revenue' })"]
        Query_Burn["getBurnRate(db, ...)"]
        Query_Runway["getRunway(db, ...)"]
    end
    
    NL_Revenue --> Tool_Rev
    NL_Burn --> Tool_Burn
    NL_Runway --> Tool_Runway
    
    Tool_Rev -.-> Sch_Rev
    Tool_Burn -.-> Sch_Burn
    Tool_Runway -.-> Sch_Runway

    Tool_Rev --> Query_Rev
    Tool_Burn --> Query_Burn
    Tool_Runway --> Query_Runway
```

Sources: [apps/api/src/mcp/tools/reports.ts:47-151](), [apps/api/src/schemas/reports.ts:3-115]()

## Dashboard Layout and Customization

The dashboard allows users to customize their chart layout via `MetricsView`.

**Layout Logic:**
- `MetricsView` manages a list of `ChartLayoutItem` containing IDs and `colSpan` values [apps/dashboard/src/components/metrics/metrics-view.tsx:122-124]().
- It uses `normalizeRows` to ensure items fit within a 12-column grid, filling gaps automatically [apps/dashboard/src/components/metrics/metrics-view.tsx:69-105]().
- Layout changes are persisted via `updateMetricsSettingsAction` [apps/dashboard/src/components/metrics/metrics-view.tsx:126-130]().

**Resizing:**
Users can resize charts between predefined spans (4, 6, 8, 12) [apps/dashboard/src/components/metrics/metrics-view.tsx:30](). The `handleResizeChart` function updates the column span and re-normalizes the grid [apps/dashboard/src/components/metrics/metrics-view.tsx:132-144]().

Sources: [apps/dashboard/src/components/metrics/metrics-view.tsx:30-144]()

## Public Metrics and Sharing

Midday supports sharing specific financial metrics via public links.

- `ShareMetricButton` creates shared report links with specific filters [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:79-84]().
- `PublicMetricView` renders charts for non-authenticated users using a simplified layout [apps/dashboard/src/components/public-metric-view.tsx:43-63]().
- `ChartRenderer` selects the appropriate component based on the `ReportType` [apps/dashboard/src/components/public-metric-view.tsx:70-90]().

Sources: [apps/dashboard/src/components/public-metric-view.tsx:43-90](), [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:79-84]()

---


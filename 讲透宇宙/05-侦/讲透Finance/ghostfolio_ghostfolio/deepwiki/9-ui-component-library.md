<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 9 UI Component Library · fetched 2026-11-12 -->

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/activities/activities.controller.ts](apps/api/src/app/activities/activities.controller.ts)
- [apps/api/src/app/activities/activities.service.ts](apps/api/src/app/activities/activities.service.ts)
- [apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts](apps/api/src/app/endpoints/benchmarks/benchmarks.controller.ts)
- [apps/api/src/app/export/export.controller.ts](apps/api/src/app/export/export.controller.ts)
- [apps/api/src/app/export/export.module.ts](apps/api/src/app/export/export.module.ts)
- [apps/api/src/app/export/export.service.ts](apps/api/src/app/export/export.service.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator.ts)
- [apps/client/src/app/components/home-holdings/home-holdings.html](apps/client/src/app/components/home-holdings/home-holdings.html)
- [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts](apps/client/src/app/pages/portfolio/activities/activities-page.component.ts)
- [apps/client/src/app/pages/portfolio/activities/activities-page.html](apps/client/src/app/pages/portfolio/activities/activities-page.html)
- [libs/common/src/lib/calculation-helper.ts](libs/common/src/lib/calculation-helper.ts)
- [libs/common/src/lib/interfaces/holding-with-parents.interface.ts](libs/common/src/lib/interfaces/holding-with-parents.interface.ts)
- [libs/ui/.storybook/preview.js](libs/ui/.storybook/preview.js)
- [libs/ui/.storybook/tsconfig.json](libs/ui/.storybook/tsconfig.json)
- [libs/ui/src/lib/activities-table/activities-table.component.html](libs/ui/src/lib/activities-table/activities-table.component.html)
- [libs/ui/src/lib/activities-table/activities-table.component.ts](libs/ui/src/lib/activities-table/activities-table.component.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.component.ts)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.html)
- [libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss](libs/ui/src/lib/assistant/assistant-list-item/assistant-list-item.scss)
- [libs/ui/src/lib/assistant/assistant.component.ts](libs/ui/src/lib/assistant/assistant.component.ts)
- [libs/ui/src/lib/assistant/assistant.html](libs/ui/src/lib/assistant/assistant.html)
- [libs/ui/src/lib/assistant/assistant.scss](libs/ui/src/lib/assistant/assistant.scss)
- [libs/ui/src/lib/assistant/enums/search-mode.ts](libs/ui/src/lib/assistant/enums/search-mode.ts)
- [libs/ui/src/lib/assistant/interfaces/interfaces.ts](libs/ui/src/lib/assistant/interfaces/interfaces.ts)
- [libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts](libs/ui/src/lib/fire-calculator/fire-calculator.component.stories.ts)
- [libs/ui/src/lib/holdings-table/holdings-table.component.html](libs/ui/src/lib/holdings-table/holdings-table.component.html)
- [libs/ui/src/lib/holdings-table/holdings-table.component.ts](libs/ui/src/lib/holdings-table/holdings-table.component.ts)
- [libs/ui/src/lib/line-chart/line-chart.component.stories.ts](libs/ui/src/lib/line-chart/line-chart.component.stories.ts)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.stories.ts)
- [libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts](libs/ui/src/lib/portfolio-proportion-chart/portfolio-proportion-chart.component.stories.ts)
- [libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts](libs/ui/src/lib/premium-indicator/premium-indicator.component.stories.ts)
- [libs/ui/src/lib/services/data.service.ts](libs/ui/src/lib/services/data.service.ts)
- [libs/ui/src/lib/top-holdings/top-holdings.component.html](libs/ui/src/lib/top-holdings/top-holdings.component.html)
- [libs/ui/src/lib/top-holdings/top-holdings.component.scss](libs/ui/src/lib/top-holdings/top-holdings.component.scss)
- [libs/ui/src/lib/top-holdings/top-holdings.component.ts](libs/ui/src/lib/top-holdings/top-holdings.component.ts)
- [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts](libs/ui/src/lib/treemap-chart/treemap-chart.component.ts)
- [libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts](libs/ui/src/lib/trend-indicator/trend-indicator.component.stories.ts)
- [prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql](prisma/migrations/20260321200654_added_index_for_type_to_order/migration.sql)

</details>



This page documents the reusable UI components in the Ghostfolio application, focusing on tables, charts, and dialogs. These components are located in the `libs/ui` directory and are used throughout both the client and public-facing pages to provide consistent, feature-rich user interfaces.

For information about the overall client architecture, see [Frontend (Client) Architecture](#2.2).

## Component Library Overview

Ghostfolio's UI component library consists of standalone Angular components that encapsulate complex functionality for data display and user interaction. The library is organized into several categories:

```mermaid
graph TB
    subgraph "UI Component Library Structure"
        ComponentLibrary["libs/ui Component Library"]
        
        ComponentLibrary --> DataDisplay["Data Display Components"]
        ComponentLibrary --> DataEntry["Data Entry & Dialogs"]
        ComponentLibrary --> Navigation["Navigation Components"]
        ComponentLibrary --> Visualization["Visualization Components"]
        
        DataDisplay --> ActivitiesTable["GfActivitiesTableComponent<br/>Transaction list with CRUD"]
        DataDisplay --> HoldingsTable["GfHoldingsTableComponent<br/>Portfolio holdings"]
        DataDisplay --> ValueComponent["GfValueComponent<br/>Formatted values"]
        
        DataEntry --> CreateActivityDialog["GfCreateOrUpdateActivityDialogComponent"]
        DataEntry --> ImportDialog["GfImportActivitiesDialogComponent"]
        
        Navigation --> HeaderComponent["GfHeaderComponent<br/>Main navigation bar"]
        Navigation --> AssistantComponent["GfAssistantComponent<br/>Filter assistant"]
        
        Visualization --> ProportionChart["GfPortfolioProportionChartComponent<br/>Doughnut charts"]
        Visualization --> TreemapChart["GfTreemapChartComponent<br/>Performance visualization"]
        Visualization --> WorldMapChart["GfWorldMapChartComponent<br/>Geographic visualization"]
    end
```

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-104](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:29-45](), [libs/ui/src/lib/assistant/assistant.component.ts:69-87]()

## Activities Table Component

The `GfActivitiesTableComponent` is a comprehensive data table for displaying and managing portfolio activities (transactions). It is used extensively in the Activities page and other contexts where transaction data needs to be displayed and manipulated.

```mermaid
graph TB
    subgraph "GfActivitiesTableComponent Architecture"
        Component["GfActivitiesTableComponent<br/>libs/ui/src/lib/activities-table"]
        
        Component --> DataSource["MatTableDataSource&lt;Activity&gt;<br/>input.required&lt;dataSource&gt;"]
        Component --> Permissions["Permission Inputs"]
        Component --> Actions["User Actions"]
        Component --> Display["Display Features"]
        
        Permissions --> CreatePermission["@Input() hasPermissionToCreateActivity"]
        Permissions --> DeletePermission["@Input() hasPermissionToDeleteActivity"]
        Permissions --> ExportPermission["@Input() hasPermissionToExportActivities"]
        
        Actions --> ActivityClicked["@Output() activityClicked"]
        Actions --> ActivityDeleted["@Output() activityDeleted"]
        Actions --> ActivityToUpdate["@Output() activityToUpdate"]
        Actions --> Import["@Output() import"]
        Actions --> Export["@Output() export"]
        
        Display --> Columns["displayedColumns (computed)"]
        Display --> Selection["SelectionModel&lt;Activity&gt;"]
        Display --> Pagination["MatPaginator"]
        Display --> Sorting["MatSort"]
        
        Columns --> IconCol["icon"]
        Columns --> NameCol["nameWithSymbol"]
        Columns --> TypeCol["type"]
        Columns --> DateCol["date"]
        Columns --> QuantityCol["quantity"]
        Columns --> ValueCol["value, currency"]
        Columns --> AccountCol["account"]
        Columns --> ActionsCol["actions menu"]
    end
```

### Key Features

The Activities Table provides the following functionality:

1. **Column Display:** Configurable columns including icon, name, type, date, quantity, unit price, fee, value, currency, account, and actions.
2. **Sorting:** Server-side sorting on type, date, quantity, unit price, and fee columns [libs/ui/src/lib/activities-table/activities-table.component.html:101-109]().
3. **Pagination:** Server-side pagination with configurable page size via `MatPaginator` [libs/ui/src/lib/activities-table/activities-table.component.ts:137]().
4. **Selection:** Row selection with checkbox support for bulk operations [libs/ui/src/lib/activities-table/activities-table.component.ts:144]().
5. **CRUD Operations:** View, edit, clone, and delete individual activities [libs/ui/src/lib/activities-table/activities-table.component.ts:123-135]().
6. **Bulk Operations:** Export activities, delete multiple activities, export drafts as ICS [libs/ui/src/lib/activities-table/activities-table.component.html:45-95]().
7. **Draft Indication:** Visual badge for draft activities (future transactions) [libs/ui/src/lib/activities-table/activities-table.component.html:167-169]().
8. **Error Display:** Shows import errors with tooltip messages using `alert-circle-outline` [libs/ui/src/lib/activities-table/activities-table.component.html:136-145]().

For details, see [Activities Table Component](#9.1).

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:105-223](), [libs/ui/src/lib/activities-table/activities-table.component.html:1-213](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:137-171]()

## Chart Components

Ghostfolio uses several chart components for portfolio visualization, built on top of Chart.js with custom styling and theming support.

### Treemap Chart

The `GfTreemapChartComponent` visualizes portfolio performance using a treemap where box size represents allocation and color represents performance.

- **Performance Calculation:** Uses `getAnnualizedPerformancePercent` to determine the color intensity [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:171-181]().
- **Color Logic:** Performance is color-coded using `OpenColor` (green for positive, red for negative) with varying shades based on the range of performance [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:89-160]().
- **Interactivity:** Emits `treemapChartClicked` with `AssetProfileIdentifier` when a segment is selected [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:63]().

### Holdings Table

The `GfHoldingsTableComponent` displays current portfolio positions with allocation and performance metrics.

- **Reactive Data:** Uses Angular `effect` to update `MatTableDataSource` data when the `holdings` input changes [libs/ui/src/lib/holdings-table/holdings-table.component.ts:92-94]().
- **Column Management:** `displayedColumns` are computed based on user permissions for quantities and values [libs/ui/src/lib/holdings-table/holdings-table.component.ts:61-80]().

For details, see [Chart Components](#9.2).

**Sources:** [libs/ui/src/lib/treemap-chart/treemap-chart.component.ts:53-72](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:46-124](), [apps/client/src/app/components/home-holdings/home-holdings.html:35-52]()

## Header and Navigation

The navigation structure is managed by the `GfHeaderComponent`, which includes the main menu and the `GfAssistantComponent`.

### Assistant Component

The `GfAssistantComponent` acts as a global search and filter interface.

```mermaid
graph LR
    subgraph "Assistant Search Flow"
        Input["Search Input<br/>searchFormControl"] --> Search["Search Logic<br/>switchMap"]
        Search --> Results["SearchResults"]
        
        Results --> QuickLinks["Quick Links"]
        Results --> Accounts["Accounts"]
        Results --> Holdings["Holdings"]
        Results --> AssetProfiles["Asset Profiles (Admin)"]
    end
```

- **Global Search:** Searches across accounts, holdings, and asset profiles using `Fuse` [libs/ui/src/lib/assistant/assistant.component.ts:36]().
- **Portfolio Filtering:** Includes `GfPortfolioFilterFormComponent` to manage account, asset class, and tag filters [libs/ui/src/lib/assistant/assistant.component.ts:117-124]().
- **Date Range:** Provides a `dateRangeFormControl` for global portfolio timeframes [libs/ui/src/lib/assistant/assistant.component.ts:106]().

For details, see [Header and Navigation](#9.3).

**Sources:** [libs/ui/src/lib/assistant/assistant.component.ts:88-132](), [libs/ui/src/lib/assistant/assistant.html:6-165]()

## Data Export and Utilities

Ghostfolio provides robust data export capabilities via the `ExportService`.

- **Export Scope:** Supports exporting accounts, activities, custom asset profiles (including market data), and tags [apps/api/src/app/export/export.service.ts:168-254]().
- **Market Data:** For custom asset profiles, it fetches historical market price items to include in the export [apps/api/src/app/export/export.service.ts:133-148]().
- **ICS Service:** The `IcsService` is used in the frontend to export draft activities as calendar events [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:276-286]().

**Sources:** [apps/api/src/app/export/export.service.ts:25-37](), [apps/api/src/app/export/export.controller.ts:34-61](), [apps/client/src/app/pages/portfolio/activities/activities-page.component.ts:1-15]()

## UI Best Practices

1. **Permission Gating:** UI components strictly respect permissions (e.g., `hasPermissionToCreateActivity`) passed down from parent pages [apps/client/src/app/pages/portfolio/activities/activities-page.html:9-13]().
2. **Skeleton Loading:** Use `NgxSkeletonLoaderModule` to provide visual feedback during data fetching [libs/ui/src/lib/holdings-table/holdings-table.component.html:198-207]().
3. **Responsive Design:** Components adapt based on `deviceType` (mobile vs desktop) [libs/ui/src/lib/activities-table/activities-table.component.ts:107]().
4. **Standalone Components:** Most UI components are defined as `standalone: true` for modularity and easier testing.

**Sources:** [libs/ui/src/lib/activities-table/activities-table.component.ts:78-80](), [libs/ui/src/lib/holdings-table/holdings-table.component.ts:29-31]()

---


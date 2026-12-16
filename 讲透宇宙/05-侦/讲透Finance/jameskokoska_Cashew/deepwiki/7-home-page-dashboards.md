<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 7 Home Page & Dashboards · fetched 2026-11-12 -->

# Home Page & Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/pages/editHomePage.dart](budget/lib/pages/editHomePage.dart)
- [budget/lib/pages/homePage/homePage.dart](budget/lib/pages/homePage/homePage.dart)

</details>



The Home Page serves as the central dashboard of the Cashew budget application, engineered to aggregate, compute, and visualize multi-account financial telemetry. The core UI container `HomePage` [`budget/lib/pages/homePage/homePage.dart:44-51`] manages a reactive scroll controller [`budget/lib/pages/homePage/homePage.dart:85-87`], dynamic header animation states [`budget/lib/pages/homePage/homePage.dart:76-77`], and a customizable modular stack of financial widgets configured via `EditHomePage` [`budget/lib/pages/editHomePage.dart:59-64`]. 

For comprehensive documentation on specific charts and metric components, see [Visualizations](#7.1). For details regarding platform widgets, deep links, and launch checks, see [Home Widgets & Integration](#7.2).

## Home Page Architecture & Customization

The home dashboard renders its enabled sections sequentially based on the `appStateSettings["homePageOrder"]` configuration vector [`budget/lib/pages/homePage/homePage.dart:110`]. The stateful wrapper `HomePageState` [`budget/lib/pages/homePage/homePage.dart:53-105`] handles lifecycle events, scroll listener offsets for sticky headers [`budget/lib/pages/homePage/homePage.dart:89-97`], and transaction sliding selector state [`budget/lib/pages/homePage/homePage.dart:78`].

```mermaid
graph TD
    HP["HomePage\n(budget/lib/pages/homePage/homePage.dart)"] --> HPS["HomePageState\n(budget/lib/pages/homePage/homePage.dart)"]
    HPS --> SC["ScrollController\nAnimationControllers"]
    HPS --> EHP["EditHomePage\n(budget/lib/pages/editHomePage.dart)"]
    EHP --> AS["appStateSettings['homePageOrder']"]
    
    subgraph "WidgetsStack"
        HPS --> W1["HomePageWalletSwitcher"]
        HPS --> W2["HomePagePieChart"]
        HPS --> W3["HomePageLineGraph"]
        HPS --> W4["HomePageHeatmap"]
        HPS --> W5["HomeTransactions"]
    end
```

Users can customize section visibility, sorting order, and pinned accounts through `EditHomePage` [`budget/lib/pages/editHomePage.dart:59-64`], which persists layout preferences back into the global `appStateSettings` state dictionary.

Sources:
- `budget/lib/pages/homePage/homePage.dart:44-105`
- `budget/lib/pages/editHomePage.dart:59-71`

## Core Visualizations Overview

The dashboard exposes several analytical components that ingest Drift database streams to render financial metrics. These include categorical spending breakdowns, chronological trend lines, activity heatmaps, net worth calculations, and cash flow summaries.

```mermaid
graph TD
    DB[(Drift Database)] -->|Transactions / Wallets / Budgets| Streams[Reactive Database Streams]
    
    Streams --> PC["HomePagePieChart\n(budget/lib/pages/homePage/homePagePieChart.dart)"]
    Streams --> LG["HomePageLineGraph\n(budget/lib/pages/homePage/homePageLineGraph.dart)"]
    Streams --> HM["HomePageHeatmap\n(budget/lib/pages/homePage/homePageHeatmap.dart)"]
    Streams --> NW["HomePageNetWorth\n(budget/lib/pages/homePage/homePageNetWorth.dart)"]
    Streams --> SS["HomePageAllSpendingSummary\n(budget/lib/pages/homePage/homePageAllSpendingSummary.dart)"]
```

For exhaustive details on calculation algorithms, point-generation logic (`calculatePoints`), custom date filtering, and charting widgets, refer to [Visualizations](#7.1).

Sources:
- `budget/lib/pages/homePage/homePage.dart:5-16`
- `budget/lib/pages/homePage/homePageLineGraph.dart:1-25`

## Home Screen Integration & System Services

Beyond in-app rendering, the dashboard subsystem integrates with host operating systems via home screen widgets, quick actions, app links, notification handlers, and biometric launch checks.

- **Widgets & Launch Handling**: Android and iOS home screen widgets refresh visual summaries and invoke `CheckWidgetLaunch` [`budget/lib/widgets/util/checkWidgetLaunch.dart:41`] upon user interaction.
- **Quick Actions & App Links**: System shortcuts and URI deep-links route users directly to specific workflows, such as transaction creation or account transfers.
- **Biometric Authentication**: Security checks run on app startup via `InitializeBiometrics` to protect sensitive financial dashboards.

For deep-dive documentation on these system-level integrations and handlers, refer to [Home Widgets & Integration](#7.2).

Sources:
- `budget/lib/pages/homePage/homePage.dart:38-42`
- `budget/lib/widgets/util/checkWidgetLaunch.dart:19-45`

---


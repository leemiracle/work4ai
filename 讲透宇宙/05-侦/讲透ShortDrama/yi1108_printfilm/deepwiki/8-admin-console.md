<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 8 Admin Console · fetched 2026-11-12 -->

# Admin Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/App.tsx
- admin/src/components/layout/AdminLayout.tsx
- admin/src/pages/FinanceListPage.tsx

</details>



The Admin Console serves as the operator dashboard and backend control center for the PRINTFILM SaaS platform. It provides centralized control over system configurations, upstream model routing, financial ledgers, user accounts, project workflows, and asynchronous task queues. The console is built as a dedicated React single-page application located in the `admin/` directory [admin/src/App.tsx:34-62]() and operates behind administrative authentication guards `RequireAdmin` [admin/src/App.tsx:24-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Operator Dashboard"] --> B["System Settings & Routing"]
      A --> C["Finance & Daily Ledger"]
      A --> D["User & Project Management"]
      A --> E["Task Queue Monitoring"]
    end

    subgraph "Code Entity Space"
      B --> F["SettingsPage [admin/src/App.tsx:56]"]
      C --> G["FinanceListPage [admin/src/pages/FinanceListPage.tsx:28]"]
      D --> H["UsersPage [admin/src/App.tsx:41]"]
      D --> I["ProjectsPage [admin/src/App.tsx:44]"]
      E --> J["QueuesPage [admin/src/App.tsx:55]"]
      A --> K["DashboardPage [admin/src/App.tsx:40]"]
    end
```
Sources: `[admin/src/App.tsx:24-62]`, `[admin/src/pages/FinanceListPage.tsx:28-165]`

---

## 8.1 Admin Settings & Routing Panels

The administration settings subsystem manages global runtime parameters, encryption keys for upstream AI gateways, model routing catalogs, and site-level configurations. Operators can configure environment variables, secure API secrets, and adjust fallback behaviors directly through dedicated settings panels.

For details, see [Admin Settings & Routing Panels](#8.1).

Sources: `[admin/src/App.tsx:56-56]`

---

## 8.2 Dashboard, Stats & Finance

The dashboard and finance modules aggregate operational metrics, platform KPIs, and monetization ledgers. Operators can view daily financial breakdowns including local charges, calculated costs, token consumption volumes, and official upstream costs synced from TokenFree integration providers [admin/src/pages/FinanceListPage.tsx:27-58]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      T1["Daily Finance Summary"] --> T2["Local Charge vs Cost Calculation"]
      T1 --> T3["TokenFree Cost Sync"]
      T1 --> T4["Profit Margin Analysis"]
    end

    subgraph "Code Entity Space"
      T2 --> T5["FinanceListPage [admin/src/pages/FinanceListPage.tsx:28]"]
      T3 --> T6["syncOfficial [admin/src/pages/FinanceListPage.tsx:47]"]
      T4 --> T7["profitClass [admin/src/pages/FinanceListPage.tsx:21]"]
    end
```
Sources: `[admin/src/pages/FinanceListPage.tsx:21-165]`

For details, see [Dashboard, Stats & Finance](#8.2).

---

## 8.3 Users, Projects & Queues Management

The user and project management panels handle accounts, role assignments, audit logs for published works, and lifecycle controls for both Kepu (short-video) and Drama (AI series) projects [admin/src/components/layout/AdminLayout.tsx:86-118](). Additionally, the task center offers real-time visibility into asynchronous job execution queues and runtime worker pools [admin/src/components/layout/AdminLayout.tsx:122-132]().

For details, see [Users, Projects & Queues Management](#8.3).

Sources: `[admin/src/components/layout/AdminLayout.tsx:86-132]`, `[admin/src/App.tsx:41-55]`

---


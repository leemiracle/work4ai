<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 12 Web UI and Management · fetched 2026-11-22 -->

# Web UI and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/components/Primitives.tsx](ui/src/components/Primitives.tsx)
- [ui/src/pages/Cel.tsx](ui/src/pages/Cel.tsx)
- [ui/src/pages/Costs.tsx](ui/src/pages/Costs.tsx)
- [ui/src/pages/DumpPolicies.tsx](ui/src/pages/DumpPolicies.tsx)
- [ui/src/pages/GetStarted.tsx](ui/src/pages/GetStarted.tsx)
- [ui/src/pages/Home.tsx](ui/src/pages/Home.tsx)
- [ui/src/pages/Logs.tsx](ui/src/pages/Logs.tsx)
- [ui/src/pages/celSampleContext.json](ui/src/pages/celSampleContext.json)
- [ui/src/pages/models/DumpModelsView.tsx](ui/src/pages/models/DumpModelsView.tsx)
- [ui/src/pages/traffic/TrafficConfigDumpPanel.tsx](ui/src/pages/traffic/TrafficConfigDumpPanel.tsx)
- [ui/src/styles.css](ui/src/styles.css)
- [ui/tests/e2e/ui.spec.ts](ui/tests/e2e/ui.spec.ts)

</details>



This page provides a high-level overview of the web interface and management subsystems in Agentgateway, which supply a unified dashboard for testing AI gateway features, managing Model Context Protocol (MCP) servers, configuring traffic routing, and exposing admin APIs [ui/tests/e2e/ui.spec.ts:15-34](), [ui/src/pages/Home.tsx:1-27]().

As a PARENT page, this document outlines core capabilities and system architecture, linking to child pages for in-depth technical details.

---

## Overview and Capabilities

The `agentgateway` web UI and management system enable operators and developers to:
- **Manage LLM Models and Providers**: Configure provider-backed models and routing parameters [ui/tests/e2e/ui.spec.ts:17-20]()
- **Traffic Configuration**: Manage L7 listeners, gateways, and HTTP/TCP routes [ui/tests/e2e/ui.spec.ts:29-31]()
- **Interactive Playgrounds**: Test LLM prompts, MCP capabilities, and evaluate CEL expressions directly within the browser [ui/tests/e2e/ui.spec.ts:24-32]()
- **Client Setup & Cost Catalogs**: Generate integration snippets and manage model pricing catalogs [ui/tests/e2e/ui.spec.ts:25](), [ui/src/pages/Costs.tsx:32-126]()

Sources: [ui/tests/e2e/ui.spec.ts:15-34](), [ui/src/pages/Costs.tsx:32-126]()

---

## Architecture and Data Flow

The architecture bridges the React frontend interface to backend handlers, which interact with configuration stores and model catalogs.

### Diagram: Natural Language to Code Entities (UI Routing & Endpoints)

```mermaid
graph TB
    subgraph "Natural Language: Frontend UI"
        UIOverview["Gateway Overview Page"]
        UILogs["Logs Explorer Page"]
        UIConfig["Config Editor"]
        UIPageHome["HomePage (ui/src/pages/Home.tsx)"]
        UIPageLogs["LogsPage (ui/src/pages/Logs.tsx)"]
        UIPageCel["CelPage (ui/src/pages/Cel.tsx)"]
        UIPageCosts["CostsPage (ui/src/pages/Costs.tsx)"]
    end

    subgraph "Code Entity Space: React Pages & API Integrations"
        SearchLogs["searchLogs (ui/src/pages/Logs.tsx)"]
        EvaluateCel["evaluateCel (ui/src/pages/Cel.tsx)"]
        RefreshBaseCosts["refreshBaseCosts (ui/src/pages/Costs.tsx)"]
    end

    UIPageHome --> UIOverview
    UIPageLogs --> UILogs
    UIPageCel --> EvaluateCel
    UIPageCosts --> RefreshBaseCosts

    UILogs -->|"search logs"| SearchLogs
    UIPageCel -->|"evaluate expression"| EvaluateCel
    UIPageCosts -->|"refresh catalog"| RefreshBaseCosts
```
Sources: [ui/tests/e2e/ui.spec.ts:15-34](), [ui/src/pages/Cel.tsx:26-42](), [ui/src/pages/Costs.tsx:91-108]()

### Diagram: UI Navigation and Page Components

```mermaid
graph TB
    subgraph "Code Entity Space: Navigation and Views"
        Home["HomePage (ui/src/pages/Home.tsx)"]
        Logs["LogsPage (ui/src/pages/Logs.tsx)"]
        Cel["CelPage (ui/src/pages/Cel.tsx)"]
        Costs["CostsPage (ui/src/pages/Costs.tsx)"]
        TrafficDump["TrafficDumpOverview (ui/src/pages/traffic/TrafficConfigDumpPanel.tsx)"]
        DumpPolicies["DumpPoliciesPage (ui/src/pages/DumpPolicies.tsx)"]
    end

    Home --> Logs
    Home --> Cel
    Home --> Costs
    Home --> TrafficDump
    Home --> DumpPolicies
```
Sources: [ui/tests/e2e/ui.spec.ts:15-34](), [ui/src/pages/Home.tsx:27-80](), [ui/src/pages/traffic/TrafficConfigDumpPanel.tsx:66-106](), [ui/src/pages/DumpPolicies.tsx:25-37]()

---

## Child Pages

For comprehensive technical details, refer to the following child pages:

- **12.1 [UI Architecture](#12.1)** — Frontend architecture (Vite + React + TypeScript), component organization, routing, styling, and asset embedding [ui/tests/e2e/ui.spec.ts:33](), [ui/src/styles.css:1-150]()
- **12.2 [Configuration Management UI](#12.2)** — Configuration editing, YAML/JSON schema validation, diffing, and live preview [ui/src/components/Primitives.tsx:47-60]()
- **12.3 [Playground and Client Setup](#12.3)** — MCP/LLM playground, capabilities explorer, client setup instructions, logs, and CEL explorer pages [ui/tests/e2e/ui.spec.ts:24-28](), [ui/src/pages/Cel.tsx:15-74]()
- **12.4 [Admin and Debug APIs](#12.4)** — Admin endpoints, config dump, logging control, profiling, and metrics exposition [ui/src/pages/traffic/TrafficConfigDumpPanel.tsx:66-106](), [ui/src/pages/Costs.tsx:91-108]()

Sources: [ui/tests/e2e/ui.spec.ts:24-33](), [ui/src/styles.css:1-150](), [ui/src/components/Primitives.tsx:47-60](), [ui/src/pages/Cel.tsx:15-74](), [ui/src/pages/traffic/TrafficConfigDumpPanel.tsx:66-106](), [ui/src/pages/Costs.tsx:91-108]()

---


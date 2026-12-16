<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 6 Control Plane UI · fetched 2026-11-19 -->

# Control Plane UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helm/hindsight/Chart.yaml](helm/hindsight/Chart.yaml)
- [hindsight-api/pyproject.toml](hindsight-api/pyproject.toml)
- [hindsight-cli/Cargo.toml](hindsight-cli/Cargo.toml)
- [hindsight-clients/python/pyproject.toml](hindsight-clients/python/pyproject.toml)
- [hindsight-clients/typescript/package.json](hindsight-clients/typescript/package.json)
- [hindsight-control-plane/package.json](hindsight-control-plane/package.json)
- [hindsight-dev/pyproject.toml](hindsight-dev/pyproject.toml)
- [hindsight-embed/hindsight_embed/__init__.py](hindsight-embed/hindsight_embed/__init__.py)
- [hindsight-embed/pyproject.toml](hindsight-embed/pyproject.toml)
- [hindsight-integrations/litellm/pyproject.toml](hindsight-integrations/litellm/pyproject.toml)

</details>



## Purpose and Scope

The Control Plane is the Next.js-based web interface designed for managing Hindsight memory banks, inspecting memory units, tracing retrieval operations, and adjusting agent personalities [hindsight-control-plane/package.json:1-12](). This parent page provides a high-level overview of the UI capabilities, proxy API architecture, internationalization systems, and deployment options. For detailed implementation guides, see the child pages linked throughout this document.

**Sources:** [hindsight-control-plane/package.json:1-12]()

---

## Architecture Overview

The control plane is implemented as a Next.js application located in `hindsight-control-plane/` [hindsight-control-plane/package.json:1-12](). It communicates with the backend Hindsight API via an asynchronous client module and exposes structured views for memories, documents, entities, knowledge bases, and operational metrics.

```mermaid
graph TD
    User[""Natural Language: User Browser Session""] -->|HTTP Request| NextJS[""Next.js App: hindsight-control-plane""]
    NextJS -->|Proxy API Routes| APIClient[""API Client: client""]
    APIClient -->|REST Calls| BackendAPI[""Backend Engine: hindsight-api-slim""]

    subgraph "Code Entity Space"
        NextJS --> Layout[""Layout Component: [locale]/layout.tsx""]
        NextJS --> ProfileView[""Component: BankProfileView""]
        APIClient --> ApiLib[""Module: lib/api.ts""]
    end
```
**Sources:** [hindsight-control-plane/package.json:1-12]()

---

## Features and Navigation

The UI organizes functionality around selected memory banks. Navigation elements allow users to switch between memory exploration, document management, mental models, directives, operations queues, and webhook configurations. 

```mermaid
graph LR
    NL1[""Explore Memories""] --> CE1[""DataView Component""]
    NL2[""Configure Dispositions""] --> CE2[""BankProfileView""]
    NL3[""Trace Searches""] --> CE3[""SearchDebugView & ThinkView""]
    
    subgraph "Code Entity Mapping"
        CE1 --> File1[""src/components/bank-profile-view.tsx""]
        CE2 --> File1
        CE3 --> File2[""src/components/think-view.tsx""]
    end
```
**Sources:** [hindsight-control-plane/package.json:1-12]()

For comprehensive coverage of all interface views, layout structures, and UI patterns, see [Overview and Features](#6.1).

**Sources:** [hindsight-control-plane/package.json:1-12]()

---

## Bank Management and Visualization

Bank administration features allow administrators to provision new memory boundaries, adjust agent disposition sliders (such as `skepticism`, `literalism`, and `empathy`), edit agent missions, and view statistical health dashboards. 

For full details on creating banks, cloning configurations, managing missions, and tracking statistics, see [Bank Management and Visualization](#6.2).

**Sources:** [hindsight-control-plane/package.json:1-12]()

---

## Search Debug and Tracing

The control plane provides debugging tools to inspect retrieval pathways, view recall trace outputs, render graph constellations of entity relationships, and step through agent thought loops via dedicated components like `ThinkView`.

For detailed instructions on profiling retrieval latency and debugging search outcomes, see [Search Debug and Tracing](#6.3).

**Sources:** [hindsight-control-plane/package.json:1-12]()

---

## Internationalization

The control plane utilizes `next-intl` for localized string management across multiple locales [hindsight-control-plane/package.json:61](). Message catalogs support ICU message syntax and are organized into namespace modules to maintain key parity across localizations.

For information on adding translation keys, configuring locale routing, and running parity checks, see [Internationalization](#6.4).

**Sources:** [hindsight-control-plane/package.json:61]()

---

## Deployment Options

The control plane can be deployed as a standard Next.js production service, packaged into a standalone container using built-in standalone scripts [hindsight-control-plane/package.json:16-17](), or bundled as static assets within embedded python packages (`hindsight-embed`) [hindsight-embed/pyproject.toml:22-23]().

For comprehensive multi-container and Kubernetes deployment strategies, see [Deployment](#7).

**Sources:** [hindsight-control-plane/package.json:16-17](), [hindsight-embed/pyproject.toml:22-23]()

---

## Further Reading

- [Overview and Features](#6.1) — Detailed view of bank selectors, memory views, documents, mental models, and directives.
- [Bank Management and Visualization](#6.2) — Configuration UI, disposition traits, mission editors, and statistics dashboards.
- [Search Debug and Tracing](#6.3) — Recall traces, constellation graphs, and performance profiling tools.
- [Internationalization](#6.4) — Locale routing, message catalogs, ICU syntax, and test coverage.

**Sources:** [hindsight-control-plane/package.json:1-12]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 14 Capture Tools — Web Clipper & Figma Plugin · fetched 2026-11-19 -->

# Capture Tools — Web Clipper & Figma Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignBrowserPanel.tsx](apps/web/src/components/DesignBrowserPanel.tsx)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/design-browser-storage.ts](apps/web/src/components/design-browser-storage.ts)
- [apps/web/src/components/design-browser-tools.ts](apps/web/src/components/design-browser-tools.ts)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/src/styles/workspace/design-browser.css](apps/web/src/styles/workspace/design-browser.css)
- [apps/web/tests/components/DesignBrowserPanel.test.tsx](apps/web/tests/components/DesignBrowserPanel.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.webview.test.tsx](apps/web/tests/components/DesignBrowserPanel.webview.test.tsx)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [apps/web/tests/styles/design-browser-styles.test.ts](apps/web/tests/styles/design-browser-styles.test.ts)

</details>



This page serves as the parent overview for the two standalone capture tools in the Open Design (OD) ecosystem: the **Web Clipper browser extension** (`clipper/`) and the **OD Figma Import plugin** (`figma-plugin/`). These tools capture design content from the web and design environments, feeding assets directly into the OD Library via backend ingestion APIs.

For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:
- [Web Clipper Extension](#14.1)
- [Figma Import Plugin](#14.2)

---

## Overview

Open Design provides standalone capture utilities to ingest web pages, elements, design tokens, and Figma vector trees into the local asset library.

- **Web Clipper (`clipper/`)**: A Manifest V3 (MV3) browser extension providing page snapshots, element picking, image extraction, screenshots, design-system extraction, and Figma JSON serialization.
- **Figma Import Plugin (`figma-plugin/`)**: A Figma editor plugin that reads the OD Figma capture intermediate representation (IR) schema and reconstructs editable layers on the canvas.

Captured assets are persisted via the local daemon through SQLite storage managed in `apps/daemon/src/db.ts` and exposed via ingestion routes in `apps/daemon/src/routes/static-resource.ts`.

Sources: [apps/daemon/src/db.ts:26-26](), [apps/daemon/src/routes/static-resource.ts:116-177]()

---

## Web Clipper Browser Extension

The Web Clipper is a multi-browser MV3 extension designed to capture web DOM states and design properties. It communicates securely with the local daemon via loopback-only connections, using probing endpoints like `/api/library/clipper-probe` and ingestion endpoints like `/api/library/ingest`. The `DesignBrowserPanel` component in the web application also provides similar capture capabilities within the in-app browser [apps/web/src/components/DesignBrowserPanel.tsx:193-193]().

Key capabilities covered in detail in the child documentation include:
- Multi-mode capture (Full-page HTML, element/image pickers, screenshots, and design tokens).
- Loopback daemon authentication and local trust boundaries.
- Image inlining budgets and localized asset management via `_locales`.

For complete implementation details, see [Web Clipper Extension](#14.1).

Sources: [apps/web/src/components/DesignBrowserPanel.tsx:193-193]()

---

## OD Figma Import Plugin

The OD Figma Import plugin bridges Figma workspace documents with Open Design workflows. It translates `.od-figma.json` node trees into fully editable Figma frames, texts, vectors, and layout nodes.

Key highlights include:
- Parsing the OD Figma capture intermediate representation (IR) schema.
- Rebuilding node structures with font fallbacks and image re-encoding.
- A streamlined install-then-import workflow coordinated with daemon atoms like `figma-extract`.

For full details on the IR schema and layer reconstruction logic, see [Figma Import Plugin](#14.2).

Sources: [apps/daemon/src/server-context.ts:51-52]()

---

## Daemon Integration & Persistence

Both capture tools rely on backend subsystem routes and database tables to process and store incoming design payloads. The daemon's `registerStaticResourceRoutes` [apps/daemon/src/routes/static-resource.ts:116-177]() handles various resource-related operations, including design system imports.

```mermaid
graph TD
  subgraph "CaptureTools"
    clipper_extension["Web Clipper Extension"] -- "POST /api/library/ingest" --> daemon_api["Daemon API"]
    figma_plugin["Figma Plugin"] -- "Export IR (.od-figma.json)" --> daemon_api
  end

  subgraph "Daemon Subsystem"
    daemon_api --> static_resource_routes["registerStaticResourceRoutes (apps/daemon/src/routes/static-resource.ts)"]
    static_resource_routes --> library_install["installFromTarget (apps/daemon/src/library-install.ts)"]
    static_resource_routes --> design_system_import["importLocalDesignSystemProject / importGitHubDesignSystemProject / importShadcnDesignSystemProject (apps/daemon/src/design-systems/import.ts, apps/daemon/src/design-systems/github-import.ts, apps/daemon/src/design-systems/shadcn-import.ts)"]
  end

  subgraph "Persistence Layer"
    library_install --> sqlite_db["SQLite DB (apps/daemon/src/db.ts)"]
    design_system_import --> sqlite_db
    sqlite_db -- "Table: library_assets" --> asset_records["Asset Records"]
  end
```
*Figure 1: High-level data flow from standalone capture tools through daemon API routes to SQLite persistence.*

Sources: [apps/daemon/src/db.ts:26-26](), [apps/daemon/src/routes/static-resource.ts:116-177](), [apps/daemon/src/library-install.ts:10-10](), [apps/daemon/src/design-systems/import.ts:10-10](), [apps/daemon/src/design-systems/github-import.ts:10-10](), [apps/daemon/src/design-systems/shadcn-import.ts:10-10]()

---

## Asset Ingestion Architecture

The following diagram maps high-level capture concepts to specific code entities within the monorepo:

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    A["Web Page or Figma Canvas"]
  end

  subgraph "Code Entity Space"
    B["clipper/ (MV3 Extension)"]
    C["figma-plugin/ (Figma Plugin)"]
    D["POST /api/design-systems/import/local (apps/daemon/src/routes/static-resource.ts)"]
    E["POST /api/design-systems/import/github (apps/daemon/src/routes/static-resource.ts)"]
    F["POST /api/design-systems/import/shadcn (apps/daemon/src/routes/static-resource.ts)"]
    G["importLocalDesignSystemProject (apps/daemon/src/design-systems/import.ts)"]
    H["importGitHubDesignSystemProject (apps/daemon/src/design-systems/github-import.ts)"]
    I["importShadcnDesignSystemProject (apps/daemon/src/design-systems/shadcn-import.ts)"]
    J["listAllDesignSystems (apps/daemon/src/server-context.ts)"]
    K["DesignSystemSummary (apps/daemon/src/server-context.ts)"]
  end

  A -- "Capture Web Content" --> B
  A -- "Capture Figma Design" --> C
  B -- "Submits data to" --> D
  C -- "Submits data to" --> D
  D -- "Triggers" --> G
  D -- "Triggers" --> H
  D -- "Triggers" --> I
  G --> J
  H --> J
  I --> J
  J -- "Returns" --> K
```
*Figure 2: Association between capture inputs and codebase entities, highlighting design system import paths.*

Sources: [apps/daemon/src/routes/static-resource.ts:101-104](), [apps/daemon/src/routes/static-resource.ts:102-102](), [apps/daemon/src/routes/static-resource.ts:103-103](), [apps/daemon/src/design-systems/import.ts:50-51](), [apps/daemon/src/design-systems/github-import.ts:52-53](), [apps/daemon/src/design-systems/shadcn-import.ts:53-54](), [apps/daemon/src/server-context.ts:51-52]()

---

## Child Pages

- **[Web Clipper Extension](#14.1)** — In-depth coverage of `clipper/`, capture modes, toolbar integration, local daemon trust policies, and inlining rules.
- **[Figma Import Plugin](#14.2)** — Detailed documentation on `figma-plugin/`, the OD Figma IR schema, layer rebuilding, and font/image handling.

---

### Sources:
- [apps/daemon/src/server-context.ts:51-52]() (Daemon context for listing design systems)
- [apps/daemon/src/routes/static-resource.ts:116-177]() (Daemon routes for static resource management, including design system imports)
- [apps/daemon/src/db.ts:26-26]() (Database schema for persistence)
- [apps/daemon/src/library-install.ts:10-10]() (Library installation logic)
- [apps/daemon/src/design-systems/import.ts:50-51]() (Local design system import function)
- [apps/daemon/src/design-systems/github-import.ts:52-53]() (GitHub design system import function)
- [apps/daemon/src/design-systems/shadcn-import.ts:53-54]() (Shadcn design system import function)
- [apps/web/src/components/DesignBrowserPanel.tsx:193-193]() (Web browser panel for capture)

---


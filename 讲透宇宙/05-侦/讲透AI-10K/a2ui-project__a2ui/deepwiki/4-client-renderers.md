<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 4 Client Renderers · fetched 2026-11-19 -->

# Client Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/ecosystem/a2ui-in-the-world.md](docs/public/ecosystem/a2ui-in-the-world.md)
- [docs/public/ecosystem/renderers.md](docs/public/ecosystem/renderers.md)
- [docs/public/guides/a2ui-in-mcp-apps.md](docs/public/guides/a2ui-in-mcp-apps.md)
- [docs/public/guides/a2ui_over_mcp.md](docs/public/guides/a2ui_over_mcp.md)
- [docs/public/guides/client-setup.md](docs/public/guides/client-setup.md)
- [docs/public/guides/renderer-development.md](docs/public/guides/renderer-development.md)
- [docs/public/reference/agents.md](docs/public/reference/agents.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/README.md](samples/community/mcp/a2ui-over-mcp-recipe/README.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/server.py](samples/community/mcp/a2ui-over-mcp-recipe/server.py)
- [typescript/core/web_core/src/universal/a2ui-controller.test.ts](typescript/core/web_core/src/universal/a2ui-controller.test.ts)
- [typescript/core/web_core/src/universal/a2ui-controller.ts](typescript/core/web_core/src/universal/a2ui-controller.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.test.ts](typescript/core/web_core/src/universal/a2ui-lit-element.test.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.ts](typescript/core/web_core/src/universal/a2ui-lit-element.ts)
- [typescript/renderers/lit/CHANGELOG.md](typescript/renderers/lit/CHANGELOG.md)
- [typescript/renderers/lit/src/surface/a2ui-surface.ts](typescript/renderers/lit/src/surface/a2ui-surface.ts)
- [typescript/renderers/lit/src/tests/a2ui-surface.test.ts](typescript/renderers/lit/src/tests/a2ui-surface.test.ts)
- [typescript/renderers/react/CHANGELOG.md](typescript/renderers/react/CHANGELOG.md)
- [typescript/renderers/react/src/A2uiSurface.tsx](typescript/renderers/react/src/A2uiSurface.tsx)
- [typescript/renderers/react/src/node-view.tsx](typescript/renderers/react/src/node-view.tsx)
- [typescript/renderers/react/tests/v0_9/adapter.test.tsx](typescript/renderers/react/tests/v0_9/adapter.test.tsx)
- [typescript/renderers/react/tests/v0_9/node-surface.test.tsx](typescript/renderers/react/tests/v0_9/node-surface.test.tsx)

</details>



This page provides an overview of the client renderer architecture in A2UI. Renderers are responsible for transforming declarative JSON messages from an agent into native, interactive user interface components. To ensure consistency across different frontend frameworks, the architecture is split into a shared core logic package (`@a2ui/web_core`) and framework-specific implementations for Web (Angular, React, Lit), Mobile/Desktop (Flutter via `dart/a2ui_flutter`), and Native Apple platforms (SwiftUI) [docs/public/guides/client-setup.md:25-29]().

For details, see the child pages:
- [web_core: Shared Renderer Logic](#4.1) — Deep dive into typescript/core/web_core: MessageProcessor, surface/data models, resolution, Preact-signal reactivity, expression engine, schema loader, Zod validation, universal custom elements, v0_8/v0_9/v1_0 modules.
- [Angular Renderer](#4.2) — typescript/renderers/angular: ComponentBinder signal bridge, BoundProperty, BasicCatalog components, ComponentHostComponent recursion, provideA2Ui, and the explorer/test tooling.
- [Lit Renderer](#4.3) — typescript/renderers/lit: A2uiLitElement base class, A2uiController reactive controller, BasicCatalog elements, layout components, markdown directive, universal web components.
- [React Renderer](#4.4) — typescript/renderers/react: component implementation factory, ChildList, catalog implementations, markdown context, visual-parity testing.
- [Flutter Renderer (dart/a2ui_flutter)](#4.5) — The in-repo Flutter renderer: A2uiSurface widget, NodeView, basic catalog widgets (Button, Card, List, Modal, media inputs), test harnesses and the codebase blueprint.
- [SwiftUI Renderer](#4.6) — swift/swiftui: A2UISwiftUI Surface and ComponentNodeView, BasicCatalog SwiftUI views, DataBinding+SwiftUI bridging, accessibility modifiers, integration/stress tests, and the sample client.
- [Markdown Renderer (@a2ui/markdown-it)](#4.7) — The @a2ui/markdown-it package: markdown-it wrapped with DOMPurify for agent-generated text, and integration with Text components across renderers.

## Renderer Architecture & Shared Core

The rendering pipeline follows a "Shared Core, Native View" pattern. The core web logic handles complex state management, message processing, and protocol rules, while framework-specific renderers map that state to native widgets [docs/public/guides/client-setup.md:25-29]().

Title: Renderer Dependency Graph
```mermaid
graph TD
    subgraph Core ["Logic Layer"]
        WC["@a2ui/web_core"]
        MD["@a2ui/markdown-it"]
    end

    subgraph Frameworks ["Framework Implementation Layer"]
        ANG["@a2ui/angular"]
        REA["@a2ui/react"]
        LIT["@a2ui/lit"]
        FLU["Flutter GenUI SDK"]
        SWI["SwiftUI Renderer"]
    end

    ANG --> WC
    REA --> WC
    LIT --> WC
    FLU -.-> WC
    SWI -.-> WC

    ANG -.-> MD
    REA -.-> MD
    LIT -.-> MD
```
Sources: [docs/public/guides/client-setup.md:25-29]()

## Framework-Specific Renderers Overview

A2UI supports multiple official and ecosystem renderer implementations across web and mobile platforms [docs/public/guides/client-setup.md:9-12]().

| Package / Framework | Platform | Supported Protocols | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Angular** (`@a2ui/angular`) | Web | v0.8, v0.9.1 | Uses `ComponentBinder` signal bridge and `ComponentHostComponent` recursion [docs/public/guides/client-setup.md:49-60](). |
| **React** (`@a2ui/react`) | Web | v0.8, v0.9.1 | Employs component implementation factory and hooks like `useA2UI()` [docs/public/guides/client-setup.md:117-128](). |
| **Lit** (`@a2ui/lit`) | Web | v0.8, v0.9.1 | Uses `A2uiLitElement` base class (`A2uiSurface`) and `A2uiController` reactive controller [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49](), [docs/public/guides/client-setup.md:35-46](). |
| **Flutter** (`GenUI SDK`) | Mobile / Desktop / Web | v0.8, v0.9.1 | High-performance native widgets via `dart/a2ui_flutter` [docs/public/guides/client-setup.md:131-137](). |
| **SwiftUI** | iOS / macOS | v0.8, v0.9.1 | Native Apple UI integration via `swift/swiftui`. |

For individual framework details, see [Angular Renderer](#4.2), [Lit Renderer](#4.3), [React Renderer](#4.4), [Flutter Renderer (dart/a2ui_flutter)](#4.5), and [SwiftUI Renderer](#4.6).

Sources: [docs/public/guides/client-setup.md:9-137](), [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49]()

## System-to-Code Entity Mapping

The diagrams below bridge high-level protocol and rendering concepts to concrete code entities across the codebase.

Title: System-to-Code Entity Mapping
```mermaid
graph LR
    subgraph Protocol ["Protocol Concepts"]
        Msg["A2UI Message"]
        Surface["Surface Model"]
        Binding["Data Binding"]
        Catalog["Catalog Components"]
    end

    subgraph Code ["Code Entities"]
        MP["MessageProcessor (@a2ui/web_core)"]
        SM["SurfaceModel (@a2ui/web_core)"]
        AS["A2uiSurface (Lit / React)"]
        AC["A2uiController (@a2ui/lit)"]
    end

    Msg --> MP
    Surface --> SM
    SM --> AS
    SM --> AC
    Binding --> AC
    Catalog --> AS
```
Sources: [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-55](), [typescript/renderers/react/src/A2uiSurface.tsx:42-44]()

Title: Renderer Component Implementation Mapping
```mermaid
graph TD
    subgraph WebCore ["@a2ui/web_core"]
        CAPI["ComponentApi"]
        DV["DynamicValue"]
    end

    subgraph React ["@a2ui/react"]
        CCI["createComponentImplementation"]
        ASR["A2uiSurface"]
    end

    subgraph Lit ["@a2ui/lit"]
        ALE["A2uiLitElement"]
        LSU["A2uiSurface"]
    end

    CAPI --> CCI
    CAPI --> ALE
    DV --> ASR
    DV --> LSU
```
Sources: [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49](), [typescript/renderers/react/src/A2uiSurface.tsx:42-44]()

---


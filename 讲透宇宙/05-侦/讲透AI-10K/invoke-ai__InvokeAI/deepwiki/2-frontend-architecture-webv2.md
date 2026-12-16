<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 2 Frontend Architecture (webv2) · fetched 2026-11-19 -->

# Frontend Architecture (webv2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts)

</details>



This page provides an overview of the webv2 React 19 + Vite application architecture for InvokeAI. The frontend is organized into strict module groups (`app`, `platform`, `workbench`, `features`), governed by automated dependency-policy static analysis and performance gates. For detailed technical specifications, refer to the child pages:
- [Application Bootstrap & Module Boundaries](#2.1)
- [API Integration & Schema](#2.2)
- [Build System, Testing & Performance Gates](#2.3)
- [Workbench Shell, State & Settings](#2.4)

Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-12](), [invokeai/frontend/webv2/package.json:1-108]()

## Module Groups and Dependency Direction

The webv2 codebase enforces a strict unidirectional dependency graph across four top-level module groups:
- `app/`: Application bootstrap, provider assembly, routing, and composition roots (`app/main.tsx`, `app/router.tsx`) [invokeai/frontend/webv2/ARCHITECTURE.md:5](), [invokeai/frontend/webv2/ARCHITECTURE.md:25]().
- `platform/`: Domain-neutral application infrastructure (transport primitives, socket mechanics, state utilities, query client, theme system) [invokeai/frontend/webv2/ARCHITECTURE.md:6](), [invokeai/frontend/webv2/ARCHITECTURE.md:26-32]().
- `workbench/`: Atomic project aggregate, layout, shell, and the canvas engine/operations runtimes [invokeai/frontend/webv2/ARCHITECTURE.md:7]().
- `features/<domain>/`: Domain-specific behavior exposed exclusively through registered top-level public interfaces (`features/<domain>/index.ts`) [invokeai/frontend/webv2/ARCHITECTURE.md:8]().

The strict dependency rule mandates that execution flows downward: `app -> workbench/features -> platform` [invokeai/frontend/webv2/ARCHITECTURE.md:12](). Features cannot depend on `app` or `workbench`, and pure feature cores remain completely free of transport, React, or UI dependencies [invokeai/frontend/webv2/ARCHITECTURE.md:14-16]().

```mermaid
graph TD
    subgraph "Application"
        app["app/main.tsx"]
    end
    
    subgraph "Workbenches & Features"
        workbench["workbench/"]
        features["features/<domain>/"]
    end
    
    subgraph "Platform Infrastructure"
        platform["platform/"]
    end
    
    app --> workbench
    app --> features
    workbench --> platform
    features --> platform
```
Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-18](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts:1-44]()

## Dependency Policy Enforcement

Architecture integrity is continuously verified via static analysis tests executed through `pnpm architecture:check` [invokeai/frontend/webv2/package.json:10](). The test runner parses TypeScript abstract syntax trees (ASTs) to reject:
- Cross-feature implementation bypasses (forcing imports through `src/architecture/featureInterfaces.ts`) [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:73-80]().
- Direct imports of private canvas engine internals (enforcing usage of `@workbench/canvas-engine/api` or `@workbench/canvas-operations/api`) [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:82-92]().
- Purity violations where pure-core modules import React, Chakra UI, or transport layers [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:126-130]().

Sources: [invokeai/frontend/webv2/package.json:10](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:64-145]()

## Child Pages & Detailed Topics

For deeper technical breakdowns, inspect the following child pages:
- **[Application Bootstrap & Module Boundaries](#2.1)** — Covers `app/main.tsx` boot sequence, routing, composition roots, feature public interfaces, pure-core rules, and the `dependencyPolicy` static analysis tests.
- **[API Integration & Schema](#2.2)** — Covers OpenAPI schema generation (`frontend/api/openapi.json`, `schema.ts`), typed query layer, invocation submission contracts, and Socket.IO event handling.
- **[Build System, Testing & Performance Gates](#2.3)** — Covers Vite/Rolldown chunking configuration, pnpm workspace patches, browser smoke tests, mock backend fixtures, accessibility journeys, and performance baselines.
- **[Workbench Shell, State & Settings](#2.4)** — Covers the workbench store/state, projects, layout presets, settings store, command palette, hotkeys catalog, and dialogs.

Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-43](), [invokeai/frontend/webv2/package.json:1-52]()

---


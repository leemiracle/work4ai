<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 15 Version History and Migration · fetched 2026-11-19 -->

# Version History and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)

</details>



This page documents the version history of Stagehand across major releases, architectural shifts, and migration paths between versions. As a PARENT page, it provides a high-level overview of version milestones, changelogs, upgrade paths, and legacy features, leaving deep technical guidance to the child pages.

For a detailed changelog, see [Changelog and Release Notes](#15.1). For upgrade walkthroughs, see [Migration Guides](#15.2). For legacy architecture references, see [Legacy v2/v3 Feature Reference](#15.3).

---

## Overview of Stagehand Evolution

Stagehand follows semantic versioning (`MAJOR.MINOR.PATCH`) across its SDK packages (`@browserbasehq/stagehand`, `stagehand` Python, and `stagehand` Go) as reflected in package metadata and generated files [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]().

The framework has evolved from a Playwright-dependent TypeScript utility into a protocol-first, multi-language SDK ecosystem driven by a shared JSON-RPC specification (`stagehand.v4.json`). Major milestones include the introduction of AI primitives (`act`, `extract`, `observe`), progressive removal of autonomous agent modes (`agent()`), and the transition to a multi-language parity SDK with a unified protocol and runtime.

```mermaid
timeline
    title "Stagehand Evolution Timeline"
    section "v1.x - v2.x"
        "Foundation" : "Initial act, extract, observe primitives"
        "Autonomy" : "Introduction of agent() and CUA support"
    section "v3.x (Universal)"
        "v3.0.0" : "Framework Agnostic" : "Removed Playwright dependency"
        "v3.7.0" : "Security & Models" : "Domain policies and Gemini Flash support"
    section "v4.x (Protocol-First)"
        "v4.0.0" : "Multi-Language" : "TypeScript, Python, and Go SDK parity"
                 : "Architecture" : "Shared stagehand.v4.json protocol, protocol-first architecture"
        "v4.2.0" : "PDFs & Timeouts" : "Page PDF export, clientOptions, and per-call locator timeouts"
```

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]()

---

## 15.1. Changelog and Release Notes

The changelog tracks releases across the monorepo packages, including the TypeScript SDK, Python SDK, Go SDK, extension runtime, and CLI. The v4.0.0 release marked the protocol-first redesign introducing full TypeScript/Python/Go SDK parity powered by a shared JSON-RPC protocol (`stagehand.v4.json`). Subsequent releases like v4.2.0 introduced features such as page PDF export across all SDKs [CHANGELOG.md:10-10](), `clientOptions` for browser launches [CHANGELOG.md:12-12](), and robust per-call locator timeouts [CHANGELOG.md:33-33]().

Below is a simplified mapping of natural language operations to code entities illustrating the v4 release architecture:

#### Natural Language to Code Entity Mapping (v4 Release Architecture)

```mermaid
graph TD
    subgraph "Natural Language Space"
        "NL_Act"["'Click the checkout button'"]
        "NL_Extract"["'Extract pricing table'"]
    end

    subgraph "Protocol Layer (Shared)"
        "ProtocolSchema"["stagehand.v4.json"]
        "JsonRpc"["JSON-RPC Router"]
    end

    subgraph "Code Entity Space (SDKs)"
        "TsSdk"["@browserbasehq/stagehand"]
        "PySdk"["stagehand (Python SDK)"]
        "GoSdk"["stagehand (Go SDK)"]
    end

    subgraph "Browser Runtime"
        "ServiceWorker"["Extension Service Worker"]
        "CdpConnection"["Chrome DevTools Protocol"]
    end

    "NL_Act" --> "TsSdk"
    "NL_Extract" --> "PySdk"
    "TsSdk" --> "ProtocolSchema"
    "PySdk" --> "ProtocolSchema"
    "GoSdk" --> "ProtocolSchema"
    "ProtocolSchema" --> "JsonRpc"
    "JsonRpc" --> "ServiceWorker"
    "ServiceWorker" --> "CdpConnection"
```

For detailed release notes, including patch changes and CLI package updates, refer to [Changelog and Release Notes](#15.1).

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## 15.2. Migration Guides

Upgrading between major versions involves structural changes to how browser sessions and AI primitives are invoked. The jump from v3 to v4 entails:

- Dropping the legacy autonomous `agent()` method in favor of the `Stagehand.create()` factory and explicit browser factory usage.
- Transitioning to a protocol-first architecture with unified cross-language APIs.
- Adopting updated `act()`, `extract()`, and `observe()` usage with refined result data shapes.
- Leveraging the new `StagehandBrowser` abstraction for browser session lifecycle management.
  
Stagehand v4 also aligns multi-language SDKs (TypeScript, Python, Go) on consistent patterns driven by the shared `stagehand.v4.json` protocol schema.

#### Integration Entity Mapping Across SDKs

```mermaid
graph LR
    subgraph "Agent Frameworks"
        "MastraFacade"["@mastra/core"]
        "VercelAi"["Vercel AI SDK"]
        "EveFacade"["Eve Integration"]
    end

    subgraph "Stagehand Facade Layer"
        "IntegrationsCore"["@browserbasehq/stagehand-integrations"]
        "StdioServer"["stdio-server.mjs"]
    end

    subgraph "Core SDK"
        "StagehandCreate"["Stagehand.create()"]
        "StagehandBrowser"["StagehandBrowser"]
    end

    "MastraFacade" --> "IntegrationsCore"
    "VercelAi" --> "IntegrationsCore"
    "EveFacade" --> "IntegrationsCore"
    "IntegrationsCore" --> "StdioServer"
    "StdioServer" --> "StagehandCreate"
    "StagehandCreate" --> "StagehandBrowser"
```

See [Migration Guides](#15.2) for step-by-step instructions covering migration paths from v3→v4 (including `agent()` removal), v2→v3, Playwright→v4, and browser-use→v4.

**Sources:** [CHANGELOG.md:1-40](), [packages/integrations/core/package.json:2-8](), [packages/integrations/mastra/package.json:12-16](), [packages/integrations/vercel-ai/package.json:12-16](), [packages/integrations/eve/package.json:13-19]()

---

## 15.3. Legacy v2/v3 Feature Reference

Legacy features from v2 and v3 remain documented in archived packages/docs and include:

- The `agent()` / Computer Use Automation (CUA) modes which provided autonomous browser agent interaction patterns now deprecated in v4.
- DOM mode versus hybrid extraction modes — earlier approaches to data extraction now superseded by schema-driven extraction and the protocol-first design.
- Integration support for Convex, LangChain, and CrewAI frameworks predating the unified facade pattern.
- Language SDK references reflecting pre-protocol code structure.

For legacy feature references and advanced architectures from older versions, see [Legacy v2/v3 Feature Reference](#15.3).

**Sources:** [CHANGELOG.md:1-40]()

---

## Child Pages Summary

- **[Changelog and Release Notes](#15.1)** — Changelog across versions with detailed notes for major releases (v4.x protocol-first redesign, v3 features), including the CLI package changelog.
- **[Migration Guides](#15.2)** — Migration guides: v3→v4 (agent() removal, Stagehand.create(), browser factories, result shapes), v2→v3, Playwright→v4, and browser-use→v4.
- **[Legacy v2/v3 Feature Reference](#15.3)** — Reference for legacy v2/v3 features still documented in packages/docs/v2 and v3: agent()/CUA modes, DOM vs hybrid modes, Convex/LangChain/CrewAI integrations, and older SDK language pages.

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]()

---


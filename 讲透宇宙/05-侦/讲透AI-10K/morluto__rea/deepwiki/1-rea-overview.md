<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 1 REA Overview · fetched 2026-11-19 -->

# REA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/index.md](docs/index.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [server.json](server.json)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/generatedPackageMetadata.ts](src/generatedPackageMetadata.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)

</details>



REA (Reverse Engineer Anything) is a local-only CLI and Model Context Protocol (MCP) server engineered to provide coding agents and developers with deep reverse-engineering capabilities. It supports analyzing native binaries, managed assemblies (.NET), JavaScript and Electron applications, browsers, Android packages, and firmware, translating low-level operations into structured, verifiable evidence [package.json:1-32](), [README.md:8-64]().

## Purpose and Scope

REA bridges the gap between high-level agentic workflows and low-level binary analysis. By running entirely locally, it protects proprietary or sensitive targets while exposing a unified JSON-RPC MCP interface and terminal command surface [package.json:41-44](), [README.md:52-70]().

Sources: [package.json:1-44](), [README.md:8-70]()

## Architecture at a Glance

REA is structured as a layered ESM TypeScript application where dependencies flow inward. Domain semantics and contracts reside at the core, bounded by provider adapters, shared application workflows, and outer CLI/MCP server adapters.

**Diagram: Natural Language to Code Entity Architecture Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["CodingAgentInstruction"]
    end

    subgraph "REA Code Entity Space"
        CLI["scripts/rea.mjs"]
        Server["src/main.ts"]
        ServerFactory["src/server/createServer.ts"]
        CapabilityInv["src/application/CapabilityInventory.ts"]
    end

    Agent --> CLI
    CLI --> Server
    Server --> ServerFactory
    ServerFactory --> CapabilityInv
```
Sources: [package.json:41-44](), [src/application/CapabilityInventory.ts:1-124]()

**Diagram: Layered Architecture Flow**
```mermaid
graph TD
    Adapter["CLI/MCP Adapters (src/cli.ts, src/main.ts)"] --> App["Application Layer (src/application/)"]
    App --> Contracts["Contracts Layer (src/contracts/)"]
    Contracts --> Domain["Domain Layer (src/domain/)"]
    Domain --> Providers["Providers Layer (src/providers/)"]
```
Sources: [package.json:1-44](), [src/application/CapabilityInventory.ts:1-124]()

## Tool Families and Capabilities

REA exposes an extensive catalog of tools organized across specific analysis families, ranging from direct proxy primitives to complex workflows, session management, and artifact readers [package.json:15-32]().

**Diagram: Natural Language to Code Entity Tool Space Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["PromptAnalyzeFunction"]
    end

    subgraph "REA Code Entity Space"
        ToolContracts["src/contracts/toolContracts.ts"]
        ToolEffects["src/contracts/toolEffects.ts"]
        CreateServer["src/server/createServer.ts"]
    end

    Task --> ToolContracts
    ToolContracts --> ToolEffects
    ToolEffects --> CreateServer
```
Sources: [src/contracts/toolContracts.ts:1-1]() [src/contracts/toolEffects.ts:1-45](), [src/server/createServer.ts:1-105]()

## Child Pages Navigation

For detailed technical references and implementation internals, refer to the child pages:

- **Getting Started**: Install via `npx` or `npm`, run `rea setup`, `rea doctor`, `rea update`, `rea uninstall`, connect coding agents (Claude Code, Codex, Cursor, Gemini, VS Code), and install optional providers. For details, see [Getting Started](#1.1).
- **Configuration Reference**: Environment variables, `AppConfig` and `parseConfig` parsing logic, client configuration documents and dialects, identity and product catalog digests, cache and state paths, and logging levels. For details, see [Configuration Reference](#1.2).
- **Setup, Doctor and Uninstall Internals**: How `runSetup`'s plan/apply state machine operates, `SetupHost`, `SetupSkill`, `Doctor` diagnostics, client registration status, update maintenance, and uninstall work internally. For details, see [Setup, Doctor and Uninstall Internals](#1.3).

Sources: [package.json:1-48](), [src/application/CapabilityInventory.ts:1-124]()

---


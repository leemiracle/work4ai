<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · extra page TypeScript SDK & Programmatic Clients · fetched 2026-11-19 -->

# TypeScript SDK & Programmatic Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/extensions/ai-memory-models/codeql-pack.yml](.github/codeql/extensions/ai-memory-models/codeql-pack.yml)
- [.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml)
- [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml)
- [companions/ai-memory-client/src/lib.rs](companions/ai-memory-client/src/lib.rs)
- [companions/ai-memory-importer/src/agentmemory/export.rs](companions/ai-memory-importer/src/agentmemory/export.rs)
- [companions/ai-memory-importer/src/agentmemory/mod.rs](companions/ai-memory-importer/src/agentmemory/mod.rs)
- [companions/ai-memory-ts/CHANGELOG.md](companions/ai-memory-ts/CHANGELOG.md)
- [companions/ai-memory-ts/README.md](companions/ai-memory-ts/README.md)
- [companions/ai-memory-ts/docs/arguments.md](companions/ai-memory-ts/docs/arguments.md)
- [companions/ai-memory-ts/schema/tools.json](companions/ai-memory-ts/schema/tools.json)
- [companions/ai-memory-ts/src/capabilities.ts](companions/ai-memory-ts/src/capabilities.ts)
- [companions/ai-memory-ts/src/client.ts](companions/ai-memory-ts/src/client.ts)
- [companions/ai-memory-ts/src/core.ts](companions/ai-memory-ts/src/core.ts)
- [companions/ai-memory-ts/src/coverage.ts](companions/ai-memory-ts/src/coverage.ts)
- [companions/ai-memory-ts/src/types.ts](companions/ai-memory-ts/src/types.ts)
- [companions/ai-memory-ts/test/integration/reads.test.ts](companions/ai-memory-ts/test/integration/reads.test.ts)
- [companions/ai-memory-ts/test/unit/client.test.ts](companions/ai-memory-ts/test/unit/client.test.ts)
- [companions/ai-memory-ts/test/unit/transport.test.ts](companions/ai-memory-ts/test/unit/transport.test.ts)
- [crates/ai-memory-cli/src/commands/recovery.rs](crates/ai-memory-cli/src/commands/recovery.rs)
- [crates/ai-memory-cli/src/commands/user.rs](crates/ai-memory-cli/src/commands/user.rs)
- [crates/ai-memory-cli/tests/suite/repo_layout.rs](crates/ai-memory-cli/tests/suite/repo_layout.rs)
- [crates/ai-memory-wiki/src/ledger.rs](crates/ai-memory-wiki/src/ledger.rs)

</details>



## Purpose and Scope

This page details the design, implementation, and usage of the **TypeScript SDK** (`companions/ai-memory-ts`) and the **Rust client crate** (`ai-memory-client`) companion projects. These companions enable programmatic access to ai-memory's storage, query, and handoff features via typed, scoped, and error-aware client libraries.

The SDKs wrap the server's Model Context Protocol (MCP) tools and HTTP REST APIs, offering abstractions, typed exceptions, and validations without requiring direct storage manipulation or agent hook execution.

Sources: 
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/CHANGELOG.md:1-53` []()

---

## 1. Overview of TypeScript SDK and Rust Client Crate

### 1.1 Companion Project Role
- **Core Separation:** ai-memory core is a single binary managing the Markdown wiki, SQLite store, and MCP interfaces. Companion crates provide clients built strictly on public HTTP and MCP surfaces without opening storage files.
- **TypeScript SDK (`companions/ai-memory-ts`):** Used by editor plugins, TypeScript agents, and web tools for typed RPC operations [companions/ai-memory-ts/CHANGELOG.md:41-52]().
- **Rust Client Crate (`companions/ai-memory-client`):** Provides internal privacy functions, credential scrubbing, and typed wrappers for Rust-native importers and relays.

Sources: 
- `companions/ai-memory-ts/CHANGELOG.md:41-53` []()

### 1.2 Client SDK Design Goals
- **Fully Typed Interfaces:** Mappings for MCP tools, REST endpoints, and identity discovery (`AiMemoryClient`, `PagesNamespace`) [companions/ai-memory-ts/src/client.ts:1-165]() [companions/ai-memory-ts/src/types.ts:1-92]().
- **Typed Error Taxonomy:** Explicit exception classes (`PreconditionFailedError`, `ArgumentError`, `ProtocolError`) for robust error management [companions/ai-memory-ts/test/unit/client.test.ts:88-95]() [companions/ai-memory-ts/src/core.ts:16]().
- **Scope Enforcement:** Workspace and project 3-tuple validation on client method arguments via `scope.ts` and `Core.scope()` [companions/ai-memory-ts/src/core.ts:118-121]().

Sources:
- `companions/ai-memory-ts/src/client.ts:1-165` []()
- `companions/ai-memory-ts/src/core.ts:16-121` []()
- `companions/ai-memory-ts/test/unit/client.test.ts:88-95` []()

---

## 2. The TypeScript SDK `companions/ai-memory-ts`

### 2.1 Core Classes and Plumbing
- **`AiMemoryClient` (`src/client.ts`)**: Central client class managing namespace access (`pages`, `handoffs`, `messages`), scope resolution, and initialization [companions/ai-memory-ts/src/client.ts:1-165]().
- **`Core` (`src/core.ts`)**: Manages session handshakes via `Core.#initialize`, tool schema indexing via `Core.toolIndex()`, and JSON-RPC invocation via `Core.invoke()` and `Core.callTool()` [companions/ai-memory-ts/src/core.ts:107-194]().
- **`PagesNamespace` (`src/client.ts`)**: Implements `write()`, `patch()`, `read()`, and `delete()` methods, translating camelCase arguments to server wire formats [companions/ai-memory-ts/src/client.ts:164-216]() [companions/ai-memory-ts/src/types.ts:56-186]().

Sources:
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/types.ts:56-186` []()

### 2.2 Schema and Coverage Validation
- **Tool Coverage Registry (`src/coverage.ts`)**: Classifies server tools as wrapped or unwrapped, enumerating valid wire arguments and checking them against `schema/tools.json` [companions/ai-memory-ts/src/coverage.ts:11-217]() [companions/ai-memory-ts/schema/tools.json:1-60]().
- **Branded Types (`src/types.ts`)**: Defines `UntrustedText` to remind consumers that memory data is historical context, not direct executable instructions [companions/ai-memory-ts/src/types.ts:17-24]().

Sources:
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-ts/schema/tools.json:1-60` []()
- `companions/ai-memory-ts/src/types.ts:17-24` []()

---

## 3. The Rust Client Crate `companions/ai-memory-client`

### 3.1 Importers and Privacy Functions
- The Rust client and importer modules (`companions/ai-memory-importer/src/agentmemory/mod.rs`) perform validation on destination prefixes (`validate_dest_prefix`), sanitize record IDs (`validate_id`), and check for embedded credentials via `ai_memory_client::reject_sensitive()` [companions/ai-memory-importer/src/agentmemory/mod.rs:86-142]().
- Path confinement is enforced via CodeQL-modeled barriers such as `ai_memory_wiki::confinement::tree_path` [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-27]().

Sources:
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()
- `.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-28` []()

---

## 4. Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Natural Language Execution to TypeScript SDK Code Entities

```mermaid
flowchart TD
  Agent["AgentOrToolWorkspace (\"Natural Language / CLI Space\")"]
  SDK["AiMemoryClient (\"companions/ai-memory-ts/src/client.ts\")"]
  Core["CoreClass (\"companions/ai-memory-ts/src/core.ts\")"]
  PagesNs["PagesNamespace (\"companions/ai-memory-ts/src/client.ts\")"]
  ScopeMod["resolveScope (\"companions/ai-memory-ts/src/scope.ts\")"]
  Transport["TransportLayer (\"companions/ai-memory-ts/src/transport.ts\")"]
  Coverage["TOOL_COVERAGE (\"companions/ai-memory-ts/src/coverage.ts\")"]
  Schema["ToolsJsonSchema (\"companions/ai-memory-ts/schema/tools.json\")"]
  Server["AiMemoryServerMCP (\"/mcp endpoint\")"]

  Agent -->|"invokes methods"| SDK
  SDK --> Core
  SDK --> PagesNs
  PagesNs --> ScopeMod
  Core --> Coverage
  Coverage --> Schema
  Core --> Transport
  Transport -->|"tools/call JSON-RPC"| Server
```

Sources:
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-ts/schema/tools.json:1-60` []()

### Diagram 2: Rust Companion Client & Importer Path Confinement

```mermaid
flowchart TD
  RustCli["RustImporterTool (\"Natural Language Ingest\")"]
  Module["AgentMemoryModule (\"companions/ai-memory-importer/src/agentmemory/mod.rs\")"]
  ValidatePrefix["validate_dest_prefix()"]
  ValidateId["validate_id()"]
  RejectSens["reject_sensitive()"]
  TreePath["ai_memory_wiki::confinement::tree_path"]
  ClientCrate["AiMemoryClientCrate (\"companions/ai-memory-client\")"]
  ServerStorage["AiMemoryDerivedStore (\"SQLite / Markdown\")"]

  RustCli --> Module
  Module --> ValidatePrefix
  Module --> ValidateId
  Module --> RejectSens
  ValidatePrefix --> TreePath
  Module --> ClientCrate
  ClientCrate -->|"scoped MCP calls"| ServerStorage
```

Sources:
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()
- `.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-28` []()

---

## 5. Summary Table of Key Client SDK Components

| Component | Description | Location |
|---|---|---|
| `AiMemoryClient` | Main SDK client class; calls MCP tools and API with scope checks | `companions/ai-memory-ts/src/client.ts` |
| `Core` | Shared plumbing for initialization, tool indexing, and RPC invocation | `companions/ai-memory-ts/src/core.ts` |
| `TOOL_COVERAGE` | Tool classification registry and schema verification | `companions/ai-memory-ts/src/coverage.ts` |
| Scope & Errors | Scope validation and typed exception hierarchy | `companions/ai-memory-ts/src/scope.ts`, `src/errors.ts` |
| Importer Module | Vault conversion and path safety rules | `companions/ai-memory-importer/src/agentmemory/mod.rs` |

Sources:
- `companions/ai-memory-ts/src/client.ts:1-165` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Memory Providers & Memorable Relay · fetched 2026-11-19 -->

# Memory Providers & Memorable Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [AGENTS.md](AGENTS.md)
- [docs/memory-providers.md](docs/memory-providers.md)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [src/memory/memorable/capture.ts](src/memory/memorable/capture.ts)
- [src/memory/memorable/config.ts](src/memory/memorable/config.ts)
- [src/memory/memorable/inject.ts](src/memory/memorable/inject.ts)
- [src/memory/memorable/provider.ts](src/memory/memorable/provider.ts)
- [src/memory/memorable/relay.ts](src/memory/memorable/relay.ts)
- [src/memory/provider-config.ts](src/memory/provider-config.ts)
- [src/memory/provider-factory.ts](src/memory/provider-factory.ts)
- [src/memory/provider-router.ts](src/memory/provider-router.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)
- [test/e2e/memorable-live.e2e.test.ts](test/e2e/memorable-live.e2e.test.ts)
- [test/e2e/memorable-provider.e2e.test.ts](test/e2e/memorable-provider.e2e.test.ts)
- [test/e2e/support/memorable-extraction-stub.ts](test/e2e/support/memorable-extraction-stub.ts)
- [test/memorable-capture.test.ts](test/memorable-capture.test.ts)
- [test/memorable-inject.test.ts](test/memorable-inject.test.ts)
- [test/memorable-provider.test.ts](test/memorable-provider.test.ts)
- [test/memorable-relay.test.ts](test/memorable-relay.test.ts)
- [test/memory-provider-config.test.ts](test/memory-provider-config.test.ts)
- [test/memory-provider-router.test.ts](test/memory-provider-router.test.ts)

</details>



## Purpose & Scope

This page documents QM's advanced memory subsystems, focusing on the pluggable memory provider architecture, provider routing, configuration parsing, factory wiring, the Memorable procedural memory provider, the record/relay subprocess layer, and the end-to-end testing infrastructure. QM supports both fact-based knowledge providers (such as MCP endpoints) and procedural memory providers (Memorable) alongside its default local/Postgres notebook store.

---

## 1. Provider Router, Configuration & Factory

QM decouples memory operations from concrete backends via a routing and abstraction layer. The memory system consists of three primary components:
1. **Config Parser (`parseMemoryProviderConfig`)**: Validates JSON configurations defining available providers and scope-based routing rules [src/memory/provider-config.ts:128-131]().
2. **Provider Factory (`createConfiguredMemoryService`)**: Instantiates MCP and Memorable providers and injects them into the routed service [src/memory/provider-factory.ts:39-75]().
3. **Routed Memory Service (`createRoutedMemoryService`)**: Dispatches `recall`, `capture`, `query`, and direct notebook management operations across multiple providers based on scope matching and capture policies [src/memory/provider-router.ts:26-142]().

Routes specify target providers, matching scope kinds or exact scope IDs, recall flags, and capture policies (`off`, `explicit`, or `automatic`) [src/memory/provider-router.ts:6-14]().

### Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TD
    UserQuery["User Prompt / Turn Context"] --> Router["createRoutedMemoryService(opts)"]
    Router -->|Match Scope| RouteCheck["MemoryProviderRoute[]"]
    RouteCheck -->|Type: MCP| MCPClient["createMcpMemoryProvider()"]
    RouteCheck -->|Type: Memorable| MemorableProv["createMemorableMemoryProvider()"]
    RouteCheck -->|Type: Default| DefaultMem["defaultMemory (Notebook)"]
    
    subgraph "Code Entity Space"
        Router
        RouteCheck
        MCPClient
        MemorableProv
        DefaultMem
    end

    subgraph "Natural Language Space"
        UserQuery
    end
```

**Sources:**
- `src/memory/provider-router.ts` [src/memory/provider-router.ts:1-142]()
- `src/memory/provider-config.ts` [src/memory/provider-config.ts:128-169]()
- `src/memory/provider-factory.ts` [src/memory/provider-factory.ts:39-75]()

---

## 2. The Memorable Provider & Session Capture

The Memorable provider (`type: "memorable"`) records procedures rather than factual notes. When an automatic capture fires, QM extracts a deterministic sequence of tool calls and prompt contexts from session entries using `captureSession` [src/memory/memorable/capture.ts:70-120]().

### Session Extraction and Workflow Filtering

`captureSession` parses session logs, strips security-tainted entries, pairs tool calls with their corresponding `tool_result` outcomes (capturing exit codes for execution tools), and groups actions into workflow objects [src/memory/memorable/capture.ts:70-120](). The `worthOffering` function evaluates whether a workflow contains sufficient interaction (at least two tool calls with distinct operations) to warrant recording [src/memory/memorable/capture.ts:63-68]().

### Data Flow: Capture to Relay

```mermaid
graph TD
    SessionLogs["SessionEntry[]"] --> CaptureSession["captureSession(sessionId, entries)"]
    CaptureSession --> WorthCheck["worthOffering(workflow)"]
    WorthCheck -->|Valid Workflow| RelayRecord["relayRecord(argv, capture, timeoutMs, opts)"]
    RelayRecord -->|Spawn CLI| MemorableCLI["memorable record --scope <scopeId>"]

    subgraph "Code Entity Space"
        CaptureSession
        WorthCheck
        RelayRecord
    end

    subgraph "External Process Space"
        MemorableCLI
    end
```

**Sources:**
- `src/memory/memorable/capture.ts` [src/memory/memorable/capture.ts:1-120]()
- `src/memory/provider-factory.ts` [src/memory/provider-factory.ts:49-61]()

---

## 3. Memorable Relay & Execution

The relay layer (`relayRecord`) manages communication with the external Memorable CLI subprocess [src/memory/memorable/relay.ts:26-31](). It spawns the CLI binary with configured arguments, sets up an allow-listed environment containing credentials and proxy settings, streams serialized JSON capture payloads into standard input, and enforces execution timeouts [src/memory/memorable/relay.ts:32-72]().

It also inspects standard output for JSON error objects or consent refusal reasons via `refusalReason` to handle policy blocks gracefully without failing the entire turn pipeline [src/memory/memorable/relay.ts:8-22]().

**Sources:**
- `src/memory/memorable/relay.ts` [src/memory/memorable/relay.ts:1-73]()

---

## 4. Memory Benchmarks & End-to-End Tests

QM validates memory providers and the Memorable integration using automated end-to-end tests backed by PostgreSQL and extraction stubs. 

The test suites verify:
- **Automatic Capture and Redaction**: Ensuring that secret values (e.g., tokens or API keys) are masked before extraction or storage (`test/e2e/memorable-cli.e2e.test.ts`) [test/e2e/memorable-cli.e2e.test.ts:90-111]().
- **Recall Integration**: Verifying that recalled procedures are correctly formatted and injected alongside notebook content.
- **CI Pipelines**: Executed in GitHub Actions (`.github/workflows/cicd.yml`) using a dedicated PostgreSQL service container and pinned CLI binaries [.github/workflows/cicd.yml:150-191]().

**Sources:**
- `test/e2e/memorable-cli.e2e.test.ts` [test/e2e/memorable-cli.e2e.test.ts:1-126]()
- `test/e2e/memorable-provider.e2e.test.ts` [test/e2e/memorable-provider.e2e.test.ts:1-147]()
- `.github/workflows/cicd.yml` [.github/workflows/cicd.yml:150-191]()

---


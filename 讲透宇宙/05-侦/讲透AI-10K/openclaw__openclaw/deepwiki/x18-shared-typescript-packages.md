<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Shared TypeScript Packages · fetched 2026-11-19 -->

# Shared TypeScript Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/sse-error-observation.txt](config/test-lines-allocations/sse-error-observation.txt)
- [config/test-lines-allocations/sse-pending-suffix.txt](config/test-lines-allocations/sse-pending-suffix.txt)
- [docs/ci/capacity.md](docs/ci/capacity.md)
- [docs/plugins/sdk-migration/removed-surfaces.md](docs/plugins/sdk-migration/removed-surfaces.md)
- [docs/plugins/sdk-subpaths.md](docs/plugins/sdk-subpaths.md)
- [docs/plugins/sdk-testing.md](docs/plugins/sdk-testing.md)
- [extensions/acpx/package.json](extensions/acpx/package.json)
- [extensions/codex/package.json](extensions/codex/package.json)
- [extensions/cua-computer/package.json](extensions/cua-computer/package.json)
- [extensions/file-transfer/package.json](extensions/file-transfer/package.json)
- [extensions/llama-cpp/package.json](extensions/llama-cpp/package.json)
- [extensions/matrix/package.json](extensions/matrix/package.json)
- [extensions/memory-core/package.json](extensions/memory-core/package.json)
- [extensions/migrate-claude/package.json](extensions/migrate-claude/package.json)
- [extensions/openshell/package.json](extensions/openshell/package.json)
- [extensions/qa-lab/package.json](extensions/qa-lab/package.json)
- [extensions/radius/stream.ts](extensions/radius/stream.ts)
- [extensions/signal/package.json](extensions/signal/package.json)
- [extensions/tsconfig.package-boundary.paths.json](extensions/tsconfig.package-boundary.paths.json)
- [extensions/xai/tsconfig.json](extensions/xai/tsconfig.json)
- [package.json](package.json)
- [packages/ai/src/transports/anthropic-sse-framing.test.ts](packages/ai/src/transports/anthropic-sse-framing.test.ts)
- [packages/ai/src/transports/openai-completions-replay.google-signatures.test.ts](packages/ai/src/transports/openai-completions-replay.google-signatures.test.ts)
- [packages/ai/src/transports/openai-responses-client.compact-http.test.ts](packages/ai/src/transports/openai-responses-client.compact-http.test.ts)
- [packages/ai/src/transports/openai-responses-client.ts](packages/ai/src/transports/openai-responses-client.ts)
- [packages/ai/src/transports/openai-responses-prompt-observer.test-support.ts](packages/ai/src/transports/openai-responses-prompt-observer.test-support.ts)
- [packages/ai/src/transports/openai-responses-prompt-role.test.ts](packages/ai/src/transports/openai-responses-prompt-role.test.ts)
- [packages/ai/src/transports/openai-responses-replay-internal.test.ts](packages/ai/src/transports/openai-responses-replay-internal.test.ts)
- [packages/ai/src/transports/openai-responses-replay-internal.ts](packages/ai/src/transports/openai-responses-replay-internal.ts)
- [packages/ai/src/transports/openai-responses-service-tier.test.ts](packages/ai/src/transports/openai-responses-service-tier.test.ts)
- [packages/ai/src/transports/openai-responses-stream-internal.ts](packages/ai/src/transports/openai-responses-stream-internal.ts)
- [packages/ai/src/transports/openai-responses-stream-observer-internal.test.ts](packages/ai/src/transports/openai-responses-stream-observer-internal.test.ts)
- [packages/ai/src/transports/openai-responses-stream-observer-internal.ts](packages/ai/src/transports/openai-responses-stream-observer-internal.ts)
- [packages/ai/src/transports/openai-responses-stream-parity.test.ts](packages/ai/src/transports/openai-responses-stream-parity.test.ts)
- [packages/ai/src/transports/openai-responses-stream-slots-internal.ts](packages/ai/src/transports/openai-responses-stream-slots-internal.ts)
- [packages/ai/src/transports/openai-responses-terminal-drain.test.ts](packages/ai/src/transports/openai-responses-terminal-drain.test.ts)
- [packages/ai/src/transports/transport-stream-shared.test.ts](packages/ai/src/transports/transport-stream-shared.test.ts)
- [packages/ai/src/transports/transport-stream-shared.ts](packages/ai/src/transports/transport-stream-shared.ts)
- [packages/ai/src/utils/llm-request-activity.test.ts](packages/ai/src/utils/llm-request-activity.test.ts)
- [packages/ai/src/utils/llm-request-activity.ts](packages/ai/src/utils/llm-request-activity.ts)
- [packages/llm-core/src/index.ts](packages/llm-core/src/index.ts)
- [packages/llm-core/src/utils/observe-async-iterator.test.ts](packages/llm-core/src/utils/observe-async-iterator.test.ts)
- [packages/llm-core/src/utils/observe-async-iterator.ts](packages/llm-core/src/utils/observe-async-iterator.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/bench-control-ui-dev-loop.mts](scripts/bench-control-ui-dev-loop.mts)
- [scripts/lib/build-artifact-cache.mts](scripts/lib/build-artifact-cache.mts)
- [scripts/lib/ci-node-test-capacity.mts](scripts/lib/ci-node-test-capacity.mts)
- [scripts/lib/plugin-sdk-entries.mts](scripts/lib/plugin-sdk-entries.mts)
- [scripts/lib/plugin-sdk-entrypoints.json](scripts/lib/plugin-sdk-entrypoints.json)
- [scripts/lib/plugin-sdk-private-local-only-subpaths.json](scripts/lib/plugin-sdk-private-local-only-subpaths.json)
- [scripts/perf/agent-stream-update-layers.ts](scripts/perf/agent-stream-update-layers.ts)
- [scripts/perf/agent-stream-update-measure.md](scripts/perf/agent-stream-update-measure.md)
- [scripts/perf/model-stream-scheduler-measure.ts](scripts/perf/model-stream-scheduler-measure.ts)
- [scripts/perf/openai-sdk-stream-measure.ts](scripts/perf/openai-sdk-stream-measure.ts)
- [scripts/perf/openai-sse-decode-measure.ts](scripts/perf/openai-sse-decode-measure.ts)
- [src/agents/agent-tools.browser-loopback.test.ts](src/agents/agent-tools.browser-loopback.test.ts)
- [src/agents/embedded-agent-runner/run/attempt.model-diagnostic-events.iterator.test.ts](src/agents/embedded-agent-runner/run/attempt.model-diagnostic-events.iterator.test.ts)
- [src/agents/embedded-agent-runner/run/llm-idle-timeout.codex-ws-chain.test.ts](src/agents/embedded-agent-runner/run/llm-idle-timeout.codex-ws-chain.test.ts)
- [src/agents/embedded-agent-runner/stream-resolution.ts](src/agents/embedded-agent-runner/stream-resolution.ts)
- [src/infra/package-dist-inventory.ts](src/infra/package-dist-inventory.ts)
- [src/infra/package-local-overrides-capture.ts](src/infra/package-local-overrides-capture.ts)
- [src/plugins/management-service.policy-imports.test.ts](src/plugins/management-service.policy-imports.test.ts)
- [src/plugins/provider-auth-choices.test.ts](src/plugins/provider-auth-choices.test.ts)
- [src/plugins/provider-auth-input.test.ts](src/plugins/provider-auth-input.test.ts)
- [src/plugins/provider-auth-persistence.test.ts](src/plugins/provider-auth-persistence.test.ts)
- [src/plugins/provider-catalog.test.ts](src/plugins/provider-catalog.test.ts)
- [test/scripts/build-all.test.ts](test/scripts/build-all.test.ts)
- [test/scripts/ci-node-test-capacity.test.ts](test/scripts/ci-node-test-capacity.test.ts)
- [test/scripts/docker-e2e-observability.test.ts](test/scripts/docker-e2e-observability.test.ts)
- [ui/src/pages/config/route.test.ts](ui/src/pages/config/route.test.ts)

</details>



This page documents the shared libraries housed under the `packages/` workspace directory in the OpenClaw codebase [pnpm-workspace.yaml:1-4](). These packages supply domain logic, transport schemas, validation primitives, model interactions, agent runtimes, and utility functions consumed across the core gateway (`src/`), the web-based Control UI (`ui/`), native companion applications, and third-party extensions.

---

## Workspace Architecture & Package Layout

OpenClaw organizes its shared code as an isolated `pnpm` workspace (`pnpm-workspace.yaml`). The workspace utilizes clone-or-copy strategies (`packageImportMethod: clone-or-copy`) to maintain strict package boundaries, ensuring deterministic compilation inputs and fast builds across shared packages [pnpm-workspace.yaml:91-94]().

Title: WorkspacePackageLayoutToCodeEntityMapping
```mermaid
graph TD
    WorkspaceConfig["pnpm-workspace.yaml"] --> PkgDir["packages/*"]
    PkgDir --> GatewayProtocol["gateway-protocol"]
    PkgDir --> AiPkg["ai (packages/ai/src/transports/transport-stream-shared.ts)"]
    PkgDir --> NormPkg["normalization-core (packages/normalization-core/src/)"]
    PkgDir --> RepairPkg["tool-call-repair (packages/tool-call-repair/src/)"]
    PkgDir --> PluginSdk["plugin-sdk (scripts/lib/plugin-sdk-entries.mts)"]
```
*Figure 1: Workspace directory structure mapped to core shared package code entities.*

**Sources:**
- `pnpm-workspace.yaml:1-8`
- `pnpm-workspace.yaml:91-94`

---

## Core Protocol & Client Packages

Communication between the OpenClaw Gateway, native apps, client SDKs, and the Control UI relies on protocol schemas, validation definitions, and transport clients.

### Gateway Protocol (`gateway-protocol`)
The `gateway-protocol` package defines TypeBox and Zod schemas, RPC methods, communication frames (`ConnectFrame`, `RequestFrame`, `ResponseFrame`, `EventFrame`), and message routing structures for Gateway protocol v3. It guarantees compile-time and runtime payload verification between clients and the server.

### Gateway Client (`gateway-client`) & SDK (`sdk`)
- **`gateway-client`**: Manages WebSocket connection lifecycles, automatic reconnection logic, RPC method dispatchers, and raw event transport.
- **`sdk` (`@openclaw/sdk`)**: Wraps the gateway client into a high-level programmatic API (`OpenClaw` class, namespaces, transports, and `EventHub`) used by external scripts, automation tooling, and native integrations.

**Sources:**
- `package.json:23-34`
- `pnpm-workspace.yaml:1-6`

---

## AI, LLM, & Model Catalog Packages

Model interactions, embedding generators, provider transports, and text normalization utilities are isolated in dedicated packages under `packages/`.

### AI Provider Transports (`ai`)
The `ai` package provides direct provider transport implementations, stream handlers, and compatibility wrappers. For example, streaming completions handle reasoning tags, tool call delta normalizers, and activity notifications via shared utility functions such as `iterateSseFrames` and `createResponsesStreamWithRecovery` [packages/ai/src/transports/transport-stream-shared.ts:133-146]() [packages/ai/src/transports/openai-responses-replay-internal.ts:1-25]().

Title: AiTransportDataFlowBridge
```mermaid
graph TD
    WireStream["ReadableStream<Uint8Array>"] -->|Input| IterateSse["iterateSseFrames()"]
    IterateSse -->|SseFrames| DecodeStream["decodeSseFrames()"]
    DecodeStream -->|Parsed Events| ResponsesRecovery["createResponsesStreamWithRecovery()"]
    ResponsesRecovery -->|Normalized Output| AgentRunner["embedded-agent-runner"]
```
*Figure 2: Data flow mapping from raw wire bytes to normalized model execution via AI transport functions.*

**Sources:**
- `packages/ai/src/transports/transport-stream-shared.ts:133-146`
- `packages/ai/src/transports/openai-responses-replay-internal.ts:1-25`

### LLM Core (`llm-core`) & Model Catalog (`model-catalog-core`)
- **`llm-core`**: Defines data structures for assistant messages, text blocks, thinking blocks, tool calls, and event streams.
- **`model-catalog-core`**: Manages model definitions, provider references (`ProviderModelRef`), catalog sync states, and local model registries.

**Sources:**
- `packages/ai/src/transports/transport-stream-shared.ts:1-10`
- `packages/ai/src/transports/openai-responses-replay-internal.ts:1-10`

---

## Agent Runtimes & Execution Packages

Advanced agent behaviors, sub-agent control protocols, and isolated worker runtimes are encapsulated in dedicated packages designed for both host and sandbox execution.

### Agent Core (`agent-core`) & ACP Core (`acp-core`)
- **`agent-core`**: Houses the agent execution loop logic, prompt builders, compaction triggers, and step-execution harnesses.
- **`acp-core`**: Implements the Agent Control Protocol (ACP) primitives, managing sub-agent lifecycles, session spawning, tool bindings, and announcement delivery.

### Worker Runtime (`worker-runtime`)
Manages sandboxed worker execution, environment creation parameters, and communication channels between the host Gateway and isolated worker pods (such as Crabbox).

**Sources:**
- `extensions/acpx/package.json:1-20`
- `extensions/codex/package.json:1-20`

---

## Utility, Policy, & Rendering Libraries

A collection of supporting utility packages handles specialized parsing, safety policies, normalization, and UI rendering primitives.

| Package Name | Core Responsibility / Exports |
| :--- | :--- |
| **`markdown-core`** | Markdown parsing, table formatting, fence scanning, and HTML scanning primitives. |
| **`media-core`** | Image understanding, PDF extraction, audio/video handling, and media payload normalization. |
| **`memory-host-sdk`** | Memory index management, embedding registries, and core host session retrieval. |
| **`net-policy`** | SSRF protection rules, URL allowlisting, fetch guards, and network egress policies. |
| **`normalization-core`** | Type coercion, safe integer parsing, string sanitization, and plain text flattening helpers. |
| **`terminal-core`** | TUI rendering primitives, PTY harnesses, and command surface layouts. |
| **`tool-call-repair`** | Automatic structural repair, normalization, and protection fast paths for malformed LLM tool call arguments. |

**Sources:**
- `packages/ai/src/transports/transport-stream-shared.ts:1-30`
- `packages/ai/src/transports/openai-responses-replay-internal.ts:1-25`

---

## Plugin SDK & Boundary Enforcement (`plugin-sdk`)

The `plugin-sdk` package exposes the public API surface area permitted for third-party extensions, plugins, and custom channels. It enforces stability guarantees through automated export surface reports and strict compatibility budgets.

### Surface Reporting and Budgets
OpenClaw tracks plugin SDK export changes via maintained entrypoint inventories and private-local configuration files [docs/plugins/sdk-subpaths.md:10-25](). These scripts ensure deprecations and export counts do not exceed configured budgets.

### Compatibility Policy
When contracts evolve, OpenClaw adheres to a rigorous compatibility policy:
1. Introduce the new contract.
2. Route old behavior through compatibility adapters.
3. Emit deprecation warnings or TypeDoc `@deprecated` notices.
4. Retain legacy signatures until the next major Plugin SDK boundary.

**Sources:**
- `docs/plugins/sdk-subpaths.md:10-40`
- `extensions/acpx/package.json:18-22`

---

## Consumption by Core (`src/`) and Control UI (`ui/`)

Packages in `packages/` are imported directly by the core Gateway server (`src/`) and the Control UI (`ui/`) via workspace protocol specifiers (`workspace:*`).

Title: PackageConsumptionByGatewayAndControlUi
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        CoreGateway["src/ (Gateway Daemon)"]
        ControlUi["ui/ (Control UI)"]
        SharedPkg["packages/ (Shared Libraries)"]
    end
    SharedPkg -->|Imports workspace:*| CoreGateway
    SharedPkg -->|Imports workspace:*| ControlUi
    GatewayProtocol["gateway-protocol"] --> CoreGateway
    GatewayProtocol --> ControlUi
    GatewayClient["gateway-client"] --> ControlUi
    AgentCore["agent-core"] --> CoreGateway
    NetPolicy["net-policy"] --> CoreGateway
```
*Figure 3: Dependency flow illustrating how shared packages within `packages/` are consumed by core services (`src/`) and web interfaces (`ui/`).*

- **Gateway (`src/`)**: Imports `gateway-protocol` for RPC routing, `agent-core` and `ai` for running execution pipelines, and `net-policy` for SSRF defenses during web-fetch operations.
- **Control UI (`ui/`)**: Consumes `gateway-client` for WebSocket communication, `gateway-protocol` for UI state types, and shared UI component libraries for rendering chat transcripts, tool cards, and dynamic configuration forms.

**Sources:**
- `pnpm-workspace.yaml:1-7`
- `extensions/acpx/package.json:19-22`

---


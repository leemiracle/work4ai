<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page ACP Protocol & Registry Providers · fetched 2026-11-19 -->

# ACP Protocol & Registry Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/scripts/acp-mock-agent.ts](apps/server/scripts/acp-mock-agent.ts)
- [apps/server/scripts/acp-replay-agent.ts](apps/server/scripts/acp-replay-agent.ts)
- [apps/server/src/auth/ServerSecretStore.test.ts](apps/server/src/auth/ServerSecretStore.test.ts)
- [apps/server/src/auth/ServerSecretStore.ts](apps/server/src/auth/ServerSecretStore.ts)
- [apps/server/src/observability/DefectReporter.test.ts](apps/server/src/observability/DefectReporter.test.ts)
- [apps/server/src/observability/DefectReporter.ts](apps/server/src/observability/DefectReporter.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AcpRegistryAdapterV2.test.ts)
- [apps/server/src/provider/AcpRegistryProbe.test.ts](apps/server/src/provider/AcpRegistryProbe.test.ts)
- [apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts](apps/server/src/provider/acp/AcpJsonRpcConnection.test.ts)
- [apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs](apps/server/src/provider/testFixtures/grok-text-mock-agent.mjs)
- [apps/server/src/textGeneration/GrokTextGeneration.test.ts](apps/server/src/textGeneration/GrokTextGeneration.test.ts)
- [packages/contracts/src/acpRegistry.ts](packages/contracts/src/acpRegistry.ts)
- [packages/effect-acp/src/_internal/shared.ts](packages/effect-acp/src/_internal/shared.ts)
- [packages/effect-acp/src/agent.test.ts](packages/effect-acp/src/agent.test.ts)
- [packages/effect-acp/src/agent.ts](packages/effect-acp/src/agent.ts)
- [packages/effect-acp/src/client.test.ts](packages/effect-acp/src/client.test.ts)
- [packages/effect-acp/src/client.ts](packages/effect-acp/src/client.ts)
- [packages/effect-acp/src/compat.ts](packages/effect-acp/src/compat.ts)
- [packages/effect-acp/src/errors.test.ts](packages/effect-acp/src/errors.test.ts)
- [packages/effect-acp/src/errors.ts](packages/effect-acp/src/errors.ts)
- [packages/effect-acp/src/protocol.test.ts](packages/effect-acp/src/protocol.test.ts)
- [packages/effect-acp/src/protocol.ts](packages/effect-acp/src/protocol.ts)
- [packages/effect-acp/src/rpc.ts](packages/effect-acp/src/rpc.ts)
- [packages/provider-acp-registry/src/server/AcpRegistrySupport.test.ts](packages/provider-acp-registry/src/server/AcpRegistrySupport.test.ts)
- [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts](packages/provider-acp-registry/src/server/AcpRegistrySupport.ts)
- [packages/provider-acp-registry/src/server/adapter.ts](packages/provider-acp-registry/src/server/adapter.ts)
- [packages/provider-acp-registry/src/server/copilotAcp.ts](packages/provider-acp-registry/src/server/copilotAcp.ts)
- [packages/provider-acp-registry/src/server/devinAcp.ts](packages/provider-acp-registry/src/server/devinAcp.ts)
- [packages/provider-acp-registry/src/server/driver.test.ts](packages/provider-acp-registry/src/server/driver.test.ts)
- [packages/provider-acp-registry/src/server/driver.ts](packages/provider-acp-registry/src/server/driver.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.test.ts](packages/provider-acp-registry/src/server/kimiAcp.test.ts)
- [packages/provider-acp-registry/src/server/kimiAcp.ts](packages/provider-acp-registry/src/server/kimiAcp.ts)
- [packages/provider-acp-registry/src/server/mcpTransport.test.ts](packages/provider-acp-registry/src/server/mcpTransport.test.ts)
- [packages/provider-acp-registry/src/server/mcpTransport.ts](packages/provider-acp-registry/src/server/mcpTransport.ts)
- [packages/provider-acp-registry/src/server/probe.ts](packages/provider-acp-registry/src/server/probe.ts)
- [packages/provider-acp-registry/src/server/testing/AcpRegistrySupport.npm.fixture.sh](packages/provider-acp-registry/src/server/testing/AcpRegistrySupport.npm.fixture.sh)
- [packages/provider-acp-registry/src/settings.ts](packages/provider-acp-registry/src/settings.ts)
- [packages/provider-acp-registry/src/testing.ts](packages/provider-acp-registry/src/testing.ts)
- [packages/provider-acp/src/server/AcpSessionRuntime.ts](packages/provider-acp/src/server/AcpSessionRuntime.ts)
- [packages/provider-acp/src/server/adapter.ts](packages/provider-acp/src/server/adapter.ts)
- [packages/provider-acp/src/server/runtimeModel.test.ts](packages/provider-acp/src/server/runtimeModel.test.ts)
- [packages/provider-acp/src/server/runtimeModel.ts](packages/provider-acp/src/server/runtimeModel.ts)
- [packages/provider-cursor/src/server/credentialStore.test.ts](packages/provider-cursor/src/server/credentialStore.test.ts)
- [packages/provider-cursor/src/server/credentialStore.ts](packages/provider-cursor/src/server/credentialStore.ts)
- [packages/provider-grok/src/server/acpSupport.ts](packages/provider-grok/src/server/acpSupport.ts)
- [packages/provider-grok/src/server/textGeneration.ts](packages/provider-grok/src/server/textGeneration.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.test.ts)
- [packages/provider-opencode/src/server/OpenCodeServerLedger.ts](packages/provider-opencode/src/server/OpenCodeServerLedger.ts)
- [packages/shared/src/toolActivity.test.ts](packages/shared/src/toolActivity.test.ts)
- [packages/shared/src/toolActivity.ts](packages/shared/src/toolActivity.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This wiki page covers section **5.7.2** of the T3Code codebase architecture, focusing on the Agent Control Protocol (ACP) infrastructure, multi-provider adapters, `AcpSessionRuntime`, registry binary/package probing, JSON-RPC connection management, MCP stdio bridging, and `effect-acp` usage.

---

## Purpose and Scope

The Agent Control Protocol (ACP) provides a standardized JSON-RPC-over-stdio wire protocol that allows T3Code to host external AI coding agents, custom local CLI tools, and ecosystem models in a unified orchestration runtime. 

The scope of this page includes:
- **`effect-acp` & Stdio Bridging**: Effect-native JSON-RPC client/server protocol implementation (`packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:1-135]()).
- **`provider-acp`**: Core ACP adapter services, session execution runtimes (`packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:1-158]()), runtime model parsing (`packages/provider-acp/src/server/runtimeModel.ts`), and client-policy grants (`packages/provider-acp/src/server/clientPolicy.ts`).
- **`provider-acp-registry`**: Dynamic agent installation, distribution resolution (`packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:1-51]()), binary/npx/uvx staging, probing (`packages/provider-acp-registry/src/server/probe.ts`), and agent driver orchestration (`packages/provider-acp-registry/src/server/driver.ts` [packages/provider-acp-registry/src/server/driver.ts:1-66]()).

---

## High-Level Architecture

The ACP subsystem bridges T3Code’s orchestration engine (`orchestration-v2`) with external agent processes via asynchronous newline-delimited JSON-RPC (NDJSON) over standard I/O streams.

```mermaid
graph TD
    subgraph T3CodeServer ["T3Code Server (Orchestration-v2)"]
        A[AcpAdapterV2 / AcpRegistryAdapterV2Driver] --> B[AcpSessionRuntime]
    end

    subgraph EffectACP ["effect-acp Package"]
        B --> C[AcpPatchedProtocol]
        C --> D[JSON-RPC Stream Encoder/Decoder]
    end

    subgraph ExternalAgent ["External Agent Process"]
        D -->|Stdio (NDJSON)| E[Agent Process binary/npx/uvx]
    end

    style T3CodeServer fill:#f9f,stroke:#333,stroke-width:2px
    style EffectACP fill:#bbf,stroke:#333,stroke-width:2px
    style ExternalAgent fill:#dfd,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity Space mapping for ACP Runtime.*

Sources:
- `packages/provider-acp/src/server/adapter.ts` [packages/provider-acp/src/server/adapter.ts:1-142]()
- `packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:1-88]()
- `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:75-135]()

---

## 1. Core ACP Protocol (`effect-acp`)

The `effect-acp` package implements a schema-first JSON-RPC client and server protocol layer optimized for Effect streams and fiber management.

### Protocol Flow & Connection Handling
- **`AcpPatchedProtocol`**: Managed via `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:128-134](), combining an `RpcClient.Protocol` and `RpcServer.Protocol` over process stdio.
- **Line Framing & Parsing**: Incoming standard output bytes are decoded line-by-line into JSON structures, validated against ACP schema definitions (`AcpSchema`, `AcpSchemaV1`, and compatibility layers) [packages/effect-acp/src/protocol.ts:163-180]().
- **Notification Streams**: Asynchronous notifications such as `session/update`, `session/elicitation/complete`, or vendor extension notifications are surfaced through a unified `incoming` stream (`AcpIncomingNotification`) [packages/effect-acp/src/protocol.ts:51-70]().

```mermaid
sequenceDiagram
    participant T3 as AcpSessionRuntime
    participant P as AcpPatchedProtocol
    participant Agent as External Agent Process

    T3->>P: request("initialize", params)
    P->>Agent: Write JSON-RPC Request (stdout/stdin)
    Agent->>P: Write JSON-RPC Response / Notification
    P->>T3: Stream decoded SessionUpdate
```
*Diagram 2: JSON-RPC request-response and notification dispatch sequence.*

Sources:
- `packages/effect-acp/src/protocol.ts` [packages/effect-acp/src/protocol.ts:51-135]()

---

## 2. Session Runtime (`AcpSessionRuntime`)

`AcpSessionRuntime` manages the lifecycle of a spawned agent process, session initialization, capability negotiation, context propagation, and process termination handling.

### Key Responsibilities
- **Process Spawning**: Uses `effect/process/ChildProcessSpawner` to execute binaries or wrappers with custom environment variables, working directories, and process groups.
- **Session Setup & Load**: Coordinates `session/new`, `session/load`, or `session/resume` depending on whether the user is starting a fresh thread or continuing an existing one (`packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:88-102]()).
- **Process Supervision & Termination**: Implements graceful timeouts, process group signal propagation (`signalProcessGroup`), and cancellation behavior (`interrupt` vs `wait-for-prompt`) [packages/provider-acp/src/server/AcpSessionRuntime.ts:106-119]().
- **Stderr Logging & Sanitization**: Captures agent `stderr` output streams, redacting secrets and trimming logs using `sanitizeAcpStderrExcerpt` [packages/provider-acp/src/server/AcpSessionRuntime.ts:36-36]().

Sources:
- `packages/provider-acp/src/server/AcpSessionRuntime.ts` [packages/provider-acp/src/server/AcpSessionRuntime.ts:35-158]()

---

## 3. Registry & Distribution Support (`provider-acp-registry`)

The `provider-acp-registry` package manages the discovery, download, installation, and probing of third-party agents from the ACP registry index (`https://cdn.agentclientprotocol.com/registry/v1/latest/registry.json`).

### Distribution Strategies
Agents can be distributed in three forms, managed via `packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:123-159]():
1. **Binary (`binary`)**: Platform-specific tarballs or archives downloaded over HTTPS, verified via `sha256`, and executed directly.
2. **NPX (`npx`)**: Node-based packages executed via exact-version `npx` specifiers (`NpxPackage`) [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:94-100]().
3. **UVX (`uvx`)**: Python-based tools run via `uvx` / `uv` toolchain environments (`UvxPackage`) [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:101-107]().

```mermaid
graph LR
    A[Registry Index JSON] --> B[AcpRegistryCatalog]
    B --> C{Distribution Type}
    C -->|Binary Archive| D[Download & Verify sha256]
    C -->|NPX Package| E[Node Toolchain / npm prefix]
    C -->|UVX Package| F[Python Toolchain / uv bin]
    D --> G[AcpRegistryAdapterV2Driver]
    E --> G
    F --> G
```
*Diagram 3: Registry distribution resolution pipeline.*

Sources:
- `packages/provider-acp-registry/src/server/AcpRegistrySupport.ts` [packages/provider-acp-registry/src/server/AcpRegistrySupport.ts:51-160]()
- `packages/provider-acp-registry/src/server/adapter.ts` [packages/provider-acp-registry/src/server/adapter.ts:138-170]()

---

## 4. Driver & Adapter Integration

The integration layer bridges raw ACP adapters with T3Code's multi-provider architecture (`ProviderAdapter`).

- **`AcpAdapterV2`**: Translates orchestration turns, prompt inputs, model options, and file attachments into ACP protocol requests (`packages/provider-acp/src/server/adapter.ts`). It handles subagent tracking, tool call state merging (`mergeToolCallState`), and user input elicitation.
- **`AcpRegistryAdapterV2Driver`**: Extends the base ACP driver with dynamic catalog resolution, supporting vendor-specific extensions (e.g., Mistral Vibe retry notifications [packages/provider-acp-registry/src/server/adapter.ts:101-120](), Claude subagents, and Devin/Copilot routing).

Sources:
- `packages/provider-acp/src/server/adapter.ts` [packages/provider-acp/src/server/adapter.ts:1-142]()
- `packages/provider-acp-registry/src/server/adapter.ts` [packages/provider-acp-registry/src/server/adapter.ts:56-90]()
- `packages/provider-acp-registry/src/server/driver.ts` [packages/provider-acp-registry/src/server/driver.ts:1-66]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 4 AI Providers and Orchestration · fetched 2026-11-19 -->

# AI Providers and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/.shared/forge-check.ts](.archon/workflows/sdlc/.shared/forge-check.ts)
- [packages/adapters/src/chat/telegram/adapter.test.ts](packages/adapters/src/chat/telegram/adapter.test.ts)
- [packages/adapters/src/chat/telegram/adapter.ts](packages/adapters/src/chat/telegram/adapter.ts)
- [packages/docs-web/src/content/docs/adapters/telegram.md](packages/docs-web/src/content/docs/adapters/telegram.md)
- [packages/provider-contract/src/registration.ts](packages/provider-contract/src/registration.ts)
- [packages/providers/src/community/deprecation.ts](packages/providers/src/community/deprecation.ts)
- [packages/providers/src/index.ts](packages/providers/src/index.ts)
- [packages/providers/src/registry.test.ts](packages/providers/src/registry.test.ts)
- [packages/providers/src/registry.ts](packages/providers/src/registry.ts)

</details>



Archon connects to high-level AI providers and orchestrates agent sessions to execute autonomous coding workflows. This page provides a high-level overview of the `IAgentProvider` abstraction, message orchestration routing, and security boundaries.

For deep technical details, refer to the following child pages:
- **[AI Provider Implementations](#4.1)** — Details on `IAgentProvider` and `@archon/provider-contract`, the provider registry, the `ProviderCapabilities` matrix, built-in providers (`ClaudeProvider`, `CodexProvider`, `PiProvider`), community providers (`OpencodeProvider`, `CopilotProvider`), binary resolution, streaming chunks, and error formatting [packages/providers/src/index.ts:1-66](), [packages/providers/src/registry.ts:1-46](), [packages/provider-contract/src/registration.ts:1-35]().
- **[Orchestrator and Command Handler](#4.2)** — Details on `OrchestratorAgent` message routing, `parseOrchestratorCommands`, `dispatchBackgroundWorkflow`, command handler slash commands, workflow operations, adoption lanes, and user AI preferences [packages/providers/src/registry.ts:99-115]().
- **[Credentials, Auth and Security](#4.3)** — Details on the credential vault, user provider keys, OAuth bridge, GitHub App vs PAT routing, env-leak gating, per-node tool restrictions, and path validation [packages/providers/src/registry.ts:69-93]().

---

## AI Provider Abstraction and Capabilities

Archon abstracts AI models behind the `IAgentProvider` interface managed by the provider registry [packages/providers/src/registry.ts:69-115](). This design enables a uniform streaming interface via `AsyncGenerator<MessageChunk>` across different upstream SDKs and CLIs.

Maintained built-in providers include Claude, Codex, and Pi, while community-contributed integrations supply OpenCode and Copilot support [packages/providers/src/index.ts:37-60](), [packages/provider-contract/src/registration.ts:6-10](). Each provider registers its capabilities through `ProviderCapabilities` to inform the workflow engine about features like session resume, tool restrictions, and background execution [packages/providers/src/registry.test.ts:36-65]().

For implementation details, binary resolution, and streaming behavior, see [AI Provider Implementations](#4.1).

Title: "Provider Abstraction Bridge"
```mermaid
graph TD
    NLSpace[""NaturalLanguageRequestSpace""] --> Registry[""getAgentProvider()""]
    
    subgraph "Code Entity Space"
        Registry --> Claude[""ClaudeProvider""]
        Registry --> Codex[""CodexProvider""]
        Registry --> Pi[""PiProvider""]
    end
    
    Claude --> SDKClaude["""@anthropic-ai/claude-agent-sdk" "sendQuery()""]
    Codex --> SDKCodex["""CodexProvider" "sendQuery()""]
    Pi --> SDKPi["""PiProvider" "sendQuery()""]
```

Sources: [packages/providers/src/index.ts:37-60](), [packages/providers/src/registry.ts:69-115](), [packages/providers/src/registry.test.ts:36-65](), [packages/provider-contract/src/registration.ts:6-10]()

---

## Orchestration and Message Routing

The **Orchestrator** acts as the central entry point for incoming platform messages. It classifies user intent, routes slash commands via `parseOrchestratorCommands`, and manages background workflow dispatching through `dispatchBackgroundWorkflow` and command handlers [packages/providers/src/registry.ts:99-115]().

Incoming messages are evaluated to determine whether to trigger administrative commands, route through the agent loop for natural language intent classification, or execute DAG workflows according to user model tiers and preferences.

For detailed routing mechanics and preference handling, see [Orchestrator and Command Handler](#4.2).

Title: "Orchestration Pipeline Bridge"
```mermaid
graph TD
    NLMsg[""NaturalLanguageMessageSpace""] --> Orch[""OrchestratorAgent""]
    
    subgraph "Code Entity Space"
        Orch --> Reg[""getAgentProvider()""]
        Orch --> RegEntry[""getRegistration()""]
        Reg --> Prov[""IAgentProvider.sendQuery()""]
    end
    
    Prov --> Res[""AsyncGenerator<MessageChunk>""]
```

Sources: [packages/providers/src/registry.ts:99-115](), [packages/providers/src/registry.test.ts:36-65]()

---

## Credentials, Auth and Security

Archon enforces strict isolation and security controls to prevent environment leakage and unauthorized tool access during agent runs.

- **Credential Vault & Keys**: User-provided provider keys and OAuth tokens are stored securely and injected dynamically per run based on provider catalog requirements [packages/provider-contract/src/registration.ts:103-151]().
- **Environment Isolation & Gating**: Subprocesses and containers receive filtered environments to prevent secret leakage, gating execution based on allowlists and path validation rules [.archon/workflows/sdlc/.shared/forge-check.ts:59-76]().
- **Tool Restrictions**: Workflows can restrict tool availability (e.g., limiting Bash access on untrusted nodes) via `ProviderCapabilities` defined during provider registration [packages/providers/src/registry.test.ts:40-48]().

For credential vaulting, OAuth bridges, and webhook verification, see [Credentials, Auth and Security](#4.3).

Sources: [packages/provider-contract/src/registration.ts:103-151](), [packages/providers/src/registry.test.ts:40-48](), [.archon/workflows/sdlc/.shared/forge-check.ts:59-76]()

---


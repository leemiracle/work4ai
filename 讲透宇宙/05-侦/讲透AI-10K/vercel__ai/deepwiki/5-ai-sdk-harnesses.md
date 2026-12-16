<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 5 AI SDK Harnesses · fetched 2026-11-19 -->

# AI SDK Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx](content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx)
- [content/docs/03-ai-sdk-harnesses/03-tools.mdx](content/docs/03-ai-sdk-harnesses/03-tools.mdx)
- [packages/harness-claude-code/CHANGELOG.md](packages/harness-claude-code/CHANGELOG.md)
- [packages/harness-claude-code/package.json](packages/harness-claude-code/package.json)
- [packages/harness-codex/CHANGELOG.md](packages/harness-codex/CHANGELOG.md)
- [packages/harness-codex/package.json](packages/harness-codex/package.json)
- [packages/harness-pi/CHANGELOG.md](packages/harness-pi/CHANGELOG.md)
- [packages/harness-pi/package.json](packages/harness-pi/package.json)
- [packages/harness/CHANGELOG.md](packages/harness/CHANGELOG.md)
- [packages/harness/package.json](packages/harness/package.json)
- [packages/harness/src/agent/harness-agent-session.ts](packages/harness/src/agent/harness-agent-session.ts)
- [packages/harness/src/agent/harness-agent-settings.test-d.ts](packages/harness/src/agent/harness-agent-settings.test-d.ts)
- [packages/harness/src/agent/harness-agent-settings.ts](packages/harness/src/agent/harness-agent-settings.ts)
- [packages/harness/src/agent/harness-agent.test.ts](packages/harness/src/agent/harness-agent.test.ts)
- [packages/harness/src/agent/harness-agent.ts](packages/harness/src/agent/harness-agent.ts)
- [packages/harness/src/agent/index.ts](packages/harness/src/agent/index.ts)
- [packages/harness/src/agent/internal/deferred-sandbox-setup.ts](packages/harness/src/agent/internal/deferred-sandbox-setup.ts)
- [packages/harness/src/agent/internal/denied-tool-output.test.ts](packages/harness/src/agent/internal/denied-tool-output.test.ts)
- [packages/harness/src/agent/internal/harness-stream-text-result.ts](packages/harness/src/agent/internal/harness-stream-text-result.ts)
- [packages/harness/src/agent/internal/lifecycle-state-validation.ts](packages/harness/src/agent/internal/lifecycle-state-validation.ts)
- [packages/harness/src/agent/internal/run-prompt.test.ts](packages/harness/src/agent/internal/run-prompt.test.ts)
- [packages/harness/src/agent/internal/run-prompt.ts](packages/harness/src/agent/internal/run-prompt.ts)
- [packages/harness/src/agent/internal/sandbox-operations.ts](packages/harness/src/agent/internal/sandbox-operations.ts)
- [packages/harness/src/agent/internal/strip-work-dir.test.ts](packages/harness/src/agent/internal/strip-work-dir.test.ts)
- [packages/harness/src/agent/internal/strip-work-dir.ts](packages/harness/src/agent/internal/strip-work-dir.ts)
- [packages/harness/src/agent/internal/translate-stream-part.test.ts](packages/harness/src/agent/internal/translate-stream-part.test.ts)
- [packages/harness/src/agent/internal/translate-stream-part.ts](packages/harness/src/agent/internal/translate-stream-part.ts)
- [packages/harness/src/agent/internal/turn-telemetry.test.ts](packages/harness/src/agent/internal/turn-telemetry.test.ts)
- [packages/harness/src/agent/internal/turn-telemetry.ts](packages/harness/src/agent/internal/turn-telemetry.ts)
- [packages/harness/src/agent/internal/validate-tool-call.test.ts](packages/harness/src/agent/internal/validate-tool-call.test.ts)
- [packages/harness/src/agent/telemetry-integration.test.ts](packages/harness/src/agent/telemetry-integration.test.ts)
- [packages/harness/src/bridge/disk-replay.integration.test.ts](packages/harness/src/bridge/disk-replay.integration.test.ts)
- [packages/harness/src/bridge/index.test.ts](packages/harness/src/bridge/index.test.ts)
- [packages/harness/src/bridge/index.ts](packages/harness/src/bridge/index.ts)
- [packages/harness/src/bridge/reconnect.integration.test.ts](packages/harness/src/bridge/reconnect.integration.test.ts)
- [packages/harness/src/utils/sandbox-channel.test.ts](packages/harness/src/utils/sandbox-channel.test.ts)
- [packages/harness/src/utils/sandbox-channel.ts](packages/harness/src/utils/sandbox-channel.ts)
- [packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts](packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts)
- [packages/harness/src/v1/harness-v1-lifecycle-state.ts](packages/harness/src/v1/harness-v1-lifecycle-state.ts)
- [packages/harness/src/v1/harness-v1-session.ts](packages/harness/src/v1/harness-v1-session.ts)
- [packages/harness/src/v1/harness-v1-stream-part.test-d.ts](packages/harness/src/v1/harness-v1-stream-part.test-d.ts)
- [packages/harness/src/v1/harness-v1-stream-part.ts](packages/harness/src/v1/harness-v1-stream-part.ts)
- [packages/harness/src/v1/index.ts](packages/harness/src/v1/index.ts)
- [packages/harness/tsconfig.json](packages/harness/tsconfig.json)
- [packages/sandbox-just-bash/CHANGELOG.md](packages/sandbox-just-bash/CHANGELOG.md)
- [packages/sandbox-just-bash/package.json](packages/sandbox-just-bash/package.json)
- [packages/sandbox-vercel/CHANGELOG.md](packages/sandbox-vercel/CHANGELOG.md)
- [packages/sandbox-vercel/package.json](packages/sandbox-vercel/package.json)

</details>



The AI SDK Harnesses provide an experimental system designed to integrate and run well-established agent runtimes—such as **Claude Code**, **Codex**, **Pi**, **DeepAgents**, **OpenCode**, **Grok Build**, **ACP**, **Cline**, **Cursor**, and **fx**—through a unified interface. This system abstracts the diverse complexities of interacting with multiple agent environments, offering a consistent model for managing agent sessions, executing tools, and processing outputs. It effectively bridges external agent runtimes with the AI SDK’s core capabilities, including streaming output and UI integration, enabling uniform handling of agents across providers and environments.

This page offers a high-level overview of the harness system architecture, main components, and how they relate. For in-depth information on specific parts of the system, please refer to the child pages linked below.

---

## Harness Architecture and HarnessAgent

Central to the harness system is the `HarnessV1` specification, defining a uniform protocol to interact with various agent runtimes and sessions [packages/harness/src/agent/internal/run-prompt.ts:4-15](). The `HarnessAgent` class implements this specification as the main entry point for running harnessed agents inside sandboxed environments [packages/harness/package.json:40-44](). 

The `HarnessAgent` manages the lifecycle of harness sessions, supporting operations such as session creation, detachment, stopping, and destruction. It separates the harness runtime abstraction from underlying provider and model details. It supports stream translation layers (notably via the `toHarnessStream` utility) to convert harness-native event streams into the AI SDK's streaming message formats, enabling easy integration with hooks like `useChat` and the UI message stream.

The harness architecture is designed to track lifecycle callbacks, telemetry, tool execution, and prompt/response streaming, ensuring robust end-to-end control over the interaction with complex agent runtimes.

For full technical details on the specification, lifecycle, and integration, see the child page [Harness Architecture and HarnessAgent](#5.1).

### Harness Execution and Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Session Initialization"] --> B["Turn Execution & Prompt Streaming"]
        B --> C["Tool Resolution & Stream Translation"]
    end

    subgraph "CodeEntitySpace"
        D["HarnessAgent (packages/harness/src/agent/harness-agent.ts)"] --> E["runPrompt (packages/harness/src/agent/internal/run-prompt.ts)"]
        E --> F["HarnessV1Session (packages/harness/src/v1/harness-v1-session.ts)"]
        F --> G["toHarnessStream (packages/harness/src/agent/internal/to-harness-stream.ts)"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```

Sources:  
[packages/harness/src/agent/harness-agent.ts:1-50](),  
[packages/harness/src/agent/internal/run-prompt.ts:4-16](),  
[packages/harness/src/v1/harness-v1-session.ts:1-40]()

---

## Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)

Harness adapters are specialized adapter packages enabling the AI SDK to communicate with individual external agent runtimes by implementing and adapting the harness protocol to those runtimes. 

Examples include:  
- `@ai-sdk/harness-claude-code` [packages/harness-claude-code/package.json:47-48](),
- `@ai-sdk/harness-codex` [packages/harness-codex/package.json:47-47](),
- `@ai-sdk/harness-pi` [packages/harness-pi/package.json:40-41](),

along with others for DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, and fx environments.

These adapters handle runtime-specific configuration, authentication, credential forwarding, bridge communication protocols (including WebSocket bridges), lifecycle and session resume behaviors, and model management. They operate under three main runtime placements: bridge-backed (using a dedicated sandbox bridge), host-driven (running locally or in-host), and ACP (Agent Control Plane) runtime patterns.

For full coverage of harness adapters, configuration, bridge protocols, and authentication, see the child page [Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)](#5.2).

### Harness Adapter Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        X["Adapter Configuration & Handshake"] --> Y["Bridge or Host Runtime Connection"]
        Y --> Z["Agent SDK Execution"]
    end

    subgraph "CodeEntitySpace"
        HarnessAgent["HarnessAgent (packages/harness)"] --> ClaudeCodeAdapter["@ai-sdk/harness-claude-code"]
        HarnessAgent --> CodexAdapter["@ai-sdk/harness-codex"]
        HarnessAgent --> PiAdapter["@ai-sdk/harness-pi"]
        ClaudeCodeAdapter --> ClaudeSDK["@anthropic-ai/claude-agent-sdk"]
        CodexAdapter --> CodexSDK["@openai/codex-sdk"]
        PiAdapter --> PiSDK["@earendil-works/pi-coding-agent"]
    end

    X -.-> ClaudeCodeAdapter
    Y -.-> ClaudeSDK
```

Sources:  
[packages/harness/package.json:33-55](),  
[packages/harness-claude-code/package.json:47-48](),  
[packages/harness-codex/package.json:47-47](),  
[packages/harness-pi/package.json:40-41]()

---

## Sandbox Providers and Terminal UI

Sandbox providers are responsible for managing isolated runtime environments where harnessed agents execute. The AI SDK supplies sandbox implementations including `@ai-sdk/sandbox-vercel` and `@ai-sdk/sandbox-just-bash` that conform to the `HarnessV1SandboxProvider` interface [packages/sandbox-vercel/package.json:37-41](), [packages/sandbox-just-bash/package.json:37-41](). They handle workspace mirroring (syncing files between the host and sandbox), sandbox lifecycle, filesystem operations, and network port exposure for the bridge-backed runtime mode.

These sandbox providers abstract the environment details and enable agent processes to run securely and reproducibly.

In addition, the `@ai-sdk/tui` package offers a terminal user interface for observing and interacting with harness sessions. It supports interactive tool approval workflows (e.g. when agents request permission to perform actions), markdown rendering, real-time telemetry display, and stepping through sessions interactively.

For more information on sandbox providers, mirroring, port exposure, and the terminal UI, see [Sandbox Providers and Terminal UI](#5.3).

### Sandbox Implementation Architecture

```mermaid
graph TD
    subgraph "Harness-Interface-Space"
        HAgent["HarnessAgent (packages/harness)"] --> IProvider["HarnessV1SandboxProvider"]
    end

    subgraph "Provider-Package-Space"
        IProvider --> VercelSB["@ai-sdk/sandbox-vercel"]
        IProvider --> BashSB["@ai-sdk/sandbox-just-bash"]
    end

    subgraph "Runtime-Dependency-Space"
        VercelSB --> VSDK["@vercel/sandbox"]
        BashSB --> JBash["just-bash"]
    end
```

Sources:  
[packages/sandbox-vercel/package.json:37-41](),  
[packages/sandbox-just-bash/package.json:37-41](),  
[packages/harness/package.json:33-55]()

---

## Policy-Based Tool Approvals (@ai-sdk/policy-opa)

The AI SDK leverages policy-as-code for controlling tool execution approvals through the `@ai-sdk/policy-opa` package. This package uses the **Open Policy Agent (OPA)** to author and enforce authorization policies dynamically when an agent attempts to run tools.

Key functions include:  
- `opaPolicy` and `optionalOpaPolicy` for policy evaluation,  
- `opaCapabilityMiddleware` to integrate policy enforcement transparently into tool call workflows,  
- Shadow mode to observe policy effects without blocking,  
- Wrappers like `wrapMcpTools` to enable OPA in MCP (Model Control Plane) tool sets,  
- Support for both WASM and HTTP OPA backends,  
- Facilities for writing custom Rego policies authoring authorization logic.

For full documentation on configuring and leveraging OPA for tool approval, see [Policy-Based Tool Approvals (@ai-sdk/policy-opa)](#5.4).

Sources: [packages/policy-opa/package.json:1-50]()

---

## Workflow Harness and Durable Execution

The AI SDK harness system integrates with the durable workflow framework through the `@ai-sdk/workflow` and `@ai-sdk/workflow-harness` packages. These packages enable multi-step, stateful agent workflows by composing harness agent executions into serializable steps.

Highlights include:  
- `WorkflowAgent` class for running harnesses within workflow steps,  
- Utilities like `do-stream-step` and `stream-text-iterator` for streaming step execution,  
- Serializable schemas for harness state and results,  
- `runHarnessAgent` slices to encapsulate harness execution as workflow jobs,  
- Support for model serialization via the `WORKFLOW_SERIALIZE` metadata.

This facility allows for durable orchestration of agent runs with persistence, failover, and complex branching logic.

For details, see [Workflow Harness and Durable Execution](#5.5).

Sources: [packages/workflow/package.json:1-50](),  
[packages/workflow-harness/package.json:1-50]()

---

# Summary

The AI SDK Harness system modularizes and normalizes interactions across multiple AI agent runtimes through:  
- A common specification (HarnessV1) and `HarnessAgent` core class managing lifecycle and streaming,  
- Adapter packages bridging the AI SDK to specific agent runtimes,  
- Sandbox providers running agent code securely in isolated environments,  
- Terminal-based UI support for interactive workflows,  
- Policy-based tool execution approval via OPA,  
- Integration with durable workflow orchestration for robust multi-step agent scenarios.

Together, these components empower the AI SDK to support a wide ecosystem of agent environments in a consistent, extensible, and observable manner.

For deep technical dives, see the linked child pages:  
- [Harness Architecture and HarnessAgent](#5.1)  
- [Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)](#5.2)  
- [Sandbox Providers and Terminal UI](#5.3)  
- [Policy-Based Tool Approvals (@ai-sdk/policy-opa)](#5.4)  
- [Workflow Harness and Durable Execution](#5.5)  

---

Sources:  
- [packages/harness/src/agent/internal/run-prompt.ts:4-15, 16-189](),  
- [packages/harness/package.json:33-55](),  
- [packages/harness-claude-code/package.json:2-77](),  
- [packages/harness-codex/package.json:2-76](),  
- [packages/harness-pi/package.json:2-76](),  
- [packages/sandbox-vercel/package.json:2-69](),  
- [packages/sandbox-just-bash/package.json:2-69](),  
- [packages/policy-opa/package.json:1-50](),  
- [packages/workflow/package.json:1-50](),  
- [packages/workflow-harness/package.json:1-50]()

---


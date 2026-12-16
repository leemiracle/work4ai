<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/secrets.ts](cli/src/secrets.ts)
- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/config.ts](src/config.ts)
- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/core/orchestrator/types.ts](src/core/orchestrator/types.ts)
- [src/deployment/secret-schema.ts](src/deployment/secret-schema.ts)
- [src/harness/agent-tools.ts](src/harness/agent-tools.ts)
- [src/harness/harness-shared.ts](src/harness/harness-shared.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/index.ts](src/index.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/resolution/protocols/shared-core.md](src/resolution/protocols/shared-core.md)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [src/tools/primitives.ts](src/tools/primitives.ts)
- [src/wiring.ts](src/wiring.ts)
- [test/agent-tools.test.ts](test/agent-tools.test.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/config.test.ts](test/config.test.ts)
- [test/harness-shared.test.ts](test/harness-shared.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/secret-schema-drift.test.ts](test/secret-schema-drift.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the QM repository. It serves as a technical reference for onboarding engineers to understand the implementation details, system boundaries, and data flow associated with these terms.

## Core Concepts

### Headless Core
The central Node.js application that serves as the execution engine of QM. It is "headless" because it provides no direct user interface, instead exposing a Fastify-based HTTP API for plugins (such as Slack and Web UI) and managing the agent orchestrator lifecycle [src/index.ts:12-39](). It coordinates identity, policy enforcement, scheduling, and agent execution.

### Harness
A model-agnostic abstraction layer that allows different LLM clients and execution runtimes to drive the QM core [src/config.ts:43](). Supported harnesses include `pi`, `opencode`, `codex`, and `claude` [src/config.ts:43](). The harness handles specific prompt formatting, context compaction, and tool-calling conventions of the underlying model providers [src/harness/mock-harness.ts:81-93]().

### Scope
The primary isolation boundary in QM. Every interaction, file, memory record, and sandbox is associated with a `ScopeId` [src/wiring.ts:89](). Scopes can be personal (associated with an individual user), tied to a channel, or scoped to an entire organization.
*   **Implementation:** Scopes are resolved for every execution turn to ensure that the agent operates strictly within authorized permissions and data boundaries [src/core/orchestrator.ts:12]().

### Turn
A single discrete exchange in a conversation where the agent receives input, optionally executes tools inside an isolated sandbox, and produces a structured response [test/orchestrator.test.ts:82-92](). The orchestrator manages the turn lifecycle, encompassing security screening, approval gating, tool dispatch, and memory capture [src/core/orchestrator.ts:84]().

### Tape
The immutable, append-only event log representing the history of a session (including user inputs, assistant thoughts, tool calls, tool results, and system entries) [src/core/orchestrator.ts:119](). Tape projection and folding mechanisms transform this raw event sequence into clean model contexts [src/harness/tape-fold.ts:109-110]().

### Reach
The cross-scope visibility and messaging subsystem (`src/resolution/scope-reach.ts`) that governs whether an agent or user can interact with assets, channels, or threads across different scope boundaries [src/core/orchestrator.ts:27-28]().

### Wake
The background trigger mechanism that awakens dormant agent sessions, crons, or background monitors via scheduled events or inbound webhooks [src/wiring.ts:128]().

Sources: [src/index.ts:12-39](), [src/config.ts:43](), [src/wiring.ts:89](), [src/core/orchestrator.ts:12](), [test/orchestrator.test.ts:82-92](), [src/harness/tape-fold.ts:109-110](), [src/resolution/scope-reach.ts:1-10]()

## Security & Governance

### Security Posture
A global or scope-level configuration governing agent autonomy and verification strictness [src/config.ts:44]().
*   **Strict:** Requires explicit human approval for all tool invocations [src/harness/mock-harness.ts:159-168]().
*   **Auto:** Automatically screens external data and tool results via an intermediate classifier before returning them to the model [src/security/security-posture.ts:82-92]().
*   **Dangerous:** Disables content screening and tool call pauses, relying solely on static command policies [src/security/security-posture.ts:1-25]().

### Command Policy
A set of deterministic matching rules evaluated against shell commands prior to execution in any sandbox environment [src/policy/command-policy.ts:1-20](). It intercepts potentially destructive commands (e.g., recursive deletes) even when operating under relaxed security postures [src/core/orchestrator.ts:2]().

### Capability Token
A short-lived, cryptographically signed token used to securely authorize distinct actions—such as accessing published applications, authenticating agent-authored webhooks, or authorizing egress proxy requests [src/core/orchestrator.ts:70-78]().

Sources: [src/config.ts:44](), [src/security/security-posture.ts:82-92](), [src/policy/command-policy.ts:1-20](), [src/core/orchestrator.ts:2](), [src/core/orchestrator.ts:70-78]()

## Loops, Delivery & Deployment

### Loop
An autonomous background agent loop (`src/loops/`) that executes scheduled or event-driven tasks, reviews items in an item ledger, and coordinates multi-step workflows without requiring immediate synchronous user input [src/wiring.ts:103-113]().

### Ship Gate
A governance checkpoint (`src/loops/ship-grant-store.ts`) that evaluates whether an agent-produced artifact, deployment, or output meets defined success criteria before it can be shipped or published to production [src/wiring.ts:112]().

### Deployment Layer
A bundled overlay of organization-specific configuration, protocol definitions, skills, and tools applied on top of the generic QM core [src/tools/primitives.ts:5](). Materialized and verified via the CLI before being deployed to the core API [src/config.ts:119]().

### Chassis
The shared plugin runtime (`plugins/chassis`) providing common HTTP helpers, routing wrappers, core client integrations, and security quarantine mechanisms used across all secondary UI and service plugins [src/api/deps.ts:1-70]().

Sources: [src/wiring.ts:103-113](), [src/tools/primitives.ts:5](), [src/config.ts:119](), [src/api/deps.ts:1-70]()

## System Components Mapping

### Natural Language to Code Entity Mapping (Deployment & Configuration)

This diagram maps deployment and configuration concepts to their underlying codebase structures.

"Deployment Configuration Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Deployment Config"]
        B["Hosting Target"]
        C["Deployment Layer"]
    end

    subgraph "Code Entity Space"
        A1["cli/src/secrets.ts: SecretSpec"]
        B1["src/config.ts: Config"]
        C1["src/deploy/deploy-service.ts: DeployService"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --"validates"--> B1
    B1 --"drives"--> C1
```
Sources: [cli/src/secrets.ts:19-27](), [src/config.ts:33-177](), [src/deploy/deploy-service.ts:1-41]()

### Natural Language to Code Entity Mapping (Runtime Architecture)

This diagram bridges architectural runtime components to their precise module implementations.

"Runtime Architecture Mapping"
```mermaid
graph LR
    subgraph "Conceptual Component"
        Core["Headless Core"]
        Orchestrator["Agent Orchestrator"]
        Tools["Agent Tools"]
    end

    subgraph "Implementation Entity"
        CoreSvc["src/index.ts: buildApp"]
        OrcSvc["src/core/orchestrator.ts: Orchestrator"]
        ToolPrim["src/tools/primitives.ts: ToolContext"]
    end

    Core --> CoreSvc
    Orchestrator --> OrcSvc
    Tools --> ToolPrim
```
Sources: [src/index.ts:14](), [src/core/orchestrator.ts:159](), [src/tools/primitives.ts:179]()

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Durable by Default** | The architectural mandate that all state requiring longevity must be persisted in Postgres rather than ephemeral process memory. | [src/config.ts:39-40]() |
| **Socket Mode** | A persistent WebSocket connection method used by the Slack plugin to operate behind firewalls without public ingress endpoints. | [src/index.ts:73-91]() |
| **PI** | The primary coding agent harness used for general reasoning and tool execution. | [src/config.ts:43]() |
| **Codex** | A specialized harness integration for handling code-heavy model workflows. | [src/config.ts:43]() |
| **Org Slug** | The canonical lowercase identifier representing an organization namespace. | [src/config.ts:38]() |
| **Shadow Rollout** | An execution mode where security classification or proxy decisions are evaluated and logged without actively blocking requests. | [src/config.ts:154-159]() |

Sources: [src/config.ts:38-43](), [src/config.ts:154-159](), [src/index.ts:73-91]()
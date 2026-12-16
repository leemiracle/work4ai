<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 16 Openwork Desktop Integration · fetched 2026-11-19 -->

# Openwork Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts](apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts)
- [apps/memos-local-openclaw/src/skill/evolver.ts](apps/memos-local-openclaw/src/skill/evolver.ts)
- [apps/memos-local-openclaw/tests/skill-auto-install.test.ts](apps/memos-local-openclaw/tests/skill-auto-install.test.ts)
- [apps/memos-local-plugin/package-lock.json](apps/memos-local-plugin/package-lock.json)
- [apps/memos-local-plugin/package.json](apps/memos-local-plugin/package.json)
- [apps/memos-local-plugin/viewer/src/stores/i18n.ts](apps/memos-local-plugin/viewer/src/stores/i18n.ts)
- [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx](apps/memos-local-plugin/viewer/src/views/SettingsView.tsx)
- [packages/memos-core/src/skill/evolver.ts](packages/memos-core/src/skill/evolver.ts)

</details>



This page documents the integration between **MemOS** and the **Openwork** open-source AI desktop agent ecosystem. The integration provides desktop agents with persistent, evolving memory through a specialized Electron-compatible architecture and high-performance production deployment strategies.

## High-Level Architecture

The integration bridges the "Natural Language Space" of user intent with the "Code Entity Space" of MemOS via a shared contract layer. This allows desktop agents to treat memory as a first-class operating system service.

### System Mapping: Intent to Implementation

The following diagram illustrates how high-level desktop agent requirements map to specific code entities within the MemOS integration layer.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["'Remember this task outcome'"]
        B["'What did I do last time?'"]
        C["'Follow this new procedure'"]
    end

    subgraph "Integration-Layer-Code-Entities"
        D["MemoryCore-Facade"]
        E["BaseMemoryAdapter"]
        F["RetrievalPipeline"]
    end

    subgraph "MemOS-Core-Code-Entities"
        G["L1-Trace"]
        H["L2-Policy"]
        I["Skill-Crystallization"]
        J["SkillEvolver"]
    end

    A -->|Dispatched-via| D
    B -->|Invokes| F
    C -->|Induces| H

    D -->|Implements| E
    E -->|Wraps| G
    F -->|Queries| G
    F -->|Queries| H
    H -->|Crystallizes-to| I
    I -->|Managed-by| J
```
**Sources:** [apps/memos-local-plugin/package.json:2-15](), [apps/memos-local-openclaw/src/skill/evolver.ts:17-36](), [packages/memos-core/src/skill/evolver.ts:17-36]()

## Key Components

The Openwork integration relies on several core packages and interfaces that facilitate communication between the Electron-based desktop environment and the MemOS backend.

| Component | Role | Primary Code Entities |
| :--- | :--- | :--- |
| **memos-local-plugin** | The core Reflect2Evolve algorithm implementation. | `MemoryCore`, `SkillEvolver` |
| **memos-core** | Shared memory logic and evolution engines. | `SkillEvolver`, `SkillGenerator` |
| **viewer** | A Preact-based UI for inspecting and configuring memory. | `SettingsView`, `i18n.ts` |
| **adapters** | Framework-specific bridges for OpenClaw and Hermes. | `SkillInstaller`, `RecallEngine` |

**Sources:** [apps/memos-local-plugin/package.json:2-15](), [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:115-184](), [apps/memos-local-openclaw/src/skill/evolver.ts:17-36]()

## Desktop Agent Lifecycle and Skill Evolution

The integration manages the lifecycle of agent interactions and the automatic "crystallization" of experiences into reusable skills. The `SkillEvolver` monitors task completion to determine if new skills should be generated or existing ones upgraded.

```mermaid
sequenceDiagram
    participant Agent as "Openwork Agent"
    participant Evolver as "SkillEvolver [evolver.ts]"
    participant Store as "SqliteStore [sqlite.ts]"
    participant LLM as "LLM Provider"

    Agent->>Evolver: onTaskCompleted(task)
    Evolver->>Store: getChunksByTask(taskId)
    Evolver->>Evolver: passesRuleFilter()
    Evolver->>LLM: findRelatedSkill(task)
    alt Related Skill Found
        Evolver->>LLM: handleExistingSkill (Upgrade)
    else New Skill Needed
        Evolver->>LLM: handleNewSkill (Generate)
    end
    Evolver->>Store: setTaskSkillMeta(status)
```
**Sources:** [apps/memos-local-openclaw/src/skill/evolver.ts:53-115](), [packages/memos-core/src/skill/evolver.ts:53-115](), [apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts:38-71]()

## Deployment and Production

For production environments, MemOS supports containerized deployment and fine-grained configuration via a dedicated Settings UI.

*   **Model Configuration**: Users can configure Embedding, LLM, and **Skill Evolver** slots independently via the `SettingsView`.
*   **Skill Installation**: The system supports automatic installation of recommended skills (e.g., those with 3+ scripts) when `autoInstall` is enabled.
*   **Internationalization**: The desktop viewer provides a multi-lingual interface (EN/ZH) for global accessibility.

For details, see [Production Deployment](#16.2).

**Sources:** [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:1-14](), [apps/memos-local-plugin/viewer/src/stores/i18n.ts:24-56](), [apps/memos-local-openclaw/tests/skill-auto-install.test.ts:102-170]()

---

## Child Pages

- [Openwork App and MemOS Integration](#16.1) — Detailed explanation of the Electron desktop agent integration, shared packages (`memos-core`, `adapter-base`), and the `BaseMemoryAdapter` interface.
- [Production Deployment](#16.2) — Technical guide for Helm/Kubernetes deployment, Docker Compose configuration, and production-grade database integration.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 8 Extension Points and Operations · fetched 2026-11-13 -->

# Extension Points and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/libs-ts.code-workspace](.vscode/libs-ts.code-workspace)
- [.vscode/settings.json](.vscode/settings.json)
- [apps/cua-spaces-web/src/bridge/__tests__/onboarding-telemetry.test.ts](apps/cua-spaces-web/src/bridge/__tests__/onboarding-telemetry.test.ts)
- [apps/cua-spaces/src-tauri/src/lib.rs](apps/cua-spaces/src-tauri/src/lib.rs)
- [apps/cua-spaces/src-tauri/src/telemetry.rs](apps/cua-spaces/src-tauri/src/telemetry.rs)
- [apps/cua-spaces/src/components/SettingsPanel.test.tsx](apps/cua-spaces/src/components/SettingsPanel.test.tsx)
- [apps/cua-spaces/src/native/telemetry.ts](apps/cua-spaces/src/native/telemetry.ts)
- [apps/cua-spaces/src/viewer/MediaCanvas.telemetry.test.tsx](apps/cua-spaces/src/viewer/MediaCanvas.telemetry.test.tsx)
- [docs/content/docs/cua-sdk/concepts/telemetry-events.mdx](docs/content/docs/cua-sdk/concepts/telemetry-events.mdx)
- [docs/content/docs/cua-sdk/concepts/telemetry.mdx](docs/content/docs/cua-sdk/concepts/telemetry.mdx)
- [libs/cua/crates/cua-sdk/src/native/agents.rs](libs/cua/crates/cua-sdk/src/native/agents.rs)
- [libs/cua/crates/cua-spaces-app-core/src/telemetry.rs](libs/cua/crates/cua-spaces-app-core/src/telemetry.rs)
- [libs/cua/crates/cua-spaces-cluster/Cargo.toml](libs/cua/crates/cua-spaces-cluster/Cargo.toml)
- [libs/cua/crates/cua-spaces-cluster/src/coordinator/sessions/telemetry.rs](libs/cua/crates/cua-spaces-cluster/src/coordinator/sessions/telemetry.rs)
- [libs/cua/crates/cua-spaces-cluster/src/coordinator/telemetry.rs](libs/cua/crates/cua-spaces-cluster/src/coordinator/telemetry.rs)
- [libs/cua/crates/cua-telemetry/src/client.rs](libs/cua/crates/cua-telemetry/src/client.rs)
- [libs/cua/crates/cua-telemetry/src/config.rs](libs/cua/crates/cua-telemetry/src/config.rs)
- [libs/cua/crates/cua-telemetry/src/events.rs](libs/cua/crates/cua-telemetry/src/events.rs)
- [libs/cua/crates/cua-telemetry/src/lib.rs](libs/cua/crates/cua-telemetry/src/lib.rs)
- [libs/cua/crates/cua-telemetry/src/schema.rs](libs/cua/crates/cua-telemetry/src/schema.rs)
- [libs/cua/crates/cua-telemetry/tests/privacy.rs](libs/cua/crates/cua-telemetry/tests/privacy.rs)
- [libs/python/agent/README.md](libs/python/agent/README.md)
- [libs/python/agent/pyproject.toml](libs/python/agent/pyproject.toml)
- [libs/python/core/README.md](libs/python/core/README.md)
- [libs/python/core/pyproject.toml](libs/python/core/pyproject.toml)
- [libs/python/som/CHANGELOG.md](libs/python/som/CHANGELOG.md)
- [libs/python/som/README.md](libs/python/som/README.md)
- [libs/python/som/pyproject.toml](libs/python/som/pyproject.toml)
- [libs/typescript/.gitignore](libs/typescript/.gitignore)
- [libs/typescript/README.md](libs/typescript/README.md)
- [libs/typescript/core/README.md](libs/typescript/core/README.md)
- [libs/typescript/core/package.json](libs/typescript/core/package.json)
- [libs/typescript/package.json](libs/typescript/package.json)
- [libs/typescript/pnpm-lock.yaml](libs/typescript/pnpm-lock.yaml)
- [libs/typescript/pnpm-workspace.yaml](libs/typescript/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as a high-level overview of how to extend Cua's functionality and manage its operations. It covers mechanisms for customizing agent behavior, integrating with external systems, and monitoring the platform's health and usage. Detailed information for each topic is provided in dedicated child pages.

## Extension Point Overview

Cua offers several key extension points that allow developers to tailor the platform to specific needs. These include:

*   **Callbacks, Custom Loops, and Tools**: Mechanisms for injecting custom logic into the agent's lifecycle, defining new agent behaviors, and integrating external functionalities as tools.
*   **Telemetry System**: A comprehensive system for collecting and reporting usage data across various Cua components and languages.
*   **Trajectory Recording, Budgets, and Logging**: Features for capturing agent interactions, managing operational costs, and maintaining detailed logs for debugging and analysis.

The following diagram illustrates the relationship between these high-level extension and operation categories within the Cua ecosystem.

### Cua Extension and Operation Categories
```mermaid
graph TD
    A[Cua Platform] --> B{Extension Points & Operations};

    B --> C[Callbacks, Custom Loops & Tools];
    B --> D[Telemetry System];
    B --> E[Trajectory Recording, Budgets & Logging];

    C -- "Customize Agent Behavior" --> F[Agent Intelligence System];
    C -- "Integrate External Functionality" --> G[Core SDK Components];

    D -- "Monitor Usage & Performance" --> H[All Cua Components];
    D -- "Data Collection & Reporting" --> I[PostHog];

    E -- "Record Agent Interactions" --> J[cua-driver];
    E -- "Manage Costs" --> K[Agent Intelligence System];
    E -- "Debug & Analyze" --> L[Logging Infrastructure];
```
Sources: [libs/python/agent/pyproject.toml:6-10](), [libs/python/core/pyproject.toml:6-12](), [libs/typescript/core/package.json:5-6]()

## 8.1. Callbacks, Custom Loops and Tools

This section introduces the primary ways to extend the `ComputerAgent`'s behavior. You can inject custom logic at various points in the agent's execution flow using callbacks, define entirely new agent decision-making processes with custom loops, and provide the agent with new capabilities through custom tools. These mechanisms allow for deep customization without altering the core Cua codebase.

For details, see [Callbacks, Custom Loops and Tools](#8.1).

## 8.2. Telemetry System

Cua incorporates a robust telemetry system designed to collect anonymous usage data across its diverse components, including Python, TypeScript, Swift, and Rust SDKs, as well as the CLI and daemon. This system adheres to a strict schema (`cua-telemetry`) to ensure data consistency and privacy. It leverages platforms like PostHog for analytics, with clear opt-in/opt-out mechanisms and privacy tests to safeguard user data.

The telemetry system is defined by a schema that dictates every event and property, ensuring no free-form text is collected to prevent PII leakage [libs/cua/crates/cua-telemetry/src/schema.rs:1-13](). Events are categorized into tiers, such as `Tier::Usage` for anonymous product analytics [libs/cua/crates/cua-telemetry/src/schema.rs:62-66]().

### Telemetry Data Flow
```mermaid
graph TD
    subgraph "Cua Ecosystem"
        A[Python SDK] --> B(Telemetry Client);
        C[TypeScript SDK] --> B;
        D[Swift SDK] --> B;
        E[Rust SDK/CLI] --> B;
        F[Cua Spaces App] --> B;
        G[Cua Daemon] --> B;
    end

    subgraph "Telemetry System"
        B --> H{Event Builders};
        H --> I[Schema Validation];
        I -- "Valid Events" --> J[Telemetry Sink];
        J -- "Batched & Encrypted" --> K[PostHog];
    end

    subgraph "Privacy & Control"
        L[User Settings] -- "Opt-in/Out" --> B;
        M[Privacy Tests] -- "Ensures No PII" --> I;
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [libs/cua/crates/cua-telemetry/src/schema.rs:90-103](), [libs/cua/crates/cua-telemetry/src/events.rs:1-8](), [libs/cua/crates/cua-telemetry/tests/privacy.rs:1-12](), [docs/content/docs/cua-sdk/concepts/telemetry-events.mdx:10-15]()

For details, see [Telemetry System](#8.2).

## 8.3. Trajectory Recording, Budgets and Logging

This section focuses on the operational aspects of running Cua agents, including capturing their interactions, managing resource consumption, and maintaining detailed logs. The `TrajectorySaverCallback` is central to recording agent activities, providing valuable data for analysis and debugging. Budgeting mechanisms help control costs associated with agent execution, while comprehensive logging callbacks ensure that all significant events are recorded. Tools like `driver doctor/diagnose` provide health reports and insights into the system's state.

For details, see [Trajectory Recording, Budgets and Logging](#8.3).

---


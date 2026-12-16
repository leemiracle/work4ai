<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 7 Integrations & Cloud Providers · fetched 2026-11-19 -->

# Integrations & Cloud Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ci/bitrise.mdx](docs/ci/bitrise.mdx)
- [docs/ci/codemagic.mdx](docs/ci/codemagic.mdx)
- [docs/ci/eas-workflows.mdx](docs/ci/eas-workflows.mdx)
- [docs/integrations/eas.mdx](docs/integrations/eas.mdx)
- [docs/integrations/index.mdx](docs/integrations/index.mdx)
- [packages/eas/README.md](packages/eas/README.md)
- [packages/eas/src/client.ts](packages/eas/src/client.ts)
- [packages/eas/src/project.ts](packages/eas/src/project.ts)
- [packages/eas/src/provider.ts](packages/eas/src/provider.ts)
- [packages/eas/tests/unit/client.test.ts](packages/eas/tests/unit/client.test.ts)
- [packages/eas/tests/unit/eas.test.ts](packages/eas/tests/unit/eas.test.ts)

</details>



## Purpose and Scope

The integrations and cloud providers subsystem bridges `e2e` execution targets with external compute environments, hosted hardware infrastructure, and collaborative code-hosting platforms [docs/integrations/index.mdx:9-12](). Rather than requiring local simulators, physical mobile devices, or manual local browser installation, `e2e` supports remote execution via pluggable provider packages that adhere to the engine SPI contracts. 

This page serves as a high-level overview of hosted device/browser services and CI/collaboration reporters. For in-depth technical specifications and configuration options, see the child pages:
- Hosted Device & Browser Providers [Hosted Device & Browser Providers](#7.1)
- GitHub Integration & ACP [GitHub Integration & ACP](#7.2)

```mermaid
graph TD
    subgraph "Core Execution"
        A["e2e.config.ts"] --> B["Mobile/Web Engines"]
    end
    subgraph "Hosted Cloud Providers"
        B --> C["@e2e-dev/eas expoSimulators()"]
        B --> D["@e2e-dev/kernel"]
        B --> E["@e2e-dev/browserstack"]
        B --> F["@e2e-dev/e2b"]
    end
    subgraph "CI and Collaboration"
        G["@e2e-dev/github"] --> H["PR Comment & Merge"]
        I["@e2e-dev/acp"] --> J["Agent Client Protocol"]
    end
    
    classDef default stroke:#000,fill:none;
```

Sources: [docs/integrations/index.mdx:9-38](), [packages/eas/src/provider.ts:95-104]()

---

## Hosted Device & Browser Providers

Hosted providers decouple test execution from local hardware limits. By swapping out provider configurations in `e2e.config.ts`, targets can scale across cloud-native environments without altering test scripts [docs/integrations/index.mdx:9-12](). Official provider packages cover browsers (Chromium microVMs, headless instances) and mobile devices (iOS simulators, Android emulators, and real hardware fleets).

The provider interface exposes standardized lifecycle hooks for leasing, booting, configuring, instrumenting, and releasing remote runtimes. For example, `@e2e-dev/eas` provides `expoSimulators()` which talks directly to the Expo GraphQL API over `fetch` without needing a local mobile SDK [packages/eas/src/provider.ts:1-7], [packages/eas/src/client.ts:1-4].

```mermaid
graph LR
    subgraph "Provider Subsystem"
        K["DeviceProvider / BrowserProvider"] --> L["expoSimulators() @e2e-dev/eas"]
        K --> M["kernel @e2e-dev/kernel"]
        K --> N["browserstack @e2e-dev/browserstack"]
        K --> O["testmu @e2e-dev/testmu"]
    end
    subgraph "Remote Infrastructure"
        L --> P["api.expo.dev/graphql"]
        M --> Q["Hosted Chromium Worker"]
        N --> R["App Automate Fleet"]
        O --> S["Real Device Cloud"]
    end
    
    classDef default stroke:#000,fill:none;
```

For complete implementation details, configuration tables, and usage examples across all provider packages (`limrun`, `kernel`, `lightpanda`, `smol`, `browserstack`, `e2b`, `testmu`, and `eas`), see [Hosted Device & Browser Providers](#7.1).

Sources: [docs/integrations/index.mdx:13-38](), [packages/eas/src/provider.ts:1-6](), [packages/eas/src/client.ts:1-10]()

---

## GitHub Integration & ACP

Beyond raw test execution, `e2e` integrates tightly with pull request workflows, automated reporting, and agentic communication protocols. The `@e2e-dev/github` package handles rich status reporting, inline pull request comments, automated review posting, and conditional merging based on test verdicts. 

Concurrently, the `@e2e-dev/acp` package implements the Agent Client Protocol (ACP), exposing standard control channels for external coding assistants, CI orchestrators, and multi-agent loops to inspect steps, trigger goals, and stream observations.

```mermaid
graph TD
    subgraph "CI Pipeline & GitHub"
        T["e2e run --reporter"] --> U["@e2e-dev/github Reporter"]
        U --> V["GitHub PR Check"]
        U --> W["Comment / Post Merge"]
    end
    subgraph "Agent Client Protocol"
        X["External Agent Client"] --> Y["@e2e-dev/acp Executor"]
        Y --> Z["Agent Subsystem & Tool Loop"]
    end
    
    classDef default stroke:#000,fill:none;
```

For detailed specifications on PR comment structures, step annotation mapping, authentication tokens, and Agent Client Protocol bindings, see [GitHub Integration & ACP](#7.2).

Sources: [docs/integrations/index.mdx:40-47]()

---


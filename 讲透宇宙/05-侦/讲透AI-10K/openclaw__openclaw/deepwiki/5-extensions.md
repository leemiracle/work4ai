<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 5 Extensions · fetched 2026-11-19 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/architecture.md](docs/plugins/architecture.md)
- [scripts/perf/plugin-capture-stat-measure.ts](scripts/perf/plugin-capture-stat-measure.ts)
- [scripts/perf/plugin-recovery-transport-measure.ts](scripts/perf/plugin-recovery-transport-measure.ts)
- [src/plugins/plugin-generation-artifact.native-reference.test.ts](src/plugins/plugin-generation-artifact.native-reference.test.ts)
- [src/plugins/plugin-generation-artifact.open-batch.test.ts](src/plugins/plugin-generation-artifact.open-batch.test.ts)
- [src/plugins/plugin-generation-artifact.types.ts](src/plugins/plugin-generation-artifact.types.ts)
- [src/plugins/plugin-generation-capture.ts](src/plugins/plugin-generation-capture.ts)
- [src/plugins/plugin-generation-file-capture.ts](src/plugins/plugin-generation-file-capture.ts)
- [src/plugins/plugin-generation-native-roots.test.ts](src/plugins/plugin-generation-native-roots.test.ts)
- [src/plugins/plugin-generation-native-roots.ts](src/plugins/plugin-generation-native-roots.ts)
- [src/plugins/plugin-generation-preparation.worker.ts](src/plugins/plugin-generation-preparation.worker.ts)
- [src/plugins/plugin-generation-source-lookup.test.ts](src/plugins/plugin-generation-source-lookup.test.ts)
- [src/plugins/plugin-generation-source-lookup.ts](src/plugins/plugin-generation-source-lookup.ts)
- [src/plugins/plugin-generation-worker-codec.test.ts](src/plugins/plugin-generation-worker-codec.test.ts)
- [src/plugins/plugin-generation-worker-codec.ts](src/plugins/plugin-generation-worker-codec.ts)
- [src/plugins/plugin-generation-worker-contract.ts](src/plugins/plugin-generation-worker-contract.ts)
- [src/plugins/plugin-generation-worker.test.ts](src/plugins/plugin-generation-worker.test.ts)
- [src/plugins/plugin-generation-worker.ts](src/plugins/plugin-generation-worker.ts)
- [src/plugins/plugin-instance-module-loader.ts](src/plugins/plugin-instance-module-loader.ts)
- [src/plugins/plugin-native-admission-state.ts](src/plugins/plugin-native-admission-state.ts)
- [src/plugins/plugin-native-admission.ts](src/plugins/plugin-native-admission.ts)
- [src/plugins/plugin-native-namespace.test.ts](src/plugins/plugin-native-namespace.test.ts)
- [src/plugins/plugin-native-namespace.ts](src/plugins/plugin-native-namespace.ts)
- [src/plugins/plugin-native-root-lease.ts](src/plugins/plugin-native-root-lease.ts)

</details>



Overview of OpenClaw's extensibility through plugins, skills, and template packages, including ClawHub integration. Link to plugin architecture, skills system, templates, and examples.

Extensions provide OpenClaw's primary mechanism for adding new capabilities without modifying core source code. OpenClaw supports three primary extension paradigms: **Plugins** (modular TypeScript/JavaScript packages registering runtime capabilities, hooks, and services) [docs/plugins/architecture.md:34-57](), **Skills** (Markdown-based agent capability definitions containing instructions and guiding context), and **Agent Templates & Packages** (modular package units under `src/templates`).

This is a PARENT page. For detailed technical specifications, APIs, and step-by-step guides, refer to the child pages:
- [Plugin Architecture](#5.1) — Explain the plugin SDK, manifest-driven activation (`openclaw.plugin.json`), registration APIs, capability providers, SDK subpaths, plugin state stores, module generation/loading, hooks and isolation, API diff baselines, and boundary enforcement.
- [Skills System](#5.2) — Document `SKILL.md` format, skill discovery/loading, workspace vs library vs managed skills, the skills CLI, skill workshop, ClawHub install lifecycle, and the bundled `./skills` library and custodian-skills.
- [Plugin Examples](#5.3) — Walk through representative plugins: OAuth providers, Crabbox worker provider, workboard, logbook, knowledge, memory backends, diagnostics exporters, qa-channel, and search providers; plus the plugins page/catalog discovery UI.
- [Agent Templates & Packages](#5.4) — Document the `src/templates` subsystem (formerly Claws): `CLAW.md` manifests and schema, bundled role templates under `docs/reference/templates`, add/update/remove lifecycle, provenance tracking, ClawHub sources, tool policy consent, package containment, path containment, and project builds.

---

## Extension Subsystems and Code Entities

The extension framework bridges high-level user concepts in Natural Language Space with internal module structures and runtime services in Code Entity Space. Workers and loaders manage plugin snapshot capture, native admission, and module resolution.

Title: Extension Subsystems Bridge
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PluginSystem["PluginSystem"]
        SkillsSystem["SkillsSystem"]
        TemplatePackages["TemplatePackages"]
        ClawHubCatalog["ClawHubCatalog"]
    end

    subgraph "Code_Entity_Space"
        ServiceManager["src/plugins/plugin-generation-preparation.worker.ts"]
        ModuleLoader["src/plugins/plugin-instance-module-loader.ts"]
        WorkerModule["src/plugins/plugin-generation-worker.ts"]
        AdmissionState["src/plugins/plugin-native-admission-state.ts"]
    end

    PluginSystem --> ServiceManager
    PluginSystem --> ModuleLoader
    SkillsSystem --> ModuleLoader
    TemplatePackages --> WorkerModule
    ClawHubCatalog --> AdmissionState

    style PluginSystem fill:none,stroke:#333,stroke-width:1px
    style SkillsSystem fill:none,stroke:#333,stroke-width:1px
    style TemplatePackages fill:none,stroke:#333,stroke-width:1px
    style ClawHubCatalog fill:none,stroke:#333,stroke-width:1px
    style ServiceManager fill:none,stroke:#333,stroke-width:1px
    style ModuleLoader fill:none,stroke:#333,stroke-width:1px
    style WorkerModule fill:none,stroke:#333,stroke-width:1px
    style AdmissionState fill:none,stroke:#333,stroke-width:1px
```

Sources: [src/plugins/plugin-generation-preparation.worker.ts:1-15](), [src/plugins/plugin-instance-module-loader.ts:1-35](), [src/plugins/plugin-generation-worker.ts:1-30](), [src/plugins/plugin-native-admission-state.ts:80-112]()

---

## Plugin Architecture and SDK Integration

Plugins are manifest-driven. Every native plugin must ship an `openclaw.plugin.json` in its root directory [docs/plugins/architecture.md:1-10](). The Gateway reads this file to validate configuration and determine capabilities prior to executing any plugin code via isolated workers and loaders such as `src/plugins/plugin-generation-preparation.worker.ts` and `src/plugins/plugin-instance-module-loader.ts` [src/plugins/plugin-generation-preparation.worker.ts:1-15](), [src/plugins/plugin-instance-module-loader.ts:1-35]().

Plugins interact with the core Gateway via the typed Plugin SDK (`openclaw/plugin-sdk/*`). The SDK provides helpers for runtime execution (`api.runtime`), database interactions, and capability registrations such as `api.registerProvider(...)` and `api.registerChannel(...)` [docs/plugins/architecture.md:34-57]().

For full details on the SDK surface, capability providers, state stores, module loading isolation, and boundary enforcement, see [Plugin Architecture](#5.1).

Sources: [docs/plugins/architecture.md:1-57](), [src/plugins/plugin-generation-preparation.worker.ts:1-15](), [src/plugins/plugin-instance-module-loader.ts:1-35]()

---

## Skills System

Skills augment agent behavior through natural language instructions, examples, and guiding context formatted as `SKILL.md` files. They allow dynamic expansion of agent capabilities across sessions.

Skills are discovered across multiple tiers:
- **Workspace skills**: Local to a project or agent workspace directory.
- **Library skills**: Bundled within the repository under `./skills` and `custodian-skills`.
- **Managed skills**: Installed dynamically via ClawHub and the skills CLI.

For installation lifecycles, parsing rules, and CLI interactions, see [Skills System](#5.2).

Sources: [docs/plugins/architecture.md:34-57]()

---

## Plugin Examples

OpenClaw bundles and supports a variety of representative plugins demonstrating different architectural patterns:
- **OAuth Providers**: Authentication and token exchange extensions.
- **Crabbox Worker Provider**: Secure worker environment provisioning and runtime containment.
- **Workboard & Logbook**: SQLite-backed tracking and productivity extensions.
- **Knowledge & Memory Backends**: Embedding caches, knowledge scribes, and vector search integrations [docs/plugins/architecture.md:34-45]().
- **Diagnostics Exporters**: Metrics collection and formatting extensions.
- **Search Providers & Web Fetch**: Integrations such as Brave, Firecrawl, and Tavily [docs/plugins/architecture.md:49-50]().
- **Channel Plugins**: Implementations for messaging platforms like Matrix and MS Teams [docs/plugins/architecture.md:51]().

For code walkthroughs, implementation patterns, and the Control UI discovery catalog, see [Plugin Examples](#5.3).

Sources: [docs/plugins/architecture.md:34-51]()

---

## Agent Templates & Packages

The `src/templates` subsystem (formerly referred to as Claws) introduces modular package management using `CLAW.md` manifests. Agent templates support bundled role templates under `docs/reference/templates`, add/update/remove lifecycles, provenance tracking, tool policy consent checks, package containment, path containment, and project builds.

For schema definitions and lifecycle management, see [Agent Templates & Packages](#5.4).

Sources: [src/plugins/plugin-generation-worker.ts:1-30]()

---

## ClawHub Integration

ClawHub serves as the central repository for official and community extensions. The integration allows seamless installation and updates of external packages. Hosted catalogs are managed via `src/plugins/plugin-generation-worker.ts` and `src/plugins/plugin-native-admission-state.ts`, validating against schema constraints and check for monotonicity to prevent rollback attacks [src/plugins/plugin-generation-worker.ts:1-30](), [src/plugins/plugin-native-admission-state.ts:80-112]().

Sources: [src/plugins/plugin-generation-worker.ts:1-30](), [src/plugins/plugin-native-admission-state.ts:80-112]()

---


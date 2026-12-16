<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 13 Plugin Ecosystem · fetched 2026-11-19 -->

# Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/all-plugins-smoke.yml](.github/workflows/all-plugins-smoke.yml)
- [.github/workflows/no-metaharness-smoke.yml](.github/workflows/no-metaharness-smoke.yml)
- [.github/workflows/validate-marketplace.yml](.github/workflows/validate-marketplace.yml)
- [plugins/README.md](plugins/README.md)
- [plugins/ruflo-console/hooks/data/plugin-catalog.ts](plugins/ruflo-console/hooks/data/plugin-catalog.ts)
- [plugins/ruflo-console/hooks/plugin-catalog.ts](plugins/ruflo-console/hooks/plugin-catalog.ts)
- [plugins/ruflo-console/hooks/plugin-map.ts](plugins/ruflo-console/hooks/plugin-map.ts)
- [plugins/ruflo-console/hooks/views/plugin-catalog.ts](plugins/ruflo-console/hooks/views/plugin-catalog.ts)
- [plugins/ruflo-console/tests/plugin-catalog.spec.ts](plugins/ruflo-console/tests/plugin-catalog.spec.ts)
- [plugins/ruflo-console/tests/plugin-coverage.spec.ts](plugins/ruflo-console/tests/plugin-coverage.spec.ts)
- [scripts/__tests__/ci-test-ratchet.test.mjs](scripts/__tests__/ci-test-ratchet.test.mjs)
- [scripts/check-metaharness-compat.mjs](scripts/check-metaharness-compat.mjs)
- [scripts/ci-test-excluded.txt](scripts/ci-test-excluded.txt)
- [scripts/ci-test-ratchet.mjs](scripts/ci-test-ratchet.mjs)
- [scripts/smoke-all-plugins.mjs](scripts/smoke-all-plugins.mjs)
- [scripts/smoke-plugin-registry-signature.mjs](scripts/smoke-plugin-registry-signature.mjs)
- [tests/all-plugins-smoke-workflow.test.mjs](tests/all-plugins-smoke-workflow.test.mjs)
- [tests/external-plugins.test.mjs](tests/external-plugins.test.mjs)
- [v3/@claude-flow/cli/__tests__/bounded-worker-pool.test.ts](v3/@claude-flow/cli/__tests__/bounded-worker-pool.test.ts)
- [v3/@claude-flow/cli/__tests__/plugins-install-scripts-3557.test.ts](v3/@claude-flow/cli/__tests__/plugins-install-scripts-3557.test.ts)
- [v3/@claude-flow/cli/__tests__/plugins-registry-trust-fail-closed.test.ts](v3/@claude-flow/cli/__tests__/plugins-registry-trust-fail-closed.test.ts)
- [v3/@claude-flow/cli/__tests__/plugins-trust-3557.test.ts](v3/@claude-flow/cli/__tests__/plugins-trust-3557.test.ts)
- [v3/@claude-flow/cli/__tests__/plugins-upgrade-trust-gate.test.ts](v3/@claude-flow/cli/__tests__/plugins-upgrade-trust-gate.test.ts)
- [v3/@claude-flow/cli/src/commands/plugins.ts](v3/@claude-flow/cli/src/commands/plugins.ts)
- [v3/@claude-flow/cli/src/plugins/manager.ts](v3/@claude-flow/cli/src/plugins/manager.ts)
- [v3/@claude-flow/cli/src/plugins/store/discovery.ts](v3/@claude-flow/cli/src/plugins/store/discovery.ts)
- [v3/@claude-flow/cli/src/plugins/store/index.ts](v3/@claude-flow/cli/src/plugins/store/index.ts)
- [v3/@claude-flow/cli/src/plugins/store/types.ts](v3/@claude-flow/cli/src/plugins/store/types.ts)
- [v3/@claude-flow/cli/src/plugins/trust-policy.ts](v3/@claude-flow/cli/src/plugins/trust-policy.ts)
- [v3/@claude-flow/cli/src/transfer/ipfs/client.ts](v3/@claude-flow/cli/src/transfer/ipfs/client.ts)
- [v3/@claude-flow/security/__tests__/plugin-integrity-verifier.test.ts](v3/@claude-flow/security/__tests__/plugin-integrity-verifier.test.ts)
- [v3/@claude-flow/security/src/index.ts](v3/@claude-flow/security/src/index.ts)
- [v3/@claude-flow/security/src/mcp-caller-identity.ts](v3/@claude-flow/security/src/mcp-caller-identity.ts)
- [v3/@claude-flow/security/src/plugins/integrity-verifier.ts](v3/@claude-flow/security/src/plugins/integrity-verifier.ts)
- [v3/docs/adr/ADR-484-external-marketplace-plugins.md](v3/docs/adr/ADR-484-external-marketplace-plugins.md)

</details>



The Ruflo plugin ecosystem provides a decentralized and extensible architecture designed to augment the platform's core capabilities with 32+ official and community plugins. At its heart lies an **IPFS-backed marketplace** enabling discovery, installation, and lifecycle management of a wide variety of plugins including specialized AI agents, hooks, CLI commands, and integrations. The system is built for high reliability and security, leveraging cryptographic signatures and trust policies to ensure only authorized plugins are executed.

This page offers a high-level overview of the ecosystem, highlighting core components such as the decentralized registry, official plugins, the console cockpit, mods, MetaHarness integration, and Claude Code integration. For technical details and implementation specifics, refer to the linked child pages.

---

## Plugin System Architecture

Ruflo’s plugin system is founded on a **decentralized discovery service** that uses the InterPlanetary Name System (IPNS) alongside the InterPlanetary File System (IPFS) to fetch and verify plugin registries, while supporting external git-subdir marketplace entries (such as Agentic QE) [v3/@claude-flow/cli/src/plugins/store/discovery.ts:2-198](), [v3/docs/adr/ADR-484-external-marketplace-plugins.md:27-58]().

**Key attributes of the architecture include:**

- **PluginDiscoveryService**: Resolves and fetches plugin registries via IPNS and verifies their Ed25519 digital signatures to prevent tampering or impersonation [v3/@claude-flow/cli/src/plugins/store/discovery.ts:167-198]().
- **Registry Configuration**: Supports multiple registries such as `claude-flow-official` and community registries, configured with IPNS names, trusted public keys, and caching policies [v3/@claude-flow/cli/src/plugins/store/discovery.ts:61-104]().
- **Trust Policy Enforcement**: Plugins declare trust levels and permissions that the system evaluates during installation to allow or withhold execution of hooks and commands [v3/@claude-flow/cli/src/plugins/trust-policy.ts:25-100]().
- **PluginManager**: Bridges registry discovery with local persistence, handling installation (from npm, IPFS, or git), enabling/disabling plugins, applying trust policies, and running lifecycle hooks [v3/@claude-flow/cli/src/plugins/manager.ts:1-190]().

### Title: Plugin Resolution Flow

```mermaid
graph TD
    subgraph "RegistryDiscovery"
        Start["PluginDiscoveryService.discoverRegistry()"]
        IPNS["resolveIPNS(ipnsName)"]
        CID["IPFS_CID_registry"]
        Start --> IPNS --> CID
    end

    subgraph "SecurityValidation"
        CID --> Fetch["fetchFromIPFS(cid)"]
        Fetch --> Verify["verifyEd25519Signature()"]
        Verify -->|fail| Demo["Fallback to built-in safe registry"]
        Verify -->|pass| Cache["Cache verified registry"]
    end

    subgraph "LocalManagement"
        Cache --> PM["PluginManager.initialize()"]
        PM --> Install["install(pluginId)"]
        Install --> Load["Load plugin module and enable"]
    end
```

For a comprehensive explanation of loaders, base-plugin interfaces, IPFS registries, trust boundaries, and plugin templates, see [Plugin System Architecture](#13.1).

Sources: [v3/@claude-flow/cli/src/plugins/store/discovery.ts:1-198](), [v3/@claude-flow/cli/src/plugins/trust-policy.ts:1-149](), [v3/@claude-flow/cli/src/plugins/manager.ts:1-190](), [v3/docs/adr/ADR-484-external-marketplace-plugins.md:2-58]()

---

## Official Plugins Reference

Ruflo ships with a curated set of **32 official plugins** under `plugins/` providing foundational functionality, memory backends, security auditing, and domain-specialized capabilities [plugins/README.md:1-80]().

### Core and Domain-Specific Plugins

| Plugin Name | Description | Source Reference |
|---|---|---|
| `ruflo-core` | Core MCP tools, orchestration patterns, and utilities | [.claude-plugin/marketplace.json:10-13]() |
| `ruflo-swarm` | Swarm topologies, Monitor streams, and worktree isolation | [.claude-plugin/marketplace.json:30-33]() |
| `ruflo-agentdb` | AgentDB with HNSW vector search and causal graphs | [.claude-plugin/marketplace.json:81-84]() |
| `ruflo-rag-memory` | SOTA RAG with hybrid search and Graph RAG integration | [.claude-plugin/marketplace.json:45-48]() |
| `ruflo-ruvector` | FlashAttention-3, Graph RAG, hybrid search, and Brain AGI | [plugins/README.md:34-34]() |
| `ruflo-security-audit` | CVE scanning, dependency vulnerability checks, and policy gates | [.claude-plugin/marketplace.json:40-43]() |
| `ruflo-metaharness` | MetaHarness integration for scoring, threat-modeling, and audits | [.claude-plugin/marketplace.json:160-162]() |

For full details on all 32 official plugins and recommended stacks, see [Official Plugins Reference](#13.2).

Sources: [.claude-plugin/marketplace.json:1-176](), [plugins/README.md:1-93]()

---

## Plugin Entity Mapping

To illustrate how plugins link natural language concepts to concrete code artifacts and runtime entities, consider the `ruflo-music` plugin (or domain plugins) as an example, mapping user intents to specific agents and skills.

### Title: Natural Language to Plugin Code Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        L1["WriteLyricsIntent"]
        L2["GenerateAudioIntent"]
        L3["PerformMasteringIntent"]
    end

    subgraph "CodeEntitySpace"
        L1 --> AgentLyrics["agents/music-composer.md"]
        L2 --> AgentProducer["agents/music-producer.md"]
        L3 --> SkillMaster["skills/music-master/SKILL.md"]

        AgentLyrics -.-> FuncCreateLyrics["create_production:lyrics"]
        AgentProducer -.-> MCPCreateProd["mcp__cogmusic__create_production"]
        SkillMaster -.-> MCPMaster["mcp__cogmusic__master"]
    end

    subgraph "FilesystemLocation"
        AgentLyrics --- PluginFolder["plugins/ruflo-music/agents/"]
        AgentProducer --- PluginFolder
        SkillMaster --- SkillFolder["plugins/ruflo-music/skills/"]
    end
```

Sources: [plugins/README.md:112-124](), [plugins/ruflo-console/hooks/plugin-map.ts:14-64]()

---

## Claude Code Plugin

The `.claude-plugin/` directory and marketplace manifest support direct Claude Code integration, offering 150+ slash commands, 100+ specialized agents, skills, and hooks without requiring the full CLI installation [.claude-plugin/marketplace.json:1-16](), [plugins/README.md:1-4]().

- **Marketplace Manifest**: Registers internal plugins and external git-subdir sources (such as `agentic-qe-fleet`) [.claude-plugin/marketplace.json:8-64](), [v3/docs/adr/ADR-484-external-marketplace-plugins.md:27-34]().
- **Direct Integration**: Directly hooks into Claude Code's extension model using `plugin.json` configurations and skill definitions [plugins/README.md:114-124]().

For details, see [Claude Code Plugin](#13.3).

Sources: [.claude-plugin/marketplace.json:1-176](), [plugins/README.md:1-124](), [v3/docs/adr/ADR-484-external-marketplace-plugins.md:2-58]()

---

## Ruflo Console Cockpit

The `ruflo-console` plugin is the largest plugin in the repository (700+ files), functioning as a pure-functional TUI/cockpit rendering dashboards inside Claude Code and standalone [plugins/ruflo-console/hooks/plugin-map.ts:28-28]().

- **Console Architecture**: Controller/pane view layouts, immutable state management, and host filesystem probes [plugins/ruflo-console/hooks/plugin-map.ts:1-68]().
- **Console Views**: Covers overview, swarm, memory, learning, security, metaharness lab, devtools, and terminal views [plugins/ruflo-console/hooks/plugin-map.ts:14-64]().
- **Standalone TUI**: Exposes the `ruflo tui` command for out-of-band management and model control access levels [v3/@claude-flow/cli/src/commands/plugins.ts:27-44]().

For comprehensive details, see [Ruflo Console Cockpit](#13.4).

Sources: [plugins/ruflo-console/hooks/plugin-map.ts:1-74](), [v3/@claude-flow/cli/src/commands/plugins.ts:27-44]()

---

## Mods System

The Claude Code function-hook 'mods' system (ADR-404) provides lightweight extensions across the fleet [v3/docs/adr/ADR-484-external-marketplace-plugins.md:7-15]().
- **Plugin Hooks**: Includes `guard`, `route`, `cost`, `rollup`, `guidance`, `delivery`, `describe`, `probe`, `trust`, and `ownership` hooks.
- **CLI Commands**: Manages installation, application, and plugin resolution for mods.

For details, see [Mods System](#13.5).

Sources: [v3/docs/adr/ADR-484-external-marketplace-plugins.md:1-63]()

---

## MetaHarness Integration

The `ruflo-metaharness` plugin provides CLI and MCP surfaces for code scoring, genome analysis, mcp scanning, threat modeling, minting, OIA audits, similarity calculations, drift detection, and flywheel learning [v3/docs/adr/ADR-484-external-marketplace-plugins.md:2-15](), [.github/workflows/no-metaharness-smoke.yml:46-133]().
- **Graceful Degradation**: Adheres to ADR-150, ensuring Ruflo remains operational even if MetaHarness packages are removed [.github/workflows/no-metaharness-smoke.yml:1-14]().

For details, see [MetaHarness Integration](#13.6).

Sources: [.github/workflows/no-metaharness-smoke.yml:1-146](), [v3/docs/adr/ADR-484-external-marketplace-plugins.md:1-63]()

---

## Plugin Management CLI

Ruflo provides CLI commands for decentralized plugin management:

| Command | Description |
|---|---|
| `ruflo plugins list` | Lists installed and available plugins from the IPFS registry [v3/@claude-flow/cli/src/commands/plugins.ts:27-44]() |
| `ruflo plugins install` | Installs plugins from IPFS or npm with trust and integrity verification [v3/@claude-flow/cli/src/plugins/manager.ts:105-125]() |

Sources: [v3/@claude-flow/cli/src/commands/plugins.ts:27-44](), [v3/@claude-flow/cli/src/plugins/manager.ts:1-190]()

---

For detailed technical information, see the child pages:

- [Plugin System Architecture](#13.1) — Loading, trust, lifecycle, IPFS registry, and plugin templates.
- [Official Plugins Reference](#13.2) — Catalogue of core and specialized official plugins.
- [Claude Code Plugin](#13.3) — Special plugin support for Claude Code with agents and skills.
- [Ruflo Console Cockpit](#13.4) — The full-featured pure-functional TUI cockpit plugin.
- [Mods System](#13.5) — Function-hook mods system extending Claude Code plugin capabilities.
- [MetaHarness Integration](#13.6) — Integration with the MetaHarness testing/harness plugin.

# End of Plugin Ecosystem page.

---


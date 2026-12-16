<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 7 Context, Skills and Plugins · fetched 2026-11-13 -->

# Context, Skills and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/context.ts](packages/cli/src/commands/context.ts)
- [packages/cli/test/context-local-install-failure.test.ts](packages/cli/test/context-local-install-failure.test.ts)
- [packages/cli/test/context.test.ts](packages/cli/test/context.test.ts)
- [packages/daemon/assets/plugins/openrig-core/README.md](packages/daemon/assets/plugins/openrig-core/README.md)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-software/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/agent-operated-workflows/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/applying-a-permission-policy/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs](packages/daemon/assets/plugins/openrig-core/skills/loading-addressable-markdown/scripts/resolve-markdown.mjs)
- [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md)
- [packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md](packages/daemon/assets/plugins/openrig-core/skills/software-for-agents/SKILL.md)
- [packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md](packages/daemon/specs/agents/shared/skills/core/openrig-skills/SKILL.md)
- [packages/daemon/src/domain/context-packs/bundle-assembler.ts](packages/daemon/src/domain/context-packs/bundle-assembler.ts)
- [packages/daemon/src/domain/context-packs/context-pack-library-service.ts](packages/daemon/src/domain/context-packs/context-pack-library-service.ts)
- [packages/daemon/src/domain/context-packs/context-pack-types.ts](packages/daemon/src/domain/context-packs/context-pack-types.ts)
- [packages/daemon/src/domain/context-packs/manifest-parser.ts](packages/daemon/src/domain/context-packs/manifest-parser.ts)
- [packages/daemon/src/domain/context-packs/token-estimate.ts](packages/daemon/src/domain/context-packs/token-estimate.ts)
- [packages/daemon/src/routes/config.ts](packages/daemon/src/routes/config.ts)
- [packages/daemon/test/context-pack-bundle-assembler.test.ts](packages/daemon/test/context-pack-bundle-assembler.test.ts)
- [packages/daemon/test/context-pack-compose.test.ts](packages/daemon/test/context-pack-compose.test.ts)
- [packages/daemon/test/context-pack-library-service.test.ts](packages/daemon/test/context-pack-library-service.test.ts)
- [packages/daemon/test/context-pack-manifest-parser.test.ts](packages/daemon/test/context-pack-manifest-parser.test.ts)
- [packages/daemon/test/context-pack-routes.test.ts](packages/daemon/test/context-pack-routes.test.ts)
- [packages/daemon/test/context-pack-store-recursion.test.ts](packages/daemon/test/context-pack-store-recursion.test.ts)
- [packages/daemon/test/openrig-core-plugin.test.ts](packages/daemon/test/openrig-core-plugin.test.ts)
- [packages/daemon/test/router-stub.test.ts](packages/daemon/test/router-stub.test.ts)
- [packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md](packages/test-system/evals/fixtures/skills/core/agent-startup-and-context-ingestion/content.md)
- [scripts/generate-context-packs.mjs](scripts/generate-context-packs.mjs)
- [scripts/generate-context-packs.test.mjs](scripts/generate-context-packs.test.mjs)
- [scripts/product-public-skills.generated.json](scripts/product-public-skills.generated.json)
- [scripts/skill-edge-layout.generated.json](scripts/skill-edge-layout.generated.json)
- [skills/_canonical/core/openrig-skills/SKILL.md](skills/_canonical/core/openrig-skills/SKILL.md)

</details>



This page covers agent-facing knowledge systems within OpenRig, including composable context packs, the skills catalog, core plugins, and context continuity mechanics. As a parent page, it provides a high-level architectural summary of these subsystems and links to dedicated child pages for deep technical details.

---

## Architecture Overview: Knowledge and Extension Planes

The following diagram bridges the natural language concepts of agent knowledge injection, skill mirrors, plugin hooks, and context continuity to their concrete code entities and routes within the OpenRig daemon and CLI.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Context["Composable Context Packs"]
    NL_Skills["Skills Catalog & Mirror"]
    NL_Plugins["Core Plugins & Hooks"]
    NL_Continuity["Context Continuity & Compaction"]
  end

  subgraph "Code Entity Space"
    CE_Library["ContextPackLibraryService\n(packages/daemon/src/domain/context-packs/context-pack-library-service.ts)"]
    CE_Routes["contextPacksRoutes\n(packages/daemon/src/routes/context-packs.ts)"]
    CE_Recap["writeSeatRecap\n(packages/daemon/src/domain/context-packs/seat-recap-store.ts)"]
    CE_Resolver["makeProfileReadFile\n(packages/daemon/src/domain/context-packs/profile-source-resolver.ts)"]
    CE_CLI["contextCommand\n(packages/cli/src/commands/context.ts)"]
  end

  NL_Context --> CE_Routes
  NL_Context --> CE_Library
  NL_Continuity --> CE_Recap
  NL_Context --> CE_Resolver
  NL_Skills --> CE_CLI
```
Sources: [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:71-85](), [packages/daemon/src/domain/context-packs/seat-recap-store.ts:50-58](), [packages/daemon/src/domain/context-packs/profile-source-resolver.ts:106-111]()

---

## 7.1 Context Packs and Seat Recap

Context packs provide composable markdown and structured YAML assets for agent initialization, handovers, and recovery. They are managed through manifest files (`manifest.yaml`), library scanning services (`ContextPackLibraryService`), and addressable markdown links. Alongside packs, seat recaps capture decisions with rationale written by outgoing occupants at boundary transitions, stored beside the workspace state.

For full technical specifications, manifest schemas, library routes, and generation scripts, see [Context Packs and Seat Recap](#7.1).

Sources: [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:1-40](), [packages/daemon/src/domain/context-packs/manifest-parser.ts:35-52]()

---

## 7.2 Skills Library and Canonical Mirror

The skills subsystem organizes agent procedures and edge digests under `skills/_canonical`. Mirror scripts maintain synchronization across agent loadouts (`openrig-core/skills`), while discovery and audit mechanisms track drift, validate integrity (`SKILL.md` frontmatter rules), and support upgrade workflows across multiple target harnesses.

For details on mirror scripts, skill discovery, drift auditing, and edge digests, see [Skills Library and Canonical Mirror](#7.2).

Sources: [packages/cli/src/commands/context.ts:35-43](), [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md:1-25]()

---

## 7.3 openrig-core Plugin and Hooks

The `openrig-core` plugin bundles foundational extension assets, hook configurations for Claude Code and Codex harnesses (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`), refocus channels, and compaction restore bridges. A plugin discovery service exposes installed assets to the daemon and UI layers.

For details on bundled assets, hook configurations, refocus channels, and plugin discovery, see [openrig-core Plugin and Hooks](#7.3).

Sources: [packages/daemon/test/openrig-core-plugin.test.ts:22-68]()

---

## 7.4 Continuity and Context Compaction

Continuity management ensures agents maintain coherent state across session boundaries and compaction events. This includes continuity policy materializers, continuity stack packets, Claude compaction enforcers, context usage watchdogs, and projection planners that orchestrate token budgets and fallback behaviors.

For details on continuity policies, stack packets, and compaction enforcers, see [Continuity and Context Compaction](#7.4).

Sources: [packages/daemon/assets/plugins/openrig-core/skills/openrig-skills/SKILL.md:55-63]()

---

## Data Flow: Context Composition and Profile Resolution

The sequence below illustrates how context requests flow from CLI/API consumers through the daemon router into the library service, address resolver, and composition engine.

```mermaid
graph TD
  Client["CLI / API Client\n(packages/cli/src/commands/context.ts)"] -->|GET /library/by-ref/profile| Route["contextPacksRoutes\n(packages/daemon/src/routes/context-packs.ts)"]
  Route --> Library["ContextPackLibraryService\n(packages/daemon/src/domain/context-packs/context-pack-library-service.ts)"]
  Library --> Resolver["makeProfileReadFile\n(packages/daemon/src/domain/context-packs/profile-source-resolver.ts)"]
  Resolver --> Store["SeatRecapStore / File System\n(packages/daemon/src/domain/context-packs/seat-recap-store.ts)"]
  Store --> Output["Composed Profile & Provenance\n(SourceReadRecord)"]
```
Sources: [packages/cli/src/commands/context.ts:1-12](), [packages/daemon/src/domain/context-packs/context-pack-library-service.ts:71-115]()

---


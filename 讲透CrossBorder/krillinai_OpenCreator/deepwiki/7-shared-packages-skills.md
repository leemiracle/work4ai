<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 7 Shared Packages & Skills · fetched 2026-11-17 -->

# Shared Packages & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [skills/krillinai-cli/SKILL.md](skills/krillinai-cli/SKILL.md)
- [skills/krillinai-cli/references/cli-contract.md](skills/krillinai-cli/references/cli-contract.md)
- [skills/krillinai-cover/SKILL.md](skills/krillinai-cover/SKILL.md)
- [skills/krillinai-pipeline/SKILL.md](skills/krillinai-pipeline/SKILL.md)
- [skills/krillinai-render-horizontal/SKILL.md](skills/krillinai-render-horizontal/SKILL.md)
- [skills/krillinai-render-vertical/SKILL.md](skills/krillinai-render-vertical/SKILL.md)
- [skills/krillinai-subtitle/SKILL.md](skills/krillinai-subtitle/SKILL.md)
- [skills/krillinai-tts/SKILL.md](skills/krillinai-tts/SKILL.md)

</details>



The `packages/` and `skills/` directories form the foundational layer of OpenCreator. They provide shared runtime contracts, TypeScript type definitions, configuration schemas, AI agent capabilities, and writing templates. These shared assets ensure type safety and consistent protocol adherence across the Fastify backend (`apps/daemon`), the React web frontend (`apps/web`), and the embedded Go media runtime (`runtime/krillinai`).

For detailed explorations of these systems, refer to the child pages:
- For runtime contracts and settings, see [@opencreator/protocol & config](#7.1).
- For agent capabilities, SKILL.md definitions, and writing templates, see [Skills, Skill Market & Writing Templates](#7.2).

---

## 7.1. Shared Runtime Contracts & Configuration

The `@opencreator/protocol` package defines the core domain models, API request/response shapes, creator job states, event types, and provider catalogs utilized across all applications in the monorepo [packages/protocol/src/index.ts:1-15](). Alongside protocol definitions, `@opencreator/config` manages runtime configuration loading, defaults, and validation schemas.

```mermaid
graph TD
    sub-topic-protocol["@opencreator/protocol"] -->|Exports Types| creator["creator.js"]
    sub-topic-protocol -->|Exports Config| catalog["creator-provider-catalog.js"]
    sub-topic-protocol -->|Exports Events| events["events.js"]
    config-pkg["@opencreator/config"] -->|Loads config.toml| daemon["apps/daemon"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Protocol and configuration package dependency layout.*

Sources: `packages/protocol/src/index.ts:1-16`

For a comprehensive breakdown of protocol types, creator configurations, and provider catalogs, see [@opencreator/protocol & config](#7.1).

---

## 7.2. Skills, Skill Market & Writing Templates

The OpenCreator agent ecosystem is driven by modular Markdown skill definitions stored in `skills/` and `.codex/skills`. These skills guide AI agents through complex multi-step media workflows, such as subtitle generation, TTS dubbing, cover creation, and video rendering using the embedded CLI contract [skills/krillinai-cli/SKILL.md:1-40](). Additionally, `packages/skill-market` and `packages/writing-templates` supply extensible writing templates and community skill integrations.

```mermaid
graph TD
    sub-skills["skills/"] -->|Routing Skill| cli-skill["krillinai-cli/SKILL.md"]
    sub-skills -->|Stage Skill| sub-skill["krillinai-subtitle/SKILL.md"]
    sub-skills -->|Stage Skill| tts-skill["krillinai-tts/SKILL.md"]
    cli-skill -->|Defines Contract| contract["cli-contract.md"]
    market["packages/skill-market"] -->|Plugin Ecosystem| daemon-host["apps/daemon"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Skill ecosystem routing and CLI contract flow.*

Sources: `skills/krillinai-cli/SKILL.md:1-40`, `skills/krillinai-cli/references/cli-contract.md:1-43`

For detailed documentation on individual SKILL.md files, command execution rules, parameter flags, and writing templates, see [Skills, Skill Market & Writing Templates](#7.2).

---


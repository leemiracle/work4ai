<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 8 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optional-skills/software-development/grill-me/SKILL.md](optional-skills/software-development/grill-me/SKILL.md)
- [optional-skills/software-development/subagent-driven-development/SKILL.md](optional-skills/software-development/subagent-driven-development/SKILL.md)
- [skills/autonomous-ai-agents/hermes-agent/SKILL.md](skills/autonomous-ai-agents/hermes-agent/SKILL.md)
- [skills/autonomous-ai-agents/hermes-agent/references/background-systems.md](skills/autonomous-ai-agents/hermes-agent/references/background-systems.md)
- [skills/autonomous-ai-agents/hermes-agent/references/cli-reference.md](skills/autonomous-ai-agents/hermes-agent/references/cli-reference.md)
- [skills/autonomous-ai-agents/hermes-agent/references/configuration.md](skills/autonomous-ai-agents/hermes-agent/references/configuration.md)
- [skills/autonomous-ai-agents/hermes-agent/references/contributor-guide.md](skills/autonomous-ai-agents/hermes-agent/references/contributor-guide.md)
- [skills/autonomous-ai-agents/hermes-agent/references/projects-and-folders.md](skills/autonomous-ai-agents/hermes-agent/references/projects-and-folders.md)
- [skills/autonomous-ai-agents/hermes-agent/references/providers-and-models.md](skills/autonomous-ai-agents/hermes-agent/references/providers-and-models.md)
- [skills/autonomous-ai-agents/hermes-agent/references/security-privacy.md](skills/autonomous-ai-agents/hermes-agent/references/security-privacy.md)
- [skills/autonomous-ai-agents/hermes-agent/references/slash-commands.md](skills/autonomous-ai-agents/hermes-agent/references/slash-commands.md)
- [skills/autonomous-ai-agents/hermes-agent/references/troubleshooting.md](skills/autonomous-ai-agents/hermes-agent/references/troubleshooting.md)
- [skills/autonomous-ai-agents/hermes-agent/references/windows-quirks.md](skills/autonomous-ai-agents/hermes-agent/references/windows-quirks.md)
- [skills/creative/songwriting-and-ai-music/SKILL.md](skills/creative/songwriting-and-ai-music/SKILL.md)
- [skills/software-development/simplify-code/SKILL.md](skills/software-development/simplify-code/SKILL.md)
- [tests/website/__init__.py](tests/website/__init__.py)
- [tests/website/test_generate_skill_docs.py](tests/website/test_generate_skill_docs.py)
- [website/docs/reference/optional-skills-catalog.md](website/docs/reference/optional-skills-catalog.md)
- [website/docs/reference/skills-catalog.md](website/docs/reference/skills-catalog.md)
- [website/docs/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent.md](website/docs/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent.md)
- [website/docs/user-guide/skills/bundled/creative/creative-songwriting-and-ai-music.md](website/docs/user-guide/skills/bundled/creative/creative-songwriting-and-ai-music.md)
- [website/docs/user-guide/skills/bundled/software-development/software-development-simplify-code.md](website/docs/user-guide/skills/bundled/software-development/software-development-simplify-code.md)
- [website/docs/user-guide/skills/optional/creative/creative-heartmula.md](website/docs/user-guide/skills/optional/creative/creative-heartmula.md)
- [website/docs/user-guide/skills/optional/software-development/software-development-grill-me.md](website/docs/user-guide/skills/optional/software-development/software-development-grill-me.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/optional-skills-catalog.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/optional-skills-catalog.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/skills-catalog.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/skills-catalog.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/bundled/creative/creative-songwriting-and-ai-music.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/bundled/creative/creative-songwriting-and-ai-music.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/optional/creative/creative-heartmula.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/optional/creative/creative-heartmula.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/optional/productivity/productivity-shop.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/skills/optional/productivity/productivity-shop.md)
- [website/scripts/generate-skill-docs.py](website/scripts/generate-skill-docs.py)
- [website/sidebars.ts](website/sidebars.ts)

</details>



This page introduces the Hermes skills system, which supplies on-demand procedural knowledge, reference documents, and tool extensions via agent-created and hub-downloaded packages [website/sidebars.ts:88]().

As a parent page, this section provides a high-level architectural overview. For comprehensive instructions on skill authoring, editing, security linting, background review, usage tracking, audit ledgering, and syncing, see [Skills Management and Security](#8.1). For details on browsing external registries, taps, provenance tracking, and installation pipelines, see [Skills Hub](#8.2).

---

## Overview and Storage Architecture

A **skill** is a self-contained directory housing a `SKILL.md` file (containing YAML frontmatter and instructional markdown body) alongside optional `references/`, `templates/`, `assets/` or `scripts/` subdirectories. Skills reside locally in the user profile under `~/.hermes/skills/` [skills/autonomous-ai-agents/hermes-agent/SKILL.md:70](). This directory is seeded initially by copying the repository’s bundled skills found in the top-level `skills/` catalog [website/docs/reference/skills-catalog.md:9-9]().

Multi-profile or long-running Hermes Agent instances dynamically resolve the current skills directory per active profile, ensuring proper isolation and scope. External skills directories can be added for delegation or extendability.

### Skills Directory Layout Example
```
~/.hermes/skills/
├── mlops/
│   ├── axolotl/
│   │   └── SKILL.md
│   └── ...
├── web/
│   ├── web-search/
│   │   └── SKILL.md
│   └── ...
├── SKILL.md
├── .usage.json
├── .curator_ledger.jsonl
└── references/
```

Sources: [website/docs/reference/skills-catalog.md:9-9](), [skills/autonomous-ai-agents/hermes-agent/SKILL.md:70]()

---

## Progressive Disclosure and System Prompt Integration

To prevent excessive token usage in system prompts, Hermes uses **progressive disclosure** of skill information. At agent startup, only minimal metadata—skill names and truncated descriptions—are injected into the system prompt.

When the agent requires detailed instructions or auxiliary skill files, it invokes tools such as `skills_list` to enumerate metadata or `skill_view` to retrieve full skill content and linked assets. This lookup supports progressive indexing rather than flooding the prompt with full skill texts.

The system manages skill name slugification for commands (e.g., `"Foo Bar"` → `/foo-bar`), and extraction of user instructions from embedded skill scaffolding in prompts.

### Diagram: Bridging Natural Language Skill Concepts to Code Entities
```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    PromptInjected["Skill Index in System Prompt"]
    FullContent["Full Skill Instructions & File Assets"]
    SkillInvocation["User Command /skill-name and Instructions"]
  end

  subgraph CodeSpace["Code Entity Space"]
    SkillPreprocessing["agent/skill_preprocessing.py"]
    SkillUtils["agent/skill_utils.py"]
    SkillsToolPlugin["tools/skills_tool_plugin.py"]
    Filesystem["$HERMES_HOME/skills/ directory"]
  end

  Filesystem -->|"contains SKILL.md + support dirs"| SkillUtils
  SkillUtils -->|"extract metadata for index"| SkillPreprocessing
  SkillPreprocessing -->|"builds minimal skill index for prompt"| PromptInjected
  PromptInjected -->|"agent picks tool"| SkillsToolPlugin
  SkillInvocation -->|"slash command processed by"| SkillPreprocessing
  SkillPreprocessing -->|"calls & loads skill content"| SkillsToolPlugin
  SkillsToolPlugin -->|"loads full skill content from"| Filesystem
  Filesystem -->|"provides full skill body and assets"| FullContent
```

Sources: [website/docs/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent.md:46-47](), [skills/autonomous-ai-agents/hermes-agent/SKILL.md:70]()

---

## Skills Management and Security (Child Page 8.1)

Skill creation, editing, patching, and file management are exposed to the agent through the `skill_manage` tool. This tool includes validation checks for skill names, categories, and frontmatter fields, enforcing constraints such as disallowing absolute paths and path traversal components in skill lookups.

Static threat pattern scanning is performed on skill content and attached files to prevent injection attacks, persistent backdoors, or exfiltration tactics. Furthermore, a ledger records every mutation (create, edit, patch, delete) into an append-only JSONL ledger with content-addressed blobs, supporting single-edit rollbacks.

Detailed documentation covering skill creation workflows, security linting, manifest management, syncing, and background review by the `curator` are available in the dedicated [Skills Management and Security](#8.1) child page.

Sources: [skills/software-development/simplify-code/SKILL.md:1-12]()

---

## Skills Hub (Child Page 8.2)

The Skills Hub subsystem enables browsing, installation, and management of external skill packages sourced from community and official registries. Installation requests flow through commands and are routed by source adapters that fetch skill bundles into quarantined directories for safety scanning.

After security acceptance, skill bundles are written to the active `~/.hermes/skills/` directory or optionally to `optional-skills/`, a supplementary catalog shipped in the repository but not active by default. The `optional-skills/` catalog provides a playground for experimental or non-default skills that users can optionally install [website/docs/reference/optional-skills-catalog.md:9-9]().

The Skills Hub also handles tap management for third-party skill catalogs, provenance tracking for installed skills, and the automatic regeneration of skill catalog documentation.

### Diagram: Skills Hub Installation Flow and Security Integration
```mermaid
flowchart LR
  subgraph NaturalLanguage["Natural Language Space"]
    CLICommand["User Skill Install Request"]
    Quarantine["Temporary Quarantine Dir"]
  end

  subgraph CodeSpace["Code Entity Space"]
    HubCLI["hermes_cli/main.py (skills subcommand)"]
    SourceRouter["tools/skills_hub.py"]
    SkillsGuard["tools/skills_guard.py"]
    SkillsHubInstall["tools/skills_hub_install.py"]
    Filesystem["$HERMES_HOME/skills/ or optional-skills/"]
  end

  CLICommand --> HubCLI
  HubCLI -->|"dispatches install request"| SourceRouter
  SourceRouter -->|"downloads skill bundle"| Quarantine
  Quarantine -->|"scanned for threats by"| SkillsGuard
  SkillsGuard -->|"passes safe skill bundles to"| SkillsHubInstall
  SkillsHubInstall -->|"installs skills to"| Filesystem
```

Sources: [website/docs/reference/optional-skills-catalog.md:9-9](), [skills/autonomous-ai-agents/hermes-agent/SKILL.md:70]()

For comprehensive details on browsing catalogs, managing taps, tracking provenance, and the docs generation pipeline, see [Skills Hub](#8.2).

---

## Bundled and Optional Skills Catalogs

Hermes Agent ships with two primary skill catalogs:

1. **Bundled Skills (`skills/`)**: These skills are copied into `~/.hermes/skills/` upon initial installation and are synced during updates. They represent the core set of capabilities provided out-of-the-box [website/docs/reference/skills-catalog.md:9-9](). Users can opt out of bundled skills or reset them to their original state.
2. **Optional Skills (`optional-skills/`)**: These skills are shipped with the agent but are *not* active by default. They must be explicitly installed by the user via `hermes skills install official/<category>/<skill>` [website/docs/reference/optional-skills-catalog.md:9-13](). This catalog often contains experimental, specialized, or less commonly used skills.

Both catalogs are managed by the `website/scripts/generate-skill-docs.py` script, which regenerates the documentation for these skills [website/scripts/generate-skill-docs.py:8-9]().

Sources: [website/docs/reference/skills-catalog.md:9-9](), [website/docs/reference/optional-skills-catalog.md:9-13](), [website/scripts/generate-skill-docs.py:8-9]()

---

This completes the high-level overview of the Hermes Skills System. For detailed documentation, please proceed to the child pages:

- [Skills Management and Security](#8.1)
- [Skills Hub](#8.2)

---


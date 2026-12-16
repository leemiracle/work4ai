<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 5 Plugin Development Guide · fetched 2026-11-19 -->

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)

</details>



## Purpose and Scope

This guide provides a high-level overview for developers creating new Cursor plugins, covering the complete journey from initial concept to marketplace publication. As a parent page, this guide outlines the universal workflow and links to detailed child pages for scaffolding ([Creating Your First Plugin](#5.1)), component authoring ([Plugin Component Types](#5.2)), validation ([Quality Gates and Validation](#5.3)), and publication ([Publishing to the Marketplace](#5.4)).

For architecture recommendations, developers consult `plugin-architect` [create-plugin/agents/plugin-architect.md:1-6](), while structured creation is handled by `create-plugin-scaffold` [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]().

Sources: [create-plugin/agents/plugin-architect.md:1-6](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]()

---

## Development Lifecycle Overview

The plugin development workflow bridges natural language authoring goals with code-level entities and validation scripts.

**Plugin Lifecycle Bridge**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Concept[""Plugin Concept and Goals""]
        Review[""Pre-Submission Review""]
    end

    subgraph "Code Entity Space"
        plugin_architect[""plugin-architect.md""]
        create_plugin_scaffold[""create-plugin-scaffold/SKILL.md""]
        plugin_quality_gates[""plugin-quality-gates.mdc""]
        review_plugin_submission[""review-plugin-submission/SKILL.md""]
    end

    Concept --> plugin_architect
    plugin_architect --> create_plugin_scaffold
    create_plugin_scaffold --> plugin_quality_gates
    plugin_quality_gates --> Review
    Review --> review_plugin_submission
```
Sources: [create-plugin/agents/plugin-architect.md:1-28](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## Child Page Index

Detailed technical specifications and instructions are maintained across the following child pages:

- **[Creating Your First Plugin](#5.1)**: Walkthrough of using `create-plugin-scaffold` to generate a new plugin, manifest setup, and component creation.
- **[Plugin Component Types](#5.2)**: Detailed reference for skills (`SKILL.md` format), rules (`.mdc` format), agents, commands, hooks, and MCP servers.
- **[Quality Gates and Validation](#5.3)**: Explanation of the three-tier validation system (`plugin-quality-gates.mdc`, `review-plugin-submission`, and CI/CD schema validation).
- **[Publishing to the Marketplace](#5.4)**: Guide to preparing a plugin for submission, `marketplace.json` integration, pre-submission checklist, and PR workflow.

Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## The Create-Plugin Meta-System

The repository includes a dedicated meta-plugin under `create-plugin/` that acts as both an operational plugin and developer tooling. This meta-system provides agents and skills to assist in plugin development, from initial scaffolding to final review. For instance, the `plugin-architect` agent [create-plugin/agents/plugin-architect.md:1-28]() helps in designing the optimal component mix and structure for a new plugin, while `create-plugin-scaffold` [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70]() automates the creation of the basic plugin structure.

**Validation and Meta-System Bridge**
```mermaid
flowchart LR
    subgraph "Validation Tiers [Code Entity Space]"
        plugin_quality_gates[""plugin-quality-gates.mdc""]
        review_plugin_submission[""review-plugin-submission/SKILL.md""]
        validate_plugins[""validate-plugins.mjs""]
    end

    subgraph "Action Space [Natural Language Space]"
        Dev[""Active Authoring""]
        PR[""Pull Request Submission""]
    end

    Dev --> plugin_quality_gates
    plugin_quality_gates --> review_plugin_submission
    review_plugin_submission --> validate_plugins
    validate_plugins --> PR
```
Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49](), [create-plugin/agents/plugin-architect.md:1-28]()

---


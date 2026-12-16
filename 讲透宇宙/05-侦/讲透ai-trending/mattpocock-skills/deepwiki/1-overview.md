<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 1 Overview · fetched 2026-12-01 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [GLOSSARY.md](GLOSSARY.md)
- [README.md](README.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)
- [skills/productivity/README.md](skills/productivity/README.md)

</details>



## Purpose and Scope

The `mattpocock/skills` repository is a collection of Markdown-based, modular capabilities for coding agents, including Claude Code, Codex, and GitHub Copilot. Its stated aim is to provide small, adaptable skills that work with different models, rather than a monolithic framework that owns the whole development process. [README.md:11-19]()

This page introduces the repository’s skill buckets and composable approach. For installation instructions, see [Getting Started and Installation](#1.1). For maintainer conventions and release details, see [Repository Conventions and Release Pipeline](#1.2).

Sources: [README.md:11-19]()

## Skill Taxonomy and Buckets

Skills are grouped into repository buckets. The `engineering/` bucket covers code work, while `productivity/` contains general workflow tools. `in-progress/` holds public beta skills that are excluded from the plugin and top-level README until they graduate; the repository also has `misc/` and `deprecated/` buckets. [skills/engineering/README.md:1-3](), [skills/productivity/README.md:1-3](), [skills/in-progress/README.md:1-5]()

| Bucket | High-level role |
|---|---|
| `engineering/` | Skills for code work. [skills/engineering/README.md:1-3]() |
| `productivity/` | General workflow tools that are not code-specific. [skills/productivity/README.md:1-3]() |
| `in-progress/` | Public beta skills, excluded from the plugin and top-level README until they graduate. [skills/in-progress/README.md:1-5]() |
| `misc/` | A repository bucket for miscellaneous skills. |
| `deprecated/` | A repository bucket for deprecated skills. |

Sources: [skills/engineering/README.md:1-3](), [skills/productivity/README.md:1-3](), [skills/in-progress/README.md:1-5]()

## Composable Skills over Monolithic Workflows

The repository favors small skills that can be adapted and combined over a single framework that prescribes an entire process. Its engineering skills include steps for clarifying intent, producing specifications and tickets, implementing work, and testing it; `ask-matt` describes how these skills fit into larger flows. [README.md:17-19](), [skills/engineering/README.md:9-18](), [skills/engineering/ask-matt/SKILL.md:13-34]()

### Skill Execution Pipeline

This example connects a natural-language goal to named skill files and an implementation practice. The sequence is illustrative; the repository describes flows as paths through skills, rather than requiring every task to follow one fixed pipeline. [skills/engineering/ask-matt/SKILL.md:13-34]()

```mermaid
---
title: "NaturalLanguageToSkillFiles"
---
graph LR
    UserIntent["User intent"] --> AskMatt["ask-matt"]
    AskMatt --> Grill["grill-with-docs"]
    Grill --> ToSpec["to-spec"]
    ToSpec --> ToTickets["to-tickets"]
    ToTickets --> Implement["implement"]
    Implement --> TDD["tdd"]
    TDD --> CodeChange["Code change"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:13-34](), [skills/engineering/README.md:9-18]()

### Language to Entity Mapping

The repository’s shared vocabulary can connect domain language to concrete documents and skills. For example, the README describes using `GLOSSARY.md` to capture a project’s terms, and the engineering index identifies `domain-modeling` as a skill that builds and sharpens that domain model. [README.md:136-156](), [skills/engineering/README.md:30]()

```mermaid
---
title: "DomainLanguageToRepositoryEntities"
---
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DomainTerms["Project domain terms"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Glossary["GLOSSARY.md"]
        DomainModeling["skills/engineering/domain-modeling/SKILL.md"]
        GrillWithDocs["skills/engineering/grill-with-docs/SKILL.md"]
        ADRs["ADRs"]
    end
    DomainTerms --> Glossary
    Glossary --> DomainModeling
    DomainModeling --> GrillWithDocs
    GrillWithDocs --> ADRs
```

Sources: [README.md:136-156](), [skills/engineering/README.md:10,30]()

### Child Pages

The child pages explain how to consume the skills and how the repository is maintained:

- **[Getting Started and Installation](#1.1)** — Claude Code plugin installation, `npx skills@latest add mattpocock/skills`, per-skill beta installation, and local symlink workflows.
- **[Repository Conventions and Release Pipeline](#1.2)** — Maintainer rules, documentation standards, decision records, and the changesets and release pipeline.

Sources: [README.md:25-29](), [README.md:89-99](), [skills/in-progress/README.md:3-9]()

---


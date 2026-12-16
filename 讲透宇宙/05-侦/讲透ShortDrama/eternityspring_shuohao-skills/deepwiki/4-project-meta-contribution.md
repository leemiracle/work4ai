<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · page 4 Project Meta & Contribution · fetched 2026-11-12 -->

# Project Meta & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- LICENSE
- NOTICE
- scripts/install.sh

</details>



This page serves as the high-level parent overview for project metadata, release history, repository conventions, documentation structure, and licensing associated with `shuohao-skills`. For detailed change logs, release notes, agent configuration guidelines (`CLAUDE.md`), and asset specifications, please refer to the respective child pages:
- For version evolution and milestone breakdowns, see [Changelog & Release History](#4.1).
- For repository layouts, agent guidance, and asset specifications, see [Repo Conventions, Docs & Assets](#4.2).

```mermaid
graph TD
    ProjectRoot["Project Root"] --> Scripts["scripts/install.sh"]
    ProjectRoot --> Meta["Metadata & Licensing"]
    Meta --> License["LICENSE (Apache 2.0)"]
    Meta --> Notice["NOTICE"]
    Meta --> Changelog["CHANGELOG.md"]
    Scripts --> Claude["~/.claude/skills"]
    Scripts --> Codex["~/.codex/skills"]
    
    subgraph "NaturalLanguageSpace"
        Changelog --> VersionHistory["Milestone Evolution"]
    end
    
    subgraph "CodeEntitySpace"
        Scripts --> InstallLogic["Symlink & Uninstall Logic"]
    end
```
Sources: [`CHANGELOG.md:1-210`(), `LICENSE:1-126`(), `NOTICE:1-20`(), `scripts/install.sh:1-69`()]

---

## 4.1. Changelog & Release History

The project follows an iterative release model tracking feature expansions across individual pipeline skills (such as `novel-outline`, `novel-characters`, `novel-art`, `novel-script`, `novel-storyboard`) and cross-cutting infrastructure like the report assembler (`scripts/report.mjs`) [CHANGELOG.md:3-44](). Major milestones include the introduction of deterministic quality gate logging (`.gates.jsonl`) in `novel-storyboard`, unified `seedFromOutline` contracts across downstream skills, and DOM-isolated single-page report merging [CHANGELOG.md:46-210]().

For a complete breakdown of version bumps, breaking changes, quality gate additions, and self-test counter evolutions across releases, see [Changelog & Release History](#4.1).

Sources: [`CHANGELOG.md:1-210`()]

---

## 4.2. Repo Conventions, Docs & Assets

Repository organization enforces clear separation between model prompt definitions (`SKILL.md`), deterministic execution scripts (`scripts/*.mjs`), and installation utilities (`scripts/install.sh`) [scripts/install.sh:1-68](). Agent integration is standardized via local symlinking mechanisms that hook skills directly into supported coding assistants like Claude Code and Codex environments [scripts/install.sh:1-12](). 

Legal governance is established via standard open-source compliance files, ensuring all original writing (such as bundled sample stories) and source modules remain licensed under the Apache License 2.0 [LICENSE:1-126](), accompanied by official copyright attribution notices [NOTICE:1-19]().

For detailed guidelines on agent instructions (`CLAUDE.md`), dotfile configurations, design specs, and sample assets, see [Repo Conventions, Docs & Assets](#4.2).

```mermaid
graph TD
    Repo["Repository Root"] --> InstallScript["scripts/install.sh"]
    Repo --> LegalDocs["Legal & Compliance"]
    LegalDocs --> Apache["LICENSE"]
    LegalDocs --> CopyrightNotice["NOTICE"]
    InstallScript --> SymlinkRoutine["ln -sfn Destination Setup"]
    
    subgraph "CodeEntitySpace"
        InstallScript --> TargetParser["Argument Parsing Loop"]
    end
```
Sources: [`LICENSE:1-126`(), `NOTICE:1-20`(), `scripts/install.sh:1-69`()]

---


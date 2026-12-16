<!-- source: DeepWiki mcp.deepwiki.com · repo Leonxlnx/taste-skill · page 1 Overview · fetched 2026-12-01 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/taste-skill/SKILL.md](skills/taste-skill/SKILL.md)

</details>



**Taste Skill** (`design-taste-frontend`, version `tasteskill 2.5.0`) is an anti-slop frontend Agent Skill that directs coding agents (such as Claude Code and Codex) to build professional company websites at the standard of `figma.com` and `x.ai` [README.md:61](), [skills/taste-skill/SKILL.md:2-4](). Rather than generating generic UI templates or low-contrast gradients, the skill enforces a disciplined one-page system (`starter.html`, `system.css`, `system.js`), strict business-kind routing, curated real photographs, real product UI fragments, and a real-browser consistency checker [README.md:61](), [CHANGELOG.md:7-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["BuildProfessionalCompanySite"]
        KindRouting["ClassifyBusinessKind"]
        BrowserCheck["AuditInRealBrowser"]
    end

    subgraph "CodeEntitySpace"
        SkillFrontmatter["skills/taste-skill/SKILL.md"]
        StartScript["skills/taste-skill/scripts/start.mjs"]
        ConsistencyScript["skills/taste-skill/scripts/consistency.mjs"]
    end

    UserIntent --> SkillFrontmatter
    KindRouting --> StartScript
    BrowserCheck --> ConsistencyScript

    style SkillFrontmatter stroke-width:2px
    style StartScript stroke-width:2px
    style ConsistencyScript stroke-width:2px
```
Sources: [README.md:61](), [CHANGELOG.md:7-18](), [skills/taste-skill/SKILL.md:1-12]()

---

## 1.1. Getting Started & Installation

The skill can be installed using the `npx skills` CLI or added directly to agent plugin marketplaces [README.md:78-112](). It requires **Node 22+** and an installed instance of **Chrome, Edge, or Chromium**, with optional `ffmpeg` support for advanced media processing [README.md:86](). Local development uses `install.sh` to symlink the skill directly into agent directories [README.md:115-119]().

For complete installation steps, environment variables (`CHROME_PATH`), and agent marketplace commands, see [Getting Started & Installation](#1.1).

Sources: [README.md:78-122](), [CHANGELOG.md:26-27]()

---

## 1.2. Repository Structure

The repository is organized around the skill directory `skills/taste-skill/`, which contains core execution scripts in `scripts/`, foundational style and token libraries in `library/`, guiding documentation in `references/`, and an extensive asset collection under `assets/` comprising components, UI fragments, shader effects, and backgrounds [README.md:123](), [skills/taste-skill/SKILL.md:20-21]().

For a complete breakdown of directories, file maps, and asset sub-libraries, see [Repository Structure](#1.2).

Sources: [README.md:123](), [skills/taste-skill/SKILL.md:20-21]()

---

## 1.3. Plugin Manifests & Distribution

Taste Skill is packaged and distributed across multiple agent ecosystems via dedicated plugin configuration files, including `.claude-plugin/plugin.json`, marketplace registries, and `.codex-plugin/plugin.json` [README.md:89-112](). These manifests handle namespace isolation (`taste-skill:`) and version tracking.

For details on plugin publication schemas, install names, versioning, and sponsorship assets, see [Plugin Manifests & Distribution](#1.3).

Sources: [README.md:89-112](), [CHANGELOG.md:1-27]()

---

## 1.4. Release History & Version Evolution

The evolution of the repository is documented in `CHANGELOG.md` [CHANGELOG.md:1-27](). Version `2.5.0` marks a complete rebuild around the one-page system, replacing legacy inspection scripts (`inspect.mjs`, `lint.mjs`) with `consistency.mjs`, introducing strict business-kind routing, and standardizing real-browser verification [CHANGELOG.md:7-18]().

For a chronological walkthrough of version changes, deprecated pipelines, and architectural shifts, see [Release History & Version Evolution](#1.4).

Sources: [CHANGELOG.md:1-27]()

---

## Additional Major Sections

This repository is documented across several major topic areas:
- **Core Design Doctrine** — The nine house rules, anti-slop principles, and business-kind routing.
- **The One Page System** — Shared HTML/CSS/JS foundation (`starter.html`, `system.css`, `system.js`), hero layouts, and rhythm checks.
- **Asset Libraries** — ~1600 files under `assets/` covering `fx-*` components, UI fragments, shader effects, scroll scenes, and photos.
- **Scripts & CLI Pipeline** — Token dealers, media sourcing tools, and `consistency.mjs`.
- **Repository Tooling & CI** — Frontmatter validations, syntax checks, and test suites.
- **Examples, Branding & Credits** — Built examples, galleries, and sponsor assets.
- **Glossary** — Terminology and codebase jargon definitions.

Sources: [README.md:61-127](), [CHANGELOG.md:7-27]()

---


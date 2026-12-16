<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 6 Distribution and Multi-Tool Support · fetched 2026-11-19 -->

# Distribution and Multi-Tool Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/custom-gpts.md](docs/custom-gpts.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/integrations.md](docs/integrations.md)
- [docs/llms-full.txt](docs/llms-full.txt)
- [docs/llms.txt](docs/llms.txt)
- [docs/overrides/404.html](docs/overrides/404.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/overrides/partials/announce.html](docs/overrides/partials/announce.html)
- [docs/overrides/partials/copyright.html](docs/overrides/partials/copyright.html)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/skills/engineering-team/senior-computer-vision.md](docs/skills/engineering-team/senior-computer-vision.md)
- [docs/skills/engineering-team/senior-data-engineer.md](docs/skills/engineering-team/senior-data-engineer.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [docs/skills/index.md](docs/skills/index.md)
- [docs/skills/project-management/scrum-master.md](docs/skills/project-management/scrum-master.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [engineering-team/skills/senior-computer-vision/SKILL.md](engineering-team/skills/senior-computer-vision/SKILL.md)
- [engineering-team/skills/senior-data-engineer/SKILL.md](engineering-team/skills/senior-data-engineer/SKILL.md)
- [mkdocs.yml](mkdocs.yml)
- [project-management/skills/scrum-master/SKILL.md](project-management/skills/scrum-master/SKILL.md)

</details>



This page provides a high-level overview of how the Claude Skills library reaches 13 distinct AI coding platforms [README.md:1-10](). The repository bridges modular authoring formats (`SKILL.md` playbooks, Python stdlib tools, and reference docs) to native registries, offline mirror trees, automated conversion scripts, a full documentation portal, and an audit-driven growth roadmap [CLAUDE.md:1-10](). 

This is a parent page. For deep technical details, implementation specifics, and configuration files, please refer to the following child pages:
- [Marketplace and Plugin Registry](#6.1) — Plugin manifest structures, schema requirements, and domain bundles.
- [Multi-Tool Sync and Conversion](#6.2) — Mirror trees, sync scripts, and conversion toolchains for Cursor, Aider, Windsurf, and other agents.
- [Documentation Site](#6.3) — MkDocs Material configuration, `docs/` tree structure, and site generation pipelines.
- [Growth Strategy and Roadmap](#6.4) — Catalog scaling trajectory, automated audit pipelines, and token optimization goals.

---

## 6.1. Marketplace and Plugin Registry

The repository operates as a multi-platform registry where skills are organized into domain bundles and standalone packages [.claude-plugin/marketplace.json:1-144](). The marketplace manifest (`.claude-plugin/marketplace.json`) defines metadata, authorship, categories, and relative paths for all 99 plugins [.claude-plugin/marketplace.json:1-144](). Similarly, Codex and other platforms consume per-plugin `.json` manifests [.codex-plugin/plugin.json]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_REG[""Marketplace Registry & Bundles""]
        NL_MANIFEST[""Per-Plugin Manifests""]
    end

    subgraph "Code Entity Space"
        CE_MARKETPLACE["".claude-plugin/marketplace.json""]
        CE_CODEX["".codex-plugin/plugin.json""]
        CE_PLUGINS[""plugins[] array metadata""]
    end

    NL_REG --> CE_MARKETPLACE
    CE_MARKETPLACE --> CE_PLUGINS
    NL_MANIFEST --> CE_CODEX

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For detailed marketplace configuration, schema validation rules, and bundle layouts, see [Marketplace and Plugin Registry](#6.1).

Sources: [.claude-plugin/marketplace.json:1-144](), [README.md:12-33]()

---

## 6.2. Multi-Tool Sync and Conversion

To support 13 distinct AI coding tools, the repository maintains pre-generated mirror trees (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) alongside deterministic sync and conversion scripts [README.md:1-10](). Utilities such as `scripts/convert.sh` and `scripts/install.sh` translate canonical `SKILL.md` structures into platform-native formats (such as Cursor `.mdc` files or Aider `CONVENTIONS.md` rules) [README.md:111-123]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_MIRROR[""Platform Mirror Trees""]
        NL_CONVERT[""Conversion & Install Scripts""]
    end

    subgraph "Code Entity Space"
        CE_CODEX_DIR["".codex/skills-index.json""]
        CE_GEMINI_DIR["".gemini/skills-index.json""]
        CE_SCRIPTS[""scripts/convert.sh & scripts/install.sh""]
    end

    NL_MIRROR --> CE_CODEX_DIR
    NL_MIRROR --> CE_GEMINI_DIR
    NL_CONVERT --> CE_SCRIPTS

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For full setup instructions, mirror tree layouts, and per-tool installation targets, see [Multi-Tool Sync and Conversion](#6.2).

Sources: [README.md:1-10](), [docs/getting-started.md:105-180]()

---

## 6.3. Documentation Site

The repository publishes a documentation site built with MkDocs Material and styled using the custom "Clay" design system [mkdocs.yml:1-87](). The `docs/` tree hosts guides, domain overviews, and reference pages generated via `scripts/generate-docs.py` [mkdocs.yml:1-129](). It also emits LLM-friendly endpoints like `llms.txt` and `llms-full.txt` for agent ingestion [mkdocs.yml]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_DOCS[""Documentation Source Tree""]
        NL_CONFIG[""Site Theme & Generation""]
    end

    subgraph "Code Entity Space"
        CE_MKDOCS[""mkdocs.yml""]
        CE_CSS[""docs/stylesheets/extra.css""]
        CE_GEN[""scripts/generate-docs.py""]
    end

    NL_DOCS --> CE_MKDOCS
    NL_CONFIG --> CE_CSS
    NL_CONFIG --> CE_GEN

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For details on the documentation architecture, theme overrides, and generator scripts, see [Documentation Site](#6.3).

Sources: [mkdocs.yml:1-129](), [docs/stylesheets/extra.css:1-17]()

---

## 6.4. Growth Strategy and Roadmap

The catalog expands through an audit-driven pipeline that tracks headline counters (skills, Python tools, reference guides, agents, and slash commands) [CLAUDE.md:1-10](). The roadmap prioritizes rigorous quality gates, orchestration-layer scaling, and strict token optimization protocols to maintain efficiency across all integrated platforms [CLAUDE.md]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_ROADMAP[""Growth Trajectory & Audit Pipelines""]
        NL_METRICS[""Token Optimization & Counters""]
    end

    subgraph "Code Entity Space"
        CE_DERIVE[""scripts/derive_counters.py""]
        CE_CHANGELOG[""CHANGELOG.md""]
    end

    NL_ROADMAP --> CE_CHANGELOG
    NL_METRICS --> CE_DERIVE

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For roadmap phases, audit criteria, and token efficiency targets, see [Growth Strategy and Roadmap](#6.4).

Sources: [CLAUDE.md:1-10](), [CHANGELOG.md:1-40]()

---


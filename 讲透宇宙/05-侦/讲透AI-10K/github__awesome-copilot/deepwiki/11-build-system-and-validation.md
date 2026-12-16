<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 11 Build System and Validation · fetched 2026-11-19 -->

# Build System and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The build system maintains repository integrity through automated generation, validation, and CI/CD enforcement. The architecture consists of ES module scripts in `eng/` that parse markdown and YAML files, generate documentation and JSON artifacts, and validate structural integrity. The system enforces a "generated files must be committed" policy—contributors must run `npm start` before submitting pull requests, and GitHub Actions workflows verify synchronization. [CONTRIBUTING.md:139-140](), [.github/workflows/validate-readme.yml:87-91]()

The build pipeline transforms source files (agents, instructions, skills, hooks, workflows, plugins) into multiple output formats:

| Source | Generation Script | Output Artifacts |
|--------|------------------|------------------|
| `agents/*.agent.md` | `update-readme.mjs` | `docs/README.agents.md` with install badges, MCP server links |
| `instructions/*.instructions.md` | `update-readme.mjs` | `docs/README.instructions.md` |
| `skills/*/SKILL.md` | `update-readme.mjs` | `docs/README.skills.md` with bundled assets |
| `hooks/*/README.md` | `update-readme.mjs` | `docs/README.hooks.md` with event types |
| `workflows/*.md` | `update-readme.mjs` | `docs/README.workflows.md` |
| `plugins/*/plugin.json` | `generate-marketplace.mjs` | `.github/plugin/marketplace.json` |
| All resources | `generate-website-data.mjs` | `website/public/data/*.json` for search/filtering |

Sources: [package.json:8-23](), [eng/update-readme.mjs:1-30](), [eng/generate-website-data.mjs:1-44](), [AGENTS.md:120-129]()

## Engineering Scripts Overview

The `eng/` directory contains ES module scripts (`.mjs` extension) organized into shared utilities, generation scripts, validation scripts, and creation utilities. For details, see [Engineering Scripts Overview](#11.1).

```mermaid
graph TB
    subgraph "Shared Utilities"
        YAML_PARSER["yaml-parser.mjs<br/>parseFrontmatter()<br/>parseSkillMetadata()<br/>parseHookMetadata()<br/>parseWorkflowMetadata()<br/>parseYamlFile()"]
        CONSTANTS["constants.mjs<br/>AGENTS_DIR, SKILLS_DIR, etc.<br/>TEMPLATES object<br/>Validation constraints"]
        GIT_DATES["utils/git-dates.mjs<br/>getGitFileDates()"]
    end
    
    subgraph "Generation Scripts"
        UPDATE_README["update-readme.mjs<br/>generateAgentsSection()<br/>generateSkillsSection()<br/>generateMcpServerLinks()<br/>loadMcpRegistryNames()"]
        GEN_MARKETPLACE["generate-marketplace.mjs<br/>readPluginMetadata()<br/>readExternalPlugins()<br/>validateExternalPlugin()"]
        GEN_WEBSITE["generate-website-data.mjs<br/>generateAgentsData()<br/>generateSkillsData()<br/>generateSearchIndex()"]
    end
    
    subgraph "Validation Scripts"
        VALIDATE_PLUGINS["validate-plugins.mjs<br/>validatePluginStructure()<br/>validateReferences()"]
        VALIDATE_SKILLS["validate-skills.mjs<br/>validateSkillMetadata()<br/>Check name/description lengths"]
    end
    
    subgraph "Creation Utilities"
        CREATE_PLUGIN["create-plugin.mjs<br/>Scaffold plugin directory"]
        CREATE_SKILL["create-skill.mjs<br/>Scaffold skill folder"]
    end
    
    YAML_PARSER --> UPDATE_README
    YAML_PARSER --> GEN_MARKETPLACE
    YAML_PARSER --> GEN_WEBSITE
    YAML_PARSER --> VALIDATE_PLUGINS
    YAML_PARSER --> VALIDATE_SKILLS
    
    CONSTANTS --> UPDATE_README
    CONSTANTS --> GEN_MARKETPLACE
    CONSTANTS --> GEN_WEBSITE
    CONSTANTS --> VALIDATE_PLUGINS
    CONSTANTS --> VALIDATE_SKILLS
    
    GIT_DATES --> GEN_WEBSITE
```

**Diagram: Engineering Scripts Architecture**

Sources: [eng/yaml-parser.mjs:1-29](), [eng/constants.mjs:1-21](), [eng/update-readme.mjs:1-27](), [eng/generate-website-data.mjs:1-30]()

## Documentation Generation Pipeline

The `update-readme.mjs` script generates category-specific README files in `docs/` by parsing source files, extracting metadata via `yaml-parser.mjs`, and rendering markdown tables with installation badges and MCP server links. It integrates with the GitHub MCP Registry API to resolve server names and display names. [eng/update-readme.mjs:55-109](). For details, see [Documentation Generation Pipeline](#11.2).

```mermaid
sequenceDiagram
    participant NPM as npm start
    participant README as update-readme.mjs
    participant YAML as yaml-parser.mjs
    participant MCP as api.mcp.github.com
    participant FS as File System
    
    NPM->>README: node ./eng/update-readme.mjs
    
    README->>MCP: loadMcpRegistryNames()<br/>GET /v0.1/servers/
    MCP-->>README: {servers: [{server: {name}}], metadata: {nextCursor}}
    README->>README: Cache to MCP_REGISTRY_SET
    
    README->>FS: fs.readdirSync(AGENTS_DIR)
    FS-->>README: ["*.agent.md"]
    
    loop For each agent file
        README->>YAML: parseFrontmatter(filePath)
        YAML-->>README: {name, description, tools, mcp-servers}
        README->>YAML: extractMcpServerConfigs(filePath)
        YAML-->>README: [{name, command, args, url}]
    end
    
    README->>FS: Write docs/README.agents.md
    README-->>NPM: Complete
```

**Diagram: Documentation Generation Sequence**

Sources: [eng/update-readme.mjs:55-109](), [eng/update-readme.mjs:124-220](), [eng/yaml-parser.mjs:102-120]()

## Marketplace Generation

The `generate-marketplace.mjs` script builds the plugin marketplace catalog by scanning local plugin directories for `plugin.json` manifests and merging external plugin entries from `plugins/external.json`. It enforces strict validation for external sources, particularly requiring public GitHub repositories for v1 submissions. [CONTRIBUTING.md:49-50](). For details, see [Marketplace Generation](#11.3).

Sources: [package.json:19](), [eng/generate-marketplace.mjs:1-193](), [CONTRIBUTING.md:49-50]()

## Validation Workflows and Quality Gates

The build system enforces structural and referential integrity through validation scripts and GitHub Actions workflows. `validate-plugins.mjs` and `validate-skills.mjs` ensure that manifests, frontmatter, and file patterns follow project standards before code is merged. CI workflows like `validate-readme.yml` fail if generated files are not in sync with source changes. [.github/workflows/validate-readme.yml:87-91](). For details, see [Validation Workflows and Quality Gates](#11.4).

Sources: [package.json:14-17](), [eng/constants.mjs:202-206](), [.github/workflows/validate-readme.yml:1-16]()

## Frontmatter and Metadata Extraction

The `yaml-parser.mjs` module provides unified parsing for all markdown and YAML files. It leverages `vfile` and `vfile-matter` to extract YAML frontmatter from markdown files (agents, instructions, skills) and `js-yaml` for pure configuration files. [eng/yaml-parser.mjs:23-57](). It includes specialized functions like `parseSkillMetadata` which recurses through skill folders to list bundled assets. [eng/yaml-parser.mjs:127-178](). For details, see [Frontmatter and Metadata Extraction](#11.5).

Sources: [eng/yaml-parser.mjs:1-6](), [eng/yaml-parser.mjs:23-57](), [eng/yaml-parser.mjs:127-178](), [package.json:43-47]()

## npm Scripts and Automation

The `package.json` file orchestrates the build system through a comprehensive set of scripts. These handle build orchestration, website data generation, contributor management via `all-contributors`, and resource creation. [package.json:7-24](). Automation also includes publishing materialized plugin files to distribution branches. [.github/workflows/publish.yml:44-53]()

| Script | Purpose |
|--------|---------|
| `npm start` | Main build entry point (READMEs + Marketplace) |
| `npm run website:data` | Generates JSON for the website search index |
| `npm run contributors:report` | Analyzes PRs to identify missing contributors |
| `npm run skill:create` | Scaffolds a new skill directory |

For details, see [npm Scripts and Automation](#11.6).

Sources: [package.json:7-24](), [eng/contributor-report.mjs:1-9](), [.github/workflows/contributors.yml:36-54](), [.github/workflows/publish.yml:44-53]()

---


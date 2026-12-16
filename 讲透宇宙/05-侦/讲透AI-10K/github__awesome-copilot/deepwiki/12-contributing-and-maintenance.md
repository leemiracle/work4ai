<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 12 Contributing and Maintenance · fetched 2026-11-19 -->

# Contributing and Maintenance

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



This document guides contributors through the process of adding new content to the Awesome GitHub Copilot repository and explains the automated systems that maintain repository quality. All contributions follow a standardized workflow with automated validation, build pipelines, and contributor recognition.

**Key Principles:**
- All PRs target the `staged` branch (not `main`). [AGENTS.md:198-199]()
- Content must pass automated validation before merge. [.github/workflows/validate-readme.yml:87-92]()
- Generated files (`README.md`, `marketplace.json`) must be committed. [CONTRIBUTING.md:278-281]()
- Contributors are automatically recognized via the all-contributors system. [.github/workflows/contributors.yml:1-5]()

## Contributing Guidelines

The repository follows a structured contribution workflow with specific requirements for branch targeting, file naming, and frontmatter formatting. For a detailed guide, see [Contributing Guidelines](#12.1).

### Branch and Pull Request Requirements

**Critical:** All pull requests must target the `staged` branch, not `main`. This allows for staged review before promotion to the main branch. [CONTRIBUTING.md:272-287](), [AGENTS.md:198-199](), [.github/workflows/contributors.yml:20-20]()

### Contribution Workflow

The following diagram maps the natural language contribution steps to the specific scripts and workflows that handle them in the code.

**Content Contribution to CI Pipeline**

```mermaid
graph TB
    Fork["Fork Repository"]
    Branch["Create Feature Branch (from staged)"]
    Add["Add Content File"]
    
    subgraph "Content Types"
        AddAgent["*.agent.md<br/>in agents/"]
        AddInstr["*.instructions.md<br/>in instructions/"]
        AddSkill["SKILL.md<br/>in skills/*/"]
        AddHook["README.md + hooks.json<br/>in hooks/*/"]
        AddWorkflow["*.md<br/>in workflows/"]
        AddPlugin["plugin.json<br/>in plugins/*/"]
    end
    
    Validate["npm run build<br/>(update-readme.mjs)"]
    Commit["Git Commit (including generated files)"]
    PR["Create PR to staged branch"]
    
    subgraph "GitHub Actions Workflows"
        ValidateReadme["validate-readme.yml"]
        CheckDiff["git diff --exit-code"]
    end
    
    Merge["Merge PR to staged"]
    
    Fork --> Branch
    Branch --> Add
    Add --> AddAgent
    Add --> AddInstr
    Add --> AddSkill
    Add --> AddHook
    Add --> AddWorkflow
    Add --> AddPlugin
    
    AddAgent --> Validate
    AddInstr --> Validate
    AddSkill --> Validate
    AddHook --> Validate
    AddWorkflow --> Validate
    AddPlugin --> Validate
    
    Validate --> Commit
    Commit --> PR
    PR --> ValidateReadme
    ValidateReadme --> CheckDiff
    CheckDiff -->|"Success"| Merge
```
**Sources:** [CONTRIBUTING.md:60-170](), [AGENTS.md:130-151](), [.github/workflows/validate-readme.yml:1-92]()

### File Naming and Frontmatter

All file and folder names must use lowercase with hyphens. Each content type requires specific YAML frontmatter fields extracted by `yaml-parser.mjs`. [AGENTS.md:61-129](), [eng/yaml-parser.mjs:23-57]()

| Content Type | File Pattern | Required Fields | Location |
|-------------|--------------|-----------------|----------|
| **Agent** | `*.agent.md` | `description`, `name` | `agents/` |
| **Instruction** | `*.instructions.md` | `description`, `applyTo` | `instructions/` |
| **Skill** | `SKILL.md` | `name`, `description` | `skills/*/` |
| **Hook** | `README.md` | `name`, `description` | `hooks/*/` |
| **Workflow** | `*.md` | `name`, `description`, `on`, `permissions` | `workflows/` |
| **Plugin** | `plugin.json` | `name`, `description`, `version` | `plugins/*/` |

**Sources:** [CONTRIBUTING.md:71-109](), [AGENTS.md:60-129](), [eng/yaml-parser.mjs:60-210]()

## Content Creation Workflow

The repository provides CLI tools to scaffold new resources and ensure consistency. For a full guide on using these tools, see [Content Creation Workflow](#12.2).

### Scaffolding Commands

| Command | Purpose | Code Entity / Script |
|---------|---------|--------|
| `npm run skill:create` | Create new skill folder | `scripts/create-skill.mjs` |
| `npm run plugin:create` | Create new plugin | `scripts/create-plugin.mjs` |
| `npm run build` | Update READMEs and Marketplace | `eng/update-readme.mjs` |

**Sources:** [package.json:15-17](), [AGENTS.md:50-52](), [CONTRIBUTING.md:136-139]()

## Quality Gates and Review Process

The repository employs automated validation to ensure content quality and schema compliance. For details on validation rules and pre-commit checklists, see [Quality Gates and Review Process](#12.3).

### Automated Validation Pipeline

This diagram shows how validation scripts utilize the core `yaml-parser.mjs` to enforce standards.

**Validation Logic Flow**

```mermaid
graph TB
    subgraph "Validation Entrypoints (package.json)"
        BuildCmd["npm run build"]
        SkillVal["npm run skill:validate"]
        PluginVal["npm run plugin:validate"]
    end

    subgraph "Engineering Scripts (eng/)"
        UpdateReadme["update-readme.mjs"]
        ValidateSkills["validate-skills.mjs"]
        ValidatePlugins["validate-plugins.mjs"]
        GenMarket["generate-marketplace.mjs"]
    end
    
    subgraph "Shared Parsing Logic"
        YamlParser["yaml-parser.mjs"]
        Matter["vfile-matter"]
    end
    
    BuildCmd --> UpdateReadme
    BuildCmd --> GenMarket
    SkillVal --> ValidateSkills
    PluginVal --> ValidatePlugins
    
    UpdateReadme --> YamlParser
    ValidateSkills --> YamlParser
    ValidatePlugins --> YamlParser
    YamlParser --> Matter
```
**Sources:** [eng/update-readme.mjs:22-28](), [eng/yaml-parser.mjs:1-7](), [package.json:8-16]()

## Contributor Recognition System

The repository uses the `all-contributors` specification to recognize community members. For details on how automation handles this, see [Contributor Recognition System](#12.4).

### Automated Recognition Workflow

```mermaid
graph TB
    Cron["Weekly Cron (.github/workflows/contributors.yml)"]
    Check["npm run contributors:check"]
    Report["npm run contributors:report<br/>(contributor-report.mjs)"]
    Add["npm run contributors:add<br/>(add-missing-contributors.mjs)"]
    RC[".all-contributorsrc"]
    
    Cron --> Check
    Check -->|"Missing found"| Report
    Report --> Add
    Add --> RC
```
**Sources:** [.github/workflows/contributors.yml:3-47](), [eng/contributor-report.mjs:1-10](), [eng/add-missing-contributors.mjs:1-10]()

### Contribution Types
The system automatically infers contribution types (e.g., `agents`, `skills`, `instructions`) based on the file paths modified in a PR using `TYPE_PATTERNS`. [eng/contributor-report.mjs:29-71]()

**Sources:** [eng/contributor-report.mjs:145-188](), [.github/workflows/contributors.yml:73-87]()

---


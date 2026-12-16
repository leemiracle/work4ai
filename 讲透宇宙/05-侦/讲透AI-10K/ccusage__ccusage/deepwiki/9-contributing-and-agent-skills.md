<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 9 Contributing and Agent Skills · fetched 2026-11-19 -->

# Contributing and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/ast-grep/SKILL.md](.agents/skills/ast-grep/SKILL.md)
- [.agents/skills/skill-creator/SKILL.md](.agents/skills/skill-creator/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/contribution.yml](.github/ISSUE_TEMPLATE/contribution.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/ccusage/AGENTS.md](apps/ccusage/AGENTS.md)
- [apps/ccusage/CLAUDE.md](apps/ccusage/CLAUDE.md)
- [apps/ccusage/eslint.config.js](apps/ccusage/eslint.config.js)

</details>



This page outlines the contribution lifecycle for `ccusage`, including the automated gatekeeper system for issues and pull requests, and the repository-local **Agent Skills** system that enables AI coding agents to navigate and modify the codebase safely.

## Contributor Gate and Approval

To maintain high quality and security, `ccusage` uses an automated "Contributor Gate" for all outside contributions. By default, issues and PRs from new contributors are auto-closed to provide maintainers a buffer to review reports on their own schedule [CONTRIBUTING.md:15-16](), [CONTRIBUTING.md:62-64]().

### The LGTM Workflow
Approval is managed via specific comment triggers from repository maintainers. This updates the `.github/APPROVED_CONTRIBUTORS` file which acts as the source of truth for the gatekeeper workflows [CONTRIBUTING.md:13-27](), [.github/APPROVED_CONTRIBUTORS:1-5]().

| Trigger | Capability | Effect |
| :--- | :--- | :--- |
| `lgtmi` | `issue` | Future issues from the user will stay open [CONTRIBUTING.md:23](). |
| `lgtm` | `pr` | Future issues AND pull requests from the user will stay open [CONTRIBUTING.md:24](). |

### Workflow Implementation
- **Approved List**: The file `.github/APPROVED_CONTRIBUTORS` stores handles and their respective capabilities (e.g., `pr` or `issue`) [.github/APPROVED_CONTRIBUTORS:7-34]().
- **Gate Logic**: Issues and PRs from unapproved users are automatically closed to manage maintainer bandwidth [CONTRIBUTING.md:62-69]().
- **Issue Quality**: Contributors are encouraged to use specific templates and state their case clearly before being approved [CONTRIBUTING.md:28-38](), [.github/ISSUE_TEMPLATE/bug.yml:1-45](), [.github/ISSUE_TEMPLATE/contribution.yml:1-37]().

### Contribution Approval Process

```mermaid
graph TD
    User["Contributor"] -- "Opens Issue/PR" --> Gate["Gatekeeper Workflow"]
    Gate -- "Check .github/APPROVED_CONTRIBUTORS" --> Auth{"Is Approved?"}
    Auth -- "No" --> Close["Auto-close with instructions"]
    Auth -- "Yes" --> StayOpen["Stay Open / CI Runs"]
    
    Maintainer["Maintainer"] -- "Comment 'lgtm' or 'lgtmi'" --> ApproveBot["Approve Contributor Workflow"]
    ApproveBot -- "Update file" --> ApprovedFile[".github/APPROVED_CONTRIBUTORS"]
    ApprovedFile -- "Triggers" --> Commit["chore: approve contributor"]
```
Sources: [CONTRIBUTING.md:13-27](), [.github/APPROVED_CONTRIBUTORS:1-34]()

## PR Workflow and Standards

Contributors should follow a strict commit and PR structure to ensure changes are revertible and well-documented. AI assistance is permitted, provided the contributor understands and can explain the change [CONTRIBUTING.md:5-12]().

1.  **Understand Your Change**: Contributors must be able to explain what their code does and how it interacts with the project [CONTRIBUTING.md:6-10]().
2.  **Performance Validation**: For logic changes, use the `profile` skill to compare performance [AGENTS.md:11]().
3.  **Fixing CI**: If CI fails, use the `fix-ci` skill to diagnose and push small follow-up commits [AGENTS.md:24]().
4.  **Pre-submission Checks**: Before opening a PR, contributors must run `just fmt`, `just typecheck`, and `just test` [CONTRIBUTING.md:44-51](), [AGENTS.md:51]().
5.  **Structural Search**: Use `ast-grep` for syntax-aware code searches (e.g., finding Rust patterns) rather than plain text search where appropriate [AGENTS.md:18](), [.agents/skills/ast-grep/SKILL.md:6-9]().

For details on local setup, see [Development Environment Setup](#9.1).

## Agent Skills System

The repository includes a specialized `.agents/skills/` directory. These are Markdown-based instructions with YAML frontmatter that AI coding agents use to understand repository-specific workflows [AGENTS.md:3-5](), [.agents/skills/skill-creator/SKILL.md:2-3]().

### Skill Structure
Each skill is located in `.agents/skills/<skill-name>/SKILL.md` and contains:
- **Frontmatter**: Name and a descriptive "trigger" used for discovery [.agents/skills/skill-creator/SKILL.md:27-36]().
- **Body**: Procedural instructions including commands, references, and validation steps [.agents/skills/skill-creator/SKILL.md:77-86]().
- **Line Budgets**: To ensure agents can process them, `SKILL.md` files should be under 160 lines [.agents/skills/skill-creator/SKILL.md:89-97]().
- **References**: Detailed APIs or checklists stored in a `references/` sub-directory [.agents/skills/skill-creator/SKILL.md:110-120]().

### Skill Discovery and Routing
Agents discover these skills via `AGENTS.md` files (such as `apps/ccusage/AGENTS.md`) which map specific tasks to skill files [apps/ccusage/AGENTS.md:5-10](). The root `AGENTS.md` serves as the primary routing list [AGENTS.md:5-24]().

### Skill Execution and Discovery Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Add a new agent source'"]
        Discovery["Discovery: AGENTS.md / Skill Routing"]
    end

    subgraph "Code Entity Space"
        SourceSkill[".agents/skills/agent-sources/SKILL.md"]
        RustAdapters["rust/adapters/"]
        CoreEngine["rust/crates/ccusage/"]
        DocsGuide["docs/guide/"]
    end

    UserPrompt --> Discovery
    Discovery -- "Matches task to" --> SourceSkill
    SourceSkill -- "Directs edits in" --> RustAdapters
    SourceSkill -- "Updates logic in" --> CoreEngine
    SourceSkill -- "Requires docs in" --> DocsGuide
```
Sources: [AGENTS.md:14-15](), [apps/ccusage/AGENTS.md:9](), [AGENTS.md:44-47]()

### Core Skills Overview
- **`tdd`**: Enforces strict Red-Green-Refactor cycles for logic changes [AGENTS.md:20]().
- **`skill-creator`**: Guides the creation of new skills, ensuring they follow the Nix-managed `.claude/skills` generation path via `agent-skills-nix` [.agents/skills/skill-creator/SKILL.md:8-25]().
- **`ast-grep`**: Structural code searches in Rust or TypeScript and AST-based migration verification [AGENTS.md:18](), [.agents/skills/ast-grep/SKILL.md:1-4]().
- **`rust-binary-size`**: Provides guidance on reducing executable bloat and managing dependency features [AGENTS.md:19]().
- **`agent-sources`**: Handles agent adapter log locations, token mappings, and CLI behavior [AGENTS.md:14]().

For a full directory of available skills, see [Agent Skills Reference](#9.2).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 6 Development, Testing and Contribution · fetched 2026-11-12 -->

# Development, Testing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/commands/lumenx-git-publish.md
- .claude/commands/lumenx-model-onboarding.md
- .codex/workflows/lumenx-git-publish.md
- .codex/workflows/lumenx-model-onboarding.md
- AGENTS.md
- CONTRIBUTING.md
- LICENSE
- [docs/images/LumenX Studio Banner.jpeg](docs/images/LumenX Studio Banner.jpeg)
- docs/images/architecture.svg
- scripts/check_workflow_parity.py
- scripts/git-hooks/install.sh
- scripts/git-hooks/pre-commit
- scripts/git-hooks/pre-push
- tests/test_pipeline.py

</details>



This page provides a high-level overview of the developer workflow for LumenX Studio, covering dependencies, build configuration, testing strategies, continuous integration, agent workflows, and contribution guidelines. Detailed information for each topic is provided in linked child pages.

---

## Dependencies and Build Configuration

LumenX Studio relies on both Python and Node.js ecosystems for its backend and frontend, respectively. The project's dependencies and build configurations are managed through standard tools.

For Python, dependencies are listed in `requirements.txt` and `pyproject.toml`. The frontend, built with Next.js, uses `package.json` for scripts and `next.config.mjs` for build-time configurations such as output export, `distDir`, `basePath`, proxy rewrites, and image patterns. TypeScript configurations are defined in `tsconfig.json` for path aliases, and `tailwind.config.ts` handles Tailwind CSS settings.

For details, see [Dependencies and Build Configuration](#6.1).

Sources: [CONTRIBUTING.md:28-29](), [CONTRIBUTING.md:136-138]()

---

## Testing and CI

LumenX Studio employs a comprehensive testing strategy across its backend and frontend components, integrated with a Continuous Integration (CI) pipeline to ensure code quality and stability.

The Python backend utilizes `pytest` for its test suite, covering critical areas such as the `ComicGenPipeline` [tests/test_pipeline.py:1-8](), series management, model catalog integrity, provider routing, media handling, FFmpeg path safety, video task recovery, and cross-phase interactions. In-package tests are also present for shared asset pools. The frontend uses `Vitest` for unit and integration testing, configured via `vitest.config.mts` and `vitest.ui.config.mts`, with a custom runner `run-vitest.mjs`. The CI process is orchestrated by GitHub Actions, specifically `backend-ci.yml`, which automates testing and deployment workflows.

For details, see [Testing and CI](#6.2).

Sources: [CONTRIBUTING.md:87-90](), [CONTRIBUTING.md:197-198](), [tests/test_pipeline.py:1-8]()

---

## Agent Workflows, Scripts and Git Hooks

LumenX Studio leverages AI coding agents and a suite of utility scripts and Git hooks to streamline development, enforce standards, and automate repetitive tasks.

The `AGENTS.md` file [AGENTS.md:1-4]() outlines conventions for AI agents like Codex CLI and Qoder, mirroring `CLAUDE.md` for consistent guidance. Specific workflows for agents are defined in `.claude/commands/` and `.codex/workflows/`, including `lumenx-model-onboarding` [AGENTS.md:34-37]() for integrating new models and `lumenx-git-publish` [AGENTS.md:20-23]() for managing GitHub contributions. The `scripts/` directory contains various utilities for building and validating the model catalog, performing OSS checks and migrations, ensuring workflow parity, and setting up development environments. Git hooks, installed via `scripts/git-hooks/install.sh` [scripts/git-hooks/install.sh:1-25](), enforce `pre-commit` [scripts/git-hooks/pre-commit:1-69]() and `pre-push` [scripts/git-hooks/pre-push:1-56]() checks, such as preventing direct pushes to `main` and scanning for sensitive data.

For details, see [Agent Workflows, Scripts and Git Hooks](#6.3).

### Agent Workflow Overview

This diagram illustrates the interaction between AI agents, their defined workflows, and the scripts/hooks that support them.

```mermaid
graph TD
    User[("Developer / User")] --> Request[("Request Action")]
    Request --> Agent[("AI Coding Agent (Codex/Qoder)")]
    Agent --> AGENTS_MD["AGENTS.md (Guidance)"]
    Agent --> WorkflowDef[(".codex/workflows/*.md")]
    WorkflowDef --> CommandDef[(".claude/commands/*.md")]
    CommandDef --> ScriptExec[("scripts/ Directory")]
    ScriptExec --> GitHooks[("scripts/git-hooks/")]

    subgraph "Key Workflows"
        W1[".codex/workflows/lumenx-model-onboarding.md"]
        W2[".codex/workflows/lumenx-git-publish.md"]
        W3[".codex/workflows/lumenx-build.md"]
    end

    subgraph "Scripts & Hooks"
        S1["scripts/build_model_catalog.py"]
        S2["scripts/validate_model_catalog.py"]
        S3["scripts/check_workflow_parity.py"]
        H1["scripts/git-hooks/pre-commit"]
        H2["scripts/git-hooks/pre-push"]
    end

    WorkflowDef --> W1
    WorkflowDef --> W2
    WorkflowDef --> W3
    ScriptExec --> S1
    ScriptExec --> S2
    ScriptExec --> S3
    GitHooks --> H1
    GitHooks --> H2

    H1 -- "Enforces standards before commit" --> GitCommit[("git commit")]
    H2 -- "Enforces standards before push" --> GitPush[("git push")]
    S3 -- "Ensures consistency" --> W1
    S3 -- "Ensures consistency" --> W2
    S3 -- "Ensures consistency" --> W3
    W1 -- "Updates" --> S1
    S1 -- "Validates" --> S2
    S2 -- "Generates" --> ModelCatalogJSON[("config/model_catalog/generated/model_catalog.json")]
    W2 -- "Guides" --> GitPush
    W2 -- "Guides" --> GitPR[("gh pr create")]
```
Sources: [AGENTS.md:1-161](), [.claude/commands/lumenx-git-publish.md:1-163](), [.claude/commands/lumenx-model-onboarding.md:1-232](), [.codex/workflows/lumenx-git-publish.md:1-187](), [.codex/workflows/lumenx-model-onboarding.md:1-230](), [scripts/check_workflow_parity.py:1-165](), [scripts/git-hooks/install.sh:1-27](), [scripts/git-hooks/pre-commit:1-69](), [scripts/git-hooks/pre-push:1-56]()

---

## Design Docs and Contribution Guide

The project maintains a comprehensive set of documentation, including design documents and a contribution guide, to facilitate understanding and collaboration.

The `docs/` directory houses various design plans, such as API references, model catalog design, R2V exploration, script editor research, playground roadmap, visual design specifications, and theming handoffs. The `CONTRIBUTING.md` file [CONTRIBUTING.md:1-336]() provides a detailed guide for external contributors, covering aspects like bug reporting, feature requests, code style, commit conventions, and the pull request process. Additionally, `LICENSE` [LICENSE:1-21](), `CHANGELOG.md`, and `USER_MANUAL.md` provide essential information regarding licensing, project changes, and user instructions.

For details, see [Design Docs and Contribution Guide](#6.4).

### Contribution Process Flow

This diagram outlines the typical steps a contributor follows, from setting up their environment to submitting a pull request.

```mermaid
graph TD
    A[("Start Contribution")] --> B{{"Fork & Clone Repository"}}
    B --> C{{"Set Up Dev Environment"}}
    C --> D{{"Create Feature Branch"}}
    D --> E{{"Make Code Changes"}}
    E --> F{{"Run Linters & Tests"}}
    F --> G{{"Commit Changes (Conventional Commits)"}}
    G --> H{{"Push to Fork"}}
    H --> I{{"Open Pull Request"}}
    I --> J{{"Address Review Feedback"}}
    J --> K{{"Merge to Main"}}

    subgraph "Pre-Commit Checks (scripts/git-hooks/pre-commit)"
        PC1["Check for sensitive files"]
        PC2["Check for sensitive content"]
        PC3["Check branch (no direct main commits)"]
    end

    subgraph "Pre-Push Checks (scripts/git-hooks/pre-push)"
        PP1["Check for direct main pushes"]
        PP2["Check for tracked sensitive files"]
    end

    subgraph "Quality Gates (CONTRIBUTING.md)"
        QG1["pytest"]
        QG2["black --check src/"]
        QG3["flake8 src/"]
        QG4["cd frontend && npm test"]
        QG5["cd frontend && npm run lint"]
    end

    E --> PC1
    E --> PC2
    E --> PC3
    G --> PP1
    G --> PP2
    F --> QG1
    F --> QG2
    F --> QG3
    F --> QG4
    F --> QG5
```
Sources: [CONTRIBUTING.md:1-336](), [LICENSE:1-21](), [scripts/git-hooks/pre-commit:1-69](), [scripts/git-hooks/pre-push:1-56]()

---


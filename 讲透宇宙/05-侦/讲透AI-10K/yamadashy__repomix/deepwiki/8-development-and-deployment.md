<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 8 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [website/README.md](website/README.md)
- [website/client/src/de/guide/development/index.md](website/client/src/de/guide/development/index.md)
- [website/client/src/en/guide/development/index.md](website/client/src/en/guide/development/index.md)
- [website/client/src/es/guide/development/index.md](website/client/src/es/guide/development/index.md)
- [website/client/src/fr/guide/development/index.md](website/client/src/fr/guide/development/index.md)
- [website/client/src/hi/guide/development/index.md](website/client/src/hi/guide/development/index.md)
- [website/client/src/id/guide/development/index.md](website/client/src/id/guide/development/index.md)
- [website/client/src/it/guide/development/index.md](website/client/src/it/guide/development/index.md)
- [website/client/src/ja/guide/development/index.md](website/client/src/ja/guide/development/index.md)
- [website/client/src/ko/guide/development/index.md](website/client/src/ko/guide/development/index.md)
- [website/client/src/pt-br/guide/development/index.md](website/client/src/pt-br/guide/development/index.md)
- [website/client/src/ru/guide/development/index.md](website/client/src/ru/guide/development/index.md)
- [website/client/src/tr/guide/development/index.md](website/client/src/tr/guide/development/index.md)
- [website/client/src/zh-cn/guide/development/index.md](website/client/src/zh-cn/guide/development/index.md)
- [website/client/src/zh-tw/guide/development/index.md](website/client/src/zh-tw/guide/development/index.md)

</details>



This document provides a high-level overview of the Repomix development lifecycle, encompassing the build system, testing infrastructure, CI/CD pipelines, and development practices. It serves as a guide for contributors to understand how the project is maintained and deployed across various platforms.

For detailed technical implementation of each area, please refer to the child pages:
- [Build System and Testing](#8.1) — Explain TypeScript compilation, vitest testing, test utilities and fixtures, test matrix, and coverage reporting
- [CI/CD Pipeline](#8.2) — Detail GitHub Actions workflows for linting, testing, publishing, Docker builds, CodeQL, and website/browser CI
- [Performance and Optimization](#8.3) — Discuss worker pool tuning, concurrency limits, template caching, memory benchmark tooling, and PR benchmark workflow
- [Development Guidelines](#8.4) — Coding standards, commit conventions, DI patterns, PR requirements, agent workflows (`.agents/`, `.claude/`), devcontainer, IDE rules

---

## Build System and Tooling

Repomix is built using TypeScript, targeting multiple JavaScript runtimes including Node.js and Bun. The build process is designed to produce both a library and a CLI executable. The core build process uses the TypeScript compiler to generate JavaScript files via `npm run build` [website/client/src/en/guide/development/index.md:56](), with the CLI entry point located at `bin/repomix.cjs`.

Repomix employs a multi-layered linting approach to ensure code quality and security, including Biome for formatting and style checks [CONTRIBUTING.md:61-66](), Oxlint, TypeScript static type checks, and Secretlint. For more details on compilation settings and linting configurations, see **[Build System and Testing](#8.1)**.

Sources: [CONTRIBUTING.md:61-66](), [website/client/src/en/guide/development/index.md:56]()

---

## Testing Strategy

The testing infrastructure is built on **Vitest**, focusing on high coverage across a test matrix of operating systems (Ubuntu, Windows, macOS) and runtime environments [CONTRIBUTING.md:69-70](). 

Beyond functional unit and integration testing, the repository features specialized performance and memory benchmarking tools that track memory usage, garbage collection behavior, and performance regressions on pull requests. For details on test organization and coverage reporting, see **[Build System and Testing](#8.1)**. For performance optimization details, see **[Performance and Optimization](#8.3)**.

Sources: [CONTRIBUTING.md:69-70]()

---

## CI/CD Pipeline Architecture

The project utilizes GitHub Actions workflows to automate the entire lifecycle from pull request validation to multi-platform deployment. Continuous Integration workflows execute linters and the multi-OS test matrix on pushes and pull requests to `main`, while specialized workflows perform CodeQL security analysis.

Repomix is continuously deployed through several channels, including npm publishing with provenance support [website/client/src/en/guide/development/index.md:179-181](), multi-architecture Docker images pushed to GHCR, GitHub Actions composite actions, and automated configuration JSON schema updates. For a deep dive into workflow definitions and publishing security, see **[CI/CD Pipeline](#8.2)**.

Sources: [website/client/src/en/guide/development/index.md:179-181]()

---

## System-to-Code Mapping

The following diagrams illustrate how the CI/CD pipelines and automation scripts interact with the codebase execution targets.

### CI/CD Pipeline Flow
```mermaid
graph TD
    subgraph "Workflows [.github/workflows/]"
        CI["ci.yml"]
        DOCKER["docker.yml"]
        BENCH["benchmark.yml"]
        PERF["perf-benchmark.yml"]
    end

    subgraph "Execution & Distribution"
        VT["vitest (npm run test)"]
        BUILD["npm run build"]
        GHCR["ghcr.io/yamadashy/repomix"]
        MEM_TEST["memory-test.js"]
        PERF_RUN["bench-run.mjs"]
    end

    CI -->|"Triggers"| VT
    CI -->|"Runs"| BUILD
    DOCKER -->|"Pushes"| GHCR
    BENCH -->|"Runs"| MEM_TEST
    PERF -->|"Runs"| PERF_RUN
```
Sources: [CONTRIBUTING.md:73](), [website/client/src/en/guide/development/index.md:56]()

### Automation and Maintenance
```mermaid
graph LR
    subgraph "Triggers"
        PUSH["push: main"]
        PR["pull_request"]
        ISSUE_OPENED["issues: opened"]
        ISSUE_COMMENT["issue_comment"]
        PR_REVIEW["pull_request_review"]
    end

    subgraph "Quality & Maintenance"
        SCHEMA["schema-update.yml"]
        CODEQL["codeql.yml"]
        CLAUDE_REVIEW["claude-code-review.yml"]
        CLAUDE_ISSUE_TRIAGE["claude-issue-triage.yml"]
        CLAUDE_SIMILAR_ISSUES["claude-issue-similar.yml"]
        CLAUDE_CODE["claude.yml"]
    end

    subgraph "Tools"
        QL["CodeQL Analyze"]
        GEN_SCHEMA["website-generate-schema"]
        CLAUDE_ACTION["anthropics/claude-code-action"]
    end

    PUSH --> SCHEMA
    SCHEMA --> GEN_SCHEMA

    PR --> CODEQL
    CODEQL --> QL

    PR --> CLAUDE_REVIEW
    CLAUDE_REVIEW --> CLAUDE_ACTION

    ISSUE_OPENED --> CLAUDE_ISSUE_TRIAGE
    CLAUDE_ISSUE_TRIAGE --> CLAUDE_ACTION

    ISSUE_OPENED --> CLAUDE_SIMILAR_ISSUES
    CLAUDE_SIMILAR_ISSUES --> CLAUDE_ACTION

    ISSUE_COMMENT --> CLAUDE_CODE
    PR_REVIEW --> CLAUDE_CODE
    CLAUDE_CODE --> CLAUDE_ACTION
```
Sources: [website/client/src/en/guide/development/index.md:179-181]()

---

## Development Guidelines

Contributors are expected to follow established standards to maintain consistency across the project, including Biome linting and formatting rules [CONTRIBUTING.md:61-62](), dependency injection patterns for testability, and Conventional Commits.

The contributor workflow starts by cloning the repository and running `npm install` [CONTRIBUTING.md:36-38](), followed by local development using `npm run repomix` [CONTRIBUTING.md:43]() or containerized setups. Before submitting pull requests, developers must validate their code using `npm run test` and `npm run lint` [CONTRIBUTING.md:27-28](). AI automation via Claude is also integrated for automated PR reviews and issue triage. For comprehensive coding standards, `.agents/`/`.claude/` agent workflows, and PR requirements, see **[Development Guidelines](#8.4)**.

Sources: [CONTRIBUTING.md:27-28](), [CONTRIBUTING.md:36-38](), [CONTRIBUTING.md:43](), [CONTRIBUTING.md:61-62](), [CONTRIBUTING.md:69-70]()

---


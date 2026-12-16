<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 7 Development and Operations · fetched 2026-11-13 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-review-codex/SKILL.md](.agents/skills/local-review-codex/SKILL.md)
- [.agents/skills/local-review-codex/run.sh](.agents/skills/local-review-codex/run.sh)
- [.claude/review-prompt.md](.claude/review-prompt.md)
- [.claude/skills/local-review-codex/SKILL.md](.claude/skills/local-review-codex/SKILL.md)
- [.claude/skills/local-review/SKILL.md](.claude/skills/local-review/SKILL.md)
- [.github/DockerfileBackendTests](.github/DockerfileBackendTests)
- [.github/codex/pr-review.prompt.md](.github/codex/pr-review.prompt.md)
- [.github/pi/pr-review.prompt.md](.github/pi/pr-review.prompt.md)
- [.github/workflows/backend-check.yml](.github/workflows/backend-check.yml)
- [.github/workflows/backend-test-windows.yml](.github/workflows/backend-test-windows.yml)
- [.github/workflows/backend-test.yml](.github/workflows/backend-test.yml)
- [.github/workflows/build-publish-rh-image.yml](.github/workflows/build-publish-rh-image.yml)
- [.github/workflows/build-publish-rh8-image.yml](.github/workflows/build-publish-rh8-image.yml)
- [.github/workflows/build_windows_worker_.yml](.github/workflows/build_windows_worker_.yml)
- [.github/workflows/check-write-access.yml](.github/workflows/check-write-access.yml)
- [.github/workflows/claude-plan.yml](.github/workflows/claude-plan.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codex-pr-review.yml](.github/workflows/codex-pr-review.yml)
- [.github/workflows/discord-notification.yml](.github/workflows/discord-notification.yml)
- [.github/workflows/docker-image-rpi4.yml](.github/workflows/docker-image-rpi4.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/frontend-check.yml](.github/workflows/frontend-check.yml)
- [.github/workflows/git-commands.yaml](.github/workflows/git-commands.yaml)
- [.github/workflows/pi-pr-review.yml](.github/workflows/pi-pr-review.yml)
- [.github/workflows/pr-ready-review.yml](.github/workflows/pr-ready-review.yml)
- [.github/workflows/pr-review-commands.yml](.github/workflows/pr-review-commands.yml)
- [.github/workflows/publish_windows_worker.yml](.github/workflows/publish_windows_worker.yml)
- [.github/workflows/shareable-discord-notification.yml](.github/workflows/shareable-discord-notification.yml)
- [.github/workflows/weekly-pr-summary.yml](.github/workflows/weekly-pr-summary.yml)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [REVIEW.md](REVIEW.md)
- [cli/src/utils/lock_dedup.ts](cli/src/utils/lock_dedup.ts)
- [cli/test/lock_dedup_unit.test.ts](cli/test/lock_dedup_unit.test.ts)
- [cli/test/utils_unit.test.ts](cli/test/utils_unit.test.ts)
- [docker/DockerfileFull](docker/DockerfileFull)
- [docker/DockerfileFullEe](docker/DockerfileFullEe)
- [docker/DockerfileSlim](docker/DockerfileSlim)
- [docker/DockerfileSlimEe](docker/DockerfileSlimEe)
- [docker/RHEL8/Dockerfile](docker/RHEL8/Dockerfile)
- [docker/RHEL9/Dockerfile](docker/RHEL9/Dockerfile)
- [frontend/svelte.config.js](frontend/svelte.config.js)

</details>



This page provides an overview of the development, testing, build, release, and operational infrastructure for Windmill. Windmill uses a robust, containerized toolchain spanning multi-stage Docker builds, comprehensive integration testing harnesses, GitHub Actions CI/CD pipelines with agent automation, language server protocols for IDE features, and benchmarking suites.

As a parent page, this document outlines the high-level architecture and relationships between these operational domains. For deep technical details, see the child pages:
- [Build and Deployment](#7.1)
- [Testing Infrastructure](#7.2)
- [CI/CD Workflows and Agent Automation](#7.3)
- [Language Server and Debugger Integration](#7.4)
- [Benchmarking and Ephemeral Environments](#7.5)

---

## 7.1 Build and Deployment

Windmill's build system relies on multi-stage `Dockerfile` configurations and helper scripts to produce optimized deployment artifacts [Dockerfile:1-178](), [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104](). Images are tailored for different runtime requirements, ranging from minimal slim images to feature-complete enterprise variants with polyglot runtimes, database clients, and sandboxing tools.

```mermaid
graph TB
    subgraph "Build Pipeline"
        Planner["planner<br/>cargo chef prepare"] --> Builder["builder<br/>cargo build --release"]
        Frontend["frontend<br/>Node.js SvelteKit Build"] --> Builder
        DuckDB["windmill_duckdb_ffi_internal_builder"] --> Builder
    end
    
    subgraph "Artifact Variants"
        Builder --> Base["windmill:dev / base"]
        Base --> Slim["windmill:slim<br/>(Minimal footprint)"]
        Base --> Full["windmill:full<br/>(Polyglot runtimes)"]
        Base --> EE["windmill-ee<br/>(Enterprise features)"]
    end
```

For complete details on multi-stage builds, image variants (`slim`, `full`, `EE`, `RHEL`, `Windows`), runtime caching strategies, `docker-compose`, and example IaC configurations (ECS, EKS, Prometheus, OTEL), see [Build and Deployment](#7.1).

**Sources:** [Dockerfile:1-178](), [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104]()

---

## 7.2 Testing Infrastructure

The testing infrastructure ensures correctness across both backend Rust crates and frontend Svelte components [.github/workflows/backend-test.yml:1-191](). Backend tests utilize cargo test suites paired with live PostgreSQL and MySQL database services in CI. Additionally, specialized test harnesses like Verdaccio manage local npm registry mocking for integration tests.

```mermaid
graph TB
    subgraph "Testing Subsystems"
        Cargo["Backend Cargo Tests<br/>(PostgreSQL/MySQL fixtures)"]
        Integration["windmill-api-integration-tests<br/>(API & CLI test suites)"]
        FrontendTest["Frontend Vitest / E2E<br/>(Playwright MCP)"]
        DockerHarness["Integration Docker Harness<br/>(Verdaccio, AI Agent tests)"]
    end
```

For detailed documentation on backend fixtures, integration test suites, CLI testing, frontend testing frameworks, and the docker test harness, see [Testing Infrastructure](#7.2).

**Sources:** [.github/workflows/backend-test.yml:1-191](), [AGENTS.md:1-66]()

---

## 7.3 CI/CD Workflows and Agent Automation

Windmill automates its release pipelines, code quality checks, and AI-driven code reviews using GitHub Actions workflows [.github/workflows/docker-image.yml:1-201](), [.github/workflows/claude.yml:1-96](). These workflows handle backend and frontend verification, multi-platform Docker image publishing, and automated pull request reviews via tools like Claude Code and Codex [.github/workflows/pr-ready-review.yml:1-156]().

```mermaid
graph TB
    subgraph "CI/CD & Automation"
        Actions["GitHub Actions Workflows<br/>(backend-check, docker-image, release)"]
        AgentAuto["AI Agent Automation<br/>(claude.yml, codex, pi)"]
        Skills[".claude / .agents Skills<br/>(Local review & task definitions)"]
    end
    
    Actions --> AgentAuto
    AgentAuto --> Skills
```

For details on GitHub Actions workflows, publishing pipelines, AI review actions, and skill definitions under `.claude/` and `.agents/`, see [CI/CD Workflows and Agent Automation](#7.3).

**Sources:** [.github/workflows/docker-image.yml:1-201](), [.github/workflows/claude.yml:1-96](), [.github/workflows/pr-ready-review.yml:1-156]()

---

## 7.4 Language Server and Debugger Integration

To empower the web-based IDE, Windmill implements a dedicated Language Server Protocol (LSP) and Debug Adapter Protocol (DAP) service architecture. This infrastructure bridges WebSocket connections from the frontend editor to language-specific servers (such as Pyright, Ruff, Deno, and Gopls) running within isolated environments.

```mermaid
graph TB
    subgraph "IDE & LSP Integration"
        FrontendUI["Monaco Editor / Frontend"] -->|"WebSocket"| LSPService["lsp/ Service Architecture<br/>(Pyright, Ruff, Deno, Go)"]
        LSPService --> Sandbox["nsjail Debug Config / DAP Service"]
    end
```

For information on WebSocket message handlers, language-specific LSP processes, and DAP debugging configs with `nsjail`, see [Language Server and Debugger Integration](#7.4).

**Sources:** [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104]()

---

## 7.5 Benchmarking and Ephemeral Environments

Performance validation is maintained through automated benchmarking utilities and suites that measure script and flow execution throughput. These are complemented by ephemeral backend tooling and Pulumi configurations for dynamic environment provisioning.

```mermaid
graph TB
    subgraph "Performance & Environments"
        Bench["Benchmarking Suites<br/>(Script & Flow performance)"] --> CI["Benchmark CI Workflow"]
        Pulumi["Pulumi Infrastructure Setup"] --> Eph["Ephemeral-Backends Tooling"]
    end
```

For documentation on benchmarking utilities, CI benchmark workflows, Pulumi setups, and ephemeral testing environments, see [Benchmarking and Ephemeral Environments](#7.5).

**Sources:** [AGENTS.md:1-66]()

---


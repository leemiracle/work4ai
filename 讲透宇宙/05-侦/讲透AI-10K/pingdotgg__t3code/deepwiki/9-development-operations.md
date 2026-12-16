<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 9 Development & Operations · fetched 2026-11-19 -->

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/SKILL.md](.agents/skills/test-t3-app/SKILL.md)
- [.agents/skills/test-t3-app/agents/openai.yaml](.agents/skills/test-t3-app/agents/openai.yaml)
- [.agents/skills/test-t3-mobile/scripts/pair-client.sh](.agents/skills/test-t3-mobile/scripts/pair-client.sh)
- [.github/actions/ci-changes/action.yml](.github/actions/ci-changes/action.yml)
- [.github/scripts/ci-changes.cjs](.github/scripts/ci-changes.cjs)
- [.github/scripts/ci-changes.d.cts](.github/scripts/ci-changes.d.cts)
- [AGENTS.md](AGENTS.md)
- [apps/web/scripts/warm-dep-cache.ts](apps/web/scripts/warm-dep-cache.ts)
- [docs/operations/development.md](docs/operations/development.md)
- [scripts/check-changed-command.test.ts](scripts/check-changed-command.test.ts)
- [scripts/check-changed-command.ts](scripts/check-changed-command.ts)
- [scripts/check-changed.test.ts](scripts/check-changed.test.ts)
- [scripts/check-changed.ts](scripts/check-changed.ts)
- [scripts/dev-runner.test.ts](scripts/dev-runner.test.ts)
- [scripts/dev-runner.ts](scripts/dev-runner.ts)
- [scripts/knip-schemas.test.ts](scripts/knip-schemas.test.ts)
- [scripts/knip-schemas.ts](scripts/knip-schemas.ts)
- [scripts/mobile-native-static-check.test.ts](scripts/mobile-native-static-check.test.ts)
- [scripts/mobile-native-static-check.ts](scripts/mobile-native-static-check.ts)
- [scripts/profile-startup-modules.mjs](scripts/profile-startup-modules.mjs)
- [scripts/profile-startup.mjs](scripts/profile-startup.mjs)
- [scripts/profile-startup.test.ts](scripts/profile-startup.test.ts)
- [scripts/smoke-desktop-app.ts](scripts/smoke-desktop-app.ts)

</details>



This wiki page serves as the high-level parent guide for developers and maintainers on setting up, testing, releasing, and evaluating the T3 Code application. The codebase is organized as a monorepo managed via **pnpm** and the **Vite+** task runner (`vp`), orchestrating multiple packages, apps, and native components [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181]().

As a parent page, this section outlines the core philosophy, environment controls, and overarching operational pipelines. For detailed procedures and technical step-by-step guides, refer to the child pages:
- [Development Setup](#9.1) — Local setup, prerequisites, devcontainer configuration, custom `oxlint-plugin-t3code` rules, and workspace scripts.
- [Testing Infrastructure](#9.2) — Unit and integration test harnesses, and deterministic Effect-based test patterns.
- [Build & Release Pipeline](#9.3) — CI/CD workflows, multi-platform desktop signing and packaging, npm publishing, and update manifest generation.
- [Model Evals](#9.4) — The `evals/` package, agentic evaluations, graders, and integration with CI quality gates.

---

## 9.1 Development Setup & Orchestration

Development tasks across the workspace are coordinated through root scripts invoking the `vp` task runner via `scripts/dev-runner.ts` [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181](). The dev-runner manages dynamic port allocations, environment variables, state directory seeding, and filtered workspace builds depending on whether developers run the full stack, server alone, or desktop client [docs/operations/development.md:51-75](), [scripts/dev-runner.ts:66-90]().

To protect local environments and active developer state, worktrees default to isolated `.t3/userdata` directories and safely seed state without touching live user configurations [docs/operations/development.md:61-70](). For remote debugging, the runner supports tailnet sharing and secure token forwarding while maintaining single-origin Vite proxy constraints [docs/operations/development.md:76-142](), [scripts/dev-runner.test.ts:74-94]().

### Monorepo Development Script Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        start_dev_stack["Start Development Stack"]
        test_suites["Run Test Suites"]
        type_check["Run Static Type Check"]
    end
    subgraph "Code Entity Space"
        dev_runner["scripts/dev-runner.ts"]
        package_json["package.json"]
        viteplus_cli["Vite+ CLI"]
    end
    start_dev_stack -->|"executes"| dev_runner
    start_dev_stack -->|"invokes MODE_ARGS"| viteplus_cli
    test_suites -->|"via vp test"| package_json
    type_check -->|"via vp check"| package_json
```
Sources: [docs/operations/development.md:3-16](), [scripts/dev-runner.ts:1-181]()

For full details on prerequisites, devcontainer configuration, custom `oxlint-plugin-t3code` rules, and `.agents/` skill definitions, see [Development Setup](#9.1).

Sources: [docs/operations/development.md:3-142](), [scripts/dev-runner.ts:1-181]()

---

## 9.2 Testing Infrastructure

The repository enforces strict quality standards through comprehensive unit and integration test harnesses spanning web, server, desktop, and mobile surfaces [scripts/check-changed.ts:1-153](), [scripts/check-changed.test.ts:1-112](). Tests utilize deterministic Effect-based patterns to ensure reliable and reproducible execution across concurrent pipelines [scripts/check-changed.ts:64-103](), [scripts/check-changed.test.ts:52-112]().

The CI pipeline runs automated checks using granular change detection via `.github/scripts/ci-changes.cjs` to target affected packages, executing type checks, Knip dead-code audits, and Effect service convention checks [.github/scripts/ci-changes.cjs:1-177](), [scripts/check-changed.ts:2-8]().

For detailed information on test runner architecture, sharding, and writing integration tests for orchestration and VCS logic, see [Testing Infrastructure](#9.2).

Sources: [.github/scripts/ci-changes.cjs:1-177](), [scripts/check-changed.ts:1-153](), [scripts/check-changed.test.ts:1-184]()

---

## 9.3 Build & Release Pipeline

The CI/CD release pipeline automates multi-platform packaging, code signing, notarization, and artifact publishing. A centralized JS bundle is built once and passed to parallel platform jobs for macOS, Linux, and Windows desktop wrappers, CLI standalone archives, and update manifests [scripts/dev-runner.ts:83-96](), [apps/web/scripts/warm-dep-cache.ts:1-23]().

Releases support distinct channels, ensuring that nightly builds serve as release candidates before stable tagging [docs/operations/development.md:120-133](). Automated verification scripts validate packaged artifacts against seeded environments prior to publication [scripts/mobile-native-static-check.ts:1-197]().

### Release and Artifact Distribution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        preflight_checks["Preflight Validations"]
        build_desktop["Build Desktop Artifacts"]
        test_smoke["Smoke-Test Releases"]
        github_release["Create GitHub Release"]
    end
    subgraph "Code Entity Space"
        release_workflow["scripts/dev-runner.ts"]
        desktop_build_script["apps/web/scripts/warm-dep-cache.ts"]
        smoke_test_script["scripts/mobile-native-static-check.ts"]
        build_bundle_job["MODE_ARGS"]
        desktop_job_mac_arm64["dev-runner.ts"]
        desktop_job_win_x64["check-changed.ts"]
    end
    preflight_checks -->|"called in"| release_workflow
    build_desktop -->|"invoked by platform jobs"| desktop_build_script
    test_smoke -->|"runs smoke tests"| smoke_test_script
    github_release -->|"creates release"| release_workflow
    build_bundle_job -->|"outputs JS bundle"| desktop_job_mac_arm64
    build_bundle_job -->|"outputs JS bundle"| desktop_job_win_x64
```
Sources: [scripts/dev-runner.ts:74-96](), [apps/web/scripts/warm-dep-cache.ts:1-23](), [scripts/mobile-native-static-check.ts:1-197]()

For complete instructions on CI/CD workflows, build signing secrets, update manifests, and the Vite task cache worker, see [Build & Release Pipeline](#9.3).

Sources: [scripts/dev-runner.ts:74-96](), [apps/web/scripts/warm-dep-cache.ts:1-23](), [scripts/mobile-native-static-check.ts:1-197]()

---

## 9.4 Model Evals

In addition to traditional unit and integration tests, T3 Code maintains an `evals/` package dedicated to agentic and model-based evaluations. These evaluations assess how coding agents perform tasks, utilize Model Context Protocol (MCP) tools, and generate thread titles or summaries under realistic conditions [AGENTS.md:1-81]().

Model evaluations run alongside standard test suites in CI to catch regression in prompt handling, tool integration, and model response quality. Each evaluation follows a standardized structure (featuring `run.ts` and documentation) and relies on unit-tested graders to score agent behaviors deterministically [AGENTS.md:24-38]().

For details on how evals are structured, how graders are tested in CI, and how to add a new evaluation, see [Model Evals](#9.4).

Sources: [AGENTS.md:1-81]()

---

# See Also

- [Development Setup](#9.1)
- [Testing Infrastructure](#9.2)
- [Build & Release Pipeline](#9.3)
- [Model Evals](#9.4)

---

This page provides a high-level overview of developer workflows, quality gates, and release architecture for T3 Code. For comprehensive technical specifics and configuration guides, refer to the linked child pages.

---


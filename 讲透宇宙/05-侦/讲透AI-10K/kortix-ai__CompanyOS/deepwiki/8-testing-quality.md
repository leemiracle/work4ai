<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 8 Testing & Quality · fetched 2026-11-19 -->

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [tests/README.md](tests/README.md)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)

</details>



## Purpose and scope

Kortix testing is organized around confidence at different boundaries: product contracts exercised through HTTP or a real CLI process, focused unit and database tests, browser journeys, and opt-in agentic evaluation. The repository-level entry point is `pnpm test`; choose the narrowest relevant test during development, and verify changed behavior through its real surface. For implementation and command details, see [Contract Flow Suite (tests/src)](#8.1), [Unit, Migration & Browser E2E Tests](#8.2), and [Agent Skills, Learnings & Evals](#8.3). [tests/README.md:3-4](), [.agents/skills/testing/SKILL.md:8-17](), [.agents/skills/testing/SKILL.md:25-29]()

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`

## Strategy at a glance

The layers complement rather than substitute for one another. Contract flows exercise product interfaces without importing API handlers; unit tests cover internal logic and invariants; database suites cover behavior that depends on PostgreSQL; and Playwright is reserved for assertions requiring a browser. Deployed-target checks focus on integration seams that can differ in a live deployment. [tests/README.md:33-42](), [.agents/skills/testing/SKILL.md:31-49](), [tests/src/core/local-runner.ts:76-85]()

| Layer | What it provides | Where to look |
| --- | --- | --- |
| Contract flows | Black-box REST and CLI contracts against the local stack; deployed-tagged flows can verify live integration seams. [tests/README.md:33-42](), [tests/src/core/local-runner.ts:76-85]() | [Contract Flow Suite (tests/src)](#8.1) |
| Unit and database tests | Fast, isolated tests for logic and invariants, plus PostgreSQL-backed suites for database behavior. [ .agents/skills/testing/SKILL.md:31-49]() | [Unit, Migration & Browser E2E Tests](#8.2) |
| Browser E2E | Playwright journeys where browser behavior is part of the assertion; local browser runs use a deterministic stack. [tests/README.md:82-87](), [.agents/skills/testing/SKILL.md:118-120]() | [Unit, Migration & Browser E2E Tests](#8.2) |
| Agentic evaluation | An opt-in browser-agent pilot, kept outside default, full, and release runs while its reliability is evaluated. [tests/README.md:98-102](), [.agents/skills/testing/SKILL.md:114-116]() | [Agent Skills, Learnings & Evals](#8.3) |

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`, `tests/src/core/local-runner.ts`

## From product contract to code entities

This diagram connects test concepts to the runner and contract artifacts that implement them.

**Contract testing path**

```mermaid
flowchart LR
    NaturalLanguage["Product contract"] --> EndToEndSpec["tests/spec/end-to-end.md"]
    EndToEndSpec --> FlowFiles["tests/src/flows"]
    FlowFiles --> LocalRunner["buildLocalTestPlan"]
    LocalRunner --> RootCommand["pnpm test"]
    FlowFiles --> RouteInventory["meta.routes"]
    RouteInventory --> GeneratedRoutes["tests/spec/routes.generated.json"]
```

Sources: `.agents/skills/testing/SKILL.md:74-87`, `tests/src/core/local-runner.ts:116-148`, `tests/README.md:3-4`

**Test execution path**

```mermaid
flowchart LR
    NaturalLanguage["Test scope"] --> RunnerModes["buildLocalTestPlan"]
    RunnerModes --> FlowLane["core-flows"]
    RunnerModes --> DbLane["core-db"]
    RunnerModes --> PackageLanes["packages-api / packages-cli / packages-kortixd / packages-publish / packages-rest"]
    RunnerModes --> BrowserMode["--browser-only"]
    BrowserMode --> LocalStack["ensureLocalStack"]
    LocalStack --> Migrations["ensureLocalMigrations"]
    LocalStack --> LocalWeb["ensureLocalWeb"]
    FlowLane --> TestsWorkflow[".github/workflows/tests.yml"]
    DbLane --> TestsWorkflow
    PackageLanes --> TestsWorkflow
    BrowserMode --> ReleaseWorkflow[".github/workflows/tests-release.yml"]
```

Sources: `tests/src/core/local-runner.ts:6-18`, `tests/src/core/local-runner.ts:116-148`, `.github/workflows/tests.yml:3-7`, `.github/workflows/tests.yml:61-97`, `tests/unit/sandbox-workflow.test.ts:41-46`

## Local-first checks and CI

During development, the testing guidance prioritizes targeted checks: typecheck and lint for touched packages, specific test files or a single flow, then verification through the changed behavior’s actual surface. CI’s `Tests` workflow divides contract/core and package-quality work into seven lanes; browser journeys are run separately against deployed staging in the release suite. [ .agents/skills/testing/SKILL.md:8-17](), [.agents/skills/testing/SKILL.md:89-109](), [.github/workflows/tests.yml:3-7](), [.github/workflows/tests.yml:61-97]()

Sources: `.agents/skills/testing/SKILL.md`, `.github/workflows/tests.yml`

## Child pages

### 8.1 Contract Flow Suite (tests/src)

The flow suite expresses product contracts in `tests/spec/end-to-end.md` and implements them through HTTP requests or a real CLI process, rather than importing API route handlers. The runner plans targeted flows and other test modes through `buildLocalTestPlan`; the child page covers its local runner plan, fixtures, flows, and route-coverage specification. [tests/README.md:33-42](), [.agents/skills/testing/SKILL.md:74-87](), [tests/src/core/local-runner.ts:116-148]()

For details, see [Contract Flow Suite (tests/src)](#8.1).

Sources: `tests/README.md`, `.agents/skills/testing/SKILL.md`, `tests/src/core/local-runner.ts`

### 8.2 Unit, Migration & Browser E2E Tests

Unit tests are intended to stay small and isolated; tests requiring real PostgreSQL belong in database suites, while Playwright is used for browser-specific assertions. The local runner’s browser and full modes set up a local stack and migrations, and CI has a distinct deployed browser lane. The child page details unit infrastructure checks, migration tests, Playwright specs, and helpers. [.agents/skills/testing/SKILL.md:31-72](), [.agents/skills/testing/SKILL.md:114-120](), [tests/README.md:82-87](), [tests/README.md:121-125]()

For details, see [Unit, Migration & Browser E2E Tests](#8.2).

Sources: `.agents/skills/testing/SKILL.md`, `tests/README.md`

### 8.3 Agent Skills, Learnings & Evals

The repository keeps agent guidance and durable incident learnings under `.agents/skills/`; `MEMORY.md` indexes timestamped entries in the learnings ledger. Separately, the browser-agent pilot is opt-in and excluded from default, full, and release runs while its reliability and false-pass criteria are measured. The child page covers the skills catalog, ledger, and eval scenario suites. [AGENTS.md:107-117](), [AGENTS.md:132-138](), [.agents/skills/learnings/MEMORY.md:1-8](), [tests/README.md:98-102](), [.agents/skills/testing/SKILL.md:114-116]()

For details, see [Agent Skills, Learnings & Evals](#8.3).

Sources: `AGENTS.md`, `.agents/skills/learnings/MEMORY.md`, `tests/README.md`, `.agents/skills/testing/SKILL.md`

---


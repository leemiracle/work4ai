<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 12 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pr-reminders.mjs](.github/scripts/pr-reminders.mjs)
- [.github/scripts/pr-reminders.test.mjs](.github/scripts/pr-reminders.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-reminders.yml](.github/workflows/pr-reminders.yml)
- [.github/workflows/storage-pg-contract.yml](.github/workflows/storage-pg-contract.yml)
- [components/classroom/ClassroomSurface.tsx](components/classroom/ClassroomSurface.tsx)
- [lib/classroom/use-edit-mode-freshness.ts](lib/classroom/use-edit-mode-freshness.ts)
- [lib/store/known-scenes.ts](lib/store/known-scenes.ts)
- [lib/utils/stage-storage.ts](lib/utils/stage-storage.ts)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/ci-run-parallel.sh](scripts/ci-run-parallel.sh)
- [tests/classroom/edit-mode-freshness.test.ts](tests/classroom/edit-mode-freshness.test.ts)
- [tests/workflows/app-pg-contract.test.ts](tests/workflows/app-pg-contract.test.ts)

</details>



The OpenMAIC testing infrastructure ensures system reliability across its complex components including the generation pipeline, UI, multi-agent orchestration, and storage backends. The testing strategy is multi-layered, combining fast unit tests for internal logic validation, browser-driven end-to-end (E2E) tests simulating real user scenarios, specialized AI evaluation frameworks for grading generated content, and a robust continuous integration/deployment (CI/CD) pipeline for quality gating.

For in-depth coverage of each area, please refer to the child pages:
- Unit Tests: [Unit Tests (#12.1)]
- End-to-End Tests: [End-to-End Tests (#12.2)]
- AI Evaluation Framework: [Evaluation Framework (#12.3)]
- CI/CD & Package Publishing: [CI/CD & Package Publishing (#12.4)]

---

### Testing Architecture Overview

OpenMAIC’s testing environment is organized into four main layers, each targeting different aspects of the system. This layered approach is orchestrated by GitHub Actions CI workflows, ensuring consistent validation on code pushes and pull requests.

| Layer              | Tool          | Scope                                               | Command                   |
|--------------------|---------------|----------------------------------------------------|---------------------------|
| **Unit Testing**    | Vitest        | Core business logic, state management, package utilities | `pnpm test`               |
| **End-to-End**      | Playwright    | Full UI workflows, multi-agent interactions, browser rendering | `pnpm test:e2e`           |
| **Contract Testing**| Vitest + Smoke Tests | Validating storage implementations and package tarball integrity | `pnpm --filter @openmaic/storage test` |
| **Evaluation**      | Custom Harness | AI-driven scoring of generated classroom content via VLMs and LLMs | `pnpm eval:pbl-v2-planner` and other `pnpm eval:*` |

This combination ensures fast feedback on logic errors, comprehensive integration coverage, and continuous validation of AI output quality.

Sources: [.github/workflows/ci.yml:42-140](), [.github/workflows/storage-pg-contract.yml:22-66]()

---

### Unit Tests

Unit tests use the Vitest framework to validate isolated logic and core library correctness without requiring browser environments. The unit test suite covers package logic, state management, generation pipelines, and schema contracts.

For full details, see [Unit Tests (#12.1)].

Sources: [.github/workflows/ci.yml:132-159](), [.github/workflows/storage-pg-contract.yml:79-123]()

---

### End-to-End Tests

E2E tests employ Playwright to simulate real web browser user interactions within the integrated classroom environment. These tests validate multi-agent interaction workflows, visual rendering correctness across rich components like the lesson stage, chat interfaces, and whiteboard, and browser compatibility primarily through Chromium during CI runs.

Run with `pnpm test:e2e`.

For details, see [End-to-End Tests (#12.2)].

Sources: [playwright.config.ts:1-58]()

---

### Evaluation Framework

OpenMAIC integrates an evaluation framework designed for automated assessment of AI generations using Vision-Language Models (VLMs) and Language Models (LLMs). This framework facilitates whiteboard layout scoring, outline language evaluation, orchestration regression testing, and planner evaluation.

For comprehensive coverage, see [Evaluation Framework (#12.3)].

Sources: [.github/workflows/storage-pg-contract.yml:22-123]()

---

### CI/CD & Package Publishing

OpenMAIC employs GitHub Actions workflows to safeguard code quality on every push or pull request targeting crucial branches like `main`. The CI pipeline includes linting, type checking, unit tests, version bump verification, and PostgreSQL contract tests running against a real Postgres service container.

For full workflow documentation, see [CI/CD & Package Publishing (#12.4)].

Sources: [.github/workflows/ci.yml:1-159](), [.github/workflows/storage-pg-contract.yml:1-123]()

---

### System Entity Mapping Diagrams

These diagrams map testing concepts in natural language to specific code artifacts and configuration files within the OpenMAIC codebase.

#### Diagram: Testing Domain to Code Entity Map
```mermaid
graph LR
    subgraph "Natural Language Space"
        direction LR
        T1["Unit Logic Suite"]
        T2["E2E Test Configuration"]
        T3["Database Contract Suite"]
        T4["App PostgreSQL Contracts"]
    end

    subgraph "Code Entity Space"
        direction LR
        E1["ci.yml"]
        E2["playwright.config.ts"]
        E3["storage-pg-contract.yml"]
        E4["app-pg-contract.test.ts"]
    end

    T1 --- E1
    T2 --- E2
    T3 --- E3
    T4 --- E4
```
Sources: [.github/workflows/ci.yml:42-67](), [playwright.config.ts:1-35](), [.github/workflows/storage-pg-contract.yml:22-88](), [tests/workflows/app-pg-contract.test.ts:11-20]()

#### Diagram: Workflow and Task Execution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        direction TB
        JOB_LINT["Lint & Typecheck Job"]
        JOB_CONTRACT["Storage PG Contract Job"]
        JOB_REMIND["Stuck PR Reminders"]
    end

    subgraph "Code Entity Space"
        direction TB
        CMD_LINT[".github/workflows/ci.yml"]
        CMD_CONTRACT[".github/workflows/storage-pg-contract.yml"]
        CMD_REMIND[".github/workflows/pr-reminders.yml"]
    end

    JOB_LINT --> CMD_LINT
    JOB_CONTRACT --> CMD_CONTRACT
    JOB_REMIND --> CMD_REMIND
```
Sources: [.github/workflows/ci.yml:63-67](), [.github/workflows/storage-pg-contract.yml:22-25](), [.github/workflows/pr-reminders.yml:29-32]()

---

This page serves as an overview and coordination point for understanding OpenMAIC’s testing ecosystem. For detailed instructions, coverage reports, configuration, and running tests, consult the related child pages in this section.

---


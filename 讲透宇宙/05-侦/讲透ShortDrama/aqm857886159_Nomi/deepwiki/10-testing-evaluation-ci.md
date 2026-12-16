<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 10 Testing, Evaluation & CI · fetched 2026-11-12 -->

# Testing, Evaluation & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/nightly-walkthroughs.yml
- .github/workflows/quality-gate.yml
- docs/audit/2026-09-23-ci-release-validation-structure-review.md
- docs/engineering/2026-10-07-walkcoverage4-direction-check.md
- docs/fixes/2026-08-30-risk-scoped-validation-evidence.root-cause.json
- docs/fixes/2026-09-23-canvas-dragging-pointer-filter.root-cause.json
- docs/fixes/2026-10-07-nightly-walk-report-checkout.root-cause.json
- docs/fixes/2026-10-07-walkcoverage-routing.root-cause.json
- docs/plan/2026-08-25-production-run-test-flake-fsync.md
- docs/plan/2026-08-30-risk-scoped-validation-evidence.md
- docs/research/2026-10-08-nightly-walk-triage.md
- docs/research/2026-10-08-walk-inventory.md
- docs/superpowers/plans/2026-08-27-quality-gate-single-run.md
- docs/superpowers/specs/2026-08-27-quality-gate-single-run-design.md
- electron/capabilityCore/canvasShotLatency.perf.test.ts
- electron/capabilityCore/projectLeaseStore.ts
- electron/durability.test.ts
- electron/durability.ts
- electron/integrationCertification/certificationPersistence.ts
- electron/integrationCertification/integrationSessionTerminal.ts
- electron/productionRun/productionRunIntentLog.ts
- electron/productionRun/productionRunLock.ts
- electron/providerAdapter/serviceFailurePath.test.ts
- electron/providerAdapter/serviceHangingModel.integration.test.ts
- electron/providerAdapter/serviceLifecycle.ts
- electron/providerAdapter/terminalGuarantee.test.ts
- electron/providerAdapter/terminalGuarantee.ts
- electron/providerAdapter/terminalGuaranteeStore.test.ts
- scripts/check-quality-gate-workflow.node-test.mjs
- scripts/ci-annotation-hygiene.mjs
- scripts/ci-annotation-hygiene.node-test.mjs
- scripts/ci-install-chromium.node-test.mjs
- scripts/ci-install-chromium.sh
- scripts/nightly-walk-selection.mjs
- scripts/nightly-walk-selection.node-test.mjs
- scripts/validation-policy.mjs
- scripts/validation-policy.node-test.mjs
- scripts/vitest-flaky-reporter.mjs
- scripts/vitest-flaky-reporter.test.mjs
- scripts/vitest-lanes.test.ts
- src/workbench/generationCanvas/components/canvasDraggingFlag.test.ts
- src/workbench/generationCanvas/components/canvasDraggingFlag.ts
- src/workbench/generationCanvas/reactFlow/useGenerationCanvasReactFlowPointer.ts
- tests/ux/toast-layout.spec.ts
- vitest.config.ts
- vitest.realMedia.config.ts

</details>



This page provides a high-level overview of Nomi's quality assurance strategy. The system combines traditional unit testing with modern LLM-based evaluation harnesses and rigorous CI gates to ensure both code correctness and agent behavior reliability.

## Quality Assurance Overview

Nomi employs a multi-layered testing strategy that bridges the gap between low-level code verification and high-level user journey evaluation. Because Nomi relies heavily on AI agents, the "Testing" scope includes not just UI components but also the "Self-Improving Harness Loop" which measures agent performance against deterministic rubrics.

### Testing & Evaluation Architecture

The following diagram illustrates how the testing infrastructure interacts with the code entities, specifically the Electron main process and the AI agent skills.

**Diagram: Testing & Evaluation Infrastructure**

```mermaid
graph TD
    subgraph "CI Gates"
        G1["check:filesize"]
        G2["lint:ci"]
        G3["typecheck"]
        G4["test (Vitest)"]
        G5["contracts"]
        G6["quality-gate.yml"]
    end

    subgraph "UX & E2E Space"
        UD["ui-driver.mjs"]
        UI["ui.mjs (Client)"]
        PW["Playwright Electron"]
        UXW["tests/ux/*.walk.mjs"]
        E2E["tests/ux/*.e2e.mjs"]
    end

    subgraph "Agent Eval Space"
        IA["isoApp.mjs (Isolation)"]
        ER["eval-run.mjs"]
        ES["eval-score.mjs"]
        JD["judge.mjs / grading.mjs"]
        JR["journeyRunner.mjs"]
        EV["evals/"]
    end

    subgraph "Code Entity Space"
        MP["Electron Main Process"]
        AS["Agent Skills (SKILL.md)"]
PC["Project Events (.nomi/events)"]
        VC["vitest.config.ts"]
        VP["validation-policy.mjs"]
    end

    G4 -->|"executes"| PW
    PW -->|"controls"| MP
    UD -->|"launches"| MP
    UI -->|"commands"| UD
    UXW -->|"uses"| UD
    E2E -->|"uses"| UD
    ER -->|"uses"| IA
    IA -->|"spawns"| MP
    MP -->|"logs to"| PC
    ES -->|"grades"| PC
    JD -->|"references"| AS
    JR -->|"orchestrates"| EV
    G6 -->|"defines"| VP
    G4 -->|"configured by"| VC
    G5 -->|"enforces"| VP

    style G6 fill:#f9f,stroke:#333,stroke-width:2px
    style VP fill:#f9f,stroke:#333,stroke-width:2px
    style VC fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/quality-gate.yml:31-38](), [tests/ux/ui-driver.mjs:34-48](), [evals/lib/isoApp.mjs:44-55](), [scripts/eval-run.mjs:132-145](), [vitest.config.ts:1-3](), [scripts/validation-policy.mjs:1-3]()

---

## 10.1 Unit & E2E Tests
Nomi uses **Vitest** for unit and integration tests, focusing on business logic and data transformations. For end-to-end (E2E) testing, Nomi utilizes a custom **Playwright-based Electron driver** that allows for "UX Walks"—long-running sessions that simulate complex user interactions without restarting the app for every test.

The `vitest.config.ts` [vitest.config.ts:1-3]() defines the test lanes, including `VITEST_LANE` [vitest.config.ts:23-30]() for standard unit tests and `OTHER_LANES` [vitest.config.ts:34-43]() for specialized tests like `test:real-media` [vitest.config.ts:38]() or `test:agent-runtime` [vitest.config.ts:39](). The system ensures no test files are orphaned by checking that all test-style files are claimed by a lane [vitest.config.ts:70-73](). Playwright Chromium is provisioned for browser integration tests [scripts/ci-install-chromium.sh:1-3](), with robust retry mechanisms for installation [scripts/ci-install-chromium.sh:46-56]().

For details, see [Unit & E2E Tests](#10.1).

**Sources:** [vitest.config.ts:1-3](), [vitest.config.ts:23-30](), [vitest.config.ts:34-43](), [vitest.config.ts:70-73](), [scripts/ci-install-chromium.sh:1-3](), [scripts/ci-install-chromium.sh:46-56]()

---

## 10.2 Evaluation Framework & Journey Evals
Traditional tests are insufficient for non-deterministic AI agents. Nomi implements a specialized **Evaluation Framework** (`evals/`) that runs agents in a triple-isolated environment (Project/Settings/Chromium) to measure performance on specific datasets like `storyboard.mjs`.

The `evals/` system uses `isoApp.mjs` [evals/lib/isoApp.mjs:1-6]() for isolation, `journeyRunner.mjs` to execute journeys, and `judge.mjs` with `grading.mjs` [evals/lib/grading.mjs:1-3]() for LLM-based grading. The `vbenchRubric` and scorers define the criteria for success. The `eval-run` and `eval-score` scripts facilitate the self-improving harness loop, allowing developers to quickly assess the impact of changes to agent skills. The `ProviderAdapterService` includes integration tests that simulate hanging models to ensure the system handles timeouts and cancellations correctly [electron/providerAdapter/serviceHangingModel.integration.test.ts:12-16]().

For details, see [Evaluation Framework & Journey Evals](#10.2).

**Sources:** [evals/lib/isoApp.mjs:1-6](), [evals/lib/grading.mjs:1-3](), [electron/providerAdapter/serviceHangingModel.integration.test.ts:12-16]()

---

## 10.3 Engineering Rules & CI Gates
Nomi enforces a "Quality Gate" via GitHub Actions that must be cleared before any code is merged into `main`. This includes five distinct gates that monitor everything from type safety to file size "ratcheting."

The `quality-gate.yml` workflow [.github/workflows/quality-gate.yml:1-40]() orchestrates various checks, including `contracts` [scripts/check-quality-gate-workflow.node-test.mjs:103-107]() for static analysis and linting, and `unit` tests [scripts/check-quality-gate-workflow.node-test.mjs:130-136](). The `validation-policy.mjs` [scripts/validation-policy.mjs:1-3]() script dynamically selects the validation scope (e.g., `full` or `focused`) based on changed files, ensuring that only relevant tests run for a given pull request [scripts/validation-policy.mjs:23-32](). The CI also includes annotation hygiene checks to prevent unexpected warnings or failures from blocking merges [scripts/ci-annotation-hygiene.mjs:1-6](). Specific rules are documented in `CLAUDE.md` and `AGENTS.md`, and the system ensures that documentation-only changes do not trigger full validation [scripts/validation-policy.node-test.mjs:41-44]().

For details, see [Engineering Rules & CI Gates](#10.3).

**Sources:** [.github/workflows/quality-gate.yml:1-40](), [scripts/check-quality-gate-workflow.node-test.mjs:103-107](), [scripts/check-quality-gate-workflow.node-test.mjs:130-136](), [scripts/validation-policy.mjs:1-3](), [scripts/validation-policy.mjs:23-32](), [scripts/ci-annotation-hygiene.mjs:1-6](), [scripts/validation-policy.node-test.mjs:41-44]()

---

## Code Entity Association

This table maps the conceptual testing layers to the specific files and scripts that implement them.

| Layer | Code Entity / Script | Responsibility |
| :--- | :--- | :--- |
| **E2E Driver** | `tests/ux/ui-driver.mjs` | Persistent Electron process management [tests/ux/ui-driver.mjs:34]() |
| **E2E Client** | `tests/ux/ui.mjs` | CLI for sending actions (click, shot, snap) to the driver [tests/ux/ui.mjs:5-12]() |
| **Eval Runner** | `scripts/eval-run.mjs` | Orchestrates case execution in isolated instances [scripts/eval-run.mjs:1-4]() |
| **Grading Logic** | `evals/lib/grading.mjs` | Deterministic/LLM-based scoring of agent turns [evals/lib/grading.mjs:37-38]() |
| **Isolation** | `evals/lib/isoApp.mjs` | Environment setup and tool-call whitelisting [evals/lib/isoApp.mjs:15-16]() |
| **CI Workflow** | `.github/workflows/quality-gate.yml` | Automation of the 5 quality gates [.github/workflows/quality-gate.yml:15-40]() |
| **Validation Policy** | `scripts/validation-policy.mjs` | Determines which tests run based on changed files [scripts/validation-policy.mjs:23-32]() |
| **Unit Test Config** | `vitest.config.ts` | Configures Vitest test lanes and exclusions [vitest.config.ts:89-90]() |

**Sources:** [tests/ux/ui-driver.mjs:1-12](), [tests/ux/ui.mjs:1-12](), [scripts/eval-run.mjs:1-4](), [evals/lib/grading.mjs:1-3](), [evals/lib/isoApp.mjs:1-6](), [.github/workflows/quality-gate.yml:1-40](), [scripts/validation-policy.mjs:1-3](), [vitest.config.ts:1-3]()

---


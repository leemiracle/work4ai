<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page CI Pipelines, Coverage, and Quality Gates · fetched 2026-11-16 -->

# CI Pipelines, Coverage, and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/deslop-reborn.md](.claude/commands/deslop-reborn.md)
- [.claude/commands/ship.md](.claude/commands/ship.md)
- [.claude/commands/trace.md](.claude/commands/trace.md)
- [.claude/commands/triage-prs.md](.claude/commands/triage-prs.md)
- [.claude/skills/ironclaw-reborn-architecture-review/SKILL.md](.claude/skills/ironclaw-reborn-architecture-review/SKILL.md)
- [.claude/skills/ironclaw-reborn-architecture-review/references/worked-examples.md](.claude/skills/ironclaw-reborn-architecture-review/references/worked-examples.md)
- [.claude/skills/ironclaw-reborn-orientation/SKILL.md](.claude/skills/ironclaw-reborn-orientation/SKILL.md)
- [.claude/skills/ironclaw-reborn-testing/SKILL.md](.claude/skills/ironclaw-reborn-testing/SKILL.md)
- [.claude/skills/ironclaw-reborn-testing/references/exemplar-tests.md](.claude/skills/ironclaw-reborn-testing/references/exemplar-tests.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.config/nextest.toml](.config/nextest.toml)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/scripts/create-labels.sh](.github/scripts/create-labels.sh)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/code_style.yml](.github/workflows/code_style.yml)
- [.github/workflows/ironclaw-stress.yml](.github/workflows/ironclaw-stress.yml)
- [.github/workflows/nightly-deep-ci.yml](.github/workflows/nightly-deep-ci.yml)
- [.github/workflows/platform-and-compat.yml](.github/workflows/platform-and-compat.yml)
- [.github/workflows/pr-label-classify.yml](.github/workflows/pr-label-classify.yml)
- [.github/workflows/pr-label-scope.yml](.github/workflows/pr-label-scope.yml)
- [.github/workflows/reborn-tests.yml](.github/workflows/reborn-tests.yml)
- [.github/workflows/regression-test-check.yml](.github/workflows/regression-test-check.yml)
- [.github/workflows/release-plz.yml](.github/workflows/release-plz.yml)
- [.sqlfluff](.sqlfluff)
- [crates/app/ironclaw_architecture_tests/tests/reborn_capability_dto_collapse_ratchet.rs](crates/app/ironclaw_architecture_tests/tests/reborn_capability_dto_collapse_ratchet.rs)
- [crates/app/ironclaw_architecture_tests/tests/reborn_composition_boundaries.rs](crates/app/ironclaw_architecture_tests/tests/reborn_composition_boundaries.rs)
- [crates/domains/ironclaw_llm/src/anthropic_oauth.rs](crates/domains/ironclaw_llm/src/anthropic_oauth.rs)
- [docs/internal/hermetic-deterministic-suite.md](docs/internal/hermetic-deterministic-suite.md)
- [docs/internal/mutation-audit.md](docs/internal/mutation-audit.md)
- [docs/internal/testing-playbook.md](docs/internal/testing-playbook.md)
- [release-plz.toml](release-plz.toml)
- [scripts/check_no_panics.py](scripts/check_no_panics.py)
- [scripts/ci/check-hermetic-env.sh](scripts/ci/check-hermetic-env.sh)
- [scripts/ci/check-include-str-paths.sh](scripts/ci/check-include-str-paths.sh)
- [scripts/ci/classify-test-scope.sh](scripts/ci/classify-test-scope.sh)
- [scripts/ci/critical_mutation_gate.py](scripts/ci/critical_mutation_gate.py)
- [scripts/ci/delta_lint.sh](scripts/ci/delta_lint.sh)
- [scripts/ci/lib/integration_test_inventory.py](scripts/ci/lib/integration_test_inventory.py)
- [scripts/ci/lib/reborn_coverage_lcov.py](scripts/ci/lib/reborn_coverage_lcov.py)
- [scripts/ci/list_mutating_journeys.py](scripts/ci/list_mutating_journeys.py)
- [scripts/ci/mutation_triage_queue.py](scripts/ci/mutation_triage_queue.py)
- [scripts/ci/quality_gate.sh](scripts/ci/quality_gate.sh)
- [scripts/ci/reborn-coverage-comment.sh](scripts/ci/reborn-coverage-comment.sh)
- [scripts/ci/reborn-coverage-lane-run.sh](scripts/ci/reborn-coverage-lane-run.sh)
- [scripts/ci/reborn-coverage-ratchet.sh](scripts/ci/reborn-coverage-ratchet.sh)
- [scripts/ci/reborn-coverage-summary.sh](scripts/ci/reborn-coverage-summary.sh)
- [scripts/ci/reborn-local-coverage-ratchet.sh](scripts/ci/reborn-local-coverage-ratchet.sh)
- [scripts/ci/reborn_changed_coverage.py](scripts/ci/reborn_changed_coverage.py)
- [scripts/ci/reborn_pr_test_plan.py](scripts/ci/reborn_pr_test_plan.py)
- [scripts/ci/run-hermetic-deterministic-suite.sh](scripts/ci/run-hermetic-deterministic-suite.sh)
- [scripts/ci/run-hermetic-test-process.sh](scripts/ci/run-hermetic-test-process.sh)
- [scripts/ci/test-check-hermetic-env.sh](scripts/ci/test-check-hermetic-env.sh)
- [scripts/ci/test-check-include-str-paths.sh](scripts/ci/test-check-include-str-paths.sh)
- [scripts/ci/test-classify-test-scope.sh](scripts/ci/test-classify-test-scope.sh)
- [scripts/ci/test-critical-mutation-gate.sh](scripts/ci/test-critical-mutation-gate.sh)
- [scripts/ci/test-hermetic-test-process.sh](scripts/ci/test-hermetic-test-process.sh)
- [scripts/ci/test-ironclaw-integration-batch-runner.sh](scripts/ci/test-ironclaw-integration-batch-runner.sh)
- [scripts/ci/test-quality-gate-runner.sh](scripts/ci/test-quality-gate-runner.sh)
- [scripts/ci/test-reborn-changed-coverage.sh](scripts/ci/test-reborn-changed-coverage.sh)
- [scripts/ci/test-reborn-coverage-ratchet-cases.sh](scripts/ci/test-reborn-coverage-ratchet-cases.sh)
- [scripts/ci/test-reborn-coverage.sh](scripts/ci/test-reborn-coverage.sh)
- [scripts/ci/test_integration_test_inventory.py](scripts/ci/test_integration_test_inventory.py)
- [scripts/ci/test_reborn_changed_coverage.py](scripts/ci/test_reborn_changed_coverage.py)
- [scripts/ci/test_reborn_pr_test_plan.py](scripts/ci/test_reborn_pr_test_plan.py)
- [scripts/ci/test_ws12_workflow_contracts.py](scripts/ci/test_ws12_workflow_contracts.py)
- [scripts/ci/ws12_workflow_contracts.py](scripts/ci/ws12_workflow_contracts.py)
- [scripts/commit-msg-regression.sh](scripts/commit-msg-regression.sh)
- [scripts/dev-setup.sh](scripts/dev-setup.sh)
- [scripts/mutation-audit.sh](scripts/mutation-audit.sh)
- [scripts/mutation-verify-fix.sh](scripts/mutation-verify-fix.sh)
- [scripts/test-mutation-audit.sh](scripts/test-mutation-audit.sh)
- [skills/review-checklist/SKILL.md](skills/review-checklist/SKILL.md)
- [test-tools/ascii-renderer/wasm-src/src/lib.rs](test-tools/ascii-renderer/wasm-src/src/lib.rs)
- [test-tools/hacker-news/wasm-src/src/lib.rs](test-tools/hacker-news/wasm-src/src/lib.rs)
- [test-tools/market-data/wasm-src/src/lib.rs](test-tools/market-data/wasm-src/src/lib.rs)
- [tests/e2e/journey_cases.py](tests/e2e/journey_cases.py)
- [tests/e2e/journey_types.py](tests/e2e/journey_types.py)
- [tests/e2e/mock_llm_trace.py](tests/e2e/mock_llm_trace.py)
- [tests/e2e/provider_journey_github.py](tests/e2e/provider_journey_github.py)
- [tests/e2e/provider_journey_google.py](tests/e2e/provider_journey_google.py)
- [tests/e2e/provider_journey_slack.py](tests/e2e/provider_journey_slack.py)
- [tests/e2e/provider_journey_trace.py](tests/e2e/provider_journey_trace.py)
- [tests/e2e/scenarios/test_journey_coverage.py](tests/e2e/scenarios/test_journey_coverage.py)
- [tests/integration/coverage-exemptions.toml](tests/integration/coverage-exemptions.toml)
- [tests/integration/coverage-floor.toml](tests/integration/coverage-floor.toml)

</details>



This page documents the continuous integration (CI) architecture, testing tiers, coverage ratchets, mutation audits, linting frameworks, and release pipelines governing the IronClaw codebase. It outlines the mechanics of GitHub Actions workflows, affected-area pull request planning, hermetic test suites, and quality gates that enforce correctness and security across all crate boundaries.

---

## 1. GitHub Actions Workflows and Tiered CI Architecture

The IronClaw repository enforces a tiered CI contract defined across several GitHub Actions workflows and documented in [.github/workflows/README.md:1-12](). Workflows are structured into clear execution tiers to separate fast author feedback from production gating, post-merge verification, and deep scheduled analyses.

| Tier | Event | Job Purpose |
|---|---|---|
| **PR Feedback** | `pull_request` | Fast, scoped signal for the author. Runs path-scoped subsets and slim matrices [.github/workflows/README.md:8](). |
| **Production Gate** | `merge_group` (merge queue) | Authoritative check for changes entering `main`. Runs affected deterministic suites and widens to exhaustive deterministic checks for global, topology, or unclassified changes [.github/workflows/README.md:9](). |
| **Post-Merge Confirm** | `push` to `main` | Runs exhaustive coverage, warms shared build caches, and feeds Codecov/canaries [.github/workflows/README.md:10](). |
| **Deep / Scheduled** | `schedule` (nightly) | Exhaustive suites too slow for the queue, including legacy matrix runs, full browser E2E, and stress scans [.github/workflows/README.md:11](). |

Build caches are partitioned into `reborn-hermetic` (managed inside hermetic test scripts with a stable toolchain, mold linker, and Cargo home) and `reborn-direct` (for host cargo operations such as sandbox Docker tests and merge-queue mutation gates) [.github/workflows/README.md:21-31]().

```mermaid
title "CI Tier Architecture and Event Dispatch"
graph TD
    PR["pull_request"] -->|"Affected-Area Plan"| Plan["reborn_pr_test_plan.py"]
    Plan -->|"\x7bhas_code, clippy_scope\x7d"| CodeStyle["code_style.yml"]
    Plan -->|"\x7bcrate_buckets, root_partitions\x7d"| RebornTests["reborn-tests.yml"]
    
    MG["merge_group"] -->|"Candidate Combined Diff"| QueuePlan["reborn_pr_test_plan.py"]
    QueuePlan -->|"\x7bCombined Closure\x7d"| ProductionGate["Production Gate"]
    
    Push["push (main)"] -->|"Exhaustive Run"| MainExhaustive["Exhaustive Coverage & Caches"]
    Nightly["schedule (Nightly)"] -->|"Deep Suite"| NightlyCi["nightly-deep-ci.yml"]

    subgraph "Code Entity Space"
      Plan
      CodeStyle
      RebornTests
      NightlyCi
    end
```
**Sources:** [.github/workflows/README.md:1-42](), [.github/workflows/reborn-tests.yml:80-96](), [.github/workflows/code_style.yml:38-51]()

---

## 2. Affected-Area PR Test Planning

To avoid running the entire test suite on every pull request while maintaining fail-safe guarantees, IronClaw uses an affected-area test planner implemented in [scripts/ci/reborn_pr_test_plan.py:1-20]() and supported by [scripts/ci/classify-test-scope.sh:1-29]().

### Crate Tree Discovery and Path Classification
The test planner computes a three-dot git diff between the PR branch and base commit [scripts/ci/reborn_pr_test_plan.py:120-135]() or merge group diff [scripts/ci/reborn_pr_test_plan.py:127-133](). It resolves changed workspace crates using `crate_tree` utilities [scripts/ci/reborn_pr_test_plan.py:31-37]() and classifies path semantics into categories such as `docs_only`, `has_core_code`, `has_legacy_tests`, and `has_reborn_tests` [scripts/ci/classify-test-scope.sh:25-28]().

```mermaid
title "Affected-Area Crate Selection Data Flow"
graph LR
    GitDiff["git diff --name-only"] --> Classifier["classify-test-scope.sh"]
    Classifier --> CrateTree["crate_tree.py"]
    CrateTree --> Inventory["reborn-canonical-packages.json"]
    Inventory --> Planner["reborn_pr_test_plan.py"]
    Planner -->|"\x7bCrate Buckets & Partitions\x7d"| CIWorkflow["reborn-tests.yml"]

    subgraph "Code Entity Space"
      Classifier
      CrateTree
      Planner
    end
```
**Sources:** [scripts/ci/reborn_pr_test_plan.py:1-55](), [scripts/ci/classify-test-scope.sh:1-93]()

### Planner Constraints and Caps
* **PR Crate Bucket Caps**: To limit GitHub Actions job matrix explosion while preserving coverage, PR crate changes are coalesced into at most `MAX_PR_CRATE_BUCKETS` (3) jobs [scripts/ci/reborn_pr_test_plan.py:77]().
* **Reverse Dependency Closure**: Manifest changes include the full transitive reverse workspace dependency closure on pull requests [.github/workflows/README.md:56]().
* **Fail-Closed Fallback**: Unclassified paths, workspace topology changes, or missing configuration files trigger an exhaustive fallback in merge queues [.github/workflows/README.md:33-39]().

Contract tests for the affected-area planner are defined in [scripts/ci/test_reborn_pr_test_plan.py:1-25]() and ensure that asset embeddings, build scripts, and doc-fact paths are correctly tracked.

**Sources:** [.github/workflows/README.md:56-90](), [scripts/ci/reborn_pr_test_plan.py:77-105](), [scripts/ci/test_reborn_pr_test_plan.py:1-40]()

---

## 3. Hermetic Deterministic Suite and Nextest Integration

All deterministic Reborn gates execute through a standardized runner: `scripts/ci/run-hermetic-deterministic-suite.sh` [.github/workflows/README.md:43-48](). This script enforces a pinned stable toolchain, `mold` linker, and clean Cargo home boundaries to eliminate ambient environmental drift.

### Nextest Execution and Profiles
Unit and integration tests across crate buckets utilize `cargo-nextest` configured via [.config/nextest.toml]() (referenced in [.github/workflows/README.md:100-104]()):
* **Workspace Partitioning**: Tests run via instrumented `cargo llvm-cov` invocations or fast uninstrumented nextest batches [.github/workflows/README.md:90-95]().
* **Serialization Locks**: Nextest groups serialize runtime binaries whose process locks are thread-local or modify on-disk global policies [.github/workflows/README.md:100-104]().

**Sources:** [.github/workflows/README.md:21-32, 90-104](), [scripts/ci/run-hermetic-deterministic-suite.sh:1-30]()

---

## 4. Coverage Ratchets, Floors, and Exemption Policies

Coverage enforcement is handled by `scripts/ci/reborn-coverage-ratchet.sh` [tests/integration/coverage-floor.toml:1-5]() which consumes merged LCOV reports against `tests/integration/coverage-floor.toml` [tests/integration/coverage-floor.toml:56-86]() during the coverage-report job [tests/integration/coverage-floor.yml]().

### Coverage Floor Configuration Schema
The floor configuration file [tests/integration/coverage-floor.toml:7-45]() defines global and per-crate enforcement thresholds:
```toml
[global]
enforce = true
floor_percent = 86.96
tolerance_percent = 0.5
captured_total_lines = 386885
captured_date = "2026-08-04"
captured_from = "4c841a4321dd2d62b695120c60e6fe6bd4ac5ebf"

[[crate]]
name = "ironclaw_turn_runner"
floor_percent = 82.53
tolerance_percent = 0.5
captured_total_lines = 11474
captured_date = "2026-08-04"
rationale = "shed model-gateway cluster and tool-disclosure to ironclaw_loop_host"
issue = "https://github.com/nearai/ironclaw/issues/6889"
```

* **Exemptions**: Whole-crate or path-level exemptions are maintained in `tests/integration/coverage-exemptions.toml` and are cross-checked against crate definitions to prevent conflicts [tests/integration/coverage-floor.toml:30-34]().
* **Ratchet Updates**: PRs that materially alter code denominators (either adding new modules or legitimate refactoring) must update `captured_total_lines` and `floor_percent` in the same pull request [tests/integration/coverage-floor.toml:47-54]().

**Sources:** [tests/integration/coverage-floor.toml:1-114]()

---

## 5. Mutation Audit and Critical Frontier Checks

To measure test suite robustness against subtle logic bugs, IronClaw executes automated mutation audits during nightly deep runs via [.github/workflows/nightly-deep-ci.yml:102-147]().

### Mutation Audit Pipeline
1. **Tooling**: Installs pinned `cargo-mutants` (version `27.1.0`) [.github/workflows/nightly-deep-ci.yml:111-112]().
2. **Guardrail Self-Test**: Runs `scripts/test-mutation-audit.sh` to verify mutation policies [.github/workflows/nightly-deep-ci.yml:113-114]().
3. **Targeted Auditing**: Invokes `scripts/mutation-audit.sh` against critical dispatch modules such as `ironclaw_capabilities` [.github/workflows/nightly-deep-ci.yml:115-138]() using directory resolution helpers:
   ```bash
   capabilities_dir="$(bash scripts/ci/crate-dir.sh ironclaw_capabilities)"
   scripts/mutation-audit.sh -p ironclaw_capabilities "${capabilities_dir}/src/dispatch.rs"
   ```
4. **Artifact Retention**: Uploads the resulting mutants triage queue (`target/nightly-mutation/mutants.out/`) as a workflow artifact retained for 14 days [.github/workflows/nightly-deep-ci.yml:139-146]().

**Sources:** [.github/workflows/nightly-deep-ci.yml:102-147](), [scripts/mutation-audit.sh:1-50]()

---

## 6. Lint, Quality Gates, PR Labeling, and Release Workflows

Quality gates enforce strict repository hygiene, contract synchronization, and PR compliance.

### Linting and Code Style Checks
The `Code Style` workflow [.github/workflows/code_style.yml:1-21]() uses change detection scripts (`scripts/ci/changed_workspace_packages.py`) [.github/workflows/code_style.yml:90-93]() to execute clippy checks scoped to affected packages [.github/workflows/code_style.yml:48-50](). It also runs the documentation publication boundary check (`scripts/ci/docs_publication_boundary.py`) to prevent dangling links or `.mintignore` violations [.github/workflows/README.md:85-95]().

### Regression Test Enforcement
The `Regression Test Check` workflow [.github/workflows/regression-test-check.yml:1-28]() evaluates whether pull requests include corresponding regression tests or valid reviewed exemptions [.github/workflows/regression-test-check.yml:98-119](). It compares the PR head against the base branch using `scripts/ci/regression-test-check.py` [.github/workflows/regression-test-check.yml:110-118]().

### Workflow Contracts (`ws12_workflow_contracts.py`)
To prevent silent disconnection of CI lanes, `scripts/ci/ws12_workflow_contracts.py` acts as an invariant guard [scripts/ci/ws12_workflow_contracts.py:1-35](). It asserts that all core workflows (`reborn-tests.yml`, `reborn-e2e.yml`, `nightly-deep-ci.yml`, `ironclaw-stress.yml`, `code_style.yml`, `platform-and-compat.yml`, and `ironclaw-release.yml`) contain required string markers, correct permissions, and valid runner bindings [scripts/ci/ws12_workflow_contracts.py:36-124]().

**Sources:** [.github/workflows/code_style.yml:1-51](), [.github/workflows/regression-test-check.yml:1-122](), [scripts/ci/ws12_workflow_contracts.py:1-124]()

---


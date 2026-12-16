<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page CI Pipelines and Test Selection · fetched 2026-11-16 -->

# CI Pipelines and Test Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci-task-matrix.json](.github/ci-task-matrix.json)
- [.github/scripts/tests/ci-plan.test.mjs](.github/scripts/tests/ci-plan.test.mjs)
- [.github/scripts/tests/ci-routing.test.mjs](.github/scripts/tests/ci-routing.test.mjs)
- [.github/scripts/tests/pr-dependency-cache.test.mjs](.github/scripts/tests/pr-dependency-cache.test.mjs)
- [.github/workflows/ci-incremental-qualification.yml](.github/workflows/ci-incremental-qualification.yml)
- [.github/workflows/ci-routing.yml](.github/workflows/ci-routing.yml)
- [.github/workflows/commitperclip-review.yml](.github/workflows/commitperclip-review.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/pr-trusted.yml](.github/workflows/pr-trusted.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/refresh-lockfile.yml](.github/workflows/refresh-lockfile.yml)
- [.github/workflows/release-smoke.yml](.github/workflows/release-smoke.yml)
- [doc/plans/chat-adapters/2026-09-04-chat-adapters-browser-e2e-runbook.md](doc/plans/chat-adapters/2026-09-04-chat-adapters-browser-e2e-runbook.md)
- [package.json](package.json)
- [packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs](packages/paperclip-runner/scripts/run-pr-vitest-lane.mjs)
- [packages/plugins/examples/plugin-authoring-smoke-example/package.json](packages/plugins/examples/plugin-authoring-smoke-example/package.json)
- [packages/plugins/examples/plugin-file-browser-example/package.json](packages/plugins/examples/plugin-file-browser-example/package.json)
- [packages/plugins/examples/plugin-hello-world-example/package.json](packages/plugins/examples/plugin-hello-world-example/package.json)
- [packages/plugins/examples/plugin-kitchen-sink-example/package.json](packages/plugins/examples/plugin-kitchen-sink-example/package.json)
- [packages/plugins/examples/plugin-orchestration-smoke-example/package.json](packages/plugins/examples/plugin-orchestration-smoke-example/package.json)
- [packages/plugins/plugin-llm-wiki/package.json](packages/plugins/plugin-llm-wiki/package.json)
- [packages/plugins/plugin-workspace-diff/package.json](packages/plugins/plugin-workspace-diff/package.json)
- [packages/plugins/sandbox-providers/daytona/pnpm-lock.yaml](packages/plugins/sandbox-providers/daytona/pnpm-lock.yaml)
- [packages/plugins/sdk/package.json](packages/plugins/sdk/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/__tests__/ci-typecheck-lane.test.mjs](scripts/__tests__/ci-typecheck-lane.test.mjs)
- [scripts/__tests__/e2e-shard.test.mjs](scripts/__tests__/e2e-shard.test.mjs)
- [scripts/__tests__/run-vitest-stable-shard.test.mjs](scripts/__tests__/run-vitest-stable-shard.test.mjs)
- [scripts/__tests__/runner-debug-crate-cache.test.mjs](scripts/__tests__/runner-debug-crate-cache.test.mjs)
- [scripts/__tests__/runner-release-crate-cache.test.mjs](scripts/__tests__/runner-release-crate-cache.test.mjs)
- [scripts/chat-shard-durations.json](scripts/chat-shard-durations.json)
- [scripts/ci-typecheck-lane.mjs](scripts/ci-typecheck-lane.mjs)
- [scripts/ci/pr-run-durations.mjs](scripts/ci/pr-run-durations.mjs)
- [scripts/ci/refresh-chat-shard-durations.mjs](scripts/ci/refresh-chat-shard-durations.mjs)
- [scripts/ci/refresh-test-durations.mjs](scripts/ci/refresh-test-durations.mjs)
- [scripts/ci/select-tests.mjs](scripts/ci/select-tests.mjs)
- [scripts/ci/test-selection-pr-timings.test.mjs](scripts/ci/test-selection-pr-timings.test.mjs)
- [scripts/ci/test-selection-regression.integration.test.mjs](scripts/ci/test-selection-regression.integration.test.mjs)
- [scripts/ci/test-selection.integration.test.mjs](scripts/ci/test-selection.integration.test.mjs)
- [scripts/ci/vitest-selection-graph.mjs](scripts/ci/vitest-selection-graph.mjs)
- [scripts/general-server-shard-durations.json](scripts/general-server-shard-durations.json)
- [scripts/run-typecheck-build-gaps.mjs](scripts/run-typecheck-build-gaps.mjs)
- [scripts/run-vitest-stable.mjs](scripts/run-vitest-stable.mjs)
- [scripts/runner-debug-crate-cache.mjs](scripts/runner-debug-crate-cache.mjs)
- [scripts/runner-release-crate-cache.mjs](scripts/runner-release-crate-cache.mjs)
- [scripts/test-line-shard.mjs](scripts/test-line-shard.mjs)
- [scripts/typecheck-sandbox-providers/pnpm-lock.yaml](scripts/typecheck-sandbox-providers/pnpm-lock.yaml)
- [scripts/typecheck-test-programs.mjs](scripts/typecheck-test-programs.mjs)
- [scripts/typecheck-test-programs.test.mjs](scripts/typecheck-test-programs.test.mjs)
- [server/scripts/reporting-lock-policy.test.mjs](server/scripts/reporting-lock-policy.test.mjs)
- [server/scripts/typecheck-layers.mjs](server/scripts/typecheck-layers.mjs)
- [server/scripts/typecheck-layers.test.mjs](server/scripts/typecheck-layers.test.mjs)
- [server/src/__tests__/vitest-chat-shards.test.ts](server/src/__tests__/vitest-chat-shards.test.ts)
- [tests/runner-e2e/prepare-report-lock.d.mts](tests/runner-e2e/prepare-report-lock.d.mts)
- [tests/runner-e2e/prepare-report-lock.mjs](tests/runner-e2e/prepare-report-lock.mjs)
- [tests/runner-e2e/prepare-report-lock.test.ts](tests/runner-e2e/prepare-report-lock.test.ts)
- [tests/runner-e2e/report-lock.json](tests/runner-e2e/report-lock.json)
- [tests/runner-e2e/report-lock.patch](tests/runner-e2e/report-lock.patch)
- [tests/runner-e2e/source-sdk-public-inputs.json](tests/runner-e2e/source-sdk-public-inputs.json)
- [turbo.json](turbo.json)
- [ui/package.json](ui/package.json)

</details>



This leaf page documents Paperclip's continuous integration (CI) architecture, workflow routing, test selection heuristics, sharding mechanisms, typecheck validation layers, and lockfile/report-lock security policies that govern paid and trusted pipeline runs.

---

## 1. CI Workflow Architecture and Routing

Paperclip uses a decoupled two-step GitHub Actions workflow pattern to prevent untrusted pull requests from altering execution definitions or gaining unauthorized credentials. 

The entry point is [/.github/workflows/pr.yml:1-19]() which listens to pull request events, checks label criteria (`profile-ci`, `full-ci`), and delegates execution to the immutable CODEOWNERS-protected reusable workflow [/.github/workflows/pr-trusted.yml:1-46](). Routing decisions, runner selections, and scope checks are pre-calculated by [/.github/workflows/ci-routing.yml]().

```mermaid
graph TD
    A["PR_Event"] -->|Trigger| B[".github/workflows/pr.yml"]
    B -->|Delegates| C[".github/workflows/ci-routing.yml"]
    C -->|Outputs Plan & Runner| D[".github/workflows/pr-trusted.yml"]
    D -->|Executes Job| E["gate"]
    D -->|Executes Job| F["test_selection"]
    D -->|Executes Job| G["policy"]
    
    subgraph "Execution Pipeline"
        E
        F
        G
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/.github/workflows/pr.yml:1-19](), [/.github/workflows/pr-trusted.yml:1-46]()

---

## 2. Test Selection, Sharding, and Timing

To optimize feedback loops on pull requests, Paperclip analyzes the source code diff to determine test eligibility, avoiding unnecessary full-matrix executions when changes are isolated.

### Source-Diff Eligibility and Selection
The script `[scripts/ci/select-tests.mjs]()` performs graph analysis on the PR diff. If eligible, it generates `.ci-test-selection/plan.json` and `.ci-test-selection/audit.json` [/.github/workflows/pr-trusted.yml:84-99](). 

### Vitest Sharding Mechanics
Test execution is managed centrally by `[scripts/run-vitest-stable.mjs]()`, which coordinates test groups, serial execution overrides, and distributed shards using pre-computed duration manifests:
- `[scripts/general-server-shard-durations.json]()`
- `[scripts/serialized-shard-durations.json]()`
- `[scripts/chat-shard-durations.json]()`

```mermaid
graph TD
    A["scripts/ci/select-tests.mjs"] -->|Generates Plan| B[".ci-test-selection/plan.json"]
    B -->|Consumed by| C["scripts/run-vitest-stable.mjs"]
    C -->|Loads Durations| D["general-server-shard-durations.json"]
    C -->|Partitions Suites| E["Serialized Lane"]
    C -->|Partitions Suites| F["General Shards"]
    C -->|Partitions Suites| G["Workspace Lanes"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

As defined in `[scripts/run-vitest-stable.mjs:49-76]`, route, routes, and authz test patterns (`routeTestPattern`) are isolated to the serialized execution lane to prevent database race conditions during concurrent HTTP assertions:
```typescript
const routeTestPattern = /[^/]*(?:route|routes|authz)[^/]*\.test\.ts$/;
```

**Sources:** [/.github/workflows/pr-trusted.yml:30-119](), [/scripts/run-vitest-stable.mjs:1-128]()

---

## 3. Quality Gates and Typecheck Lanes

Typecheck validation and static analysis occur across dedicated workflow steps and script wrappers to enforce strict workspace modularity:
- Workspace-level typechecking is driven by `[package.json:24]()` executing `pnpm -r typecheck`.
- Layer isolation checks are enforced via `[server/scripts/typecheck-layers.mjs]()`.
- CI typecheck verification lanes are managed by `[scripts/ci-typecheck-lane.mjs]()`.

```mermaid
graph TD
    A["pnpm_run_typecheck"] -->|Delegates to Workspace| B["server/scripts/typecheck-layers.mjs"]
    A -->|Delegates to CLI| C["scripts/ci-typecheck-lane.mjs"]
    B -->|Validates Imports| D["Layer Boundaries"]
    C -->|Verifies Programs| E["TypeScript Compiler API"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/package.json:22-25](), [/scripts/ci-typecheck-lane.mjs](), [/server/scripts/typecheck-layers.mjs]()

---

## 4. Lockfile and Report-Lock Policies

To guard paid pipeline runs, dependency integrity and lockfile modifications are heavily restricted. Untrusted pull requests cannot modify lockfile structures or mint unverified dependency hashes.

The background synchronization process is governed by [/.github/workflows/refresh-lockfile.yml:1-50](), which relies on strict environment gating (`lockfile-refresh`) restricted to the `master` branch. Dependency changes must align with the verification proofs recorded in `[tests/runner-e2e/report-lock.json:1-6]()` and patch files such as `[tests/runner-e2e/report-lock.patch:1-5]`.

```mermaid
graph TD
    A["Refresh_Lockfile_Workflow"] -->|Checks Environment| B["lockfile-refresh"]
    B -->|Validates Trusted Lock| C[".github/scripts/lockfile-trust.mjs"]
    C -->|Verifies Hashes| D["tests/runner-e2e/report-lock.json"]
    D -->|Gates Paid Runs| E["Pipeline Execution"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [/.github/workflows/refresh-lockfile.yml:1-50](), [/tests/runner-e2e/report-lock.json:1-6](), [/tests/runner-e2e/report-lock.patch:1-5]()

---

## 5. Where to Change It (Contribution Map)

| Responsibility | Owning Source File / Script | Key Regression Tests | Investigation Steps |
| :--- | :--- | :--- | :--- |
| **Workflow Routing** | [/.github/workflows/ci-routing.yml]() | [/.github/scripts/tests/ci-routing.test.mjs]() | Validate job outputs and matrix expressions against GitHub Actions syntax rules. |
| **Test Selection Rules** | [/scripts/ci/select-tests.mjs]() | [/scripts/ci/test-selection.integration.test.mjs]() | Inspect `.ci-test-selection/audit.json` to see why a test file was included or excluded. |
| **Shard Distribution** | [/scripts/run-vitest-stable.mjs]() | [/scripts/__tests__/run-vitest-stable-shard.test.mjs]() | Run with `--dry-run` flag to check file assignment across active shard indexes. |
| **Lockfile Policies** | [/.github/workflows/refresh-lockfile.yml]() | [/tests/runner-e2e/prepare-report-lock.mjs]() | Check git diff for unauthorized package changes outside permitted `LOCKFILES`. |

**Sources:** [/.github/workflows/ci-routing.yml](), [/scripts/ci/select-tests.mjs](), [/scripts/run-vitest-stable.mjs](), [/.github/workflows/refresh-lockfile.yml]()

---


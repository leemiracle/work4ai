<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page CI Workflows · fetched 2026-11-22 -->

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/precheck-jobs.yml](.github/workflows/precheck-jobs.yml)
- [.github/workflows/security-suite.yml](.github/workflows/security-suite.yml)

</details>



The continuous integration (CI) infrastructure for `TensorRT-Edge-LLM` ensures code quality, security compliance, and correct execution across supported hardware targets. The workflow architecture is structured around three primary YAML configuration files located in `.github/workflows/`:
- `security-suite.yml`: The mandatory security and workflow coordination gate.
- `ci.yml`: The general workflow entry point invoked after security checks pass.
- `precheck-jobs.yml`: The implementation container for pre-commit checks and formatting validations.

---

## 1. Security Suite and Workflow Entry Point (`security-suite.yml`)

The `.github/workflows/security-suite.yml` configuration serves as the fixed entry point for all pull requests and pushes [.github/workflows/security-suite.yml:16-27]. It enforces security policies by requiring static analysis and secret scanning before any functional build or test job can execute.

### Triggers and Concurrency

The workflow triggers under the following conditions:
- Pushes to the `main` branch [.github/workflows/security-suite.yml:23-25].
- Pull requests matching the pattern `pull-request/[0-9]+` [.github/workflows/security-suite.yml:26].
- Manual dispatches via `workflow_dispatch` [.github/workflows/security-suite.yml:27].

To optimize resource usage and prevent redundant runs on active pull requests, a concurrency group cancels in-progress jobs when a newer commit is pushed to the same reference [.github/workflows/security-suite.yml:31-33]:

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

### Security Suite and Downstream Gating

The `security-suite` job executes using NVIDIA's centralized security scanning workflows, enabling secret detection and static application security testing (SAST) across Python, C/C++, and GitHub Actions configurations [.github/workflows/security-suite.yml:36-52]. 

Once `security-suite` successfully concludes, it acts as a gate for two dependent jobs:
1. `ci`: Calls the reusable workflow defined in `ci.yml` [.github/workflows/security-suite.yml:54-59].
2. `internal-ci`: Conditionally triggers internal pipeline verification if enabled via repository variables [.github/workflows/security-suite.yml:60-67].

```mermaid
graph TD
    sub5["Security Suite Workflow [.github/workflows/security-suite.yml:20-27]"] --> secJob["Job: security-suite [.github/workflows/security-suite.yml:36-52]"]
    secJob -->|Success| ciJob["Job: ci [.github/workflows/security-suite.yml:54-59]"]
    secJob -->|Success| intJob["Job: internal-ci [.github/workflows/security-suite.yml:60-67]"]
    ciJob --> preJob["Job: prechecks [.github/workflows/ci.yml:28-32]"]

    style secJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style ciJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style intJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style preJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/security-suite.yml:1-117]()

---

## 2. General CI Entry Point (`ci.yml`)

The `.github/workflows/ci.yml` file acts as the modular coordinator for all functional CI checks [.github/workflows/ci.yml:16-18]. Designed as a reusable workflow (`workflow_call`), it decouples routine CI job definitions from security gating rules [.github/workflows/ci.yml:22-23].

It currently hosts the `prechecks` job, which delegates execution to `.github/workflows/precheck-jobs.yml` [.github/workflows/ci.yml:27-32]. Future test suites, build validations, and linters are aggregated under this workflow boundary.

Sources: [.github/workflows/ci.yml:1-32]()

---

## 3. Precheck Jobs and Pre-Commit Validation (`precheck-jobs.yml`)

The `.github/workflows/precheck-jobs.yml` workflow enforces code formatting, syntax correctness, and policy checks via `pre-commit` hooks. It runs on a dedicated AMD64 runner pool (`nv-cpu-general`) [.github/workflows/precheck-jobs.yml:12-16].

### Implementation and Execution Flow

The `pre_commit_checks` job follows a strict isolation and caching lifecycle:
1. **Workspace Checkout**: Checks out the repository without persisting credentials [.github/workflows/precheck-jobs.yml:20-22].
2. **Environment Setup**: Provisions Python `3.12` [.github/workflows/precheck-jobs.yml:23-25].
3. **Cache Restoration**: Restores cached pre-commit environments based on the hash of `.pre-commit-config.yaml` [.github/workflows/precheck-jobs.yml:26-29].
4. **Execution**: Creates an isolated virtual environment, installs `pre-commit`, and evaluates all files [.github/workflows/precheck-jobs.yml:30-36].

```mermaid
graph TD
    step1["actions/checkout [.github/workflows/precheck-jobs.yml:20-22]"] --> step2["actions/setup-python [.github/workflows/precheck-jobs.yml:23-25]"]
    step2 --> step3["actions/cache [.github/workflows/precheck-jobs.yml:26-29]"]
    step3 --> step4["Create venv & Install pre-commit [.github/workflows/precheck-jobs.yml:33-35]"]
    step4 --> step5["Run pre_commit run --all-files [.github/workflows/precheck-jobs.yml:36]"]

    style step1 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step2 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step3 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step4 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step5 fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/precheck-jobs.yml:1-36]()

---

## 4. Internal CI Integration

When `vars.EDGE_LLM_INTERNAL_CI_ENABLED` is set to `true` for pull requests originating within the repository, the `internal-ci` job polls GitHub commit statuses to synchronize with secondary GitLab testing pipelines [.github/workflows/security-suite.yml:61-71].

### Polling Mechanism

The `Wait for internal CI` step uses `@actions/github-script` to inspect commit statuses via `github.rest.repos.listCommitStatusesForRef` [.github/workflows/security-suite.yml:73-86]. It verifies trusted creator IDs (`trustedCreatorId = 10716935`) and matches run identifiers against `GITHUB_RUN_ID` and `GITHUB_RUN_ATTEMPT` [.github/workflows/security-suite.yml:78-97].

```mermaid
graph TD
    poll["github.paginate(listCommitStatusesForRef) [.github/workflows/security-suite.yml:82]"] --> check{Status Match?}
    check -->|No Match| wait["setTimeout(15000ms) [.github/workflows/security-suite.yml:116]"] --> poll
    check -->|Match Success| success["Report Success & Complete [.github/workflows/security-suite.yml:103-108]"]
    check -->|Match Failure| fail["Throw Error & Fail Run [.github/workflows/security-suite.yml:109-114]"]

    style poll fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style check fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style wait fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style success fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style fail fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/security-suite.yml:61-117]()

---


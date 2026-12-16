<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · extra page GitHub Actions Workflows · fetched 2026-11-19 -->

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/labeler.yaml](.github/labeler.yaml)
- [.github/workflows/auto_pr_review.yaml](.github/workflows/auto_pr_review.yaml)
- [.github/workflows/diff_report.yaml](.github/workflows/diff_report.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/jenkins-pr-trigger.yaml](.github/workflows/jenkins-pr-trigger.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/repo-maintenance.yaml](.github/workflows/repo-maintenance.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/ui_preview.yaml](.github/workflows/ui_preview.yaml)
- [docs/README.md](docs/README.md)
- [docs/assets/comma-logo.png](docs/assets/comma-logo.png)

</details>



## Purpose and Scope

This document details the GitHub Actions workflows used for automated repository maintenance, testing, and release management in openpilot. These workflows handle translation updates, dependency management, release builds, documentation publishing, visual UI previews, pull request triage, and Jenkins hardware-in-the-loop (HIL) triggering. While hardware-based testing on physical devices is managed by Jenkins (see [Jenkins Device Testing]()), GitHub Actions provides the primary CI/CD entry point for lightweight validation, static analysis, and repository health.

Sources: [.github/workflows/tests.yaml:1-9](), [.github/workflows/ui_preview.yaml:1-14](), [.github/workflows/repo-maintenance.yaml:1-8]()

## Workflow Overview & Orchestration

The openpilot repository utilizes several primary GitHub Actions workflows triggered by schedules, repository events (`push`, `pull_request`, `issue_comment`), or manual dispatch (`workflow_dispatch`).

Title: Workflow Orchestration and Event Triggers
```mermaid
graph TB
    subgraph "Triggers"
        SCHEDULE["SCHEDULED_CRON<br/>(.github/workflows/repo-maintenance.yaml)"]
        PR_EVENT["PULL_REQUEST_EVENT<br/>(.github/workflows/tests.yaml)"]
        PUSH_EVENT["PUSH_MASTER<br/>(.github/workflows/release.yaml)"]
    end
    
    subgraph "GitHub Actions Workflows"
        TESTS["tests.yaml<br/>CI Validation"]
        UI_PREVIEW["ui_preview.yaml<br/>Visual Diff"]
        REPO_MAINT["repo-maintenance.yaml<br/>Maint & Packages"]
        RELEASE["release.yaml<br/>Nightly Build"]
        DOCS["docs.yaml<br/>Documentation"]
    end
    
    subgraph "Code Entities / Outputs"
        UNIT_TESTS["unit_tests<br/>(tools/op.sh test)"]
        PROCESS_REPLAY["process_replay<br/>(test_processes.py)"]
        PR_COMMENT["PR UI Diff Report<br/>(diff_report.yaml)"]
        UPDATE_PRS["auto-package-updates<br/>(repo-maintenance.yaml)"]
        NIGHTLY_BR["__nightly branch<br/>(build_stripped.sh)"]
        DOCS_SITE["docs.comma.ai<br/>(docs.yaml)"]
    end
    
    PR_EVENT --> TESTS
    PR_EVENT --> UI_PREVIEW
    PUSH_EVENT --> TESTS
    PUSH_EVENT --> RELEASE
    PUSH_EVENT --> DOCS
    
    SCHEDULE --> REPO_MAINT
    SCHEDULE --> RELEASE
    
    TESTS --> UNIT_TESTS
    TESTS --> PROCESS_REPLAY
    UI_PREVIEW --> PR_COMMENT
    REPO_MAINT --> UPDATE_PRS
    RELEASE --> NIGHTLY_BR
    DOCS --> DOCS_SITE
```

Sources: [.github/workflows/tests.yaml:1-9](), [.github/workflows/ui_preview.yaml:1-14](), [.github/workflows/repo-maintenance.yaml:1-8](), [.github/workflows/release.yaml:1-5](), [.github/workflows/docs.yaml:1-8]()

## Core CI Validation (`tests.yaml`)

The `tests.yaml` workflow is the primary gatekeeper for code quality. It utilizes a matrix of jobs running on both standard GitHub runners and specialized high-performance runners (e.g., `namespace-profile-amd64-8x16`) [.github/workflows/tests.yaml:30-35]().

### Key Jobs and Implementation

| Job Name | Implementation | Purpose |
| :--- | :--- | :--- |
| `static_analysis` | Calls `scripts/lint/lint.sh` | Runs ruff, codespell, and static checks [.github/workflows/tests.yaml:79-92]() |
| `unit_tests` | Runs `tools/op.sh test` | Executes the core test suite with `RAYLIB_BACKEND: headless` [.github/workflows/tests.yaml:94-111]() |
| `process_replay` | Runs `test_processes.py` | Deterministic regression testing of core daemons [.github/workflows/tests.yaml:113-129]() |
| `build_release` | Runs `build_stripped.sh` | Validates that the release-ready code compiles via `build.py` [.github/workflows/tests.yaml:28-56]() |
| `build_mac` | Runs `scons` on macOS | Ensures cross-platform build compatibility [.github/workflows/tests.yaml:66-77]() |

### Process Replay and Comparison Logic
The `process_replay` job compares current process outputs against reference logs. If changes are detected, it writes diff logs and uploads artifacts [.github/workflows/tests.yaml:130-149](). The comparison logic is executed via `openpilot/selfdrive/test/process_replay/test_processes.py` [.github/workflows/tests.yaml:129]().

For pushes to `master`, the workflow automatically updates reference data in the `ci-artifacts` repository's `process-replay` branch by copying `.zst` files from `fakedata/` [.github/workflows/tests.yaml:150-175]().

Sources: [.github/workflows/tests.yaml:1-176]()

## Visual Regression and Diff Reports (`ui_preview.yaml`, `diff_report.yaml`)

The `ui_preview.yaml` and `diff_report.yaml` workflows provide visual feedback and automated comment reporting on UI changes and process replay differences.

Title: UI Preview and Diff Reporting Pipeline
```mermaid
graph TD
    subgraph "Triggers"
        PR_TARGET["pull_request_target<br/>(ui_preview.yaml)"]
        PR_DIFF["pull_request_target<br/>(diff_report.yaml)"]
    end
    
    subgraph "Code Entities"
        WAIT_CHECK["lewagon/wait-on-check-action"]
        DIFF_PY["openpilot/selfdrive/ui/tests/diff/diff.py"]
        GH_API["gh api / workflow_runs"]
        COMMENT_PR["thollander/actions-comment-pull-request"]
    end
    
    PR_TARGET --> WAIT_CHECK
    WAIT_CHECK --> DIFF_PY
    DIFF_PY --> REPORT_GEN["Generate HTML/MP4 Report"]
    
    PR_DIFF --> GH_API
    GH_API --> DOWNLOAD_ARTIFACT["actions/download-artifact<br/>(diff_report_${{ github.event.number }})"]
    DOWNLOAD_ARTIFACT --> COMMENT_PR
```

The `ui_preview.yaml` workflow triggers on changes to UI-related paths [.github/workflows/ui_preview.yaml:10-13](). It uses `diff.py` to compare recorded UI sessions for variants defined in `VARIANTS`, specifically `mici` (`mici_ui_replay`) and `big` (`tizi_ui_replay`) [.github/workflows/ui_preview.yaml:24, 119-122](). Reports are pushed to the `mici-raylib-ui-reports` branch of the `ci-artifacts` repo [.github/workflows/ui_preview.yaml:21, 154-164]().

Simultaneously, `diff_report.yaml` waits for the `tests.yaml` workflow to complete, retrieves the `process_replay` artifact, and comments the diff summary directly on the pull request [.github/workflows/diff_report.yaml:17-58]().

Sources: [.github/workflows/ui_preview.yaml:1-166](), [.github/workflows/diff_report.yaml:1-58]()

## Repository Maintenance and Package Updates (`repo-maintenance.yaml`)

This workflow runs weekly via cron schedule (`0 14 * * 1`) or manual dispatch to automate housekeeping tasks [.github/workflows/repo-maintenance.yaml:4-8]().

### Package and Submodule Management
The `package_updates` job performs the following:
1. **Dependency Lock:** Runs `uv lock --upgrade` to refresh Python dependencies [.github/workflows/repo-maintenance.yaml:29]().
2. **Submodule Bumping:** Executes `git submodule update --remote` [.github/workflows/repo-maintenance.yaml:52]().
3. **Car Docs:** Runs `python openpilot/selfdrive/car/docs.py` to update the supported vehicle list in `docs/CARS.md` [.github/workflows/repo-maintenance.yaml:55-57]().
4. **PR Generation:** Creates a comprehensive PR using `peter-evans/create-pull-request`, including a `uv pip tree` and `.venv` size report [.github/workflows/repo-maintenance.yaml:58-80]().

### Closed Branch Cleanup
The `cleanup_closed_branches` job iterates through closed pull requests and deletes the associated head branch if it exists within the `commaai/openpilot` repository [.github/workflows/repo-maintenance.yaml:82-128]().

Sources: [.github/workflows/repo-maintenance.yaml:1-128]()

## Release and Nightly Builds (`release.yaml`)

Every day at 9am UTC (or via manual dispatch), the `release` workflow builds stripped versions of openpilot [.github/workflows/release.yaml:3-5](). It waits for CI checks to pass on `master` [.github/workflows/release.yaml:21-29]() before running `tools/release/build_stripped.sh`:
- **Nightly Standard:** Builds with `BRANCH=__nightly` [.github/workflows/release.yaml:36]().
- **Chestnut Nightly:** Pulls LFS models and builds with `INCLUDE_BIG_MODEL=1 BRANCH=__nightly-chestnut` [.github/workflows/release.yaml:39-40]().

Sources: [.github/workflows/release.yaml:1-40]()

## Documentation and Site Publication (`docs.yaml`)

The `docs.yaml` workflow manages the public documentation site at `docs.comma.ai`. It uses `docs/README.md` tooling (`./tools/op.sh docs --build`) to generate the static site [.github/workflows/docs.yaml:35-39](), [.github/README.md:1-15](). On pushes to `master`, it pushes the built site to the `gh-pages` branch of the `commaai/openpilot-docs` repository [.github/workflows/docs.yaml:41-70]().

Sources: [.github/workflows/docs.yaml:1-70](), [docs/README.md:1-14]()

## PR Automation, Review, and Labeling (`auto_pr_review.yaml`, `.github/labeler.yaml`)

Handles initial PR triage and enforcement:
- **Labeling:** Uses `actions/labeler` with `.github/labeler.yaml` to categorize changes based on paths [.github/workflows/auto_pr_review.yaml:19-22](). For example, changes in `openpilot/selfdrive/car/**` or `opendbc_repo` trigger the `car` label [.github/labeler.yaml:5-8](), while changes in UI paths trigger `ui` [.github/labeler.yaml:13-15]().
- **Branch Enforcement:** Ensures PRs are targeted at branches other than `master` (i.e. PRs must target `master`), excluding commaai internal PRs [.github/workflows/auto_pr_review.yaml:25-35]().

Sources: [.github/workflows/auto_pr_review.yaml:1-35](), [.github/labeler.yaml:1-27]()

## Jenkins HIL Integration (`jenkins-pr-trigger.yaml`)

Manages the interface between GitHub issues/PR comments and Jenkins hardware-in-the-loop (HIL) testing:
- **Comment Scanning:** Scans pull request comments for the `trigger-jenkins` phrase [.github/workflows/jenkins-pr-trigger.yaml:53-70]().
- **Permission Check:** Verifies that the commenter has `write` or `admin` access to the repository [.github/workflows/jenkins-pr-trigger.yaml:62-70]().
- **Branch Creation:** If authorized, checks out the PR head and pushes it to a `tmp-jenkins-${{ github.event.issue.number }}` branch to trigger Jenkins testing [.github/workflows/jenkins-pr-trigger.yaml:73-86]().
- **Cleanup:** Periodically deletes stale `tmp-jenkins` and `__jenkins` branches older than 24 hours [.github/workflows/jenkins-pr-trigger.yaml:8-45]().

Sources: [.github/workflows/jenkins-pr-trigger.yaml:1-96]()

## Stale PR Management (`stale.yaml`)

This workflow runs daily via cron (`30 1 * * *`) to manage inactive PRs [.github/workflows/stale.yaml:3-4]():
- **Regular PRs:** Marked stale after 24 days of inactivity and closed 7 days later [.github/workflows/stale.yaml:8-9, 21-27]().
- **Draft PRs:** Given a 30-day threshold before being marked stale and closed after 7 additional days [.github/workflows/stale.yaml:10, 42-49]().
- **Exemptions:** PRs labeled with `ignore stale` or `needs testing` are exempt [.github/workflows/stale.yaml:25, 46]().

Sources: [.github/workflows/stale.yaml:1-52]()

## Issue Templates (`.github/ISSUE_TEMPLATE/config.yml`)

The repository disables blank issues and provides direct contact links for community support, car bug reports (linking to `opendbc`), Discord access, and driving feedback [.github/ISSUE_TEMPLATE/config.yml:1-14]().

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-14]()

---


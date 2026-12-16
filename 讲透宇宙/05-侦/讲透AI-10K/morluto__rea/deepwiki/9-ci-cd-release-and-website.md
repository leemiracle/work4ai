<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 9 CI/CD, Release and Website · fetched 2026-11-19 -->

# CI/CD, Release and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci-timings.yml](.github/workflows/ci-timings.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-readiness.yml](.github/workflows/pr-readiness.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sqlite-runtime.yml](.github/workflows/sqlite-runtime.yml)
- [.nvmrc](.nvmrc)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [release-please-config.json](release-please-config.json)
- [scripts/ci/job-timings-batch.mjs](scripts/ci/job-timings-batch.mjs)
- [scripts/ci/job-timings.mjs](scripts/ci/job-timings.mjs)
- [scripts/ci/npm-release.d.mts](scripts/ci/npm-release.d.mts)
- [scripts/ci/npm-release.mjs](scripts/ci/npm-release.mjs)
- [scripts/ci/plan.mjs](scripts/ci/plan.mjs)
- [scripts/ci/pr-readiness.d.mts](scripts/ci/pr-readiness.d.mts)
- [scripts/ci/pr-readiness.mjs](scripts/ci/pr-readiness.mjs)
- [scripts/ci/release-recovery.mjs](scripts/ci/release-recovery.mjs)
- [scripts/ci/required.mjs](scripts/ci/required.mjs)
- [scripts/ci/scopes.mjs](scripts/ci/scopes.mjs)
- [scripts/ci/test-history.mjs](scripts/ci/test-history.mjs)
- [scripts/ci/test-report.mjs](scripts/ci/test-report.mjs)
- [scripts/ci/test-selection.d.mts](scripts/ci/test-selection.d.mts)
- [scripts/ci/test-selection.mjs](scripts/ci/test-selection.mjs)
- [scripts/ci/test-timing-reporter.mjs](scripts/ci/test-timing-reporter.mjs)
- [scripts/ci/verified-package.mjs](scripts/ci/verified-package.mjs)
- [scripts/lib/docs-facts.mjs](scripts/lib/docs-facts.mjs)
- [scripts/lib/release-checkpoint.mjs](scripts/lib/release-checkpoint.mjs)
- [scripts/release-npm-tag.mjs](scripts/release-npm-tag.mjs)
- [scripts/run-python-tests.py](scripts/run-python-tests.py)
- [scripts/verify-release-checkpoint.mjs](scripts/verify-release-checkpoint.mjs)
- [tests/boundary/filesystem/ciChangeScope.test.ts](tests/boundary/filesystem/ciChangeScope.test.ts)
- [tests/boundary/filesystem/ciJobTimingsBatch.test.ts](tests/boundary/filesystem/ciJobTimingsBatch.test.ts)
- [tests/boundary/filesystem/ciRequiredLanes.test.ts](tests/boundary/filesystem/ciRequiredLanes.test.ts)
- [tests/boundary/filesystem/ciTestHistory.test.ts](tests/boundary/filesystem/ciTestHistory.test.ts)
- [tests/boundary/filesystem/ciTestReports.test.ts](tests/boundary/filesystem/ciTestReports.test.ts)
- [tests/boundary/filesystem/ciVerifiedPackage.test.ts](tests/boundary/filesystem/ciVerifiedPackage.test.ts)
- [tests/boundary/filesystem/npmRelease.test.ts](tests/boundary/filesystem/npmRelease.test.ts)
- [tests/boundary/filesystem/prReadiness.test.ts](tests/boundary/filesystem/prReadiness.test.ts)
- [tests/boundary/filesystem/releaseCheckpoint.test.ts](tests/boundary/filesystem/releaseCheckpoint.test.ts)
- [tests/boundary/filesystem/releaseRecovery.test.ts](tests/boundary/filesystem/releaseRecovery.test.ts)
- [tests/boundary/filesystem/releaseWorkflow.test.ts](tests/boundary/filesystem/releaseWorkflow.test.ts)
- [tests/boundary/filesystem/staticTaskCache.test.ts](tests/boundary/filesystem/staticTaskCache.test.ts)
- [tests/conformance/releaseConfiguration.test.ts](tests/conformance/releaseConfiguration.test.ts)
- [tests/evaluation/ciTestSelection.test.ts](tests/evaluation/ciTestSelection.test.ts)
- [tests/process-global/curatedWindowsLane.test.ts](tests/process-global/curatedWindowsLane.test.ts)
- [tests/support/workflowGit.ts](tests/support/workflowGit.ts)
- [turbo.json](turbo.json)

</details>



This page provides a high-level overview of the repository automation pipelines, release tooling, and documentation infrastructure that ensure the quality and delivery of REA. REA utilizes GitHub Actions workflows [/.github/workflows/ci.yml:1-7](), Turborepo task caching, `release-please` versioning [/.github/workflows/release.yml:36-126](), and VitePress documentation (`docs/`) to manage development lifecycle tasks.

For detailed information, see the child pages:
- [CI Pipeline and Code Quality Gates](#9.1) — ci.yml job graph, turbo.json task caching, oxlint/knip/jscpd/scan-todos, husky hooks, module boundary checks.
- [Release Process](#9.2) — release-please config and manifest, conventional commits, CHANGELOG generation, npm publish, verify-published-package, README consistency.
- [Documentation Site and Website](#9.3) — docs/ VitePress site and guides, translated READMEs, website/public static site, prepare/verify website scripts and Pages workflows.

---

## CI Pipeline and Code Quality Gates

The Continuous Integration (CI) pipeline executes on every push and pull request to the `main` branch [/.github/workflows/ci.yml:4-7](). It classifies changes using `scripts/ci/plan.mjs` [scripts/ci/plan.mjs:1-10]() and executes targeted verification tasks managed by `turbo.json` [turbo.json:1-125]().

Static analysis leverages static tools and lint tasks configured in `package.json` such as `oxlint`, `knip`, `jscpd`, and source-todo scans [turbo.json:74-133](). For deep technical details on the job graph, test shards, static check reports, and module boundary checks, see [CI Pipeline and Code Quality Gates](#9.1).

Diagram: CI Pipeline and Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["ChangeClassification"] --> B["StaticAnalysisGates"]
      B --> C["ParallelTestShards"]
      C --> D["BuildAndConformanceVerification"]
    end

    subgraph "Code Entity Space"
      E["scripts/ci/plan.mjs"] --> F["turbo.json"]
      F --> G["vitest.config.ts"]
      G --> H[".github/workflows/ci.yml"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [/.github/workflows/ci.yml:33-110](), [turbo.json:1-125](), [scripts/ci/plan.mjs:1-10]()

---

## Release Process

REA automates version management and changelog generation using Google's `release-please` automation workflow combined with manifest tracking in `release-please-config.json` and release scripts like `scripts/release-proposal.mjs` [/.github/workflows/release.yml:36-120](), [scripts/release-proposal.mjs:1-50](). 

When pull requests merge into `main`, the release controller updates version fields, creates release tags, and triggers publication pipelines [/.github/workflows/release.yml:108-146](). For details on publishing packages to npm, verifying release checkpoints, and checking installed client binaries, see [Release Process](#9.2).

Diagram: Release Automation and Verification Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["ConventionalCommits"] --> B["ReleasePRGeneration"]
      B --> C["PackagePublication"]
      C --> D["PublishedCLIVerification"]
    end

    subgraph "Code Entity Space"
      E["release-please-config.json"] --> F[".github/workflows/release.yml"]
      F --> G["scripts/release-proposal.mjs"]
      G --> H["scripts/verify-release-checkpoint.mjs"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [/.github/workflows/release.yml:36-150](), [scripts/release-proposal.mjs:1-50]()

---

## Documentation Site and Website

REA maintains a VitePress-based documentation site inside `docs/` and static assets for marketing and guides under `website/` [turbo.json:143-177](). 

Documentation validation runs as part of CI checks to guarantee that API references, product catalog metadata, and guide files stay synchronized with core source contracts [turbo.json:143-177](), [scripts/ci/plan.mjs:1-10](). For details on the VitePress style guide, static asset generation, and Pages deployment workflows, see [Documentation Site and Website](#9.3).

Diagram: Documentation and Website Generation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["MarkdownSourceGuides"] --> B["VitePressSiteBuild"]
      B --> C["StaticWebsiteAssets"]
      C --> D["GitHubPagesDeployment"]
    end

    subgraph "Code Entity Space"
      E["docs/.vitepress/config.ts"] --> F["turbo.json"]
      F --> G["scripts/ci/plan.mjs"]
    end

    A --- E
    B --- F
    C --- G
    D --- G
```
Sources: [turbo.json:143-177](), [scripts/ci/plan.mjs:1-10]()

---


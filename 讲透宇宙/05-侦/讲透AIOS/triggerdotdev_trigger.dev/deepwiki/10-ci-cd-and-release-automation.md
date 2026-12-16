<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 10 CI/CD and Release Automation · fetched 2026-11-16 -->

# CI/CD and Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/changesets-pr.yml](.github/workflows/changesets-pr.yml)
- [.github/workflows/check-review-md.yml](.github/workflows/check-review-md.yml)
- [.github/workflows/claude-md-audit.yml](.github/workflows/claude-md-audit.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/e2e-webapp-auth-full.yml](.github/workflows/e2e-webapp-auth-full.yml)
- [.github/workflows/e2e-webapp.yml](.github/workflows/e2e-webapp.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sdk-compat.yml](.github/workflows/sdk-compat.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.github/workflows/unit-tests-internal.yml](.github/workflows/unit-tests-internal.yml)
- [.github/workflows/unit-tests-packages.yml](.github/workflows/unit-tests-packages.yml)
- [.github/workflows/unit-tests-webapp.yml](.github/workflows/unit-tests-webapp.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)

</details>



## Purpose and scope

This page provides a high-level overview of GitHub Actions automation for continuous integration, testing, and automated releases within the Trigger.dev monorepo. It details how reusable workflows coordinate test execution, type safety, changesets versioning, and code quality enforcement. For deep technical details on specific workflows, refer to the respective child pages: [CI/CD Pipeline](#10.1), [Release Workflow](#10.2), [Changesets Management](#10.3), [Docker Publishing Workflow](#10.4), and [Code Quality and Linting](#10.5).

Sources: [.github/workflows/unit-tests.yml:1-34](), [.github/workflows/release.yml:1-32]()

## CI/CD Pipeline

The integration pipeline delegates testing responsibilities to dedicated reusable workflows covering webapp unit tests [.github/workflows/unit-tests-webapp.yml:14-25](), package unit tests [.github/workflows/unit-tests-packages.yml:14-24](), internal package tests [.github/workflows/unit-tests-internal.yml:14-28](), End-to-End tests [.github/workflows/e2e.yml:1-24](), and static type validation [.github/workflows/typecheck.yml:1-11](). These workflows execute in sharded environments and configure Docker testcontainers where applicable. For orchestration and infrastructure details, see [CI/CD Pipeline](#10.1).

Title: "Reusable CI Test Workflows and Code Entities"

```mermaid
graph TD
    UnitTests[""unitTestsJob""] --> Webapp[""unit-tests-webapp.yml:14-25""]
    UnitTests --> Packages[""unit-tests-packages.yml:14-24""]
    UnitTests --> Internal[""unit-tests-internal.yml:14-28""]
    UnitTests --> WebappE2E[""e2e-webapp.yml:15-23""]
    Typecheck[""typecheck.yml:1-11""] --> TypecheckRun[""typecheck.yml:45-47 typecheck""]
    CliE2E[""e2e.yml:1-15""] --> CliTests[""e2e.yml:16-24 cli-v3""]
```

Sources: [.github/workflows/unit-tests.yml:1-34](), [.github/workflows/typecheck.yml:1-11](), [.github/workflows/e2e.yml:1-24](), [.github/workflows/unit-tests-webapp.yml:14-25](), [.github/workflows/unit-tests-packages.yml:14-24](), [.github/workflows/unit-tests-internal.yml:14-28]()

## Release Workflow

Automated releases are driven by `release.yml`, which triggers either upon merging the Changesets release pull request or via manual `workflow_dispatch` [.github/workflows/release.yml:4-27](). The release job configures Node.js, sets up npm with OIDC capabilities [.github/workflows/release.yml:96-100](), builds monorepo packages, and executes `changeset:release` [.github/workflows/release.yml:113-117](). Upon successful publication, it generates unified GitHub releases and tags container images [.github/workflows/release.yml:137-174](). For details on the complete lifecycle, see [Release Workflow](#10.2).

Title: "Changesets Release Flow and Workflow Entities"

```mermaid
graph TD
    ReleasePR[""release.yml:4-7 pull_request.closed""] --> ReleaseWorkflow[""release.yml:49-68 release""]
    Dispatch[""release.yml:8-27 workflow_dispatch""] --> ReleaseWorkflow
    ReleaseWorkflow --> Publish[""release.yml:113-117 changeset:release""]
    Publish --> Published{"published"}
    Published -->|"true"| GitHubRelease[""release.yml:137-171 gh release create""]
    Published -->|"true"| DockerTag[""release.yml:172-174 docker tag""]
```

Sources: [.github/workflows/release.yml:4-27](), [.github/workflows/release.yml:49-68](), [.github/workflows/release.yml:113-117](), [.github/workflows/release.yml:137-174]()

## Changesets Management

Changesets tracks monorepo package versions and automates changelog generation. The `changesets-pr.yml` workflow listens for modifications across package directories, lockfiles, and changeset configurations, running version increments to maintain the active release pull request [.github/workflows/changesets-pr.yml:3-12](). Because automated PR bots using `GITHUB_TOKEN` cannot trigger downstream workflow runs by design, the workflow automatically self-reports required check statuses [.github/workflows/changesets-pr.yml:77-99](). For server-changes tracking and versioning protocols, see [Changesets Management](#10.3).

Title: "Changesets PR to Release"

```mermaid
graph LR
    MainChanges[""packagesAndChangesets""] --> ChangesetsPR[""changesets-pr.yml:3-12""]
    ChangesetsPR --> Version[""changesets-pr.yml:45-49 changeset:version""]
    Version --> ReleasePR[""changesets-pr.yml:50-51 changeset-release/main""]
    ReleasePR --> Release[""release.yml:37-62 release.yml""]
```

Sources: [.github/workflows/changesets-pr.yml:3-12](), [.github/workflows/changesets-pr.yml:45-53](), [.github/workflows/release.yml:37-62](), [.github/workflows/changesets-pr.yml:77-99]()

## Docker Publishing Workflow

Publishing container images to container registries is handled via specialized publishing pipelines that incorporate security scans, build quality gates, multi-arch image assembly, and Helm chart releases. For complete documentation on container pipelines, see [Docker Publishing Workflow](#10.4).

Sources: [.github/workflows/release.yml:172-174]()

## Code Quality and Linting

Code quality enforcement includes strict TypeScript checking, export verifications via `typecheck.yml`, and custom code quality workflows [.github/workflows/typecheck.yml:45-51](). Additionally, the repository integrates AI-assisted audit workflows such as `claude-md-audit.yml` and `check-review-md.yml` to maintain architectural alignment and prevent documentation drift [.github/workflows/claude-md-audit.yml:1-12](), [.github/workflows/check-review-md.yml:1-10](). For information on custom oxlint plugins and the vouch system, see [Code Quality and Linting](#10.5).

Sources: [.github/workflows/typecheck.yml:45-51](), [.github/workflows/claude-md-audit.yml:1-12](), [.github/workflows/check-review-md.yml:1-10]()

---


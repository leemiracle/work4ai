<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-suite-priority.mjs](.github/scripts/ci-suite-priority.mjs)
- [.github/scripts/ci-technical-contracts.test.mjs](.github/scripts/ci-technical-contracts.test.mjs)
- [.github/scripts/ci-unit-node.test.mjs](.github/scripts/ci-unit-node.test.mjs)
- [.github/scripts/issue-refresh-router-workflow.test.mjs](.github/scripts/issue-refresh-router-workflow.test.mjs)
- [.github/scripts/merge-queue.test.mjs](.github/scripts/merge-queue.test.mjs)
- [.github/scripts/windows-suite.test.mjs](.github/scripts/windows-suite.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/ci-go-race.md](docs/ci-go-race.md)
- [docs/ci-macos.md](docs/ci-macos.md)

</details>



## Purpose and scope

This parent page summarizes how contribution workflow, project navigation, verification, releases, CI policy, and contributor guidance fit together. It is an overview; for details, see the linked child pages. Engram requires an issue-first workflow: changes begin with an approved issue before implementation [CONTRIBUTING.md:3-5]().  
Sources: [CONTRIBUTING.md:3-5]()

## Contribution workflow

The contribution path runs from finding or opening a canonical issue through maintainer investigation and approval, implementation, and PR review. New work requires an approved issue and an assignee before implementation; PRs link the issue and carry one `type:*` label [CONTRIBUTING.md:9-13](), [CONTRIBUTING.md:39-62](). See [CI/CD Pipelines and Policy Automation](#8.4) for automated policy checks and [Agent Skills and Contributor Playbooks](#8.5) for contributor guidance.

**Issue-to-PR workflow**

```mermaid
flowchart LR
    issue["Canonical issue"]
    investigate["Investigation and proportional approval"]
    implement["Implementation"]
    pr["Pull request linked with Closes #N or Refs #N"]
    label["One type:* label"]
    review["Review and merge"]
    issue --> investigate --> implement --> pr --> label --> review
```

Sources: [CONTRIBUTING.md:9-13](), [CONTRIBUTING.md:39-62]()

### Contribution concepts mapped to repository entities

The policy described in natural language is reflected in the repository’s contribution guide and CI workflow. The workflow is triggered for pull requests, merge groups, and pushes to `main` [CONTRIBUTING.md:9-13](), [.github/workflows/ci.yml:1-9](). See [CI/CD Pipelines and Policy Automation](#8.4) for the automation overview.

**Policy and automation entry points**

```mermaid
flowchart LR
    approved["Approved issue"]
    guide["CONTRIBUTING.md"]
    pullrequest["Pull request"]
    workflow[".github/workflows/ci.yml"]
    mergegroup["merge_group: checks_requested"]
    mainpush["push: main"]
    approved --> guide --> pullrequest
    pullrequest --> workflow
    mergegroup --> workflow
    mainpush --> workflow
```

Sources: [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:55-62](), [.github/workflows/ci.yml:1-9]()

## Project structure and development environment

Development work spans the Go codebase and agent/plugin-related tooling. This parent page does not attempt to enumerate packages or setup requirements; see [Project Structure](#8.1) for the codebase map and [Building and Testing](#8.2) for build and verification details.

**Contributor activity mapped to CI checks**

```mermaid
flowchart LR
    gochange["Go change"]
    gotests["go test ./..."]
    race["go test -race -timeout=20m ./..."]
    nodechange["Node or plugin change"]
    nodeci["Node 24 provisioned in CI"]
    gochange --> gotests
    gochange --> race
    nodechange --> nodeci
```

Sources: [.github/workflows/ci.yml:18-30](), [.github/workflows/ci.yml:118-120](), [.github/workflows/ci.yml:130-155]()

## Building and testing

CI is organized into multiple verification lanes. The supplied workflow defines a Go race-test job, while the CI contract tests also check that the unit-test job runs `go test ./...` and provisions Node.js 24 [ .github/workflows/ci.yml:18-30](), [.github/scripts/ci-unit-node.test.mjs:45-56](). For commands, test tags, platform suites, and other verification tools, see [Building and Testing](#8.2).

Sources: [.github/workflows/ci.yml:18-30](), [.github/workflows/ci.yml:118-120](), [.github/scripts/ci-unit-node.test.mjs:45-56]()

## Release process

Release-specific versioning, packaging, and publishing procedures are covered by [Release Process](#8.3). This overview keeps release instructions separate from contribution approval and CI policy.  
Sources: [CONTRIBUTING.md:3-5]()

## CI/CD and contributor guidance

CI and repository policy automation provide checks around changes, while contributor playbooks describe practices for working in the codebase. The workflow includes pull-request, merge-group, and `main`-push triggers [ .github/workflows/ci.yml:1-9](). See [CI/CD Pipelines and Policy Automation](#8.4) for workflow and policy details, and [Agent Skills and Contributor Playbooks](#8.5) for `skills/`, `AGENTS.md`, and maintainer guidance.  
Sources: [.github/workflows/ci.yml:1-9](), [CONTRIBUTING.md:9-13]()

## Child pages

- [Project Structure](#8.1) — Map `cmd/`, `internal/`, `plugin/`, `skills/`, `tools/`, `scripts/`, and codebase documentation.
- [Building and Testing](#8.2) — Build targets, generated files, test suites, platform coverage, and verification ratchets.
- [Release Process](#8.3) — Versioning, changelog, binary and image publishing, Pi npm releases, and release-candidate tooling.
- [CI/CD Pipelines and Policy Automation](#8.4) — GitHub Actions, merge queue, issue-first automation, labels, CI proof controls, and maintenance scanners.
- [Agent Skills and Contributor Playbooks](#8.5) — Contributor skills, architecture guardrails, `AGENTS.md`, and maintainer playbooks.

Sources: [CONTRIBUTING.md:9-13](), [.github/workflows/ci.yml:1-9]()

---


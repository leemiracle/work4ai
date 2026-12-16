<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 9 CI/CD and Release Process · fetched 2026-11-19 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/plugins/n8n/.claude-plugin/marketplace.json](.claude/plugins/n8n/.claude-plugin/marketplace.json)
- [.claude/plugins/n8n/.claude-plugin/plugin.json](.claude/plugins/n8n/.claude-plugin/plugin.json)
- [.github/actions/ci-filter/__tests__/ci-filter.test.ts](.github/actions/ci-filter/__tests__/ci-filter.test.ts)
- [.github/actions/ci-filter/action.yml](.github/actions/ci-filter/action.yml)
- [.github/actions/ci-filter/ci-filter.mjs](.github/actions/ci-filter/ci-filter.mjs)
- [.github/scripts/bump-versions.mjs](.github/scripts/bump-versions.mjs)
- [.github/scripts/bump-versions.test.mjs](.github/scripts/bump-versions.test.mjs)
- [.github/scripts/compute-backport-targets.mjs](.github/scripts/compute-backport-targets.mjs)
- [.github/scripts/compute-backport-targets.test.mjs](.github/scripts/compute-backport-targets.test.mjs)
- [.github/scripts/create-github-release.mjs](.github/scripts/create-github-release.mjs)
- [.github/scripts/detect-new-packages.mjs](.github/scripts/detect-new-packages.mjs)
- [.github/scripts/determine-release-candidate-branch-for-track.mjs](.github/scripts/determine-release-candidate-branch-for-track.mjs)
- [.github/scripts/determine-version-info.mjs](.github/scripts/determine-version-info.mjs)
- [.github/scripts/determine-version-info.test.mjs](.github/scripts/determine-version-info.test.mjs)
- [.github/scripts/ensure-provenance-fields.mjs](.github/scripts/ensure-provenance-fields.mjs)
- [.github/scripts/ensure-release-candidate-branches.mjs](.github/scripts/ensure-release-candidate-branches.mjs)
- [.github/scripts/ensure-release-candidate-branches.test.mjs](.github/scripts/ensure-release-candidate-branches.test.mjs)
- [.github/scripts/fixtures/mock-github-event-labeled.json](.github/scripts/fixtures/mock-github-event-labeled.json)
- [.github/scripts/fixtures/mock-github-event.json](.github/scripts/fixtures/mock-github-event.json)
- [.github/scripts/jsconfig.json](.github/scripts/jsconfig.json)
- [.github/scripts/pnpm-utils.mjs](.github/scripts/pnpm-utils.mjs)
- [.github/scripts/promote-backport-labels-on-minor.mjs](.github/scripts/promote-backport-labels-on-minor.mjs)
- [.github/scripts/promote-github-release.mjs](.github/scripts/promote-github-release.mjs)
- [.github/scripts/set-latest-for-monorepo-packages.mjs](.github/scripts/set-latest-for-monorepo-packages.mjs)
- [.github/scripts/set-latest-for-monorepo-packages.test.mjs](.github/scripts/set-latest-for-monorepo-packages.test.mjs)
- [.github/scripts/update-changelog.mjs](.github/scripts/update-changelog.mjs)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci-detect-new-packages.yml](.github/workflows/ci-detect-new-packages.yml)
- [.github/workflows/release-create-experiment.yml](.github/workflows/release-create-experiment.yml)
- [.github/workflows/release-create-github-releases.yml](.github/workflows/release-create-github-releases.yml)
- [.github/workflows/release-create-minor-pr.yml](.github/workflows/release-create-minor-pr.yml)
- [.github/workflows/release-create-patch-pr.yml](.github/workflows/release-create-patch-pr.yml)
- [.github/workflows/release-create-pr.yml](.github/workflows/release-create-pr.yml)
- [.github/workflows/release-merge-tag-to-branch.yml](.github/workflows/release-merge-tag-to-branch.yml)
- [.github/workflows/release-populate-cloud-with-releases.yml](.github/workflows/release-populate-cloud-with-releases.yml)
- [.github/workflows/release-promote-backport-labels.yml](.github/workflows/release-promote-backport-labels.yml)
- [.github/workflows/release-promote-github-release.yml](.github/workflows/release-promote-github-release.yml)
- [.github/workflows/release-publish-new-package.yml](.github/workflows/release-publish-new-package.yml)
- [.github/workflows/release-publish-post-release.yml](.github/workflows/release-publish-post-release.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/release-schedule-patch-prs.yml](.github/workflows/release-schedule-patch-prs.yml)
- [.github/workflows/release-set-stable-npm-packages-to-latest.yml](.github/workflows/release-set-stable-npm-packages-to-latest.yml)
- [.github/workflows/release-update-pointer-tag.yml](.github/workflows/release-update-pointer-tag.yml)
- [.github/workflows/release-version-release-notification.yml](.github/workflows/release-version-release-notification.yml)
- [.github/workflows/test-evals-ai-release.yml](.github/workflows/test-evals-ai-release.yml)
- [.github/workflows/test-evals-ai.yml](.github/workflows/test-evals-ai.yml)
- [.github/workflows/util-cleanup-abandoned-release-branches.yml](.github/workflows/util-cleanup-abandoned-release-branches.yml)
- [.github/workflows/util-determine-current-version.yml](.github/workflows/util-determine-current-version.yml)
- [.github/workflows/util-ensure-release-candidate-branches.yml](.github/workflows/util-ensure-release-candidate-branches.yml)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/cli/ci-metadata.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/cli/ci-metadata.ts)

</details>



This page provides a high-level overview of n8n's continuous integration, build orchestration, release pipeline, and container deployment architecture. The CI/CD system is orchestrated using GitHub Actions workflows, Turborepo (`Turbo`), pnpm workspaces, and custom management scripts to automate validation, versioning, publishing, and supply chain security.

As this is a PARENT page, this document summarizes each core sub-topic. For deep technical details, check the respective child pages linked below.

---

## 9.1 Build System and Monorepo Orchestration

The n8n repository is structured as a pnpm workspace monorepo where compilation and task coordination are managed by Turborepo (`Turbo`) [/.github/actions/setup-nodejs/action.yml:1-7](). Build caching across packages accelerates CI validation and local development cycles. 

The custom script `scripts/build-n8n.mjs` orchestrates clean output directories, frozen lockfile installations, parallel package compilation, and production pruning [scripts/build-n8n.mjs:1-189](). It prepares the distribution artifact by bundling backend modules, enriching SBOM data, and assembling a production-ready `compiled/` directory.

For detailed information on Turbo configuration, workspace dependency graphs, lint parity tooling, and script utilities, see [Build System and Monorepo Orchestration](#9.1).

Sources: [/.github/actions/setup-nodejs/action.yml:1-7](), [scripts/build-n8n.mjs:1-189]()

---

## 9.2 CI Workflows and Pull Request Validation

Pull request validation is driven by `ci-pull-requests.yml`, which implements selective execution using the custom `ci-filter` action [/.github/workflows/ci-pull-requests.yml:1-61](). This filter analyzes changed file paths against glob rules to trigger only relevant test matrices, avoiding redundant compute while ensuring robust verification.

The pipeline executes various validation checks including unit tests via Jest/Vitest [/.github/workflows/test-unit-reusable.yml:1-3](), static typechecking, linting, Playwright end-to-end tests [/.github/workflows/test-e2e-reusable.yml:1-3](), database integration suites [/.github/workflows/test-db-reusable.yml](), and Instance AI evaluations [/.github/workflows/test-evals-discovery.yml]().

For detailed documentation on the test matrix, required status checks, merge queue integration, and security scans, see [CI Workflows and Pull Request Validation](#9.2).

Sources: [/.github/workflows/ci-pull-requests.yml:1-61](), [/.github/workflows/test-unit-reusable.yml:1-3](), [/.github/workflows/test-e2e-reusable.yml:1-3](), [/.github/workflows/test-db-reusable.yml](), [/.github/workflows/test-evals-discovery.yml]()

---

## 9.3 Release Pipeline and Version Management

Release automation coordinates version bumping, changelog generation, and multi-track channel publishing. The `release-create-pr.yml` workflow invokes `bump-versions.mjs` to calculate semver updates based on specified release inputs (`major`, `minor`, `patch`, `experimental`, or `premajor`) [.github/workflows/release-create-pr.yml:1-142](), [.github/scripts/bump-versions.mjs]().

Multi-track strategies manage `stable`, `beta`, and `rc` channels via `release-publish.yml` [/.github/workflows/release-publish.yml:1-164](). Backporting is handled automatically via `.github/workflows/backport.yml`, which computes target branches and manages auxiliary pull requests [/.github/workflows/backport.yml:1-137]().

For deep dives into changelog generation, backport automation, master-to-3.x branch synchronization, and release candidate branching, see [Release Pipeline and Version Management](#9.3).

Sources: [/.github/workflows/release-create-pr.yml:1-142](), [.github/scripts/bump-versions.mjs](), [/.github/workflows/release-publish.yml:1-164](), [/.github/workflows/backport.yml:1-137]()

---

## 9.4 Docker Image Pipeline and Security Attestation

Container image production is managed by the `docker-build-push.yml` workflow alongside Dockerfiles configured for the main application [docker/images/n8n/Dockerfile:1-94](), standard runners [docker/images/runners/Dockerfile:1-153](), and distroless hardening [docker/images/runners/Dockerfile.distroless:1-146](). 

The pipeline supports multi-architecture builds (`amd64`, `arm64`), SLSA provenance generation, SBOM and VEX security attestations, and vulnerability scanning via Trivy.

For details on configuration parameters, benchmark images, and registry push routines, see [Docker Image Pipeline and Security Attestation](#9.4).

Sources: [docker/images/n8n/Dockerfile:1-94](), [docker/images/runners/Dockerfile:1-153](), [docker/images/runners/Dockerfile.distroless:1-146]()

---

## CI/CD Pipeline Architecture

```mermaid
graph TB
  subgraph PRValidation["PR Validation"]
    PR["Pull Request"] --> Filter["ci-filter.mjs"]
    Filter --> Build["install-and-build"]
    Filter --> Unit["unit-test"]
    Filter --> E2E["e2e-tests"]
  end

  subgraph ReleasePipeline["Release & Publishing Pipeline"]
    Merge["Merge to release/*"] --> PubWorkflow["release-publish.yml"]
    PubWorkflow --> NPM["Publish to NPM"]
    PubWorkflow --> Docker["docker-build-push.yml"]
    PubWorkflow --> GHRelease["Create GitHub Release"]
  end

  subgraph BuildEngine["Build Orchestration"]
    Turbo["Turborepo Cache"] --> BuildScript["scripts/build-n8n.mjs"]
  end

  PRValidation --> ReleasePipeline
  BuildEngine --> PubWorkflow
```

Sources: [/.github/workflows/ci-pull-requests.yml:1-61](), [/.github/workflows/release-publish.yml:1-164](), [scripts/build-n8n.mjs:1-189]()

---

## Child Pages

- [Build System and Monorepo Orchestration](#9.1)
- [CI Workflows and Pull Request Validation](#9.2)
- [Release Pipeline and Version Management](#9.3)
- [Docker Image Pipeline and Security Attestation](#9.4)

---


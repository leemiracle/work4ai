<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 13 CI/CD, PR Automation & Release · fetched 2026-11-16 -->

# CI/CD, PR Automation & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PLUGIN_PR_RULES.md](.github/PLUGIN_PR_RULES.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/plugin-pr-review-loop.yml](.github/workflows/plugin-pr-review-loop.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release-on-merge.yml](.github/workflows/release-on-merge.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cloud/mcp.mdx](docs/cloud/mcp.mdx)
- [docs/hub/setup.mdx](docs/hub/setup.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/pr-review-bot.md](docs/pr-review-bot.md)
- [greptile.json](greptile.json)
- [packages/corsair/tsconfig.json](packages/corsair/tsconfig.json)
- [scripts/npm-publish-errors.mjs](scripts/npm-publish-errors.mjs)
- [scripts/npm-publish-errors.test.mjs](scripts/npm-publish-errors.test.mjs)
- [scripts/pr-review/gate-main.ts](scripts/pr-review/gate-main.ts)
- [scripts/pr-review/gate.test.ts](scripts/pr-review/gate.test.ts)
- [scripts/pr-review/gate.ts](scripts/pr-review/gate.ts)
- [scripts/pr-review/loop-main.ts](scripts/pr-review/loop-main.ts)
- [scripts/pr-review/loop.test.ts](scripts/pr-review/loop.test.ts)
- [scripts/pr-review/loop.ts](scripts/pr-review/loop.ts)
- [scripts/pr-review/package-shards.test.ts](scripts/pr-review/package-shards.test.ts)
- [scripts/pr-review/package-shards.ts](scripts/pr-review/package-shards.ts)
- [scripts/pr-review/parse-greptile.test.ts](scripts/pr-review/parse-greptile.test.ts)
- [scripts/pr-review/pr-scope-main.ts](scripts/pr-review/pr-scope-main.ts)
- [scripts/pr-review/pr-scope.test.ts](scripts/pr-review/pr-scope.test.ts)
- [scripts/pr-review/pr-scope.ts](scripts/pr-review/pr-scope.ts)
- [scripts/pr-review/tsconfig.json](scripts/pr-review/tsconfig.json)
- [scripts/publish-changed.mjs](scripts/publish-changed.mjs)
- [scripts/publish-order.mjs](scripts/publish-order.mjs)
- [scripts/publish-order.test.mjs](scripts/publish-order.test.mjs)
- [scripts/release-changelog.mjs](scripts/release-changelog.mjs)
- [scripts/release-changelog.test.mjs](scripts/release-changelog.test.mjs)
- [scripts/release-on-merge.mjs](scripts/release-on-merge.mjs)
- [scripts/release-on-merge.test.mjs](scripts/release-on-merge.test.mjs)
- [scripts/typecheck-test-files.ts](scripts/typecheck-test-files.ts)
- [skills/corsair/SKILL.md](skills/corsair/SKILL.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.json](tsconfig.json)

</details>



This page provides an overview of Corsair's GitHub Actions automation, pull request quality gates, review loops, and automated release-on-merge pipelines. Corsair manages a large monorepo spanning core packages, studio tooling, and over 400 plugin packages [CONTRIBUTING.md:104-111](). To maintain strict quality control across community and core contributions, automation workflows handle validation, scope classification, automated review orchestration, and selective publishing to the npm registry.

For deep technical details, refer to the child pages:
- [PR Checks, Plugin Gate & Review Loop](#13.1)
- [Release-on-Merge & npm Publishing](#13.2)

---

## PR Automation & Quality Gates

Pull requests entering the repository are evaluated by deterministic checks defined in workflow configurations and review scripts. The PR lifecycle is managed via `.github/workflows/pr-checks.yml` [.github/workflows/pr-checks.yml:1-12]() and `.github/workflows/plugin-pr-review-loop.yml` [.github/workflows/plugin-pr-review-loop.yml:1-15](), enforcing rules ranging from file scope confinement to test assertion thresholds.

### PR Validation and Gate Architecture

The following diagram maps natural language PR validation concepts to their corresponding code entities in the repository.

Diagram: PR Validation Mapping
```mermaid
graph TD
    "Pull Request Event" -->|"Triggers workflow"| PRChecks[".github/workflows/pr-checks.yml"]
    PRChecks -->|"Runs plugin-gate job"| GateMain["scripts/pr-review/gate-main.ts"]
    GateMain -->|"Executes rule validations"| GateLogic["scripts/pr-review/gate.ts"]
    PRChecks -->|"Classifies scope lanes"| ScopeMain["scripts/pr-review/pr-scope-main.ts"]
    ReviewEvent["Review / Comment"] -->|"Triggers review loop"| ReviewWorkflow[".github/workflows/plugin-pr-review-loop.yml"]
    ReviewWorkflow -->|"Runs triage script"| LoopMain["scripts/pr-review/loop-main.ts"]
    LoopMain -->|"Parses Greptile findings"| ParseFindings["scripts/pr-review/parse-greptile.ts"]
```

Sources: [.github/workflows/pr-checks.yml:18-66](), [.github/workflows/plugin-pr-review-loop.yml:21-44](), [scripts/pr-review/gate.ts:1-209](), [scripts/pr-review/loop-main.ts:1-45]()

For detailed documentation on rule sets (R1–R7), package sharding, Greptile parsing, and review loop triage, see [PR Checks, Plugin Gate & Review Loop](#13.1).

---

## Release-on-Merge & npm Publishing

When changes are merged into the main branch, Corsair automates version bumping and package deployment. Rather than manually bumping versions, the system inspects shipped path changes via `scripts/release-on-merge.mjs` [scripts/release-on-merge.mjs:1-19]() and coordinates deployments through `.github/workflows/deploy.yml` [.github/workflows/deploy.yml:1-21]().

### Release and Publish Flow

The following diagram maps release and publishing workflows to their respective underlying script implementations.

Diagram: Release and Publish Mapping
```mermaid
graph TD
    "Push to Main" -->|"Triggers deployment"| DeployWorkflow[".github/workflows/deploy.yml"]
    DeployWorkflow -->|"Executes change publishing"| PublishChanged["scripts/publish-changed.mjs"]
    PublishChanged -->|"Determines publish order"| PublishOrder["scripts/publish-order.mjs"]
    PublishChanged -->|"Handles registry errors"| PublishErrors["scripts/npm-publish-errors.mjs"]
    DeployWorkflow -->|"Triggers post-publish release"| ReleaseOnMergeWorkflow["release-on-merge.yml"]
    ReleaseOnMergeWorkflow -->|"Computes version plan"| ReleaseOnMergeScript["scripts/release-on-merge.mjs"]
    ReleaseOnMergeScript -->|"Generates changelogs"| ReleaseChangelog["scripts/release-changelog.mjs"]
```

Sources: [.github/workflows/deploy.yml:1-65](), [scripts/release-on-merge.mjs:1-23]()

For details on plan generation, shipped-path detection, workspace dependency handling, and provenance publishing of `@corsair-dev/*` packages, see [Release-on-Merge & npm Publishing](#13.2).

---


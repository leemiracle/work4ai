<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 7 Engineering Workflow & Tooling · fetched 2026-11-13 -->

# Engineering Workflow & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [package.json](package.json)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



This section offers a high-level overview of the engineering workflow and tooling that supports development, maintenance, and contribution in the dsh-web repository. It outlines the key areas of automation such as Continuous Integration (CI), release processes, verification scripts, contribution guidelines, and the agent note system that codifies knowledge and collaboration.

Detailed, technical specifics for each aspect are covered in child pages linked herein. This page serves to orient contributors and maintainers with how these pieces fit together in the big picture.

---

## Purpose and Scope

The dsh-web repository is a monorepo containing DeepSeek Harness (DSH) Web GUI plugins, skins, the marketplace, and the desktop wrapper. It operates with a carefully orchestrated set of automation and scripts to enforce quality, consistency, and maintainability. The engineering workflow is designed to uphold repository rules, automate PR review and testing, manage releases, and facilitate community contributions.

This parent page introduces these core subsystems. For detailed technical and operational instructions, please refer to the corresponding child pages:

- [CI/CD & Release Pipeline](#7.1)
- [Verification Scripts & Testing](#7.2)
- [Contribution, PR Review & Issue Automation](#7.3)
- [Agent Notes & Skills (.agents/)](#7.4)

---

## CI/CD & Release Pipeline

The repository uses GitHub Actions workflows to automate builds, tests, and releases ensuring every change meets quality gates before integration.

- **CI workflow** runs on pushes and PR updates, executing a sequence of steps: installs dependencies with `pnpm install`, performs type checking, runs various package and shared checks (`skin-center:check`, `community:check`, `aggregate:check`), builds, tests, script tests, documentation checks, and more.
- **Release workflow** triggers on semantic version tags (e.g. `vX.Y.Z`) to publish packages. Version consistency across packages is verified before release.
- The marketplace deployment uses a special `deploy-market.yml` workflow alongside scripts to build and deploy its static assets and worker backend.
- Scripts verify registry and version metadata and verify rollout is consistent and safe.
- SDK cohort upgrades synchronize version constraints and compatibility across the whole monorepo.

All build and release orchestration is configured declaratively in `.github/workflows/ci.yml`, `.github/workflows/release.yml`, and `.github/workflows/deploy-market.yml`, complemented by npm scripts (e.g. `market:build`, `deploy:market`) and node scripts like `scripts/verify-version.mjs`.

```mermaid
flowchart TB
  subgraph GitHub Actions
    CI[CI Workflow (ci.yml)]
    Release[Release Workflow (release.yml)]
    DeployMarket[Marketplace Deploy (deploy-market.yml)]
  end
  subgraph Local Scripts
    VerifyVersion[verify-version.mjs]
    MarketBuild[market-build script]
    DeployScript[deploy-market script]
  end

  PRs -->|Trigger| CI
  Tags(vX.Y.Z) -->|Trigger| Release
  Release -->|Invoke| VerifyVersion
  Release -->|Trigger| DeployMarket

  MarketBuild -->|Produce artifacts| DeployScript
  DeployMarket -->|Deploy artifacts| DeployScript

```

**Sources:**  
- `.github/workflows/ci.yml` (configuration inferred from ci check steps in `scripts/pr-review.mjs` lines 139-150)  
- `.github/workflows/release.yml` (triggered on version tag, `scripts/verify-version.mjs` usage described in [CONTRIBUTING.md:174-176]())  
- `scripts/deploy-market` and `market:build` in `package.json` scripts [package.json:42-44]()  
- `scripts/pr-review.mjs` (build step sequence) [scripts/pr-review.mjs:139-150]()

---

## Verification Scripts & Testing

Verification and testing are integral to maintaining code quality and documentation consistency.

- **Verification scripts** include linters and auditors such as `verify-docs.mjs`, `i18n-audit.mjs` for localization key consistency and CJK text detection, `runtime-deps-check.mjs` to detect runtime dependency issues, and `inject-contract` checks.
- **End-to-end testing** is supported with `e2e-mount.sh` script to validate mounting and integration scenarios.
- **Unit and integration tests** use vitest suites with shared helpers for cross-package validation.
- Continuous integration runs these checks as mandatory gates before allowing merges.
- These scripts are also runnable locally via npm scripts (`pnpm docs:check`, `pnpm i18n:check`, `pnpm test`, `pnpm test:scripts`, `pnpm test:mount`).

```mermaid
graph LR
  Changes --> VerifyDocs[verify-docs.mjs]
  Changes --> I18nCheck[i18n-audit.mjs]
  Changes --> RuntimeDepsCheck[runtime-deps-check.mjs]
  Changes --> InjectContract[inject-contract]
  Changes --> E2ETest[e2e-mount.sh]
  Changes --> UnitTest[vitest suites]

  VerifyDocs --> CI[CI Gate]
  I18nCheck --> CI
  RuntimeDepsCheck --> CI
  InjectContract --> CI
  E2ETest --> CI
  UnitTest --> CI
```

**Sources:**  
- Scripts mentioned in `package.json` under scripts section [package.json:31-44]()  
- Script usage references in `docs/development.md` [docs/development.md:23-62]()  
- `scripts/pr-review.mjs` mentioning test and docs checks in build steps [scripts/pr-review.mjs:139-150]()

---

## Contribution, PR Review & Issue Automation

The repository strictly controls contribution flows to maintain quality and structure.

- **PR scope is limited** to four content categories only: plugin application (community plugins), skin addition, pet addition, and agent preset addition. Other code changes such as bug fixes or feature enhancements require prior issue discussion and are not accepted as direct PRs.
- **PR template** enforces filling sections with a summary, affected packages, PR categories and types, local validation evidence, AI coding disclosure, codebase synchronization confirmation, and visual fix evidence if applicable.
- **PR review automation** via the `pr-review.mjs` script performs offline multi-PR reviews:
  - Enforces commit message format (Conventional Commits without emoji),
  - Checks PR size limits (max added/deleted lines),
  - Blocks forbidden paths (node_modules, keys),
  - Detects secrets, emoji,
  - Validates PR template completeness,
  - Runs build sequences in ephemeral worktrees for full verification.
- **GitHub workflows** use rules defined in `.github/workflows/pr-contribution-rules.yml` to enforce contribution rules automatically during PR events.
- **Automatic triage and assignment** routes PRs by category using `.github/pr-review-routes.json` assigning reviewers/assignees according to code area.
- **Issue triage follows strict labeling, duplication detection, classification, and closure processes** to ensure maintainable backlog.

```mermaid
flowchart LR
  Developer -->|Submit PR| GH[GitHub PR]
  GH -->|Trigger| PRRulesWorkflow[PR Rules Workflow (.github/pr-contribution-rules.yml)]
  GH -->|Trigger| PRAutoAssign[Auto Assign Reviewers Workflow (.github/auto-assign-pr-reviewers.yml)]
  Developer -->|Run locally| PRReviewScript[scripts/pr-review.mjs]

  PRReviewScript --> CheckSize
  PRReviewScript --> CheckSecrets
  PRReviewScript --> CheckCommits
  PRReviewScript --> BuildValidate

  PRRulesWorkflow -->|Block PR with Issues| GH
  PRAutoAssign --> AssignReviewersAssignees
```

**Sources:**  
- PR template file `.github/pull_request_template.md` [`.github/pull_request_template.md:1-150`]()  
- PR review script `scripts/pr-review.mjs` detailed rules and logic [scripts/pr-review.mjs:1-185]()  
- PR review routes `.github/pr-review-routes.json` [`.github/pr-review-routes.json:1-101`]()  
- Contribution rules workflow `.github/workflows/pr-contribution-rules.yml` [`.github/workflows/pr-contribution-rules.yml:1-159`]()  
- Contribution guide `CONTRIBUTING.md` [CONTRIBUTING.md:1-187]()  
- Daily dev workflow documented in `docs/development.md` [docs/development.md:1-62]()  
- Issue triage documented in `ISSUE_TRIAGE.md` [ISSUE_TRIAGE.md:1-95]()

---

## Agent Notes & Skills (.agents/)

The repository includes an internal knowledge base and AI skill system under the `.agents/` directory.

- This knowledge base codifies the lifecycle of agent notes: proposed, implemented, or rejected notes capture decision records and design details to inform ongoing development.
- Notes also contain i18n localization key pairs to ensure internationalization consistency.
- Repository agent skills are defined and loaded, such as coding assistance, context navigation, failure recovery, and domain-specific task support.
- The agent note lifecycle ensures research, design decisions, architecture changes, and ongoing engineering knowledge are documented and integrated into the AI-powered workflow.
- These notes and skills system support the contributor ecosystem by guiding proper coding conventions, showing context use, and improving decision traceability.

```mermaid
graph TD
  Subgraph Agents
    NoteLifecycle[(Note Lifecycle)]
    I18nPairs[(i18n note pairs)]
    Skills[(Agent Skills)]
  end
  Development --> Agents
  Agents --> NoteLifecycle
  Agents --> I18nPairs
  Agents --> Skills

  NoteLifecycle --> "docs/AGENTS.md"
  Skills --> ".agents/skills/dsh-web-agent-coding/SKILL.md"
  I18nPairs --> ".agents/notes/README.md"
```

**Sources:**  
- Repository instructions `AGENTS.md` describing `.agents/` role [AGENTS.md:1-90]()  
- Mention of note lifecycle and i18n pairs [AGENTS.md:52-55]()  

---

# Summary Diagram: Engineering Workflow Overview

```mermaid
graph TD

  Developer[Developer]
  Codebase["dsh-web Monorepo"]
  PR[Pull Requests]
  LocalValidation["Local Validation & Scripts"]
  CI[CI/CD & Release Pipelines]
  Verification["Verification & Testing"]
  Contribution["Contribution Process & PR Review"]
  AgentKnowledge["Agent Notes & Skills"]
  IssueTriage["Issue Triage & Labeling"]

  Developer --> PR
  Developer --> LocalValidation
  PR --> Contribution
  Contribution --> CI
  CI --> Verification
  Verification --> CI
  CI -->|On Release Tag| ReleasePipeline[Release Pipeline]

  AgentKnowledge --> Developer
  IssueTriage --> Contribution

  subgraph "Automation & Tooling"
    CI
    Contribution
    Verification
    IssueTriage
    ReleasePipeline
  end

  subgraph "Code & Knowledge"
    Codebase
    AgentKnowledge
  end

  Codebase --> CI
  Codebase --> Verification
  Codebase --> AgentKnowledge
```

---

# Links to Detailed Subpages

For deep details and operational manuals, refer to the following child pages:

- [CI/CD & Release Pipeline](#7.1) — Includes discussion of `ci.yml`, `release.yml`, `deploy-market.yml` workflows, release notes and asset generation scripts, registry & version checks, rollout verification, and SDK cohort upgrades.

- [Verification Scripts & Testing](#7.2) — Covers detailed use of verification scripts like `verify-docs`, localization checks, runtime dependency validations, injectable contract verifications, end-to-end mounting tests, and unit test setups using vitest.

- [Contribution, PR Review & Issue Automation](#7.3) — Explains PR review automation via `pr-review.mjs`, the PR template enforcement, review routing logic by code area, issue template usage, issue labeling and assignment workflows, and triage documents.

- [Agent Notes & Skills (.agents/)](#7.4) — Describes the `.agents/` directory with its knowledge base notes lifecycle (proposed, implemented, rejected), i18n note pairs, and repository AI agent skills.

---

# Recommended Work Cycle for Contributors

1. Develop locally in branches from `dev`.
2. Run local verification scripts (`pnpm test`, `pnpm typecheck`, `pnpm docs:check`, `pnpm i18n:check`).
3. Validate PRs using `node scripts/pr-review.mjs` locally or trust CI automated checks.
4. Submit PR with filled PR template following contribution rules.
5. Review and address automated CI feedback.
6. Engage in issue triage and labeling if contributing features or bug fixes.
7. Maintain agent notes to document significant design and architecture decisions.

---

This page presents a cohesive overview of the engineering workflow around the dsh-web repo's tooling and automation pillars. It bridges natural language descriptions of processes with concrete code entities such as scripts, workflows, and config files to orient maintainers and contributors effectively.

**Sources:**  
- `AGENTS.md` [AGENTS.md:1-72]()  
- `package.json` scripts [package.json:18-44]()  
- `.github/pull_request_template.md` [`.github/pull_request_template.md:1-150`]()  
- `scripts/pr-review.mjs` [scripts/pr-review.mjs:1-185]()  
- `.github/pr-review-routes.json` [`.github/pr-review-routes.json:1-101`]()  
- `.github/workflows/ci.yml` and `.github/workflows/release.yml` (inferred from CI steps and release process)  
- `docs/development.md` [docs/development.md:1-62]()  
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-187]()  
- `ISSUE_TRIAGE.md` [ISSUE_TRIAGE.md:1-95]()

---


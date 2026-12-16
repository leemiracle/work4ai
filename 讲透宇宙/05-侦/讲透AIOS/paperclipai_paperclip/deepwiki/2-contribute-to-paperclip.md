<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 2 Contribute to Paperclip · fetched 2026-11-16 -->

# Contribute to Paperclip

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/honeycomb-tracing/SKILL.md](.agents/skills/honeycomb-tracing/SKILL.md)
- [.agents/skills/honeycomb-tracing/agents/openai.yaml](.agents/skills/honeycomb-tracing/agents/openai.yaml)
- [.agents/skills/honeycomb-tracing/references/ci.md](.agents/skills/honeycomb-tracing/references/ci.md)
- [.agents/skills/honeycomb-tracing/references/runtime.md](.agents/skills/honeycomb-tracing/references/runtime.md)
- [.agents/skills/honeycomb-tracing/references/trace-design.md](.agents/skills/honeycomb-tracing/references/trace-design.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/check-pr-coauthors.mjs](.github/scripts/check-pr-coauthors.mjs)
- [.github/scripts/check-pr-dedup-search.mjs](.github/scripts/check-pr-dedup-search.mjs)
- [.github/scripts/check-pr-linked-issue.mjs](.github/scripts/check-pr-linked-issue.mjs)
- [.github/scripts/check-pr-release-bootstrap.mjs](.github/scripts/check-pr-release-bootstrap.mjs)
- [.github/scripts/run-quality-gates.mjs](.github/scripts/run-quality-gates.mjs)
- [.github/scripts/tests/check-pr-coauthors.test.mjs](.github/scripts/tests/check-pr-coauthors.test.mjs)
- [.github/scripts/tests/check-pr-dedup-search.test.mjs](.github/scripts/tests/check-pr-dedup-search.test.mjs)
- [.github/scripts/tests/check-pr-linked-issue.test.mjs](.github/scripts/tests/check-pr-linked-issue.test.mjs)
- [.github/scripts/tests/check-pr-release-bootstrap.test.mjs](.github/scripts/tests/check-pr-release-bootstrap.test.mjs)
- [.greptile/files.json](.greptile/files.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/src/__tests__/worktree-merge-history.test.ts](cli/src/__tests__/worktree-merge-history.test.ts)
- [cli/src/__tests__/worktree.test.ts](cli/src/__tests__/worktree.test.ts)
- [cli/src/commands/worktree-lib.ts](cli/src/commands/worktree-lib.ts)
- [cli/src/commands/worktree-merge-history-lib.ts](cli/src/commands/worktree-merge-history-lib.ts)
- [cli/src/commands/worktree.ts](cli/src/commands/worktree.ts)
- [doc/DEVELOPING.md](doc/DEVELOPING.md)
- [doc/spec/agents-runtime.md](doc/spec/agents-runtime.md)
- [docs/agents-runtime.md](docs/agents-runtime.md)
- [docs/specs/agent-config-ui.md](docs/specs/agent-config-ui.md)
- [packages/db/src/migration-runtime.ts](packages/db/src/migration-runtime.ts)
- [packages/shared/src/telemetry/readme-contract.test.ts](packages/shared/src/telemetry/readme-contract.test.ts)
- [rules/README.md](rules/README.md)
- [rules/api-route-expectations.mdc](rules/api-route-expectations.mdc)
- [rules/company-scope-exceptions.mdc](rules/company-scope-exceptions.mdc)
- [rules/data-paths.mdc](rules/data-paths.mdc)
- [rules/product-harness-responsibility.mdc](rules/product-harness-responsibility.mdc)
- [rules/pull-request-review.mdc](rules/pull-request-review.mdc)
- [rules/sleep-aware-background-work.mdc](rules/sleep-aware-background-work.mdc)
- [rules/ui-render-cost.mdc](rules/ui-render-cost.mdc)
- [scripts/bootstrap-npm-package.mjs](scripts/bootstrap-npm-package.mjs)
- [scripts/bootstrap-npm-package.test.mjs](scripts/bootstrap-npm-package.test.mjs)
- [scripts/check-release-package-bootstrap.mjs](scripts/check-release-package-bootstrap.mjs)
- [scripts/check-release-package-bootstrap.test.mjs](scripts/check-release-package-bootstrap.test.mjs)
- [server/src/__tests__/ui-branding.test.ts](server/src/__tests__/ui-branding.test.ts)
- [server/src/__tests__/worktree-config.test.ts](server/src/__tests__/worktree-config.test.ts)
- [server/src/ui-branding.ts](server/src/ui-branding.ts)
- [server/src/worktree-config.ts](server/src/worktree-config.ts)
- [ui/src/lib/worktree-branding.ts](ui/src/lib/worktree-branding.ts)

</details>



This page helps contributors choose the correct implementation layers, repository workflow, and validation strategies for a proposed change to the Paperclip codebase. As a parent page, it provides a high-level overview and links to specialized child pages for deep technical details.

---

## Choosing Implementation Layers

Contributions to Paperclip span several distinct architectural layers, ranging from backend orchestration services and persistence boundaries to frontend board UI components and extension surfaces. Choosing the correct layer ensures clean separation of concerns and maintains core invariants.

For instance, core domain processes and heartbeat coordination reside in backend services, whereas UI routes and interactions are implemented under the React frontend layers [AGENTS.md:52-64](). Developers should align changes with existing module boundaries and verify modifications against appropriate domain tests [AGENTS.md:80-101]().

For details, see:
- [Local Development and Worktrees](#2.1)
- [Frontend Architecture and Design System](#2.3)
- [Data Model and Migrations](#2.4)
- [HTTP API Layer: Routing, Validation, and Error Handling](#2.7)

Sources:
- [AGENTS.md:52-101]()

---

## Repository Workflow and Contribution Standards

Paperclip utilizes GitHub-centric pull request workflows governed by strict quality gates, automated checks, and templated contribution requirements [CONTRIBUTING.md:1-28](). Contributors must follow repository rules regarding branch naming, public issue references, and PR templates [.github/PULL_REQUEST_TEMPLATE.md:1-50]().

Automated quality scripts coordinate validation tasks such as template checks, linked issue verification, and dependency reviews before changes can be merged [.github/scripts/run-quality-gates.mjs:1-50]().

```mermaid
sequenceDiagram
  participant Contributor as "Contributor"
  participant GitHub as "GitHub PR"
  participant QualityGates as "Quality Gates (.github/scripts/run-quality-gates.mjs)"
  participant CI as "CI Pipelines"

  Contributor->>GitHub: "Open Pull Request"
  GitHub->>QualityGates: "Trigger check scripts"
  QualityGates->>CI: "Evaluate quality & dependency rules"
  CI->>GitHub: "Report status & post feedback comments"
```
Sources:
- [CONTRIBUTING.md:1-55]()
- [.github/scripts/run-quality-gates.mjs:1-50]()

For details, see:
- [Command-Line Interface and Installation](#2.6)
- [Repository Maps, Rules, and Authoring Skills](#2.8)

Sources:
- [CONTRIBUTING.md:1-55]()
- [.github/scripts/run-quality-gates.mjs:1-50]()

---

## Validation and Testing Strategies

To prevent regressions, changes must be validated using the appropriate testing tiers, ranging from isolated unit tests and integration suites to browser-based product journeys. Incremental local verification scripts allow developers to run only affected test files [AGENTS.md:107-120]().

Changes touching configuration, CLI commands, or database layers should leverage embedded PostgreSQL test helpers and worktree verification utilities [cli/src/commands/worktree.ts:1-70]().

```mermaid
flowchart TD
  CodeChange["Proposed Change"] --> SelectTests{Affects Which Layer?}
  SelectTests -->|CLI / Worktree| WorktreeTest["Run cli/__tests__/worktree.test.ts"]
  SelectTests -->|Server Config| ConfigTest["Run server/__tests__/worktree-config.test.ts"]
  SelectTests -->|General Server| Vitest["Run Affected Vitest Shards"]
  WorktreeTest & ConfigTest & Vitest --> LocalVerify["pnpm verify"]
  LocalVerify --> CI["Remote CI & Quality Gates"]
```
Sources:
- [cli/src/__tests__/worktree.test.ts:1-75]()
- [server/src/__tests__/worktree-config.test.ts:1-15aison]()

For details, see:
- [Testing and Evaluations](#2.2)

Sources:
- [cli/src/__tests__/worktree.test.ts:1-75]()
- [server/src/__tests__/worktree-config.test.ts:1-15]()

---

## Natural Language Concepts to Code Entities

To bridge high-level contributor goals to actual code modules, the following maps associate system concepts with their owning source paths.

### 1. Worktree and CLI Infrastructure
```mermaid
graph TB
  NL_Worktree["Isolated Worktree Setup"]
  NL_ConfigRepair["Config & Env Repair"]
  NL_PortRegistry["Port Allocation Registry"]
  
  CE_WorktreeCmd["cli/src/commands/worktree.ts"]
  CE_WorktreeConfig["server/src/worktree-config.ts"]
  CE_MigrationRuntime["packages/db/src/migration-runtime.ts"]
  
  NL_Worktree --> CE_WorktreeCmd
  NL_ConfigRepair --> CE_WorktreeConfig
  NL_PortRegistry --> CE_MigrationRuntime
```
Sources:
- [cli/src/commands/worktree.ts:25-75]()
- [server/src/worktree-config.ts:1-20]()
- [packages/db/src/migration-runtime.ts:1-30]()

### 2. Quality Automation and Contribution Flows
```mermaid
graph LR
  NL_PRTemplate["Pull Request Template"]
  NL_QualityGates["Quality Gates Orchestrator"]
  NL_AgentRules["Repository Contribution Rules"]
  
  CE_PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
  CE_QualityGates[".github/scripts/run-quality-gates.mjs"]
  CE_AgentsGuide["AGENTS.md"]
  
  NL_PRTemplate --> CE_PRTemplate
  NL_QualityGates --> CE_QualityGates
  NL_AgentRules --> CE_AgentsGuide
```
Sources:
- [.github/PULL_REQUEST_TEMPLATE.md:1-20]()
- [.github/scripts/run-quality-gates.mjs:1-25]()
- [AGENTS.md:1-30]()

---

## Child Pages Navigation

- [Local Development and Worktrees](#2.1) — Explain how to run and verify an isolated development checkout without sharing live instance state.
- [Testing and Evaluations](#2.2) — Provide a decision guide for choosing tests and understanding what each kind of evidence does and does not prove.
- [Frontend Architecture and Design System](#2.3) — Trace how board UI routes, company context, API state, live events, and task-thread components work together.
- [Data Model and Migrations](#2.4) — Explain schema ownership, transactions, compatibility, and the supported workflow for changing persisted data.
- [Deployment and Releases](#2.5) — Connect deployment topology, configuration, artifacts, migrations, and release verification for contributors changing operational behavior.
- [Command-Line Interface and Installation](#2.6) — Explain the `paperclipai` CLI: install/onboard/configure/doctor/service commands, config schema and env resolution, the client subcommands that talk to a running board, and how CLI flows differ from the server's own bootstrap.
- [HTTP API Layer: Routing, Validation, and Error Handling](#2.7) — Describe the Express app composition, shared Zod validators, OpenAPI generation, request logging/redaction, and the error-handling contract every route is expected to follow.
- [Repository Maps, Rules, and Authoring Skills](#2.8) — Explain the non-code guidance surfaces a contributor or coding agent must distinguish: maps/feature-map and agent-access-map, rules/, .agents/skills (repo workflows) versus skills/ (runtime coordination), and how to keep them accurate.

---


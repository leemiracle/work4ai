<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/engineering.md](.archon/engineering.md)
- [.github/workflows/docs-build.yml](.github/workflows/docs-build.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/docs-web/src/content/docs/contributing/dx-quirks.md](packages/docs-web/src/content/docs/contributing/dx-quirks.md)
- [scripts/package-test-groups.test.ts](scripts/package-test-groups.test.ts)
- [scripts/package-test-groups.ts](scripts/package-test-groups.ts)
- [scripts/package-tests.test.ts](scripts/package-tests.test.ts)
- [scripts/package-tests.ts](scripts/package-tests.ts)
- [scripts/repo-tests.test.ts](scripts/repo-tests.test.ts)
- [scripts/repo-tests.ts](scripts/repo-tests.ts)
- [scripts/should-run-test-suite.test.ts](scripts/should-run-test-suite.test.ts)
- [scripts/should-run-test-suite.ts](scripts/should-run-test-suite.ts)
- [scripts/test-suite-outcome.test.ts](scripts/test-suite-outcome.test.ts)
- [scripts/test-suite-outcome.ts](scripts/test-suite-outcome.ts)
- [scripts/update-test-weights.ts](scripts/update-test-weights.ts)
- [scripts/validate.test.ts](scripts/validate.test.ts)
- [scripts/validate.ts](scripts/validate.ts)

</details>



This page provides an overview of contributing to Archon: monorepo tooling, lint and test conventions, CI/CD pipelines, documentation site generation, and the AI skills Archon uses on itself. 

For detailed information, refer to the child pages:
- **[Testing Infrastructure and CI](#10.1)** — Document the Bun test runner setup, mock isolation strategy, test inventory and cleanup-drift guards, integration/postgres tests, and GitHub Actions workflows (`test.yml`, `e2e-smoke.yml`, `marketplace-lint.yml`, `docs-build.yml`).
- **[Claude Skills and Self-Development](#10.2)** — Document the `.claude/` directory: skills (`archon-cli`, `rulecheck`, `triage`, `release`, `playwright-cli`), agents, commands, PRPs, workshop guides, and maintainer workflows.
- **[Contributing and Extending Archon](#10.3)** — Guide to lint/format conventions, engineering rules (`.archon/engineering.md`), adding platform adapters and AI providers, community adapter patterns, dev tooling (`scripts/dev.ts`), and workflow marketplace submission.
- **[Documentation Site (@archon/docs-web)](#10.4)** — Document the Astro/Starlight docs site: content collections and structure, `astro.config` sidebar, raw markdown/llms.txt routes, marketplace and roadmap pages, and the `deploy-docs` workflow.

---

## Monorepo Tooling and Workflow

Archon is managed as a TypeScript monorepo using **Bun** for package management, script execution, and test running [CONTRIBUTING.md:1-10](). Dependencies are installed at the root via `bun install --frozen-lockfile` [.github/workflows/test.yml:136-136](). Local quality enforcement relies on Biome (`biome.jsonc`) and custom validation scripts orchestrated by `scripts/validate.ts` [CONTRIBUTING.md:37-37](), [scripts/validate.ts:16-109]().

Pre-commit hooks managed by Husky execute lint-staged and automatically regenerate embedded workflow/skill bundles if files under `.archon/` or `.claude/` change [.husky/pre-commit:1]().

Diagram: Monorepo Pre-Commit Hook and Bundling Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MD["MarkdownFiles"]
        SkillDir[".claude/skills/archon-cli"]
    end

    subgraph "CodeEntitySpace"
        Hook[".husky/pre-commit"]
        GenScript["bun run generate:bundled"]
        BundledFiles["packages/cli/src/bundled-skill.ts"]
        EmbeddedMap["BUNDLED_SKILL_FILES"]
    end

    MD --> Hook
    SkillDir --> Hook
    Hook --> GenScript
    GenScript --> BundledFiles
    BundledFiles --> EmbeddedMap
```
Sources:
- [.husky/pre-commit:1]()
- [packages/cli/src/bundled-skill.ts:1-44]()
- [CONTRIBUTING.md:1-50]()
- [scripts/validate.ts:16-109]()

---

## Testing Infrastructure and CI

The continuous integration architecture validates code changes across multiple OS runners (`ubuntu-latest`, `windows-latest`) using GitHub Actions [.github/workflows/test.yml:100-111](). To optimize CI duration, change detection scripts (`scripts/should-run-test-suite.ts`) selectively execute test suites or fixture validations based on file paths [scripts/should-run-test-suite.ts:71-78](), and workspace execution steps are planned via `scripts/repo-tests.ts` [scripts/repo-tests.ts:47-53]().

Diagram: CI Pipeline Decision and Validation Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PullRequest["PullRequestEvent"]
        PushEvent["PushEvent"]
    end

    subgraph "CodeEntitySpace"
        DecisionScript["scripts/should-run-test-suite.ts"]
        CheckFunc["shouldRunTestSuite()"]
        TestWorkflow[".github/workflows/test.yml"]
        ValidateScript["scripts/validate.ts"]
    end

    PullRequest --> DecisionScript
    PushEvent --> DecisionScript
    DecisionScript --> CheckFunc
    CheckFunc --> TestWorkflow
    TestWorkflow --> ValidateScript
```
Sources:
- [.github/workflows/test.yml:1-69]()
- [scripts/should-run-test-suite.ts:71-78]()
- [scripts/repo-tests.ts:47-53]()
- [scripts/validate.ts:16-109]()

For detailed coverage of test runners, mock isolation, and postgres integration tests, see [Testing Infrastructure and CI](#10.1).

---

## Claude Skills and Self-Development

Archon incorporates AI-driven self-development workflows via configuration in the `.claude/` directory [AGENTS.md:1-5](). Custom skills, agent prompts, and automated rule-checking scripts (`rulecheck`) enable AI coding agents to evaluate codebase integrity against project constraints [AGENTS.md:1-16](). Maintainer workflows coordinate standups, pull request reviews, and marketplace submissions through structured markdown instructions.

For detailed information, see [Claude Skills and Self-Development](#10.2).

Sources:
- [AGENTS.md:1-16]()

---

## Contributing and Extending Archon

Engineering standards prioritize a small, robust core with clean extension seams [.archon/engineering.md:19-31](). Contributions adhere to strict Biome linting and formatting rules (`biome.jsonc`) [CONTRIBUTING.md:37-44](). Adding platform adapters, AI providers, or workflow plugins relies on typed contracts rather than core modifications [.archon/engineering.md:26-30]().

For detailed guidelines on code styles, provider integration, and marketplace submission, see [Contributing and Extending Archon](#10.3).

Sources:
- [.archon/engineering.md:19-31]()
- [CONTRIBUTING.md:37-44]()

---

## Documentation Site (@archon/docs-web)

The public documentation site is powered by Astro and Starlight under `packages/docs-web/` [.github/workflows/docs-build.yml:1-21](). Automated pull request checks verify API reference coverage and build integrity before changes reach `main` and trigger `deploy-docs.yml` [.github/workflows/docs-build.yml:12-21]().

For detailed information on content collections, raw markdown routing, and deployment workflows, see [Documentation Site (@archon/docs-web)](#10.4).

Sources:
- [.github/workflows/docs-build.yml:1-56]()

---


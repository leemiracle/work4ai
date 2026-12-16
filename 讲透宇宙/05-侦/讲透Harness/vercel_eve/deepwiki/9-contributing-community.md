<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 9 Contributing & Community · fetched 2026-11-13 -->

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-pr-description/SKILL.md](.agents/skills/gh-pr-description/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dco.yml](.github/dco.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DCO.txt](DCO.txt)
- [apps/docs/registry/tsconfig.json](apps/docs/registry/tsconfig.json)

</details>



This page outlines protocols and workflows for contributing to the eve framework. It provides a high-level overview of local development setup, coding principles, testing strategies, the registry contribution process, observability practices, and community standards. For detailed instructions and conventions, see the linked child pages:

- [Contribution Workflow & Conventions](#9.1)
- [Research & Design Documents](#9.2)

---

## Local Development Setup

Eve is managed as a `pnpm` workspace orchestrated by Turborepo. The repository requires **Node.js 24+** and **pnpm** (version pinned in `package.json`) for local development and build consistency.

### Bootstrap Sequence

```bash
git clone https://github.com/vercel/eve.git
cd eve
pnpm install
pnpm build
pnpm dev
```

- The `pnpm dev` command runs the `packages/eve` package in watch mode and launches the `apps/fixtures/weather-agent` fixture on a localhost port for live testing.

### Monorepo Layout

| Path                     | Purpose                                       |
|--------------------------|-----------------------------------------------|
| `packages/eve`           | Core framework and CLI                         |
| `packages/eve-scaffold`  | Internal scaffolding helpers for `eve init`  |
| `packages/eve-catalog`   | Internal integration metadata library          |
| `apps/fixtures`          | Shared fixtures for tests and local dev       |
| `apps/frameworks`        | Framework integration apps (Next.js, Nuxt, SvelteKit) |
| `apps/templates`         | Starter templates and source apps              |
| `docs`                   | Published documentation site content           |
| `e2e/`                   | Fixture-owned end-to-end (eval) tests          |
| `research/`              | Design documents and proposals                  |

**Sources:** [CONTRIBUTING.md:23-51](), [AGENTS.md:17-26]()

---

## Coding Principles & Invariants

### Core Principles

- **Signed Commits & DCO:** All commits must be cryptographically signed with a GitHub-verified key and include a DCO `Signed-off-by` trailer via `git commit -s`. Both are enforced on protected branches.
- **Lean, Expressive Core:** Modifications to core modules such as `execution/` and `harness/` are made only when necessary. Hooks and internal APIs enable extensibility.
- **Third-Party Dependencies:** Eve wraps external dependencies; the `eve` package keeps `nitro` as its sole runtime dependency to minimize install size and attack surface.
- **Filesystem-First Naming:** Tools, connections, and similar identities derive automatically from their file paths—avoid redundant naming fields in code.

### Mechanical Invariants (enforced by `pnpm guard:invariants`)

- No importing `@workflow/*` APIs inside channel or harness source code to maintain isolation.
- All ambient runtime state flows exclusively through the `EveContext` container.
- No explicit `name:` or `id:` fields in authoring definitions; all identity derives from file paths.
- Markdown research documents must include valid YAML frontmatter.

**Sources:** [AGENTS.md:29-114](), [CONTRIBUTING.md:5-20](), [scripts/guard-invariants.mjs:1-99]()

---

## Testing Strategy

Eve uses a hierarchical testing strategy with four tiers. Contributors should select the most precise tier applicable to their change:

| Tier       | Command             | Description                                           |
|------------|---------------------|-------------------------------------------------------|
| Unit       | `pnpm test:unit`    | Pure logic tests in `src/**/*.test.ts`, no FS or network |
| Integration| `pnpm test:integration` | Multi-module tests without IO                          |
| Scenario   | `pnpm test:scenario`| Real subprocesses and HTTP ports, uses scenario apps  |
| E2E        | `pnpm test:e2e`     | Fixture-owned eval suites in `e2e/` running real models|

**Sources:** [AGENTS.md:133-152](), [CONTRIBUTING.md:55-81]()

---

## Adding Integrations to the Registry

The integration registry lives in `apps/docs/registry/`.

### Registration Workflow:

1. Author the integration source file, e.g., `registry/connections/linear.ts`.
2. Register the integration metadata in `registry.json`, specifying fields such as `name`, `type`, `dependencies`, and `target`.
3. Validate registry correctness with `pnpm --filter eve-docs registry:check`.
4. If the integration requires a not-yet-published Eve version, add it to `registry.staged-requirements.json`.

This process enables `eve add` to automatically scaffold integrations into consuming agents.

**Sources:** [CONTRIBUTING.md:125-155](), [scripts/validate-public-registry-requirements.mjs:1-55]()

---

## Observability & Instrumentation

Eve implements a provider-neutral observability lifecycle, described in documents under `research/provider-neutral-local-observability.md`. Instrumentation hooks are configured via:

- `defineInstrumentation()` in the Eve API.
- Lifecycle events such as `session.started`, `turn.started`, `model.call.started` emitted internally.
- Mappings for AI SDK callbacks into Eve lifecycle events, enabling rich monitoring and tracing.

This integration supports local trace storage, OpenTelemetry compatibility, and CLI trace viewing.

**Sources:** [research/provider-neutral-local-observability.md:1-140](), [docs/guides/instrumentation.md:1-100](), [packages/eve/src/harness/instrumentation-lifecycle.ts:1-191]()

---

## Community & Submission Process

### Issue & Pull Request Guidelines

- File bugs and feature requests via GitHub Issues using provided templates for reproducible minimal examples.
- For security disclosures, contact `responsible.disclosure@vercel.com` rather than opening public issues.
- Follow the Code of Conduct as stated in the repository.
- Draft PR descriptions focused on reviewer needs, summarizing the problem, solution, and validation steps. Use the `gh-pr-description` skill in `.agents/skills` to assist [`.agents/skills/gh-pr-description/SKILL.md`]().
- Include a changeset for any change affecting the published Eve package.
- Use `git commit -s` to pass the DCO check for every commit.

---

### Contributor Intent to Code Entity Mapping

This diagram shows how contributor goals map to code areas and validations:

```mermaid
graph TD
    subgraph "Contributor Intent"
        "AddRegistry"["Add Connection to Registry"]
        "ProposeCore"["Propose Core Change"]
        "FixBug"["Fix Lifecycle Bug"]
        "UpdateDocs"["Update Documentation"]
    end

    subgraph "Code Entity Space"
        "RegistrySrc"["apps/docs/registry/"]
        "ResearchDocs"["research/*.md"]
        "HarnessSrc"["packages/eve/src/harness/"]
        "DocsSrc"["docs/"]
    end

    subgraph "Validation Space"
        "RegistryCheck"["pnpm registry:check"]
        "InvariantGuard"["pnpm guard:invariants"]
        "ScenarioTests"["pnpm test:scenario"]
        "DocsCheck"["pnpm docs:check"]
    end

    AddRegistry --> RegistrySrc
    ProposeCore --> ResearchDocs
    FixBug --> HarnessSrc
    UpdateDocs --> DocsSrc

    RegistrySrc --> RegistryCheck
    ResearchDocs --> InvariantGuard
    HarnessSrc --> ScenarioTests
    DocsSrc --> DocsCheck
```

### PR Lifecycle to Release

This sequence diagram illustrates the contributor workflow from local formatting and linting through CI validation, review, and release:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant CI as GitHub CI
    participant M as Maintainer
    
    C->>C: pnpm fmt && pnpm lint
    C->>C: pnpm changeset
    C->>CI: git commit -s && git push
    CI->>CI: run test:unit && test:integration
    CI->>CI: run guard:invariants
    M->>CI: Approve & Merge
    Note over CI: Release workflow runs changeset versioning & publish
```

---

## Child Pages

For comprehensive details on contributing workflows and research/design documentation, see:

- [Contribution Workflow & Conventions](#9.1) — Details on local setup, coding style from `AGENTS.md`, authoring helpers under `.agents/skills`, PR templates, signed commit and DCO requirements, issue templates, CODEOWNERS, security disclosure, and the Code of Conduct.

- [Research & Design Documents](#9.2) — Guide to the `research/` directory containing technical proposals such as subagents-as-tasks, tools-as-tasks, first-class memory, leased session stream responses, channel audience content policies, and local observability instrumentation.

---

**Sources:**  
[AGENTS.md:1-143](), [CONTRIBUTING.md:1-155](), [.agents/skills/gh-pr-description/SKILL.md:1-35](), [.github/pull_request_template.md:1-25](), [research/provider-neutral-local-observability.md:1-140]()

---


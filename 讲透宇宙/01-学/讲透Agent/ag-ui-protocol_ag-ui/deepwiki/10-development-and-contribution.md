<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 10 Development and Contribution · fetched 2026-11-13 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/skills/agui-dojo/SKILL.md](.github/skills/agui-dojo/SKILL.md)
- [.github/skills/agui-dotnet-agents-sync/SKILL.md](.github/skills/agui-dotnet-agents-sync/SKILL.md)
- [.github/skills/agui-dotnet-cross-language-tests/SKILL.md](.github/skills/agui-dotnet-cross-language-tests/SKILL.md)
- [.github/skills/agui-dotnet-feature-workflow/SKILL.md](.github/skills/agui-dotnet-feature-workflow/SKILL.md)
- [.github/skills/agui-dotnet-integration-tests/SKILL.md](.github/skills/agui-dotnet-integration-tests/SKILL.md)
- [.github/skills/agui-dotnet-sample-step/SKILL.md](.github/skills/agui-dotnet-sample-step/SKILL.md)
- [.github/skills/agui-dotnet-sdk-docs/SKILL.md](.github/skills/agui-dotnet-sdk-docs/SKILL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [sdks/dotnet/docs/cross-language-testing.md](sdks/dotnet/docs/cross-language-testing.md)
- [sdks/dotnet/tests/CrossLanguage.Vitest/package.json](sdks/dotnet/tests/CrossLanguage.Vitest/package.json)

</details>



The AG-UI repository is a collaborative open-source project welcoming contributions ranging from bug fixes and documentation improvements to new framework integrations and multi-language SDK implementations. This page serves as a high-level guide to the development workflows, coordination processes, and best practices required for contributing. 

Because this is a parent page, it provides a high-level overview of the development lifecycle and links directly to dedicated child pages for deep technical details. For comprehensive guidelines on workspace setup, pull request procedures, code ownership, local automation tools, and documentation management, please explore the child sections below:

- **[Monorepo Structure and Tooling](#10.1)** — Workspace architecture, pnpm workspaces, Nx configuration, and build systems (`tsdown`, Poetry, Gradle, MSBuild) [CONTRIBUTING.md:58-69](), [pnpm-workspace.yaml:1-9]()
- **[Contributing Guidelines](#10.2)** — Coordination workflow, issue assignment, PR guidelines, integration naming conventions, and review processes [CONTRIBUTING.md:1-56](), [.github/pull_request_template.md:1-18]()
- **[Code Ownership and Module Responsibility](#10.3)** — `CODEOWNERS` file structure, module ownership assignments, and maintainer responsibilities [CONTRIBUTING.md:34-37]()
- **[Development Workflow and Best Practices](#10.4)** — Toolchain version pinning (`.node-version`, `.github/python-toolchain.env`), Lefthook hooks, pre-commit checks, and contributor skills [CONTRIBUTING.md:58-68](), [.github/skills/agui-dotnet-feature-workflow/SKILL.md:1-122]()
- **[Documentation Site (docs/)](#10.5)** — Mintlify docs site configuration (`docs.json`), concepts pages, SDK references, and doc-code synchronization [.github/skills/agui-dotnet-sdk-docs/SKILL.md:1-119]()

---

## Contribution Coordination and Lifecycle

To prevent duplicate work and ensure alignment with project roadmaps, contributions follow a structured coordination process before code is written. Contributors are required to open an issue or reach out via Discord (`#-💎-contributing`) prior to initiating major development tasks [CONTRIBUTING.md:9-16]().

Once an issue is discussed and approved, contributors request assignment from package code owners and are added to the project roadmap [CONTRIBUTING.md:19-39](). Pull requests must reference their corresponding issues using `Fixes #<issue-number>` to streamline automated tracking and closure [CONTRIBUTING.md:45-49]().

```mermaid
graph TD
    Contributor["Developer"] -->|Opens| Issue["GitHub Issue"]
    Issue -->|Requests assignment from| CodeOwner["CODEOWNERS"]
    CodeOwner -->|Adds to roadmap| Roadmap["Project Roadmap"]
    Contributor -->|Submits| PullRequest["Pull Request"]
    PullRequest -->|Triggers CI & Review| Maintainer["Maintainer Review"]
    Maintainer -->|Merges into| MainRepo["AG-UI Repository"]
```

Sources: [CONTRIBUTING.md:1-56](), [.github/pull_request_template.md:1-18]()

---

## Monorepo Architecture and Tooling Overview

The AG-UI repository is structured as a pnpm workspace monorepo orchestrated by Nx [pnpm-workspace.yaml:1-9](), [nx.json:1-38](). It groups core protocol packages, multi-language SDKs, framework middleware, and demonstration applications under a unified build tree.

```mermaid
graph TD
    Root["RootWorkspace"] --> SDKs["sdks/"]
    Root --> Integrations["integrations/"]
    Root --> Apps["apps/dojo"]
    
    SDKs --> CoreTS["@ag-ui/core"]
    SDKs --> ClientTS["@ag-ui/client"]
    SDKs --> CorePy["ag_ui.core"]
    SDKs --> DotNet["sdks/dotnet (AGUI.Abstractions, AGUI.Client, AGUI.Server)"]
    
    Integrations --> LangGraph["integrations/langgraph"]
    Integrations --> ADK["integrations/adk-middleware"]
    
    Apps --> Dojo["apps/dojo (Demo & E2E Platform)"]
    
    ClientTS -->|depends on| CoreTS
    Dojo -->|consumes| ClientTS
```

For details on workspace layout, package organization, and build tools (`tsdown`, `uv`, Poetry, Gradle, MSBuild), see [Monorepo Structure and Tooling](#10.1).

Sources: [CONTRIBUTING.md:58-69](), [pnpm-workspace.yaml:1-9](), [nx.json:1-38]()

---

## Development Workflows and Quality Gates

Local development and continuous integration rely on strict version pinning, pre-commit/pre-push hooks, and automated validation:

- **Toolchain Pinning**: Node.js versions are locked via `.node-version`, and Python toolchains are pinned in `.github/python-toolchain.env` [CONTRIBUTING.md:60-64]().
- **Quality Checks**: Git hooks managed by Lefthook and scripts like `scripts/check-types.mjs` enforce type-checking, linting, and binary-prevention checks before pushes [CONTRIBUTING.md:122-124](), [scripts/check-types.mjs:1-74]().
- **Agent Skills**: Contributors utilize specialized agent skills defined in `.github/skills/` to standardize feature implementation, testing, and documentation tasks [/.github/skills/agui-dotnet-feature-workflow/SKILL.md:1-122]().

For deeper guidance on local hooks, pre-commit checks, and automation workflows, see [Development Workflow and Best Practices](#10.4).

Sources: [CONTRIBUTING.md:58-124](), [scripts/check-types.mjs:1-74](), [.github/python-toolchain.env:1-59]()

---

## Sub-Topic Reference Summary

| Child Page ID & Title | Primary Focus Areas | Key Code References |
|-----------------------|---------------------|---------------------|
| **10.1** — [Monorepo Structure and Tooling](#10.1) | pnpm workspaces, Nx task graph, build system (`tsdown`, Poetry, Gradle, MSBuild) | `pnpm-workspace.yaml`, `nx.json` |
| **10.2** — [Contributing Guidelines](#10.2) | Coordination workflow, PR guidelines, integration naming, license policies | `CONTRIBUTING.md`, `.github/pull_request_template.md` |
| **10.3** — [Code Ownership and Module Responsibility](#10.3) | `CODEOWNERS` configuration, maintainer review responsibilities | `.github/CODEOWNERS` |
| **10.4** — [Development Workflow and Best Practices](#10.4) | Lefthook hooks, toolchain pinning, binary prevention, contributor skills | `.node-version`, `.github/python-toolchain.env`, `.github/skills/` |
| **10.5** — [Documentation Site (docs/)](#10.5) | Mintlify configuration, `docs.json` navigation, sync with code | `docs/docs.json`, `docs/sdk/` |

Sources: [CONTRIBUTING.md:1-86](), [pnpm-workspace.yaml:1-9](), [nx.json:1-38](), [.github/python-toolchain.env:1-59]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 7 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1.support_request.yml](.github/ISSUE_TEMPLATE/1.support_request.yml)
- [.github/ISSUE_TEMPLATE/2.community_feedback.yml](.github/ISSUE_TEMPLATE/2.community_feedback.yml)
- [.github/actions/notify-released/action.yml](.github/actions/notify-released/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/notify-released/index.mjs](.github/scripts/notify-released/index.mjs)
- [.github/scripts/notify-released/notify-snapshot.mjs](.github/scripts/notify-released/notify-snapshot.mjs)
- [.github/scripts/notify-released/notify-snapshot.test.mjs](.github/scripts/notify-released/notify-snapshot.test.mjs)
- [.github/scripts/notify-released/package.json](.github/scripts/notify-released/package.json)
- [.github/workflows/actions/verify-changesets/index.js](.github/workflows/actions/verify-changesets/index.js)
- [.github/workflows/actions/verify-changesets/package.json](.github/workflows/actions/verify-changesets/package.json)
- [.github/workflows/actions/verify-changesets/test.js](.github/workflows/actions/verify-changesets/test.js)
- [.github/workflows/ai-provider-api-changes.yml](.github/workflows/ai-provider-api-changes.yml)
- [.github/workflows/ai-provider-models.yml](.github/workflows/ai-provider-models.yml)
- [.github/workflows/assign-team-pull-request.yml](.github/workflows/assign-team-pull-request.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-notifications.yml](.github/workflows/release-notifications.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/slack-team-review-notification.yml](.github/workflows/slack-team-review-notification.yml)
- [.github/workflows/slack-workflow-failure-notification.yml](.github/workflows/slack-workflow-failure-notification.yml)
- [.github/workflows/update-model-settings.yml](.github/workflows/update-model-settings.yml)
- [.github/workflows/verify-changesets.yml](.github/workflows/verify-changesets.yml)
- [.husky/.gitignore](.husky/.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [contributing/codemods.md](contributing/codemods.md)
- [package.json](package.json)
- [skills/add-function-examples/SKILL.md](skills/add-function-examples/SKILL.md)
- [skills/add-provider-package/SKILL.md](skills/add-provider-package/SKILL.md)
- [skills/capture-api-response-test-fixture/SKILL.md](skills/capture-api-response-test-fixture/SKILL.md)
- [skills/develop-ai-functions-example/SKILL.md](skills/develop-ai-functions-example/SKILL.md)
- [skills/list-npm-package-content/SKILL.md](skills/list-npm-package-content/SKILL.md)
- [skills/list-npm-package-content/scripts/list-package-files.sh](skills/list-npm-package-content/scripts/list-package-files.sh)
- [tools/worktree-setup.sh](tools/worktree-setup.sh)

</details>



This document provides a high-level guide for contributors to the AI SDK repository, covering the monorepo development environment, build infrastructure, testing workflows, release processes, and documentation site. For details on any of these sub-topics, please refer to the dedicated child pages.

For information about the overall architecture and package structure, see [Architecture and Design Principles](#1.1) and [Package Structure and Organization](#1.2). For example applications demonstrating SDK usage, see [Examples and Getting Started](#6).

---

## Monorepo Structure and Workspace Management

The AI SDK uses a **pnpm workspace-based monorepo** configured via `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-5]() and orchestrated by **Turborepo** [package.json:5-11](). The repository includes over 20 SDK packages in the `packages/` directory, numerous example applications under `examples/`, shared internal tools in `tools/`, and agentic automation scripts in `skills/`.

Packages use the `workspace:*` protocol to declare dependencies on local packages, enabling efficient development linking and seamless transition to published versions during releases.

### Workspace Architecture Illustration

```mermaid
graph TD
    ROOT["ai/ repository root"]

    ROOT --> PACKAGES["packages/**"]
    ROOT --> EXAMPLES["examples/**"]
    ROOT --> TOOLS["tools/**"]
    ROOT --> CONTENT["content/**"]

    PACKAGES --> CORE["ai<br/>Core SDK"]
    PACKAGES --> PROVIDER_PKG["@ai-sdk/provider<br/>Provider Interfaces"]
    PACKAGES --> PROVIDER_UTILS["@ai-sdk/provider-utils<br/>Shared Utilities"]

    PACKAGES --> PROVIDERS_GROUP["Provider Packages"]
    PROVIDERS_GROUP --> OPENAI["@ai-sdk/openai"]
    PROVIDERS_GROUP --> ANTHROPIC["@ai-sdk/anthropic"]
    PROVIDERS_GROUP --> GOOGLE["@ai-sdk/google"]
    PROVIDERS_GROUP --> BEDROCK["@ai-sdk/amazon-bedrock"]

    PACKAGES --> UI_GROUP["UI Framework Packages"]
    UI_GROUP --> REACT["@ai-sdk/react"]
    UI_GROUP --> VUE["@ai-sdk/vue"]
    UI_GROUP --> SVELTE["@ai-sdk/svelte"]

    EXAMPLES --> FUNCTIONS["ai-functions"]
    EXAMPLES --> NEXT_EXAMPLES["next-openai"]

    TOOLS --> TSCONFIG["@vercel/ai-tsconfig"]
```

Sources: [AGENTS.md:13-31](), [package.json:1-74](), [pnpm-workspace.yaml:1-5](), [AGENTS.md:32-38](), [package.json:42]()

For detailed information, see [Monorepo Structure and Workspace Management](#7.1).

---

## Environment Setup and Development Workflow

### Prerequisites

- **Node.js**: Supported versions 22.13+, 24, or 26; v22.13 recommended during development [package.json:59](), [AGENTS.md:44]().
- **pnpm**: Version 11+ for workspace management and package installs [package.json:73](), [CONTRIBUTING.md:67]().
- **Git**: For version control and code submission, including signed commits [CONTRIBUTING.md:112-113](), [.github/pull_request_template.md:49]().

### Local Setup

To prepare your development environment:

```bash
# Install dependencies and setup Git hooks (via Husky)
pnpm install

# Build all packages in the monorepo using Turborepo
pnpm build

# Run all unit and integration tests (excluding examples)
pnpm test
```

### Working with Git Worktrees

For parallel branch development using git worktrees, run:

```bash
pnpm worktree:setup
```

This automates symlinking `.env` files from the main workspace and ensures necessary dependencies are installed in each worktree [package.json:29](), [CONTRIBUTING.md:71-75]().

Sources: [CONTRIBUTING.md:58-70](), [AGENTS.md:40-68](), [package.json:4-30]()

---

## Build, Test, and Quality Infrastructure

The project utilizes modern tools for building, testing, and ensuring quality:

- **Build**: `tsup` and `tsdown` bundle packages.
- **Testing**: `vitest` runs unit, node, and edge runtime tests alongside `@ai-sdk/test-server` and `__fixtures__`.
- **Linting/Formatting**: `ultracite` combines `oxlint` (linter) and `oxfmt` (formatter) [package.json:23-56](), [AGENTS.md:120-136]().

### Quality Pipeline Overview

```mermaid
graph TD
    PRECOMMIT["git commit"] --> HUSKY["Husky Git Hook"]
    HUSKY --> LINTSTAGED["lint-staged"]
    LINTSTAGED --> FIX["pnpm fix (ultracite fix)"]

    CI["CI Workflow"] --> CHECK["pnpm check (ultracite check)"]
    CHECK --> TYPECHECK["pnpm type-check:full"]
    TYPECHECK --> TEST["pnpm test"]
    TEST --> BUILD["pnpm build:packages"]
```

This pipeline ensures code style and typing consistency before and during continuous integration.

For full details, see [Build, Test, and Quality Infrastructure](#7.2).

Sources: [package.json:23-35](), [AGENTS.md:120-136](), [CONTRIBUTING.md:92-97]()

---

## Release Process and Version Management

Releases are managed via the `@changesets/cli` system, complemented by automated GitHub Actions workflows that run on `main` and `release-v*` branches to version, build, and publish packages [package.json:37](), [.github/workflows/release.yml:1-137]().

### High-Level Release Flow

```mermaid
graph TD
    PUSH["Push to main branch and .changeset files"] --> RELEASE_WF["Release GitHub Actions Workflow"]
    RELEASE_WF --> VERSION["Run pnpm ci:version"]
    VERSION --> PR["Create Release Pull Request"]
    PR --"Merge PR" --> PUBLISH["Publish packages with pnpm ci:release"]
    PUBLISH --> NPM["Packages published to npm registry"]
    PUBLISH --> PROVENANCE["Attach SLSA provenance to GitHub Releases"]
```

Backporting patches is supported via a dedicated GitHub Actions workflow triggered by PR labels or merge events [.github/workflows/backport.yml:1-183]().

For full release and versioning details, see [Release Process and Version Management](#7.3).

Sources: [package.json:20-21](), [.github/workflows/release.yml:60-137](), [.github/workflows/backport.yml:1-183]()

---

## Migration Guides

This repository contains migration guides and tools to help upgrade major SDK versions, including breaking changes in provider specifications and deprecated APIs. The `@ai-sdk/codemod` package provides automated transformations to simplify migrations.

For comprehensive upgrade instructions and codemod usage, see [Migration Guides](#7.4).

Sources: [AGENTS.md:26]()

---

## Documentation Site and Content Authoring

The AI SDK documentation is hosted as a Next.js application in the `apps/docs` directory, built on `fumadocs` and `geistdocs` frameworks. It draws from a rich content tree in `content/` including guides, cookbooks, provider docs, and tools registries.

The tooling also generates auxiliary files like `llms.txt` for language model registry and stores architecture and ADR notes to document design decisions.

For authoring workflow, site building, and content structure, see [Documentation Site and Content Authoring](#7.5).

Sources: [.github/workflows/ci.yml:128-192](), [AGENTS.md:28]()

---

# Supplementary Diagrams Bridging Natural Language Concepts to Code Structure

### Diagram 1: Natural Language Concepts Map to Core Code Entities

```mermaid
graph LR
    NL_Generation["Text Generation (generateText/streamText)"]
    NL_StructuredOutput["Structured Output (generateObject/streamObject)"]
    NL_ToolCalling["Tool Calling (ToolLoopAgent, createAgentUIStream)"]
    NL_MessageProcessing["Message Processing (UIMessage, convertToModelMessages)"]
    NL_Middleware["Middleware System (wrapLanguageModel, simulateStreamingMiddleware)"]

    NL_Generation -->|Implemented in| AI_Core["`packages/ai/src/generate.ts`"]
    NL_StructuredOutput -->|Implemented in| AI_Core_Output["`packages/ai/src/output.ts`"]
    NL_ToolCalling -->|Implemented in| AI_Core_Tools["`packages/ai/src/tools.ts`"]
    NL_MessageProcessing -->|Implemented in| AI_Core_Message["`packages/ai/src/message.ts`"]
    NL_Middleware -->|Implemented in| AI_Core_Middleware["`packages/ai/src/middleware.ts`"]
```

Sources: [AGENTS.md:97-109]()

### Diagram 2: Development Workflow from Contributor Actions to Automated Processes

```mermaid
flowchart TD
    Dev_Start["Contributor clones repo and sets up environment"]
    Code_Change["Makes code changes in packages/ or examples/"]
    PreCommit["Pre-commit hook via Husky triggers lint-staged runs"]
    Dev_Test["Runs `pnpm test` and builds locally"]
    PR_Submit["Submits pull request with a changeset (`pnpm changeset` command)"]
    CI_Check["GitHub Actions CI runs lint, type-check, test, build"]
    Review_Merge["Maintainers review and merge PR"]
    Release_Run["Release workflow triggers version bump and publish"]
    Backport["Backport workflow handles patches to release branches"]

    Dev_Start --> Code_Change --> PreCommit --> Dev_Test --> PR_Submit --> CI_Check --> Review_Merge --> Release_Run --> Backport
```

Sources: [CONTRIBUTING.md:58-100](), [.github/workflows/ci.yml:1-127](), [.github/workflows/release.yml:1-68]()

---

This page introduces the main development and contribution pathways to the AI SDK monorepo. For deep dives into each topic, use the links to child pages below:

- [Monorepo Structure and Workspace Management](#7.1)  
- [Build, Test, and Quality Infrastructure](#7.2)  
- [Release Process and Version Management](#7.3)  
- [Migration Guides](#7.4)  
- [Documentation Site and Content Authoring](#7.5)  

Sources: [CONTRIBUTING.md:1-105](), [AGENTS.md:13-152](), [package.json:1-74](), [.github/workflows/ci.yml:1-202](), [.github/workflows/release.yml:1-137](), [.github/workflows/backport.yml:1-183](), [.github/workflows/verify-changesets.yml:1-56](), [pnpm-workspace.yaml:1-39]()

---


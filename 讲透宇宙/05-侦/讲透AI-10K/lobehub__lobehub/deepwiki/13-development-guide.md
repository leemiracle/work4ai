<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/scripts/check/advisories.ts](.agents/scripts/check/advisories.ts)
- [.agents/scripts/check/base.ts](.agents/scripts/check/base.ts)
- [.agents/scripts/check/check.test.ts](.agents/scripts/check/check.test.ts)
- [.agents/scripts/check/cli.ts](.agents/scripts/check/cli.ts)
- [.agents/scripts/check/delegate.test.ts](.agents/scripts/check/delegate.test.ts)
- [.agents/scripts/check/delegate.ts](.agents/scripts/check/delegate.ts)
- [.agents/scripts/check/fileSize.ts](.agents/scripts/check/fileSize.ts)
- [.agents/scripts/check/index.ts](.agents/scripts/check/index.ts)
- [.agents/scripts/check/report.ts](.agents/scripts/check/report.ts)
- [.agents/scripts/check/routing.ts](.agents/scripts/check/routing.ts)
- [.agents/scripts/check/size-gate.ts](.agents/scripts/check/size-gate.ts)
- [.agents/scripts/check/sizeGate.ts](.agents/scripts/check/sizeGate.ts)
- [.agents/scripts/check/types.ts](.agents/scripts/check/types.ts)
- [.agents/skills/deep-review/references/dimensions/code-style.md](.agents/skills/deep-review/references/dimensions/code-style.md)
- [.agents/skills/desktop/SKILL.md](.agents/skills/desktop/SKILL.md)
- [.agents/skills/i18n/SKILL.md](.agents/skills/i18n/SKILL.md)
- [.agents/skills/react/SKILL.md](.agents/skills/react/SKILL.md)
- [.agents/skills/source-layout/SKILL.md](.agents/skills/source-layout/SKILL.md)
- [.agents/skills/split-large-file/SKILL.md](.agents/skills/split-large-file/SKILL.md)
- [.agents/skills/testing/references/desktop-controller-test.md](.agents/skills/testing/references/desktop-controller-test.md)
- [.agents/skills/ux/references/design-values.md](.agents/skills/ux/references/design-values.md)
- [.agents/skills/zustand/SKILL.md](.agents/skills/zustand/SKILL.md)
- [.stylelintignore](.stylelintignore)
- [AGENTS.md](AGENTS.md)
- [apps/desktop/src/overlay/entry.tsx](apps/desktop/src/overlay/entry.tsx)
- [packages/model-runtime/src/core/contextBuilders/openai.emptyTextParts.test.ts](packages/model-runtime/src/core/contextBuilders/openai.emptyTextParts.test.ts)
- [packages/python-interpreter/src/__tests__/interpreter.test.ts](packages/python-interpreter/src/__tests__/interpreter.test.ts)
- [packages/python-interpreter/src/__tests__/worker.test.ts](packages/python-interpreter/src/__tests__/worker.test.ts)
- [packages/python-interpreter/src/index.ts](packages/python-interpreter/src/index.ts)
- [packages/python-interpreter/src/interpreter.ts](packages/python-interpreter/src/interpreter.ts)
- [packages/python-interpreter/src/types.ts](packages/python-interpreter/src/types.ts)
- [packages/python-interpreter/src/worker.ts](packages/python-interpreter/src/worker.ts)
- [packages/python-interpreter/vitest.config.mts](packages/python-interpreter/vitest.config.mts)
- [plugins/vite/stylexDevCss.test.ts](plugins/vite/stylexDevCss.test.ts)
- [plugins/vite/vercelSkewProtection.ts](plugins/vite/vercelSkewProtection.ts)
- [public/_dangerous_local_dev_proxy.html](public/_dangerous_local_dev_proxy.html)
- [scripts/copySpaBuild.test.ts](scripts/copySpaBuild.test.ts)
- [scripts/copySpaBuildCore.ts](scripts/copySpaBuildCore.ts)
- [src/components/BootErrorBoundary/index.test.tsx](src/components/BootErrorBoundary/index.test.tsx)
- [src/components/BootErrorBoundary/index.tsx](src/components/BootErrorBoundary/index.tsx)
- [src/components/DebugNode.tsx](src/components/DebugNode.tsx)
- [src/components/Error/index.tsx](src/components/Error/index.tsx)
- [src/features/AgentMockDevtools/index.tsx](src/features/AgentMockDevtools/index.tsx)
- [src/features/SkillStore/index.tsx](src/features/SkillStore/index.tsx)
- [src/initialize.test.ts](src/initialize.test.ts)
- [src/initialize.ts](src/initialize.ts)
- [src/layout/GlobalProvider/FaviconProvider.tsx](src/layout/GlobalProvider/FaviconProvider.tsx)
- [src/layout/SPAGlobalProvider/index.test.tsx](src/layout/SPAGlobalProvider/index.test.tsx)
- [src/layout/SPAGlobalProvider/index.tsx](src/layout/SPAGlobalProvider/index.tsx)
- [src/libs/i18n/serverTranslation.test.ts](src/libs/i18n/serverTranslation.test.ts)
- [src/libs/i18n/serverTranslation.ts](src/libs/i18n/serverTranslation.ts)
- [src/spa/entry.auth.tsx](src/spa/entry.auth.tsx)
- [src/spa/entry.desktop.tsx](src/spa/entry.desktop.tsx)
- [src/spa/entry.mobile.tsx](src/spa/entry.mobile.tsx)
- [src/spa/entry.popup.tsx](src/spa/entry.popup.tsx)
- [src/spa/entry.web.tsx](src/spa/entry.web.tsx)
- [src/spa/initialize/bootstrap.ts](src/spa/initialize/bootstrap.ts)
- [src/spa/router/authRouter.config.tsx](src/spa/router/authRouter.config.tsx)
- [src/utils/chunkError.ts](src/utils/chunkError.ts)
- [src/utils/router.tsx](src/utils/router.tsx)
- [tsconfig.json](tsconfig.json)
- [vitest.config.mts](vitest.config.mts)

</details>



This guide serves as a high-level parent overview for developers contributing to or working with the LobeHub codebase. LobeHub is an open-source AI Agent framework built as a TypeScript monorepo combining Next.js 16, React 19, Electron, Hono APIs, and an extensive agent ecosystem [AGENTS.md:1-12](). 

As a parent page, this document outlines the overarching development architecture, workflows, and quality standards, pointing to detailed child pages for specific sub-topics.

---

## Project Structure and Conventions

The repository is organized as a `pnpm` workspace monorepo [AGENTS.md:32](). Deployable applications reside in `apps/` (such as `apps/server`, `apps/desktop`, and `apps/cli`), while shared libraries, database schemas, and AI runtimes reside in `packages/` [AGENTS.md:27-32](). Code follows a roots-vs-features structural split: lightweight routing entry points live under `src/app` or `src/spa`, while encapsulated domain components reside in `src/features/` [AGENTS.md:27-31]().

For detailed directory layouts, naming rules, and SPA entry points, see [Project Structure and Conventions](#13.1).

Sources:
- AGENTS.md:27-32

---

## Development Workflow

Local development supports multiple concurrent configurations, including frontend-only SPA development (`bun run dev:spa`), full-stack execution (`bun run dev`), and standalone backend services (`pnpm --filter @lobechat/server dev`) [AGENTS.md:37-50](). Package management relies on `pnpm`, with `bun` executing package scripts and `bunx` handling binaries [AGENTS.md:70-74](). Code changes undergo pre-commit quality enforcement via `bun run check` [AGENTS.md:77-83]().

For local setup, database migrations with Drizzle, and environment configuration via `.env.development`, see [Development Workflow](#13.2).

Sources:
- AGENTS.md:37-50
- AGENTS.md:70-74
- AGENTS.md:77-83

---

## Testing Strategy

Testing is implemented through a multi-layered approach: unit and integration tests are run via **Vitest** (configured in `vitest.config.mts`), while end-to-end verification uses **Playwright** and **Cucumber** in the `e2e/` directory [AGENTS.md:33](). Coverage reporting uses `v8`, and bug fixes require corresponding regression tests [AGENTS.md:77-80]().

For testing setup, mock utilities, and e2e testing probes, see [Testing Strategy](#13.3).

Sources:
- AGENTS.md:33
- AGENTS.md:77-80
- vitest.config.mts:1-167

---

## CI/CD Workflows Reference

GitHub Actions workflows govern release automation, test matrices, bundle size checks, Docker image publishing, database schema synchronizations, and automated internationalization updates. Pull requests are gated by automated validation scripts and code quality checks.

For complete details on job steps, required secrets, and release pipelines, see [CI/CD Workflows Reference](#13.4).

---

## Contributing Guidelines

Contributions follow a structured pull request lifecycle governed by commitlint conventions, gitmoji commit prefixes [AGENTS.md:67](), and changelog updates. Internationalization strings are maintained in default locale files under `packages/locales/src/default/` and auto-translated via CI workflows. Code style is enforced through ESLint, Stylelint, and TypeScript strict checks.

For comprehensive contribution rules and review standards, see [Contributing Guidelines](#13.5).

---

## CLI Tool (lh)

The command-line interface tool located in `apps/cli` provides administrative and developer commands (`lh`). It supports authentication, device daemon control, agent orchestration, task management, verification runs, evaluation workflows, and artifact operations.

For a full reference of available subcommands and shell completion, see [CLI Tool (lh)](#13.6).

---

## OpenAPI and External HTTP API

The OpenAPI-compliant HTTP REST API server located in `packages/openapi` provides a Hono-based service layer. It features authentication middleware supporting OIDC and API keys, route relay endpoints for OpenAI, Anthropic, and heterogeneous agents, and an accompanying client SDK.

For full API route documentation and external client usage, see [OpenAPI and External HTTP API](#13.7).

---

## Agent Skills System (.agents)

The `.agents` directory maintains modular instructions for AI coding agents (`SKILL.md`), covering React, TypeScript, state management, testing, and UX guidelines [AGENTS.md:14-21](). It also houses acceptance testing assets and chaos engineering scenarios.

For instructions on authoring and auditing skills, see [Agent Skills System (.agents)](#13.8).

---

## Bridging Natural Language Concepts to Code Entities

Below are two diagrams mapping natural language domain concepts to their exact code entities across the codebase.

### Diagram 1: Natural Language to Code Entity Space (Core Developer View)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AgentConfig["Agent Configuration"]
        ChatUI["Chat User Interface"]
        DesktopApp["Desktop Application"]
        DBLayer["Database & ORM"]
        AgentSkills["Agent Skills & Instructions"]
    end

    subgraph "Code_Entity_Space"
        LobeAgentConfig["LobeAgentConfig Type & Schema"]
        AgentSettingFeature["src/features/AgentSetting"]
        ConversationFeature["src/features/Conversation"]
        SpaWebEntry["src/spa/entry.web.tsx"]
        DesktopMainSrc["apps/desktop/src/main"]
        SpaDesktopEntry["src/spa/entry.desktop.tsx"]
        DrizzleDatabase["packages/database"]
        DrizzleMigrations["drizzle-kit migrations"]
        AgentsFolder[".agents/skills/"]
        SkillMdFile["SKILL.md Instruction Sets"]
    end

    AgentConfig --> LobeAgentConfig
    AgentConfig --> AgentSettingFeature
    ChatUI --> ConversationFeature
    ChatUI --> SpaWebEntry
    DesktopApp --> DesktopMainSrc
    DesktopApp --> SpaDesktopEntry
    DBLayer --> DrizzleDatabase
    DBLayer --> DrizzleMigrations
    AgentSkills --> AgentsFolder
    AgentSkills --> SkillMdFile
```

Sources:
- AGENTS.md:27-35
- tsconfig.json:1-83

---

### Diagram 2: Natural Language to Code Entity Space (Development Workflow View)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DevEnv["Development Environment"]
        DevScripts["Development Scripts"]
        DBSetup["Database Setup"]
        CodeStyle["Code Style & Lint"]
        Acceptance["Product Acceptance"]
        i18n["Localization Workflow"]
        GitWorkflow["Git & PR Workflow"]
        Testing["Testing Strategy"]
    end

    subgraph "Code_Entity_Space"
        DevEnvScripts["package.json scripts"]
        DrizzleMigrations["drizzle-kit migration scripts"]
        ESLintConfig["eslint.config.js & stylelint config"]
        AcceptanceSkill["acceptance skill in .agents"]
        LocalesFiles["packages/locales/src/default/"]
        GitConventions["AGENTS.md & CLAUDE.md"]
        BunScripts["bun run check"]
        VitestConfig["vitest.config.mts"]
        PlaywrightE2E["e2e/ directory"]
    end

    DevEnv --> DevEnvScripts
    DevScripts --> BunScripts
    DBSetup --> DrizzleMigrations
    CodeStyle --> ESLintConfig
    Acceptance --> AcceptanceSkill
    i18n --> LocalesFiles
    GitWorkflow --> GitConventions
    Testing --> VitestConfig
    Testing --> PlaywrightE2E
```

Sources:
- AGENTS.md:37-94
- vitest.config.mts:1-167

---

## Summary and Further Reading

This page summarizes the foundational architecture and workflow tooling of LobeHub. Refer to the child pages below for deep-dive technical documentation:

- [Project Structure and Conventions](#13.1)
- [Development Workflow](#13.2)
- [Testing Strategy](#13.3)
- [CI/CD Workflows Reference](#13.4)
- [Contributing Guidelines](#13.5)
- [CLI Tool (lh)](#13.6)
- [OpenAPI and External HTTP API](#13.7)
- [Agent Skills System (.agents)](#13.8)

Sources:
- AGENTS.md:1-12
- tsconfig.json:1-83
- vitest.config.mts:1-167

---


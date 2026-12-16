<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 12 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)

</details>



This document provides a comprehensive guide for developers who want to contribute to, extend, or deploy the `next-ai-draw-io` codebase. It covers the development environment setup, project structure, available tooling, and key development workflows.

For information about deploying the application to production environments, see [Configuration & Deployment](#11). For details about specific subsystems like the Chat API or Diagram Management, refer to sections [Backend: Chat API & AI Integration](#4) and [Diagram Management System](#6) respectively.

## Prerequisites and Quick Start

Before beginning development, ensure you have Node.js (v20 recommended) and npm installed.

**Quick Start Commands:**

```bash
# Clone and install dependencies
git clone https://github.com/DayuanJiang/next-ai-draw-io.git
cd next-ai-draw-io
npm install

# Configure environment variables
cp env.example .env.local
# Edit .env.local with your AI provider credentials

# Start development server
npm run dev
# Open http://localhost:6002
```

The development server runs on port 6002 with Turbopack for fast hot-reloading.

**Sources:** [.github/CONTRIBUTING.md:5-11]()

## Development Workflow

The project follows a standard Git-based workflow. For significant changes, it is recommended to open an issue first to discuss the proposal before writing code [.github/CONTRIBUTING.md:50-53]().

- **Local Development**: Use `npm run dev` for a hot-reloading environment [.github/CONTRIBUTING.md:10-11]().
- **Committing**: Git hooks via **Husky** run automatically on pre-commit to perform `lint-staged` (running Biome) and TypeScript type checks via `tsc --noEmit` [.husky/pre-commit:1-2]().
- **Pushing**: Pre-push hooks execute unit tests via `npm run test` if `node_modules` is present [.husky/pre-push:1-4]().

For details, see [Development Workflow](#12.1).

**Sources:** [.github/CONTRIBUTING.md:23-26](), [.github/CONTRIBUTING.md:50-53](), [.husky/pre-commit:1-2](), [.husky/pre-push:1-4]()

## Testing Strategy

The codebase maintains high reliability through a two-tiered testing approach:

1.  **Unit Testing**: Powered by **Vitest**. Run via `npm run test` [.github/CONTRIBUTING.md:34]().
2.  **E2E Testing**: Powered by **Playwright**. Run via `npm run test:e2e` [.github/CONTRIBUTING.md:35](). These tests use mocked API responses via `createMockSSEResponse` and `createMultiTurnMock` to avoid dependency on real AI providers during CI [tests/e2e/lib/helpers.ts:13](), [tests/e2e/lib/fixtures.ts:10]().

Key E2E coverage includes:
*   **Language Switching**: Verifying UI persistence across reloads and locale-specific URLs (e.g., `/ja`, `/zh`) [tests/e2e/language.spec.ts:21-104]().
*   **Iframe Interaction**: Ensuring the Draw.io embed loads successfully and responds to window resizing or toolbar actions [tests/e2e/iframe-interaction.spec.ts:13-122]().
*   **Multi-turn Conversations**: Validating that `messages` array history grows and is preserved across multiple diagram requests [tests/e2e/multi-turn.spec.ts:47-78]().
*   **Session Persistence**: Confirming that diagram state and model selection survive page reloads [tests/e2e/history-restore.spec.ts:105-189]().

For details, see [Testing Strategy](#12.2).

**Sources:** [.github/CONTRIBUTING.md:33-36](), [tests/e2e/language.spec.ts:10-104](), [tests/e2e/multi-turn.spec.ts:1-112](), [tests/e2e/iframe-interaction.spec.ts:12-123]()

## Code Quality & CI/CD

We use **Biome** for lightning-fast linting and formatting. The configuration in `biome.json` enforces a 4-space indent and recommended linting rules [biome.json:11-19](). It includes specific overrides to disable linting for generated UI components in `components/ui/**` [biome.json:69-82](). Git hooks via Husky are configured to run Biome checks on pre-commit [.github/CONTRIBUTING.md:24](), [.husky/pre-commit:1]().

**Continuous Integration (CI)**:
The project uses GitHub Actions to automate checks. Developers can run `npm run check` locally to simulate the CI linting environment [.github/CONTRIBUTING.md:20]().

For details, see [Code Quality & CI/CD](#12.3).

**Sources:** [biome.json:11-82](), [.github/CONTRIBUTING.md:15-21](), [.github/CONTRIBUTING.md:24](), [.husky/pre-commit:1]()

## Release Process

The project follows a structured release workflow involving versioning and distribution. This includes GitHub releases for the web application and desktop (Electron) versions, as well as npm distribution for the MCP server components.

For details, see [Release Process](#12.4).

## System Entity Map

The following diagrams bridge development concepts to the specific code entities and test files.

**Development-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Linter["Code Quality & Style"]
        Testing["Verification Logic"]
        GitHooks["Automation Hooks"]
        Config["Env Configuration"]
    end

    subgraph "Code Entity Space"
        Biome["biome.json"]
        Vitest["vitest.config.ts"]
        Playwright["playwright.config.ts"]
        HuskyPreCommit[".husky/pre-commit"]
        HuskyPrePush[".husky/pre-push"]
        EnvExample["env.example"]
    end

    Linter --- Biome
    Testing --- Vitest
    Testing --- Playwright
    GitHooks --- HuskyPreCommit
    GitHooks --- HuskyPrePush
    Config --- EnvExample
```
**Sources:** [biome.json:1-5](), [.husky/pre-commit:1-2](), [.husky/pre-push:1-4](), [.github/CONTRIBUTING.md:9-36]()

**E2E Test Coverage Map**
```mermaid
graph LR
    subgraph "Test Suites (tests/e2e/)"
        Lang["language.spec.ts"]
        Iframe["iframe-interaction.spec.ts"]
        History["history-restore.spec.ts"]
        Multi["multi-turn.spec.ts"]
        Settings["settings.spec.ts"]
    end

    subgraph "App Features & Components"
        i18n["i18n / Dictionary"]
        DrawIO["react-drawio / iframe"]
        Persistence["LocalStorage / Session"]
        AI["AI SDK / /api/chat"]
        UI["SettingsDialog / Radix UI"]
    end

    Lang --> i18n
    Iframe --> DrawIO
    History --> Persistence
    Multi --> AI
    Settings --> UI
```
**Sources:** [tests/e2e/language.spec.ts:10-12](), [tests/e2e/iframe-interaction.spec.ts:12-13](), [tests/e2e/history-restore.spec.ts:15-16](), [tests/e2e/multi-turn.spec.ts:13-14](), [tests/e2e/settings.spec.ts:3-4]()

---


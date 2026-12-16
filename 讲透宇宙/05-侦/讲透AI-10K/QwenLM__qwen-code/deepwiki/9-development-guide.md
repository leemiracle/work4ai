<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.qwen/skills/bugfix/SKILL.md](.qwen/skills/bugfix/SKILL.md)
- [.qwen/skills/feat-dev/SKILL.md](.qwen/skills/feat-dev/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/design/2026-05-21-memory-pressure-monitor-design.md](docs/design/2026-05-21-memory-pressure-monitor-design.md)
- [docs/design/2026-05-21-memory-pressure-monitor-design.zh-CN.md](docs/design/2026-05-21-memory-pressure-monitor-design.zh-CN.md)
- [docs/design/2026-05-26-daemon-logger-design.md](docs/design/2026-05-26-daemon-logger-design.md)
- [docs/design/2026-05-27-daemon-workspace-service-design.md](docs/design/2026-05-27-daemon-workspace-service-design.md)
- [docs/design/2026-06-13-file-history-snapshot-persistence.md](docs/design/2026-06-13-file-history-snapshot-persistence.md)
- [docs/design/2026-06-15-simulated-sed-file-history.md](docs/design/2026-06-15-simulated-sed-file-history.md)
- [docs/design/2026-06-23-fix-conflicts-command.md](docs/design/2026-06-23-fix-conflicts-command.md)
- [docs/design/2026-06-24-daemon-clientid-self-heal-design.md](docs/design/2026-06-24-daemon-clientid-self-heal-design.md)
- [docs/developers/architecture.md](docs/developers/architecture.md)
- [docs/developers/contributing.md](docs/developers/contributing.md)
- [packages/cli/src/config/sandboxConfig.test.ts](packages/cli/src/config/sandboxConfig.test.ts)
- [packages/cli/src/config/sandboxConfig.ts](packages/cli/src/config/sandboxConfig.ts)
- [packages/cli/src/utils/package.ts](packages/cli/src/utils/package.ts)
- [scripts/build_sandbox.js](scripts/build_sandbox.js)
- [scripts/create_alias.sh](scripts/create_alias.sh)
- [scripts/tests/build-sandbox-output.test.js](scripts/tests/build-sandbox-output.test.js)

</details>



This guide provides an orientation to the development process for contributors to qwen-code. It covers repository setup, development workflows, testing strategies, and extension points. For detailed information about specific topics, see the child pages:

| Section | Page | Topics |
|---------|------|--------|
| [Build System and Scripts](#9.1) | 9.1 | `esbuild` configuration, workspace scripts, sandbox image build, packaging, lockfile checks |
| [CI/CD and Release Workflows](#9.2) | 9.2 | GitHub Actions CI pipelines, workflow size baselines, Docker image publish, release automation |
| [Testing Infrastructure](#9.3) | 9.3 | Vitest unit/integration/E2E tests, coverage, concurrent runner, visual regression |
| [Creating Extensions](#9.4) | 9.4 | Extension manifest (`qwen-extension.json`), `ExtensionManager`, command loaders, marketplace |
| [Tool Development Guide](#9.5) | 9.5 | `DeclarativeTool`, `ToolInvocation`, `ToolRegistry`, schema authoring and validation |
| [Internationalization](#9.6) | 9.6 | Locale files, adding languages, `check-i18n` script, Web Shell i18n |
| [SDK Reference](#9.7) | 9.7 | TypeScript, Python, and Java SDKs, `ProcessTransport`, daemon clients |
| [Documentation Site and Design Docs](#9.8) | 9.8 | `docs/design` corpora, Next.js documentation site, bilingual design doc standards |

For user-facing documentation about using qwen-code, see [Getting Started](#2).

Sources: [CONTRIBUTING.md:1-136](), [docs/developers/architecture.md:1-94]()

## Prerequisites

**Required:**
- **Node.js:**
    - **Development:** Please use Node.js `>=22`. Ink 7 (used by the TUI) requires Node 22, and `react@^19.2.0` is the matching peer [CONTRIBUTING.md:93-94](). You can use a tool like [nvm](https://github.com/nvm-sh/nvm) to manage Node.js versions [CONTRIBUTING.md:94]().
    - **Production:** For running the CLI in a production environment, any version of Node.js `>=22` is acceptable [CONTRIBUTING.md:95]().
- **Git** [CONTRIBUTING.md:96]().

**Optional:**
- **Docker or Podman:** Required for building the sandbox container and container-based isolation [CONTRIBUTING.md:123](), [packages/cli/src/config/sandboxConfig.ts:25-29]().
- **macOS Seatbelt:** Alternative sandboxing provider (`sandbox-exec`) for macOS users [CONTRIBUTING.md:123]().

Sources: [CONTRIBUTING.md:91-97](), [CONTRIBUTING.md:121-124](), [packages/cli/src/config/sandboxConfig.ts:25-29]()

## Repository Architecture

qwen-code is organized as an npm workspace monorepo [docs/developers/architecture.md:3](). The build process manages dependencies across core logic, UI templates, SDKs, and end-user applications [docs/developers/architecture.md:78-94]().

### Monorepo Structure and Dependencies

The following diagram illustrates the relationship between the primary packages and how they are bundled into the final application.

Title: "Package Dependency and Build Flow"
```mermaid
graph TD
    subgraph "Foundation"
        Core["packages/core"]
    end
    
    subgraph "UI & Templates"
        WebTemplates["packages/web-templates"]
    end

    subgraph "End-User Applications"
        CLI["packages/cli"]
        VSCode["packages/vscode-ide-companion"]
    end

    subgraph "SDKs"
        SDK_TS["packages/sdk-typescript"]
        SDK_PY["packages/sdk-python"]
        SDK_JA["packages/sdk-java"]
    end

    Core --> CLI
    WebTemplates --> CLI
    CLI --> VSCode
    Core --> SDK_TS
    Core --> SDK_PY
    Core --> SDK_JA
```

Sources: [CONTRIBUTING.md:149-155](), [docs/developers/architecture.md:27-71]()

## Development Environment Setup

### Initial Setup

To clone the repository and install workspace dependencies using the pinned pnpm version:

```bash
git clone https://github.com/QwenLM/qwen-code.git
cd qwen-code

# Install all workspace dependencies with frozen lockfile
corepack pnpm install --frozen-lockfile [CONTRIBUTING.md:110]()

# Build all packages
npm run build [CONTRIBUTING.md:116]()
```

For setting up additional Git worktrees efficiently without full re-installs, developers can utilize `node scripts/setup-worktree.js` [AGENTS.md:104-107]().

Sources: [CONTRIBUTING.md:100-119](), [AGENTS.md:104-107]()

### Code Quality and CI Workflows

The project maintains code quality through automated checks. Before submitting a PR, developers should ensure that all automated checks are passing by running `npm run preflight` [CONTRIBUTING.md:44]().

**Key Quality Commands:**
- **Linting:** `npm run lint` executes ESLint to enforce code style and best practices [AGENTS.md:161]().
- **Formatting:** `npm run format` applies Prettier rules [AGENTS.md:163]().
- **Testing:** Package-specific unit tests run via Vitest [AGENTS.md:112-117]().

Sources: [CONTRIBUTING.md:42-45](), [AGENTS.md:158-167]()

## Key Development Scripts

### Build and Preparation Scripts

| Script | Purpose | Implementation |
|--------|---------|----------------|
| `npm run build` | Compiles TypeScript across all packages | [CONTRIBUTING.md:116-119]() |
| `npm run build:all` | Builds packages and the sandbox container | [CONTRIBUTING.md:128-129]() |
| `npm run bundle` | Creates a single-file CLI distributable via `esbuild` | [AGENTS.md:65-66]() |
| `npm run prepare:package` | Prepares `dist/` with metadata and assets | [Dockerfile:33-34]() |
| `npm run clean` | Removes build artifacts and `dist` directories | [Makefile:45-46]() |

Sources: [CONTRIBUTING.md:116-132](), [Dockerfile:27-35](), [Makefile:3-59]()

### Sandbox Image Construction

The sandbox environment is built using `scripts/build_sandbox.js` [scripts/build_sandbox.js:34-62]() which invokes `npm run build`, `npm run bundle`, and packs the CLI into a `.tgz` file before building the container image via `docker` or `podman` [scripts/build_sandbox.js:93-185](). The `Dockerfile` uses a multi-stage build, first installing build dependencies like `python3` and `make` to bundle the package, then producing a slim runtime container image [Dockerfile:1-82]().

Sources: [scripts/build_sandbox.js:1-185](), [Dockerfile:1-82]()

## Core Development Concepts

### Sandboxing Environment

Sandboxing is highly recommended for development to isolate tool execution. The `getSandboxCommand` function determines the provider based on environment variables, settings, and platform availability [packages/cli/src/config/sandboxConfig.ts:112-164]():
- **macOS Seatbelt:** Default for macOS if `sandbox-exec` is available [packages/cli/src/config/sandboxConfig.ts:83-85]().
- **Docker/Podman:** Enabled via `QWEN_SANDBOX=true` or CLI flags [packages/cli/src/config/sandboxConfig.ts:136-144]().
- **Internal Check:** If the `SANDBOX` environment variable is already set, the system assumes it is already running inside a container and disables further sandboxing [packages/cli/src/config/sandboxConfig.ts:131-133]().

Sources: [packages/cli/src/config/sandboxConfig.ts:83-144](), [CONTRIBUTING.md:121-124]()

### Resource Resolution and System Architecture

The following diagrams bridge natural language concepts to their precise code entities within the monorepo.

Title: "Resource Resolution Map"
```mermaid
graph LR
    subgraph "Natural Language Space"
        LOC["Locale Translations"]
        SKILL["Bundled Skills"]
        SB_PROF["Sandbox Profiles"]
        BIN["Native Binaries"]
        DOCKER["Sandbox Container"]
    end

    subgraph "Code Entity Space"
        LOC_FILES["packages/core/src/i18n/*.ts"]
        SKILL_DIR[".qwen/skills/"]
        SB_SB["packages/cli/src/utils/sandbox-macos-restrictive-proxied.sb"]
        BIN_TGZ["dist/*.tgz"]
        DOCKER_FILE["Dockerfile"]
    end

    LOC --> LOC_FILES
    SKILL --> SKILL_DIR
    SB_PROF --> SB_SB
    BIN --> BIN_TGZ
    DOCKER --> DOCKER_FILE
```

Sources: [scripts/build_sandbox.js:98-110](), [Dockerfile:1-75]()

Title: "Agent Execution and Surface Map"
```mermaid
graph TB
    subgraph "Surfaces"
        TUI["Interactive TUI / CLI"]
        WEB["Web Shell"]
        IDE["IDE Extensions"]
    end

    subgraph "Hosts"
        CLI["packages/cli"]
        SERVE["qwen serve"]
        BRIDGE["packages/acp-bridge"]
    end

    subgraph "Runtime Core"
        CORE["packages/core"]
    end

    TUI --> CLI
    WEB --> SERVE
    IDE --> SERVE
    CLI --> CORE
    SERVE --> BRIDGE
    BRIDGE --> CORE
```

Sources: [docs/developers/architecture.md:27-71]()

## Testing Infrastructure Orientation

qwen-code uses a multi-tiered testing strategy. Unit tests are located within `packages/core` and `packages/cli` and executed via Vitest [AGENTS.md:83-117](). Integration tests validate end-to-end functionality and can be executed via package-specific scripts [AGENTS.md:137-156]().

**Test Execution Overview**
| Component | Scope | Command |
|-----------|-------|---------|
| Unit Tests | Package-level logic (`packages/core`, `packages/cli`) | `npx vitest run` [AGENTS.md:112-117]() |
| Integration Tests | End-to-end interactive and CLI behavior | `npm run test:integration:cli:sandbox:none` [AGENTS.md:144-146]() |

Sources: [AGENTS.md:83-156]()

## Contributing Guidelines

### Pull Request Process

1. **Issue First:** All PRs must be linked to an existing issue [CONTRIBUTING.md:17-19]().
2. **Small PRs:** Favor small, atomic PRs; split PRs exceeding 1,200 lines [CONTRIBUTING.md:28-36]().
3. **Drafts:** Use GitHub's **Draft Pull Request** feature for early feedback [CONTRIBUTING.md:38-40]().
4. **Checks Pass:** Run `npm run preflight` before submission [CONTRIBUTING.md:42-44]().
5. **Update Documentation & Design Docs:** User-facing changes require updates in `/docs`, and new design documents must include both English (`<name>.md`) and Simplified Chinese (`<name>.zh-CN.md`) versions [docs/developers/contributing.md:46-54]().
6. **Visual Demos:** Attach a screenshot or video showing the change in action [CONTRIBUTING.md:50-58]().
7. **Conventional Commits:** Follow the Conventional Commits standard for commit messages [CONTRIBUTING.md:60-67]().

Sources: [CONTRIBUTING.md:1-83](), [docs/developers/contributing.md:46-54]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 6 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/pr-creator/SKILL.md](.gemini/skills/pr-creator/SKILL.md)
- [GEMINI.md](GEMINI.md)
- [docs/integration-tests.md](docs/integration-tests.md)
- [evals/subagents.eval.ts](evals/subagents.eval.ts)
- [integration-tests/globalSetup.ts](integration-tests/globalSetup.ts)
- [integration-tests/tsconfig.json](integration-tests/tsconfig.json)
- [packages/core/src/test-utils/index.ts](packages/core/src/test-utils/index.ts)
- [packages/core/src/test-utils/mock-tool.ts](packages/core/src/test-utils/mock-tool.ts)
- [packages/test-utils/index.ts](packages/test-utils/index.ts)
- [packages/test-utils/src/fixtures/agents.ts](packages/test-utils/src/fixtures/agents.ts)
- [packages/test-utils/src/index.ts](packages/test-utils/src/index.ts)
- [scripts/deflake.js](scripts/deflake.js)

</details>



## Purpose and Scope

This page provides an overview of the development environment, repository structure, and common workflows for contributors working on the Gemini CLI codebase. It covers monorepo organization, package dependencies, build systems, testing infrastructures, CI/CD pipelines, and repository automation tools.

For detailed information about specific development topics, see the following child pages:
- **Development Setup**: Explain how to set up a development environment, run the CLI from source, and development workflows. See [Development Setup](#6.1).
- **Build System and Bundling**: Document `esbuild` configuration, bundling process, WASM/ripgrep handling, environment variable injection, and artifacts. See [Build System and Bundling](#6.2).
- **Testing Infrastructure**: Explain test utilities, `vitest` configuration, unit tests, integration tests, sandbox tests, mock systems, and the `TestRig` harness. See [Testing Infrastructure](#6.3).
- **Behavioral Evaluations (Evals)**: Document the evals framework for testing model behavior, `evalTest` helper, `ALWAYS_PASSES` vs `USUALLY_PASSES` policies, promotion process, and nightly reporting. See [Behavioral Evaluations (Evals)](#6.4).
- **Performance and Memory Testing**: Document regression test harnesses (`PerfTestHarness`, `MemoryTestHarness`), baseline management, IQR filtering, and nightly CI integration. See [Performance and Memory Testing](#6.5).
- **CI/CD and Release Process**: Document continuous integration, release channels (`@preview`, `@latest`, `@nightly`), patch release workflow, and deployment pipeline. See [CI/CD and Release Process](#6.6).
- **Repository Automation and Caretaker Agent**: Document repo automation tooling: GitHub Actions for issue/PR triage, `.github/scripts` helpers, Cloud Run services, and `.gemini/` maintenance skills. See [Repository Automation and Caretaker Agent](#6.7).

Sources: [GEMINI.md:1-96]()

---

## Repository Structure

The Gemini CLI is organized as a monorepo using npm workspaces [GEMINI.md:20](). The repository contains multiple packages that work together to provide the complete CLI experience, shared utilities, and integration components.

### Monorepo Architecture

```mermaid
graph TB
    subgraph "Root_Package"
        Root["@google/gemini-cli<br/>(root package.json)"]
    end
    
    subgraph "Core_Packages"
        CLI["@google/gemini-cli<br/>packages/cli/"]
        Core["@google/gemini-cli-core<br/>packages/core/"]
        SDK["@google/gemini-cli-sdk<br/>packages/sdk/"]
    end
    
    subgraph "Server_Packages"
        A2A["@google/gemini-cli-a2a-server<br/>packages/a2a-server/"]
    end
    
    subgraph "Integration_Packages"
        VSCode["gemini-cli-vscode-ide-companion<br/>packages/vscode-ide-companion/"]
    end
    
    subgraph "Development_Packages"
        TestUtils["@google/gemini-cli-test-utils<br/>packages/test-utils/"]
        Devtools["@google/gemini-cli-devtools<br/>packages/devtools/"]
    end
    
    Root --> CLI
    Root --> Core
    Root --> SDK
    Root --> A2A
    Root --> VSCode
    Root --> TestUtils
    Root --> Devtools
    
    CLI --> Core
    A2A --> Core
    SDK --> Core
    TestUtils --> Core
    Devtools --> CLI
```

Sources: [GEMINI.md:20-30]()

### Package Descriptions

| Package | Purpose |
|---------|---------|
| `@google/gemini-cli` | Main CLI application with terminal UI (`Ink`/`React`), input processing, and display rendering [GEMINI.md:21-22](). |
| `@google/gemini-cli-core` | Backend logic, API orchestration (`GeminiClient`), prompt construction, and tool execution [GEMINI.md:23-24](). |
| `@google/gemini-cli-sdk` | Programmatic SDK for embedding Gemini CLI capabilities [GEMINI.md:26](). |
| `@google/gemini-cli-a2a-server` | Experimental Agent-to-Agent server protocol implementation [GEMINI.md:25](). |
| `gemini-cli-vscode-ide-companion` | VS Code extension pairing with the CLI [GEMINI.md:29](). |
| `@google/gemini-cli-test-utils` | Shared test utilities, test rig, and regression test harnesses [GEMINI.md:28](). |
| `@google/gemini-cli-devtools` | Integrated developer tools including network and console inspectors [GEMINI.md:27](). |

Sources: [GEMINI.md:20-30]()

---

## Development Workflow

### Contributing Code

The project follows a standard contribution process. Contributors are required to sign the Google CLA [GEMINI.md:69-70]() and follow [Conventional Commits](https://www.conventionalcommits.org/) standards [GEMINI.md:74-75]().

1.  **Environment Setup**: Use Node.js >=20.0.0 (recommended ~20.19.0) [GEMINI.md:13]().
2.  **Dependencies**: Run `npm install` to set up workspace links [GEMINI.md:33]().
3.  **Development**: Make changes and run `npm run start` or `npm run debug` (which enables the Node.js inspector) [GEMINI.md:37-38]().
4.  **Pull Requests**: Use the `pr-creator` skill [.gemini/skills/pr-creator/SKILL.md:1-6]() which enforces branch management, preflight checks, and template adherence [.gemini/skills/pr-creator/SKILL.md:13-62]().
5.  **Verification**: Run `npm run preflight` to execute clean, install, build, lint, type check, and unit tests [GEMINI.md:57-64]().

Sources: [GEMINI.md:13-81](), [.gemini/skills/pr-creator/SKILL.md:1-93]()

### Common Development Commands

| Command | Purpose |
|---------|---------|
| `npm run build:all` | Builds packages, sandbox containers, and VS Code companion [GEMINI.md:34-35](). |
| `npm run bundle` | Creates the release bundle via `esbuild` [GEMINI.md:39](). |
| `npm run test` | Runs unit tests across all packages using `vitest` [GEMINI.md:45](). |
| `npm run test:e2e` | Runs end-to-end integration tests [GEMINI.md:46](), [docs/integration-tests.md:32-36](). |
| `npm run test:perf` | Runs performance regression tests against baselines [GEMINI.md:52](), [docs/integration-tests.md:173-176](). |
| `npm run test:memory` | Runs memory regression tests against baselines [GEMINI.md:50](), [docs/integration-tests.md:132-135](). |
| `npm run clean` | Removes build artifacts and distribution directories [GEMINI.md:40](). |

Sources: [GEMINI.md:33-66](), [docs/integration-tests.md:32-176]()

---

## Build System and Bundling

The build process transforms TypeScript source files into optimized distribution artifacts using `esbuild` [GEMINI.md:18](). For details on esbuild configuration, bundling workflows, WASM/ripgrep binary packaging, environment variable injection, and output artifacts, see [Build System and Bundling](#6.2).

### Build and Asset Aggregation

```mermaid
graph TD
    subgraph "Source_Space"
        TS["TypeScript (.ts/.tsx)"]
        Assets["Assets (.sb/.toml/.md)"]
    end

    subgraph "Process_Space"
        Build["npm run build"]
        Bundle["npm run bundle"]
    end

    subgraph "Artifact_Space"
        Dist["packages/*/dist/"]
        Standalone["/bundle/gemini.js"]
    end

    TS --> Build
    Build --> Dist
    Dist --> Bundle
    Assets --> Bundle
    Bundle --> Standalone
```

Sources: [GEMINI.md:34-39](), [docs/integration-tests.md:17-22]()

---

## Testing Infrastructure and Quality Assurance

The project employs a multi-tiered testing strategy spanning unit tests, integration test suites, and behavior evaluations. For details on test utilities, `vitest` configuration, sandbox execution modes, and the `TestRig` harness, see [Testing Infrastructure](#6.3).

### Behavioral Evaluations (Evals)

Evals test model behavior against defined policies using the `evalTest` helper [evals/subagents.eval.ts:83]():
- **ALWAYS_PASSES**: Core deterministic checks that must pass 100% of the time.
- **USUALLY_PASSES**: Behavioral assertions involving model reasoning and tool use under non-deterministic conditions [evals/subagents.eval.ts:83]().

For details on the evals framework, policies, and nightly reporting, see [Behavioral Evaluations (Evals)](#6.4).

### Performance and Memory Testing

Specialized regression test harnesses monitor resource consumption:
- **Memory Testing**: `MemoryTestHarness` in `@google/gemini-cli-test-utils` tracks heap growth, enforces median snapshots, and compares against `memory-tests/baselines.json` [docs/integration-tests.md:120-159]().
- **Performance Testing**: `PerfTestHarness` measures wall-clock time (`performance.now()`), CPU usage, and event loop delay with IQR outlier filtering against `perf-tests/baselines.json` [docs/integration-tests.md:160-201]().

For details on baseline management and CI integration, see [Performance and Memory Testing](#6.5).

Sources: [docs/integration-tests.md:120-201](), [evals/subagents.eval.ts:83-230](), [packages/test-utils/src/index.ts:1-15]()

---

## CI/CD and Release Process

Continuous integration workflows validate pull requests and commit hashes across multiple OS and sandbox matrices. The release pipeline publishes packages across multiple release channels:
- **@preview**: Published weekly on Tuesdays for early testing.
- **@latest**: Stable channel promoted from preview releases.
- **@nightly**: Daily builds from the `main` branch.

For details on deployment pipelines and patch workflows, see [CI/CD and Release Process](#6.6).

Sources: [GEMINI.md:50-53]()

---

## Repository Automation and Caretaker Agent

The repository utilizes automated tooling to streamline maintenance and community contributions:
- **GitHub Actions**: Automated workflows for issue and pull request triage, labeling, and duplication checks.
- **Helper Scripts**: Automation utilities located in `.github/scripts/` and `scripts/`.
- **Caretaker Agent**: Cloud Run services handling ingestion, triage worker queues, and egress operations alongside `gemini-cli-bot` metrics.
- **Maintenance Skills**: Dedicated `.gemini/` skill folders (like `pr-creator`) used by agents and developers for documentation maintenance [.gemini/skills/pr-creator/SKILL.md:1-6]().

For details on configuring and running repository automation services, see [Repository Automation and Caretaker Agent](#6.7).

Sources: [.gemini/skills/pr-creator/SKILL.md:1-93]()

---


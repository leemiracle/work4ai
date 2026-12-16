<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This guide provides information for developers who want to contribute to or modify the skills CLI. It covers local development setup, the build system, testing, code quality tools, and the development workflow.

For architectural details about how the system works internally, see [Architecture and Implementation](#5). For information about using the CLI as an end user, see [Getting Started](#2).

---

## Prerequisites

The skills CLI requires the following development environment:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | >= 22.20.0 | Runtime environment [package.json:144-146]() |
| pnpm | 10.17.1 | Package manager [package.json:147]() |
| Git | Any recent version | Version control and skill cloning [package.json:120-122]() |

**Sources:** [package.json:120-122](), [package.json:144-147]()

---

## Initial Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/vercel-labs/skills.git
cd skills
pnpm install
```

The `pnpm install` command will:
1. Install all dependencies listed in `package.json` [package.json:129-151]()
2. Trigger the `prepare` script via the `husky` hook setup [package.json:24]()
3. Configure Git hooks for pre-commit formatting [package.json:29-33]()

**Sources:** [package.json:24](), [package.json:29-33](), [package.json:129-151]()

---

## Development Workflow Overview

The following diagram illustrates the typical development workflow from code changes through testing to publication:

"Development Workflow"
```mermaid
flowchart TD
    subgraph "LocalDevelopment"
        ["Edit TypeScript files"] --> ["Run: pnpm dev"]
        ["Run: pnpm dev"] --> ["Execute src/cli.ts"]
        ["Edit TypeScript files"] --> ["Run: pnpm format"]
    end
    
    subgraph "PreCommit"
        ["git add files"] --> ["Husky pre-commit hook"]
        ["Husky pre-commit hook"] --> ["lint-staged"]
        ["lint-staged"] --> ["prettier --write"]
    end
    
    subgraph "TestingValidation"
        ["Run: pnpm type-check"] --> ["tsc --noEmit"]
        ["Run: pnpm test"] --> ["vitest"]
        ["Run: pnpm format:check"] --> ["prettier --check"]
    end
    
    subgraph "BuildProcess"
        ["scripts/generate-licenses.ts"] --> ["Create ThirdPartyNoticeText.txt"]
        ["obuild"] --> ["Bundle TypeScript"]
        ["Bundle TypeScript"] --> ["Output: dist/"]
        ["Bundle TypeScript"] --> ["Output: bin/cli.mjs"]
    end
    
    subgraph "Publishing"
        ["prepublishOnly hook"] --> ["pnpm build"]
        ["pnpm build"] --> ["npm publish"]
        ["pnpm build"] --> ["pnpm publish:snapshot"]
    end
```

**Sources:** [package.json:16-28](), [package.json:29-33]()

---

## Key NPM Scripts

The project defines several npm scripts for common development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `node src/cli.ts` | Execute CLI directly from source [package.json:19]() |
| `build` | `node scripts/generate-licenses.ts && obuild` | Generate licenses and bundle with `obuild` [package.json:17]() |
| `test` | `vitest` | Run test suite with `vitest` [package.json:25]() |
| `type-check` | `tsc --noEmit` | Validate TypeScript types [package.json:26]() |
| `format` | `prettier --write ...` | Format all TypeScript files [package.json:22]() |
| `format:check` | `prettier --check ...` | Check if files are formatted correctly [package.json:23]() |
| `generate-licenses` | `node scripts/generate-licenses.ts` | Generate third-party license notices [package.json:18]() |
| `prepublishOnly` | `npm run build` | Automatically build before publishing [package.json:21]() |
| `publish:snapshot` | `npm version prerelease ...` | Publish snapshot prerelease version [package.json:27]() |
| `prepare` | `husky` | Install Git hooks via `husky` [package.json:24]() |
| `exec:test` | `node scripts/execute-tests.ts` | Execute specific test runners [package.json:20]() |

**Sources:** [package.json:16-28]()

---

## Running the CLI in Development Mode

During development, use `pnpm dev` to execute the CLI directly from TypeScript source files without building:

```bash
pnpm dev add vercel-labs/agent-skills --list
pnpm dev list
pnpm dev check
```

The `dev` script targets `src/cli.ts` [package.json:19](). This approach uses Node.js to execute the source directly, bypassing the build step for faster iteration.

**Sources:** [package.json:19]()

---

## Build System Architecture

The following diagram shows how the build system transforms source files into the distributable package:

"Build Pipeline"
```mermaid
flowchart LR
    subgraph "SourceFiles"
        ["src/cli.ts"]
        ["scripts/generate-licenses.ts"]
        ["package.json"]
    end
    
    subgraph "BuildTools"
        ["scripts/generate-licenses.ts"]
        ["obuild"]
        ["tsc --noEmit"]
    end
    
    subgraph "BuildOutputs"
        ["dist/"]
        ["bin/cli.mjs"]
        ["ThirdPartyNoticeText.txt"]
    end
    
    subgraph "PackageContents"
        ["dist/"]
        ["bin/"]
        ["README.md"]
        ["ThirdPartyNoticeText.txt"]
    end

    ["src/cli.ts"] --> ["obuild"]
    ["package.json"] --> ["scripts/generate-licenses.ts"]
    ["scripts/generate-licenses.ts"] --> ["ThirdPartyNoticeText.txt"]
    ["obuild"] --> ["dist/"]
    ["obuild"] --> ["bin/cli.mjs"]
    ["src/cli.ts"] --> ["tsc --noEmit"]
```

The build process consists of two main steps:

1.  **License Generation**: The `scripts/generate-licenses.ts` script aggregates third-party license texts into `ThirdPartyNoticeText.txt` [package.json:14, 18]().
2.  **Code Bundling**: `obuild` compiles and bundles TypeScript source files into JavaScript output in `dist/` and `bin/` [package.json:17](). The binary entry point is mapped to `./bin/cli.mjs` [package.json:7-8]().

For detailed configuration, see [Build System](#6.2).

**Sources:** [package.json:6-18]()

---

## Code Quality and Pre-Commit Hooks

The project uses automated code quality tools integrated into the Git workflow:

"Pre-Commit Workflow"
```mermaid
flowchart TD
    subgraph "DeveloperActions"
        ["Edit files"] --> ["git add files"]
        ["git add files"] --> ["git commit"]
    end
    
    subgraph "HuskyHookSystem"
        ["git commit"] --> [".husky/pre-commit"]
    end
    
    subgraph "LintStaged"
        [".husky/pre-commit"] --> ["Filter staged files"]
        ["Filter staged files"] --> ["src/**/*.ts"]
        ["Filter staged files"] --> ["scripts/**/*.ts"]
        ["Filter staged files"] --> ["tests/**/*.ts"]
    end
    
    subgraph "PrettierExecution"
        ["src/**/*.ts"] --> ["prettier --write"]
        ["scripts/**/*.ts"] --> ["prettier --write"]
        ["tests/**/*.ts"] --> ["prettier --write"]
        ["prettier --write"] --> ["git add"]
    end
    
    subgraph "CommitOutcome"
        ["git add"] --> ["Commit succeeds"]
    end
```

### Husky Configuration

The `prepare` script installs Git hooks via `husky` when dependencies are installed [package.json:24](). The pre-commit hook runs `lint-staged` to format only staged files [package.json:29-33]().

### Lint-Staged Configuration

The `lint-staged` configuration in `package.json` defines which files are formatted on commit:

```json
{
  "lint-staged": {
    "src/**/*.ts": "prettier --write",
    "scripts/**/*.ts": "prettier --write",
    "tests/**/*.ts": "prettier --write"
  }
}
```

**Sources:** [package.json:29-33]()

For more details on code quality tools, see [Code Quality and Formatting](#6.4).

---

## Testing

The project uses `vitest` as its primary test runner [package.json:140]().

```bash
# Run all tests
pnpm test

# Run a specific test file
pnpm test src/test-utils.test.ts
```

The `test` script triggers `vitest` [package.json:25](). Developers can also run `type-check` to ensure type safety without full compilation using `tsc --noEmit` [package.json:26]().

### Test Utilities

The codebase provides `src/test-utils.ts` for integration testing of the CLI. Key utilities include:

*   `runCli`: Executes the CLI in an isolated environment with a temporary home directory [src/test-utils.ts:99-125]().
*   `runCliWithInput`: Similar to `runCli` but allows providing standard input for interactive prompts [src/test-utils.ts:132-156]().
*   `createIsolatedTestEnvironment`: Sets up environment variables to prevent tests from leaking into the developer's real agent configuration [src/test-utils.ts:82-97]().

The test environment specifically scrubs `AGENT_DETECTION_ENV_VARS` such as `CLAUDE_CODE`, `CURSOR_AGENT`, and `GEMINI_CLI` to ensure deterministic behavior [src/test-utils.ts:13-44]().

"CLI Testing Integration"
```mermaid
flowchart TD
    subgraph "TestRunner"
        ["vitest"] --> ["src/test-utils.test.ts"]
    end
    
    subgraph "TestUtilities"
        ["src/test-utils.test.ts"] --> ["runCli"]
        ["runCli"] --> ["createIsolatedTestEnvironment"]
        ["createIsolatedTestEnvironment"] --> ["mkdtempSync"]
        ["createIsolatedTestEnvironment"] --> ["createTestHomeEnvironment"]
    end
    
    subgraph "CLIExecution"
        ["runCli"] --> ["execFileSync"]
        ["execFileSync"] --> ["src/cli.ts"]
    end
```

For detailed testing information, see [Testing](#6.3).

**Sources:** [package.json:25-26](), [package.json:140](), [src/test-utils.ts:13-44](), [src/test-utils.ts:82-156](), [src/test-utils.test.ts:1-37]()

---

## Agent Sync Scripts

The project includes utility scripts for maintaining the consistency of the agent registry. These scripts ensure that the `package.json` keywords [package.json:34-117]() remain in sync with the agents supported by the CLI.

For details, see [Agent Sync Scripts](#6.6).

**Sources:** [package.json:34-117]()

---

## License Management

The project includes a custom license generation script to ensure compliance for bundled dependencies. It scans the project and aggregates licenses into `ThirdPartyNoticeText.txt` [package.json:14-18]().

For details, see [License Management](#6.5).

**Sources:** [package.json:14-18]()

---

## Publishing and Releases

Releases are handled via standard npm workflows, with a special snapshot script for prereleases.

```bash
# Snapshot release
pnpm publish:snapshot
```

This increments the version with a `snapshot` suffix and publishes to the snapshot tag [package.json:27](). All builds are triggered automatically via `prepublishOnly` [package.json:21]().

For detailed publishing information, see [Publishing and Releases](#6.7).

**Sources:** [package.json:21](), [package.json:27]()

---

## Project Structure and Contributing

For information on the repository layout and module organization, see [Project Structure](#6.1). Guidelines for contributing to the project, including agent requests and bug reports, can be found in [Contributing](#6.8).

---


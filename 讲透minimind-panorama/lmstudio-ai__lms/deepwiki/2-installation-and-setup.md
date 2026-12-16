<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 2 Installation and Setup · fetched 2026-11-26 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.nvmrc](.nvmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)
- [src/openUrl.ts](src/openUrl.ts)
- [src/subcommands/bootstrap.ts](src/subcommands/bootstrap.ts)

</details>



This page explains how to install the `lms` CLI tool, bootstrap it into the system PATH, and covers Node.js version requirements and the build process for development.

## Installation Methods

### Bundled with LM Studio

The `lms` CLI is distributed as part of LM Studio version 0.2.22 and newer. The package is published as `@lmstudio/lms-cli` [package.json:2-3](). The binary entry point is defined in the `bin` field as `dist/index.js` [package.json:7-7]().

Sources: [README.md:15-17](), [package.json:1-8]()

### Manual PATH Installation

If the CLI is not accessible in your PATH after installing LM Studio, run:

```bash
npx lmstudio install-cli
```

This invokes the installation logic to add the CLI to your system PATH [README.md:19-19](). After running this command, open a new terminal window for the PATH changes to take effect [README.md:21-21]().

Sources: [README.md:19-21]()

## Node.js Version Requirements

The CLI has specific Node.js version requirements defined in `package.json` and `.nvmrc`. The project targets Node.js 25.

| Requirement | Version |
|-------------|---------|
| Node.js | `^25.5.0` |
| npm | `>=8` |

The version `v25.5.0` is specified in the `.nvmrc` file for environment managers and enforced via the `engines` field in the package manifest.

Sources: [package.json:17-20](), [.nvmrc:1]()

## Bootstrap Process

The bootstrap mechanism adds the CLI to the system PATH. This is implemented in the `bootstrap` subcommand which utilizes the `installCli` function from the `@lmstudio/lms-lmstudio` internal package [src/subcommands/bootstrap.ts:2-2]().

### Bootstrap Command Flow

```mermaid
flowchart TD
    User["User runs: lms bootstrap"] --> Command["bootstrap Command<br/>(src/subcommands/bootstrap.ts)"]
    Command --> ParseOptions["Parse --yes option"]
    ParseOptions --> PlatformCheck{"platform() check<br/>(from os module)"}
    PlatformCheck -->|"platform() !== 'linux'"| SkipConfirm["skipConfirmation = true"]
    PlatformCheck -->|"platform() === 'linux'"| UseOption["Use --yes flag value"]
    SkipConfirm --> InstallCli["installCli({skipConfirmation})<br/>(@lmstudio/lms-lmstudio/install-cli)"]
    UseOption --> InstallCli
    InstallCli --> PathUpdate["Update system PATH"]
    PathUpdate --> Complete["Bootstrap complete"]
```

The `bootstrap` command [src/subcommands/bootstrap.ts:5-12]() accepts a `-y, --yes` flag to skip confirmation prompts. On Windows (`win32`) and macOS (`darwin`), confirmation is automatically skipped by default within the action handler via the logic `skipConfirmation: skipConfirmation || platform() !== "linux"` [src/subcommands/bootstrap.ts:11-11](). On Linux, the user must explicitly provide `-y` or respond to the interactive prompt.

### Usage

```bash
# Interactive bootstrap (Linux prompts for confirmation)
lms bootstrap

# Skip confirmation
lms bootstrap -y
```

Sources: [src/subcommands/bootstrap.ts:5-12]()

## Build Process

The CLI is built using TypeScript (`tsc`) [package.json:10-10](). The build pipeline produces a hybrid output in the `dist/` directory.

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc` | Compile TypeScript to JavaScript in `dist/` |
| `watch` | `tsc -w` | Compile in watch mode for development |
| `clean` | `shx rm -rf ./dist ./tsconfig.tsbuildinfo` | Remove build artifacts |
| `postinstall` | `patch-package` | Apply patches to dependencies |

### Build Output Structure

```mermaid
flowchart LR
    Source["src/<br/>TypeScript source"] --> TSC["tsc compiler"]
    TSC --> DistJS["dist/index.js<br/>(main entry)"]
    TSC --> DistTypes["dist/index.d.ts<br/>(type definitions)"]
    DistJS --> Binary["bin: dist/index.js<br/>(executable)"]
```

The `dist/index.js` file serves as both the package main entry point and the executable binary [package.json:5-7](). The `postinstall` script ensures that any local fixes to node_modules are applied via `patch-package` [package.json:15-15]().

Sources: [package.json:5-15]()

### Development Build

The CLI is part of the `lmstudio.js` monorepo and cannot be built standalone [README.md:51-51](). It relies on internal workspace dependencies like `@lmstudio/lms-common` [package.json:27-27]() and `@lmstudio/lms-isomorphic` [package.json:30-30]().

```bash
# Clone and build the entire monorepo
git clone https://github.com/lmstudio-ai/lmstudio-js.git --recursive
cd lmstudio-js
npm install
npm run build

# Test your CLI changes using the compiled entry point
node publish/cli/dist/index.js status
```

Sources: [README.md:51-64]()

## Verifying Installation

After installation or bootstrap, verify the CLI is accessible:

1. Open a **new terminal window**.
2. Run: `lms`

This should display the help text. If it fails, check if the bootstrapping successfully modified your shell profile (e.g., `.zshrc`, `.bashrc`, or Windows Environment Variables).

Sources: [README.md:21-25]()

## Package Dependencies

The CLI utilizes several specialized libraries for its operation:

| Category | Package | Purpose |
|----------|---------|---------|
| **Core Logic** | `@lmstudio/sdk` | Primary interface for LM Studio communication [package.json:32-32]() |
| **CLI Framework** | `@commander-js/extra-typings` | Type-safe command and argument parsing [package.json:24-24]() |
| **UI/TUI** | `ink` & `react` | Terminal UI rendering for commands like `lms chat` [package.json:37-38]() |
| **Interactivity** | `@inquirer/prompts` | Interactive terminal prompts and selections [package.json:25-25]() |
| **Data Handling** | `zod` | Runtime schema validation [package.json:41-41]() |
| **Formatting** | `chalk` & `columnify` | Terminal text styling and table layout [package.json:33-34]() |

Sources: [package.json:23-41]()

## Troubleshooting and Utilities

### URL Handling
The CLI includes a utility `openUrl` [src/openUrl.ts:16-41]() for opening URLs across different platforms. This is used for documentation links or authentication flows. It maps platforms to their respective openers:
- **Darwin (macOS)**: `open` [src/openUrl.ts:6-6]()
- **Win32 (Windows)**: `explorer.exe` [src/openUrl.ts:8-8]()
- **Linux**: `xdg-open` [src/openUrl.ts:10-10]()

Sources: [src/openUrl.ts:3-14]()

### Communication Channels
While most commands use the `lmstudio.js` SDK over RPC, certain lifecycle commands (like `lms server start`) use a file-system-based communication scheme to interact with the LM Studio application state directly [CONTRIBUTING.md:59-61]().

Sources: [CONTRIBUTING.md:57-61]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 8 Development Environment · fetched 2026-11-17 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [LICENSE](LICENSE)
- [pull_request_template.md](pull_request_template.md)
- [tfjs-backend-cpu/README.md](tfjs-backend-cpu/README.md)
- [tfjs-backend-webgl/README.md](tfjs-backend-webgl/README.md)
- [tfjs-core/README.md](tfjs-core/README.md)
- [tslint.json](tslint.json)

</details>



This page provides comprehensive guidance for setting up a development environment to contribute to the TensorFlow.js codebase. It covers workspace configuration, build system integration, code formatting standards, and contributor guidelines for working within the monorepo.

## Workspace Overview

TensorFlow.js is managed as a monorepo containing multiple packages, including core APIs, backends, and platform adapters [DEVELOPMENT.md:3-30]().

### Monorepo Packages
The repository is divided into several functional areas:
*   **APIs**: `tfjs-core`, `tfjs-layers`, `tfjs-data`, `tfjs-converter`, `tfjs-vis`, and `tfjs-automl` [DEVELOPMENT.md:5-20]().
*   **Backends/Platforms**: `tfjs-backend-cpu`, `tfjs-backend-webgl`, `tfjs-backend-wasm`, `tfjs-backend-webgpu`, `tfjs-node`, and `tfjs-react-native` [DEVELOPMENT.md:23-29]().

## Setup and Tooling

### Required Tools
*   **Yarn**: Used for dependency management. If adding or removing dependencies, `yarn` must be used to keep `yarn.lock` consistent [DEVELOPMENT.md:31-34]().
*   **Visual Studio Code**: The recommended editor for development [DEVELOPMENT.md:35-37]().
*   **Clang-Format**: Required for auto-formatting code to maintain style consistency [DEVELOPMENT.md:39-42]().

### VS Code Configuration
The repository provides a `.vscode/settings.json` file to standardize the environment across contributors [.vscode/settings.json:1-149]().

| Setting | Value / Purpose |
| :--- | :--- |
| `editor.tabSize` | `2` [.vscode/settings.json:18-18]() |
| `editor.insertSpaces` | `true` [.vscode/settings.json:19-19]() |
| `clang-format.style` | `Google` [.vscode/settings.json:40-40]() |
| `editor.rulers` | `[80]` [.vscode/settings.json:39-39]() |
| `search.exclude` | Excludes `node_modules`, `dist`, `bazel-out`, and `coverage` [.vscode/settings.json:3-16]() |

### Code Formatting Mapping
The environment maps various file extensions to the C++ formatter for consistent Google-style formatting across the project [.vscode/settings.json:46-144]().

```mermaid
graph TD
    subgraph "Editor Actions"
        "OnSave"["editor.formatOnSave: true"]
    end

    subgraph "Language Formatters"
        "TS"["typescript"]
        "JS"["javascript"]
        "CPP"["cpp"]
        "JSON"["json"]
    end

    subgraph "Formatter Engines"
        "ClangF"["xaver.clang-format"]
        "VSJSON"["vscode.json-language-features"]
    end

    "OnSave" --> "TS"
    "OnSave" --> "JS"
    "OnSave" --> "CPP"
    "OnSave" --> "JSON"

    "TS" --> "ClangF"
    "JS" --> "ClangF"
    "CPP" --> "ClangF"
    "JSON" --> "VSJSON"

    style "ClangF" stroke-dasharray: 5 5
```
Sources: [.vscode/settings.json:20-29](), [.vscode/settings.json:38-45](), [.vscode/settings.json:146-148]()

## Development Workflow

### Building and Testing
Contributors should run linting and tests from the root or specific package directories.

1.  **Install & Build**: Run `yarn` in the package directory.
2.  **Linting**: Run `yarn lint` at the root or in the package directory [DEVELOPMENT.md:49-54]().
3.  **Testing**: Run `yarn test`. For faster iterations without rebuilding all dependencies, use `yarn test-dev` [DEVELOPMENT.md:51-57]().

### Browser Test Debugging
Many packages use Karma for browser-based testing. To keep the browser open for debugging:
*   Use `yarn test-debug` (browser only) or `yarn test-browser-debug` (browser + node) [DEVELOPMENT.md:70-77]().
*   Toggle headless mode using `--//:headless=false` [DEVELOPMENT.md:84-88]().

### Packaging
To build an NPM tarball for local testing:
```bash
# In a package directory, e.g., tfjs-core
yarn build-npm
```
The output is generated in `../dist/bin/[package-name]/[package-name]_pkg/` [DEVELOPMENT.md:92-97]().

## Windows Development (WSL2)
Development on Windows is officially supported via **WSL2** (Debian) [DEVELOPMENT.md:108-112]().

### WSL2 Environment Configuration
Key environment variables must be exported in `~/.bashrc` to allow Karma tests to communicate with the Windows Chrome executable [DEVELOPMENT.md:119-123]():
*   `CHROME_BIN`: Path to `chrome.exe` on the Windows host (e.g., `/mnt/c/Program Files/...`).
*   `DISPLAY=:0`: Required for launching the browser window from WSL.

### Build Entity Relationship
The following diagram illustrates how local development entities interact with the build system.

```mermaid
graph LR
    subgraph "Local Environment"
        "SourceCode"["Source Code (.ts, .js, .cpp)"]
        "YarnWS"["Yarn Workspaces"]
    end

    subgraph "Build System (Bazel/Yarn)"
        "LintTask"["yarn lint"]
        "BuildTask"["yarn build-npm"]
        "TestTask"["yarn test"]
    end

    subgraph "Output Entities"
        "Pkg"["tfjs-core_pkg.pack"]
        "Dist"["dist/bin/"]
        "Karma"["Karma Server (port 9876)"]
    end

    "SourceCode" --> "LintTask"
    "YarnWS" --> "BuildTask"
    "SourceCode" --> "TestTask"

    "BuildTask" --> "Pkg"
    "BuildTask" --> "Dist"
    "TestTask" --> "Karma"
```
Sources: [DEVELOPMENT.md:45-57](), [DEVELOPMENT.md:92-100](), [.vscode/tasks.json:3-27]()

## Contributor Guidelines

### Pull Request Process
1.  **CLA**: All contributors must sign the Google Contributor License Agreement [CONTRIBUTING.md:6-12]().
2.  **Reviews**: All submissions require a GitHub pull request review [CONTRIBUTING.md:18-23]().
3.  **CI**: Continuous Integration tests run on every push. Ensure Cloud Build CI passes before requesting review [CONTRIBUTING.md:25-27]().

### Coding Standards
*   **No Circular Imports**: Enforced by `tslint-no-circular-imports` [tslint.json:2]().
*   **Type Safety**: Avoid `any` where possible (`no-any: true`) [tslint.json:35]().
*   **Style**: Use single quotes, enforce semicolons, and maintain a max line length of 80 characters [tslint.json:30-32](), [tslint.json:53-56]().
*   **Banned Methods**: Methods like `fdescribe` or `fit` (used for isolating tests) must be removed before submission [tslint.json:7-16]().

### Adding Functionality
*   **New Ops**: When adding operations, the `backend.ts` interface should match the TensorFlow C API to ensure compatibility with the Node.js backend [CONTRIBUTING.md:68-77]().
*   **Use-case Driven**: Functionality should be driven by real-world use cases rather than strict parity with Python TensorFlow to minimize bundle size [CONTRIBUTING.md:63-66]().

Sources: [CONTRIBUTING.md:1-87](), [tslint.json:1-69](), [DEVELOPMENT.md:140-152]()

---


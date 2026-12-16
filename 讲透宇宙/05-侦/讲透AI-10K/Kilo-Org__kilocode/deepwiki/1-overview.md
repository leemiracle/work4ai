<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/kilo-docs/.gitignore](packages/kilo-docs/.gitignore)
- [packages/kilo-docs/pages/ai-providers/gemini.md](packages/kilo-docs/pages/ai-providers/gemini.md)
- [packages/kilo-docs/pages/ai-providers/kilocode.md](packages/kilo-docs/pages/ai-providers/kilocode.md)
- [packages/kilo-docs/pages/ai-providers/lmstudio.md](packages/kilo-docs/pages/ai-providers/lmstudio.md)
- [packages/kilo-docs/pages/ai-providers/minimax.md](packages/kilo-docs/pages/ai-providers/minimax.md)
- [packages/kilo-docs/pages/ai-providers/ollama.md](packages/kilo-docs/pages/ai-providers/ollama.md)
- [packages/kilo-docs/pages/ai-providers/v0.md](packages/kilo-docs/pages/ai-providers/v0.md)
- [packages/kilo-docs/pages/ai-providers/zenmux.md](packages/kilo-docs/pages/ai-providers/zenmux.md)
- [packages/kilo-docs/pages/automate/extending/local-models.md](packages/kilo-docs/pages/automate/extending/local-models.md)
- [packages/kilo-docs/public/img/custom-models/custom-provider-button.png](packages/kilo-docs/public/img/custom-models/custom-provider-button.png)
- [packages/kilo-docs/public/img/custom-models/custom-provider-details.png](packages/kilo-docs/public/img/custom-models/custom-provider-details.png)
- [packages/kilo-gateway/package.json](packages/kilo-gateway/package.json)
- [packages/kilo-i18n/package.json](packages/kilo-i18n/package.json)
- [packages/kilo-telemetry/package.json](packages/kilo-telemetry/package.json)
- [packages/kilo-ui/package.json](packages/kilo-ui/package.json)
- [packages/kilo-vscode/README.md](packages/kilo-vscode/README.md)
- [packages/kilo-vscode/package.json](packages/kilo-vscode/package.json)
- [packages/kilo-vscode/script/dev-snapshot.ts](packages/kilo-vscode/script/dev-snapshot.ts)
- [packages/kilo-vscode/script/ffmpeg-helper.ts](packages/kilo-vscode/script/ffmpeg-helper.ts)
- [packages/opencode/package.json](packages/opencode/package.json)
- [packages/opencode/src/kilocode/provider/error.ts](packages/opencode/src/kilocode/provider/error.ts)
- [packages/opencode/src/provider/error.ts](packages/opencode/src/provider/error.ts)
- [packages/opencode/test/kilocode/provider/error.test.ts](packages/opencode/test/kilocode/provider/error.test.ts)
- [packages/opencode/test/provider/error.test.ts](packages/opencode/test/provider/error.test.ts)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/script/package.json](packages/script/package.json)
- [packages/sdk/js/package.json](packages/sdk/js/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [script/upstream/package.json](script/upstream/package.json)

</details>



## Purpose and Scope

Kilo Code is an open-source AI coding assistant for working with code through natural-language prompts. The repository presents the product across VS Code, JetBrains, and the CLI, with a web-based Cloud Agent offering another way to run Kilo [README.md:9-9]()[README.md:24-24]()[README.md:68-84](). The root package describes the project as an “AI-powered development tool” [package.json:1-7]().

At a high level, the CLI and its backend capabilities sit alongside several user-facing interfaces. The repository packages the CLI as `@kilocode/cli`, exposes the `kilo` and `kilocode` commands, and includes workspace packages for the TUI, server, SDK, VS Code extension, and gateway [packages/opencode/package.json:1-22]()[packages/opencode/package.json:107-121]()[packages/sdk/js/package.json:12-21]()[packages/kilo-vscode/package.json:1-5](). This page introduces those relationships and links to child pages for implementation details.

Sources: [README.md:9-9](), [README.md:24-24](), [README.md:68-84](), [package.json:1-7](), [packages/opencode/package.json:1-22](), [packages/opencode/package.json:107-121](), [packages/sdk/js/package.json:12-21](), [packages/kilo-vscode/package.json:1-5]()

---

## Core Architecture: Backend and Interfaces

The CLI package is the product’s central entry point, while the workspace also contains server, TUI, and SDK packages that support client-facing workflows [packages/opencode/package.json:19-22]()[packages/opencode/package.json:107-121]()[packages/sdk/js/package.json:12-21](). VS Code, JetBrains, and CLI are identified as supported environments in the README; the Cloud Agent is presented as a web-based option [README.md:24-24]()[README.md:68-84](). The exact connection details between each interface and backend are covered in the architecture child pages.

### Diagram: Product Interfaces and Workspace Packages

```mermaid
graph TD
    User["Developer"]
    subgraph "NaturalLanguageSpace"
        Prompt["Natural-language coding task"]
    end
    subgraph "InterfacePackages"
        VSCode["kilo-vscode"]
        JetBrains["kilo-jetbrains"]
        CLI["opencode CLI"]
        Cloud["Cloud Agent"]
        TUI["opencode TUI"]
    end
    subgraph "CodeEntitySpace"
        CLIManifest["packages/opencode/package.json"]
        SDKManifest["packages/sdk/js/package.json"]
        ServerDependency["packages/opencode dependency: @opencode-ai/server"]
        TUIDependency["packages/opencode dependency: @opencode-ai/tui"]
    end
    User --> Prompt
    Prompt --> VSCode
    Prompt --> JetBrains
    Prompt --> CLI
    Prompt --> Cloud
    Prompt --> TUI
    CLI --> CLIManifest
    CLIManifest --> ServerDependency
    CLIManifest --> TUIDependency
    VSCode --> SDKManifest
    JetBrains --> SDKManifest
```

Sources: [README.md:9-9](), [README.md:24-24](), [README.md:68-84](), [packages/opencode/package.json:19-22](), [packages/opencode/package.json:107-121](), [packages/sdk/js/package.json:12-21](), [packages/kilo-vscode/package.json:1-5]()

The `@kilocode/sdk` package exports client and server entry points, as well as v2 client, server, and generated-type entry points [packages/sdk/js/package.json:12-21](). It is one of the shared code-level links between product interfaces and API capabilities; the child architecture pages describe the client-server model and event flow in more detail.

### Diagram: User Intent to Repository Entities

```mermaid
flowchart LR
    Intent["Natural-language coding request"]
    VSCode["kilo-vscode"]
    CLI["kilo CLI"]
    SDK["packages/sdk/js"]
    Server["packages/opencode dependency: @opencode-ai/server"]
    TUI["packages/opencode dependency: @opencode-ai/tui"]
    Prompt["packages/opencode dependency: @ai-sdk/provider"]
    Intent --> VSCode
    Intent --> CLI
    Intent --> TUI
    VSCode --> SDK
    SDK --> Server
    CLI --> Server
    Server --> Prompt
```

Sources: [README.md:24-24](), [packages/opencode/package.json:19-22](), [packages/opencode/package.json:73-90](), [packages/opencode/package.json:107-121](), [packages/sdk/js/package.json:12-21](), [packages/kilo-vscode/package.json:1-5]()

---

## Branding and Upstream Relationship

The repository describes Kilo Code as an open-source coding agent and provides Kilo-branded interfaces, including the VS Code extension [README.md:9-9]()[packages/kilo-vscode/package.json:2-15](). The package workspace also contains opencode-named components alongside Kilo-named packages, including `@opencode-ai/ui`, `@kilocode/kilo-ui`, and `@kilocode/kilo-gateway` [packages/ui/package.json:1-9]()[packages/kilo-ui/package.json:1-5]()[packages/kilo-gateway/package.json:1-7](). Upstream merge tooling is described as automating opencode merges into Kilo [script/upstream/package.json:1-19]().

For details on upstream tracking, the `.opencode-version` marker, the `kilocode/` convention, annotation and duplication checks, see [Upstream Relationship and Kilo Layer](#1.1).

Sources: [README.md:9-9](), [packages/kilo-vscode/package.json:2-15](), [packages/ui/package.json:1-9](), [packages/kilo-ui/package.json:1-5](), [packages/kilo-gateway/package.json:1-7](), [script/upstream/package.json:1-19]()

---

## Repository Tooling and Agent Configuration

The root package defines Bun workspaces for `packages/*` and `packages/sdk/js`, and centralizes scripts for linting, typechecking, architecture checks, duplication checks, and VS Code development [package.json:7-27]()[package.json:29-33](). Its dependency configuration also records patched dependencies under `patches/` [package.json:172-183](). These repository-level mechanisms support development and maintenance alongside the product packages.

For details on `.kilo/`, `.opencode/`, `specs/`, `patches/`, `translations/`, `artifacts/`, and the GitHub Action helper, see [Repository Tooling and Agent Configuration](#1.2).

Sources: [package.json:7-27](), [package.json:29-33](), [package.json:172-183]()

---


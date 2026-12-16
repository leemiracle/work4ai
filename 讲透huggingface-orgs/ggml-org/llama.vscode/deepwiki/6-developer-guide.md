<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 6 Developer Guide · fetched 2026-11-18 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [ui/package.json](ui/package.json)
- [ui/tsconfig.json](ui/tsconfig.json)
- [ui/webpack.config.js](ui/webpack.config.js)

</details>



This page is the entry point for contributors who want to set up a local development environment, understand the codebase layout, or extend the extension. It covers prerequisites, repository structure, the technology stack, and points to detailed child pages for specific tasks.

For step-by-step build and debug instructions, see [Building and Debugging](#6.1). For practical guidance on adding commands, tools, services, or webview messages, see [Adding Features](#6.2). For details on the test infrastructure, see [Testing](#6.3). For a runtime architecture overview, see [Architecture](#2).

Sources: [package.json:1-10](), [package.json:19-20]()

---

## Prerequisite Overview

Building and running the extension requires a modern Node.js and TypeScript environment compatible with VS Code extension development.

| Requirement | Version | Notes |
|---|---|---|
| Node.js | ≥ 18 | Required by compilation and test tooling |
| npm | bundled with Node.js | Used for dependency management |
| TypeScript | ≥ 5.0 | Configured in [ui/tsconfig.json:1-19]() |
| VS Code | ≥ 1.109.0 | Target engine specified in [package.json:8-10]() |

Install all dependencies from the repository root:

```bash
npm install
```

The `ui/` subdirectory contains the React-based webview and must be initialized separately:

```bash
cd ui && npm install
```

Sources: [package.json:8-10](), [ui/package.json:1-28](), [ui/tsconfig.json:1-19]()

---

## Repository Layout and Architecture

The repository is split into two independent compilation units: the **extension host** (`src/`) and the **React webview UI** (`ui/`). Both compile into the `dist/` tree that the packaged extension ships.

**Repository layout diagram**

```mermaid
graph TD
    root["llama-vscode"]

    root --> src["src/"]
    root --> ui["ui/"]
    root --> dist["dist/"]
    root --> resources["resources/"]
    root --> pkgjson["package.json"]

    src --> src_app["application.ts"]
    src --> src_arch["architect.ts"]
    src --> src_comp["completion.ts"]
    src --> src_llama["llamaServer.ts"]

    ui --> ui_src["ui/src/"]
    ui --> ui_dist["ui/dist/"]
    ui_src --> ui_app["App.tsx"]
    ui_src --> ui_agent["AgentView.tsx"]
```

Sources: [ui/webpack.config.js:1-58](), [ui/package.json:1-28]()

---

## Child Pages

The developer guide branches into three dedicated child pages:

1. **Building and Debugging** ([Building and Debugging](#6.1)) — Covers the build pipeline (`tsc`, `webpack` for extension host and React UI), extension host launch configurations, packaging `.vsix` binaries, and `.vscodeignore` exclusions.
2. **Adding Features** ([Adding Features](#6.2)) — Details how to introduce new commands via `Architect`, register new agent tools, extend `Application` services, and pass webview messages.
3. **Testing** ([Testing](#6.3)) — Explains the test infrastructure in `src/test`, including `runTest.ts`, Mocha suite initialization, and existing test suites.

Sources: [package.json:1-1801]()

---


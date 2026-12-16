<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/llmwiki · page 6 Build, CI/CD, and Release · fetched 2026-11-22 -->

# Build, CI/CD, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)

</details>



This section provides a high-level overview of the build orchestration, TypeScript compilation toolchain, bundling mechanics, continuous integration pipelines, release automation, and project governance for the LLM Wiki monorepo. 

The project utilizes an npm workspace monorepo layout containing `@llmwiki/core` and the `llmwiki` VS Code extension [package.json:16-19](). Because the extension depends directly on the compiled outputs of the core library, builds follow a strict sequential order governed by root scripts and workspace configurations [package.json:21]().

**Diagram: Monorepo Build and Release Flow**
```mermaid
graph TD
  subgraph "Workspaces" ["Workspaces"]
    Core["packages/core"] -- "tsc" --> CoreDist["dist/"]
    VSCode["packages/vscode"] -- "esbuild" --> VSIX["packages/vscode/*.vsix"]
  end

  subgraph "Pipelines" ["Pipelines"]
    CI["ci.yml"] -- "Validates" --> Test["Vitest Coverage"]
    Release["release.yml"] -- "Publishes" --> GitHub["GitHub Releases"]
  end

    CoreDist --> VSCode
    VSIX --> Release
```
Sources: [package.json:16-21](), [.github/workflows/ci.yml:1-58](), [.github/workflows/release.yml:1-57]()

---

## 6.1. Build Toolchain and TypeScript Configuration

The LLM Wiki monorepo shares a base TypeScript configuration (`tsconfig.base.json`) extended by per-package configurations in `@llmwiki/core` and `packages/vscode`. The build process compiles core TypeScript sources into ES modules, which are subsequently bundled along with extension code and the Model Context Protocol (MCP) server using `esbuild`. 

Strict workspace build ordering ensures that core artifacts are fully compiled before the extension invokes its bundler. Additionally, `.gitignore` and `.vscodeignore` files ensure that build artifacts, source maps, and dependency folders are correctly managed during packaging and version control.

For details, see [Build Toolchain and TypeScript Configuration](#6.1).

Sources: [package.json:16-21]()

---

## 6.2. CI Workflows and VSIX Release

Continuous integration and release automation are managed via GitHub Actions workflows located in `.github/workflows/`. The CI pipeline (`ci.yml`) executes on every push and pull request to `main`, performing clean dependency installation via `npm ci`, sequential workspace builds, linting, and test execution with coverage summaries [.github/workflows/ci.yml:1-58]().

The release workflow (`release.yml`) triggers on version tags (`v*`) or manual dispatch to compile production assets, package the extension into a versioned `.vsix`, copy artifacts to `llmwiki-latest.vsix`, and publish GitHub Releases [.github/workflows/release.yml:1-57](). Routine dependency maintenance is handled via Dependabot configuration [.github/dependabot.yml:1-11]().

For details, see [CI Workflows and VSIX Release](#6.2).

Sources: [.github/workflows/ci.yml:1-58](), [.github/workflows/release.yml:1-57](), [.github/dependabot.yml:1-11]()

---

## 6.3. Licensing, Security, and Support

Project governance, third-party attribution, and community guidelines are established through root repository documentation. The project is licensed under the permissive MIT License [package.json:7](), accompanied by third-party dependency inventories, vulnerability reporting policies in `SECURITY.md`, and community support channels in `SUPPORT.md`.

For details, see [Licensing, Security, and Support](#6.3).

Sources: [package.json:7]()

---


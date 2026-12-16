<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 6 Infrastructure & Tooling · fetched 2026-11-12 -->

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintrc.cjs
- electron-builder.json5
- package.json

</details>



This section provides an overview of the development, build, and quality assurance infrastructure for Vela. The project utilizes a modern web-stack-to-desktop pipeline centered around **Vite**, **Electron**, and **pnpm**, ensuring high performance during development and reliable cross-platform distribution.

### Build Pipeline & Electron Packaging

Vela's build system is orchestrated by `vite` and `electron-vite` plugins to handle the distinct requirements of the Main and Renderer processes. The application is packaged using `electron-builder`, which manages native dependency unpacking for performance-critical modules like SQLite and LanceDB.

*   **Compilation**: The project uses `tsc` for type checking followed by `vite build` for bundling [package.json:11-11]().
*   **Main Process**: Output is directed to `dist-electron/` [package.json:8-8]().
*   **Renderer Process**: Output is directed to `dist/` [electron-builder.json5:18-18]().
*   **Native Modules**: Specific dependencies like `better-sqlite3` and `@lancedb/lancedb` are configured for `asarUnpack` to ensure they function correctly within the Electron environment [electron-builder.json5:6-12]().

For detailed configuration of the build scripts and multi-platform packaging (Windows, macOS, Linux), see **[Build Pipeline & Electron Packaging](#6.1)**.

### Development Workflow & Tooling

The development environment is optimized for rapid iteration using `pnpm` for workspace management and `vite` for Hot Module Replacement (HMR).

| Command | Purpose | File Pointer |
| :--- | :--- | :--- |
| `pnpm dev` | Starts the Vite dev server and launches Electron | [package.json:10-10]() |
| `pnpm rebuild` | Recompiles native `better-sqlite3` for the current platform | [package.json:12-12]() |
| `pnpm preview` | Previews the production build locally | [package.json:14-14]() |

#### Build Artifact Flow
The following diagram illustrates how source code is transformed into a distributable Electron application.

**Diagram: Source to Distribution Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["src/"]
        PCK["package.json"]
        EBC["electron-builder.json5"]
    end

    subgraph "Build Space"
        VITE["vite build"]
        TSC["tsc"]
        REBUILD["electron-rebuild"]
    end

    subgraph "Output Space"
        DE["dist-electron/ (Main)"]
        D["dist/ (Renderer)"]
        REL["release/${version}/ (Installer)"]
    end

    SRC --> TSC
    TSC --> VITE
    VITE --> DE
    VITE --> D
    REBUILD -- "better-sqlite3" --> DE
    DE --> EB["electron-builder"]
    D --> EB
    EBC --> EB
    EB --> REL
```
**Sources:** [package.json:9-17](), [electron-builder.json5:14-22]()

---

### Code Quality & Testing

Vela maintains a strict quality gate using ESLint and a comprehensive UI development environment via Storybook. The project integrates TypeScript across the entire stack to ensure type safety between the Main and Renderer processes.

*   **Linting**: The configuration in `.eslintrc.cjs` extends recommended TypeScript and React rules, including specific plugins for `react-hooks` and `storybook` [eslintrc.cjs:4-4]().
*   **Component Documentation**: Storybook is used for isolated component development and visual testing [package.json:15-16]().
*   **Testing Infrastructure**: The setup includes `vitest` for unit testing and Playwright for browser-based integration tests [package.json:71-88]().

#### Code Quality Integration
The diagram below shows how the quality tools interact with the codebase entities.

**Diagram: Quality Assurance Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Linting Rules"
        "Component Specs"
        "Unit Tests"
    end

    subgraph "Code Entity Space"
        ESL[".eslintrc.cjs"]
        SB["Storybook (.stories.tsx)"]
        VIT["Vitest (vitest.config.ts)"]
    end

    "Linting Rules" -- "Configures" --> ESL
    "Component Specs" -- "Implemented in" --> SB
    "Unit Tests" -- "Executed by" --> VIT

    ESL -- "Validates" --> SRC["src/**/*.ts*"]
    SB -- "Renders" --> COMP["UI Components"]
    VIT -- "Tests" --> UTIL["Shared Utils"]
```
**Sources:** [.eslintrc.cjs:1-14](), [package.json:54-88]()

For details on ESLint rules, Storybook addons (a11y, Vitest, Chromatic), and the test suite structure, see **[Code Quality, Storybook & Testing](#6.2)**.

---
**Sources:**
- [package.json:1-104]()
- [electron-builder.json5:1-55]()
- [.eslintrc.cjs:1-14]()

---


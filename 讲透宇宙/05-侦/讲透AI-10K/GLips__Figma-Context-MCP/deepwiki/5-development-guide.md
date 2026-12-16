<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/telemetry/capture.ts](src/telemetry/capture.ts)
- [src/tests/integration.test.ts](src/tests/integration.test.ts)

</details>



This guide provides comprehensive information for contributors developing the figma-developer-mcp codebase. It covers development environment setup, build processes, testing strategies, and release workflows.

For architectural concepts and component interactions, see [Architecture](#3). For specific API references, see [API Reference](#4). For detailed project organization, see [Project Structure](#5.1).

---

## Development Environment Setup

The project requires Node.js 18.0.0 or higher and uses `pnpm` as the package manager.

### Initial Setup Process

```mermaid
graph TB
    Clone["git clone repository"]
    Install["pnpm install"]
    Env["Create .env file<br/>FIGMA_API_KEY=xxx"]
    Build["pnpm build"]
    Test["pnpm test"]
    Dev["pnpm dev"]
    
    Clone --> Install
    Install --> Env
    Env --> Build
    Build --> Test
    Test --> Dev
    
    Dev --> LocalTest["Connect via<br/>http://localhost:3333/mcp"]
```

**Sources:** [CONTRIBUTING.md:27-73](), [CLAUDE.md:7-17]()

---

## Development Scripts

The development environment is driven by `pnpm` scripts defined in the root configuration.

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `pnpm dev` | Development with watch + auto-restart (HTTP mode) |
| `dev:cli` | `pnpm dev:cli` | Development mode (stdio) |
| `build` | `tsup` | Production build (outputs to `dist/`) |
| `type-check` | `tsc --noEmit` | TypeScript type checking only |
| `test` | `vitest` | Run Vitest test suite |
| `lint` | `eslint` | Lint codebase |
| `format` | `prettier` | Format code |
| `inspect` | `pnpx @modelcontextprotocol/inspector` | MCP debugging tool |

**Sources:** [CLAUDE.md:7-17](), [CONTRIBUTING.md:87-95]()

---

## Development Workflow

### Watch Mode Development

The development server uses `tsup` with watch mode to automatically rebuild on file changes. The server entry points distinguish between library usage and CLI execution.

```mermaid
graph LR
    FileChange["File Change<br/>src/**/*.ts"]
    Tsup["tsup --watch<br/>Rebuild"]
    Output["dist/ output"]
    Server["src/server.ts<br/>startServer()"]
    Client["MCP Client<br/>(Cursor/Claude Desktop)"]
    
    FileChange --> Tsup
    Tsup --> Output
    Output --> Server
    Server --> Client
    
    Client -.->|Test changes| FileChange
```

The codebase uses `~/` as a path alias for `src/`. For details on the directory organization, see [Project Structure](#5.1).

**Sources:** [CLAUDE.md:41-49](), [CLAUDE.md:89-96]()

---

## Build System

### TypeScript and Bundling

The project uses `tsup` for building, which bundles TypeScript code into ESM. The build produces a dual-output architecture: `dist/index.js` for library consumers and `dist/bin.js` for the CLI.

```mermaid
graph TB
    subgraph "Input Sources"
        TS["src/index.ts<br/>(Library Entry)"]
        Bin["src/bin.ts<br/>(CLI Entry)"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Process"
        Tsup["tsup<br/>Bundler"]
        TypeCheck["pnpm type-check"]
    end
    
    subgraph "Output"
        DistIndex["dist/index.js<br/>Main Export"]
        DistBin["dist/bin.js<br/>CLI Binary"]
    end
    
    TS --> Tsup
    Bin --> Tsup
    TSConfig --> TypeCheck
    
    Tsup --> DistIndex
    Tsup --> DistBin
```

For a deep dive into the compilation steps and code quality tooling, see [Build System](#5.2).

**Sources:** [CLAUDE.md:9-13](), [CLAUDE.md:43-48]()

---

## Testing Infrastructure

### Testing Approach

The project uses **Vitest** for testing, prioritizing integration tests over unit tests to verify behavior rather than implementation details.

```mermaid
graph TB
    subgraph "Test Suite"
        Unit["Unit Tests<br/>(Transformers/Utils)"]
        Integ["src/tests/integration.test.ts<br/>(MCP Lifecycle)"]
    end
    
    subgraph "Execution"
        Vitest["Vitest Runner"]
        Env["process.env.FIGMA_API_KEY"]
    end
    
    Integ --> Vitest
    Unit --> Vitest
    Env --> Vitest
```

Integration tests often utilize `InMemoryTransport` from the MCP SDK to link a test `Client` and `McpServer` without network overhead. For details on test fixtures and patterns, see [Testing](#5.3).

**Sources:** [src/tests/integration.test.ts:1-40](), [CLAUDE.md:141-152]()

---

## Local Development and Testing

### Connecting to Development Server

During development, the server defaults to HTTP mode on port 3333. AI clients can connect via the Streamable HTTP transport at `/mcp`.

```json
"mcpServers": {
   "Figma-Local": {
      "url": "http://localhost:3333/mcp"
   }
}
```

The `FIGMA_API_KEY` must be provided via `.env` or CLI flags for the server to successfully fetch data.

**Sources:** [CONTRIBUTING.md:75-85](), [CLAUDE.md:85-92]()

---

## Debugging and Telemetry

### MCP Inspector & Capture

The MCP Inspector allows interactive debugging of tools like `get_figma_data` and `download_figma_images`. Internally, the server captures telemetry for these calls to track performance and error rates.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Tool["src/mcp/tools/"]
        Capture["src/telemetry/capture.ts"]
        Svc["src/services/figma.ts"]
    end

    subgraph "Natural Language Space"
        User["Developer"]
        Inspector["MCP Inspector"]
    end

    User --> Inspector
    Inspector -->|Invoke Tool| Tool
    Tool -->|Request Data| Svc
    Tool -->|Log Outcome| Capture
    Capture -->|captureEvent()| PostHog["Telemetry Backend"]
```

**Sources:** [src/telemetry/capture.ts:14-110](), [CLAUDE.md:16-17]()

---

## Release Process

Releases are automated via `release-please`. The workflow relies on **Conventional Commits** to determine version bumps and generate changelogs.

1. **Merge to main**: Triggers `release-please` to update the release PR.
2. **Merge Release PR**: Triggers GitHub Actions to publish to npm.
3. **Versioning**: 
   - `fix:` -> Patch
   - `feat:` -> Minor
   - `feat!:` -> Major

For a detailed walkthrough of the CI/CD pipeline, see [Release Process](#5.4).

**Sources:** [CLAUDE.md:33-40](), [CONTRIBUTING.md:149-158]()

---


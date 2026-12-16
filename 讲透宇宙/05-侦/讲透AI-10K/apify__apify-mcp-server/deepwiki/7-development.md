<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 7 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/tools/categories.ts](src/tools/categories.ts)

</details>



This page provides a comprehensive guide for contributors working on the Apify MCP Server codebase. It covers development environment setup, testing infrastructure, code standards, and the CI/CD pipeline. This document is intended for developers who want to contribute features, fix bugs, or maintain the project.

For deployment instructions, see [Deployment](#6). For public API documentation, see [API Reference](#8).

**Sources:** [DEVELOPMENT.md:1-209](), [CONTRIBUTING.md:1-279](), [CLAUDE.md:1-108]()

---

## Project Architecture

The repository is organized into clearly separated modules with distinct responsibilities. Understanding this structure is essential for navigating the codebase and determining where to place new code.

### Directory Structure

```mermaid
graph TB
    Root["/"]
    Src["src/"]
    Tests["tests/"]
    Web["src/web/"]
    
    Root --> Src
    Root --> Tests
    
    subgraph "Core Implementation"
        Src --> MCP["mcp/<br/>MCP protocol implementation<br/>ActorsMcpServer class"]
        Src --> Tools["tools/<br/>Tool implementations<br/>categories.ts, index.ts"]
        Src --> Actor["actor/<br/>Standby HTTP server<br/>server.ts"]
        Src --> Utils["utils/<br/>Shared utilities<br/>apify_client.ts, ttl_lru.ts"]
        Src --> Resources["resources/<br/>Widget metadata"]
    end
    
    subgraph "UI Widgets"
        Src --> Web
        Web --> WebSrc["src/<br/>React components"]
        Web --> WebDist["dist/<br/>Compiled JS/HTML"]
    end
    
    subgraph "Testing"
        Tests --> Unit["unit/<br/>Unit tests"]
        Tests --> Integration["integration/<br/>suite.ts, stdio.test.ts, etc."]
        Tests --> Helpers["helpers.ts, const.ts"]
    end
    
    subgraph "Entry Points"
        Src --> IndexTS["index.ts<br/>Main library export"]
        Src --> StdioTS["stdio.ts<br/>CLI entry point"]
        Src --> MainTS["main.ts<br/>Actor entry point"]
        Src --> InputTS["input.ts<br/>Input processing"]
    end
    
    style MCP fill:#f9f9f9
    style Tools fill:#f9f9f9
    style Web fill:#f9f9f9
```

**Sources:** [DEVELOPMENT.md:14-36]()

### Key Entry Points

| File | Purpose | Used By |
|------|---------|---------|
| `src/index.ts` | Main library export, exports `ActorsMcpServer` class | NPM package consumers |
| `src/index_internals.ts` | Internal exports for testing and advanced usage | Test files, internal tooling |
| `src/stdio.ts` | STDIO transport entry point for CLI usage | `npx` command, Claude Desktop |
| `src/main.ts` | Actor entry point, runs HTTP server in standby mode | Apify platform, local dev server |
| `src/input.ts` | Input processing and validation (`processInput()`) | All entry points |

**Sources:** [DEVELOPMENT.md:29-35]()

---

## Development Environment Setup

### Installation

The project requires Node.js and uses npm for dependency management. Installation is a two-step process due to the nested web widgets project.

```bash
# Install core dependencies
npm install

# Install web widget dependencies
cd src/web
npm install
```

**Sources:** [DEVELOPMENT.md:41-49]()

### Build Process

The build system generates two outputs: the core server code and the UI widgets.

```mermaid
graph LR
    subgraph "Source Files"
        CoreTS["src/**/*.ts<br/>TypeScript source"]
        WebTSX["src/web/src/**/*.tsx<br/>React components"]
    end
    
    subgraph "Build Commands"
        TypeCheck["npm run type-check<br/>tsc -b (no JS output)"]
        Build["npm run build<br/>tsc + esbuild"]
        WebBuild["npm run build:web<br/>esbuild widgets"]
    end
    
    subgraph "Build Outputs"
        CoreDist["dist/<br/>Compiled JS + .d.ts"]
        WebDist["dist/web/<br/>Compiled widgets"]
        TSBuildInfo["tsconfig.tsbuildinfo<br/>Incremental build cache"]
    end
    
    CoreTS --> TypeCheck
    CoreTS --> Build
    WebTSX --> WebBuild
    
    Build --> CoreDist
    WebBuild --> WebDist
    Build --> TSBuildInfo
    
    CoreDist --> NPM["NPM Package<br/>@apify/actors-mcp-server"]
    WebDist --> NPM
```

**Important:** Use `npm run type-check` for verification. Do NOT use `npm run build` for type-checking, as it's slower and generates unnecessary JavaScript output.

**Sources:** [CLAUDE.md:46-47](), [DEVELOPMENT.md:57-65]()

### Hot-Reload Development

For rapid iteration on UI widgets, use the development orchestrator:

```bash
APIFY_TOKEN='your-apify-token' npm run dev
```

This command starts two processes:
1. **Web widget builder** in watch mode (`src/web/dist`)
2. **MCP server** in standby mode (port 3001)

The server reads widget assets directly from `src/web/dist`. Any changes to `src/web/src/**/*.tsx` trigger a rebuild, and the next widget render uses the updated code without restarting the server.

**Widget Discovery:** Changing existing widget code is hot-reloaded. Adding new widget files typically requires reconnecting the MCP client to expose the new resource.

**Preview Server:** The esbuild dev server runs at `http://localhost:3226/index.html` for quick widget previews.

**Sources:** [DEVELOPMENT.md:72-88]()

### MCP Inspector for Debugging

Use the MCP Inspector to manually test tools and inspect responses:

```bash
npx @mcpjam/inspector@latest
```

Configuration for testing the local server:
1. Add new server
2. Name: Any descriptive name
3. URL: `http://localhost:3001/mcp?ui=openai`
4. Auth: No authentication
5. Navigate to "App Builder" or "Chat" section to test tools

**Sources:** [DEVELOPMENT.md:145-174]()

---

## Testing Infrastructure

### Verification Pipeline (MANDATORY)

After ANY code change, you MUST run the complete verification pipeline. This is non-negotiable.

```mermaid
graph TB
    CodeChange["Code Change"]
    TypeCheck["npm run type-check<br/>Fix ALL TypeScript errors"]
    Lint["npm run lint<br/>Fix ALL lint errors"]
    UnitTests["npm run test:unit<br/>ALL tests must pass"]
    Success["✓ Ready to Commit"]
    Failure["✗ Fix Issues & Re-run"]
    
    CodeChange --> TypeCheck
    TypeCheck -->|"Errors?"| Failure
    TypeCheck -->|"Pass"| Lint
    Lint -->|"Errors?"| Failure
    Lint -->|"Pass"| UnitTests
    UnitTests -->|"Failures?"| Failure
    UnitTests -->|"Pass"| Success
    
    Failure --> TypeCheck
```

**Zero Tolerance:** Breaking the verification pipeline blocks all progress. Fix immediately and re-run.

**Sources:** [CLAUDE.md:21-44]()

### Test Structure

The test suite is organized into unit tests and integration tests with shared utilities.

```mermaid
graph TB
    subgraph "Test Files"
        UnitTests["tests/unit/<br/>Unit tests for modules"]
        IntegrationSuite["tests/integration/suite.ts<br/>Main test suite (shared)"]
        StdioTest["tests/integration/stdio.test.ts<br/>STDIO transport tests"]
        SSETest["tests/integration/sse.test.ts<br/>SSE transport tests"]
        HTTPTest["tests/integration/streamable-http.test.ts<br/>HTTP transport tests"]
        Helpers["tests/helpers.ts<br/>Test utilities"]
        Const["tests/const.ts<br/>Test constants"]
    end
    
    subgraph "Test Execution"
        IntegrationSuite -.used by.-> StdioTest
        IntegrationSuite -.used by.-> SSETest
        IntegrationSuite -.used by.-> HTTPTest
        
        Helpers -.imported by.-> IntegrationSuite
        Const -.imported by.-> IntegrationSuite
    end
    
    subgraph "Test Commands"
        UnitCmd["npm run test:unit<br/>vitest run tests/unit"]
        IntegrationCmd["npm run test:integration<br/>Requires APIFY_TOKEN"]
    end
    
    UnitTests --> UnitCmd
    StdioTest --> IntegrationCmd
    SSETest --> IntegrationCmd
    HTTPTest --> IntegrationCmd
```

**Sources:** [CLAUDE.md:51-65](), [DEVELOPMENT.md:24-26]()

### Test Categories

| Category | Location | Purpose | Requirements |
|----------|----------|---------|--------------|
| **Unit Tests** | `tests/unit/` | Test individual modules in isolation | None |
| **Integration Tests** | `tests/integration/suite.ts` | Test complete tool execution flows | `APIFY_TOKEN` required |
| **Transport Tests** | `tests/integration/{stdio,sse,streamable-http}.test.ts` | Verify transport-specific behavior | Shared suite from `suite.ts` |

### Adding Integration Tests

**CRITICAL:** All integration test cases MUST be added to `tests/integration/suite.ts`, NOT as separate files.

The `suite.ts` file exports `createIntegrationTestsSuite()`, which is used by all transport modes. This ensures tests run across all transport types (STDIO, SSE, HTTP).

**Template:**

```typescript
it('should do something awesome', async () => {
    client = await createClientFn({ tools: ['actors'] });
    const result = await client.callTool({
        name: 'search-actors',
        arguments: { keywords: 'test' },
    });
    expect(result.content).toBeDefined();
    await client.close();
});
```

**Sources:** [CLAUDE.md:73-97]()

### Test Execution

```bash
# Unit tests (agents can run)
npm run test:unit

# Integration tests (humans only - requires APIFY_TOKEN)
npm run test:integration

# Type checking (fastest verification)
npm run type-check

# Linting (with auto-fix)
npm run lint
npm run lint:fix
```

**Sources:** [CLAUDE.md:51-56]()

---

## Code Standards

### Naming Conventions

The codebase follows strict naming conventions to maintain consistency and readability.

| Element | Convention | Example |
|---------|-----------|---------|
| **Global Constants** | `UPPER_SNAKE_CASE` | `MAX_CACHE_SIZE`, `DEFAULT_TOOLS` |
| **Functions & Variables** | `camelCase` | `processInput`, `actorId` |
| **Classes, Types, Components** | `PascalCase` | `ActorsMcpServer`, `ToolEntry`, `ActorCard` |
| **Files & Folders** | `snake_case` | `apify_client.ts`, `tool_loader/` |
| **Endpoint Paths** | `kebab-case` | `/search-actors`, `/get-actor-run` |
| **Booleans** | Prefix: `is`, `has`, `should` | `isApiTokenRequired`, `hasDataset` |
| **Units** | Suffix with unit | `externalCostUsd`, `timeoutMillis` |
| **Date/Time** | Suffix: `At` | `updatedAt`, `startedAt` |
| **Zod Validators** | Suffix: `Validator` | `inputValidator`, `toolArgsValidator` |

**Sources:** [CONTRIBUTING.md:68-79]()

### Enumerations

Define enumerations as `as const` objects, NOT TypeScript `enum`.

```typescript
export const ACTOR_STATUS = {
    READY: 'READY',
    RUNNING: 'RUNNING',
    SUCCEEDED: 'SUCCEEDED',
} as const;
export type ACTOR_STATUS = ValueOf<typeof ACTOR_STATUS>;
```

**Sources:** [CONTRIBUTING.md:124-136]()

### Function Parameters

| Scenario | Rule | Example |
|----------|------|---------|
| ≤ 3 parameters | Comma-separated list OK | `getActor(actorId, userId, token)` |
| > 3 parameters | Single object parameter REQUIRED | `ensureAccess({ actorId, userId, token, req })` |
| Optional parameters | Must be at end | `search(query, limit?, offset?)` |

**Optional Parameters:**
- Use `?` if calling without the parameter makes sense
- Use `| undefined` if the parameter should be passed but might be undefined

**Sources:** [CONTRIBUTING.md:94-115]()

### Type Organization

```mermaid
graph TB
    subgraph "Type Locations"
        RootTypes["src/types.ts<br/>Shared/public types<br/>ToolEntry, ActorInfo, ServerMode"]
        ModuleTypes["module/types.ts<br/>Module-specific types<br/>Co-located with usage"]
        InlineTypes["Inline types<br/>Single-use types<br/>Defined where used"]
        FolderTypes["folder/types.ts<br/>Types shared within folder<br/>Multiple files share"]
    end
    
    Public["Public API"] --> RootTypes
    Module["Module-internal"] --> ModuleTypes
    Complex["Complex shared"] --> FolderTypes
    Simple["Simple local"] --> InlineTypes
```

**Rules:**
- Centralize shared/public types in `src/types.ts`
- Co-locate module-specific types next to usage
- Use folder-level `types.ts` when multiple files share types
- Avoid inflating root `types.ts` with internal types

**Sources:** [CONTRIBUTING.md:142-145]()

### Tool Implementation Pattern

All tools follow a consistent implementation pattern defined in `src/tools/`.

```mermaid
graph TB
    subgraph "Tool Definition"
        ToolEntry["ToolEntry<br/>name, description, inputSchema"]
        ZodSchema["Zod Schema<br/>Input validation"]
        CallFunction["call() function<br/>Tool execution logic"]
    end
    
    subgraph "Tool Registration"
        Categories["src/tools/categories.ts<br/>toolCategories object"]
        Loader["loadToolsFromInput()<br/>Tool discovery & loading"]
        Registry["Tool Registry<br/>Map<string, ToolEntry>"]
    end
    
    subgraph "Tool Types"
        ActorTool["Actor Tools<br/>type: 'actor'<br/>Wraps Apify Actors"]
        InternalTool["Internal Tools<br/>type: 'internal'<br/>Helper operations"]
        McpTool["Actor MCP Tools<br/>type: 'actor-mcp'<br/>Proxy to other servers"]
    end
    
    ToolEntry --> ZodSchema
    ZodSchema --> CallFunction
    
    ToolEntry --> Categories
    Categories --> Loader
    Loader --> Registry
    
    Registry --> ActorTool
    Registry --> InternalTool
    Registry --> McpTool
```

**Key Principles:**
1. Always use `HelperTools` enum for tool names (except in integration tests)
2. Validate inputs with Zod schemas
3. Return user-friendly error messages with suggestions
4. Never call Apify API directly - use `src/utils/apify_client.ts`
5. Implement caching for Actor schemas and details using `src/utils/ttl_lru.ts`

**Sources:** [CONTRIBUTING.md:200-208](), [src/tools/categories.ts:1-159]()

### Error Handling

```mermaid
graph TB
    Error["Error Occurs"]
    
    subgraph "Client Errors (4xx)"
        UserError["User Error<br/>Invalid input, not found"]
        LogSoftFail["Log as softFail<br/>or appropriate level"]
    end
    
    subgraph "Server Errors (5xx)"
        InternalError["Internal Error<br/>Unexpected failures"]
        LogException["Log with log.exception<br/>or log.error"]
    end
    
    Error --> UserError
    Error --> InternalError
    
    UserError --> LogSoftFail
    InternalError --> LogException
    
    LogSoftFail --> Throw["Throw Error"]
    LogException --> Throw
    
    style Throw fill:#f9f9f9
```

**Anti-Pattern:** Do NOT log then throw. Logging should happen at the catch site, not the throw site.

```typescript
// ❌ Don't
log.error('Something failed');
throw new Error('Something failed');

// ✅ Do
throw new Error('Something failed');
```

**Sources:** [CONTRIBUTING.md:175-184]()

### Code Structure Best Practices

| Principle | Implementation |
|-----------|----------------|
| **Keep logic flat** | Return early, avoid deep nesting, minimize `else` clauses |
| **Readability first** | Small focused functions, descriptive names |
| **Minimal parameters** | Pass only what functions actually use |
| **Reuse utilities** | Import from `src/utils/` instead of re-implementing |
| **Avoid intermediate variables** | Inline single-use expressions unless complex |
| **Immutability** | Never mutate function parameters (document if unavoidable) |

**Sources:** [CONTRIBUTING.md:56-169]()

---

## CI/CD Pipeline

### Build and Release Workflow

```mermaid
graph TB
    subgraph "Code Changes"
        Commit["Git Commit<br/>feat/fix/chore"]
        PR["Pull Request<br/>Conventional Commits title"]
    end
    
    subgraph "Verification (Required)"
        TypeCheck["Type Check<br/>tsc -b"]
        Lint["Lint<br/>ESLint"]
        UnitTest["Unit Tests<br/>vitest"]
        IntegrationTest["Integration Tests<br/>All transports"]
    end
    
    subgraph "Build Artifacts"
        CoreBuild["Core Build<br/>dist/"]
        WebBuild["Widget Build<br/>dist/web/"]
    end
    
    subgraph "Publishing"
        NPMPackage["NPM Registry<br/>@apify/actors-mcp-server"]
        MCPBPackage["MCPB Packaging<br/>apify-mcp-server.mcpb"]
        MCPRegistry["MCP Registry<br/>via mcp-publisher"]
        BetaRelease["Beta Release<br/>pkg.pr.new"]
    end
    
    subgraph "Deployment"
        Internal["Internal Repo<br/>apify-mcp-server-internal"]
        Hosted["Hosted Server<br/>mcp.apify.com"]
    end
    
    Commit --> PR
    PR --> TypeCheck
    TypeCheck --> Lint
    Lint --> UnitTest
    UnitTest --> IntegrationTest
    
    IntegrationTest --> CoreBuild
    IntegrationTest --> WebBuild
    
    CoreBuild --> NPMPackage
    WebBuild --> NPMPackage
    
    NPMPackage --> MCPBPackage
    MCPBPackage --> MCPRegistry
    
    NPMPackage --> BetaRelease
    NPMPackage --> Internal
    Internal --> Hosted
```

**Sources:** [CLAUDE.md:99-101](), [CONTRIBUTING.md:8-26]()

### Release Types

| Release Type | Trigger | Version | Target | Purpose |
|-------------|---------|---------|--------|---------|
| **Stable Release** | Manual workflow | Semantic versioning | NPM, MCP Registry | Production releases |
| **Beta Release** | Pull request | `0.0.0-pr-<number>` | pkg.pr.new | Pre-merge testing |
| **Internal Update** | NPM publish | Matching version | `apify-mcp-server-internal` | Hosted server dependency |

### Commit Message Format

All commits and PR titles MUST follow [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>: <description>
<type>!: <description>  (breaking change)
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `chore` - Maintenance
- `refactor` - Code restructuring
- `docs` - Documentation

**Examples:**
```
feat: Add new tool for fetching actor details
feat!: Migrate to new MCP SDK version [internal]
fix: Handle connection errors gracefully
refactor: Improve type definitions [ignore]
chore: Update dependencies
```

**Annotations:**
- `[internal]` - Internal change, skip changelog
- `[ignore]` - Skip version bump

**Sources:** [CONTRIBUTING.md:8-26]()

### GitHub Actions Workflows

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Manual Release (Stable) | `.github/workflows/manual_release_stable.yaml` | Manual dispatch | Publish to NPM, MCPB, MCP Registry |
| Beta Release | `.github/workflows/pr_beta_release.yaml` | Pull request | Publish to pkg.pr.new for testing |
| CI Checks | `.github/workflows/ci.yaml` | Push, PR | Run verification pipeline |

### External Dependencies

**CRITICAL:** This package (`@apify/actors-mcp-server`) is used by the private `apify-mcp-server-internal` repository for the hosted server at `mcp.apify.com`. Breaking changes require coordination.

**Pre-merge Testing:** Use beta releases via `pkg.pr.new` to test changes in the internal repository before merging.

**Sources:** [CLAUDE.md:99-101]()

---

## Manual Testing

### Testing with Claude Code

The repository includes `.mcp.json` for using external MCP servers (like Storybook) within Claude Code.

Configuration steps:
1. Get `APIFY_TOKEN` from [Apify Console](https://console.apify.com/settings/integrations)
2. Create `.claude/settings.local.json`
3. Add environment variable:
   ```json
   {
     "env": {
       "APIFY_TOKEN": "<YOUR_APIFY_API_TOKEN>"
     }
   }
   ```
4. Restart Claude Code

**Sources:** [DEVELOPMENT.md:91-112](), [.mcp.json:1-12]()

### Testing with ChatGPT (ngrok)

Expose the local server via ngrok for testing widget rendering on [chatgpt.com](https://chatgpt.com).

**Setup:**
1. Add to `~/.config/ngrok/ngrok.yml`:
   ```yaml
   tunnels:
     app:
       addr: 3001
       proto: http
       domain: mcp-apify.ngrok.dev
   ```
2. Start tunnel: `ngrok start app`
3. Server available at: `https://mcp-apify.ngrok.dev/mcp?ui=openai`

**ChatGPT Configuration:**
1. Settings → Connectors
2. Add custom connector
3. URL: `https://mcp-apify.ngrok.dev/mcp?ui=openai`
4. Use Refresh button after ngrok restarts

**Sources:** [DEVELOPMENT.md:176-209]()

### MCP Client Testing Workflow

```mermaid
graph TB
    subgraph "Human Setup"
        Configure["Configure MCP server<br/>in client (Claude, VS Code)"]
        Verify["Verify connection<br/>Tools listed automatically"]
        Ready["Tools available<br/>Ready for testing"]
    end
    
    subgraph "Agent Testing"
        InvokeTools["Invoke each tool<br/>through MCP client"]
        ValidInputs["Test happy path<br/>Valid inputs"]
        InvalidInputs["Test edge cases<br/>Invalid inputs"]
        VerifyBehavior["Verify behaviors<br/>Error messages, pagination"]
    end
    
    Configure --> Verify
    Verify --> Ready
    Ready --> InvokeTools
    
    InvokeTools --> ValidInputs
    InvokeTools --> InvalidInputs
    InvokeTools --> VerifyBehavior
```

**Key Tools to Test:**
- `search-actors` - Apify Store search
- `fetch-actor-details` - Actor information
- `call-actor` - Execute Actor with input
- `get-actor-output` - Retrieve results with field filtering
- `search-apify-docs` - Documentation search
- `fetch-apify-docs` - Fetch documentation page

**Sources:** [DEVELOPMENT.md:113-144]()

---

## Development Best Practices

### Core Philosophy

The codebase follows a minimalist philosophy:

- **Simple is better than complex**
- **Ruthlessly minimal** - Only implement what's explicitly in scope
- **Lightweight** - Measure complexity by lines of code, not abstractions
- **No over-engineering** - Solve the current problem, not hypothetical ones
- **No unsolicited features** - Don't add anything not requested

**Sources:** [CLAUDE.md:12-19]()

### Anti-Patterns to Avoid

| Anti-Pattern | Why It's Bad | Correct Approach |
|-------------|--------------|------------------|
| Call Apify API directly | Bypasses caching and utilities | Use `src/utils/apify_client.ts` |
| Mutate function parameters | Unexpected side effects | Return new objects |
| Skip input validation | Security and stability issues | Always validate with Zod |
| Use `Promise.then()` | Less readable, harder to debug | Use `async/await` |
| Add unnecessary features | Increases complexity | Only implement requested features |
| Refactor working code | Introduces risk | Refactor only when explicitly asked |
| Create premature abstractions | Overengineering | Wait for clear patterns |

**Sources:** [CONTRIBUTING.md:209-220]()

### Git Ignore Patterns

The `.gitignore` file excludes several categories of files:

| Pattern | Purpose |
|---------|---------|
| `.idea`, `.vscode` | IDE configurations |
| `dist/`, `node_modules/` | Build outputs, dependencies |
| `apify_storage/`, `crawlee_storage/` | Local storage directories |
| `.aider*` | Aider coding agent files |
| `key.pem` | MCP registry private key |
| `opencode.json` | Opencode client MCP config |
| `__pycache__/`, `*.pyc` | Python cache files |

**Sources:** [.gitignore:1-37]()

---


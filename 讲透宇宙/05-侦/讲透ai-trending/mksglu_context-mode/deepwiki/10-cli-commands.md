<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 10 CLI Commands · fetched 2026-11-19 -->

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)

</details>



This document describes the `context-mode` command-line interface (CLI), which provides diagnostic, update, search, and hook dispatch capabilities. The CLI is platform-aware and uses the adapter system to provide consistent behavior across all supported platforms.

For information about the platform adapter system that the CLI uses, see [Platform Adapters](#6).

---

## CLI Architecture and Entry Point

The CLI entry point parses command-line arguments and dispatches to specific command handlers. If no command is specified, it starts the MCP server.

### Command Routing Diagram

```mermaid
graph TD
    Entry["CLI Entry Point<br/>cli.ts:182-225"]
    
    Entry -->|"args[0] === 'doctor'"| Doctor["doctor()<br/>cli.ts:404-697"]
    Entry -->|"args[0] === 'upgrade'"| Upgrade["upgrade()<br/>cli.ts:704-1051"]
    Entry -->|"args[0] === 'hook'"| Hook["hookDispatch()<br/>cli.ts:158-180"]
    Entry -->|"args[0] === 'index'"| Index["ContentStore.index()<br/>cli.ts:200"]
    Entry -->|"args[0] === 'search'"| Search["searchWithFallback()<br/>cli.ts:212"]
    Entry -->|"no args"| Server["import('./server.js')<br/>Start MCP server"]
    
    Doctor --> Detect["detectPlatform()<br/>adapters/detect.ts"]
    Upgrade --> Detect
    Hook --> HOOK_MAP["HOOK_MAP<br/>cli.ts:77-156"]
    
    Detect --> Adapter["getAdapter()<br/>Returns HookAdapter"]
```

**Sources:** [src/cli.ts:182-225](), [src/adapters/detect.ts:1-20]()

---

## Command Dispatch Mechanism

The CLI uses a simple argument-based dispatch with platform auto-detection:

| Command | Syntax | Handler Function | Source |
|---------|--------|------------------|----------------|
| `doctor` | `context-mode doctor` | `doctor()` | [src/cli.ts:404-697]() |
| `upgrade` | `context-mode upgrade` | `upgrade()` | [src/cli.ts:704-1051]() |
| `hook` | `context-mode hook <platform> <event>` | `hookDispatch()` | [src/cli.ts:158-180]() |
| `index` | `context-mode index <path>` | `ContentStore.addFile()` | [src/cli.ts:200-204]() |
| `search` | `context-mode search <query>` | `searchWithFallback()` | [src/cli.ts:210-221]() |
| `statusline` | `context-mode statusline` | `printStatusLine()` | [src/cli.ts:192]() |
| _(default)_ | `context-mode` | Server import | [src/cli.ts:227-233]() |

**Sources:** [src/cli.ts:182-225]()

---

## doctor Command: Diagnostic Pipeline

The `doctor` command runs a comprehensive diagnostic suite that validates runtime configuration, hook setup, FTS5 support, and version status. It is the primary tool for troubleshooting installation issues.

For details, see [doctor Command](#10.1).

### Diagnostic Flow

```mermaid
flowchart TD
    Start["doctor() invoked"]
    
    Start --> Detect["detectPlatform()<br/>cli.ts:408"]
    Detect --> Adapter["getAdapter()<br/>cli.ts:409"]
    
    Adapter --> Runtime["Runtime Detection<br/>detectRuntimes()<br/>cli.ts:425"]
    Runtime --> Available["getAvailableLanguages()<br/>cli.ts:426"]
    
    Available --> Server["Server initialization test<br/>cli.ts:474-499"]
    Server --> TestJS["Execute test JS code<br/>cli.ts:479-482"]
    
    TestJS --> Hooks["Validate hooks<br/>adapter.validateHooks()<br/>cli.ts:502-516"]
    Hooks --> FTS5["Test FTS5 / better-sqlite3<br/>cli.ts:544-570"]
    
    FTS5 --> Version["Version checks<br/>cli.ts:573-617"]
    Version --> Summary["Display summary<br/>cli.ts:683-696"]
```

**Sources:** [src/cli.ts:404-697]()

---

## upgrade Command: In-Place Update Mechanism

The `upgrade` command performs an in-place update by cloning the GitHub repository, building the source, and copying the new bundles into the current installation location. It also handles sibling MCP process termination to avoid file locks.

For details, see [upgrade Command](#10.2).

### Upgrade Pipeline

```mermaid
flowchart TD
    Start["upgrade() invoked"]
    
    Start --> Sibling["killSiblingMcpServers()<br/>cli.ts:730"]
    Sibling --> Clone["Clone GitHub repo<br/>cli.ts:743-754"]
    
    Clone --> Build["npm run build<br/>cli.ts:776-781"]
    Build --> CleanCache["sweepStaleMcpJson()<br/>cli.ts:786"]
    
    CleanCache --> Copy["Copy files in-place<br/>cli.ts:803-814"]
    Copy --> ProdDeps["npm install --production<br/>cli.ts:820-826"]
    
    ProdDeps --> EnsureDeps["ensure-deps.mjs<br/>cli.ts:840"]
    EnsureDeps --> Configure["adapter.configureAllHooks()<br/>cli.ts:986-991"]
    
    Configure --> Perms["adapter.setHookPermissions()<br/>cli.ts:995-1014"]
    Perms --> RunDoctor["Run doctor to verify<br/>cli.ts:1033-1050"]
```

**Sources:** [src/cli.ts:704-1051](), [src/util/sibling-mcp.ts:1-20]()

---

## hook Command: Hook Dispatch System

The `hook` command is invoked by platform hook configurations (like Claude Code's `preToolUse`) to dispatch to specific hook scripts. It handles cross-platform path normalization and stderr suppression.

For details, see [hook Command](#10.3).

### Stderr Suppression Strategy

The hook dispatch suppresses stderr to prevent native module (`better-sqlite3`) initialization messages from causing hook failures on platforms that interpret ANY stderr output as failure (e.g., Claude Code):

1. **Close stderr fd**: `closeSync(2)` closes file descriptor 2 [src/cli.ts:164]().
2. **Redirect to devNull**: `openSync(devNull, "w")` opens the OS null device, which acquires fd 2 [src/cli.ts:165]().
3. **Fallback**: If the above fails, it overrides `process.stderr.write` [src/cli.ts:167]().

**Sources:** [src/cli.ts:158-180]()

---

## Helper Functions

The CLI provides several utility functions used across commands:

| Function | Purpose | Returns | Source |
|----------|---------|---------|----------------|
| `toUnixPath(p)` | Converts Windows backslashes to forward slashes for Bash compatibility | `string` | [src/cli.ts:250-252]() |
| `getPluginRoot()` | Determines the plugin installation directory (handles `build/` vs root) | `string` | [src/cli.ts:254-262]() |
| `getLocalVersion()` | Reads version from `package.json` | `string` | [src/cli.ts:264-271]() |
| `fetchLatestVersion()` | Fetches latest version from npm registry | `Promise<string>` | [src/cli.ts:273-298]() |

**Sources:** [src/cli.ts:250-298]()

### Plugin Root Detection Logic

The `getPluginRoot()` function determines whether the CLI is running from the bundled version or the compiled version in the `build/` directory:

```mermaid
flowchart LR
    Start["getPluginRoot()"] --> GetDir["dirname(fileURLToPath(import.meta.url))"]
    GetDir --> Check{Ends with '/build'<br/>or '\\build'?}
    Check -->|Yes| Up["resolve(dir, '..')"]
    Check -->|No| Stay["dir"]
    Up --> Return["Return path"]
    Stay --> Return
```

**Sources:** [src/cli.ts:254-262]()

---


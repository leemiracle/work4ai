<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 8 Infrastructure & Filesystem Utilities · fetched 2026-11-16 -->

# Infrastructure & Filesystem Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [internal/envstore/parser.go](internal/envstore/parser.go)
- [internal/envstore/permissions.go](internal/envstore/permissions.go)
- [internal/envstore/store.go](internal/envstore/store.go)
- [internal/envstore/store_test.go](internal/envstore/store_test.go)
- [internal/envstore/validation.go](internal/envstore/validation.go)
- [internal/tool/browser/browser_integration_test.go](internal/tool/browser/browser_integration_test.go)
- [internal/tool/browser/service.go](internal/tool/browser/service.go)
- [internal/tool/browser/snapshot.go](internal/tool/browser/snapshot.go)
- [internal/tool/file/ignore.go](internal/tool/file/ignore.go)
- [internal/tool/file/ignore_test.go](internal/tool/file/ignore_test.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)
- [internal/workspace/workspace_test.go](internal/workspace/workspace_test.go)
- [internal/workspace/workspace_windows_test.go](internal/workspace/workspace_windows_test.go)

</details>



This page details the internal utility packages that provide foundational services for AgentDock, focusing on crash-safe filesystem operations, security enforcement, environment isolation, and workspace management.

## Filesystem & Path Security

AgentDock implements several layers of protection and utility for filesystem access to ensure that tool execution remains bounded and resilient to system failures.

### Workspace Management
The `workspace` package manages path resolution and the Current Working Directory (CWD) for the agent's session. It handles the mapping between "Display Paths" (relative to the workspace root) and "Absolute Paths" on the host filesystem.

- **Root Enforcement**: The `Workspace` rejects using the filesystem root as a default directory [internal/workspace/workspace.go:44-46]().
- **Symlink Evaluation**: All resolutions via `ResolveExisting` or `ResolveForWrite` perform `filepath.EvalSymlinks` to ensure the runtime is operating on real paths [internal/workspace/workspace.go:122-126, 139-142]().
- **Home Expansion**: Supports `~` and `~/` expansion based on the operating system's user home directory [internal/workspace/workspace.go:101-112]().

### Secure Path Enforcement
The `securepath` package (referenced by `envstore`) ensures that sensitive directories and files (like environment variables or credentials) are created with restricted permissions.
- **Private Access**: `EnsurePrivate` is used to enforce `0o700` for directories and `0o600` for files on Unix-like systems [internal/envstore/permissions.go:11-21]().

### Atomic & Locked Operations
To prevent data corruption during crashes or concurrent access:
- **`atomicfile`**: Used for writing environment files. It writes to a temporary file and performs a rename to ensure the target file is never in a partially written state [internal/envstore/store.go:210-212]().
- **`filelock`**: Provides inter-process locking using a `.store.lock` file to synchronize access to shared resources like the `envstore` [internal/envstore/store.go:53-66]().

**Sources:** [internal/workspace/workspace.go:1-204](), [internal/envstore/store.go:53-66](), [internal/envstore/permissions.go:1-28]()

---

## Environment Store (`envstore`)

The `envstore` package provides per-skill and per-MCP-server environment variable isolation. It persists these variables in `.env` files within the AgentDock home directory.

### Scope and Isolation
Variables are scoped by `ScopeKind`:
- **`ScopeSkill`**: Environment variables specific to an AgentDock Skill.
- **`ScopeMCP`**: Variables for external MCP servers.

### Data Flow: Environment Persistence
The following diagram illustrates how environment variables are validated, locked, and written to disk.

```mermaid
graph TD
    subgraph "Public API"
        Set["Store.Set(Scope, Key, Value)"]
        Load["Store.Load(Scope)"]
    end

    subgraph "Concurrency Control"
        AL["acquireStoreLock()"]
        FL[".store.lock (filelock)"]
        MU["sync.Mutex"]
    end

    subgraph "Validation & Security"
        VK["ValidateKey(key)"]
        VS["validateScope(scope)"]
        SP["securepath.EnsurePrivate"]
    end

    subgraph "Storage Layer"
        AF["atomicfile.Write"]
        ENV[".env file"]
    end

    Set --> VS
    Set --> VK
    Set --> AL
    AL --> MU
    AL --> FL
    Set --> AF
    AF --> SP
    SP --> ENV
    Load --> AL
    Load --> ENV
```
**Sources:** [internal/envstore/store.go:18-40](), [internal/envstore/store.go:77-97](), [internal/envstore/permissions.go:11-21]()

### Implementation Details
- **Size Limits**: To prevent resource exhaustion, environment files are limited to 1MB (`maxEnvironmentFileBytes`) [internal/envstore/store.go:24]().
- **Shell Compatibility**: The parser supports standard shell syntax, including `export` prefixes, single/double quotes, and comments [internal/envstore/store_test.go:119-135]().
- **Permission Enforcement**: Files are strictly `0o600` and directories `0o700` [internal/envstore/store.go:210-214]().

---

## Ignore Logic & Pattern Matching

AgentDock implements a custom `.gitignore` parser to honor project-level exclusions during file searches and directory listings.

- **Hierarchy Support**: The `ignoreMatcher` traverses the directory tree to find and apply nested `.gitignore` files [internal/tool/file/ignore.go:43-49]().
- **Git Compatibility**: It specifically handles `!negation` rules, `dir/` only patterns, and `rooted` patterns (starting with `/`) [internal/tool/file/ignore.go:103-138]().
- **Special Paths**: It automatically resolves `.git/info/exclude` and handles Git worktrees by reading the `commondir` pointer [internal/tool/file/ignore.go:192-226]().

**Sources:** [internal/tool/file/ignore.go:1-226](), [internal/tool/file/ignore_test.go:12-50]()

---

## Build Information

The `buildinfo` package captures metadata at compile time to assist in debugging and version reporting.

| Field | Description | Source |
| :--- | :--- | :--- |
| `Version` | Semantic version string (e.g., `0.8.1`) | [internal/buildinfo/buildinfo.go:9]() |
| `Commit` | 12-character VCS revision (git hash) | [internal/buildinfo/buildinfo.go:47-52]() |
| `BuildDate` | Timestamp of the build | [internal/buildinfo/buildinfo.go:53-55]() |
| `GoVersion` | The version of the Go compiler used | [internal/buildinfo/buildinfo.go:29]() |
| `Platform` | Target OS and Architecture (e.g., `darwin/arm64`) | [internal/buildinfo/buildinfo.go:30]() |

The `Current()` function populates this data using `runtime/debug.ReadBuildInfo()` if the values weren't injected via linker flags [internal/buildinfo/buildinfo.go:24-57]().

**Sources:** [internal/buildinfo/buildinfo.go:1-57]()

---

## Browser Utilities

While browser automation is covered in the Tools section, the infrastructure provides core primitives for session and snapshot management.

### Session Lifecycle
The `browser.Service` manages a map of active browser sessions, each associated with a specific `chromedp` context.

```mermaid
graph LR
    subgraph "browser.Service"
        SessMap["sessions map[string]*session"]
        ProfMap["profiles map[string]string"]
    end

    subgraph "browser.session"
        BCtx["browserCtx (context.Context)"]
        ACtx["allocatorCtx (context.Context)"]
        Targets["ownedTargets map[target.ID]struct{}"]
    end

    subgraph "External Process"
        CDP["Chrome/Edge Process"]
    end

    SessMap --> BCtx
    BCtx -- "CDP Protocol" --> CDP
    ProfMap -- "UserDataDir" --> CDP
```

### Snapshotting Logic
The `snapshot` method captures the current state of a page, including:
1. **DOM Snapshot**: A custom JavaScript expression (`domSnapshotExpression`) extracts visible text, focused elements, and interactive elements (buttons, links, inputs) [internal/tool/browser/snapshot.go:159-195]().
2. **Layout Metrics**: Captures viewport and full-page dimensions [internal/tool/browser/snapshot.go:89-101]().
3. **Visuals**: Captures a PNG screenshot, optionally covering the full page height [internal/tool/browser/snapshot.go:102-108]().
4. **Diagnostics**: Aggregates console errors, network failures, and unhandled exceptions [internal/tool/browser/snapshot.go:34-39]().

**Sources:** [internal/tool/browser/service.go:25-45](), [internal/tool/browser/snapshot.go:13-52](), [internal/tool/browser/snapshot.go:159-195]()

---


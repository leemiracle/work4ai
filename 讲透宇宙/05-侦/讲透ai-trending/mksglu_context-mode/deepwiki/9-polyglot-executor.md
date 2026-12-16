<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 9 Polyglot Executor · fetched 2026-11-19 -->

# Polyglot Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



The Polyglot Executor is the sandboxed code execution engine that enables `ctx_execute` and `ctx_execute_file` to run code in 12 programming languages: JavaScript, TypeScript, Python, Shell, Ruby, Go, Rust, PHP, Perl, R, Elixir, and C#. It creates isolated temporary directories for each execution, captures stdout/stderr, enforces timeout and memory limits, and provides safe environment variable passthrough for CLI tools.

This page covers the executor's architecture, subprocess management, and output handling. For details on runtime detection and performance tiers (e.g., Bun vs Node), see [Runtime Detection](#9.1). For the complete execution pipeline and script writing, see [Execution Pipeline](#9.2). For language-specific compilation and wrapping behaviors (like Rust two-stage compilation), see [Language-Specific Features](#9.3). For background process lifecycle management, see [Background Processes](#9.4).

---

## Executor Architecture

The `PolyglotExecutor` class ([src/executor.ts:130-311]()) manages the complete execution lifecycle. It maintains internal state for runtime availability via `RuntimeMap` ([src/runtime.ts:61-74]()), backgrounded process PIDs, and configurable limits for output size and execution time.

```mermaid
graph TB
    subgraph "PolyglotExecutor Class [src/executor.ts]"
        CONSTRUCTOR["constructor(opts)<br/>hardCapBytes: 100MB<br/>projectRootResolver<br/>runtimes: RuntimeMap"]
        RUNTIMES["#runtimes: RuntimeMap<br/>{ javascript: 'bun'|'node'<br/>typescript: 'bun'|'tsx'<br/>python: 'python3'<br/>shell: '/usr/bin/bash'<br/>... }"]
        BACKGROUNDED["#backgroundedPids: Set&lt;number&gt;<br/>Tracks detached processes"]
        
        EXECUTE["execute(opts)<br/>→ ExecResult"]
        EXECUTEFILE["executeFile(opts)<br/>→ ExecResult"]
        CLEANUP["cleanupBackgrounded()<br/>Kill all backgrounded PIDs"]
    end
    
    subgraph "Execution Pipeline [src/executor.ts]"
        MKTEMP["mkdtempSync()<br/>OS_TMPDIR / .ctx-mode-XXXXXX"]
        WRITESCRIPT["#writeScript()<br/>Write code to temp file<br/>Apply language wrappers"]
        BUILDCMD["buildCommand()<br/>runtime.ts:214-292<br/>Construct argv array"]
        SPAWN["#spawn()<br/>child_process.spawn<br/>Stream stdout/stderr"]
        RESULT["ExecResult<br/>{ stdout, stderr<br/>exitCode, timedOut<br/>backgrounded? }"]
    end
    
    subgraph "Special Cases"
        RUSTCOMPILE["#compileAndRun()<br/>rustc → binary → execute"]
        FILEEXEC["#wrapWithFileContent()<br/>Inject FILE_CONTENT variable"]
    end
    
    CONSTRUCTOR --> RUNTIMES
    CONSTRUCTOR --> BACKGROUNDED
    
    EXECUTE --> MKTEMP
    EXECUTEFILE --> FILEEXEC
    FILEEXEC --> EXECUTE
    
    MKTEMP --> WRITESCRIPT
    WRITESCRIPT --> BUILDCMD
    BUILDCMD -->|"rust"| RUSTCOMPILE
    BUILDCMD -->|"other"| SPAWN
    RUSTCOMPILE --> SPAWN
    
    SPAWN --> RESULT
    RESULT -->|"if background=true"| BACKGROUNDED
    
    CLEANUP --> BACKGROUNDED
```

**Diagram: PolyglotExecutor Class Structure and Execution Flow**

The executor is instantiated once per MCP server lifecycle, sharing runtime detection results across all tool calls. Each `execute()` invocation creates a fresh temp directory to isolate scripts from each other.

| Constructor Parameter | Default | Purpose |
|---|---|---|
| `hardCapBytes` | 104,857,600 (100MB) | Hard memory cap — kills process when total stdout+stderr exceeds this ([src/executor.ts:150]()) |
| `projectRoot` | `process.cwd()` | Working directory for shell scripts ([src/executor.ts:157]()) |
| `runtimes` | `detectRuntimes()` | Pre-detected runtime availability map ([src/executor.ts:159]()) |

**Sources:** [src/executor.ts:130-160](), [src/runtime.ts:61-74]()

---

## Execution Result Contract

All execution methods return an `ExecResult` ([src/types.ts:50-57]()) with guaranteed fields:

```typescript
interface ExecResult {
  stdout: string;        // Captured stdout
  stderr: string;        // Captured stderr
  exitCode: number;      // Process exit code (1 if timedOut)
  timedOut: boolean;     // true if timeout fired before completion
  backgrounded?: boolean; // true if process was detached (background mode)
}
```

The `exitCode` field is used by the server to determine if the output should be treated as an error. For details on how different languages report errors, see [Language-Specific Features](#9.3).

**Sources:** [src/types.ts:50-57](), [src/executor.ts:181-205]()

---

## Subprocess Spawning and Output Capture

The `#spawn()` method ([src/executor.ts:207-311]()) uses Node's `child_process.spawn` to create a subprocess with piped stdio. Output is accumulated in memory buffers until the process exits or reaches the hard cap.

```mermaid
sequenceDiagram
    participant Executor as PolyglotExecutor [#spawn]
    participant Spawn as child_process.spawn
    participant Process as Subprocess
    participant Buffers as Output Buffers
    participant Timer as setTimeout
    
    Executor->>Spawn: spawn(cmd, args, { stdio: 'pipe' })
    Spawn->>Process: Start process
    Process->>Buffers: stdout chunk
    Process->>Buffers: stderr chunk
    
    Note over Timer: timeout ms
    
    alt Process completes before timeout
        Process->>Executor: 'close' event (exitCode)
        Executor->>Buffers: Concatenate chunks
        Executor->>Executor: Return ExecResult
    else Timeout fires first
        Timer->>Executor: Timeout callback
        alt background=true
            Executor->>Process: proc.unref()
            Note over Process: Process continues<br/>independently
            Executor->>Executor: Return partial output<br/>backgrounded=true
        else background=false
            Executor->>Process: killTree(proc)
            Note over Process: SIGKILL on Unix<br/>taskkill /F /T on Windows
            Executor->>Executor: Return partial output<br/>timedOut=true
        end
    else Output exceeds hardCapBytes
        Buffers->>Executor: totalBytes > hardCapBytes
        Executor->>Process: killTree(proc)
        Executor->>Executor: Append cap message to stderr
        Executor->>Executor: Return capped output<br/>exitCode=1
    end
```

**Diagram: Subprocess Lifecycle and Output Capture**

### Hard Cap Enforcement

The executor tracks `totalBytes` across both stdout and stderr streams ([src/executor.ts:253-276]()). When `totalBytes` exceeds `hardCapBytes`, the process is killed immediately via `killTree` ([src/executor.ts:96-107]()) to prevent memory exhaustion. The cap message `[output capped at ... — process killed]` is appended to stderr.

**Sources:** [src/executor.ts:96-107](), [src/executor.ts:253-276]()

---

## Temp Directory Isolation

Each execution creates a unique temp directory using `mkdtempSync` ([src/executor.ts:183]()). Scripts are written to this directory with language-specific extensions defined in `SCRIPT_EXT` ([src/executor.ts:23-36]()).

| Language | Extension | Example Filename ([src/executor.ts:39-51]()) |
|---|---|---|
| JavaScript | `.js` | `script.js` |
| TypeScript | `.ts` | `script.ts` |
| Shell (Unix) | `.sh` | `script.sh` |
| Shell (Win/Pwsh) | `.ps1` | `script.ps1` |
| Shell (Win/Cmd) | `.cmd` | `script.cmd` |
| Rust | `.rs` | `script.rs` |
| Elixir | `.exs` | `script.exs` |
| C# | `.csx` | `script.csx` |

### Working Directory Rules

- **Shell scripts**: Execute in `projectRoot` ([src/executor.ts:199-201]()) so `git`, relative paths, and project-aware tools work naturally.
- **All other languages**: Execute in the temp directory ([src/executor.ts:201]()) where the script file is written.

For more details on script writing and path resolution, see [Execution Pipeline](#9.2).

**Sources:** [src/executor.ts:23-51](), [src/executor.ts:183-201]()

---

## Environment Construction

The `#buildSafeEnv()` method ([src/executor.ts:313-455]()) constructs a minimal environment that:
1. Passes through 60+ auth/config variables (GitHub, AWS, Docker, npm, etc.).
2. Sets safe defaults (`PYTHONDONTWRITEBYTECODE=1`, `NO_COLOR=1`).
3. Handles Windows-specific variables (`SYSTEMROOT`, `COMSPEC`).
4. Prevents MSYS2 path mangling with `MSYS_NO_PATHCONV=1` ([src/executor.ts:418]()).
5. Configures SSL cert paths for HTTPS requests ([src/executor.ts:440-451]()).

### PATH Restoration

On POSIX systems, the executor restores the parent `PATH` after shell startup to ensure tools installed in the user's environment are available to the script ([src/executor.ts:67-74]()).

**Sources:** [src/executor.ts:67-74](), [src/executor.ts:313-455]()

---

## Smart Truncation and Output Handling

While the executor captures raw output, the final result is often processed by `smartTruncate` at the tool level to fit within context window limits. For details on how output is formatted and truncated for different tools, see [Execution Pipeline](#9.2).

---

## Platform-Specific Subprocess Handling

### Windows: Process Tree Killing

On Windows, `proc.kill()` only kills the shell wrapper. The executor uses `taskkill /F /T /PID` ([src/executor.ts:97-100]()) to forcefully terminate the entire process tree. On Unix, it kills the entire process group by passing a negative PID ([src/executor.ts:104]()).

### Windows: Git Bash and PowerShell

The executor handles Windows shell detection to avoid visible console windows by setting `windowsHide: true` ([src/executor.ts:58-60]()). It also resolves non-WSL bash paths to ensure compatibility with Windows file paths ([src/runtime.ts:167-192]()). For PowerShell, it injects a UTF-8 BOM and encoding preludes to prevent character mangling ([src/executor.ts:82-92]()).

### Windows: Build Tool Rewriting

To fix issues with Maven (`mvn`) on Windows (MinGW path conversion bugs), the executor includes `rewriteWindowsBuildTools` which swaps bare `mvn` tokens for `mvn.cmd` ([src/executor.ts:136-171]()).

**Sources:** [src/executor.ts:58-60](), [src/executor.ts:82-92](), [src/executor.ts:95-107](), [src/executor.ts:136-171](), [src/runtime.ts:167-192]()

---

## Background Processes

The executor supports a background execution mode where processes are detached and allowed to run beyond the tool's timeout ([src/executor.ts:227-243]()). This is primarily used for starting local servers or long-running tasks.

For details on how these processes are managed and eventually cleaned up, see [Background Processes](#9.4).

**Sources:** [src/executor.ts:171-179](), [src/executor.ts:227-243]()

---

## File Execution Pattern

The `executeFile()` method ([src/executor.ts:110-119]()) wraps user code with a preamble that reads the target file into a `FILE_CONTENT` variable. This enables processing files without loading them into the LLM's context window.

For the specific wrapper implementations for each of the supported languages, see [Language-Specific Features](#9.3).

**Sources:** [src/executor.ts:110-119](), [src/executor.ts:457-489]()

---


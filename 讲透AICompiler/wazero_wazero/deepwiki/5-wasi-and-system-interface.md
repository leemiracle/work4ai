<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 5 WASI and System Interface · fetched 2026-11-17 -->

# WASI and System Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imports/assemblyscript/assemblyscript.go](imports/assemblyscript/assemblyscript.go)
- [imports/emscripten/emscripten.go](imports/emscripten/emscripten.go)
- [imports/wasi_snapshot_preview1/args.go](imports/wasi_snapshot_preview1/args.go)
- [imports/wasi_snapshot_preview1/clock.go](imports/wasi_snapshot_preview1/clock.go)
- [imports/wasi_snapshot_preview1/environ.go](imports/wasi_snapshot_preview1/environ.go)
- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/proc.go](imports/wasi_snapshot_preview1/proc.go)
- [imports/wasi_snapshot_preview1/random.go](imports/wasi_snapshot_preview1/random.go)
- [imports/wasi_snapshot_preview1/wasi.go](imports/wasi_snapshot_preview1/wasi.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)

</details>



This page documents wazero's implementation of WASI (WebAssembly System Interface) and the system abstraction layer that provides filesystem, clocks, random number generation, and other host capabilities to WebAssembly modules.

For information about host functions in general, see [Host Functions](#2.4). For details on runtime configuration of I/O and filesystem mounting, see [Configuration](#2.3).

## Overview

WASI provides a standardized interface for WebAssembly modules to access system resources in a sandboxed manner. wazero implements the `wasi_snapshot_preview1` specification, which defines functions for:

- **Filesystem operations**: opening, reading, writing, and managing files and directories.
- **Standard I/O**: stdin, stdout, and stderr streams.
- **Clocks**: wall clock time and monotonic time.
- **Random number generation**: cryptographically secure random data.
- **Process control**: exit codes and environment variables.

The implementation is structured in three layers:

1. **WASI Host Functions** (`imports/wasi_snapshot_preview1`): WebAssembly-facing implementations of WASI functions.
2. **System Abstraction** (`internal/sys`): Platform-independent abstractions for file descriptors and system context.
3. **Filesystem Backends** (`internal/sysfs`): Concrete implementations supporting various Go filesystem types.

**Architecture: WASI Implementation Layers**

```mermaid
graph TB
    subgraph "WebAssembly Module"
        WasmCode["Wasm Code"]
        WasmImports["Import Declarations<br/>'wasi_snapshot_preview1'"]
    end
    
    subgraph "WASI Host Functions (imports/wasi_snapshot_preview1)"
        FdRead["fdReadFn"]
        FdWrite["fdWriteFn"]
        PathOpen["pathOpenFn"]
        FdClose["fdCloseFn"]
        FdReaddir["fdReaddirFn"]
        ClockTimeGet["clockTimeGetFn"]
        RandomGet["randomGetFn"]
    end
    
    subgraph "System Abstraction (internal/sys)"
        FSContext["FSContext<br/>File Descriptor Table"]
        FileEntry["FileEntry<br/>Name, File, FS"]
        Context["Context<br/>Args, Environ, Clocks"]
    end
    
    subgraph "Filesystem Backends (internal/sysfs)"
        DirFS["DirFS<br/>Host directories"]
        AdaptFS["AdaptFS<br/>fs.FS adapter"]
        ReadFS["ReadFS<br/>Read-only wrapper"]
        OsFile["osFile<br/>OS file handle"]
        FsFile["fsFile<br/>fs.File wrapper"]
    end
    
    WasmImports --> FdRead
    WasmImports --> FdWrite
    WasmImports --> PathOpen
    
    FdRead --> FSContext
    FdWrite --> FSContext
    PathOpen --> FSContext
    FdClose --> FSContext
    FdReaddir --> FSContext
    
    ClockTimeGet --> Context
    RandomGet --> Context
    
    FSContext --> FileEntry
    FileEntry --> DirFS
    FileEntry --> AdaptFS
    FileEntry --> ReadFS
    
    DirFS --> OsFile
    AdaptFS --> FsFile
    ReadFS --> FsFile
```

Sources: [imports/wasi_snapshot_preview1/wasi.go:1-180](), [imports/wasi_snapshot_preview1/fs.go:1-150](), [internal/sys/fs.go:1-60](), [internal/sys/sys.go:15-30]()

## WASI Function Categories

wazero implements the following categories of WASI functions:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **File I/O** | `fd_read`, `fd_write`, `fd_pread`, `fd_pwrite` | Read and write file contents. |
| **File Metadata** | `fd_filestat_get`, `fd_filestat_set_size` | Query and modify file attributes. |
| **File Descriptor** | `fd_close`, `fd_fdstat_get`, `fd_fdstat_set_flags` | Manage file descriptor properties. |
| **Directory** | `fd_readdir`, `path_open`, `path_create_directory` | Navigate and modify directory structure. |
| **Path Operations** | `path_filestat_get`, `path_rename`, `path_unlink_file` | Operations on filesystem paths. |
| **Preopen** | `fd_prestat_get`, `fd_prestat_dir_name` | Discover pre-opened directories. |
| **Synchronization** | `fd_sync`, `fd_datasync` | Flush file data to storage. |
| **Memory Advice** | `fd_advise`, `fd_allocate` | Optimize file access patterns. |
| **Clocks** | `clock_time_get`, `clock_res_get` | Query system time. |
| **Random** | `random_get` | Generate random bytes. |
| **Process** | `proc_exit`, `args_get`, `environ_get` | Process lifecycle and environment. |

Sources: [imports/wasi_snapshot_preview1/fs.go:25-150](), [imports/wasi_snapshot_preview1/clock.go:12-117](), [imports/wasi_snapshot_preview1/wasi.go:181-200]()

## System Context and File Descriptors

The `sys.Context` maintains all module-scoped system resources. It is created during module instantiation and stores file descriptors, environment variables, clock sources, and random number generators.

**File Descriptor Management**

```mermaid
graph TB
    subgraph "internal/sys/sys.go"
        Context["Context<br/>args, environ"]
        FSContext["FSContext"]
    end
    
    subgraph "internal/sys/fs.go"
        FileEntry["FileEntry"]
        EntryName["Name: string"]
        EntryFS["FS: sys.FS"]
        EntryFile["File: sys.File"]
        EntryPreopen["IsPreopen: bool"]
    end
    
    subgraph "File Descriptors (FDs)"
        FdStdin["FdStdin (0)"]
        FdStdout["FdStdout (1)"]
        FdStderr["FdStderr (2)"]
        FdPreopen["FdPreopen (3+)"]
    end
    
    Context --> FSContext
    FSContext --> FdStdin
    FSContext --> FdStdout
    FSContext --> FdStderr
    FSContext --> FdPreopen
    
    FdPreopen --> FileEntry
    FileEntry --> EntryName
    FileEntry --> EntryFS
    FileEntry --> EntryFile
    FileEntry --> EntryPreopen
```

Sources: [internal/sys/sys.go:17-29](), [internal/sys/fs.go:14-30](), [internal/sys/fs.go:35-57]()

### Standard File Descriptors

File descriptors 0-2 are reserved for standard I/O:

- **FdStdin (0)**: Read-only input stream.
- **FdStdout (1)**: Write-only output stream.
- **FdStderr (2)**: Write-only error stream.

These are initialized in `InitFSContext` and mapped to `FileEntry` objects.

Sources: [internal/sys/fs.go:14-17](), [internal/sys/sys.go:191-194]()

### Pre-opened Directories

File descriptors starting at `FdPreopen` (3) represent pre-opened directories. These are configured via `FSConfig` and provide the guest module with access to host filesystems.

**Pre-open characteristics**:
- `IsPreopen` is `true` in the `FileEntry`.
- `Name` contains the guest path (e.g., `/`).
- `fd_close` on a pre-open is supported but returns `ESUCCESS` and removes it from the table.

Sources: [internal/sys/fs.go:18-30](), [internal/sys/fs.go:47-51](), [imports/wasi_snapshot_preview1/fs_test.go:173-180]()

## Filesystem Operations

### Opening Files

The `path_open` function resolves paths relative to a pre-opened directory. The internal `OpenFile` method on `FSContext` handles the allocation of the lowest available file descriptor.

Sources: [internal/sys/fs_test.go:73-88](), [imports/wasi_snapshot_preview1/fs.go:79-100]()

### Directory Reading

The `fd_readdir` function uses a `DirentCache` to handle directory entries, including synthetic `.` and `..` entries.

**Directory Entry Cache**:
- **dotEntries**: Synthesized `.` and `..` entries.
- **dirents**: Cached entries read from the underlying `sys.File`.
- **countRead**: Total count of entries read since the last rewind.

Sources: [internal/sys/fs.go:94-131](), [internal/sys/fs.go:166-201]()

### Clocks and Time

WASI provides access to realtime and monotonic clocks.

- **ClockIDRealtime**: Mapped to `WalltimeNanos()`.
- **ClockIDMonotonic**: Mapped to `Nanotime()`.

The resolution of these clocks is configured in the `sys.Context` and can be queried via `clock_res_get`.

Sources: [imports/wasi_snapshot_preview1/clock.go:42-60](), [imports/wasi_snapshot_preview1/clock.go:95-116](), [internal/sys/sys.go:66-89]()

## Filesystem Backend Implementations

wazero provides several backend implementations for the `sys.FS` interface:

### DirFS: Direct Host Access
`sysfs.DirFS` provides access to a host directory. It handles path cleaning and mapping to ensure the guest cannot escape the sandbox.

Sources: [internal/sys/fs_test.go:26-42](), [internal/sys/fs_test.go:202-214]()

### AdaptFS: Go fs.FS Adapter
`sysfs.AdaptFS` allows using any standard Go `fs.FS` (like `embed.FS` or `fstest.MapFS`) as a WASI filesystem.

Sources: [internal/sys/fs_test.go:33-50](), [internal/sys/sys_test.go:23-26]()

### ReadFS: Read-Only Wrapper
`sysfs.ReadFS` wraps another filesystem to prevent write operations, returning appropriate errors if the guest attempts to modify files.

Sources: [internal/sys/fs_test.go:44-46]()

## Performance Considerations

### Directory Read Caching
The `DirentCache` in `internal/sys` avoids re-reading the entire directory from the host OS when the guest performs multiple small `fd_readdir` calls. It supports a "sliding window" approach where only the necessary entries are buffered.

Sources: [internal/sys/fs.go:106-131]()

### Inode and Stat Caching
WASI functions like `fd_fdstat_get` and `fd_filestat_get` rely on `sys.File.Stat()`. Backend implementations like `osFile` may cache metadata to reduce the overhead of repeated system calls.

Sources: [imports/wasi_snapshot_preview1/fs.go:186-207](), [internal/sys/fs.go:134-144]()

For more details, see the following child pages:
- [WASI Overview](#5.1) — Detailed implementation of snapshot_preview1.
- [Filesystem Operations](#5.2) — Path resolution and file descriptor management.
- [System Abstraction Layer](#5.3) — The `sys.FS` and `sys.File` interfaces.
- [Standard I/O and Stdio Files](#5.4) — Stdin, stdout, and stderr handling.

---


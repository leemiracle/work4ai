<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Security Model and Access Control · fetched 2026-11-16 -->

# Security Model and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [src/filesystem/__tests__/directory-tree.test.ts](src/filesystem/__tests__/directory-tree.test.ts)
- [src/filesystem/__tests__/path-utils.test.ts](src/filesystem/__tests__/path-utils.test.ts)
- [src/filesystem/__tests__/path-validation.test.ts](src/filesystem/__tests__/path-validation.test.ts)
- [src/filesystem/__tests__/roots-utils.test.ts](src/filesystem/__tests__/roots-utils.test.ts)
- [src/filesystem/path-utils.ts](src/filesystem/path-utils.ts)
- [src/filesystem/path-validation.ts](src/filesystem/path-validation.ts)
- [src/filesystem/roots-utils.ts](src/filesystem/roots-utils.ts)

</details>



## Overview

The Filesystem Server implements a defense-in-depth security architecture that controls file system access for LLM clients. The security model enforces:

- **Directory access control** via `allowedDirectories` (configured through command-line or the MCP Roots protocol).
- **Path validation** through `validatePath()` with normalization and boundary checking [src/filesystem/lib.ts:99-140]().
- **Symlink resolution** via `fs.realpath()` to prevent escape attacks [src/filesystem/lib.ts:116-121]().
- **Atomic operations** using `{flag: 'wx'}` and atomic rename to prevent race conditions [src/filesystem/lib.ts:161-185]().
- **Cross-platform path handling** through `normalizePath()` and `expandHome()` [src/filesystem/path-utils.ts:39-112,119-124]().

**Sources:** [src/filesystem/index.ts:1-168](), [src/filesystem/lib.ts:1-200](), [src/filesystem/path-utils.ts:1-124]()

## Security Architecture Overview

**Diagram: Filesystem Security Validation Pipeline**

```mermaid
graph TD
    subgraph "Client Request Processing"
        RequestedPath["Requested Path"] --> expandHome["expandHome()"]
        expandHome --> pathResolve["path.resolve()"]
    end
    
    subgraph "Path Validation Pipeline"
        pathResolve --> normalizePath["normalizePath()"]
        normalizePath --> isPathWithinAllowed["isPathWithinAllowedDirectories()"]
        isPathWithinAllowed --> PathAllowed{Path in<br/>allowedDirectories?}
        PathAllowed -->|No| AccessDenied["throw Error:<br/>Access outside allowed"]
        PathAllowed -->|Yes| fsRealpath["fs.realpath()"]
    end
    
    subgraph "Symlink Resolution and Final Validation"
        fsRealpath --> FileExists{File Exists?}
        FileExists -->|Yes| CheckRealpath["Validate realpath<br/>against allowedDirectories"]
        FileExists -->|No| CheckParent["Validate parent<br/>directory realpath"]
        CheckRealpath --> TargetAllowed{Target in<br/>allowedDirectories?}
        CheckParent --> ParentAllowed{Parent in<br/>allowedDirectories?}
        TargetAllowed -->|No| SymlinkDenied["throw Error:<br/>Symlink target denied"]
        TargetAllowed -->|Yes| ReturnRealPath["Return validated<br/>real path"]
        ParentAllowed -->|No| ParentDenied["throw Error:<br/>Parent outside allowed"]
        ParentAllowed -->|Yes| ReturnOriginalPath["Return validated<br/>original path"]
    end
    
    subgraph "File Operations Layer"
        ReturnRealPath --> AtomicOps["Atomic Operations"]
        ReturnOriginalPath --> AtomicOps
        AtomicOps --> WriteWithFlag["writeFile({flag: 'wx'})"]
        AtomicOps --> AtomicRename["fs.rename() for overwrites"]
    end
```

The security pipeline consists of four stages: (1) path normalization, (2) boundary validation against `allowedDirectories`, (3) symlink resolution with `fs.realpath()`, and (4) atomic file operations.

**Sources:** [src/filesystem/lib.ts:99-140](), [src/filesystem/lib.ts:161-185](), [src/filesystem/path-validation.ts:5-86]()

## Directory Access Control

The security model enforces whitelist-based access control through the `allowedDirectories` state. All filesystem operations validate paths against this list before execution.

### Access Control Initialization Methods

The server supports two methods for configuring `allowedDirectories`:

| Method | Priority | Dynamic Updates | Configuration Point |
|--------|----------|-----------------|-------------------|
| Command-line arguments | Initial setup | No | [src/filesystem/index.ts:32-90]() |
| MCP Roots protocol | Runtime | Yes via `RootsListChangedNotificationSchema` | [src/filesystem/index.ts:16, 712-733]() |

During startup, the server resolves symlinks for provided arguments to ensure validation against "real" paths [src/filesystem/index.ts:51-60](). It also filters for accessible directories, exiting if none are valid [src/filesystem/index.ts:70-88]().

**Sources:** [src/filesystem/index.ts:32-93](), [src/filesystem/roots-utils.ts:52-77]()

### Global State Management

The `allowedDirectories` array is maintained in `lib.ts` as a module-level variable [src/filesystem/lib.ts:11]() and accessed through these functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `setAllowedDirectories(dirs)` | Replace `allowedDirectories` array | [src/filesystem/lib.ts:14-16]() |
| `getAllowedDirectories()` | Retrieve current whitelist | [src/filesystem/lib.ts:19-21]() |
| `validatePath(requestedPath)` | Validate path and return real path | [src/filesystem/lib.ts:99-140]() |

The `setAllowedDirectories()` function is called at three key points:
1. Initial setup from command-line arguments [src/filesystem/index.ts:93]().
2. After initial roots fetch during `oninitialized` [src/filesystem/index.ts:725]().
3. On runtime updates via `roots/list_changed` notification [src/filesystem/index.ts:706]().

**Sources:** [src/filesystem/lib.ts:11-21](), [src/filesystem/index.ts:93, 706, 725]()

### Directory Boundary Enforcement

The `isPathWithinAllowedDirectories()` function enforces boundaries by checking if the normalized path is within the allowed list [src/filesystem/path-validation.ts:50-86]().

**Diagram: Path Boundary Validation in isPathWithinAllowedDirectories()**

```mermaid
graph TD
    InputPath["Input Path (normalizedPath)"] --> CheckLoop["isPathWithinAllowedDirectories(normalizedPath, allowedDirectories)"]
    CheckLoop --> ForLoop["for (const allowedDir of allowedDirectories)"]
    ForLoop --> NormalizeAllowedDir["path.resolve(path.normalize(allowedDir))"]
    NormalizeAllowedDir --> IsAbsoluteAllowed{Is allowedDir absolute?}
    IsAbsoluteAllowed -->|No| SkipInvalidAllowedDir["Skip (throw Error)"]
    IsAbsoluteAllowed -->|Yes| ExactMatch{normalizedPath ===<br/>normalizedDir?}
    ExactMatch -->|Yes| Allowed["Return true"]
    ExactMatch -->|No| RootDirCheck{normalizedDir === path.sep?}
    RootDirCheck -->|Yes| PathStartsWithSep{normalizedPath.startsWith(path.sep)?}
    PathStartsWithSep -->|Yes| Allowed
    PathStartsWithSep -->|No| NextDir["Continue to next allowedDir"]
    RootDirCheck -->|No| WindowsDriveCheck{On Windows AND<br/>normalizedDir is drive root (e.g., C:\)?}
    WindowsDriveCheck -->|Yes| DriveMatch{normalizedPath on same drive<br/>AND starts with normalizedDir?}
    DriveMatch -->|Yes| Allowed
    DriveMatch -->|No| NextDir
    WindowsDriveCheck -->|No| PrefixCheck{normalizedPath.startsWith(<br/>normalizedDir + path.sep)?}
    
    PrefixCheck -->|Yes| Allowed
    PrefixCheck -->|No| NextDir
    NextDir --> ForLoop
    ForLoop --> NoMatch{All directories<br/>checked?}
    NoMatch -->|Yes| Denied["Return false"]
```

**Validation Examples:**

| Input Path | Allowed Directory | Result | Validation Logic |
|------------|------------------|--------|------------------|
| `/home/user/project/src/file.js` | `/home/user/project` | ✓ Allowed | `normalizedPath.startsWith(normalizedDir + path.sep)` |
| `/home/user/project` | `/home/user/project` | ✓ Allowed | `normalizedPath === normalizedDir` |
| `/home/user/project2` | `/home/user/project` | ✗ Denied | Prefix vulnerability check (missing separator) |
| `C:\Users\project\file.txt` | `C:\Users\project` | ✓ Allowed | `normalizedPath.startsWith(normalizedDir + path.sep)` (on Windows) |
| `C:\` | `C:\` | ✓ Allowed | `normalizedPath === normalizedDir` (on Windows) |
| `C:\Users\file.txt` | `C:\` | ✓ Allowed | `normalizedPath` on same drive and starts with `normalizedDir` (on Windows) |

**Sources:** [src/filesystem/path-validation.ts:50-86](), [src/filesystem/lib.ts:108-111](), [src/filesystem/__tests__/path-validation.test.ts:63-70, 144-153]()

## Cross-Platform Path Normalization

The `path-utils.ts` module handles the complexities of cross-platform path normalization, including special handling for Windows, Unix, and WSL (Windows Subsystem for Linux) environments.

### `normalizePath()` Function

The `normalizePath()` function [src/filesystem/path-utils.ts:39-112]() performs several crucial steps:
1.  **Removes surrounding quotes and whitespace** [src/filesystem/path-utils.ts:41]().
2.  **Preserves WSL paths** (e.g., `/mnt/c/`) as they are valid Linux paths even on Windows [src/filesystem/path-utils.ts:46-53, 97-103]().
3.  **Converts Unix-style Windows paths** (e.g., `/c/`) to Windows format (e.g., `C:\`) *only if* running on Windows [src/filesystem/path-utils.ts:61-63, 106-110]().
4.  **Normalizes backslashes** and handles UNC paths (`\\server\share`) [src/filesystem/path-utils.ts:66-78]().
5.  **Uses Node's `path.normalize`** for `.` and `..` segment resolution [src/filesystem/path-utils.ts:87]().
6.  **Ensures drive letters are capitalized** on Windows [src/filesystem/path-utils.ts:98-99]().
7.  **Converts forward slashes to backslashes** on Windows for consistency [src/filesystem/path-utils.ts:106-108]().

### `convertToWindowsPath()` Function

This helper function [src/filesystem/path-utils.ts:9-32]() specifically focuses on converting paths to Windows format when appropriate:
-   It explicitly **leaves WSL paths unchanged** [src/filesystem/path-utils.ts:11-15]().
-   It converts Unix-style Windows paths (`/c/`) to `C:\` format, but only when `process.platform === 'win32'` [src/filesystem/path-utils.ts:19-23]().
-   It ensures standard Windows paths use backslashes [src/filesystem/path-utils.ts:26-28]().

### `expandHome()` Function

The `expandHome()` function [src/filesystem/path-utils.ts:119-124]() expands `~/` or `~` to the user's home directory, providing convenience while maintaining security by resolving to an absolute path.

**Sources:** [src/filesystem/path-utils.ts:9-32, 39-112, 119-124](), [src/filesystem/__tests__/path-utils.test.ts:5-62, 65-170]()

## MCP Roots Protocol Integration

The Filesystem Server implements the MCP Roots protocol, enabling clients to dynamically provide the list of directories the server is permitted to access.

### Roots Protocol Workflow

**Diagram: MCP Roots Protocol Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant Server as "Filesystem Server<br/>(index.ts)"
    participant State as "allowedDirectories<br/>(lib.ts)"
    
    Note over Client,State: Initialization Phase
    Client->>Server: initialize request
    Server->>Server: oninitialized callback
    Server->>Client: listRoots() request
    Client-->>Server: response: {roots: Root[]}
    Server->>Server: getValidRootDirectories(roots)
    Server->>State: setAllowedDirectories(validDirs)
    
    Note over Client,State: Runtime Updates
    Client->>Server: roots/list_changed notification
    Server->>Client: listRoots() request
    Client-->>Server: response: {roots: Root[]}
    Server->>State: setAllowedDirectories(validDirs)
```

**Sources:** [src/filesystem/index.ts:699-733](), [src/filesystem/roots-utils.ts:52-77]()

### Roots Processing and Validation

The `getValidRootDirectories` function in `roots-utils.ts` converts root URI specifications into normalized, validated directory paths [src/filesystem/roots-utils.ts:52-77]().

| Component | Implementation | Role |
|-----------|----------------|------|
| `parseRootUri` | [src/filesystem/roots-utils.ts:13-25]() | Converts `file://` URIs or plain paths to absolute paths, expanding `~` and resolving symlinks via `fs.realpath()`. |
| `fs.realpath` | [src/filesystem/roots-utils.ts:20]() | Resolves symlinks in the root definition for security, ensuring the canonical path is used. |
| `fs.stat` | [src/filesystem/roots-utils.ts:65]() | Verifies the path exists and is a directory, preventing non-directory roots. |
| `formatDirectoryError` | [src/filesystem/roots-utils.ts:34-40]() | Provides consistent error logging for invalid roots. |

**Sources:** [src/filesystem/roots-utils.ts:13-77](), [src/filesystem/__tests__/roots-utils.test.ts:8-81]()

## Path Validation Pipeline

The `validatePath()` function implements a multi-stage validation pipeline. Each tool calls this before file operations to prevent traversal and symlink attacks.

**Diagram: validatePath() Multi-Stage Pipeline**

```mermaid
flowchart TD
    subgraph "Stage 1: Path Normalization"
        UserInput["User Input Path"] --> ExpandHome["expandHome()"]
        ExpandHome --> PathResolve["path.resolve() / resolveRelativePath...()"]
        PathResolve --> NormalizePath["normalizePath()"]
    end
    
    subgraph "Stage 2: Boundary Validation"
        NormalizePath --> CheckBoundaries["isPathWithinAllowedDirectories()"]
        CheckBoundaries --> WithinBoundaries{Path matches any<br/>allowed directory?}
        WithinBoundaries -->|No| Error1["throw Error: Access denied"]
        WithinBoundaries -->|Yes| ProceedToRealpath["Proceed to realpath resolution"]
    end
    
    subgraph "Stage 3: Symlink Resolution"
        ProceedToRealpath --> FsRealpath["fs.realpath(absolute)"]
        FsRealpath --> FileExists{File/directory<br/>exists?}
        FileExists -->|Yes| ValidateTarget["Check normalizedReal against allowed"]
        FileExists -->|No| ValidateParent["Check normalizedParent against allowed"]
    end
    
    subgraph "Stage 4: Final Validation"
        ValidateTarget --> TargetAllowed{Target in<br/>allowed?}
        ValidateParent --> ParentDirAllowed{Parent in<br/>allowed?}
        TargetAllowed -->|No| Error2["throw Error: Symlink target denied"]
        TargetAllowed -->|Yes| ReturnRealPath["Return realPath"]
        ParentDirAllowed -->|No| Error3["throw Error: Parent denied"]
        ParentDirAllowed -->|Yes| ReturnOriginalPath["Return absolute"]
    end
```

**Sources:** [src/filesystem/lib.ts:99-140](), [src/filesystem/lib.ts:76-96]()

## Attack Prevention Mechanisms

### Path Traversal Protection
The `normalizePath` function standardizes separators and resolves `..` segments using Node's `path.normalize` [src/filesystem/path-utils.ts:39-112](). Boundary checks in `isPathWithinAllowedDirectories` use a trailing separator check (`path.sep`) to prevent "prefix vulnerabilities" (e.g., `/home/user/project2` matching `/home/user/project`) [src/filesystem/path-validation.ts:80-82](). Null bytes (`\x00`) are also explicitly rejected in paths to prevent injection attacks [src/filesystem/path-validation.ts:23-25, 47-49]().

### Symlink Attack Prevention
The server resolves symlinks using `fs.realpath()` during validation [src/filesystem/lib.ts:116](). If the resolved path points outside `allowedDirectories`, access is denied [src/filesystem/lib.ts:118-120](). For new files, the server validates the parent directory's real path [src/filesystem/lib.ts:126-133](). This ensures that even if a symlink is created within an allowed directory, it cannot be used to access content outside the allowed scope.

### Race Condition Protection (TOCTOU)
The `writeFileContent` function implements a two-phase atomic write [src/filesystem/lib.ts:161-185]():
1. It first attempts to write with the `wx` flag (exclusive creation) [src/filesystem/lib.ts:165](). This fails if the file already exists, preventing accidental overwrites.
2. If the file exists (`EEXIST`), it writes to a random temporary file [src/filesystem/lib.ts:171-173]().
3. It then uses `fs.rename()` to atomically replace the target file [src/filesystem/lib.ts:174](). This ensures that the file is either fully written or not at all, preventing partial writes or corrupted files due to race conditions.

**Sources:** [src/filesystem/lib.ts:161-185](), [src/filesystem/path-utils.ts:39-112](), [src/filesystem/path-validation.ts:23-25, 47-49, 50-86]()

---


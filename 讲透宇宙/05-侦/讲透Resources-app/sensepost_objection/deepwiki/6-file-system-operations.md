<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 6 File System Operations · fetched 2026-11-16 -->

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/filesystem.ts](agent/src/android/filesystem.ts)
- [agent/src/generic/http.ts](agent/src/generic/http.ts)
- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [agent/src/rpc/other.ts](agent/src/rpc/other.ts)
- [objection/commands/filemanager.py](objection/commands/filemanager.py)
- [objection/commands/http.py](objection/commands/http.py)
- [objection/state/jobs.py](objection/state/jobs.py)
- [tests/commands/test_filemanager.py](tests/commands/test_filemanager.py)

</details>



This page covers the high-level architecture and capabilities used to interact with the file system on mobile devices within the objection framework. These operations enable security testers and developers to navigate directories, list files, upload, download, and delete files on both iOS and Android applications during runtime analysis. 

As a PARENT page, this document provides a high-level overview. For deep technical details, command flags, and implementation specifics, refer to the child pages:
- **6.1 File Manager Commands**: See [File Manager Commands](#6.1) for specific details on `cd`, `ls`, `pwd`, `download`, `upload`, `rm`, `cat`, command routing, CWD state management, and tab-completion caching.
- **6.2 Platform File System Agents**: See [Platform File System Agents](#6.2) for details on iOS `NSFileManager`, `frida-fs` integration, Android Java File APIs, and HTTP file serving utilities.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        User["User CLI Input"]
        Commands["File Commands (cd, ls, download)"]
    end

    subgraph "CodeEntitySpace"
        Manager["objection/commands/filemanager.py"]
        State["objection.state.filemanager.file_manager_state"]
        
        subgraph "AgentImplementations"
            IosFs["agent/src/ios/filesystem.ts"]
            AndroidFs["agent/src/android/filesystem.ts"]
        end
    end

    User --> Commands
    Commands --> Manager
    Manager --> State
    Manager -->|"iOS RPC"| IosFs
    Manager -->|"Android RPC"| AndroidFs

    classDef default stroke:#333,stroke-width:2px;
```

Sources: [objection/commands/filemanager.py:1-246](), [objection/state/filemanager.py:1-8]()

---

## Overview of File System Commands

Objection exposes a unified console interface for file system interactions that abstracts underlying platform differences. Through commands such as `cd`, `ls`, `pwd`, `download`, `upload`, `rm`, and `cat`, users can inspect and modify application sandboxes. 

The Python command dispatcher (`[objection/commands/filemanager.py]()`) validates paths, manages current working directory (CWD) states, and delegates calls via RPC to the Frida agent running inside the target process.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "filemanager.py"
    participant State as "file_manager_state"
    participant Agent as "Frida Agent RPC"

    User->>CLI: cd /path/to/dir
    CLI->>State: check path existence via platform helper
    State->>Agent: ios_file_exists / android_file_exists
    Agent-->>State: boolean result
    State-->>CLI: path valid
    CLI->>State: update cwd
    CLI-->>User: display new cwd
```

Sources: [objection/commands/filemanager.py:30-139](), [tests/commands/test_filemanager.py:15-125]()

---

## Platform-Agnostic Dispatch & State Management

Command execution relies on centralized state tracking via `file_manager_state` and `device_state` (`[objection/commands/filemanager.py:8-10]`). When a user issues a command like `pwd`, objection checks the host-side state before querying the target device via `[objection/state/connection.py]()`.

For path existence checks, directory traversal, and deletions, the dispatcher dynamically routes requests based on `device_state.platform` (`[objection/commands/filemanager.py:58-92]()`).

For details on command arguments, recursive downloads (`--folder`), and state synchronization, see [File Manager Commands](#6.1).

Sources: [objection/commands/filemanager.py:1-246](), [tests/commands/test_filemanager.py:1-190]()

---

## Agent-Side File System Implementations

On the target device, file operations are executed through platform-specific agent modules built on top of native and runtime APIs:
- **iOS (`[agent/src/ios/filesystem.ts]()`)**: Utilizes `NSFileManager` for sandbox checks, file attributes, and directory enumeration, combined with `frida-fs` for streaming file reads and writes (`[agent/src/ios/filesystem.ts:20-198]()`).
- **Android (`[agent/src/android/filesystem.ts]()`)**: Leverages `java.io.File` APIs via `frida-java-bridge` to handle directory listing, existence checks, and permissions, alongside `frida-fs` streams (`[agent/src/android/filesystem.ts:15-162]()`).

For deeper implementation details, stream handling, and permissions, see [Platform File System Agents](#6.2).

Sources: [agent/src/ios/filesystem.ts:1-198](), [agent/src/android/filesystem.ts:1-162]()

---

## Tab-Completion Optimization

To ensure smooth interactive REPL usage, objection maintains a short-listing cache (`_ls_cache`) defined in `[objection/commands/filemanager.py:16]()`. This cache stores directory listing entries temporarily to optimize tab-completion performance without continuously hitting the Frida RPC bridge during rapid navigation.

Sources: [objection/commands/filemanager.py:13-17]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 4 Windows API Examples · fetched 2026-11-16 -->

# Windows API Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [0x0006-directories-x86 Debug/0x0006-directories.exe](0x0006-directories-x86 Debug/0x0006-directories.exe)
- [0x0006-directories-x86 Debug/0x0006-directories.exe.i64](0x0006-directories-x86 Debug/0x0006-directories.exe.i64)
- [0x0010-movefile-x64 Debug/0x0010-movefile.exe](0x0010-movefile-x64 Debug/0x0010-movefile.exe)
- [0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64](0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe](0x0011-createfile-x64 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe](0x0012-writefile-x64 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2](0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.til](0x0012-writefile-x64 Debug/0x0012-writefile.exe.til)

</details>



This document provides a high-level overview of the practical Windows API examples included in the repository. These examples demonstrate fundamental interactions between user-mode applications and the Windows operating system, provided as compiled x86 and x64 binaries accompanied by IDA Pro analysis databases (.i64).

## Overview

The Windows API examples serve as a bridge between high-level programming and low-level binary analysis. Each example is designed to showcase specific API categories—such as File I/O, Directory Management, and UI interactions—while highlighting the architectural differences in calling conventions and PE structures between 32-bit and 64-bit Windows environments.

### API Examples Structure

The repository organizes these examples by functional category. Each directory typically contains the compiled executable, debug symbols, and an IDA Pro database for static analysis.

```mermaid
graph TD
    A["Windows API Examples"] --> B["File Operations"]
    A --> C["UI Operations"]
    A --> D["Directory Operations"]
    
    B --> CREATE["CreateFile / WriteFile"]
    B --> READ["ReadFile / MoveFile"]
    B --> COPY["CopyFile"]
    
    C --> HELLO["MessageBox / UI"]
    
    D --> DIR["Create / Remove Directory"]
    
    CREATE --> C1["0x0011-createfile-x64"]
    CREATE --> C2["0x0012-writefile-x64"]
    
    READ --> R1["0x0010-movefile-x64"]
    
    DIR --> D1["0x0006-directories-x86"]
    
    HELLO --> H1["0x0001-hello_world-x86/x64"]
```

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3](), [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-3](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-3]()

## Hello World Example
The Hello World example demonstrates the most basic interaction with the Windows UI subsystem. It focuses on the `MessageBoxA` function from `USER32.dll` and process termination via `ExitProcess` from `KERNEL32.dll`.

For details, see [Hello World Example](#4.1).

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:1-3]()

## File Creation and Writing
These examples cover the acquisition of file handles using `CreateFile` and the subsequent writing of data using `WriteFile`. Analysis focuses on `GENERIC_WRITE` access rights, security cookies, and the MSVC Run-Time Check (RTC) subsystem visible in debug builds.

For details, see [File Creation and Writing](#4.2).

Sources: [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-3](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-3]()

## File Reading and Moving
This section demonstrates how to read data from an existing file handle and how to relocate files on the filesystem using `MoveFile`. It includes analysis of path management functions like `_wsplitpath_s` and the thunk layer for DLL imports.

For details, see [File Reading and Moving](#4.3).

Sources: [0x0010-movefile-x64 Debug/0x0010-movefile.exe:1-3]()

## Directory Operations
The directory examples demonstrate structural filesystem changes using `CreateDirectoryW` and `RemoveDirectoryW`. The analysis covers error handling patterns using `GetLastError` and directory enumeration logic.

For details, see [Directory Operations](#4.4).

Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:1-3]()

## File Copy Example
The `CopyFile` example (0x0007-copyfile) illustrates the duplication of file resources. It highlights the use of the `bFailIfExists` flag and compares the performance and semantic differences between copying and moving files.

For details, see [File Copy Example](#4.5).

## API Interaction Workflow

The following diagram bridges the natural language concepts of "File Management" to the specific code entities found within the binaries.

Title: Natural Language to Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["Create a File"]
        N2["Write Data"]
        N3["Relocate File"]
        N4["Display Message"]
    end

    subgraph "Code Entity Space (Windows API)"
        C1["CreateFileW / CreateFileA"]
        C2["WriteFile"]
        C3["MoveFileW / MoveFileA"]
        C4["MessageBoxA"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
```

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:3-3](), [0x0011-createfile-x64 Debug/0x0011-createfile.exe:8-10](), [0x0010-movefile-x64 Debug/0x0010-movefile.exe:3-5]()

### Handle-Based Resource Management
Most Windows API operations follow a standard lifecycle of handle acquisition, operation, and release.

Title: API Resource Lifecycle
```mermaid
sequenceDiagram
    participant App as "main.c / main.asm"
    participant K32 as "KERNEL32.dll"
    
    App->>K32: "CreateFileW(lpFileName, ...)"
    K32-->>App: "HANDLE hFile"
    Note right of App: Handle used for subsequent calls
    App->>K32: "WriteFile(hFile, lpBuffer, ...)"
    App->>K32: "CloseHandle(hFile)"
    Note right of App: Resource released
```

Sources: [0x0011-createfile-x64 Debug/0x0011-createfile.exe:10-12](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-10]()

---


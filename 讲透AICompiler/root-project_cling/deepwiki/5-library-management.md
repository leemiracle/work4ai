<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 5 Library Management · fetched 2026-11-17 -->

# Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/DynamicLibraryManager.h](include/cling/Interpreter/DynamicLibraryManager.h)
- [include/cling/Utils/Platform.h](include/cling/Utils/Platform.h)
- [lib/Interpreter/DynamicLibraryManager.cpp](lib/Interpreter/DynamicLibraryManager.cpp)
- [lib/Interpreter/DynamicLibraryManagerSymbol.cpp](lib/Interpreter/DynamicLibraryManagerSymbol.cpp)
- [lib/Utils/PlatformPosix.cpp](lib/Utils/PlatformPosix.cpp)
- [lib/Utils/PlatformWin.cpp](lib/Utils/PlatformWin.cpp)

</details>



## Purpose and Scope

The Library Management system handles loading, unloading, and searching shared libraries (`.so`, `.dll`, `.dylib`) to resolve symbols at runtime. This system enables Cling to dynamically load C++ libraries on-demand when the interpreter encounters undefined symbols or when the user explicitly requests library loading via meta-commands.

This document covers the `DynamicLibraryManager` class and its supporting infrastructure. For information about how undefined symbols trigger library loading through callbacks, see [Callback and Extension System](#5.1). For details on how symbols are resolved during runtime evaluation, see [Dynamic Lookup System](#3.2).

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:10-215](), [lib/Interpreter/DynamicLibraryManager.cpp:1-505]()

## System Architecture

The library management system consists of three layers: the public `DynamicLibraryManager` API, the internal `Dyld` symbol scanner, and the platform abstraction layer.

```mermaid
graph TB
    User["User Code / Meta Commands"]
    DLM["DynamicLibraryManager<br/>Public API"]
    Dyld["Dyld<br/>Symbol Scanner"]
    Platform["Platform Abstraction<br/>DLOpen/DLClose/DLSym"]
    BloomFilter["BloomFilter<br/>Symbol Optimization"]
    LibraryPath["LibraryPath<br/>Library Metadata"]
    
    User -->|".L libX.so"| DLM
    User -->|"searchLibrariesForSymbol"| DLM
    
    DLM -->|"loadLibrary"| Platform
    DLM -->|"lookupLibrary"| DLM
    DLM -->|"searchLibrariesForSymbol"| Dyld
    
    Dyld -->|"ScanForLibraries"| LibraryPath
    Dyld -->|"ContainsSymbol"| BloomFilter
    
    LibraryPath -->|"MayExistSymbol"| BloomFilter
    
    Platform -->|"DLOpen/DLClose"| OS["Operating System<br/>dlopen/LoadLibrary"]
    
    DLM -.manages.-> SearchPaths["m_SearchPaths<br/>User + System Paths"]
    DLM -.tracks.-> LoadedLibs["m_LoadedLibraries<br/>m_DyLibs"]
    
    Dyld -.scans.-> Libraries["m_Libraries<br/>m_SysLibraries"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:10-66](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:501-593]()

## DynamicLibraryManager Class

The `DynamicLibraryManager` class is the primary interface for library operations. It maintains search paths, tracks loaded libraries, and delegates symbol searching to the internal `Dyld` subsystem.

### Key Responsibilities

| Responsibility | Methods | Data Members |
|---------------|---------|--------------|
| **Search Path Management** | `addSearchPath()`, `getSearchPaths()` | `m_SearchPaths` |
| **Library Loading** | `loadLibrary()`, `unloadLibrary()` | `m_DyLibs`, `m_LoadedLibraries` |
| **Library Lookup** | `lookupLibrary()`, `lookupLibInPaths()` | - |
| **Symbol Resolution** | `searchLibrariesForSymbol()` | `m_Dyld` |
| **Callback Integration** | `setCallbacks()`, `getCallbacks()` | `m_Callbacks` |

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:26-213]()

### Core Data Structures

```mermaid
classDiagram
    class DynamicLibraryManager {
        -DyLibs m_DyLibs
        -StringSet m_LoadedLibraries
        -SearchPathInfos m_SearchPaths
        -InterpreterCallbacks* m_Callbacks
        -Dyld* m_Dyld
        +loadLibrary(libStem, permanent, resolved) LoadLibResult
        +lookupLibrary(libStem, RPath, RunPath, libLoader) string
        +searchLibrariesForSymbol(mangledName, searchSystem) string
        +addSearchPath(dir, isUser, prepend)
        +isLibraryLoaded(fullPath) bool
    }
    
    class SearchPathInfo {
        +string Path
        +bool IsUser
    }
    
    class LoadLibResult {
        <<enumeration>>
        kLoadLibSuccess
        kLoadLibAlreadyLoaded
        kLoadLibNotFound
        kLoadLibLoadError
    }
    
    DynamicLibraryManager *-- SearchPathInfo
    DynamicLibraryManager --> LoadLibResult
```

**Sources:** [include/cling/Interpreter/DynamicLibraryManager.h:38-66](), [lib/Interpreter/DynamicLibraryManager.cpp:30-66]()

## Search Path System

The search path system maintains an ordered list of directories where libraries are searched. Paths are categorized as either user paths (from `LD_LIBRARY_PATH`) or system paths (platform-specific default locations).

### Path Initialization

The constructor initializes search paths in the following order:

```mermaid
graph LR
    EnvVars["Environment Variables<br/>LD_LIBRARY_PATH<br/>DYLD_LIBRARY_PATH<br/>PATH (Windows)"]
    CWD["Current Working<br/>Directory '.'"]
    SystemPaths["System Library Paths<br/>Platform-Specific"]
    
    EnvVars -->|1. User paths| SearchPaths["m_SearchPaths"]
    CWD -->|2. CWD| SearchPaths
    SystemPaths -->|3. System paths| SearchPaths
    
    SearchPaths --> Priority["Search Priority:<br/>1. User paths<br/>2. CWD<br/>3. System paths"]
```

The initialization process:

1. **Environment variables** are split and added as user paths ([lib/Interpreter/DynamicLibraryManager.cpp:31-56]())
2. **Current working directory** (`.`) is always added ([lib/Interpreter/DynamicLibraryManager.cpp:59]())
3. **System paths** are obtained via `platform::GetSystemLibraryPaths()` ([lib/Interpreter/DynamicLibraryManager.cpp:61-65]())

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:30-66](), [include/cling/Interpreter/DynamicLibraryManager.h:39-51]()

### Platform-Specific System Paths

| Platform | System Paths |
|----------|-------------|
| **POSIX** | `/usr/local/lib/`, `/usr/X11R6/lib/`, `/usr/lib/`, `/lib/`, `/lib/x86_64-linux-gnu/`, `/usr/local/lib64/`, `/usr/lib64/`, `/lib64/` |
| **Linux (dynamic)** | Parsed from `LD_DEBUG=libs LD_PRELOAD=DOESNOTEXIST ls` output or `CLING_LDSYSPATH` environment variable |
| **Windows** | `C:\Windows\System32`, `C:\Windows` |
| **macOS** | Same as POSIX plus Apple-specific framework paths |

**Sources:** [lib/Utils/PlatformPosix.cpp:171-223](), [lib/Utils/PlatformWin.cpp:648-669]()

## Library Lookup and Loading

Library lookup resolves a library name (stem) to a full canonical path. The process handles various naming conventions, extensions, and search strategies.

### Library Lookup Flow

```mermaid
flowchart TD
    Start["lookupLibrary(libStem, RPath, RunPath, libLoader)"]
    
    IsAbsolute{"Is libStem<br/>absolute path?"}
    Start --> IsAbsolute
    
    IsAbsolute -->|Yes| CheckShared["isSharedLibrary(libStem)"]
    CheckShared -->|Yes| Normalize1["normalizePath(libStem)"]
    CheckShared -->|No| ReturnEmpty1["return empty"]
    Normalize1 --> Return["Return path"]
    
    IsAbsolute -->|No| SubstAll["substAll(libStem, libLoader)<br/>Handle @executable_path, @loader_path,<br/>$origin, @rpath"]
    
    SubstAll --> IsShared2{"isSharedLibrary(result)?"}
    IsShared2 -->|Yes| Normalize2["normalizePath(result)"]
    Normalize2 --> Return
    
    IsShared2 -->|No| Variate{"variateLibStem<br/>== true?"}
    
    Variate -->|Yes| MaybeAddExt["lookupLibMaybeAddExt<br/>Try: libStem, libStem.so,<br/>libStem.dll, libStem.dylib"]
    Variate -->|No| InPaths["lookupLibInPaths(libStem)"]
    
    MaybeAddExt --> Found1{"Found?"}
    Found1 -->|Yes| NormalizeFinal["platform::NormalizePath"]
    Found1 -->|No| TryLib["Try with 'lib' prefix:<br/>lib + libStem"]
    
    TryLib --> Found2{"Found?"}
    Found2 -->|Yes| NormalizeFinal
    Found2 -->|No| ReturnEmpty2["return empty"]
    
    InPaths --> Found3{"Found?"}
    Found3 -->|Yes| NormalizeFinal
    Found3 -->|No| ReturnEmpty2
    
    NormalizeFinal --> Return
    ReturnEmpty2 --> Return
    ReturnEmpty1 --> Return
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:287-349]()

### RPATH and RUNPATH Resolution

The library lookup system follows the standard dynamic linker priority order for `RPATH` and `RUNPATH`:

```mermaid
graph LR
    Start["Library Lookup Priority"]
    
    Start --> RPATH["1. RPATH<br/>(from loading library)"]
    RPATH --> SearchPaths["2. LD_LIBRARY_PATH /<br/>m_SearchPaths"]
    SearchPaths --> RUNPATH["3. RUNPATH<br/>(from loading library)"]
    
    RPATH -.contains.-> RPaths["@rpath entries<br/>@loader_path<br/>@executable_path<br/>$origin"]
    RUNPATH -.contains.-> RunPaths["Similar to RPATH<br/>but lower priority"]
```

The `lookupLibInPaths()` method implements this priority order ([lib/Interpreter/DynamicLibraryManager.cpp:128-210]()):

1. Search all `RPATH` entries with variable substitution
2. Search all `m_SearchPaths` (user and system)
3. Search all `RUNPATH` entries with variable substitution

**Variable Substitution:**
- **macOS**: `@executable_path`, `@loader_path`, `@rpath`
- **Linux**: `$origin` (and potentially `$lib`, `$platform`)

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:80-125](), [lib/Interpreter/DynamicLibraryManager.cpp:128-210]()

### Library Loading Process

```mermaid
sequenceDiagram
    participant User
    participant DLM as DynamicLibraryManager
    participant Platform
    participant Callbacks as InterpreterCallbacks
    
    User->>DLM: loadLibrary(libStem, permanent, resolved)
    
    alt resolved == false
        DLM->>DLM: lookupLibrary(libStem)
        DLM-->>DLM: canonicalLoadedLib
    end
    
    DLM->>DLM: Check m_LoadedLibraries
    alt Already loaded
        DLM-->>User: kLoadLibAlreadyLoaded
    else Not loaded
        DLM->>Platform: DLOpen(canonicalLoadedLib, &errMsg)
        
        alt DLOpen failed
            Platform-->>DLM: nullptr + errMsg
            DLM->>Callbacks: LibraryLoadingFailed(errMsg, libStem, permanent, resolved)
            Callbacks-->>DLM: bool (handled?)
            alt Callback handled
                DLM-->>User: kLoadLibSuccess
            else Callback didn't handle
                DLM-->>User: kLoadLibLoadError
            end
        else DLOpen succeeded
            Platform-->>DLM: dyLibHandle
            DLM->>Callbacks: LibraryLoaded(dyLibHandle, canonicalLoadedLib)
            DLM->>DLM: Insert into m_DyLibs and m_LoadedLibraries
            DLM-->>User: kLoadLibSuccess
        end
    end
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:351-397]()

## Symbol Resolution System

Symbol resolution finds which unloaded library contains a given symbol. This is critical for dynamic lookup where Cling needs to automatically load libraries containing undefined symbols.

### Dyld Class Architecture

The `Dyld` class maintains separate collections of user libraries and system libraries, each with metadata including Bloom filters for fast symbol lookup.

```mermaid
classDiagram
    class Dyld {
        -BasePaths m_BasePaths
        -LibraryPaths m_Libraries
        -LibraryPaths m_SysLibraries
        -LibraryPaths m_QueriedLibraries
        -bool m_FirstRun
        -bool m_FirstRunSysLib
        -bool m_UseBloomFilter
        -bool m_UseHashTable
        +searchLibrariesForSymbol(mangledName, searchSystem) string
        -ScanForLibraries(searchSystemLibraries)
        -BuildBloomFilter(Lib, BinObjFile, IgnoreSymbolFlags)
        -ContainsSymbol(Lib, mangledName, IgnoreSymbolFlags) bool
    }
    
    class LibraryPath {
        +const BasePath& m_Path
        +string m_LibName
        +BloomFilter m_Filter
        +StringSet m_Symbols
        +GetFullName() string
        +MayExistSymbol(hash) bool
        +ExistSymbol(symbol) bool
        +AddBloom(symbol)
        +AddSymbol(symbol)
    }
    
    class BloomFilter {
        -vector~uint64_t~ m_BloomTable
        -uint32_t m_SymbolsCount
        -uint32_t m_BloomSize
        -uint32_t m_BloomShift
        +TestHash(hash) bool
        +AddHash(hash)
        +ResizeTable(newSymbolsCount)
    }
    
    class LibraryPaths {
        -vector~LibraryPath*~ m_Libs
        -unordered_set~LibraryPath~ m_LibsH
        +HasRegisteredLib(Lib) bool
        +GetRegisteredLib(Lib) LibraryPath*
        +RegisterLib(Lib) LibraryPath*
        +UnregisterLib(Lib)
    }
    
    Dyld *-- LibraryPaths
    LibraryPaths *-- LibraryPath
    LibraryPath *-- BloomFilter
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:160-272](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:99-150](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:502-593]()

### Symbol Search Algorithm

```mermaid
flowchart TD
    Start["searchLibrariesForSymbol(mangledName, searchSystem)"]
    
    Start --> Lazy{"Lazy initialization<br/>m_FirstRun?"}
    Lazy -->|Yes| ScanUser["ScanForLibraries(false)<br/>Scan user libraries"]
    Lazy -->|No| CheckSys
    
    ScanUser --> CheckSys{"searchSystem &&<br/>m_FirstRunSysLib?"}
    CheckSys -->|Yes| ScanSys["ScanForLibraries(true)<br/>Scan system libraries"]
    CheckSys -->|No| CalcHash
    
    ScanSys --> CalcHash["hash = GNUHash(mangledName)"]
    CalcHash --> SearchQueried["Search m_QueriedLibraries<br/>(previously found but unloaded)"]
    
    SearchQueried --> FoundQueried{"Found and<br/>not loaded?"}
    FoundQueried -->|Yes| ReturnLib["Return library path"]
    FoundQueried -->|No| SearchUser
    
    SearchUser["Iterate m_Libraries"]
    SearchUser --> BloomTest1{"Bloom filter<br/>MayExistSymbol(hash)?"}
    BloomTest1 -->|No| NextUser["Next library"]
    BloomTest1 -->|Yes| Contains1["ContainsSymbol(Lib, mangledName)"]
    
    Contains1 --> Found1{"Symbol found?"}
    Found1 -->|Yes| AddQueried["Add to m_QueriedLibraries"]
    Found1 -->|No| NextUser
    
    AddQueried --> ReturnLib
    NextUser --> MoreUser{"More user<br/>libraries?"}
    MoreUser -->|Yes| SearchUser
    MoreUser -->|No| SearchSysCheck
    
    SearchSysCheck{"searchSystem?"}
    SearchSysCheck -->|No| ReturnEmpty["return empty"]
    SearchSysCheck -->|Yes| SearchSys2["Iterate m_SysLibraries"]
    
    SearchSys2 --> BloomTest2{"Bloom filter<br/>MayExistSymbol(hash)?"}
    BloomTest2 -->|No| NextSys["Next library"]
    BloomTest2 -->|Yes| Contains2["ContainsSymbol(Lib, mangledName)"]
    
    Contains2 --> Found2{"Symbol found?"}
    Found2 -->|Yes| AddQueried2["Add to m_QueriedLibraries"]
    Found2 -->|No| NextSys
    
    AddQueried2 --> ReturnLib
    NextSys --> MoreSys{"More system<br/>libraries?"}
    MoreSys -->|Yes| SearchSys2
    MoreSys -->|No| ReturnEmpty
    
    ReturnLib --> End["End"]
    ReturnEmpty --> End
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:1244-1424]()

### Library Scanning Process

The `ScanForLibraries()` method recursively scans directories and processes library dependencies:

```mermaid
flowchart TD
    Start["ScanForLibraries(searchSystemLibraries)"]
    
    Start --> IteratePaths["Iterate getSearchPaths()"]
    IteratePaths --> FilterPath{"IsUser ==<br/>!searchSystemLibraries?"}
    
    FilterPath -->|Yes| RealPath["RealPath = cached_realpath(Path)"]
    FilterPath -->|No| NextPath["Next path"]
    
    RealPath --> IsDir{"Is directory?"}
    IsDir -->|No| NextPath
    IsDir -->|Yes| AlreadyScanned{"Already scanned<br/>this BasePath?"}
    
    AlreadyScanned -->|Yes| NextPath
    AlreadyScanned -->|No| IterateFiles["Iterate directory files"]
    
    IterateFiles --> HandleLib["HandleLib(FileName, level)"]
    
    HandleLib --> Registered{"Already<br/>registered?"}
    Registered -->|Yes| NextFile
    Registered -->|No| Ignore{"ShouldPermanentlyIgnore?"}
    
    Ignore -->|Yes| NextFile
    Ignore -->|No| RegisterLib["Register in m_Libraries<br/>or m_SysLibraries"]
    
    RegisterLib --> ParseObject["Parse ObjectFile<br/>(ELF/MachO/COFF)"]
    
    ParseObject --> ExtractDeps["Extract:<br/>- RPATH<br/>- RUNPATH<br/>- DT_NEEDED dependencies"]
    
    ExtractDeps --> Heuristic{"Optimization<br/>Heuristics"}
    
    Heuristic -->|"Skip if RPATH+RUNPATH empty"| NextFile
    Heuristic -->|"Skip if subset of SearchPaths"| NextFile
    Heuristic -->|"Process"| RecurseDeps
    
    RecurseDeps["Recursively HandleLib<br/>for each dependency"]
    RecurseDeps --> NextFile["Next file"]
    
    NextFile --> MoreFiles{"More files?"}
    MoreFiles -->|Yes| IterateFiles
    MoreFiles -->|No| NextPath
    
    NextPath --> MorePaths{"More paths?"}
    MorePaths -->|Yes| IteratePaths
    MorePaths -->|No| End["End"]
```

**Key optimizations** ([lib/Interpreter/DynamicLibraryManagerSymbol.cpp:820-836]()):
- **Heuristic 1**: Skip dependency processing if both `RPATH` and `RUNPATH` are empty
- **Heuristic 2**: Skip if all `RPATH`/`RUNPATH` entries are already in `m_SearchPaths`

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:651-875]()

### Bloom Filter Optimization

Bloom filters provide O(1) probabilistic symbol lookup, dramatically reducing expensive file I/O operations.

#### Bloom Filter Implementation

The Bloom filter uses GNU hash function and two hash bits per symbol:

```
hash1 = GNUHash(symbol)
hash2 = hash1 >> bloomShift

bit_index1 = hash1 % 64
bit_index2 = hash2 % 64

table_index = (hash1 >> log2(64)) % bloomSize

mask = (1 << bit_index1) | (1 << bit_index2)
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:88-148]()

#### Symbol Lookup with Bloom Filter

```mermaid
sequenceDiagram
    participant Caller
    participant LibPath as LibraryPath
    participant Bloom as BloomFilter
    participant File as Object File
    
    Caller->>LibPath: MayExistSymbol(hash)
    LibPath->>Bloom: TestHash(hash)
    
    alt Symbol definitely absent
        Bloom-->>LibPath: false (100% certain)
        LibPath-->>Caller: false (skip this library)
    else Symbol might exist
        Bloom-->>LibPath: true (uncertain)
        LibPath-->>Caller: true (need to check)
        
        Caller->>LibPath: ExistSymbol(symbol)
        LibPath->>LibPath: Check m_Symbols StringSet
        
        alt In cache
            LibPath-->>Caller: true/false
        else Not in cache
            LibPath->>File: Parse symbol table
            File-->>LibPath: Symbol found/not found
            LibPath->>LibPath: Add to m_Symbols cache
            LibPath-->>Caller: true/false
        end
    end
```

**Performance characteristics:**
- **False positive rate**: ~2% (configurable via `m_P` parameter)
- **Memory overhead**: ~1.44 * symbolCount * log2(1/p) bits = ~8.6 bits per symbol for p=0.02
- **Lookup time**: O(1) for both bloom filter test and hash table lookup

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:99-218](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:877-923]()

### ELF-Specific Optimization

For ELF files, Cling reads the `.gnu.hash` section directly from the object file, avoiding the need to build a custom bloom filter:

```mermaid
flowchart LR
    ELF["ELF Object File"]
    GnuHash[".gnu.hash Section"]
    BloomData["Bloom Filter Data<br/>(maskwords, shift2)"]
    Test["MayExistInElfObjectFile"]
    
    ELF --> GnuHash
    GnuHash --> BloomData
    BloomData --> Test
    
    Test --> Result{"Hash matches<br/>bloom filter?"}
    Result -->|Yes| MayExist["true (may exist)"]
    Result -->|No| NotExist["false (definitely not)"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:442-486](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:461-486]()

## Platform Abstraction Layer

Platform-specific operations are abstracted through functions in `cling::utils::platform` namespace, ensuring portability across POSIX and Windows systems.

### Platform API

| Function | Purpose | POSIX Implementation | Windows Implementation |
|----------|---------|---------------------|----------------------|
| `DLOpen` | Load library | `dlopen(path, RTLD_LAZY\|RTLD_GLOBAL)` | `LoadLibraryA(path)` |
| `DLSym` | Find symbol | `dlsym(handle, name)` | `GetProcAddress` + `EnumProcessModulesEx` |
| `DLClose` | Unload library | `dlclose(handle)` | `FreeLibrary(handle)` |
| `NormalizePath` | Get canonical path | `realpath(path, buf)` | `_fullpath(buf, path, size)` |
| `GetSystemLibraryPaths` | Get system lib dirs | Parse `LD_DEBUG` output or hardcoded | `SHGetFolderPathA` (System32, Windows) |
| `IsMemoryValid` | Check pointer validity | `msync(base, pagesize, MS_ASYNC)` | `VirtualQuery` (disabled) |

**Sources:** [include/cling/Utils/Platform.h:25-83](), [lib/Utils/PlatformPosix.cpp:96-223](), [lib/Utils/PlatformWin.cpp:480-669]()

### Platform-Specific Library Formats

```mermaid
graph TB
    subgraph "POSIX Systems"
        ELF["ELF Format<br/>(.so files)"]
        MachO["Mach-O Format<br/>(.dylib files on macOS)"]
    end
    
    subgraph "Windows"
        PE["PE/COFF Format<br/>(.dll files)"]
    end
    
    Identify["isSharedLibrary()<br/>llvm::identify_magic()"]
    
    ELF --> Identify
    MachO --> Identify
    PE --> Identify
    
    Identify -->|"file_magic::elf_shared_object"| Valid1["Valid on Linux"]
    Identify -->|"file_magic::macho_dynamically_linked_shared_lib"| Valid2["Valid on macOS"]
    Identify -->|"file_magic::pecoff_executable"| PECheck["IsDLL() check"]
    
    PECheck -->|"IMAGE_FILE_DLL set"| Valid3["Valid on Windows"]
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:447-502](), [lib/Utils/PlatformWin.cpp:480-523]()

### Path Normalization and Caching

The symbol resolution system uses heavily optimized caching for filesystem operations:

```mermaid
graph TB
    CachedRealpath["cached_realpath()"]
    CachedLstat["cached_lstat()"]
    CachedReadlink["cached_readlink()"]
    
    Cache1["Static StringMap<br/>path -> realpath"]
    Cache2["Static StringMap<br/>path -> mode_t"]
    Cache3["Static StringMap<br/>path -> symlink target"]
    
    CachedRealpath -.uses.-> Cache1
    CachedLstat -.uses.-> Cache2
    CachedReadlink -.uses.-> Cache3
    
    ScanForLibraries["ScanForLibraries()"] --> CachedRealpath
    HandleLib["HandleLib()"] --> CachedLstat
    SymlinkResolve["Symlink Resolution"] --> CachedReadlink
```

These cached versions avoid repeated system calls during recursive library scanning, providing significant performance improvements.

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:276-409]()

## Integration with Callbacks

The `DynamicLibraryManager` notifies `InterpreterCallbacks` about library loading events, enabling extensions to react to library operations.

```mermaid
sequenceDiagram
    participant DLM as DynamicLibraryManager
    participant Platform
    participant CB as InterpreterCallbacks
    participant User as Extension/Autoload
    
    DLM->>Platform: DLOpen(path, &errMsg)
    
    alt Load Failed
        Platform-->>DLM: nullptr + errMsg
        DLM->>CB: LibraryLoadingFailed(errMsg, libStem, permanent, resolved)
        CB->>User: Custom handling
        User-->>CB: Return true (handled)
        CB-->>DLM: true
        Note over DLM: Reports success even though load failed
    else Load Succeeded
        Platform-->>DLM: handle
        DLM->>CB: LibraryLoaded(handle, canonicalPath)
        CB->>User: Notification
    end
    
    Note over DLM: Later...
    DLM->>Platform: DLClose(handle)
    DLM->>CB: LibraryUnloaded(handle, canonicalPath)
    CB->>User: Notification
```

**Callback Methods:**
- `LibraryLoaded(DyLibHandle, llvm::StringRef)` - Called after successful load
- `LibraryUnloaded(DyLibHandle, llvm::StringRef)` - Called after unload
- `LibraryLoadingFailed(const std::string&, llvm::StringRef, bool, bool)` - Called on load error

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:378-388](), [lib/Interpreter/DynamicLibraryManager.cpp:422-423]()

## Example Usage Patterns

### Loading a Library by Name

```cpp
// User calls via meta-command: .L libmylib.so
// Or programmatically:
DynamicLibraryManager::LoadLibResult result = 
    dynLibMgr.loadLibrary("mylib", /*permanent=*/true, /*resolved=*/false);

// Process:
// 1. lookupLibrary("mylib") 
//    -> searches for "mylib", "mylib.so", "libmylib", "libmylib.so"
// 2. normalizePath() to get canonical path
// 3. Check if already loaded
// 4. platform::DLOpen() to load
// 5. Track in m_DyLibs and m_LoadedLibraries
```

### Finding a Symbol's Library

```cpp
// Called from dynamic lookup when symbol not found
std::string libPath = dynLibMgr.searchLibrariesForSymbol(
    "_Z3fooi",  // mangled name
    true        // search system libraries too
);

// Process:
// 1. Lazily scan user libraries (first call)
// 2. Optionally scan system libraries (first call)
// 3. Compute GNUHash("_Z3fooi")
// 4. Iterate libraries:
//    a. Test bloom filter
//    b. If may exist, parse symbol table
//    c. Check actual symbol presence
// 5. Return library path or empty string
```

**Sources:** [lib/Interpreter/DynamicLibraryManager.cpp:351-397](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:1244-1424]()

## Performance Considerations

### Memory Efficiency

| Data Structure | Purpose | Memory Overhead |
|----------------|---------|-----------------|
| `BasePaths` deduplication | Avoid storing repeated path prefixes | ~1 pointer per library instead of full path |
| Bloom filter | Fast negative lookups | ~8.6 bits per symbol (for p=0.02) |
| Symbol cache (`m_Symbols`) | Avoid re-parsing symbol tables | String interning via `StringSet` |

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `searchLibrariesForSymbol` | O(n) worst case | Amortized O(1) per library due to bloom filter |
| `loadLibrary` | O(p) | p = number of search paths |
| `isLibraryLoaded` | O(1) | Hash table lookup in `m_LoadedLibraries` |
| Bloom filter test | O(1) | Two hash computations, two bit tests |
| Symbol table lookup | O(n) first time, O(1) cached | n = symbols in library |

**Heuristics to avoid scanning all dependencies:**
1. Skip libraries with empty RPATH and RUNPATH
2. Skip libraries whose paths are already in search paths

**Sources:** [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:820-836](), [lib/Interpreter/DynamicLibraryManagerSymbol.cpp:124-132]()

---


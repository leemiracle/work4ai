<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · page 3 Command-Line Tool · fetched 2026-11-16 -->

# Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyld_cache_extract/Arguments.cpp](dyld_cache_extract/Arguments.cpp)
- [dyld_cache_extract/main.cpp](dyld_cache_extract/main.cpp)

</details>



The `dyld_cache_extract` command-line tool provides a native terminal interface for inspecting and extracting libraries from macOS dynamic linker shared cache (`dyld_shared_cache`) files. Acting as a thin wrapper around the `libDCE.a` core engine, the command-line utility delegates all binary parsing and extraction logic to `DCE::CacheFile` [dyld_cache_extract/main.cpp:31] while managing argument parsing and command dispatching locally.

For detailed information on specific subsystems, refer to the child pages:
- [Argument Parsing](#3.1) — Details on the `Arguments` class PIMPL implementation and CLI flag grammar.
- [Main Execution Flow](#3.2) — Details on validation, info printing via `operator<<`, extraction branching, and process exit codes.

---

## Architecture Overview

The command-line binary is built from two primary source units: `main.cpp` [dyld_cache_extract/main.cpp:25-28], which controls the entry point and execution branching, and `Arguments.cpp` [dyld_cache_extract/Arguments.cpp:25-28], which encapsulates command-line flag parsing.

```mermaid
graph TD
    subgraph "CLI Entity Space"
        A["main()"] --> B["Arguments"]
        A --> C["DCE::CacheFile"]
        B --> D["_showUsage"]
        B --> E["_printInfo"]
        B --> F["_extract"]
        C --> G["ExtractImage()"]
        C --> H["ExtractAll()"]
    end
    
    subgraph "Natural Language Space"
        CLI["CLI Entry Point"] --> ArgParse["Argument Parser"]
        CLI --> Engine["Shared Cache Engine"]
        ArgParse --> Flags["Flag Validation"]
        Engine --> Extract["Extraction Logic"]
    end

    A -.-> CLI
    B -.-> ArgParse
    C -.-> Engine

    Sources: [dyld_cache_extract/main.cpp:35-90](), [dyld_cache_extract/Arguments.cpp:37-182]()
```

Sources: [dyld_cache_extract/main.cpp:35-90](), [dyld_cache_extract/Arguments.cpp:37-182]()

---

## Core Components and Child Links

The command-line executable initializes by constructing an `Arguments` instance from `argc` and `argv` [dyld_cache_extract/main.cpp:37], then validates and processes the requested command [dyld_cache_extract/main.cpp:40-87].

### Argument Parsing

Argument validation is managed by the `Arguments` class, which hides its internal state using the PIMPL pattern (`XS::PIMPL::Object<Arguments>::IMPL`) [dyld_cache_extract/Arguments.cpp:37-55]. It recognizes operations such as `--help`, `--info`, `--extract`, and `--extract-all` [dyld_cache_extract/Arguments.cpp:122-175].

For full implementation details, see [Argument Parsing](#3.1).

Sources: [dyld_cache_extract/Arguments.cpp:37-196]()

### Execution Flow and Dispatch

Once arguments are parsed, `main()` checks file existence [dyld_cache_extract/main.cpp:49] and validity [dyld_cache_extract/main.cpp:56] using `DCE::CacheFile`. Depending on the flags set, it either prints metadata using the stream insertion operator `operator<<` [dyld_cache_extract/main.cpp:65] or invokes shared cache extraction routines [dyld_cache_extract/main.cpp:69-86].

```mermaid
graph TD
    Start["main(argc, argv)"] --> InitArgs["Arguments args(argc, argv)"]
    InitArgs --> CheckUsage{"args.ShowUsage()"}
    CheckUsage -- Yes --> PrintU["PrintUsage()"] --> Exit0["return 0"]
    CheckUsage -- No --> InitFile["DCE::CacheFile file(args.GetCacheFile())"]
    InitFile --> CheckExists{"file.Exists()"}
    CheckExists -- False --> Err1["Stderr: cannot open file"] --> ExitErr["return -1"]
    CheckExists -- True --> CheckValid{"file.IsValid()"}
    CheckValid -- False --> Err2["Stderr: invalid cache file"] --> ExitErr
    CheckValid -- True --> CheckAction{"args.PrintInfo()"}
    CheckAction -- True --> PrintInfo["std::cout << file"] --> Exit0
    CheckAction -- False --> CheckExtract{"args.Extract()"}
    CheckExtract -- True --> CheckLib{"args.GetLibraryName().length() > 0"}
    CheckLib -- True --> ExtImg["file.ExtractImage(...)"] --> ExitResult["Return Status"]
    CheckLib -- False --> ExtAll["file.ExtractAll(...)"] --> ExitResult

    Sources: [dyld_cache_extract/main.cpp:35-90]()
```

For full implementation details, see [Main Execution Flow](#3.2).

Sources: [dyld_cache_extract/main.cpp:35-90]()

---


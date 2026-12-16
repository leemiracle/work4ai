<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 9 Crash Log Symbolication · fetched 2026-11-16 -->

# Crash Log Symbolication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/symbolicate.go](cmd/ipsw/cmd/symbolicate.go)
- [cmd/ipsw/cmd/symbolicate_token_test.go](cmd/ipsw/cmd/symbolicate_token_test.go)
- [internal/syms/server/server.go](internal/syms/server/server.go)
- [internal/syms/server/server_test.go](internal/syms/server/server_test.go)
- [pkg/crashlog/ida.go](pkg/crashlog/ida.go)
- [pkg/crashlog/ips.go](pkg/crashlog/ips.go)
- [pkg/crashlog/ips_test.go](pkg/crashlog/ips_test.go)
- [pkg/crashlog/jetsam.go](pkg/crashlog/jetsam.go)
- [pkg/crashlog/microstackshot_test.go](pkg/crashlog/microstackshot_test.go)
- [pkg/crashlog/panic.go](pkg/crashlog/panic.go)
- [www/docs/cli/ipsw/symbolicate.md](www/docs/cli/ipsw/symbolicate.md)
- [www/docs/guides/symbolicate.md](www/docs/guides/symbolicate.md)
- [www/static/img/guides/aea-dl-jsondb.png](www/static/img/guides/aea-dl-jsondb.png)
- [www/static/img/guides/aea-dl-jsondb.webp](www/static/img/guides/aea-dl-jsondb.webp)
- [www/static/img/guides/aea-dl-pem.png](www/static/img/guides/aea-dl-pem.png)
- [www/static/img/guides/aea-dl-pem.webp](www/static/img/guides/aea-dl-pem.webp)
- [www/static/img/guides/aea-info.png](www/static/img/guides/aea-info.png)
- [www/static/img/guides/aea-info.webp](www/static/img/guides/aea-info.webp)
- [www/static/img/guides/syms-panic.png](www/static/img/guides/syms-panic.png)
- [www/static/img/guides/syms-panic.webp](www/static/img/guides/syms-panic.webp)

</details>



## Purpose and Scope

The crash log symbolication system transforms raw Apple crash reports (`.ips` files) into human-readable backtraces containing function names, offsets, and contextual hardware and OS metadata. This subsystem parses modern JSON-based crash reports, handles kernel panics (BugType 210), Jetsam low-memory reports (BugType 298), and userspace crash logs (BugType 309) `[pkg/crashlog/ips_test.go:14-19]()`, resolving unslid and slid addresses via embedded `kernelcache` and `dyld_shared_cache` (DSC) analysis engines.

As a parent overview page, this document summarizes the high-level subsystems involved in crash report analysis. For in-depth technical details, refer to the child pages:
- [IPS Format Parsing and Structure](#9.1) — Explain modern JSON crash log format (BugType 210/288/309), metadata, jetsam/microstackshot reports, and payload structure
- [Panic String Analysis](#9.2) — Detail parsing of kernel panic strings, extracting KASLR slides, and kernel metadata
- [Symbolication Pipeline](#9.3) — Explain the multi-stage symbolication process for kernelcache, KEXTs, DSC, and user frames, including remote symbol servers
- [Address Calculation and Slide Handling](#9.4) — Detail address calculations, KASLR/DSC slide application, and unsliding for static analysis
- [Peek Disassembly Feature](#9.5) — Explain instruction peeking around crash frames, symbol resolution for branches, and formatting
- [IDA Pro Integration](#9.6) — Detail IDAPython script generation for marking crash frames, color coding, and symbol application

Sources: `[pkg/crashlog/ips.go:1-60]()`, `[pkg/crashlog/ips_test.go:14-35]`, `[cmd/ipsw/cmd/symbolicate.go:100-130]()`

---

## System Architecture

The crash log symbolication workflow is driven by the `symbolicate` CLI command `[cmd/ipsw/cmd/symbolicate.go:100-103]()`, which coordinates report parsing through `pkg/crashlog` `[pkg/crashlog/ips.go:124-130]()`, signature-based symbol resolution via `pkg/signature` `[pkg/signature/signature.go:49]()`, and remote lookup capabilities via `internal/syms/server` `[internal/syms/server/server.go:183-208]()`.

### Architecture Overview: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "CLI_Entry_Layer"
        SymCmd["cmd/ipsw/cmd/symbolicate.go:symbolicateCmd"]
    end

    subgraph "Configuration_and_State"
        ConfigStruct["pkg/crashlog/ips.go:Config"]
        IpsContainer["pkg/crashlog/ips.go:Ips"]
    end

    subgraph "Parsing_Subsystems"
        OpenIPSFunc["pkg/crashlog/ips.go:OpenIPS()"]
        ParseHdr["pkg/crashlog/ips.go:ParseHeader()"]
        GetTypes["pkg/crashlog/ips.go:GetLogTypes()"]
    end

    subgraph "Symbol_Resolution"
        SymMapStruct["pkg/signature/signature.go:SymbolMap"]
        SymServer["internal/syms/server:Server"]
    end

    SymCmd -- "Binds flags to" --> ConfigStruct
    SymCmd -- "Invokes" --> OpenIPSFunc
    OpenIPSFunc -- "Returns" --> IpsContainer
    IpsContainer -- "Contains" --> IpsMeta["pkg/crashlog/ips.go:IpsMetadata"]
    IpsContainer -- "Contains" --> IpsPayload["pkg/crashlog/ips.go:IPSPayload"]
    IpsContainer -- "References" --> SymMapStruct
    SymCmd -- "Queries submission config" --> GetTypes
    SymCmd -- "Fetches remote symbols" --> SymServer
```

Sources: `[pkg/crashlog/ips.go:89-130]()`, `[cmd/ipsw/cmd/symbolicate.go:56-95]()`, `[pkg/signature/signature.go:49]()`

---

## IPS Format Parsing and Structure

Modern Apple telemetry and crash logs are formatted as Incident Payload Specification (`.ips`) documents. These files typically start with an `IpsMetadata` header line containing bug types, OS versions, and build strings, followed by a JSON payload describing threads, register states, and backtraces `[pkg/crashlog/ips.go:203-219]()`. The `ipsw` package manages bug type classifications by embedding `submissionConfig.plist` data via `logTypeData` `[pkg/crashlog/ips.go:46-52]()`.

For full details on payload structures, auxiliary report types (such as Jetsam low-memory events and microstackshots), and parsing routines, see [IPS Format Parsing and Structure](#9.1).

Sources: `[pkg/crashlog/ips.go:46-103]()`, `[pkg/crashlog/ips.go:203-219]()`, `[pkg/crashlog/ips_test.go:46-60]()`

---

## Panic String Analysis

When analyzing kernel panics (BugType 210), `ipsw` extracts embedded kernel panic strings, register states, CPU core diagnostics, and memory zone information into structured Go types `[pkg/crashlog/panic.go:14-300]()`. This allows analysts to inspect panicked tasks, threads, and KEXT backtraces without manually parsing raw console dumps.

### Panic Parsing Entity Mapping

```mermaid
graph LR
    subgraph "Raw_Panic_Data"
        RawHeader["\"panic(cpu 0 caller...)\""]
        RawTask["\"Panicked task 0x...: pid X\""]
        RawThread["\"Panicked thread: 0x... backtrace: 0x...\""]
        RawZone["\"Zone Info Map Range\""]
        RawKexts["\"Kernel Extensions In Backtrace\""]
    end

    subgraph "Parser_Code_Entities"
        P210["pkg/crashlog/panic.go:Panic210"]
        PTask["pkg/crashlog/panic.go:PanickedTask"]
        PThread["pkg/crashlog/panic.go:PanickedThread"]
        ZInfo["pkg/crashlog/panic.go:ZoneInfo"]
        BTKext["pkg/crashlog/panic.go:BackTraceKext"]
    end

    RawHeader --> P210
    RawTask --> PTask
    RawThread --> PThread
    RawZone --> ZInfo
    RawKexts --> BTKext
    PTask --> P210
    PThread --> P210
    ZInfo --> P210
    BTKext --> PThread
```

For detailed specifications on panic string parsing and KASLR slide extraction, see [Panic String Analysis](#9.2).

Sources: `[pkg/crashlog/panic.go:80-93]()`, `[pkg/crashlog/panic.go:158-192]()`, `[pkg/crashlog/panic.go:255-300]()`

---

## Symbolication Pipeline

The multi-stage symbolication pipeline resolves raw instruction pointers to named symbols across kernelcaches, KEXTs, and dyld shared caches `[cmd/ipsw/cmd/symbolicate.go:100-135]()`. It performs signature matching via `Symbolicator` definitions `[pkg/signature/signature.go:23-47]()`, indexes discovered symbols into a `SymbolMap` `[pkg/signature/signature.go:49]()`, and uses nearest-symbol lookups (`Nearest`) to compute function offsets `[pkg/signature/signature.go:88-95]()`. Additionally, it supports remote symbol resolution against an `ipswd` symbol server backend `[internal/syms/server/server.go:183-208]()`.

For complete details on pipeline stages and server integration, see [Symbolication Pipeline](#9.3).

Sources: `[pkg/signature/signature.go:23-95]()`, `[internal/syms/server/server.go:183-208]()`, `[cmd/ipsw/cmd/symbolicate.go:100-135]()`

---

## Address Calculation and Slide Handling

Accurate crash log symbolication requires compensating for Address Space Layout Randomization (ASLR) and kernel slide values. The tool provides granular slide controls via command flags and configuration fields, such as `Config.KernelSlide` and `Config.DSCSlide` `[pkg/crashlog/ips.go:110-111]()`, alongside the `--unslide` flag for static analysis `[cmd/ipsw/cmd/symbolicate.go:62]()`.

For detailed address arithmetic and slide adjustment algorithms, see [Address Calculation and Slide Handling](#9.4).

Sources: `[pkg/crashlog/ips.go:109-111]()`, `[cmd/ipsw/cmd/symbolicate.go:61-64]()`

---

## Peek Disassembly Feature

The peek disassembly subsystem allows investigators to view surrounding assembly instructions directly around panicked or crashed instruction pointers `[www/docs/cli/ipsw/symbolicate.md:36-41]()`. Driven by the `--peek` flag and `Config.Peek` `[pkg/crashlog/ips.go:115]()`, it uses an ARM64 disassembly engine to inspect instructions centered on the target frame while respecting function boundaries.

For implementation details and formatting options, see [Peek Disassembly Feature](#9.5).

Sources: `[pkg/crashlog/ips.go:115-116]()`, `[www/docs/cli/ipsw/symbolicate.md:36-41]()`

---

## IDA Pro Integration

To bridge command-line crash reporting with interactive reverse engineering, `ipsw` can generate automated IDAPython scripts via the `--ida` flag `[pkg/crashlog/ips.go:120]()`, `[cmd/ipsw/cmd/symbolicate.go:75]()`. These generated scripts annotate panic frames, apply crash-specific color coding derived from incident hashes, and rename functions within IDA Pro `[pkg/crashlog/ida.go:16-198]()`.

For details on script generation and IDA Pro workflows, see [IDA Pro Integration](#9.6).

Sources: `[pkg/crashlog/ips.go:120]()`, `[cmd/ipsw/cmd/symbolicate.go:75]()`, `[pkg/crashlog/ida.go:16-198]()`

---

## Summary of Symbolication Commands

| Feature | CLI Flag | Code Entity |
| :--- | :--- | :--- |
| **Demangle** | `--demangle` | `Config.Demangle` `[pkg/crashlog/ips.go:112]()` |
| **Unslide** | `--unslide` | `Config.Unslid` `[pkg/crashlog/ips.go:109]()` |
| **Peek Disassembly** | `--peek` | `Config.Peek` `[pkg/crashlog/ips.go:115]()` |
| **IDA Script Generation** | `--ida` | `Config.IDAScript` `[pkg/crashlog/ips.go:120]()` |
| **Symbol Server** | `--server` | `symbolicateCmd.Flags().String("server")` `[cmd/ipsw/cmd/symbolicate.go:69]()` |
| **Process Filter** | `--proc` | `Config.Process` `[pkg/crashlog/ips.go:108]()` |

Sources: `[cmd/ipsw/cmd/symbolicate.go:58-94]()`, `[pkg/crashlog/ips.go:105-122]()`

---


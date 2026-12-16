<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [benchmarks/agent-audit/README.md](benchmarks/agent-audit/README.md)
- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for terminology, formats, tools, benchmarks, and distribution components referenced across the `dexsql-release` repository, documentation, automation scripts, and benchmark harnesses.

Sources: [README.md:7-12](), [benchmarks/agent-audit/README.md:1-5]()

---

## Core Formats and Engine Concepts

- **DexSQL**: A specialized SQL-based query engine and Model Context Protocol (MCP) server designed for inspecting Android binaries (`.apk` and `.dex` files) [README.md:7-19]().
- **DEX (Dalvik Executable)**: The compiled bytecode format used by the Android runtime. DexSQL reads DEX files directly to parse classes, methods, strings, and references without full decompilation [README.md:17]().
- **APK (Android Package)**: The packaging format for Android applications containing compiled DEX bytecode, resources, and `AndroidManifest.xml`. DexSQL operates directly on APK inputs without mutating them [README.md:9](), [skills/install-dexsql/SKILL.md:76]() Measured input datasets include Douyin [benchmarks/agent-audit/README.md:83]() and QQ [README.md:88-90]().
- **smali**: A human-readable assembly-like syntax for Dalvik bytecode. DexSQL can output smali representations of methods matching query predicates [README.md:74](), [skills/install-dexsql/SKILL.md:128]().
- **`method_strings`**: A fundamental relational view or table combining method definitions with their referenced string literals, enabling high-performance intersection queries [README.md:9](), [README.md:89-90]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      NL_APK["AndroidAPKFile"]
      NL_Smali["SmaliAssembly"]
      NL_Query["RelationalQuery"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      CE_DexSQL["dexsql binary"]
      CE_DEX["DEX parser"]
      CE_MethodStrings["method_strings table"]
      CE_Open["open_dataset tool"]
      CE_Decode["decode tool"]
    end

    NL_APK -->|Opens via| CE_Open
    CE_Open -->|Parses bytes into| CE_DEX
    NL_Query -->|Queries tables like| CE_MethodStrings
    NL_Smali -->|Emitted by| CE_Decode
```
*Figure 1: Mapping natural language APK analysis intents to internal DexSQL code entities.*

Sources: [README.md:7-17](), [skills/install-dexsql/SKILL.md:76-128]()

---

## MCP Infrastructure and Tools

- **MCP (Model Context Protocol)**: An open standard protocol used to connect AI agents to local tools and data sources. DexSQL implements an MCP server running over `stdio` [README.md:21-23](), [skills/install-dexsql/SKILL.md:11-12]().
- **mcpb (Model Context Protocol Bundle)**: A packaging format (`.mcpb`) containing server binaries across platforms, license files, and a `manifest.json` configuration used for registry distribution [.github/workflows/registry.yml:3-11]().
- **`open_dataset` / `query` / `decode`**: The core MCP tool endpoints exposed by the DexSQL server. `open_dataset` loads an APK file into memory, `query` executes relational SQL operations, and `decode` retrieves smali disassembly for specific methods [skills/install-dexsql/SKILL.md:115-118]().
- **mcp-publisher**: A CLI utility used within workflow pipelines to authenticate via DNS (`lsposed.org`) using an Ed25519 private key and publish MCP packages to the official registry [.github/workflows/registry.yml:10-11, 119-126]().

Sources: [README.md:21-28](), [.github/workflows/registry.yml:3-126](), [skills/install-dexsql/SKILL.md:115-118]()

---

## Benchmark & Performance Metrics

- **Hot vs. Cold Run**: A benchmark measurement distinction. A **cold run** includes process startup and APK parsing overhead, whereas a **hot run** measures query execution latency against a pre-loaded, resident dataset [benchmarks/agent-audit/README.md:25-32]().
- **Evidence Tokens**: Specific code identifiers, string literals, or method signatures extracted from a known baseline session used to verify whether a tool successfully answered an analysis goal [benchmarks/agent-audit/README.md:75]().
- **Thread Sweep / Process Model**: The architectural execution model. Tools either operate as a resident background process maintaining state (like DexSQL) or spawn a fresh process/thread per step (like `rasc`) [benchmarks/agent-audit/README.md:29-30]().
- **geomean (Geometric Mean)**: The geometric mean used in performance comparative charts to aggregate relative speedups and normalized query durations without outlier skew [benchmarks/agent-audit/README.md:25-26]().
- **Break-even**: The operational inflection point where the one-time cost of opening and indexing an APK is fully amortized by subsequent low-latency queries compared to tools that re-read files on every step [benchmarks/agent-audit/README.md:31]().

Sources: [benchmarks/agent-audit/README.md:25-75]()

---

## Comparative Tools

- **rasc**: The Rust implementation of ASC (`rust` branch), operating as a CLI tool that processes each query step in an independent process without session state [README.md:82](), [benchmarks/agent-audit/README.md:8-9]().
- **DexDec**: An alternative Android analysis tool and MCP server integration evaluated in audit replay suites [README.md:82](), [benchmarks/agent-audit/README.md:68]().
- **ddc**: An alternative Android analysis tool interacting over MCP interfaces [README.md:82](), [benchmarks/agent-audit/README.md:69]().
- **garlic**: An analysis tool that decompiles the entire APK and imports its call graph into DuckDB prior to executing queries via `rg` (ripgrep) [README.md:82](), [benchmarks/agent-audit/README.md:71]().
- **droidsaw**: A CLI-based analysis tool that re-reads and parses target APKs across multiple command invocations [README.md:82](), [benchmarks/agent-audit/README.md:72]().
- **JADX (and JADX API)**: A widely used Java decompiler for Android applications, benchmarked using its resident JVM API interface with large heap allocations (`-Xmx24g`) [README.md:82](), [benchmarks/agent-audit/README.md:70]().

Sources: [README.md:82](), [benchmarks/agent-audit/README.md:68-72]()

---

## Build & Distribution Tooling

- **cargo-zigbuild**: A compilation wrapper that uses Zig as a zero-dependency cc and linker for Cargo, enabling robust cross-compilation against specific glibc versions (e.g., glibc 2.17) [.github/workflows/release.yml:98-102, 158-161]().
- **lipo**: A standard macOS binary tool used in release workflows to combine architecture-specific binaries (`dexsql-darwin-arm64` and `dexsql-darwin-amd64`) into a single universal fat binary [.github/workflows/registry.yml:6, 59]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      NL_Release["ReleaseTagTrigger"]
      NL_Universal["UniversalMacOSBinary"]
      NL_Registry["MCPRegistryPublication"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      CE_Zigbuild["cargo-zigbuild step"]
      CE_Lipo["lipo -create command"]
      CE_Publisher["mcp-publisher CLI"]
      CE_RegistryWorkflow["registry.yml job"]
    end

    NL_Release -->|Initiates| CE_Zigbuild
    CE_Zigbuild -->|Compiles targets via| CE_RegistryWorkflow
    NL_Universal -->|Combined using| CE_Lipo
    CE_RegistryWorkflow -->|Executes| CE_Publisher
    CE_Publisher -->|Publishes to| NL_Registry
```
*Figure 2: Mapping distribution release actions to underlying workflow and compilation code entities.*

Sources: [.github/workflows/release.yml:98-161](), [.github/workflows/registry.yml:3-126]()
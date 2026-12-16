<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 6 Label Providers and Symbol Resolution · fetched 2026-11-16 -->

# Label Providers and Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/labelprovider/AbstractLabelProvider.py](src/smda/common/labelprovider/AbstractLabelProvider.py)
- [src/smda/common/labelprovider/DelphiKbSymbolProvider.py](src/smda/common/labelprovider/DelphiKbSymbolProvider.py)
- [src/smda/common/labelprovider/ElfApiResolver.py](src/smda/common/labelprovider/ElfApiResolver.py)
- [src/smda/common/labelprovider/WinApiResolver.py](src/smda/common/labelprovider/WinApiResolver.py)
- [tests/testDelphiKbSymbolProvider.py](tests/testDelphiKbSymbolProvider.py)

</details>



SMDA utilizes a plugin-based architecture for resolving labels, symbols, and API imports. This system abstracts the differences between binary formats (PE, ELF, Mach-O) and languages (Go, Rust, Delphi), allowing the disassembler to enrich its output with meaningful names for functions and external calls.

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](), [src/smda/common/labelprovider/WinApiResolver.py:17-154]()

## Plugin Architecture

The label provider system is built around the `AbstractLabelProvider` interface [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](). Every provider must implement a specific lifecycle and set of capabilities to participate in the disassembly process.

### AbstractLabelProvider Interface
Providers are categorized into two functional types, though a single provider can act as both:
*   **API Providers**: Responsible for resolving calls to external libraries (e.g., `kernel32.dll!CreateFileW`). Indicated by `isApiProvider()` [src/smda/common/labelprovider/AbstractLabelProvider.py:29-31]().
*   **Symbol Providers**: Responsible for resolving internal function names within the binary (e.g., `main`, `TObject.Create`). Indicated by `isSymbolProvider()` [src/smda/common/labelprovider/AbstractLabelProvider.py:34-36]().

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45]()

### Lifecycle and Resolution
The `RecursiveDisassembler` manages providers through a standard lifecycle:
1.  **Initialization**: Providers are instantiated with the global `SmdaConfig`.
2.  **Update**: When a new binary is loaded, `update(binary_info)` is called [src/smda/common/labelprovider/AbstractLabelProvider.py:14-16](). Providers use this to parse the `BinaryInfo` (via LIEF or custom parsers) and populate internal maps.
3.  **Resolution**: During disassembly, the engine queries `getApi(to_addr, absolute_addr)` [src/smda/common/labelprovider/AbstractLabelProvider.py:19-21]() for calls and `getSymbol(address)` [src/smda/common/labelprovider/AbstractLabelProvider.py:24-26]() for function entry points.

Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:14-26](), [src/smda/common/labelprovider/WinApiResolver.py:64-74]()

### Label Provider Interaction
The following diagram illustrates how the `RecursiveDisassembler` interacts with the provider ecosystem to resolve an address, bridging code entity space with natural language output.

**Label Resolution Workflow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RD["RecursiveDisassembler"]
        BI["BinaryInfo"]
        ALP["AbstractLabelProviderImplementation"]
    end

    subgraph "Natural Language Space"
        API["\"kernel32.dll!ExitProcess\""]
        SYM["\"sub_401000\" or \"main\""]
    end

    RD -->|"\"1. update(binary_info)\""| ALP
    ALP -->|"\"2. getLiefBinary()\""| BI
    RD -->|"\"3. getApi(target)\""| ALP
    RD -->|"\"4. getSymbol(target)\""| ALP
    ALP -->|"\"Returns String\""| API
    ALP -->|"\"Returns String\""| SYM
```
Sources: [src/smda/common/labelprovider/AbstractLabelProvider.py:9-45](), [src/smda/common/labelprovider/WinApiResolver.py:64-74]()

## Provider Categories

SMDA organizes its resolvers into specialized categories based on the source of the metadata.

### API Resolvers
These providers focus on the Import Address Table (IAT) for PE files or relocation tables for ELF/Mach-O files.
*   **WinApiResolver**: Uses `ApiScout` JSON databases for memory dump resolution and LIEF for standard PE IAT parsing [src/smda/common/labelprovider/WinApiResolver.py:17-143](). It handles both direct and delay-loaded imports [src/smda/common/labelprovider/WinApiResolver.py:72-73]().
*   **ElfApiResolver**: Maps relocation slot addresses to symbol names, including GLIBC versioning [src/smda/common/labelprovider/ElfApiResolver.py:10-53](). It uses `lief.ELF.Binary` to parse relocation imports [src/smda/common/labelprovider/ElfApiResolver.py:21-25]().

For details, see [API Resolvers: WinApiResolver and ElfApiResolver](#6.1).

### Symbol Providers
These providers extract internal names from debug information or export tables.
*   **ElfSymbolProvider**: Extracts symbols from `.symtab` and `.dynsym` sections.
*   **PeSymbolProvider**: Resolves names from the PE Export Directory.
*   **PdbSymbolProvider**: Parses standalone PDB files to recover symbols for MSVC binaries.
*   **MachoSymbolProvider**: Extracts symbols from Mach-O binaries.
*   **DelphiKbSymbolProvider**: Parses Delphi knowledge base files to recover function names [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122](). It uses `DelphiKbFileLoader` to check compatibility [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:27-28]() and `parseKbBuffer` [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:56-122]() to extract module and function information.

For details, see [Symbol Providers: PDB, ELF, PE, and Mach-O](#6.2).

### Language-Specific Providers
Certain languages embed their own symbol tables or metadata structures that persist even when standard symbols are stripped.
*   **GoLabelProvider**: Parses the `pclntab` (PC Line Table) to recover function names and boundaries in Go binaries.
*   **RustSymbolProvider**: Recovers symbols from Rust binaries, often involving demangling.
*   **DelphiPythiaProvider**: Uses VMT scanning to identify Delphi methods.
*   **DelphiReSymProvider**: Another Delphi-specific provider for symbol recovery.

For details, see [Language-Specific Providers: Go, Rust, and Delphi](#6.3).

Sources: [src/smda/common/labelprovider/WinApiResolver.py:17-143](), [src/smda/common/labelprovider/ElfApiResolver.py:10-53](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122]()

## Language Analysis and Scoring

The `LanguageAnalyzer` acts as a meta-provider. It doesn't just resolve labels; it identifies the programming language and toolchain used to create the binary. It uses heuristics like prologue patterns, string constants, and the presence of specific symbol formats (e.g., Rust demangling patterns) to assign scores to different languages. This information is then used to prioritize which label providers should be active.

For details, see [Language Analyzer](#6.4).

### Entity Mapping: From Binary to Metadata
This diagram shows how different code entities are mapped to specific provider logic, mapping low-level structures to semantic symbols.

**Provider Specialization Map**
```mermaid
graph LR
    subgraph "Binary Metadata (Code Entity Space)"
        IAT["\"PE IAT / ELF .reloc\""]
        PCLNTAB["\"Go pclntab\""]
        DELPHI_KB["\"Delphi Knowledge Base (KB_MAGIC)\""]
        ELF_SYMTAB["\"ELF .symtab / .dynsym\""]
    end

    subgraph "Provider Logic"
        WinApiResolverNode["WinApiResolver"]
        GoLabelProviderNode["GoLabelProvider"]
        DelphiKbSymbolProviderNode["DelphiKbSymbolProvider"]
        ElfSymbolProviderNode["ElfSymbolProvider"]
    end

    IAT --> WinApiResolverNode
    PCLNTAB --> GoLabelProviderNode
    DELPHI_KB --> DelphiKbSymbolProviderNode
    ELF_SYMTAB --> ElfSymbolProviderNode

    WinApiResolverNode -->|"\"Resolves\""| ExternalApi["\"External API (e.g., kernel32.dll!CreateFileW)\""]
    GoLabelProviderNode -->|"\"Resolves\""| GoFunction["\"Go Function (e.g., main.init)\""]
    DelphiKbSymbolProviderNode -->|"\"Resolves\""| DelphiMethod["\"Delphi Method (e.g., TObject.Create)\""]
    ElfSymbolProviderNode -->|"\"Resolves\""| ElfSymbol["\"ELF Symbol (e.g., _start)\""]
```
Sources: [src/smda/common/labelprovider/WinApiResolver.py:64-74](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:23-29](), [tests/testDelphiKbSymbolProvider.py:7]()

## Summary of Core Providers

| Provider Class | Primary Target | Provider Type | Key Source |
|:---|:---|:---|:---|
| `WinApiResolver` | Windows PE | API | IAT / ApiScout DB |
| `ElfApiResolver` | Linux ELF | API | Relocation Table |
| `ElfSymbolProvider` | Linux ELF | Symbol | `.symtab`, `.dynsym` |
| `PeSymbolProvider` | Windows PE | Symbol | Export Directory |
| `MachoSymbolProvider` | macOS/iOS Mach-O | Symbol | Symbol Table |
| `PdbSymbolProvider` | Windows PE (MSVC) | Symbol | PDB file |
| `DelphiKbSymbolProvider` | Delphi | Symbol | IDR Knowledge Base |
| `GoLabelProvider` | Go | Symbol | `pclntab` |
| `RustSymbolProvider` | Rust | Symbol | `rust_v0` / `legacy` demangling |
| `DelphiPythiaProvider` | Delphi | Symbol | VMT scanning |
| `DelphiReSymProvider` | Delphi | Symbol | Heuristics |

Sources: [src/smda/common/labelprovider/WinApiResolver.py:17-143](), [src/smda/common/labelprovider/ElfApiResolver.py:10-53](), [src/smda/common/labelprovider/DelphiKbSymbolProvider.py:14-122]()

---


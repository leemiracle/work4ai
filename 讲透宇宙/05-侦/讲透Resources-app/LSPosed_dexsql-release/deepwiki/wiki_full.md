# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



DexSQL is a high-performance SQL query engine and Model Context Protocol (MCP) server designed for direct inspection and analysis of Android application packages (`.apk`) and Dalvik Executable (`.dext`) files [README.md:7-19](). By exposing classes, methods, strings, and call graph edges as relational tables, DexSQL enables automated agents and developers to execute complex structural queries with minimal latency and memory overhead [README.md:13-17]().

This release repository (`https://github.com/LSPosed/dexsql-release`) aggregates precompiled binaries, distribution metadata, agent skills, benchmark harnesses, performance reports, and release automation scripts.

Diagram: High-level architecture of DexSQL and client interactions.
```mermaid
flowchart LR
    A["AI client"] -->|stdio MCP| D["dexsql"]
    D --> F["APK / DEX"]
    A -->|stdio MCP| P["JADX-MCP"]
    P -->|HTTP| J["JADX GUI"]
    J --> F
```
Sources: [README.md:21-28]()

---

## 1.1. Repository Layout & Licensing

The repository structure isolates compiled binaries, release configurations, agent skills in `skills/`, and evaluation harness code in `benchmarks/` [README.md:11](). Software components are governed by distinct legal frameworks: the core binary is proprietary under the **DexSQL Binary License 1.0**, while auxiliary public materials (documentation, skills, benchmarks) are licensed under the **MIT License** via `LICENSE-AUXILIARY` [LICENSE:1-25](). Third-party notices can be programmatically inspected or exported using `dexsql extract licenses` [LICENSE:92-95]().

For details on directory organization, licensing terms, and license extraction commands, see [Repository Layout & Licensing](#1.1).

Sources: [README.md:11](), [LICENSE:1-141]()

---

## 1.2. Localized Documentation (zh-CN)

To support global users and developers, core documentation is maintained in both English (`README.md`) and Simplified Chinese (`README.zh-CN.md`) [README.md:5](). These localized files maintain structural parity regarding usage instructions, MCP integration guides, architecture overviews, and benchmark performance summaries [README.md:5-111](), [README.zh-CN.md:5-114]().

For details on translation parity, terminology conventions, and localization upkeep, see [Localized Documentation (zh-CN)](#1.2).

Sources: [README.md:1-5](), [README.zh-CN.md:1-5]()

---

# Page: Repository Layout & Licensing

# Repository Layout & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE-AUXILIARY](LICENSE-AUXILIARY)
- [benchmarks/LICENSE](benchmarks/LICENSE)
- [skills/install-dexsql/LICENSE](skills/install-dexsql/LICENSE)

</details>



## Purpose and Scope

This page maps the directory layout of the `dexsql-release` repository and details the dual-licensing structure governing its components. It defines the boundary between the proprietary `dexsql` binary covered by the DexSQL Binary License and the auxiliary materials (benchmarks, agent skills, and documentation) governed by the MIT License under `LICENSE-AUXILIARY`. Additionally, it documents the extraction mechanism for embedded third-party notices via CLI commands.

Sources: [LICENSE:1-141](), [LICENSE-AUXILIARY:1-44]()

---

## 1. Repository Directory Structure & License Boundaries

The `dexsql-release` repository is organized into distinct functional directories that separate CI/CD automation, benchmarking harnesses, agent capabilities, and licensing definitions. The repository layout directly reflects the dual-licensing model: executable assets are proprietary binaries, while auxiliary text, scripts, and documentation are open under the MIT license.

```mermaid
graph TD
    Repo["dexsql-release Repository"] --> GitHub[".github/workflows"]
    Repo --> Benchmarks["benchmarks/"]
    Repo --> Skills["skills/install-dexsql/"]
    Repo --> RootFiles["Root Documentation & Licenses"]

    GitHub --> WorkflowRelease["release.yml"]
    GitHub --> WorkflowRegistry["registry.yml"]

    Benchmarks --> BenchHarness["benchmarks/harness/"]
    Benchmarks --> BenchData["benchmarks/data/"]
    Benchmarks --> BenchLicense["benchmarks/LICENSE"]

    Skills --> SkillMetadata["skills/install-dexsql/agents/openai.yaml"]
    Skills --> SkillLicense["skills/install-dexsql/LICENSE"]

    RootFiles --> BinLicense["LICENSE (DexSQL Binary License v1.0)"]
    RootFiles --> AuxLicense["LICENSE-AUXILIARY (MIT)"]
    RootFiles --> ReadmeFiles["README.md & README.zh-CN.md"]

    style Repo fill:none,stroke:#333,stroke-width:2px
    style BinLicense fill:none,stroke:#333,stroke-width:1px
    style AuxLicense fill:none,stroke:#333,stroke-width:1px
```

### Key Directory Breakdown:
*   `.github/` — Contains GitHub Actions workflows (`release.yml` and `registry.yml`) responsible for cross-platform compilation via `cargo-zigbuild`, universal macOS binary packing (`lipo`), signature verification, and MCP registry publishing.
*   `benchmarks/` — Houses core query benchmarks, agent-audit replay suites, charting scripts (`render_charts.py`, `render_chart.py`), and dataset fixtures. Governed by the MIT License (`benchmarks/LICENSE`).
*   `skills/` — Contains agent capabilities such as `install-dexsql`, providing automated tool installation, SHA-256 verification, and client configuration alongside `agents/openai.yaml` metadata. Governed by the MIT License (`skills/install-dexsql/LICENSE`).
*   Root level files — Define the dual licensing model, containing the primary `LICENSE` file for the binary executable and `LICENSE-AUXILIARY` extending MIT terms to documentation, skills, and benchmarks.

Sources: [LICENSE:1-26](), [LICENSE-AUXILIARY:1-21](), [benchmarks/LICENSE:1-21](), [skills/install-dexsql/LICENSE:1-21]()

---

## 2. Licensing Terms: Binary vs Auxiliary

The repository enforces a strict separation between compiled execution artifacts and public auxiliary materials:

| Asset Category | Governing License | Scope & Constraints | Reference |
| :--- | :--- | :--- | :--- |
| **DexSQL Executable Binary** | DexSQL Binary License v1.0 | Proprietary, closed-source binary. Grants worldwide, non-exclusive, royalty-free rights to use, reproduce, distribute, and embed the binary in other products. Excludes source code disclosure obligations. Prohibits trademark usage of "DexSQL" or "LSPosed". | [LICENSE:1-141]() |
| **Public Auxiliary Materials** | MIT License | Covers `skills/`, `benchmarks/`, repository README files, embedded CLI/MCP documentation, and web documentation. Grants full open-source modification and redistribution rights under MIT terms. | [LICENSE-AUXILIARY:1-44]() |

### Key Clauses in the DexSQL Binary License (`LICENSE`)
*   **Scope**: Applies specifically to the compiled, object-code executable distributed under Version 1.0 [LICENSE:8-11](). Documentation text and code examples are explicitly excluded and covered instead by `LICENSE-AUXILIARY` [LICENSE:19-25]().
*   **Permissions**: Users may use, reproduce, distribute binary copies, embed the software into open-source or proprietary products, and provide commercial services without paying royalties [LICENSE:34-45]().
*   **Third-Party Materials**: Embedded third-party components retain their original licenses. The binary bundles these notices in compressed form, accessible via extraction commands [LICENSE:83-96]().
*   **No Trademark License**: The license grants no rights to use trademarks, service marks, or product names, including "DexSQL" and "LSPosed" [LICENSE:97-114]().

Sources: [LICENSE:1-114](), [LICENSE-AUXILIARY:1-21]()

---

## 3. License Extraction Mechanics

Section 5 of the DexSQL Binary License specifies that third-party copyright and license notices are embedded directly into the executable in a compressed format [LICENSE:92-93](). The CLI exposes built-in extraction subcommands that operate entirely offline without requiring network connections [LICENSE:95]().

```mermaid
graph TD
    UserCLI["User CLI Invocation"] -->| "dexsql extract licenses" | CLIParser["CLI Argument Parser"]
    UserCLI -->| "dexsql extract licenses --output FILE" | CLIParser

    CLIParser --> CompressedStorage["Embedded Compressed Third-Party Notices"]
    CompressedStorage --> Decompressor["Decompression Engine"]
    
    Decompressor -->|Stdout Display| ConsoleTerminal["Terminal Standard Output"]
    Decompressor -->|File Export| FileSystem["Exported Text File (THIRD_PARTY_NOTICES)"]

    style UserCLI fill:none,stroke:#333,stroke-width:2px
    style CompressedStorage fill:none,stroke:#333,stroke-width:1px
    style Decompressor fill:none,stroke:#333,stroke-width:1px
```

### CLI Commands:
*   `dexsql extract licenses`: Decompresses and streams all embedded third-party copyright and licensing notices directly to standard output [LICENSE:93-94]().
*   `dexsql extract licenses --output THIRD_PARTY_NOTICES`: Exports the decompressed notice bundle into a readable text file specified by the `--output` argument [LICENSE:94-95]().

Sources: [LICENSE:83-96]()

---

# Page: Localized Documentation (zh-CN)

# Localized Documentation (zh-CN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope
This document details the structural parity, translation conventions, and content divergences between the English root documentation (`README.md`) and the Simplified Chinese localized counterpart (`README.zh-CN.md`). It provides a technical mapping of localized natural language descriptions to underlying codebase entities, CLI commands, and configuration schemas.

Sources: [README.md:1-134](), [README.zh-CN.md:1-132]()

---

## 1. Structural Parity and Section Mapping
Both documentation files maintain a strict structural alignment to ensure uniform user experience across locales. The core architecture, performance benchmark metrics, and integration pipelines correspond directly between files.

| Section (`README.md`) | Section (`README.zh-CN.md`) | Core Subject & Code Entities |
| :--- | :--- | :--- |
| `# DexSQL` [README.md:1-12]() | `# DexSQL` [README.zh-CN.md:1-10]() | Project tagline, core capabilities, and artifact links. |
| `## Why DexSQL?` [README.md:13-29]() | `## Why DexSQL?` [README.zh-CN.md:11-27]() | SQL query model, DEX direct reading, and architecture diagram (`AI client` -> `stdio MCP` -> `DexSQL`). |
| `## Use with an AI agent` [README.md:30-77]() | `## 接入 AI` [README.zh-CN.md:28-75]() | MCP Registry (`org.lsposed/dexsql`), Skills CLI (`install-dexsql`), and manual JSON/Codex setup [README.md:55-66](), [README.zh-CN.md:53-64](). |
| `## Performance` [README.md:78-111]() | `## 性能` [README.zh-CN.md:76-114]() | Douyin 40.7.0 audit replay benchmark [README.md:80-87](), QQ 9.3.55 fixed queries benchmark [README.md:88-111](). |
| N/A (Root appendices) | `## CLI` [README.zh-CN.md:115-125]() | Direct command-line examples (`dexsql query`, `dexsql extract licenses`). |
| N/A (Root appendices) | `## 许可证` [README.zh-CN.md:126-132]() | DexSQL Binary License 1.0, MIT auxiliary license, and license extraction. |

Sources: [README.md:1-111](), [README.zh-CN.md:1-132]()

---

## 2. Translation Conventions and Terminology Mapping
Localization from English to Simplified Chinese preserves precise technical nomenclature while adapting phrasing for clarity among Chinese-speaking AI agent operators and reverse engineers.

```mermaid
flowchart TD
    NaturalLanguage["NaturalLanguageSpace_zh_CN"] -->|MapsTo| TechnicalEntity["CodeEntitySpace"]
    NaturalLanguage -->|Term: "用 SQL 查 APK"| CodeQuery["dexsql_query_cli"]
    NaturalLanguage -->|Term: "安装 Skill"| SkillConfig["skills_install_dexsql"]
    NaturalLanguage -->|Term: "进程树内存峰值"| MemoryMetrics["benchmarks_charts_memory"]
    NaturalLanguage -->|Term: "第三方许可证"| LicenseExtraction["dexsql_extract_licenses"]

    subCodeEntity["Code Entity Bindings"]
    CodeQuery --> subCodeEntity
    SkillConfig --> subCodeEntity
```
Sources: [README.zh-CN.md:5-125]()

### Key Terminology Equivalents
* **AI agent** -> `AI agent` / `agent` (maintained as industry standard) [README.zh-CN.md:13]()
* **Smali output** -> `Smali` (bytecode representation) [README.zh-CN.md:72]()
* **Compound predicates** -> `组合条件` (complex SQL WHERE clause conditions) [README.zh-CN.md:103]()
* **Process-tree memory peak** -> `进程树内存峰值` (RSS polling over tool execution tree) [README.zh-CN.md:109]()

Sources: [README.zh-CN.md:1-132]()

---

## 3. Content Divergence: CLI and Licensing Appendices
While `README.md` relies on external documentation links for command-line interface usage and licensing details, `README.zh-CN.md` embeds explicit examples for CLI operations and license extraction directly in the document body.

```mermaid
flowchart TD
    DocSection["README_zh_CN_md_Appendices"] -->|CommandInvocation| CLIQuery["dexsql_query"]
    DocSection -->|CommandInvocation| CLIExtract["dexsql_extract_licenses"]
    CLIQuery -->|Args| QueryArgs["--input_app_apk_--sql_--interactive"]
    CLIExtract -->|Args| ExtractArgs["--output_THIRD_PARTY_NOTICES"]
    QueryArgs --> BinaryExecution["dexsql_binary"]
    ExtractArgs --> BinaryExecution

    subExecution["Execution Runtime"]
    BinaryExecution --> subExecution
```
Sources: [README.zh-CN.md:115-132]()

### Embedded CLI Block Analysis
The Simplified Chinese edition explicitly exposes command patterns for execution:
* Multi-file input scanning via repeated `--input` flags [README.zh-CN.md:118-124]()
* Interactive SQL shell via `--interactive` [README.zh-CN.md:119]()
* Third-party notice generation via `dexsql extract licenses --output` [README.zh-CN.md:120]()

Sources: [README.zh-CN.md:115-125]()

---

# Page: Using DexSQL

# Using DexSQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the interfaces exposed by the `dexsql` binary, including its command-line query execution engine and its Model Context Protocol (MCP) server integration. DexSQL allows direct querying of Android APK and DEX binaries using standard SQL semantics without requiring a full JVM environment or heavy GUI decompilers.

For detailed technical references, refer to the child pages:
- [CLI and SQL Query Model](#2.1)
- [MCP Server Integration](#2.2)
- [install-dexsql Skill](#2.3)

Sources: [README.md:7-12](), [README.md:30-47]()

---

## CLI and SQL Query Model

The `dexsql` binary features a command-line interface via `dexsql query` that allows direct evaluation of SQL queries against Android binaries. Inputs are parsed using parameters such `--input`, `--sql`, and `--interactive`. The underlying database schema exposes relational views over Android DEX structures, including `classes`, `methods`, `strings`, `method_strings`, and `calls`.

```mermaid
graph TD
    UserCLI["dexsql query --input --sql"] --> QueryEngine["Query Engine"]
    QueryEngine --> ClassesTable["classes"]
    QueryEngine --> MethodsTable["methods"]
    QueryEngine --> StringsTable["strings"]
    QueryEngine --> CallsTable["calls"]
    QueryEngine --> SmaliOutput["Smali Output Generation"]

    subgraph "Code Entity Space"
        ClassesTable
        MethodsTable
        StringsTable
        CallsTable
    end

    subgraph "Natural Language Space"
        UserCLI
        QueryEngine
        SmaliOutput
    end
```

For comprehensive documentation on table schemas, query syntax, interactive modes, and Smali code generation, see [CLI and SQL Query Model](#2.1).

Sources: [README.md:13-18]()

---

## MCP Server Integration

DexSQL acts as an MCP server when invoked via `dexsql mcp`, communicating over standard input/output (`stdio`). It can be configured in AI clients using an `mcpServers` JSON block or Codex TOML configuration files. The server exposes tools such as `open_dataset`, `query`, and `decode`. It is distributed via universal bundles (`.mcpb`) and registered under the official MCP registry identifier `org.lsposed/dexsql`.

```mermaid
graph LR
    AIClient["AI Client"] -->|stdio MCP| ServerBinary["dexsql mcp"]
    ServerBinary --> ToolOpen["open_dataset"]
    ServerBinary --> ToolQuery["query"]
    ServerBinary --> ToolDecode["decode"]

    subgraph "Code Entity Space"
        ServerBinary
        ToolOpen
        ToolQuery
        ToolDecode
    end

    subgraph "Natural Language Space"
        AIClient
    end
```

For configuration schemas, transport details, and tool specifications, see [MCP Server Integration](#2.2).

Sources: [README.md:30-68]()

---

## install-dexsql Skill

The `install-dexsql` skill automates binary acquisition, cryptographic verification (SHA-256), client configuration, and connectivity validation for AI agents. Defined via metadata in `skills/install-dexsql/SKILL.md`, it detects the host architecture, fetches prebuilt executables from releases, verifies digests, registers absolute paths in client configurations, and tests the MCP handshake (`tools/list`).

```mermaid
graph TD
    Agent["AI Agent Skill"] --> Detect["Detect OS and Architecture"]
    Detect --> Download["Download Release Binary"]
    Download --> Verify["Verify SHA-256 Checksum"]
    Verify --> Configure["Configure Client JSON/TOML"]
    Configure --> Validate["Validate tools/list Handshake"]

    subgraph "Code Entity Space"
        Detect
        Download
        Verify
        Configure
        Validate
    end
```

For step-by-step installation mechanics, error handling, and client configuration paths, see [install-dexsql Skill](#2.3).

Sources: [skills/install-dexsql/SKILL.md:1-128]()

---

# Page: CLI and SQL Query Model

# CLI and SQL Query Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/harness/queries/complex.sql](benchmarks/harness/queries/complex.sql)
- [benchmarks/harness/queries/four_fact.sql](benchmarks/harness/queries/four_fact.sql)
- [benchmarks/harness/queries/string_call.sql](benchmarks/harness/queries/string_call.sql)

</details>



This page documents the technical design, command-line interface options, relational schema, and execution model for the `dexsql query` subcommand. It explains how APK and DEX binaries are exposed as querying interfaces via SQL, covering underlying tables, views, Smali generation, and concrete query patterns.

---

## 1. CLI Interface and Execution Flags

The DexSQL binary exposes a command-line interface where the `query` subcommand handles direct evaluation of SQL statements against target Android binaries. 

The primary command arguments include:
- `--input` (`-i`): Specifies the target file path pointing to an APK or raw DEX file [README.md:74]().
- `--sql` (`-s`): Supplies the SQL query string to execute directly against the loaded binary dataset.
- `--interactive`: Opens an interactive REPL session allowing iterative query execution against the loaded dataset.

```mermaid
flowchart TD
    CLI["User CLI invocation: dexsql query"] -->|"--input /path/to/app.apk"| Loader["APK/DEX Parsing Engine"]
    CLI -->|"--sql 'SELECT ...'"| Engine["SQLite Query Execution Engine"]
    Loader --> DB["In-Memory Relational Database"]
    DB --> Engine
    Engine --> Output["Structured Results / Smali Output"]
```
*Sources: [README.md:74-76]()*

Sources: [README.md:74-76]()

---

## 2. Relational Schema: Tables and Views

DexSQL projects Android binary structures into an in-memory relational model. Query execution leverages multiple core tables and relational views representing classes, methods, string references, invocation graphs, and field accesses.

```mermaid
flowchart LR
    M["methods"] -->|"(file_id, method_idx)"| MS["method_strings"]
    M -->|"(file_id, method_idx)"| MC["method_calls"]
    M -->|"(file_id, method_idx)"| MFA["method_field_accesses"]
    M -->|"(file_id, method_idx)"| MUN["method_using_numbers"]
```
*Sources: [benchmarks/harness/queries/complex.sql:1-92](), [benchmarks/harness/queries/four_fact.sql:1-25](), [benchmarks/harness/queries/string_call.sql:1-15]()*

### Core Schema Entities
- **`methods`**: Contains method metadata, including `file_id`, `class_idx`, `method_idx`, method signatures (`descriptor`), class associations (`class_descriptor`), access flags, return descriptors, parameter counts, and parameter types [benchmarks/harness/queries/complex.sql:10-17](), [benchmarks/harness/queries/four_fact.sql:1-2]().
- **`method_strings`**: Maps methods to string literals referenced within their bytecode body via `file_id`, `class_idx`, `method_idx`, and `value` [benchmarks/harness/queries/complex.sql:2-8](), [benchmarks/harness/queries/four_fact.sql:4-7]().
- **`method_calls`**: Records inter-method invocation edges, linking callers to callees using `file_id`, `class_idx`, `method_idx`, `callee_class`, `callee_name`, and `callee` signatures [benchmarks/harness/queries/complex.sql:30-37](), [benchmarks/harness/queries/string_call.sql:9-14]().
- **`method_field_accesses`**: Tracks field reads and writes within method bodies, exposing `file_id`, `class_idx`, `method_idx`, `field_class`, `field_name`, `field_type`, and fully-qualified `field` specifiers [benchmarks/harness/queries/complex.sql:39-48](), [benchmarks/harness/queries/four_fact.sql:13-19]().
- **`method_using_numbers`**: Indexes numeric constants used in instructions through `file_id`, `method_idx`, and integer/long `long_value` attributes [benchmarks/harness/queries/four_fact.sql:20-24]().

Sources: [benchmarks/harness/queries/complex.sql:1-92](), [benchmarks/harness/queries/four_fact.sql:1-25](), [benchmarks/harness/queries/string_call.sql:1-15]()

---

## 3. Smali Code Generation and Output

When queries request disassembled instructions or method bodies (e.g., matching user prompts requesting Smali code), DexSQL reconstructs the instructions from raw bytecode structures associated with the resolved `method_idx` and `file_id`. 

```mermaid
flowchart TD
    Query["SQL Query Execution"] --> Resolve["Resolve method_idx & file_id"]
    Resolve --> Fetch["Fetch DEX Bytecode Instructions"]
    Fetch --> Disassemble["Translate Bytecode to Smali Representation"]
    Disassemble --> Format["Output Structured Text / Smali Block"]
```
*Sources: [README.md:74-76]()*

Sources: [README.md:74-76]()

---

## 4. Example Queries and Analytical Patterns

Complex static analysis operations are expressed by combining multiple relational tables via common composite keys (`file_id`, `class_idx`, `method_idx`).

### Multi-Fact Intersections
The following query pattern extracts methods intersecting string usage, exact API call targets, specific field reads, and numeric constants [benchmarks/harness/queries/four_fact.sql:1-25]():

```sql
SELECT DISTINCT m.descriptor, m.class_descriptor
FROM methods AS m
WHERE EXISTS (
        SELECT 1 FROM method_strings AS s
        WHERE s.file_id = m.file_id AND s.method_idx = m.method_idx
          s.value = 'gifFilePath gifPath:'
      )
  AND EXISTS (
        SELECT 1 FROM method_calls AS c
        WHERE c.file_id = m.file_id AND c.method_idx = m.method_idx
          AND c.callee = 'Landroid/graphics/Bitmap;->getWidth()I'
      )
  AND EXISTS (
        SELECT 1 FROM method_field_accesses AS f
        WHERE f.file_id = m.file_id AND f.method_idx = m.method_idx
          AND f.field_class = 'Landroid/graphics/Point;'
          AND f.field_name = 'x'
          AND f.field_type = 'I'
      )
  AND EXISTS (
        SELECT 1 FROM method_using_numbers AS n
        WHERE n.file_id = m.file_id AND n.method_idx = m.method_idx
          AND n.long_value = 99
      )
ORDER BY m.descriptor;
```
*Sources: [benchmarks/harness/queries/four_fact.sql:1-25]*

Sources: [benchmarks/harness/queries/four_fact.sql:1-25]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)

</details>



DexSQL provides a built-in Model Context Protocol (MCP) server interface that enables AI agents to query Android APK and DEX binaries directly [README.md:19-27, skills/install-dexsql/SKILL.md:11-12](). The server operates over standard input and output (`stdio`) using JSON-RPC, requiring no external GUI, JVM runtime, or network daemon [README.md:19, skills/install-dexsql/SKILL.md:11-12, skills/install-dexsql/SKILL.md:111-112]().

Sources: [README.md:19-27](), [skills/install-dexsql/SKILL.md:11-12](), [skills/install-dexsql/SKILL.md:111-112]()

## Transport Architecture and Protocol Flow

The MCP server is invoked via the `dexsql mcp` command-line subcommand [README.md:52-62, skills/install-dexsql/SKILL.md:11-12](). Communication between the AI client and the DexSQL process relies entirely on standard I/O streams [skills/install-dexsql/SKILL.md:11-12]().

Diagram Title: MCP Transport and Execution Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["NaturalLanguageAndAIClientSpace"]
        A["AIClient"] -->|Prompt| B["AIModel"]
    end
    subgraph CodeEntitySpace ["ProcessAndProtocolSpace"]
        C["dexsql_mcp_executable"] -->|stdio_transport| D["ServerStdioTransport"]
        D --> E["MCPToolsList"]
        E --> F["open_dataset"]
        E --> G["query"]
        E --> H["decode"]
    end
    B -->|JSON_RPC| C
```

Sources: [README.md:19-27](), [skills/install-dexsql/SKILL.md:11-12](), [skills/install-dexsql/SKILL.md:115-118]()

## Client Configuration Schemas

AI clients connect to the DexSQL MCP server by declaring command configurations in JSON or TOML formats [README.md:55-68, skills/install-dexsql/SKILL.md:79-107]().

For Codex CLI environments, servers are registered directly [README.md:51-53, skills/install-dexsql/SKILL.md:81-84]():
```sh
codex mcp add dexsql -- /absolute/path/to/dexsql mcp
```
[README.md:51-53, skills/install-dexsql/SKILL.md:81-84]()

For Codex TOML configuration files [skills/install-dexsql/SKILL.md:89-93]():
```toml
[mcp_servers.dexsql]
command = "/absolute/path/to/dexsql"
args = ["mcp"]
```
[skills/install-dexsql/SKILL.md:89-93]()

For JSON-based MCP clients (such as Claude Desktop), configuration uses the `mcpServers` block [README.md:57-65, skills/install-dexsql/SKILL.md:99-106]():
```json
{
  "mcpServers": {
    "dexsql": {
      "command": "/absolute/path/to/dexsql",
      "args": ["mcp"]
    }
  }
}
```
[README.md:57-65, skills/install-dexsql/SKILL.md:99-106]()

Sources: [README.md:51-68](), [skills/install-dexsql/SKILL.md:79-107]()

## MCP Tools Interface

Upon successful initialization and handshake, the server exposes three core capabilities via the `tools/list` protocol method [skills/install-dexsql/SKILL.md:115-118]():
- `open_dataset`: Parses and indexes APK or DEX inputs for querying [README.md:15-17, skills/install-dexsql/SKILL.md:115-118]().
- `query`: Executes structured SQL queries over classes, methods, strings, method strings, and call graphs [README.md:7-9, skills/install-dexsql/SKILL.md:115-118]().
- `decode`: Decompiles DEX bytecode into human-readable Smali representations [README.md:74-75, skills/install-dexsql/SKILL.md:115-118]().

Diagram Title: MCP Tool Execution Sequence
```mermaid
sequenceDiagram
    participant AI as AIClient
    participant MCP as DexsqlMcpServer
    participant DB as SQLiteEngine
    
    AI->>MCP: initialize & tools/list
    MCP-->>AI: returns [open_dataset, query, decode]
    AI->>MCP: call open_dataset(path: "app.apk")
    MCP->>DB: parse and index DEX files
    DB-->>MCP: dataset ready
    MCP-->>AI: success response
    AI->>MCP: call query(sql: "SELECT ...")
    MCP->>DB: execute SQL query
    DB-->>MCP: structured result rows
    MCP-->>AI: query results
    AI->>MCP: call decode(method_id: ...)
    MCP->>DB: fetch bytecode and decompile
    DB-->>MCP: Smali text
    MCP-->>AI: Smali output
```

Sources: [README.md:7-17](), [README.md:74-75](), [skills/install-dexsql/SKILL.md:115-118]()

## MCP Bundle (`dexsql.mcpb`) and Registry Publishing

DexSQL binaries are packaged into an MCP Bundle (`dexsql.mcpb`) and published to the official MCP Registry under the canonical registry identifier `org.lsposed/dexsql` [README.md:32, .github/workflows/registry.yml:1-127]().

- **Universal Binary Construction**: macOS binaries for ARM64 and AMD64 architectures are combined into a universal binary using `lipo -create` [.github/workflows/registry.yml:6-8, .github/workflows/registry.yml:59](). Linux AMD64 and Windows AMD64 executables are included alongside macOS binaries [.github/workflows/registry.yml:6-8, .github/workflows/registry.yml:60-61]().
- **Manifest Validation**: A `manifest.json` file is generated specifying metadata, server type (`binary`), entry points, and platform overrides [.github/workflows/registry.yml:64-89](). It is validated locally using `@anthropic-ai/mcpb` before zipping [.github/workflows/registry.yml:90-91]().
- **Registry Publication**: A `server.json` schema file is produced containing package hash (`fileSha256`) and download URLs [.github/workflows/registry.yml:97-116](). Publishing is executed via `mcp-publisher` authenticated against DNS Ed25519 signature keys stored in the `lsposed.org` domain TXT record [.github/workflows/registry.yml:10-11, .github/workflows/registry.yml:119-126]().

Diagram Title: MCP Bundle Creation and Registry Pipeline
```mermaid
flowchart LR
    subgraph BuildArtifacts ["BuildArtifacts"]
        A["dexsql-darwin-arm64"]
        B["dexsql-darwin-amd64"]
        C["dexsql-linux-amd64"]
        D["dexsql-windows-amd64.exe"]
    end
    subgraph MCPBundleProcess ["RegistryPipelineWorkflow"]
        E["lipo -create"] --> F["server/dexsql-darwin"]
        A --> E
        B --> E
        C --> G["server/dexsql-linux"]
        D --> H["server/dexsql-windows.exe"]
        F & G & H --> I["manifest.json validation"]
        I --> J["dexsql.mcpb zip"]
        J --> K["server.json generation"]
        K --> L["mcp-publisher DNS Auth"]
        L --> M["org.lsposed/dexsql Registry"]
    end
```

Sources: [README.md:32](), [.github/workflows/registry.yml:1-126]()

---

# Page: install-dexsql Skill

# install-dexsql Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)
- [skills/install-dexsql/agents/openai.yaml](skills/install-dexsql/agents/openai.yaml)

</details>



## Purpose and Scope

The `install-dexsql` skill is an automated agent skill designed to resolve, download, verify, and configure prebuilt binary releases of DexSQL and connect them to local Model Context Protocol (MCP) clients [skills/install-dexsql/SKILL.md:1-14](). Because DexSQL is distributed as a closed-source engine [skills/install-dexsql/SKILL.md:10](), this skill handles binary deployment rather than source compilation, executing over stdio without requiring a Java Virtual Machine (JVM), GUI, or Python runtime [skills/install-dexsql/SKILL.md:11-13]().

Sources: [skills/install-dexsql/SKILL.md:1-14](), [skills/install-dexsql/agents/openai.yaml:1-4]()

---

## Agent Metadata (`agents/openai.yaml`)

The skill metadata defines the display name, description, and default invocation prompt for AI agents integrating with the skill framework [skills/install-dexsql/agents/openai.yaml:1-4]().

```yaml
interface:
  display_name: "Install DexSQL MCP"
  short_description: "Install DexSQL and connect a local MCP client"
  default_prompt: "Use $install-dexsql to install DexSQL and configure it for my current local MCP client."
```

Sources: [skills/install-dexsql/agents/openai.yaml:1-4]()

---

## Executable Selection and Version Resolution

The skill inspects the host operating system, target architecture, and requested version parameters against the GitHub Releases API (`https://api.github.com/repos/LSPosed/dexsql-release/releases/latest` or tag-specific endpoints) [skills/install-dexsql/SKILL.md:15-39](). It validates existing local executables via `--version` and `mcp --help` checks before triggering network operations [skills/install-dexsql/SKILL.md:21-22]().

```mermaid
graph TD
    A["UserPrompt"] --> B["DetectHostPlatform"]
    B --> C["QueryGitHubReleaseAPI"]
    C --> D["SelectAssetBinary"]
    D --> E["VerifySHA256Digest"]
    E --> F["DeployToUserDirectory"]

    sub-graph CodeEntitySpace
        B -->|HostOSArchitecture| SKILL_MD["SKILL.md SelectionLogic"]
        C -->|ReleasesAPI| G_API["https://api.github.com/repos/LSPosed/dexsql-release/releases/latest"]
        D -->|BrowserDownloadURL| G_ASSET["GitHub Release Asset Binary"]
        E -->|SHA256Checksum| H_VAL["Temporary Directory Hash Verification"]
    end
```
*Figure 1: Executable selection and resolution workflow connecting natural language intent to release API endpoints and validation routines.*

Sources: [skills/install-dexsql/SKILL.md:15-39]()

---

## Local Installation, Integrity, and License Management

Once an asset is selected, the binary is downloaded to a temporary directory where its SHA-256 digest (provided by the release API or checksum files) is verified [skills/install-dexsql/SKILL.md:40-46](). 

Key file paths and artifact rules include:
* **Directory Layout**: Placed in user-writable paths such as `%LOCALAPPDATA%/DexSQL/<version>/` on Windows or `~/.local/share/dexsql/<version>/` on macOS and Linux [skills/install-dexsql/SKILL.md:50-53]().
* **Executable Normalization**: Renamed to `dexsql.exe` on Windows or `dexsql` on macOS/Linux with execution permissions applied [skills/install-dexsql/SKILL.md:54-55, 67]().
* **License Artifacts**: `LICENSE` and `LICENSE-AUXILIARY` files are stored alongside the binary [skills/install-dexsql/SKILL.md:55-61](). If missing from the asset bundle, they are fetched directly from `https://raw.githubusercontent.com/LSPosed/dexsql-release/<tag>/<filename>` [skills/install-dexsql/SKILL.md:58-60]().
* **Third-Party Notices**: Compressed inside the executable; exportable via `dexsql extract licenses --output THIRD_PARTY_NOTICES` [skills/install-dexsql/SKILL.md:62-66]().

Sources: [skills/install-dexsql/SKILL.md:40-70]()

---

## Client Configuration Integration

The skill supports configuring multiple MCP client backends by updating configuration files or executing CLI management commands while preserving unrelated server blocks [skills/install-dexsql/SKILL.md:71-112]().

```mermaid
graph TD
    A["ClientConfigurationRequest"] --> B{"TargetClientType"}
    B -->|CodexCLI| C["codexmcpadddexsql"]
    B -->|CodexTOML| D["Editmcp_servers.dexsql"]
    B -->|JSONClient| E["MergeIntomcpServers"]

    sub-graph CodeEntitySpace
        C -->|CommandExec| F["codex mcp add dexsql -- /absolute/path/to/dexsql mcp"]
        D -->|TOMLSchema| G["[mcp_servers.dexsql] command = ... args = [mcp]"]
        E -->|JSONSchema| H["mcpServers.dexsql.command / args"]
    end
```
*Figure 2: Client configuration mapping bridging client integration choices to configuration schemas and CLI commands.*

Sources: [skills/install-dexsql/SKILL.md:71-112]()

---

## Verification and MCP Handshake

Post-installation, the skill validates operational readiness by executing the binary with `--version` and performing a stdio MCP initialization handshake and `tools/list` probe [skills/install-dexsql/SKILL.md:113-118](). The server must expose three core tools:
* `open_dataset` [skills/install-dexsql/SKILL.md:116]()
* `query` [skills/install-dexsql/SKILL.md:116]()
* `decode` [skills/install-dexsql/SKILL.md:116]()

The skill reports absolute paths, configuration blocks, verification statuses, and subsequent client reload steps to the user [skills/install-dexsql/SKILL.md:125-128]().

Sources: [skills/install-dexsql/SKILL.md:113-128]()

---

# Page: Release & Distribution Pipeline

# Release & Distribution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

The release and distribution pipeline automates the compilation, testing, packaging, and publishing of `dexsql` binaries and Model Context Protocol (MCP) bundles. Operating via GitHub Actions workflows defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-37]() and `.github/workflows/registry.yml` [.github/workflows/registry.yml:1-35](), the pipeline pulls source code from the private repository `LSPosed/dexsql`, builds optimized binaries across a multi-platform matrix, executes smoke tests, generates cryptographic checksums, and publishes official releases alongside registry packages.

Sources: [.github/workflows/release.yml:1-37](), [.github/workflows/registry.yml:1-35]()

---

## 3.1. Build & Release Workflow

The build workflow coordinates version resolution, matrix compilation, and asset distribution [.github/workflows/release.yml:37-189](). Triggered either by a repository dispatch event (`dexsql-tag`) from the private source repository or manual workflow dispatch, the pipeline first runs a `resolve` job to identify the target Git tag and commit hash using a read-only deploy key (`DEXSQL_DEPLOY_KEY`) [.github/workflows/release.yml:46-87](). 

Once resolved, a parameterized `build` job fans out across a cross-platform matrix covering Linux, macOS, and Windows architectures [.github/workflows/release.yml:88-119](). It employs `cargo-zigbuild` on Linux targets to link against older glibc versions for maximum compatibility, runs automated smoke tests for critical platforms, uploads binary artifacts, and securely archives encrypted build logs upon failure [.github/workflows/release.yml:146-189]().

For details, see [Build & Release Workflow](#3.1).

Title: Build Pipeline Entity Association
```mermaid
graph TD
    A["resolve job"] -->|outputs tag and commit| B["build job matrix"]
    B -->|cargo-zigbuild| C["target binary compilation"]
    C -->|smoke tests| D["dist/dexsql artifacts"]
```
Sources: [.github/workflows/release.yml:37-182]()

---

## 3.2. MCP Bundle & Registry Publishing

The registry workflow takes published release assets and prepares them for distribution via the official Model Context Protocol (MCP) Registry [.github/workflows/registry.yml:1-35](). Executed on a macOS runner, it downloads the platform-specific binaries, verifies their cryptographic integrity via `SHA256SUMS`, and packs them into a universal bundle (`dexsql.mcpb`) [.github/workflows/registry.yml:44-93]().

To satisfy MCP bundle specifications, the workflow combines Apple Silicon and Intel macOS binaries into a single universal executable via `lipo`, constructs compliant `manifest.json` and `server.json` configuration files, and authenticates against the MCP Registry using DNS-based Ed5519 signatures (`mcp-publisher login dns`) linked to the `lsposed.org` domain [.github/workflows/registry.yml:53-126]().

For details, see [MCP Bundle & Registry Publishing](#3.2).

Title: Registry Publishing Entity Association
```mermaid
graph TD
    A["registry job"] -->|download and verify binaries| B["lipo universal binary"]
    B -->|manifest.json packaging| C["dexsql.mcpb bundle"]
    C -->|server.json generation| D["mcp-publisher publish"]
```
Sources: [.github/workflows/registry.yml:36-126]()

---

# Page: Build & Release Workflow

# Build & Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope
This section details the implementation of the automated build and release pipeline defined in [.github/workflows/release.yml](). The workflow is responsible for compiling the `dexsql` CLI binaries from the private `LSPosed/dexsql` source repository across a cross-platform target matrix, validating them via smoke tests, generating SHA-256 checksums, and handling failure diagnostics via encrypted build logs.

Sources: [.github/workflows/release.yml:1-189]()

---

## Trigger Events and Concurrency Control
The release workflow supports two primary trigger mechanisms:
1. `workflow_dispatch`: Allows manual execution with an optional `tag` input. If left empty, it automatically selects the newest `v*` tag [.github/workflows/release.yml:17-23]().
2. `repository_dispatch`: Triggered by the private repository via type `dexsql-tag` with a JSON payload containing the target tag [.github/workflows/release.yml:24-25]().

Concurrency is managed globally under the `release` group with `cancel-in-progress: false` to ensure overlapping builds do not corrupt release states [.github/workflows/release.yml:27-30]().

| Trigger Type | Payload / Input | Behavior |
| --- | --- | --- |
| `workflow_dispatch` | `tag` (string, optional) | Builds binaries for the specified tag (or latest) without publishing [.github/workflows/release.yml:18-23]() |
| `repository_dispatch` | `{"tag": "vX.Y.Z"}` | Resolves the tag, builds all targets, and publishes the release [.github/workflows/release.yml:7-11]() |

Sources: [.github/workflows/release.yml:17-30]()

---

## The `resolve` Job
The `resolve` job executes on `ubuntu-latest` and acts as the gatekeeper for version selection, repository authentication, and duplicate release checking [.github/workflows/release.yml:38-44]().

### Authentication & Tag Resolution
1. **Deploy Key Configuration**: Installs the `DEXSQL_DEPLOY_KEY` secret into `~/.ssh/id_ed25519` to permit read access to the private `LSPosed/dexsql` repository [.github/workflows/release.yml:46-54]().
2. **Tag Lookup**: Queries remote refs via `git ls-remote` to locate matching `v*` tags, sorting them via version sorting (`sort -V`) if no explicit input is provided [.github/workflows/release.yml:60-68]().
3. **Commit Hashing**: Resolves the exact commit hash for the tag using `git ls-remote` [.github/workflows/release.yml:73-74]().
4. **Publish Validation**: Checks if a GitHub release for the given tag already exists when triggered via `repository_dispatch`. If it exists, `build` is set to `false` [.github/workflows/release.yml:76-79]().

```mermaid
graph TD
    A["workflow_dispatch / repository_dispatch"] --> B["resolve Job"]
    B --> C["ConfigureDeployKey\n(~/.ssh/id_ed25519)"]
    C --> D["git ls-remote --tags\n(LSPosed/dexsql)"]
    D --> E["DetermineTagAndCommit"]
    E --> F{"Release Exists?"}
    F -- "Yes" --> G["Set build=false"]
    F -- "No" --> H["Set build=true"]
    G --> I["Output Metadata"]
    H --> I

    sub: "Code Entities"
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```
*Figure 3.1.1: Resolution data flow within the `resolve` job.*

Sources: [.github/workflows/release.yml:38-87]()

---

## Cross-Platform Build Matrix
The `build` job depends on `resolve` and executes only when `needs.resolve.outputs.build == 'true'` [.github/workflows/release.yml:88-90](). It utilizes a matrix strategy across Linux, macOS, and Windows targets [.github/workflows/release.yml:91-118]().

| Matrix Name | Operating System | Target Triple | Zig Enabled | Smoke Test | Binary Extension |
| --- | --- | --- | --- | --- | --- |
| `linux-amd64` | `ubuntu-latest` | `x86_64-unknown-linux-gnu` | Yes | Yes (Default) | *None* |
| `linux-arm64` | `ubuntu-latest` | `aarch64-unknown-linux-gnu` | Yes | No | *None* |
| `darwin-amd64` | `macos-latest` | `x86_64-apple-darwin` | No | No | *None* |
| `darwin-arm64` | `macos-latest` | `aarch64-apple-darwin` | No | Yes | *None* |
| `windows-amd64` | `windows-latest` | `x86_64-pc-windows-msvc` | No | Yes | `.exe` |
| `windows-arm64` | `windows-latest` | `aarch64-pc-windows-msvc` | No | No | `.exe` |

Sources: [.github/workflows/release.yml:91-118]()

### Compilation via `cargo-zigbuild`
For Linux targets, `mlugg/setup-zig` and `taiki-e/install-action` install `cargo-zigbuild` [.github/workflows/release.yml:146-152](). This allows cross-compilation linking against glibc `2.17` (`--target ${{ matrix.target }}.2.17`) to guarantee compatibility with older Linux distributions [.github/workflows/release.yml:158-161]().

```bash
cargo fetch --locked > "$LOG_DIR/fetch.log" 2>&1
if [[ "${{ matrix.zig }}" == "true" ]]; then
  cargo zigbuild --release --locked -p dexsql-cli --bin dexsql --target ${{ matrix.target }}.2.17 \
    > "$LOG_DIR/build.log" 2>&1
else
  cargo build --release --locked -p dexsql-cli --bin dexsql --target ${{ matrix.target }} \
    > "$LOG_DIR/build.log" 2>&1
fi
```

Sources: [.github/workflows/release.yml:153-165]()

Sources: [.github/workflows/release.yml:88-182]()

---

## Smoke Tests and Log Encryption
To ensure compiled binaries are functional before publishing, smoke tests execute `--version` and `--help` flags on selected platforms (`linux-amd64`, `darwin-arm64`, and `windows-amd64`) [.github/workflows/release.yml:169-175]().

### Diagnostics & Log Secrecy
Compiler outputs, toolchain installations, and cargo fetch logs are redirected to a dedicated `$LOG_DIR` (`build-logs`) to keep standard job output clean [.github/workflows/release.yml:126-144](). If a build step fails, the `Encrypt logs` step compresses and encrypts `$LOG_DIR` using `7z` protected by the `BUILD_LOG_PASSWORD` secret [.github/workflows/release.yml:183-189]().

Sources: [.github/workflows/release.yml:169-189]()

---

# Page: MCP Bundle & Registry Publishing

# MCP Bundle & Registry Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [skills/install-dexsql/SKILL.md](skills/install-dexsql/SKILL.md)

</details>



## Purpose and Scope
This page documents the automation and data flows defined in [.github/workflows/registry.yml]() (.github/workflows/registry.yml:1-127), which packages published `dexsql` CLI release binaries into a Model Context Protocol Bundle (`dexsql.mcpb`), generates compliance manifests (`manifest.json` and `server.json`), and publishes the `org.lsposed/dexsql` identifier to the official MCP Registry using cryptographic DNS authentication via `mcp-publisher`.

---

## 1. Release Asset Ingestion and Verification

The registry publishing workflow is triggered either via a `workflow_call` from release orchestration or manually through `workflow_dispatch` [.github/workflows/registry.yml:13-27] (.github/workflows/registry.yml:13-27). It runs on a macOS runner (`runs-on: macos-latest`) to facilitate native tooling such as `lipo` and `zip` [.github/workflows/registry.yml:36-38] (.github/workflows/registry.yml:36-38).

The job begins by authenticating with GitHub (`env.GH_TOKEN`) and downloading the pre-built binaries and checksum file for a given tag (`$TAG`) using `gh release download` [.github/workflows/registry.yml:39-50] (.github/workflows/registry.yml:39-50):
- `dexsql-darwin-arm64`
- `dexsql-darwin-amd64`
- `dexsql-linux-amd64`
- `dexsql-windows-amd64.exe`
- `SHA256SUMS`

Once downloaded, the runner validates data integrity by executing `shasum` against the checksum manifest before performing any bundling operations [.github/workflows/registry.yml:51-52] (.github/workflows/registry.yml:51-52).

```mermaid
graph TD
    Trigger[WorkflowTrigger] --> CheckoutCode[CheckoutRepository]
    CheckoutCode --> DownloadAssets[GhReleaseDownload]
    DownloadAssets --> VerifyChecksum[ShasumVerification]
    
    subgraph "NaturalLanguageSpace"
        Trigger
    end

    subgraph "CodeEntitySpace"
        CheckoutCode -->|"actions/checkout@v4"| RegistryYaml[.github/workflows/registry.yml:42]
        DownloadAssets -->|"gh release download"| RegistryYaml2[.github/workflows/registry.yml:48]
        VerifyChecksum -->|"shasum -a 256 -c SHA256SUMS"| RegistryYaml3[.github/workflows/registry.yml:51]
    end
```
*Figure 1: Workflow trigger and artifact ingestion data flow.*

Sources: [.github/workflows/registry.yml:13-52]()

---

## 2. Universal macOS Binary Construction (`lipo`)

Because MCP bundles (`.mcpb`) select executable binaries strictly by host operating system rather than architecture, architecture-specific binaries must be consolidated [.github/workflows/registry.yml:6-9] (.github/workflows/registry.yml:6-9). For macOS, Apple Silicon (`aarch64-apple-darwin`) and Intel (`x86_64-apple-darwin`) binaries are combined into a universal binary using the macOS `lipo` utility [.github/workflows/registry.yml:53-59] (.github/workflows/registry.yml:53-59).

The staging layout constructs a `bundle/server` directory containing:
1. `server/dexsql-darwin`: Created via `lipo -create -output` combining `dl/dexsql-darwin-arm64` and `dl/dexsql-darwin-amd64` [.github/workflows/registry.yml:57-59] (.github/workflows/registry.yml:57-59).
2. `server/dexsql-linux`: Copied directly from `dl/dexsql-linux-amd64` [.github/workflows/registry.yml:60] (.github/workflows/registry.yml:60).
3. `server/dexsql-windows.exe`: Copied from `dl/dexsql-windows-amd64.exe` (Windows on ARM executes this binary under emulation) [.github/workflows/registry.yml:7-8, 61] (.github/workflows/registry.yml:7-8, 61).

Execution permissions are explicitly applied via `chmod +x`, and auxiliary legal documents (`LICENSE`, `LICENSE-AUXILIARY`) are copied into the bundle root [.github/workflows/registry.yml:62-63] (.github/workflows/registry.yml:62-63).

```mermaid
graph TD
    DarwinArm[dexsql-darwin-arm64] --> LipoBinary[lipo -create]
    DarwinAmd[dexsql-darwin-amd64] --> LipoBinary
    LipoBinary --> UniversalDarwin[server/dexsql-darwin]
    
    LinuxBin[dexsql-linux-amd64] --> CopyLinux[cp]
    CopyLinux --> StagedLinux[server/dexsql-linux]
    
    WinBin[dexsql-windows-amd64.exe] --> CopyWin[cp]
    CopyWin --> StagedWin[server/dexsql-windows.exe]

    subgraph "CodeEntitySpace"
        UniversalDarwin
        StagedLinux
        StagedWin
    end
```
*Platform binary consolidation into `bundle/server` layout.*

Sources: [.github/workflows/registry.yml:53-63]()

---

## 3. Manifest Generation and Validation (`manifest.json`)

To conform with the MCP Bundle specification (`manifest_version: "0.3"`), a `manifest.json` is generated dynamically using `jq` [.github/workflows/registry.yml:64-89] (.github/workflows/registry.yml:64-89). 

The generated manifest defines:
- **Metadata**: Name (`dexsql`), display name (`DexSQL`), version, description, author, repository references, and license (`LicenseRef-DexSQL-Binary`) [.github/workflows/registry.yml:66-74] (.github/workflows/registry.yml:66-74).
- **Server Entry Point**: Declares a binary transport type pointing to `server/dexsql-linux` as the default entry point [.github/workflows/registry.yml:76-78] (.github/workflows/registry.yml:76-78).
- **Platform Overrides**: Specifies execution parameters for target platforms via `mcp_config` [.github/workflows/registry.yml:79-86] (.github/workflows/registry.yml:79-86):
  - `darwin`: Command `${__dirname}/server/dexsql-darwin`, args `["mcp"]` [.github/workflows/registry.yml:83] (.github/workflows/registry.yml:83).
  - `win32`: Command `${__dirname}/server/dexsql-windows.exe`, args `["mcp"]` [.github/workflows/registry.yml:84] (.github/workflows/registry.yml:84).
  - Linux uses the default root command (`${__dirname}/server/dexsql-linux`, args `["mcp"]`) [.github/workflows/registry.yml:80-81] (.github/workflows/registry.yml:80-81).

Validation is enforced through the official validator package via `npx -y @anthropic-ai/mcpb validate "$root/manifest.json"` prior to compression [.github/workflows/registry.yml:90] (.github/workflows/registry.yml:90).

Sources: [.github/workflows/registry.yml:64-90]()

---

## 4. Archiving and `server.json` Generation

After manifest validation, the staging directory is compressed into an MCP bundle (`dexsql.mcpb`) via `zip -qr -X` [.github/workflows/registry.yml:91] (.github/workflows/registry.yml:91). The bundle is then attached directly to the GitHub release using `gh release upload` [.github/workflows/registry.yml:94-95] (.github/workflows/registry.yml:94-95).

A registry-facing metadata file named `server.json` is subsequently generated [github/workflows/registry.yml:97-116] (.github/workflows/registry.yml:97-116):
- Calculates the SHA-256 checksum of `dexsql.mcpb` [.github/workflows/registry.yml:100] (.github/workflows/registry.yml:100).
- Emits schema compliance headers (`$schema: https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`) [.github/workflows/registry.yml:103] (.github/workflows/registry.yml:103).
- Binds identifier `org.lsposed/dexsql` to the package release URL and file hash using `stdio` transport [.github/workflows/registry.yml:104-115] (.github/workflows/registry.yml:104-115).

Sources: [.github/workflows/registry.yml:91-118]()

---

## 5. DNS Authentication and Registry Publication

The final step pushes the package metadata to the official MCP Registry using the `mcp-publisher` CLI utility [.github/workflows/registry.yml:119-127] (.github/workflows/registry.yml:119-127).

1. **Downloader**: Fetches the correct platform-specific build of `mcp-publisher` from GitHub Releases and extracts the binary via `tar xz` [.github/workflows/registry.yml:124] (.github/workflows/registry.yml:124).
2. **Authentication**: Authenticates using Ed25519 DNS verification against the domain `lsposed.org`, consuming the secret private key (`MCP_REGISTRY_PRIVATE_KEY`) which corresponds to the public key published in the `lsposed.org` TXT record (`v=MCPv1; k=ed25519; p=...`) [.github/workflows/registry.yml:10-12, 125] (.github/workflows/registry.yml:10-12, 125).
3. **Publication**: Executes `./mcp-publisher publish` to register or update `org.lsposed/dexsql` in the central registry [github/workflows/registry.yml:126] (.github/workflows/registry.yml:126).

```mermaid
graph TD
    BundleCreated[dexsql.mcpb] --> GenerateServerJson[WriteServerJson]
    GenerateServerJson --> DownloadPublisher[DownloadMcpPublisher]
    DownloadPublisher --> DnsLogin[McpPublisherLoginDns]
    DnsLogin --> PublishRegistry[McpPublisherPublish]

    subgraph "NaturalLanguageSpace"
        PublishRegistry
    end

    subgraph "CodeEntitySpace"
        GenerateServerJson -->|"jq -n server.json"| RegYaml1[.github/workflows/registry.yml:101]
        DownloadPublisher -->|"curl ... mcp-publisher"| RegYaml2[.github/workflows/registry.yml:124]
        DnsLogin -->|"./mcp-publisher login dns --domain lsposed.org"| RegYaml3[.github/workflows/registry.yml:125]
        PublishRegistry -->|"./mcp-publisher publish"| RegYaml4[.github/workflows/registry.yml:126]
    end
```
*Figure 2: MCP registry publishing pipeline via DNS auth.*

Sources: [.github/workflows/registry.yml:119-126]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/agent-audit/README.md](benchmarks/agent-audit/README.md)

</details>



The benchmark suites evaluate DexSQL across two distinct performance dimensions: core query execution times and memory consumption on a fixed dataset, and high-level agent reverse-engineering session efficiency via the agent-audit replay suite. These harnesses compare DexSQL against alternative DEX and APK analysis tools, including JADX native APIs, JADX-MCP, ASC (`rasc`), DexDec, `ddc`, `garlic`, and `droidsaw`.

For details on the implementation, dataset configuration, and fixtures, see [Core Query Benchmarks](#4.1). For methodology on interactive agent replaying, see [Agent-Audit Benchmark Suite](#4.2).

```mermaid
graph TD
    A["Benchmark Suites"] --> B["Core Query & Memory Suite"]
    A --> C["Agent-Audit Replay Suite"]
    
    B --> B1["Expanded Harness: benchmarks/harness/expanded.py"]
    B --> B2["QQ 9.3.55 Dataset: benchmarks/qq-9.3.55-expanded.json"]
    B --> B3["JADX Probe: benchmarks/harness/JadxProbe.java"]
    
    C --> C1["Douyin Replay: benchmarks/agent-audit/README.md"]
    C --> C2["Rasc Replay Harness: benchmarks/agent-audit/harness/rasc_replay.py"]
    C --> C3["Chart Renderer: benchmarks/agent-audit/render_chart.py"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/README.md:1-57`, `benchmarks/agent-audit/README.md:1-84`

---

## Core Query Benchmarks

The core query suite measures code-location queries, direct and two-hop callers, compound searches, and process memory overhead (`benchmarks/README.md:7`). It operates on the QQ 9.3.55 APK dataset (`benchmarks/README.md:1`). 

The benchmarking workflow is controlled by Python harness scripts located in `benchmarks/harness/`, executing repeated query iterations against DexSQL and comparing them with alternative backend servers and CLIs `[benchmarks/README.md:19]`.

For complete details on execution parameters, query fixtures, and chart rendering scripts like `render_charts.py`, see [Core Query Benchmarks](#4.1).

```mermaid
graph LR
    D["Harness Runner"] --> E["benchmarks/harness/expanded.py"]
    E --> F["QQ 9.3.55 Dataset"]
    F --> G["DexSQL Core Engine"]
    F --> H["JadxProbe.java"]
    E --> I["Output Charts: charts/warm.svg"]

    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/README.md:1-57`, `benchmarks/harness/expanded.py:1-1`

---

## Agent-Audit Benchmark Suite

The agent-audit suite replays a real 17-goal, 47-call AI reverse-engineering session performed on Douyin 40.7.0 (`benchmarks/agent-audit/README.md:1-5`). It measures both hot-run query latency (where initialization and APK loading costs are excluded) and cold-run latency (capturing process startup and dataset opening overhead) `[benchmarks/agent-audit/README.md:25-30]`.

Tool calls and evidence tokens are validated through automated replay scripts in `benchmarks/agent-audit/harness/`, and results are aggregated into JSON schemas (`benchmarks/agent-audit/data/`) before chart generation `[benchmarks/agent-audit/README.md:79]`.

For complete details on thread sweeps, tool state models, evidence token verification, and the charting pipeline (`render_chart.py`), see [Agent-Audit Benchmark Suite](#4.2).

```mermaid
graph TD
    J["Agent Audit Session"] --> K["benchmarks/agent-audit/harness/rasc_replay.py"]
    K --> L["Tool State Probes: benchmarks/agent-audit/harness/tools/"]
    L --> M["Measurement Data: benchmarks/agent-audit/data/"]
    M --> N["Chart Generator: benchmarks/agent-audit/render_chart.py"]
    N --> O["Visualizations: charts/total.svg"]

    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/agent-audit/README.md:1-84`

---

# Page: Core Query Benchmarks

# Core Query Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/harness/JadxProbe.java](benchmarks/harness/JadxProbe.java)
- [benchmarks/harness/asc_probe.py](benchmarks/harness/asc_probe.py)
- [benchmarks/harness/config.example.json](benchmarks/harness/config.example.json)
- [benchmarks/harness/expanded.py](benchmarks/harness/expanded.py)
- [benchmarks/harness/garlic.py](benchmarks/harness/garlic.py)
- [benchmarks/harness/run.py](benchmarks/harness/run.py)
- [benchmarks/python-packages.txt](benchmarks/python-packages.txt)
- [benchmarks/qq-9.3.55-expanded.json](benchmarks/qq-9.3.55-expanded.json)
- [benchmarks/qq-9.3.55.json](benchmarks/qq-9.3.55.json)

</details>



## Overview and Purpose

The core query benchmark suite (`benchmarks/harness/`) is designed to rigorously measure the performance, query latency, memory consumption, and correctness of DexSQL against established static analysis backends (such as JADX, ASC, Garlic, DexDec, and DDC) [benchmarks/harness/expanded.py:1-5, benchmarks/harness/run.py:1-6]. Using standardized APK datasets (specifically Tencent QQ 9.3.55), the harness coordinates cold/warm execution paths, measures child-process memory overhead via periodic sampling, and validates query results against canonical answers [benchmarks/harness/expanded.py:26-52, benchmarks/qq-9.3.55.json:1-20].

For details on chart rendering and visual outputs, see [Core Charts & Rendering](#4.1.1).

```mermaid
graph TD
    sub5[""NaturalLanguageSpace""]
    sub6[""CodeEntitySpace""]

    sub5 -->|Configures| Config[""config.example.json""]
    sub5 -->|Executes| Runner[""run.py / expanded.py""]
    
    Runner -->|Launches| DexSQLProc[""dexsql (CLI/MCP)""]
    Runner -->|Launches| JadxProc[""JadxProbe.java""]
    Runner -->|Launches| AscProc[""asc_probe.py""]
    Runner -->|Launches| GarlicProc[""garlic.py""]

    DexSQLProc -->|Queries| DatasetQQ[""qq-9.3.55.json""]
    JadxProc -->|Decompiles| DatasetQQ
    AscProc -->|Maps| DatasetQQ
    GarlicProc -->|Imports| DatasetQQ

    style sub5 fill:none,stroke:#333,stroke-width:2px
    style sub6 fill:none,stroke:#333,stroke-width:2px
```

Sources: `benchmarks/harness/config.example.json:1-18`, `benchmarks/harness/run.py:1-150`, `benchmarks/harness/expanded.py:1-84`, `benchmarks/harness/asc_probe.py:1-40`, `benchmarks/harness/garlic.py:1-75`, `benchmarks/qq-9.3.55.json:1-20`

---

## Harness Script Components

The benchmark framework consists of several specialized Python scripts, Java adapters, and configuration templates located under `benchmarks/harness/`:

| Component | File Path | Role & Description |
| :--- | :--- | :--- |
| **Basic Harness** | `benchmarks/harness/run.py` | Coordinates basic QQ lookup benchmarks, manages JSON-RPC processes, and tracks warm/cold timings [benchmarks/harness/run.py:1-150]. |
| **Expanded Harness**| `benchmarks/harness/expanded.py` | Pinned-backend query benchmark runner featuring multi-process memory sampling every 50 ms [benchmarks/harness/expanded.py:1-52]. |
| **ASC Probe** | `benchmarks/harness/asc_probe.py` | JSON-lines adapter providing an interface over ASC's unmodified APK and findrefs APIs [benchmarks/harness/asc_probe.py:1-40]. |
| **Garlic Adapter** | `benchmarks/harness/garlic.py` | Garlic v1.8 MCP adapter handling call graph preparation and DuckDB query execution [benchmarks/harness/garlic.py:1-126]. |
| **JADX Probe** | `benchmarks/harness/JadxProbe.java` | Java benchmark adapter implementing instruction visitation, string extraction, and method graph queries [benchmarks/harness/JadxProbe.java:1-129]. |
| **Configuration** | `benchmarks/harness/config.example.json` | Template defining local tool paths, thread counts, timeouts, and Java heap constraints [benchmarks/harness/config.example.json:1-18]. |

Sources: `benchmarks/harness/run.py:1-150`, `benchmarks/harness/expanded.py:1-52`, `benchmarks/harness/asc_probe.py:1-40`, `benchmarks/harness/garlic.py:1-126`, `benchmarks/harness/JadxProbe.java:1-129`, `benchmarks/harness/config.example.json:1-18`

---

## Datasets and SQL Query Fixtures

The benchmark suites evaluate performance using the Tencent QQ 9.3.55 APK dataset, capturing metadata such as DEX counts, file sizes, and SHA-256 hashes [benchmarks/qq-9.3.55.json:1-10, benchmarks/qq-9.3.55-expanded.json:1-10]. 

Queries span a wide complexity range, from simple class/method/string lookups to complex multi-table joins involving method calls, field accesses, and numerical constants:
- **Basic Queries**: Class descriptor lookups (`classes`), method name matching (`class_methods`), and string reference resolution (`method_strings`) [benchmarks/qq-9.3.55.json:15-19].
- **Expanded Queries**: String-plus-call conditions (`string_call`), two-hop method call traversals (`twohop`), and four-factor compound queries (`four_fact`, `complex`) [benchmarks/harness/expanded.py:12-18, benchmarks/qq-9.3.55-expanded.json:106-120].

```mermaid
graph TD
    sub7[""QueryDatasetSpace""]
    sub8[""ExecutionEngineSpace""]

    sub7 -->|qq-9.3.55.json| BasicCases[""Basic Fixtures: class, method, string""]
    sub7 -->|qq-9.3.55-expanded.json| ExpandedCases[""Expanded Fixtures: string_call, four_fact, complex""]

    BasicCases -->|EvaluatedBy| RunnerBase[""run.py Process Bridge""]
    ExpandedCases -->|EvaluatedBy| RunnerExp[""expanded.py Memory Tracker""]

    RunnerBase --> DB[""DexSQL SQLite / Memory Engine""]
    RunnerExp --> DB

    style sub7 fill:none,stroke:#333,stroke-width:2px
    style sub8 fill:none,stroke:#333,stroke-width:2px
```

Sources: `benchmarks/qq-9.3.55.json:1-20`, `benchmarks/qq-9.3.55-expanded.json:1-120`, `benchmarks/harness/run.py:20-28`, `benchmarks/harness/expanded.py:10-19`

---

## Python Environment & Dependencies

To ensure reproducibility across benchmark runs, Python dependencies for the harness and auxiliary tools are strictly pinned in `benchmarks/python-packages.txt` [benchmarks/python-packages.txt:1-75]. This file includes critical libraries for MCP protocol handling (`mcp==2.3.0`, `fastmcp==4.1.0`), asynchronous file operations (`aiofile==3.12.3`), web frameworks (`starlette==1.8.0`, `uvicorn==0.54.0`), and data validation (`pydantic==2.14.1`) [benchmarks/python-packages.txt:1-75].

Sources: `benchmarks/python-packages.txt:1-75`

---

вии## Core Charts & Rendering (Overview)

The benchmark pipeline generates visual performance summaries, including startup latency, warm execution times, call graph traversal speeds, memory footprints, and private memory usage charts [benchmarks/qq-9.3.55-expanded.json:1-4885]. 

For comprehensive documentation on rendering scripts (`render_charts.py`) and SVG chart structures, see [Core Charts & Rendering](#4.1.1).

Sources: `benchmarks/qq-9.3.55-expanded.json:1-4885`

---

# Page: Core Charts & Rendering

# Core Charts & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/charts/calls.svg](benchmarks/charts/calls.svg)
- [benchmarks/charts/compound.svg](benchmarks/charts/compound.svg)
- [benchmarks/charts/memory.svg](benchmarks/charts/memory.svg)
- [benchmarks/charts/private-memory.svg](benchmarks/charts/private-memory.svg)
- [benchmarks/charts/startup.svg](benchmarks/charts/startup.svg)
- [benchmarks/charts/warm.svg](benchmarks/charts/warm.svg)
- [benchmarks/render_charts.py](benchmarks/render_charts.py)

</details>



This page details the chart rendering subsystem implemented in `benchmarks/render_charts.py` and the resulting SVG visualization assets (`startup.svg`, `warm.svg`, `calls.svg`, `compound.svg`, `memory.svg`, `private-memory.svg`) located in the benchmarks directory.

---

## 1. Subsystem Architecture & Configuration

The chart generation pipeline reads expanded JSON benchmark datasets and produces publication-grade vector graphics using `matplotlib`. The rendering engine is configured in headless aggregation mode (`Agg`) to prevent GUI dependencies during automated builds.

The global styling, backend ordering, color palettes, and axis limits are defined at the module level of `benchmarks/render_charts.py`:
- `ORDER` and `LABELS`: Dictates the sequence and display names for query engines and analysis tools (e.g., `dexsql`, `dexdec`, `ddc`, `asc`, `garlic`, `jadx-core`, `jadx-mcp`, `droidsaw-cli`) [benchmarks/render_charts.py:10-11]().
- `COLORS`: Assigns consistent hexadecimal color codes to each backend [benchmarks/render_charts.py:12]().
- `AXIS_LIMITS`: Sets hard boundaries or scaling thresholds for distinct query categories (`class`, `method`, `string`, `callers`, `twohop`, `string_call`, `four_fact`, `complex`) [benchmarks/render_charts.py:13-14]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Configuration Space"]
        N1["QQ 9.3.55 Expanded JSON Results"] --> N2["Backend Labels & Query Descriptions"]
    end
    subgraph CodeEntitySpace["Code Entity Space (render_charts.py)"]
        N2 --> C1["ORDER and LABELS dicts"]
        C1 --> C2["timing() function"]
        C1 --> C3["memory() function"]
        C2 --> C4["decorate() and style()"]
        C3 --> C4
        C4 --> C5["save() function"]
        C5 --> C6["Matplotlib SVG & PNG Export"]
    end
```
*Sources: [benchmarks/render_charts.py:1-99]()*

---

## 2. Core Rendering Functions & Data Flow

The script exposes two primary plotting drivers: `timing()` for query latencies across different complexity categories, and `memory()` for measuring RSS and Private Bytes across process trees.

### Styling and Layout Helpers
- `style()`: Updates `matplotlib.rcParams` to set `'DejaVu Sans'` as the base font family, embeds vector paths instead of live text fonts (`svg.fonttype='path'`), and enforces a strict color schema for axes and labels [benchmarks/render_charts.py:16-18]().
- `decorate()`: Removes top, left, and right chart spines, enables gridlines on the x-axis, and pads tick parameters [benchmarks/render_charts.py:28-31]().
- `save()`: Exports figures to `benchmarks/charts/` as clean SVG files with stripped metadata timestamps, optionally saving PNG previews if requested [benchmarks/render_charts.py:19-26]().

### Timing and Latency Charts (`timing`)
The `timing()` function constructs multi-panel vertical subplots corresponding to query kinds. It iterates through the execution status (`ok`, `timeout`, `name_only_result`) to render horizontal bars, handles clipped bars with directional markers (`>`), and annotates exact millisecond metrics [benchmarks/render_charts.py:32-74]().

### Memory Profiling (`memory`)
The `memory()` function aggregates RSS or Private Bytes metrics [benchmarks/render_charts.py:76-99](). It parses peak memory consumption from common class-lookup workflows versus suite-wide peak executions, converting raw byte values into GiB for horizontal bar representations [benchmarks/render_charts.py:84-92]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Memory & Latency Metrics"]
        M1["QQ Query Latency Summary"] --> P1["timing()"]
        M2["Process RSS & Private Bytes"] --> P2["memory()"]
    end
    subgraph CodeEntitySpace["Matplotlib Pipeline"]
        P1 --> S1["benchmarks/charts/calls.svg"]
        P1 --> S2["benchmarks/charts/compound.svg"]
        P1 --> S3["benchmarks/charts/startup.svg"]
        P1 --> S4["benchmarks/charts/warm.svg"]
        P2 --> S5["benchmarks/charts/memory.svg"]
        P2 --> S6["benchmarks/charts/private-memory.svg"]
    end
```
*Sources: [benchmarks/render_charts.py:32-99](), [benchmarks/charts/calls.svg:1-10](), [benchmarks/charts/compound.svg:1-10](), [benchmarks/charts/memory.svg:1-10](), [benchmarks/charts/private-memory.svg:1-10](), [benchmarks/charts/startup.svg:1-10](), [benchmarks/charts/warm.svg:1-10]()*

---

## 3. Generated SVG Chart Artifacts

The rendering scripts write directly into the `benchmarks/charts/` folder. The primary generated SVG outputs include:

| SVG File | Description | Primary Code Source |
| :--- | :--- | :--- |
| `startup.svg` | Cold-start process initialization latencies | [benchmarks/charts/startup.svg:1-15]() |
| `warm.svg` | Warm query execution durations | [benchmarks/charts/warm.svg:1-15]() |
| `calls.svg` | Direct and multi-hop call traversal speeds | [benchmarks/charts/calls.svg:1-15]() |
| `compound.svg` | Complex signature and multi-predicate queries | [benchmarks/charts/compound.svg:1-15]() |
| `memory.svg` | Resident Set Size (RSS) peak process tree memory | [benchmarks/charts/memory.svg:1-15]() |
| `private-memory.svg` | Committed Private Bytes memory profiling | [benchmarks/charts/private-memory.svg:1-15]() |

*Sources: [benchmarks/render_charts.py:1-124](), [benchmarks/charts/startup.svg:1-15](), [benchmarks/charts/warm.svg:1-15](), [benchmarks/charts/calls.svg:1-15](), [benchmarks/charts/compound.svg:1-15](), [benchmarks/charts/memory.svg:1-15](), [benchmarks/charts/private-memory.svg:1-15]()*

---

# Page: Agent-Audit Benchmark Suite

# Agent-Audit Benchmark Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/.gitignore](benchmarks/agent-audit/.gitignore)
- [benchmarks/agent-audit/README.md](benchmarks/agent-audit/README.md)

</details>



## Purpose and Scope

The Agent-Audit Benchmark Suite evaluates how efficiently AI agents and reverse engineering tools perform real-world code navigation tasks. Based on a recorded session of an AI agent analyzing Douyin 40.7.0 (`com.ss.android.ugc.aweme`) through the DexSQL MCP server, the suite captures **17 analysis goals** spanning **47 tool calls** [benchmarks/agent-audit/README.md:1-10]. It replays these goals across DexSQL, the Rust implementation of ASC (`rasc`), and several third-party tools to measure whole-session overhead, per-goal latency under hot and cold conditions, evidence retrieval accuracy, and tool state models [benchmarks/agent-audit/README.md:5-33].

As a parent overview page, this document outlines the methodology and components of the benchmark suite. For implementation details, data schemas, and rendering pipelines, refer to the child pages:
- Replay Harnesses: See [Replay Harnesses](#4.2.1)
- Measurement Datasets: See [Measurement Datasets](#4.2.2)
- Chart Generation: See [Chart Generation (render_chart.py)](#4.2.3)

### Benchmark Architecture & Code Space Mapping

The benchmark suite translates high-level audit intents into concrete tool execution processes, bridging natural language analysis goals with underlying code entities and harness scripts.

```mermaid
graph TD
    Title["Audit Goal to Code Entity Execution Flow"]
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Analysis Goal: manifest_exported_components"]
        NL2["Analysis Goal: ttdownloader_provider_db"]
    end
    subgraph HarnessCode["Code Entity Space: Harnesses"]
        Script1["benchmarks/agent-audit/harness/rasc_replay.py"]
        Script2["benchmarks/agent-audit/harness/dexsql_replay.py"]
        Probe["benchmarks/agent-audit/harness/tools/replay_audit.py"]
    end
    subgraph EngineCode["Code Entity Space: Execution Engine"]
        Bin1["dexsql binary MCP Server"]
        Bin2["rasc CLI process"]
    end
    
    NL1 -->|Intent Mapping| Script1
    NL2 -->|Intent Mapping| Script2
    Script1 --> Probe
    Script2 --> EngineCode
    Probe --> Bin2
    EngineCode --> APK["Douyin APK com.ss.android.ugc.aweme"]
```
*Sources: benchmarks/agent-audit/README.md:5-10, benchmarks/agent-audit/harness/rasc_replay.py*

---

## 4.2.1 Replay Harnesses

The replay infrastructure automates the execution of the 17 Douyin audit goals across multiple engines and CLI tools [benchmarks/agent-audit/README.md:5-10]. Harness scripts manage process lifetimes, dataset initialization, randomized trial sequencing, and result capture. Tool-specific probes adapt the audit intents to the unique interfaces of third-party decompilers and query engines (such as JADX, DexDec, ddc, garlic, and droidsaw).

For detailed information on `dexsql_replay.py`, `rasc_replay.py`, `whole_suite.py`, and the harness tool probes (`replay_audit.py`, `garlic_replay.py`, `JadxAuditProbe.java`), see [Replay Harnesses](#4.2.1).

```mermaid
graph TD
    Title["Replay Harness Execution Model"]
    Suite["benchmarks/agent-audit/harness/whole_suite.py"] --> DexSQL["dexsql_replay.py"]
    Suite --> Rasc["rasc_replay.py"]
    Suite --> Probes["harness/tools/replay_audit.py"]
    DexSQL --> MCP["MCP Server Session"]
    Rasc --> CLI1["rasc Process-per-Step"]
    Probes --> Tools["Per-Tool Adapters (Jadx, DexDec, garlic)"]
```
*Sources: benchmarks/agent-audit/README.md:5-10, benchmarks/agent-audit/README.md:60-80*

---

## 4.2.2 Measurement Datasets

Execution results, timing profiles, and tool output evaluations are serialized into structured JSON datasets under the `data/` directory [benchmarks/agent-audit/README.md:79]. These schemas record cold startup latency, hot query latency, per-goal call counts, and token matching evidence (verifying whether expected output tokens appeared in tool responses) [benchmarks/agent-audit/README.md:22-79].

For a breakdown of result schemas for DexSQL, `rasc`, and per-tool records (`dexdec`, `ddc`, `jadx-api`, `garlic`, `droidsaw`), see [Measurement Datasets](#4.2.2).

```mermaid
graph TD
    Title["Measurement Dataset Hierarchy"]
    DataRoot["benchmarks/agent-audit/data/"] --> DexSQLData["dexsql/ rasc/ Benchmarks"]
    DataRoot --> ToolData["tools/ Per-Tool Records"]
    ToolData --> DexDec["dexdec-failed-calls.json"]
    ToolData --> DroidSaw["droidsaw-failed-calls.json"]
    ToolData --> Shared["Shared Goal Evidence Tokens"]
```
*Sources: benchmarks/agent-audit/README.md:60-80*

---

## 4.2.3 Chart Generation (`render_chart.py`)

To visualize the performance characteristics of the benchmark suite, `render_chart.py` processes the measurement datasets into comparative SVG visualizations [benchmarks/agent-audit/README.md:20]. The rendering pipeline generates specialized charts highlighting whole-session runtimes, individual goal latencies under hot and cold conditions, and comparative tool performance [benchmarks/agent-audit/README.md:12-19].

For details on the `render`, `render_goals`, and `render_total` pipeline and the generated `session.svg`, `goals.svg`, and `total.svg` outputs, see [Chart Generation (render_chart.py)](#4.2.3).

```mermaid
graph TD
    Title["Chart Rendering Pipeline"]
    Datasets["data/ JSON Results"] --> Render["render_chart.py Script"]
    Render --> Total["charts/total.svg"]
    Render --> Goals["charts/goals.svg"]
    Render --> Session["charts/session.svg"]
```
*Sources: benchmarks/agent-audit/README.md:12-20*

---

# Page: Replay Harnesses

# Replay Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/harness/dexsql_replay.py](benchmarks/agent-audit/harness/dexsql_replay.py)
- [benchmarks/agent-audit/harness/rasc_replay.py](benchmarks/agent-audit/harness/rasc_replay.py)
- [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java](benchmarks/agent-audit/harness/tools/JadxAuditProbe.java)
- [benchmarks/agent-audit/harness/tools/garlic_replay.py](benchmarks/agent-audit/harness/tools/garlic_replay.py)
- [benchmarks/agent-audit/harness/tools/replay_audit.py](benchmarks/agent-audit/harness/tools/replay_audit.py)
- [benchmarks/agent-audit/harness/whole_suite.py](benchmarks/agent-audit/harness/whole_suite.py)

</details>



## Purpose and Scope
This page details the implementation and mechanics of the agent-audit benchmark replay harnesses located in `benchmarks/agent-audit/harness/`. These harnesses orchestrate 17 discrete analysis goals across a 47-call evaluation suite against the Douyin APK (`douyin-40.7.0.apk`) [benchmarks/agent-audit/harness/tools/replay_audit.py:15-29](). They govern trial randomization, thread tuning, subprocess management, and performance data capture for DexSQL, RASC, Garlic, and JADX backends.

---

## 1. Core Replay Framework and Goal Definitions
The audit methodology centers around a shared set of analysis goals defining specific APK inspection tasks (`GOALS`) [benchmarks/agent-audit/harness/tools/replay_audit.py:18-29](). The framework uses a JSON-RPC-over-stdio client (`Mcp` class) to communicate with Model Context Protocol (MCP) servers [benchmarks/agent-audit/harness/tools/replay_audit.py:34-57]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["manifest_exported_components"] --> B["ttdownloader_provider_db"]
    B --> C["microgame_fileprovider_io"]
    end
    subgraph "CodeEntitySpace"
    GOALS["GOALS dict in replay_audit.py"] --> Mcp["Mcp class subprocess.Popen"]
    Mcp --> Ddc["Ddc class ddc-mcp"]
    Mcp --> DexDec["DexDec class dexdec-mcp"]
    end
    A -.-> GOALS
    B -.-> GOALS
    C -.-> GOALS
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language goals mapped to the core execution engine and MCP runner classes.*

- **Goal Dictionary**: Defines requirements, inspection kinds (`manifest`, `string`, `method`), target classes, and expected token validation strings [benchmarks/agent-audit/harness/tools/replay_audit.py:18-29]().
- **MCP Process Wrapper**: The `Mcp` class initializes standard I/O communication, sends standard JSON-RPC initialization payloads, and handles tool invocation requests (`tools/call`) [benchmarks/agent-audit/harness/tools/replay_audit.py:34-51]().

Sources: [benchmarks/agent-audit/harness/tools/replay_audit.py:1-72]()

---

## 2. DexSQL Replay Harness (`dexsql_replay.py`)
The DexSQL replay harness benchmarks DexSQL v0.1.1 performance under varying thread counts (`THREAD_CANDIDATES = (0, 1, 2, 4, 8, 12, 16)`) [benchmarks/agent-audit/harness/dexsql_replay.py:1-23]().

- **Client Class**: `McpClient` starts the DexSQL binary with configured threads (`--threads <N> mcp`) and executes JSON-RPC handshakes [benchmarks/agent-audit/harness/dexsql_replay.py:25-45]().
- **Dataset Setup**: The harness invokes `open_dataset` with a 60-second timeout to ingest the target APK [benchmarks/agent-audit/harness/dexsql_replay.py:96-102]().
- **Scenario Execution**: `scenario_functions` maps analysis goals to specialized SQL queries against DexSQL relational schema tables (such as `method_strings`) and code-decoding operations (`decode` tool in `smali` mode) [benchmarks/agent-audit/harness/dexsql_replay.py:104-179]().

Sources: [benchmarks/agent-audit/harness/dexsql_replay.py:1-179]()

---

## 3. RASC Replay Harness (`rasc_replay.py`)
Because RASC operates via a CLI without a resident session daemon, `rasc_replay.py` treats each analysis step as an independent short-lived process execution [benchmarks/agent-audit/harness/rasc_replay.py:1-8]().

- **Command Generation**: The helper function `rasc(*args)` constructs command arguments targeting the compiled release binary [benchmarks/agent-audit/harness/rasc_replay.py:29-30]().
- **Scenario Definitions**: The `SCENARIOS` dictionary maps goals like `manifest_exported_components`, `class_inventory`, and `ttdownloader_provider_db` to lists of concrete CLI commands (`manifest`, `findrefs`, `getclass`) [benchmarks/agent-audit/harness/rasc_replay.py:33-133]().

Sources: [benchmarks/agent-audit/harness/rasc_replay.py:1-133]()

---

## 4. Whole Suite End-to-End Orchestrator (`whole_suite.py`)
`whole_suite.py` measures the complete 17-goal suite end-to-end for both DexSQL and RASC to capture aggregate execution metrics [benchmarks/agent-audit/harness/whole_suite.py:1-10]().

- **Trial Alternation**: Trials alternate which backend executes first (`dexsql_trial` vs `rasc_trial`) to prevent cache skew or unfair disk warm-up advantages [benchmarks/agent-audit/harness/whole_suite.py:60-63]().
- **DexSQL Suite Timing**: Measures MCP process initialization, database opening, preparation duration, and hot suite execution across goals [benchmarks/agent-audit/harness/whole_suite.py:28-47]().
- **RASC Suite Timing**: Iterates through all non-excluded CLI commands across scenarios, accumulating process execution time [benchmarks/agent-audit/harness/whole_suite.py:50-55]().

Sources: [benchmarks/agent-audit/harness/whole_suite.py:1-79]()

---

## 5. Tool Probes (`garlic_replay.py` & `JadxAuditProbe.java`)
Alternative backends and audit tool probes rely on specialized harnesses to evaluate comparative execution times and retrieval efficacy.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    N1["AnalysisGoal"] --> N2["GarlicQuery"]
    N1 --> N3["JadxResidentProbe"]
    end
    subgraph "CodeEntitySpace"
    N2 --> GCode["garlic_replay.py: run_goal()"]
    N3 --> JCode["JadxAuditProbe.java: main()"]
    GCode --> Duck["analysis.duckdb"]
    JCode --> Decompiler["JadxDecompiler.load()"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Architecture mapping audit goal execution flows to Garlic and JADX probe code entities.*

- **Garlic Replay (`garlic_replay.py`)**: Uses DuckDB SQL queries via Garlic MCP (`cg_query`) combined with external `rg` (ripgrep) file inspections to locate evidence tokens [benchmarks/agent-audit/harness/tools/garlic_replay.py:1-56]().
- **Resident JADX Probe (`JadxAuditProbe.java`)**: Maintains a resident JADX 1.5.6 decompiler instance in memory, reading JSON requests from standard input and evaluating parallel stream searches across class methods and string tables [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java:8-75]().

Sources: 
- [benchmarks/agent-audit/harness/tools/garlic_replay.py:1-68]()
- [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java:1-75]()

---

# Page: Measurement Datasets

# Measurement Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/data/dexsql_benchmark.json](benchmarks/agent-audit/data/dexsql_benchmark.json)
- [benchmarks/agent-audit/data/dexsql_thread_confirmation.json](benchmarks/agent-audit/data/dexsql_thread_confirmation.json)
- [benchmarks/agent-audit/data/dexsql_whole_suite.json](benchmarks/agent-audit/data/dexsql_whole_suite.json)
- [benchmarks/agent-audit/data/rasc_benchmark.json](benchmarks/agent-audit/data/rasc_benchmark.json)
- [benchmarks/agent-audit/data/rasc_whole_suite.json](benchmarks/agent-audit/data/rasc_whole_suite.json)
- [benchmarks/agent-audit/data/tools/ddc.json](benchmarks/agent-audit/data/tools/ddc.json)
- [benchmarks/agent-audit/data/tools/dexdec-open.json](benchmarks/agent-audit/data/tools/dexdec-open.json)
- [benchmarks/agent-audit/data/tools/dexdec.json](benchmarks/agent-audit/data/tools/dexdec.json)
- [benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json](benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json)
- [benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json](benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json)
- [benchmarks/agent-audit/data/tools/droidsaw.json](benchmarks/agent-audit/data/tools/droidsaw.json)
- [benchmarks/agent-audit/data/tools/garlic.json](benchmarks/agent-audit/data/tools/garlic.json)
- [benchmarks/agent-audit/data/tools/jadx-api.json](benchmarks/agent-audit/data/tools/jadx-api.json)

</details>



The `benchmarks/agent-audit/data/` directory contains structured JSON result schemas that record performance metrics, latency breakdowns, cold/hot execution times, trial samples, and diagnostic error states for `dexsql`, `rasc`, and competing decompilation tools (`dexdec`, `ddc`, `jadx-api`, `garlic`, and `droidsaw`). These datasets form the empirical foundation for the agent-audit replay suite.

---

## 1. Per-Tool Record Schemas

Each external analysis backend or MCP tool has an individual JSON record under `benchmarks/agent-audit/data/tools/` [benchmarks/agent-audit/data/tools/ddc.json:1-5] [benchmarks/agent-audit/data/tools/dexdec.json:1-5] [benchmarks/agent-audit/data/tools/garlic.json:1-5] [benchmarks/agent-audit/data/tools/jadx-api.json:1-5] [benchmarks/agent-audit/data/tools/droidsaw.json:1-5]. These schemas track how specific audit goals (e.g., manifest parsing, string referencing, class decompilation) are translated into tool-specific commands or Model Context Protocol (MCP) method calls.

### Schema Structure Overview
* **`backend`**: Identifies the tool wrapper interface (e.g., `ddc-mcp`, `dexdec-mcp`, `garlic-mcp`, `jadx-api`, `droidsaw-cli`) [benchmarks/agent-audit/data/tools/ddc.json:2] [benchmarks/agent-audit/data/tools/dexdec.json:2] [benchmarks/agent-audit/data/tools/garlic.json:2].
* **`apk`**: Target artifact file name (`douyin-40.7.0.apk`) [benchmarks/agent-audit/data/tools/ddc.json:3].
* **`trials`**: Number of repeated test passes executed for latency stabilization [benchmarks/agent-audit/data/tools/ddc.json:4].
* **`first_use`**: Maps individual audit goals (e.g., `manifest_exported_components`, `ttdownloader_provider_db`) to ordered arrays of tool calls, arguments, and execution durations in milliseconds (`ms`) [benchmarks/agent-audit/data/tools/ddc.json:5-39].
* **`hot`**: Records median and sample execution times for subsequent runs where database state, indexes, or caches are already warm [benchmarks/agent-audit/data/tools/jadx-api.json:192-273].
* **`validation`**: Stores output verification tokens, byte lengths, or missing artifact tokens [benchmarks/agent-audit/data/tools/jadx-api.json:274-282].

```mermaid
graph TD
    sub5["ToolRecordSchema"] --> sub6["backend: String"]
    sub5 --> sub7["apk: String"]
    sub5 --> sub8["trials: Integer"]
    sub5 --> sub9["first_use: Map<Goal, CallList>"]
    sub5 --> sub10["hot: Map<Goal, Metrics>"]
    sub5 --> sub11["validation: Map<Goal, ValidationData>"]

    sub9 --> sub12["calls[]: ToolCall"]
    sub12 --> sub13["tool / api: String"]
    sub12 --> sub14["arguments / needle: Object"]
    sub12 --> sub15["ms: Float"]
```
*Sources: `benchmarks/agent-audit/data/tools/ddc.json:1-17`, `benchmarks/agent-audit/data/tools/dexdec.json:1-23`, `benchmarks/agent-audit/data/tools/jadx-api.json:1-282`*

---

## 2. Core Engine & Suite Benchmark Datasets

Aggregated benchmark runs for `dexsql` and `rasc` capture end-to-end suite metrics, thread configuration sweeps, and startup overhead.

### Engine Benchmark Schemas (`dexsql_benchmark.json` & `rasc_benchmark.json`)
* **`version` & `binary_sha256`**: Git build hash and cryptographic hash verifying the measured binary [benchmarks/agent-audit/data/dexsql_benchmark.json:2-3].
* **`thread_sweep`**: Maps concurrency thread counts (0, 1, 2, 4, 8, 12, 16) to median open times, hot probe latencies, preparation times, and composite execution latencies [benchmarks/agent-audit/data/dexsql_benchmark.json:5-166].
* **`startup`**: Micro-benchmarks measuring CLI version response times and MCP initialize roundtrip latencies across 30 samples [benchmarks/agent-audit/data/dexsql_benchmark.json:168-235].
* **`scenarios`**: Detailed breakdown per audit goal, including intent descriptions, minimum/maximum values, and sample arrays [benchmarks/agent-audit/data/dexsql_benchmark.json:251-277].

```mermaid
graph TD
    sub16["DexSQLBenchmarkDataset"] --> sub17["version & binary_sha256"]
    sub16 --> sub18["best_threads: 16"]
    sub16 --> sub19["thread_sweep: Map<ThreadCount, SweepMetrics>"]
    sub16 --> sub20["startup: CLI & MCP Init Distributions"]
    sub16 --> sub21["scenarios: Map<ScenarioID, ScenarioResult>"]

    sub19 --> sub22["open_median_ms"]
    sub19 --> sub23["hot_probe_median_ms"]
    sub19 --> sub24["prepare_median_ms"]
    sub19 --> sub25["composite_median_ms"]
```
*Sources: `benchmarks/agent-audit/data/dexsql_benchmark.json:1-167`, `benchmarks/agent-audit/data/rasc_benchmark.json:1-58`*

---

## 3. Diagnostics and Thread Concurrency Sweeps

Specialized JSON schemas capture failure modes, fallback mechanics, and performance ceilings under high-concurrency threading constraints.

### Failed Calls & Fallback Recovery (`droidsaw-failed-calls.json`)
Records runtime exceptions and non-zero exit codes encountered during strict replay attempts. For example, when a tool fails to match an exact inner-class descriptor, the dataset documents the error code (`INTERNAL`), the failing command structure, and the automated fallback strategy (e.g., falling back to decompile the enclosing class) [benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json:1-16].

### Thread Scaling Sweeps (`droidsaw-thread-sweep.json`)
Measures the impact of thread pool allocation on total execution time. Each entry records the thread count, elapsed time in milliseconds, and the process return code (`rc`), establishing optimal concurrency limits for multi-threaded APK indexing operations [benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17].

```mermaid
graph TD
    sub26["AuditDiagnostics"] --> sub27["droidsaw-failed-calls.json"]
    sub27 --> sub28["phase: String"]
    sub27 --> sub29["command: List<String>"]
    sub27 --> sub30["error_code: String"]
    sub27 --> sub31["fallback: String"]

    sub26 --> sub32["droidsaw-thread-sweep.json"]
    sub32 --> sub33["threads: Integer"]
    sub32 --> sub34["elapsed_ms: Float"]
    sub32 --> sub35["rc: Integer"]
```
*Sources: `benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json:1-16`, `benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17`*

---

## 4. Entity Mapping: Natural Language Space to Measurement Artifacts

The following diagrams illustrate how abstract audit tasks and tool identifiers correspond to physical JSON schema structures and benchmark measurement files.

### Tool Identifier to JSON Schema Mapping
```mermaid
graph TD
    sub36["ToolIdentifier"] --> sub37["ddc-mcp --> benchmarks/agent-audit/data/tools/ddc.json"]
    sub36 --> sub38["dexdec-mcp --> benchmarks/agent-audit/data/tools/dexdec.json"]
    sub36 --> sub39["garlic-mcp --> benchmarks/agent-audit/data/tools/garlic.json"]
    sub36 --> sub40["jadx-api --> benchmarks/agent-audit/data/tools/jadx-api.json"]
    sub36 --> sub41["droidsaw-cli --> benchmarks/agent-audit/data/tools/droidsaw.json"]
    sub36 --> sub42["dexsql --> benchmarks/agent-audit/data/dexsql_benchmark.json"]
    sub36 --> sub43["rasc --> benchmarks/agent-audit/data/rasc_benchmark.json"]
```
*Sources: `benchmarks/agent-audit/data/tools/ddc.json:1-5`, `benchmarks/agent-audit/data/tools/dexdec.json:1-5`, `benchmarks/agent-audit/data/tools/garlic.json:1-5`, `benchmarks/agent-audit/data/tools/jadx-api.json:1-5`, `benchmarks/agent-audit/data/tools/droidsaw.json:1-5`, `benchmarks/agent-audit/data/dexsql_benchmark.json:1-5`, `benchmarks/agent-audit/data/rasc_benchmark.json:1-5`*

### Benchmark Aggregation Data Flow
```mermaid
graph TD
    sub44["AuditHarnessExecution"] --> sub45["python_replay_script"]
    sub45 --> sub46["RawInvocationMetrics"]
    sub46 --> sub47["dexsql_whole_suite.json"]
    sub46 --> sub48["dexsql_thread_confirmation.json"]
    sub46 --> sub49["droidsaw-thread-sweep.json"]
    sub47 --> sub50["ChartRenderer: render_chart.py"]
    sub48 --> sub50
    sub49 --> sub50
```
*Sources: `benchmarks/agent-audit/data/dexsql_whole_suite.json:1-68`, `benchmarks/agent-audit/data/dexsql_thread_confirmation.json:1-180`, `benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17`*

---

# Page: Chart Generation (render_chart.py)

# Chart Generation (render_chart.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/charts/goals.svg](benchmarks/agent-audit/charts/goals.svg)
- [benchmarks/agent-audit/charts/session.svg](benchmarks/agent-audit/charts/session.svg)
- [benchmarks/agent-audit/charts/total.svg](benchmarks/agent-audit/charts/total.svg)
- [benchmarks/agent-audit/render_chart.py](benchmarks/agent-audit/render_chart.py)

</details>



This page details the `render/render_goals/render_total` pipeline implemented in `benchmarks/agent-audit/render_chart.py` [benchmarks/agent-audit/render_chart.py:1-275]() for generating SVG charts from agent-audit benchmark data. The primary outputs are `session.svg`, `goals.svg`, and `total.svg`, which visualize the performance of DexSQL and `rasc` (a baseline tool) during the Douyin audit replay.

## Overview of `render_chart.py`

The `render_chart.py` script is responsible for loading benchmark results, processing them, and generating various SVG charts using `matplotlib`. It defines styling, data loading, and plotting functions to create informative visualizations of the agent-audit benchmark performance.

Sources:
* [benchmarks/agent-audit/render_chart.py:1-275]()

### Key Functions and Data Flow

The script follows a clear data flow:

1.  **Styling**: The `style()` function [benchmarks/agent-audit/render_chart.py:14-18]() sets global `matplotlib` parameters for consistent chart appearance, including font family, size, and colors.
2.  **Decoration**: The `decorate()` function [benchmarks/agent-audit/render_chart.py:21-30]() customizes the appearance of individual chart axes, such as hiding spines and adding grid lines.
3.  **Geometric Mean Calculation**: The `geomean()` function [benchmarks/agent-audit/render_chart.py:33-34]() calculates the geometric mean of a list of numbers, used for aggregating performance metrics.
4.  **Data Loading**: The `load()` function [benchmarks/agent-audit/render_chart.py:37-50]() reads benchmark results from JSON files located in the `data` subdirectory. It extracts relevant metrics like median wall times, startup times, and thread sweep data for both DexSQL and `rasc`.
5.  **Bar Chart Generation**: The `bars()` function [benchmarks/agent-audit/render_chart.py:53-65]() is a helper for creating bar charts, setting titles, labels, and limits.
6.  **Rendering Pipeline**: The `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() orchestrates the chart generation. It calls `load()` to get the data, applies styling, and then creates multiple subplots for different visualizations.

#### Data Sources

The `load()` function [benchmarks/agent-audit/render_chart.py:37-50]() reads data from the following JSON files:

*   `data/dexsql_benchmark.json`: Contains benchmark results for DexSQL.
*   `data/rasc_benchmark.json`: Contains benchmark results for `rasc`.
*   `data/dexsql_thread_confirmation.json`: Contains thread confirmation data for DexSQL.
*   `data/dexsql_whole_suite.json`: Contains whole suite benchmark results for DexSQL.
*   `data/rasc_whole_suite.json`: Contains whole suite benchmark results for `rasc`.

These files are expected to be in the `benchmarks/agent-audit/data` directory.

Sources:
* [benchmarks/agent-audit/render_chart.py:14-18]()
* [benchmarks/agent-audit/render_chart.py:21-30]()
* [benchmarks/agent-audit/render_chart.py:33-34]()
* [benchmarks/agent-audit/render_chart.py:37-50]()
* [benchmarks/agent-audit/render_chart.py:53-65]()
* [benchmarks/agent-audit/render_chart.py:68-131]()

### Chart Generation Process

The `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() generates three main types of charts:

1.  **Per-goal performance**: This bar chart compares the geometric mean of "hot" (dataset already open) and "cold" (including startup and APK opening) performance for DexSQL and `rasc` across 17 analysis goals [benchmarks/agent-audit/render_chart.py:78-86]().
2.  **Opening and whole session performance**: This bar chart compares the time taken for opening the APK, starting the MCP server, and the total time for the entire 17-goal session for both DexSQL and `rasc` [benchmarks/agent-audit/render_chart.py:88-96]().
3.  **Cumulative time as questions accumulate**: This line chart extrapolates the cumulative time for DexSQL and `rasc` as the number of goals increases, highlighting the break-even point where DexSQL's session-based approach becomes more efficient [benchmarks/agent-audit/render_chart.py:97-117]().

The generated charts are saved as SVG files in the `benchmarks/agent-audit/charts` directory. If a `preview_dir` argument is provided, PNG previews are also saved.

Sources:
* [benchmarks/agent-audit/render_chart.py:68-131]()
* [benchmarks/agent-audit/render_chart.py:78-86]()
* [benchmarks/agent-audit/render_chart.py:88-96]()
* [benchmarks/agent-audit/render_chart.py:97-117]()
* [benchmarks/agent-audit/render_chart.py:124-131]()

### `session.svg` Output

The `session.svg` chart [benchmarks/agent-audit/charts/session.svg:1-231]() is generated by the `render()` function [benchmarks/agent-audit/render_chart.py:68-131]() and combines the three types of visualizations described above into a single figure. It provides a comprehensive overview of DexSQL's performance advantages over `rasc` in a session-based context.

Title: "session.svg"
```mermaid
graph TD
    A[Start render_chart.py] --> B{Call render()};
    B --> C[Load Data (load())];
    C --> D[Apply Styling (style())];
    D --> E[Create Figure and GridSpec];
    E --> F[Generate "Per goal" Bar Chart (bars())];
    F --> G[Generate "Opening and whole session" Bar Chart (bars())];
    G --> H[Generate "Cumulative time" Line Chart];
    H --> I[Add Annotations and Notes];
    I --> J[Save session.svg];
    J --> K[End];

    subgraph Data Loading
        C --> C1[Read dexsql_benchmark.json];
        C --> C2[Read rasc_benchmark.json];
        C --> C3[Read dexsql_thread_confirmation.json];
        C --> C4[Read dexsql_whole_suite.json];
        C --> C5[Read rasc_whole_suite.json];
    end

    subgraph Chart Components
        F --> F1["Per goal · geometric mean of 17 goals"];
        G --> G1["Opening and the whole 17-goal session"];
        H --> H1["Cumulative time as questions accumulate"];
    end

    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style C4 fill:#ace,stroke:#333,stroke-width:2px
    style C5 fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
```
Sources:
* [benchmarks/agent-audit/render_chart.py:68-131]()
* [benchmarks/agent-audit/charts/session.svg:1-231]()

### `goals.svg` Output

The `goals.svg` chart [benchmarks/agent-audit/charts/goals.svg:1-231]() is a standalone visualization focusing on the per-goal performance comparison between DexSQL and `rasc`. While not explicitly generated as a separate file in the provided `render()` function, it represents a logical component of the overall `session.svg` output, specifically the "Per goal · geometric mean of 17 goals" section.

Sources:
* [benchmarks/agent-audit/charts/goals.svg:1-231]()

### `total.svg` Output

The `total.svg` chart [benchmarks/agent-audit/charts/total.svg:1-215]() is another standalone visualization, focusing on the overall session performance and the cumulative time analysis. Similar to `goals.svg`, it represents logical components within the `session.svg` output, specifically the "Opening and the whole 17-goal session" and "Cumulative time as questions accumulate" sections.

Sources:
* [benchmarks/agent-audit/charts/total.svg:1-215]()

### Code Entity to Output Mapping

Title: "Code Entity to Output Mapping"
```mermaid
graph TD
    subgraph Python Script
        A[benchmarks/agent-audit/render_chart.py] --> B{load()};
        B --> C{style()};
        B --> D{decorate()};
        B --> E{geomean()};
        B --> F{bars()};
        B --> G{render()};
    end

    subgraph Data Inputs
        DI1[data/dexsql_benchmark.json] --> B;
        DI2[data/rasc_benchmark.json] --> B;
        DI3[data/dexsql_thread_confirmation.json] --> B;
        DI4[data/dexsql_whole_suite.json] --> B;
        DI5[data/rasc_whole_suite.json] --> B;
    end

    subgraph Chart Outputs
        CO1[charts/session.svg];
        CO2[charts/goals.svg];
        CO3[charts/total.svg];
    end

    G -- orchestrates --> CO1;
    G -- implicitly contains --> CO2;
    G -- implicitly contains --> CO3;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style DI1 fill:#afa,stroke:#333,stroke-width:2px
    style DI2 fill:#afa,stroke:#333,stroke-width:2px
    style DI3 fill:#afa,stroke:#333,stroke-width:2px
    style DI4 fill:#afa,stroke:#333,stroke-width:2px
    style DI5 fill:#afa,stroke:#333,stroke-width:2px
    style CO1 fill:#add8e6,stroke:#333,stroke-width:2px
    style CO2 fill:#add8e6,stroke:#333,stroke-width:2px
    style CO3 fill:#add8e6,stroke:#333,stroke-width:2px
```
Sources:
* [benchmarks/agent-audit/render_chart.py:1-275]()
* [benchmarks/agent-audit/charts/session.svg:1-231]()
* [benchmarks/agent-audit/charts/goals.svg:1-231]()
* [benchmarks/agent-audit/charts/total.svg:1-215]()

---

# Page: Glossary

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
<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · page 2 The Catalog (README.md) · fetched 2026-11-16 -->

# The Catalog (README.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The catalog serves as the central index of the repository (`README.md`), structuring reverse engineering tools, frameworks, and learning resources into a task-oriented taxonomy [README.md:1-56](). This parent page outlines the catalog's structural organization, the `Start here` routing matrix, entry schemas, and visual assets, while delegating domain-specific deep dives to specialized child pages.

## 2. The Catalog Architecture and Taxonomy

The catalog indexes resources based on practitioner workflows rather than rigid alphabetical or technical groupings. Users enter the catalog through the `Start here` routing matrix [README.md:11-30](), which maps investigation tasks directly to designated sections within `README.md` [README.md:31-55](). Each catalog entry follows a standardized schema: a Markdown link pointing to the tool or resource upstream, a concise descriptive summary of its capabilities, and an explicit **commercial** marker where applicable [README.md:9]().

Visual section art (`.github/section-art/`) grounds each major category with a dedicated illustration (such as `.github/section-art/learning.png` [README.md:59] and `.github/section-art/file-triage.png` [README.md:85]), preserving consistent stylistic branding across the repository.

```mermaid
graph TD
    UserQuery["User Task / Query"] --> RoutingMatrix["Start here Routing Matrix README.md:11-30"]
    RoutingMatrix --> TriageTask["Identify File / Triage README.md:35"]
    RoutingMatrix --> NativeTask["Native Disassembly / Debugging README.md:36-37"]
    RoutingMatrix --> DynamicTask["Dynamic Instrumentation README.md:38"]
    RoutingMatrix --> AITask["AI-Assisted Analysis README.md:51"]

    TriageTask --> SecTriage["File identification and triage section README.md:35"]
    NativeTask --> SecNative["Native analysis and debuggers sections README.md:36-37"]
    DynamicTask --> SecDynamic["Dynamic instrumentation section README.md:38"]
    AITask --> SecAI["AI-assisted analysis section README.md:51"]

    SecTriage --> Child21["Child Page 2.1: Static & Native Tooling"]
    SecNative --> Child21
    SecDynamic --> Child22["Child Page 2.2: Dynamic & Malware"]
    SecAI --> Child23["Child Page 2.3: AI & MCP Integrations"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class UserQuery,RoutingMatrix,TriageTask,NativeTask,DynamicTask,AITask,SecTriage,SecNative,SecDynamic,SecAI,Child21,Child22,Child23 default;
```
*Figure 2.1: Mapping Natural Language User Tasks to Catalog Sections and Child Pages.*

Sources: `[README.md:1-56]()`

---

## 2.1. Static Analysis, Triage and Native Tooling Sections

The static analysis and native tooling segments of the catalog cover file identification, binary triage, interactive disassemblers, native decompilers, source-level and kernel debuggers, binary diffing engines, and structured file format parsers [README.md:35-36,46,48](). These sections catalog utilities used before execution occurs, allowing analysts to dissect PE, ELF, Mach-O, and custom binary formats.

```mermaid
graph TD
    CatalogRoot["README.md Contents README.md:31-56"] --> Triage["File Identification and Triage README.md:35"]
    CatalogRoot --> Native["Native Analysis README.md:36"]
    CatalogRoot --> Debug["Debuggers README.md:37"]
    CatalogRoot --> Diff["Binary Diffing and Patch Analysis README.md:48"]
    CatalogRoot --> Formats["File Formats README.md:46"]

    Triage --> TriageTools["Signatures and Triage Utilities"]
    Native --> NativeTools["Disassemblers and Decompilers"]
    Debug --> DebugTools["Native and System Debuggers"]
    Diff --> DiffTools["Patch and Binary Comparison"]
    Formats --> FormatTools["Format Parsers and Specs"]

    TriageTools --> Child21Target["Detailed in Child Page 2.1"]
    NativeTools --> Child21Target
    DebugTools --> Child21Target
    DiffTools --> Child21Target
    FormatTools --> Child21Target

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class CatalogRoot,Triage,Native,Debug,Diff,Formats,TriageTools,NativeTools,DebugTools,DiffTools,FormatTools,Child21Target default;
```
*Figure 2.2: Static Analysis and Native Tooling Taxonomy.*

For comprehensive tool listings, evaluation criteria, and operational caveats regarding static analysis tools, see [Static Analysis, Triage and Native Tooling Sections](#2.1).

Sources: `[README.md:31-56]()`

---

## 2.2. Dynamic, Malware, Firmware and Protocol Sections

When static examination is insufficient, analysts rely on dynamic instrumentation, tracing, deobfuscation frameworks, malware sandboxes, firmware rehosting utilities, and network protocol analyzers [README.md:38-40,44-45,49-50](). These catalog sections group environments designed to safely execute untrusted binaries, inspect runtime memory, emulate microcontroller hardware, and lift machine code into intermediate representations.

| Catalog Domain | Primary Investigation Focus | Representative Capabilities |
| --- | --- | --- |
| Dynamic instrumentation [README.md:38]() | Runtime hooking & tracing | Function interception, memory tracing, API logging |
| Deobfuscation [README.md:39]() | Anti-analysis bypass | Control flow flattening removal, unpacking, import reconstruction |
| Malware analysis [README.md:40]() | Sandbox & memory forensics | Behavioral reporting, memory image carving, IOC extraction |
| Firmware & hardware [README.md:45]() | Embedded systems | Flash extraction, hardware debugging, device emulation |
| Web & protocols [README.md:44]() | Network traffic & APIs | Packet crafting, fuzzing, protocol dissectors |
| Symbolic execution [README.md:49]() | Formal path exploration | Constraint solving, automated test-case generation |
| Instruction lifting [README.md:50]() | Semantics & IR conversion | Translating native opcodes into intermediate languages |

For detailed breakdowns of tools across these domains, see [Dynamic, Malware, Firmware and Protocol Sections](#2.2).

Sources: `[README.md:38-50]()`

---

## 2.3. AI-Assisted Analysis and MCP Integrations

The AI-assisted analysis category indexes modern extensions, Model Context Protocol (MCP) servers, and LLM agent integrations that interact directly with reverse-engineering environments [README.md:51](). These entries facilitate automated function naming, type recovery, vulnerability hunting, and natural-language querying across disassemblers and debuggers like IDA Pro, Ghidra, Binary Ninja, radare2, WinDbg, and Chrome DevTools.

For information regarding agent prerequisites, plugin installation workflows, and supported host environments, see [AI-Assisted Analysis and MCP Integrations](#2.3).

Sources: `[README.md:51]()`

---

## 2.4. Learning, Practice and Related Lists

The foundational and community-driven sections of the catalog provide educational pathways for newcomers and advanced practitioners alike [README.md:52-57,75](). These entries span structured assembly tutorials [README.md:61](), foundational and modern textbooks [README.md:75-83](), interactive CTF practice ranges, sample binary collections, and related awesome lists [README.md:53]().

For curated listings of books, training platforms, challenge environments, and community resources, see [Learning, Practice and Related Lists](#2.4).

Sources: `[README.md:52-83]()`

---


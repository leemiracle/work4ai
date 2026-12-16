<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [debugger/engine.py](debugger/engine.py)
- [debugger/scyllahide.py](debugger/scyllahide.py)
- [debugger/server.py](debugger/server.py)
- [debugger/tracing.py](debugger/tracing.py)
- [debugger/windbg.py](debugger/windbg.py)
- [docs/NAMING_CONVENTIONS.md](docs/NAMING_CONVENTIONS.md)
- [docs/releases/README.md](docs/releases/README.md)
- [fun-doc/conformance_api.py](fun-doc/conformance_api.py)
- [fun-doc/doc_lint.py](fun-doc/doc_lint.py)
- [fun-doc/fun_doc.py](fun-doc/fun_doc.py)
- [fun-doc/templates/pipeline.html](fun-doc/templates/pipeline.html)
- [fun-doc/web.py](fun-doc/web.py)
- [pom.xml](pom.xml)
- [src/main/java/com/xebyte/GhidraMCPPlugin.java](src/main/java/com/xebyte/GhidraMCPPlugin.java)
- [src/main/java/com/xebyte/core/AnalysisService.java](src/main/java/com/xebyte/core/AnalysisService.java)
- [src/main/java/com/xebyte/core/CommentService.java](src/main/java/com/xebyte/core/CommentService.java)
- [src/main/java/com/xebyte/core/DataTypeService.java](src/main/java/com/xebyte/core/DataTypeService.java)
- [src/main/java/com/xebyte/core/DocumentationHashService.java](src/main/java/com/xebyte/core/DocumentationHashService.java)
- [src/main/java/com/xebyte/core/FunctionService.java](src/main/java/com/xebyte/core/FunctionService.java)
- [src/main/java/com/xebyte/core/ListingService.java](src/main/java/com/xebyte/core/ListingService.java)
- [src/main/java/com/xebyte/core/MalwareSecurityService.java](src/main/java/com/xebyte/core/MalwareSecurityService.java)
- [src/main/java/com/xebyte/core/NamingConventions.java](src/main/java/com/xebyte/core/NamingConventions.java)
- [src/main/java/com/xebyte/core/ProgramScriptService.java](src/main/java/com/xebyte/core/ProgramScriptService.java)
- [src/main/java/com/xebyte/core/ServiceUtils.java](src/main/java/com/xebyte/core/ServiceUtils.java)
- [src/main/java/com/xebyte/core/SymbolLabelService.java](src/main/java/com/xebyte/core/SymbolLabelService.java)
- [src/main/java/com/xebyte/core/XrefCallGraphService.java](src/main/java/com/xebyte/core/XrefCallGraphService.java)
- [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java](src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java)
- [src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java](src/main/java/com/xebyte/headless/HeadlessEndpointHandler.java)
- [src/main/resources/META-INF/MANIFEST.MF](src/main/resources/META-INF/MANIFEST.MF)
- [src/test/java/com/xebyte/offline/AddressSpacesOverlayTest.java](src/test/java/com/xebyte/offline/AddressSpacesOverlayTest.java)
- [src/test/java/com/xebyte/offline/NamingConventionsTest.java](src/test/java/com/xebyte/offline/NamingConventionsTest.java)
- [src/test/java/com/xebyte/offline/ServiceUtilsAddressTest.java](src/test/java/com/xebyte/offline/ServiceUtilsAddressTest.java)
- [tests/endpoints.json](tests/endpoints.json)
- [tests/integration/test_readonly_endpoints.py](tests/integration/test_readonly_endpoints.py)
- [tests/integration/test_safe_write_endpoints.py](tests/integration/test_safe_write_endpoints.py)
- [tests/performance/test_conformance_in_scope.py](tests/performance/test_conformance_in_scope.py)
- [tests/performance/test_doc_lint.py](tests/performance/test_doc_lint.py)
- [tests/performance/test_worker_exit_reason.py](tests/performance/test_worker_exit_reason.py)
- [tests/test_address_spaces.py](tests/test_address_spaces.py)
- [tests/unit/test_debugger_engine.py](tests/unit/test_debugger_engine.py)
- [tests/unit/test_scyllahide.py](tests/unit/test_scyllahide.py)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used throughout the GhidraMCP codebase. It serves as a reference for onboarding engineers to understand how Model Context Protocol (MCP) abstractions map to Ghidra's internal Java API and the service-oriented architecture of the plugin.

## Core System Terms

### Model Context Protocol (MCP)
A standardized protocol that allows AI models (like Claude) to interact with external tools and data sources. In this codebase, the MCP layer is implemented as a Python bridge that translates MCP JSON-RPC requests into HTTP REST calls understood by the Ghidra plugin [CLAUDE.md:53-55]().

### MCP Bridge
The Python package `bridge_mcp_ghidra` that acts as the intermediary between an AI client and Ghidra [CLAUDE.md:57-58](). It performs dynamic tool registration by fetching a schema from the Ghidra `/mcp/schema` endpoint [CLAUDE.md:57-59](). It manages tool dispatching, validation, and transport [CLAUDE.md:57-59]().

### Service Layer
A collection of specialized Java classes in `com.xebyte.core` that encapsulate Ghidra's business logic. This layer is shared between the GUI Plugin and the Headless Server [CLAUDE.md:59-60]().
*   **Key Classes**: `FunctionService`, `DataTypeService`, `AnalysisService`, `DocumentationHashService`, `ListingService`, `ProgramScriptService`, `EmulationService` [CLAUDE.md:59-60](), [src/main/java/com/xebyte/core/ProgramScriptService.java:41-42]().

### Annotation-Driven Registration
A system where Java methods are marked with `@McpTool` and `@Param` annotations. The `AnnotationScanner` class uses reflection to discover these methods and automatically generate the MCP schema [src/main/java/com/xebyte/GhidraMCPPlugin.java:168-175](), [src/main/java/com/xebyte/core/FunctionService.java:155-158]().

### ProgramProvider
An abstraction used by services to access Ghidra `Program` objects without being tied to a specific UI state.
*   **Implementation**: `FrontEndProgramProvider` (for GUI mode) and `HeadlessProgramProvider` (for headless mode) [src/main/java/com/xebyte/GhidraMCPPlugin.java:65-67](), [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:62-62]().

---

### Diagram: Natural Language to Code Entity Space (Architecture)

This diagram maps high-level system components to their specific implementation classes and files.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["MCP_Protocol"]
        B["Ghidra_Service_Logic"]
        C["Program_Management"]
        D["Headless_Execution"]
    end

    subgraph "Code_Entity_Space"
        A1["python/bridge_mcp_ghidra/"]
        B1["com.xebyte.core.AnalysisService"]
        B2["com.xebyte.core.DataTypeService"]
        C1["com.xebyte.core.ProgramProvider"]
        D1["com.xebyte.headless.GhidraMCPHeadlessServer"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    D --- D1
```
Sources: [CLAUDE.md:53-62](), [src/main/java/com/xebyte/core/AnalysisService.java:48-61](), [src/main/java/com/xebyte/core/ProgramScriptService.java:73-76]().

---

## Reverse Engineering & Analysis Terms

### Normalized Opcode Hash
A hash generated from a function's instructions where absolute addresses (call targets, data refs) are replaced with placeholders like `REL+offset`. This allows for position-independent function matching across different binary versions [README.md:34-35]().
*   **Service**: `DocumentationHashService` [src/main/java/com/xebyte/core/DocumentationHashService.java:1-150]().

### Completeness Scoring (v7.0.0)
A 0-100 metric calculated by the `AnalysisService` using a log-scaled budget system. It rewards quality documentation (names, types, plate comments) while forgiving "structural" (unfixable) deductions like compiler-generated artifacts [README.md:54-56]().
*   **Endpoint**: `/analyze_function_completeness` [tests/endpoints.json:156-166]().

### Tool Consolidation
The v7.0.0 architectural shift where 272 redundant tools were folded into 251 "one-or-many" survivors [CHANGELOG.md:9-15](). For example, `set_plate_comment` was merged into a variadic `set_comment` [CHANGELOG.md:20-22]().

### Hungarian Notation
A naming convention used to encode type information into variable names (e.g., `dw` for DWORD, `p` for pointer). v7.0.0 tools auto-prefix fields with these notations during creation [README.md:31-32](), [CHANGELOG.md:71-73]().

### P-Code Emulation
The ability to execute Ghidra's intermediate representation (P-code) for specific functions with controlled inputs to observe side effects or return values [README.md:25-26](), [tests/endpoints.json:20-21]().
*   **Service**: `EmulationService` [CLAUDE.md:59-60]().

---

## fun-doc Workflow Terms

### ROI (Return on Investment)
A priority metric used by `fun_doc.py` to rank functions for documentation. It is calculated as `fixable points × xref impact` [fun-doc/fun_doc.py:4-6]().

### Worker Manager
A Python class that manages concurrent documentation worker threads (default max 12) and tracks their lifecycle [fun-doc/web.py:130-132]().

### Oracle Health
A monitoring system (`OracleHealthMonitor`) that tracks the status of the D2Debugger oracle, detecting if it is `WEDGED`, `DEAD`, or `IDLE` [fun-doc/web.py:29-30]().

---

## Technical Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JSON Response Contract** | The v7.0.0 requirement that every tool returns structured JSON instead of prose. | [CHANGELOG.md:86-87]() |
| **Headless** | Running Ghidra without a GUI for Docker or CI/CD deployments. | [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:42-50]() |
| **Variadic Tool** | A tool that accepts either a single item or a bulk collection (e.g., `functions="a,b,c"`). | [CHANGELOG.md:28-30]() |
| **TraceRmi** | The framework used for Ghidra-side tracing and debugger integration. | [CLAUDE.md:59-60](), [pom.xml:116-119]() |
| **UDS** | Unix Domain Socket; a transport layer for local MCP bridge communication. | [CLAUDE.md:57-59]() |

---

### Diagram: Documentation Flow to Code Entities

This diagram bridges the conceptual "Documentation Workflow" to the specific service methods and scripts that execute them.

```mermaid
graph LR
    subgraph "Workflow_Concept"
        Step1["1._Identify_Function"]
        Step2["2._Compute_Hash"]
        Step3["3._Check_Completeness"]
        Step4["4._Apply_Docs"]
    end

    subgraph "Code_Entity_(Java/Python)"
        M1["/list_functions"]
        M2["/get_function_hash"]
        M3["/analyze_function_completeness"]
        M4["/apply_function_documentation"]
    end

    subgraph "Service_Class"
        S1["ListingService"]
        S2["DocumentationHashService"]
        S3["AnalysisService"]
        S4["FunctionService"]
    end

    Step1 --> M1 --> S1
    Step2 --> M2 --> S2
    Step3 --> M3 --> S3
    Step4 --> M4 --> S4
```
Sources: [tests/endpoints.json:156-166](), [src/main/java/com/xebyte/core/DataTypeService.java:96-97](), [src/main/java/com/xebyte/core/FunctionService.java:155-156]().

---

## Build & Deployment Terms

### Maven Prereqs
Ghidra JARs (Generic, SoftwareModeling, etc.) must be installed in the local Maven repo for compilation [pom.xml:47-52]().

### Extension ZIP
The final build artifact produced by Maven, containing the plugin JAR and metadata [pom.xml:7-9]().

### Headless JAR
A specialized JAR assembly for running the `GhidraMCPHeadlessServer` without the full Ghidra GUI environment [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:52-54]().

Sources:
* [CLAUDE.md:1-85]()
* [README.md:1-118]()
* [CHANGELOG.md:1-120]()
* [fun-doc/fun_doc.py:1-130]()
* [fun-doc/web.py:1-160]()
* [src/main/java/com/xebyte/GhidraMCPPlugin.java:109-180]()
* [src/main/java/com/xebyte/core/FunctionService.java:49-160]()
* [src/main/java/com/xebyte/headless/GhidraMCPHeadlessServer.java:41-80]()
* [pom.xml:1-130]()
* [tests/endpoints.json:1-250]()
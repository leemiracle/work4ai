<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/re-list · page 3 Symbolic and Concolic Execution · fetched 2026-11-16 -->

# Symbolic and Concolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of symbolic and concolic execution engines categorized within the `re-list` repository [README.md:1-3](). Symbolic execution uses formal mathematical symbols instead of concrete inputs to evaluate programs, exploring multiple execution paths simultaneously. Concolic (concrete + symbolic) execution combines concrete execution runs with symbolic constraint generation to systematically test paths and solve complex path conditions using SMT solvers.

As a parent page, this section summarizes the primary categories of symbolic tooling available in the catalog. For granular technical breakdowns, tool features, and usage specifics, refer to the respective child pages:
- General-Purpose Engines: see [General-Purpose Engines](#3.1)
- Debugger and radare2 Integrations: see [Debugger and radare2 Integrations](#3.2)

Sources: [README.md:1-3]()

---

## General-Purpose Frameworks

General-purpose symbolic execution frameworks provide comprehensive environments to load, analyze, and symbolically execute binaries or intermediate representations across multiple architectures. These frameworks often combine static analysis, concrete execution, and symbolic path exploration into unified APIs. Tools such as **Angr** combine static and dynamic symbolic execution [README.md:7-8](), while others like **haybale** operate directly on LLVM IR to support multiple source languages [README.md:49-50](). Experimental frameworks like **Echo** combine static analysis, symbolic execution, and emulation [README.md:37-38](), and harness-agnostic frameworks like **Deepstate** bridge testing code with multiple symbolic engines [README.md:33-34]().

For details, architecture-specific capabilities, and full listings, see [General-Purpose Engines](#3.1).

```mermaid
graph TD
    A["ReListCatalog"] --> B["GeneralPurposeEngines"]
    B --> C["AngrFramework"]
    B --> D["HaybaleEngine"]
    B --> E["EchoFramework"]
    B --> F["DeepstateHarness"]
    
    C -.->|"implements"| C1["pythonBinaryAnalysis"]
    D -.->|"operatesOn"| D1["LLVMIR"]
    E -.->|"combines"| E1["StaticAndSymbolic"]
    F -.->|"provides"| F1["UnifiedTestAPI"]
```
*Figure 1: Mapping general-purpose symbolic execution tools in natural language to code and framework entities.*

Sources: [README.md:7-8](), [README.md:33-34](), [README.md:37-38](), [README.md:49-50]()

---

## Debugger and radare2 Integrations

Integration with interactive debuggers and analysis platforms allows reverse engineers to perform symbolic execution directly within familiar workflows (such as radare2 or GDB). By leveraging intermediate representations like radare2's ESIL (Evaluable Strings Intermediate Language), tools can evaluate expressions and perform localized symbolic execution on live debugging targets or disassemblies. For instance, **esilsolve** implements a Python-based symbolic execution framework built directly on top of radare2's ESIL engine [README.md:41-42]().

For details on radare2 plugins, GUI integrations, and debugger-assisted symbolic execution, see [Debugger and radare2 Integrations](#3.2).

```mermaid
graph TD
    A["ReListCatalog"] --> B["DebuggerIntegrations"]
    B --> C["esilsolveTool"]
    
    C -.->|"leverages"| C1["Radare2ESIL"]
    C1 --> C2["SymbolicExecution"]
```
*Figure 2: Mapping debugger and analysis platform integrations from conceptual categories to specific repository entities.*

Sources: [README.md:41-42]()

---


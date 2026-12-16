<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/mcp-reversing-dataset · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



The **MCP Reversing Dataset** is a collection of reverse-engineering experiments conducted using the `ida-pro-mcp` server [README.md:1-3](). This repository explores how Model Context Protocol (MCP) clients and AI coding assistants can automate, assist, and document binary analysis workflows within IDA Pro. The dataset captures complete session logs, analysis reports, and solver scripts across multiple target architectures and complexity levels.

For details on individual challenge directories, analysis prompt methodologies, and MCP tool interactions, see the child pages below:
- Repository Layout and Conventions: [Repository Layout and Conventions](#1.1)
- The Analysis Workflow and Prompt Template: [The Analysis Workflow and Prompt Template](#1.2)
- IDA Pro MCP Tooling: [IDA Pro MCP Tooling](#1.3)

```mermaid
graph TD
    A["UserPromptSpace"] -->|Invokes| B["RooCodeClient"]
    B -->|TransmitsMCPRequests| C["ida_pro_mcp_Server"]
    C -->|Manipulates| D["IDAProDatabase"]
    
    subgraph CodeEntitySpace
        C
        D
        E["decompile_function"]
        F["rename_local_variable"]
        G["set_decompiler_comment"]
        H["convert_number"]
    end

    C --> E
    C --> F
    C --> G
    C --> H
```
*Sources: [README.md:1-3]()*

---

## 1.1. Repository Layout and Conventions

The repository organizes experiments into dedicated subfolders under the root directory [README.md:3-4](). Each challenge directory contains the input binary, a semi-structured `README.md` detailing the initial prompt, a comprehensive `report.md` capturing analysis findings, and a `task-history.md` logging the chronological tool execution. To keep the repository lightweight, binary database files (such as IDA Pro `.i64` or Binary Ninja `.bndb` files) are explicitly excluded via `.gitignore` [.gitignore:1-12]().

For deep dive information on directory conventions and file schemas, see [Repository Layout and Conventions](#1.1).

```mermaid
graph TD
    A["RootDirectory"] -->|Contains| B["ChallengeFolder"]
    B -->|Houses| C["README.md"]
    B -->|Houses| D["input_binary"]
    B -->|Houses| E["report.md"]
    B -->|Houses| F["task-history.md"]
    
    subgraph CodeEntitySpace
        G["GitIgnoreRules"]
        H["*.i64"]
        I["*.idb"]
        J["*.bndb"]
    end
    
    G --> H
    G --> I
    G --> J
```
*Sources: [.gitignore:1-12](), [README.md:1-4]()*

---

## 1.2. The Analysis Workflow and Prompt Template

Experiments in this dataset follow a structured prompt methodology executed by AI models like Claude 3.7 Sonnet via Roo. The analysis process starts by enumerating entry points, proceeding to automated decompilation annotation, semantic variable renaming, type recovery, and explicit numerical constant formatting (`convert_number`). The final stage compiles these insights into a structured report artifact.

For comprehensive documentation of the prompt templates and step-by-step execution phases, see [The Analysis Workflow and Prompt Template](#1.2).

```mermaid
graph TD
    A["UserPromptTemplate"] -->|Triggers| B["get_entry_points"]
    B -->|Identifies| C["main"]
    C -->|Calls| D["decompile_function"]
    D -->|Yields| E["DecompiledCode"]
    E -->|RefinedVia| F["rename_local_variable"]
    E -->|RefinedVia| G["set_local_variable_type"]
    E -->|RefinedVia| H["convert_number"]
    
    subgraph CodeEntitySpace
        C
        E
        F
        G
        H
    end
```
*Sources: [README.md:1-4]()*

---

## 1.3. IDA Pro MCP Tooling

The integration relies on the `ida-pro-mcp` server [README.md:1-3](), which exposes a suite of programmatic primitives to interact directly with the IDA Pro kernel and decompiler APIs. These tools allow the automated agent to query metadata, retrieve entry points, inspect decompilation text, apply local variable renames, adjust variable types, insert decompiler comments, and normalize constants.

For a complete reference on available MCP primitives and their usage semantics, see [IDA Pro MCP Tooling](#1.3).

---


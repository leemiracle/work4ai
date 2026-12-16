<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/ViperMonkey · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/__init__.py](vipermonkey/core/__init__.py)
- [vipermonkey/vmonkey.py](vipermonkey/vmonkey.py)

</details>



This document explains the high-level system design and core architectural components of ViperMonkey. It covers the main processing pipeline, core engine structure, and how the various subsystems interact to parse and emulate VBA macros. For detailed information about specific language parsing components, see [VBA Language Implementation](#3). For information about the function emulation subsystem, see [VBA Function Emulation](#4).

## System Overview

ViperMonkey follows a layered architecture that processes Office documents and VBScript files through distinct stages: file parsing, VBA code extraction, AST generation, and dynamic emulation. The system is designed around a central `ViperMonkey` engine class that orchestrates the analysis workflow.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["vmonkey.py<br/>process_file()"]
        API["Programmatic Interface"]
    end
    
    subgraph "File Processing Layer"  
        PARSER["VBA_Parser<br/>(oletools)"]
        EXTRACTOR["Code Extraction<br/>parse_streams()"]
        FILTER["VBA Filtering<br/>filter_vba()"]
    end
    
    subgraph "Core Analysis Engine"
        VM["ViperMonkey<br/>Core Engine"]
        CONTEXT["Context<br/>Execution State"]
        MODULES["Module Management<br/>add_compiled_module()"]
    end
    
    subgraph "Language Processing"
        GRAMMAR["VBA Grammar<br/>module.parseString()"]
        AST["AST Generation"]
        EMULATION["Dynamic Emulation<br/>trace()"]
    end
    
    subgraph "Output Generation"
        ACTIONS["Action Recording"]
        IOCS["IOC Extraction"] 
        REPORTS["JSON Reports"]
    end
    
    CLI --> PARSER
    API --> PARSER
    PARSER --> EXTRACTOR
    EXTRACTOR --> FILTER
    FILTER --> VM
    VM --> CONTEXT
    VM --> MODULES
    MODULES --> GRAMMAR
    GRAMMAR --> AST
    AST --> EMULATION
    EMULATION --> ACTIONS
    EMULATION --> IOCS
    VM --> REPORTS
```

Sources: [vipermonkey/vmonkey.py:379-511](), [vipermonkey/core/__init__.py:215-285]()

## Core Engine Architecture

The `ViperMonkey` class serves as the central orchestrator, managing VBA modules, execution context, and the emulation process. It maintains global state, handles entry point detection, and coordinates between the parsing and emulation subsystems.

```mermaid
graph TB
    subgraph "ViperMonkey Engine"
        VM["ViperMonkey<br/>Main Engine Class"]
        MODULES["modules[]<br/>Parsed VBA Modules"]
        GLOBALS["globals{}<br/>Functions & Variables"]
        EXTERNALS["externals{}<br/>External Function Calls"]
        ACTIONS["actions[]<br/>Recorded Behaviors"]
    end
    
    subgraph "Context Management"
        CTX["Context<br/>Execution Environment"]
        DOCVARS["doc_vars{}<br/>Document Variables"]
        EXCEL["loaded_excel<br/>Spreadsheet Data"]
        META["metadata<br/>Document Properties"]
    end
    
    subgraph "Entry Point Detection"
        AUTO["Auto Entry Points<br/>autoopen, document_open"]
        CALLBACK["Callback Functions<br/>_Activate, _Click, etc"]
        HEURISTIC["Heuristic Detection<br/>Zero-arg Subroutines"]
    end
    
    VM --> MODULES
    VM --> GLOBALS
    VM --> EXTERNALS  
    VM --> ACTIONS
    VM --> CTX
    CTX --> DOCVARS
    CTX --> EXCEL
    CTX --> META
    VM --> AUTO
    VM --> CALLBACK
    VM --> HEURISTIC
```

Sources: [vipermonkey/core/__init__.py:218-268](), [vipermonkey/core/__init__.py:542-737]()

## Processing Pipeline Flow

The analysis pipeline transforms raw Office documents through multiple processing stages, each handled by specialized components that maintain separation of concerns while passing structured data between layers.

```mermaid
flowchart LR
    INPUT["Office Document<br/>or VBScript File"]
    
    subgraph "File Analysis"
        DETECT["File Type Detection<br/>filetype.is_office_file()"]
        OLEPARSE["OLE Parsing<br/>VBA_Parser()"]
        EXTRACT["Macro Extraction<br/>extract_macros()"]
    end
    
    subgraph "Code Processing"
        COLLAPSE["Line Collapse<br/>vba_collapse_long_lines()"]
        FILTER["Code Filtering<br/>filter_vba()"]
        PARSE["Grammar Parsing<br/>module.parseString()"]
    end
    
    subgraph "Engine Setup"
        CREATE["Engine Creation<br/>ViperMonkey()"]
        ADDMOD["Module Addition<br/>add_compiled_module()"]
        SETUP["Context Setup<br/>Context()"]
    end
    
    subgraph "Emulation"
        ENTRY["Entry Point Detection<br/>entry_points[]"]
        TRACE["Dynamic Tracing<br/>trace()"]
        EVAL["Code Evaluation<br/>eval()"]
    end
    
    subgraph "Results"
        ACTIONS["Action Recording<br/>report_action()"]
        IOCS["IOC Collection<br/>intermediate_iocs"]
        OUTPUT["Report Generation<br/>dump_actions()"]
    end
    
    INPUT --> DETECT
    DETECT --> OLEPARSE
    OLEPARSE --> EXTRACT
    EXTRACT --> COLLAPSE
    COLLAPSE --> FILTER
    FILTER --> PARSE
    PARSE --> CREATE
    CREATE --> ADDMOD
    ADDMOD --> SETUP
    SETUP --> ENTRY
    ENTRY --> TRACE
    TRACE --> EVAL
    EVAL --> ACTIONS
    EVAL --> IOCS
    ACTIONS --> OUTPUT
    IOCS --> OUTPUT
```

Sources: [vipermonkey/vmonkey.py:746-937](), [vipermonkey/vmonkey.py:314-339]()

## Module and Context Management

The system manages VBA code organization through a module-based architecture where each parsed VBA module contains functions, subroutines, and global variables that are registered in the engine's global namespace.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Module` | Container for parsed VBA code | `subs{}`, `functions{}`, `global_vars{}` |
| `Context` | Runtime execution environment | `globals{}`, `locals{}`, `report_action()` |
| `ViperMonkey.globals` | Global symbol table | Function and variable resolution |
| `ViperMonkey.externals` | External function registry | DLL function tracking |

The `add_compiled_module()` method integrates parsed modules into the engine by:

1. Registering all subroutines in `globals` dictionary with both original and lowercase keys
2. Registering all functions similarly for case-insensitive lookup  
3. Storing global variables with type information when available
4. Managing external function aliases and true names

Sources: [vipermonkey/core/__init__.py:319-361](), [vipermonkey/core/__init__.py:549-667]()

## Entry Point Detection and Emulation

ViperMonkey uses a multi-tiered approach to identify and execute VBA code entry points, progressing from well-known entry points to heuristic detection when standard methods fail.

```mermaid
graph TD
    START["Start Emulation<br/>trace()"]
    
    subgraph "Tier 1: Loose Statements"
        LOOSE["Execute Module-level Code<br/>module.eval()"]
    end
    
    subgraph "Tier 2: Standard Entry Points"
        AUTO["Standard Auto Functions<br/>autoopen, document_open, etc."]
        CHECK1["Check globals[entry_point]"]
        EXEC1["Execute if Found"]
    end
    
    subgraph "Tier 3: Callback Functions" 
        CALLBACK["Scan for Callback Suffixes<br/>_Activate, _Click, _Change, etc."]
        CHECK2["Check Function Type<br/>isinstance(item, Function|Sub)"]
        EXEC2["Execute Callback"]
    end
    
    subgraph "Tier 4: Heuristic Detection"
        HEURISTIC["Find Zero-Argument Subs<br/>len(item.params) == 0"]
        EXEC3["Execute as Entry Point"]
    end
    
    START --> LOOSE
    LOOSE --> AUTO
    AUTO --> CHECK1
    CHECK1 --> EXEC1
    EXEC1 --> CALLBACK
    CALLBACK --> CHECK2
    CHECK2 --> EXEC2
    EXEC2 --> HEURISTIC
    HEURISTIC --> EXEC3
```

The engine maintains a predefined list of standard entry points in `self.entry_points` and callback suffixes in `self.callback_suffixes`, enabling comprehensive coverage of VBA execution triggers across different Office applications.

Sources: [vipermonkey/core/__init__.py:262-307](), [vipermonkey/core/__init__.py:676-737]()

---


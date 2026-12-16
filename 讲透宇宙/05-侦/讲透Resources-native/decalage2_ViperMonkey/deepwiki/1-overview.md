<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/ViperMonkey · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vipermonkey/core/__init__.py](vipermonkey/core/__init__.py)

</details>



This document provides a technical overview of ViperMonkey, a specialized VBA emulation engine for analyzing and deobfuscating malicious VBA macros in Microsoft Office documents. ViperMonkey parses VBA code, emulates its execution, and extracts indicators of compromise (IOCs) and malicious behaviors for malware analysis purposes.

For installation and basic usage instructions, see [Installation and Setup](#1.1) and [Basic Usage](#1.2). For detailed information about the core processing pipeline, see [Processing Pipeline](#2.1). For VBA language implementation details, see [VBA Language Implementation](#3).

## System Architecture

ViperMonkey follows a layered architecture with distinct processing phases and specialized components for different aspects of VBA analysis.

### High-Level Component Architecture

```mermaid
graph TB
    CLI[vmonkey.py<br/>"Command Line Interface"]
    VIPER[ViperMonkey<br/>"Main Engine Class"]
    
    subgraph "Data Extraction Layer"
        OLE[read_ole_fields.py<br/>"OLE Field Extraction"]
        EXCEL[excel.py<br/>"Excel Processing"]
        META[meta.py<br/>"Document Metadata"]
    end
    
    subgraph "Code Processing Layer"  
        STRIP[strip_lines.py<br/>"Code Preprocessing"]
        STMT[statements.py<br/>"VBA Statement Parser"]
        EXPR[expressions.py<br/>"Expression Evaluator"]
    end
    
    subgraph "Execution Engine"
        CONTEXT[vba_context.py<br/>"Context Manager"]
        VBAOBJ[vba_object.py<br/>"Core Evaluator"]
        LIB[vba_library.py<br/>"VBA Function Library"]
    end
    
    subgraph "Support Systems"
        MODULES[modules.py<br/>"Module Structure"]
        PROC[procedures.py<br/>"Sub/Function Handling"]
        UTILS[utils.py<br/>"Utilities"]
    end
    
    CLI --> VIPER
    VIPER --> OLE
    VIPER --> EXCEL
    VIPER --> META
    OLE --> STRIP
    EXCEL --> STRIP
    STRIP --> STMT
    STRIP --> EXPR
    STMT --> CONTEXT
    EXPR --> CONTEXT
    CONTEXT --> VBAOBJ
    VBAOBJ --> LIB
    MODULES --> VIPER
    PROC --> CONTEXT
    UTILS --> VIPER
```

**Sources:** [vipermonkey/core/__init__.py:1-798](), [README.md:1-324]()

### Main Processing Pipeline

```mermaid
flowchart TD
    INPUT[/"Office Document or VBA File"/]
    DETECT[filetype.is_office_file<br/>"File Type Detection"]
    
    subgraph "Data Extraction"
        OLEEXT[read_ole_fields.pull_urls_office97<br/>"OLE Field Extraction"]
        EXCELEXT[excel.pull_cells_workbook<br/>"Excel Cell Extraction"]  
        METAEXT[FakeMeta<br/>"Metadata Processing"]
    end
    
    subgraph "Code Processing"
        PREPROCESS[vba_collapse_long_lines<br/>"Line Normalization"]
        PARSE[module.parseString<br/>"VBA Grammar Parsing"]
        COMPILE[ViperMonkey.add_compiled_module<br/>"Module Compilation"]
    end
    
    subgraph "Execution"
        SETUPCTX[Context.__init__<br/>"Context Initialization"]
        TRACE[ViperMonkey.trace<br/>"Emulation Engine"]
        ENTRYPTS["Entry Point Detection<br/>AutoOpen, Document_Open, etc."]
    end
    
    subgraph "Output Generation"
        ACTIONS[/"Actions & IOCs"/]
        FILES[/"Dropped Files"/]  
        REPORTS[/"JSON Reports"/]
    end
    
    INPUT --> DETECT
    DETECT --> OLEEXT
    DETECT --> EXCELEXT
    DETECT --> METAEXT
    
    OLEEXT --> PREPROCESS
    EXCELEXT --> PREPROCESS
    METAEXT --> PREPROCESS
    
    PREPROCESS --> PARSE
    PARSE --> COMPILE
    COMPILE --> SETUPCTX
    SETUPCTX --> TRACE
    TRACE --> ENTRYPTS
    
    ENTRYPTS --> ACTIONS
    ENTRYPTS --> FILES
    ENTRYPTS --> REPORTS
```

**Sources:** [vipermonkey/core/__init__.py:218-379](), [vipermonkey/core/__init__.py:542-737]()

## Core Engine Components

### ViperMonkey Main Engine

The `ViperMonkey` class serves as the primary orchestrator, managing the complete analysis workflow from file input to result generation.

| Component | File | Primary Responsibilities |
|-----------|------|-------------------------|
| `ViperMonkey` | `vipermonkey/core/__init__.py` | Main engine coordination, module management, entry point detection |
| `trace()` | `vipermonkey/core/__init__.py:542-737` | Execution orchestration, context setup, entry point emulation |
| `add_module()` | `vipermonkey/core/__init__.py:362-379` | VBA code parsing and module compilation |
| `eval()` | `vipermonkey/core/__init__.py:738-755` | Single expression evaluation |

**Sources:** [vipermonkey/core/__init__.py:215-798]()

### Entry Point Detection System

ViperMonkey automatically identifies and executes VBA entry points through multiple detection mechanisms:

```mermaid
graph TD
    TRACE[ViperMonkey.trace]
    
    subgraph "Standard Entry Points"
        AUTO[/"autoopen, document_open<br/>autoclose, document_close<br/>auto_open, autoexec"/]
        WORK[/"workbook_open, workbook_activate<br/>workbook_close, main"/]
    end
    
    subgraph "Callback Entry Points" 
        CALLBACKS[/"_Activate, _Calculate, _Change<br/>_Click, _Initialize<br/>_BeforeNavigate2, etc."/]
    end
    
    subgraph "Heuristic Entry Points"
        ZEROSUB[/"Zero-argument Subroutines"/]
    end
    
    TRACE --> AUTO
    TRACE --> WORK  
    TRACE --> CALLBACKS
    TRACE --> ZEROSUB
    
    AUTO --> EXEC[Context.eval<br/>"Execute Entry Point"]
    WORK --> EXEC
    CALLBACKS --> EXEC
    ZEROSUB --> EXEC
```

**Sources:** [vipermonkey/core/__init__.py:262-268](), [vipermonkey/core/__init__.py:273-307](), [vipermonkey/core/__init__.py:677-737]()

### File Type and Data Extraction

ViperMonkey supports multiple input formats with specialized extraction mechanisms:

| File Type | Detection Method | Extraction Components |
|-----------|------------------|----------------------|
| Office Documents | `filetype.is_office_file()` | `read_ole_fields.py`, OLE processing |
| Excel Files | File extension + format detection | `excel.py`, cell data extraction |
| VBScript Files | Non-Office file detection | Direct VBA parsing |

The engine automatically configures line endings and library constants based on file type:
- Office files use `\n` (olevba standard)  
- VBScript files use `\r\n` and set `vba_library.VBA_LIBRARY['vbCrLf'] = '\r\n'`

**Sources:** [vipermonkey/core/__init__.py:232-249](), [vipermonkey/core/__init__.py:144-179](), [vipermonkey/core/__init__.py:181-211]()

### Module and Global Management

The engine maintains comprehensive state for VBA modules, functions, and variables:

```mermaid
graph LR
    MODULE[Module<br/>"Parsed VBA Module"]
    
    subgraph "Global Storage"
        GLOBALS[ViperMonkey.globals<br/>"Functions & Variables"]
        EXTERNALS[ViperMonkey.externals<br/>"External Functions"] 
        DOCVARS[ViperMonkey.doc_vars<br/>"Document Variables"]
    end
    
    MODULE --> SUBS[m.subs<br/>"Subroutines"]
    MODULE --> FUNCS[m.functions<br/>"Functions"]
    MODULE --> EXTFUNCS[m.external_functions<br/>"External Functions"]
    MODULE --> VARS[m.global_vars<br/>"Global Variables"]
    
    SUBS --> GLOBALS
    FUNCS --> GLOBALS
    EXTFUNCS --> EXTERNALS
    VARS --> GLOBALS
    DOCVARS --> GLOBALS
```

**Sources:** [vipermonkey/core/__init__.py:319-361](), [vipermonkey/core/__init__.py:224-257]()

## Analysis Capabilities

### IOC and Artifact Extraction

ViperMonkey extracts multiple categories of security-relevant information:

| Artifact Type | Extraction Method | Storage Location |
|---------------|-------------------|------------------|
| URLs | `read_ole_fields.pull_urls_office97()` | Intermediate IOCs |
| Excel URLs | `pull_urls_excel_sheets()` | Intermediate IOCs |
| Base64 Data | `pull_b64_excel_sheets()` | Intermediate IOCs |
| Dropped Files | Emulation file operations | `{filename}_artifacts/` |
| Shell Code | Process injection detection | Intermediate IOCs |

### Document Content Integration

The engine populates execution context with document content accessible to VBA code:

- Document text: `ActiveDocument.Content.Text`, `ThisDocument.Range.Text`
- Document structure: `ActiveDocument.Paragraphs`, `ActiveDocument.Words`  
- Document metadata: `ActiveDocument.Comments`, character counts
- Excel data: Cell values, worksheet integration

**Sources:** [vipermonkey/core/__init__.py:559-646](), [vipermonkey/core/__init__.py:648-660]()

### External Function Fingerprinting

ViperMonkey analyzes called external functions for malware classification through the `_get_external_funcs()` method, which:

1. Identifies all function calls via `function_call_visitor`
2. Catalogs local function definitions via `function_defn_visitor`
3. Tracks variable definitions via `var_defn_visitor`
4. Resolves function imports via `function_import_visitor`
5. Filters local functions/variables to isolate external calls

**Sources:** [vipermonkey/core/__init__.py:504-540]()

---


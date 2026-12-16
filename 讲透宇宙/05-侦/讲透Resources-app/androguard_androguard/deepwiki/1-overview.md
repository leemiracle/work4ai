<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [androguard/__init__.py](androguard/__init__.py)
- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_callgraph.py](tests/test_callgraph.py)

</details>



Androguard is a comprehensive Python framework for analyzing Android applications. It provides tools and libraries for static and dynamic analysis of APK, DEX, and ODEX files, enabling security researchers, app developers, and reverse engineers to examine Android apps for understanding their behavior, security vulnerabilities, or potentially malicious code.

Androguard is distributed as a Python package, supporting installation via `pip` or `Poetry`, and provides both a library for programmatic use and a suite of command-line tools.

Sources: [README.md:33-43](), [setup.py:8-15](), [androguard/__init__.py:4-4](), [pyproject.toml:1-8]()

## System Architecture

Androguard is organized into several major subsystems that work together to analyze Android applications. The core engine handles the parsing of binary formats, which are then consumed by the analysis engine to resolve cross-references and build higher-level abstractions.

### Code-to-Entity Mapping: Core Subsystems
The following diagram maps high-level analysis tasks to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Format Parsing (Natural Language Space)"
        APK_F["APK Analysis"]
        DEX_F["DEX/Bytecode Analysis"]
        AXML_F["Binary XML Analysis"]
        ARSC_F["Resource Table Analysis"]
    end

    subgraph "Implementation (Code Entity Space)"
        APK_C["androguard.core.apk.APK"]
        DEX_C["androguard.core.dex.DEX"]
        AXML_C["androguard.core.axml.AXMLPrinter"]
        ARSC_C["androguard.core.axml.ARSCParser"]
        
        APK_F --- APK_C
        DEX_F --- DEX_C
        AXML_F --- AXML_C
        ARSC_F --- ARSC_C
    end

    subgraph "Logic & Storage"
        Analysis["androguard.core.analysis.analysis.Analysis"]
        Session["androguard.session.Session"]
        DAD["androguard.decompiler.decompiler.DecompilerDAD"]
    end

    APK_C --> Analysis
    DEX_C --> Analysis
    Analysis --> Session
    DEX_C --> DAD
```

Sources: [androguard/cli/main.py:16-22](), [androguard/decompiler/decompiler.py:38-40](), [androguard/session.py:12-21](), [setup.py:12-12]()

## Analysis Workflow

The following diagram illustrates the typical workflow when analyzing an Android application with Androguard, from file identification to cross-reference (XREF) generation and call graph construction.

```mermaid
flowchart TD
    subgraph "Entry Points"
        MA["AnalyzeAPK() / AnalyzeDex()\n(androguard.misc)"]
        CLI["androguard cli\n(androguard.cli.cli:entry_point)"]
    end
    
    subgraph "File Identification"
        IA["is_android_raw()\n(androguard.core.androconf)"]
    end

    subgraph "Object Lifecycle"
        APK_O["APK Object"]
        DEX_O["DEX Object"]
        AN_O["Analysis Object"]
    end
    
    MA --> IA
    CLI --> IA
    
    IA -- "If APK" --> APK_O
    IA -- "If DEX" --> DEX_O
    
    APK_O -- "get_all_dex()" --> DEX_O
    DEX_O --> AN_O
    
    AN_O -- "create_xref()" --> XREF["XREF Resolution"]
    AN_O -- "get_call_graph()" --> CG["Call Graph (networkx)"]
```

Sources: [androguard/core/androconf.py:134-163](), [androguard/cli/cli.py:36-41](), [androguard/cli/main.py:110-123](), [tests/test_callgraph.py:30-35]()

## Core Components

### Configuration and Environment
Global settings, such as temporary directories, default API levels, and terminal color schemes, are managed by the `Configuration` singleton.
- `CONF`: A singleton instance of `Configuration` defined in `androguard.core.androconf`.
- `is_android_raw(raw)`: A utility to identify file types (APK, DEX, AXML, ARSC, DEY) based on magic numbers.

Sources: [androguard/core/androconf.py:49-116](), [androguard/core/androconf.py:134-163]()

### API-Specific Resources
Androguard includes bundled resources for mapping Android API calls to required permissions, which are critical for static analysis.
- `load_permissions(apilevel)`: Loads AOSP permission definitions from JSON files stored in `androguard.core.api_specific_resources`.
- `load_permission_mappings(apilevel)`: Loads the mapping between method signatures and permissions to identify which API calls trigger specific permission requirements.

Sources: [androguard/core/api_specific_resources/__init__.py:13-33](), [androguard/core/api_specific_resources/__init__.py:89-98](), [setup.py:16-22]()

### Decompilation
The **DAD** (DAD is A Decompiler) engine provides the ability to transform DEX bytecode back into human-readable Java or an Abstract Syntax Tree (AST).
- `DecompilerDAD`: A wrapper class that interfaces with `DvClass` and `DvMethod` to perform the decompilation process.
- `get_source_method(m)`: Generates Java source for a specific `MethodAnalysis` object.
- `get_ast_method(m)`: Generates a JSON-serializable AST for a method.
- `display_source(m)`: Prints syntax-highlighted Java source to the terminal using `pygments`.

Sources: [androguard/decompiler/decompiler.py:38-72]()

## System Requirements and Dependencies

Androguard requires **Python >= 3.9**. Key dependencies are managed via `pyproject.toml` and `requirements.txt`.

| Dependency | Purpose | Code Reference |
| :--- | :--- | :--- |
| `lxml` | Parsing and generating Android XML (AXML) | `pyproject.toml:15` |
| `networkx` | Constructing and analyzing Call Graphs | `pyproject.toml:25` |
| `dataset` | SQLite persistence for `Session` objects | `pyproject.toml:22` |
| `pygments` | Syntax highlighting for decompiled output | `androguard/decompiler/decompiler.py:30-33` |
| `apkInspector` | Advanced APK structure analysis | `pyproject.toml:24` |
| `cryptography` | Signature verification (v1, v2, v3) | `pyproject.toml:27` |
| `colorama` | Cross-platform terminal coloring | `androguard/core/androconf.py:19-23` |
| `click` | Command-line interface framework | `pyproject.toml:18` |

Sources: [pyproject.toml:12-27](), [setup.py:27-27](), [androguard/core/androconf.py:49-85](), [requirements.txt:1-14]()

## Command Line Interface
The CLI is the primary entry point for users, implemented using the `click` library. The main dispatcher is `androguard.cli.cli:entry_point`.

Available commands include:
- `axml`: Parse and decode binary XML files (e.g., `AndroidManifest.xml`).
- `arsc`: Decode resource tables (`resources.arsc`) and resolve resource IDs.
- `decompile`: Run the DAD decompiler or other supported third-party decompilers.
- `analyze`: Open an interactive IPython shell for ad-hoc analysis of Android files.
- `sign`: Extract and verify APK signature information.
- `cg`: Generate call graphs in various formats (GML, GEXF, GraphML).

Sources: [androguard/cli/cli.py:27-167](), [androguard/cli/main.py:26-64](), [setup.py:23-25](), [pyproject.toml:36-37]()

---


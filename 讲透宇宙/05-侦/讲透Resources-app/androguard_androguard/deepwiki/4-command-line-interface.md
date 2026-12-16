<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/session.py](androguard/session.py)
- [requirements.txt](requirements.txt)
- [tests/test_callgraph.py](tests/test_callgraph.py)

</details>



This page documents the command-line interface (CLI) tools provided by Androguard, explaining their purpose, implementation, and usage. The Androguard CLI provides a comprehensive set of tools for Android application analysis from the command line, covering static analysis, decompilation, signature verification, and dynamic analysis capabilities.

## Overview

The Androguard CLI is built using the `click` library [requirements.txt:5-5](), providing a unified entry point for various analysis tasks. The main entry point is defined in `androguard/cli/cli.py`, which uses a command group to dispatch to specific subcommands [androguard/cli/cli.py:27-36]().

### Global Configuration and Logging
The CLI entry point initializes global logging via `loguru` [androguard/cli/cli.py:41-41]() and manages verbosity levels [androguard/cli/cli.py:37-40](). Global configuration settings, such as temporary directories and color output for the terminal, are managed by the `Configuration` singleton in `androconf.py`.

### CLI Component Architecture

The following diagram maps the CLI commands to their respective implementation functions and core classes.

**CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entry Point (androguard/cli/cli.py)"
        EP["entry_point()"]
    end

    subgraph "Subcommand Dispatchers (androguard/cli/cli.py)"
        EP --> axml_cmd["axml()"]
        EP --> arsc_cmd["arsc()"]
        EP --> dec_cmd["decompile()"]
        EP --> analyze_cmd["analyze()"]
    end

    subgraph "Main Logic (androguard/cli/main.py)"
        axml_cmd --> axml_main["androaxml_main()"]
        arsc_cmd --> arsc_main["androarsc_main()"]
        dec_cmd --> export_apps["export_apps_to_format()"]
        analyze_cmd --> analyze_main["androlyze_main()"]
    end

    subgraph "Core Classes (Code Entity Space)"
        axml_main --> AXMLPrinter["AXMLPrinter (androguard/core/axml.py)"]
        arsc_main --> ARSCParser["ARSCParser (androguard/core/axml.py)"]
        export_apps --> DecompilerDAD["DecompilerDAD (androguard/decompiler/decompiler.py)"]
        analyze_main --> Session["Session (androguard/session.py)"]
    end
```
Sources: [androguard/cli/cli.py:27-156](), [androguard/cli/main.py:26-125](), [androguard/session.py:13-29]()

## Static Analysis Commands

Static analysis subcommands allow for rapid inspection of Android binary formats without entering an interactive environment. For details, see [Static Analysis Commands](#4.1).

### `axml` - Binary XML Parser
Decodes Android binary XML files (AXML). It can extract `AndroidManifest.xml` directly from an APK or process standalone `.xml` files [androguard/cli/main.py:30-48]().
*   **Implementation**: Uses `AXMLPrinter` to convert binary chunks into an `lxml` object [androguard/cli/main.py:43-47]().
*   **Output**: Supports syntax-highlighted terminal output using `pygments` [androguard/cli/main.py:58-63]().

### `arsc` - Resource Table Parser
Decodes `resources.arsc` files to resolve resource IDs, list packages, or extract specific locales/types [androguard/cli/cli.py:156-167]().
*   **Resource Resolution**: The `--id` option uses `ARSCParser.get_resource_xml_name` and `get_resolved_res_configs` to map hex IDs to their string values and configurations [androguard/cli/cli.py:224-234]().
*   **Data Flow**: Identifies file type (APK or ARSC) via `androconf.is_android()` [androguard/cli/cli.py:193-194]() and instantiates `ARSCParser` [androguard/cli/cli.py:202-202]().

### `decompile` - Code Export
Batch decompiles APK classes and methods into a specified directory structure [androguard/cli/main.py:110-118]().
*   **Decompiler Selection**: Supports multiple backends including the internal `DecompilerDAD`, `dex2jad`, and `fernflower` [androguard/cli/main.py:157-192]().
*   **Filtering**: Allows regex-based filtering of methods to dump via the `--limit` option.

Sources: [androguard/cli/cli.py:44-247](), [androguard/cli/main.py:26-204](), [androguard/core/axml.py:19-19]()

## Interactive Analysis (`analyze`)

The `analyze` command provides an ad-hoc analysis environment by dropping the user into an interactive IPython shell [androguard/cli/cli.py:429-447]().

### Session Integration
The CLI uses the `Session` class to maintain state across multiple files and support persistence [androguard/session.py:13-23](). When a file is loaded, the environment automatically populates variables for the `APK`, `DEX`, and `Analysis` objects [androguard/session.py:127-164]().

**Data Flow: Interactive Session Initialization**
```mermaid
sequenceDiagram
    participant U as User
    participant CLI as cli.py:analyze()
    participant M as main.py:androlyze_main()
    participant S as Session
    participant IP as IPython Shell

    U->>CLI: androguard analyze app.apk
    CLI->>M: androlyze_main(input_file)
    M->>S: s = Session()
    M->>S: s.addAPK(input_file)
    S->>S: dx = Analysis()
    S->>S: dx.create_xref()
    M->>IP: start_ipython(user_ns={'a': apk, 'd': dex, 'dx': dx})
    IP-->>U: Interactive Prompt
```
Sources: [androguard/session.py:13-50](), [androguard/session.py:127-164](), [androguard/misc.py:31-80]()

## Call Graph Generation (`cg`)

The `cg` command generates method-level call graphs using `networkx` [androguard/cli/cli.py:9-9]().

### Features
*   **Filtering**: Can filter nodes by class name, method name, or descriptor using regex [tests/test_callgraph.py:53-83]().
*   **Node Types**: Distinguishes between internal methods and `ExternalMethod` stubs [tests/test_callgraph.py:4-4](), [tests/test_callgraph.py:20-24]().
*   **Formats**: Exports to GML, GEXF, GraphML, and Pajek.

Sources: [tests/test_callgraph.py:16-51](), [androguard/cli/main.py:120-120]()

## Dynamic Analysis and Disassembly

Dynamic commands interface with Frida for live instrumentation. For details, see [Dynamic Analysis Commands](#4.2).

### `trace` and `dtrace`
Provides Frida-based instrumentation. `trace` pushes and starts an APK, while `dtrace` attaches to an existing package.
*   **Pentest Integration**: Uses the `DynamicUI` class to manage terminal interaction during a tracing session [androguard/cli/main.py:22-22]().

### `disassemble`
Displays Dalvik bytecode instructions.
*   **Implementation**: Utilizes `get_bytecodes_method` to fetch raw instruction streams for specific methods [androguard/cli/main.py:20-20]().

### `sign`
Verifies APK signatures (v1, v2, v3) and extracts certificate fingerprints. It uses `calculate_fingerprint` for MD5/SHA hashes [androguard/util.py:23-23]().

Sources: [androguard/cli/cli.py:22-22](), [androguard/cli/main.py:20-23](), [androguard/util.py:23-23]()

---


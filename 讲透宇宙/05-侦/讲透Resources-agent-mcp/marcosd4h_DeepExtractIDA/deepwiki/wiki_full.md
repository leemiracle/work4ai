# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



DeepExtract is an IDA Pro 9.x plugin designed to extract comprehensive structural context from compiled Portable Executable (PE) binaries into structured SQLite databases and AI-ready C++ and assembly artifacts [README.md:1-9, ida-plugin.json:3-16]. By translating binary analysis into formats consumable by AI coding agents (such as Claude Code, Codex, and Cursor) and automated pipelines, DeepExtract bridges the gap between compiled code and modern developer tooling [README.md:1-10, ida-plugin.json:16-54].

The plugin is defined by its manifest metadata [ida-plugin.json:1-12] and operates via an automated extraction pipeline that parses binary headers, disassembles code, invokes the Hex-Rays decompiler, and extracts advanced metrics like cross-references, control flow structures, loops, vtables, and dangerous API calls [README.md:13-42, README.md:81-103].

## High-Level Architecture

The DeepExtract architecture coordinates binary loading, extraction, and artifact generation across interactive GUI sessions and automated headless pipelines [README.md:7-42].

```mermaid
graph TD
    PEBinary["PE Binary (.exe/.dll/.sys)"] --> IDACore["IDA Pro 9.x Analysis Engine"]
    IDACore --> PluginEntry["main.py (PLUGIN_ENTRY)"]
    PluginEntry --> Pipeline["pe_context_extractor.py"]
    Pipeline --> StorageLayer["SQLite Database"]
    Pipeline --> Artifacts["cpp_generator.py & asm_generator.py"]
```
Sources: `README.md:13-28`, `ida-plugin.json:3-6`

## Core Subsystems and Child Pages

DeepExtract's functionality is organized into modular subsystems. As a parent overview, this page introduces the primary modules and points to their respective child pages for detailed specifications:

- **[Getting Started & Installation](#1.1)**: Covers IDA Pro version requirements (v9.0–v9.3), plugin installation via `ida-plugin.json`, bundled dependencies such as `pefile`, and plugin menu integration [ida-plugin.json:7-15, ida-plugin.json:55-55].
- **[Execution Modes: GUI vs Headless](#1.2)**: Details the entry point arbitration in `main.py`, handling interactive dialogs inside the IDA GUI versus automated command-line execution using `-S` flags [README.md:52-58, ida-plugin.json:5-5].
- **[Configuration and CLI Flags](#1.3)**: Explains the analysis configuration data structures, argument parsing, feature toggles, and logging utilities used to control pipeline behavior.

## System-to-Code Mapping

To assist with code navigation, the following diagram maps conceptual system boundaries to their corresponding implementation files:

```mermaid
graph LR
    ConceptManifest["Plugin Manifest & Metadata"] --> CodeManifest["ida-plugin.json"]
    ConceptEntry["Plugin Entry Point"] --> CodeEntry["main.py"]
    ConceptPipeline["Extraction Orchestrator"] --> CodePipeline["pe_context_extractor.py"]
    ConceptCodeOutput["C++ & ASM Generation"] --> CodeGen["cpp_generator.py & asm_generator.py"]
```
Sources: `README.md:1-42`, `ida-plugin.json:1-65`

For further details on specific pipeline phases, database schemas, output generators, and batch automation workflows, consult the respective child pages and reference sections.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deep_extract/deps/pefile.py](deep_extract/deps/pefile.py)
- [ida-plugin.json](ida-plugin.json)

</details>



## Purpose and Scope

This section covers the system requirements, installation workflows, plugin manifest configuration (`ida-plugin.json`), bundled dependencies (`pefile`), and user interface entry points (hotkeys and menus) for the **DeepExtract** IDA Pro plugin. It details how IDA Pro discovers, loads, and initializes the plugin module for both interactive analysis and headless batch operations.

Sources: `README.md:1-103`, `ida-plugin.json:1-65`, `deep_extract/deps/pefile.py:1-40`

---

## IDA Pro Version Requirements & Platform Support

DeepExtract is designed specifically for **IDA Pro 9.x** environments running on Windows x86_64 architecture. The target constraints and compatibility matrices are formally declared in the plugin manifest.

- **Supported IDA Pro Versions:** `9.0`, `9.1`, `9.2`, `9.3` [ida-plugin.json:7-12]()
- **Supported Platforms:** `windows-x86_64` [ida-plugin.json:13-15]()
- **Python Runtime:** IDA Pro's internal Python 3.x embedding.

Sources: `ida-plugin.json:1-15`

---

## Plugin Manifest (`ida-plugin.json`)

The plugin manifest (`ida-plugin.json`) resides at the root of the plugin directory and provides IDA Pro's plugin manager with structural metadata, version requirements, entry point references, and categorization tags [ida-plugin.json:1-65]().

```json
{
  "IDAMetadataDescriptorVersion": 1,
  "plugin": {
    "name": "DeepExtract",
    "entryPoint": "main.py",
    "version": "0.9.14",
    "idaVersions": ["9.0", "9.1", "9.2", "9.3"],
    "platforms": ["windows-x86_64"]
  }
}
```

The descriptor defines the root entry point as `main.py` [ida-plugin.json:5](), which IDA invokes during initialization. It also registers descriptive metadata, licensing (`MIT`), and keyword classifications used by plugin managers [ida-plugin.json:16-54]().

```mermaid
graph TD
    Title["Plugin Discovery and Registration Flow"]
    IDAPluginLoader["IDA_Pro_Plugin_Loader"] -->|reads| Manifest["ida-plugin.json"]
    Manifest -->|specifies entryPoint| MainPy["main.py"]
    MainPy -->|initializes| PluginEntry["PLUGIN_ENTRY"]
```
Sources: `ida-plugin.json:1-65`

---

## Installation Methods

DeepExtract can be installed via automated CLI tooling or through manual directory placement within the IDA Pro user directory structure.

### 1. Automated Installation (hcli)
For environments utilizing the Hex-Rays / hcli plugin management utility, installation is executed via the package registry command [README.md:59-63]():
```bash
hcli plugin install DeepExtract
```

### 2. Manual Installation
1. Locate your local IDA Pro user plugin directory (typically `%APPDATA%\Hex-Rays\IDA Pro\plugins` or the global `plugins` folder inside the IDA installation directory).
2. Copy the `DeepExtract` repository contents—including `main.py`, `ida-plugin.json`, and the `deep_extract/` package—directly into the plugins directory.
3. Ensure that bundled vendor dependencies like `pefile` are present inside `deep_extract/deps/` [deep_extract/deps/pefile.py:1-22]().

Sources: `README.md:57-78`, `ida-plugin.json:1-65`

---

## Bundled Dependencies (`pefile`)

To ensure deterministic PE parsing without requiring external pip installations within IDA's restricted Python runtime, DeepExtract bundles a robust copy of Ero Carrera's `pefile` library located at `deep_extract/deps/pefile.py` [deep_extract/deps/pefile.py:1-40]().

- **Version:** `2024.8.26` [deep_extract/deps/pefile.py:20]()
- **Functionality:** Provides low-level parsing of DOS headers, NT headers, sections, data directories, import/export tables, and security characteristics.
- **Safety Limits:** Configures strict internal caps such as `MAX_STRING_LENGTH` (1MB), `MAX_IMPORT_SYMBOLS` (0x2000), and `MAX_SECTIONS` (0x800) to prevent memory exhaustion or infinite loops when parsing malformed or obfuscated binaries [deep_extract/deps/pefile.py:87-113]().

```mermaid
graph TD
    Title["Dependency Architecture & PE Parsing"]
    Pipeline["Pipeline_Orchestrator"] -->|imports| PefileModule["deep_extract/deps/pefile.py"]
    PefileModule -->|parses| PEHeaders["PE_Headers_and_Sections"]
    PefileModule -->|uses| OrdLookup["ordlookup.py"]
```
Sources: `deep_extract/deps/pefile.py:1-113`

---

## Hotkey and Menu Usage

When operated interactively within the IDA Pro GUI, DeepExtract registers menu items and hotkeys to trigger single-binary analysis dialogs.

- **Menu Path:** `Edit > Plugins > DeepExtract` [README.md:77]()
- **Default Hotkey:** `Ctrl-Shift-E` [README.md:77]()

```mermaid
graph TD
    Title["User Interaction and Execution Routing"]
    UserAction["User_Action_Ctrl_Shift_E"] -->|triggers| IDAMenu["IDA_UI_Hook"]
    IDAMenu -->|invokes| MainPyEntryPoint["main.py:PLUGIN_ENTRY"]
    MainPyEntryPoint -->|instantiates| ModuleClass["DeepExtractModule"]
    ModuleClass -->|opens| GUIDialog["Extraction_Configuration_Dialog"]
```

When activated via the hotkey or menu path, IDA routes the execution into `main.py`, initializing the GUI dialog configuration interface for the active IDB session [README.md:77]().

Sources: `README.md:1-78`

---

# Page: Execution Modes: GUI vs Headless

# Execution Modes: GUI vs Headless

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/gui_dialog.py](deep_extract/gui_dialog.py)
- [docs/function_index_format_reference.md](docs/function_index_format_reference.md)
- [main.py](main.py)

</details>



This section covers the entry points, mode arbitration, and execution lifecycles of the DeepExtract IDA Pro plugin. DeepExtract supports two primary operational paradigms: an interactive graphical user interface (GUI) mode via IDA's plugin menu or hotkeys, and a non-interactive headless mode executed via IDA's command-line `-S` switch for automated batch pipelines.

---

## Plugin Entry Points and Lifecycle Architecture

The plugin lifecycle is managed by IDA Pro 9.x plug-in architecture classes defined in `main.py`. The entry point relies on `PLUGIN_ENTRY` and two primary classes: `DeepExtractPlugin` (a factory/descriptor class inheriting from `ida_idaapi.plugin_t`) and `DeepExtractModule` (a per-database state module inheriting from `ida_idaapi.plugmod_t`) [main.py:83-90]().

When IDA loads the plugin, it queries `PLUGIN_ENTRY` to instantiate `DeepExtractPlugin`. Upon opening or switching databases, IDA instantiates `DeepExtractModule` via `plugmod_t` to handle per-database state isolation and execution [main.py:83-90]().

```mermaid
graph TD
    A["IDA Pro Startup"] --> B["PLUGIN_ENTRY"]
    B --> C["DeepExtractPlugin (plugin_t)"]
    C --> D["DeepExtractModule (plugmod_t)"]
    D --> E["DeepExtractModule.run(arg)"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.1: Plugin initialization and class hierarchy bridging IDA Pro to `main.py` symbols.*

Sources: `main.py:83-90`

---

## Mode Arbitration

When `DeepExtractModule.run(arg)` is invoked by IDA, the plugin determines whether to execute in headless or GUI mode by inspecting command-line arguments via `_has_headless_args()` [main.py:100-118]().

The method inspects `idc.ARGV` to check for the presence of command-line switches passed through IDA's `-S` automation flag [main.py:135-148](). Specifically, it iterates over arguments beyond the script path (`idc.ARGV[1:]`) looking for `--sqlite-db`, which serves as the deterministic sentinel for headless execution [main.py:135-148](). If detected, execution routes to `_run_headless_mode()`; otherwise, it falls back to `_run_gui_mode()` [main.py:114-118]().

```mermaid
graph TD
    A["DeepExtractModule.run(arg)"
] --> B["DeepExtractModule._has_headless_args()"
]
    B --> C{"idc.ARGV contains '--sqlite-db'?"
}
    C -->|Yes| D["DeepExtractModule._run_headless_mode()"
]
    C -->|No| E["DeepExtractModule._run_gui_mode()"
]
    D --> F["Execute Pipeline & Exit IDA"
]
    E --> G["Show DeepExtractConfigDialog & Interactive Run"
]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.2: Mode arbitration data flow from `run()` through `_has_headless_args()` to execution paths.*

Sources: `main.py:100-148`

---

## Headless Execution Mode

Headless mode is triggered when running IDA in command-line automation setups (e.g., `idat.exe -A -S"main.py --sqlite-db C:\out\test.db" "C:\target.dll"`) [main.py:8-10](). 

The `_run_headless_mode()` function performs the following sequence:
1. Parses command-line arguments via `parse_arguments()` [main.py:168-172]().
2. Validates parsed arguments using `validate_arguments(args)` [main.py:174-179]().
3. Retrieves the active binary input path from IDA using `ida_nalt.get_input_file_path()` [main.py:180-184]().
4. Constructs an `AnalysisConfig` instance via `AnalysisConfig.from_ida_args(validated_args, input_file)` [main.py:186-191]().

Sources: `main.py:150-192`

---

## GUI Configuration Dialog

Interactive GUI execution (`_run_gui_mode()`) presents the analyst with a modal configuration dialog defined by `DeepExtractConfigDialog` in `deep_extract/gui_dialog.py` [deep_extract/gui_dialog.py:24-33]().

The dialog inherits from `ida_kernwin.Form` and provides input controls for database output paths, C++ output directories, analysis feature toggles (`chkDangerousApis`, `chkStrings`, `chkStackFrame`, `chkGlobals`, `chkLoops`), PE metadata extraction options, and advanced numeric tunables (`iThunkDepth`, `iMinConf`) [deep_extract/gui_dialog.py:43-102]().

Dynamic field interaction is handled by the `OnFormChange(fid)` callback [deep_extract/gui_dialog.py:107-164](). When the form initializes (`fid == -1`), the C++ output path field is disabled because "Generate C++" is unchecked by default [deep_extract/gui_dialog.py:121-125](). When the C++ output checkbox state changes (`fid == self.cOutputGroup.id`), `OnFormChange` dynamically enables or disables the C++ directory input field (`iCppPath`) [deep_extract/gui_dialog.py:157-162](). Upon clicking OK (`fid == -2`), validation rules ensure mandatory fields like the SQLite database path and numerical boundaries are satisfied [deep_extract/gui_dialog.py:127-155]().

Sources: `deep_extract/gui_dialog.py:24-181`

---

# Page: Configuration and CLI Flags

# Configuration and CLI Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/__init__.py](deep_extract/__init__.py)
- [deep_extract/config.py](deep_extract/config.py)
- [deep_extract/logging_utils.py](deep_extract/logging_utils.py)

</details>



This page details the configuration architecture, command-line argument parsing, validation rules, feature toggles, and logging utilities of DeepExtract. The system centers around the `AnalysisConfig` dataclass and centralized logging controls, replacing scattered global variables with structured, validated state management.

---

## 1. AnalysisConfig Dataclass

The `AnalysisConfig` dataclass consolidates all PE binary analysis parameters, paths, feature toggles, and database runtime behavior settings [deep_extract/config.py:16-51]().

### Core Attributes and Derived Paths

Upon initialization, `AnalysisConfig` requires an input binary path and an output SQLite path, automatically deriving secondary paths and file hashes [deep_extract/config.py:53-106]().

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `sqlite_db_path` | `Path` | *Required* | Target SQLite database path for analysis results [deep_extract/config.py:54]() |
| `input_file_path` | `Path` | *Required* | Path to the target PE binary (`.exe`, `.dll`, etc.) [deep_extract/config.py:55]() |
| `output_dir` | `Path` | *Computed* | Directory containing the SQLite database [deep_extract/config.py:58]() |
| `common_db_path` | `Path` | *Computed* | Path to the shared tracking database [deep_extract/config.py:59]() |
| `idb_cache_path` | `Optional[str]` | `None` | Path to the IDA database cache file [deep_extract/config.py:60]() |
| `file_hashes` | `dict` | `{}` | Computed MD5/SHA256 hashes of the input file [deep_extract/config.py:106]() |

Sources: [deep_extract/config.py:16-107]()

### Validation Logic (`__post_init__`)

The `__post_init__` method validates path existence, numeric bounds, and boolean flag types, raising a `ValueError` upon misconfiguration [deep_extract/config.py:108-159]().

```mermaid
graph TD
    A["Input Init: AnalysisConfig"] --> B["Validate input_file_path exists and is file"]
    B --> C{"Check thunk_depth"}
    C -->|Valid / None| D{"Check min_conf"}
    C -->|Invalid or >100| E["Raise ValueError"]
    D -->|Valid / None| F{"Check loop_analysis_max_depth"}
    D -->|Out of range 10-100| E
    F -->|Valid / None| G{"Check max_xrefs"}
    F -->|Invalid < 1| E
    G -->|Valid / None| H["Validate Boolean Flags"]
    G -->|Invalid < 1| E
    H -->|All Valid| I["Configuration Ready"]
    H -->|Invalid Type| E
```
*Figure 1.1: `AnalysisConfig` validation flow bridging configuration parameters to validation routines.*

Sources: [deep_extract/config.py:108-159]()

---

## 2. Feature Toggles and Behavior Flags

DeepExtract separates analysis capabilities into modular feature toggles and runtime behavior flags within `AnalysisConfig`.

### Extraction Flags
*   `extract_dangerous_apis`: Identifies potentially insecure or dangerous API calls (`bool`, default: `True`) [deep_extract/config.py:31, 63]().
*   `extract_strings`: Extracts and maps string literals (`bool`, default: `True`) [deep_extract/config.py:32, 64]().
*   `extract_stack_frame`: Analyzes stack frames and variable offsets (`bool`, default: `True`) [deep_extract/config.py:33, 65]().
*   `extract_globals`: Tracks global variable accesses (`bool`, default: `True`) [deep_extract/config.py:34, 66]().
*   `analyze_loops`: Performs dominator-based back-edge and Tarjan SCC loop analysis (`bool`, default: `True`) [deep_extract/config.py:35, 67]().
*   `extract_pe_info` / `extract_pe_metadata` / `extract_advanced_pe` / `extract_runtime_info`: Controls extraction depth for PE headers, Rich headers, TLS callbacks, version info, and .NET/delay-load runtime details [deep_extract/config.py:36-39, 68-71]().
*   `generate_cpp` / `generate_asm`: Enables code generation outputs in C++ and assembly formats [deep_extract/config.py:40, 72-75]().

### Behavior and Advanced Flags
*   `force_reanalyze`: Bypasses skip checks and forces full re-analysis even if already completed (`bool`, default: `False`) [deep_extract/config.py:43, 78]().
*   `thunk_depth`: Maximum depth for recursive thunk resolution (`Optional[int]`, bounded `0 <= x <= 100`) [deep_extract/config.py:44, 79, 129-133]().
*   `min_conf`: Minimum confidence score percentage for function call validation (`Optional[int/float]`, bounded `10 <= x <= 100`) [deep_extract/config.py:45, 80, 135-140]().
*   `loop_analysis_max_depth`: Maximum recursion depth for loop analysis graph traversal (`Optional[int]`, must be `>= 1`) [deep_extract/config.py:46, 81, 142-146]().
*   `max_xrefs`: Maximum number of xrefs serialized per JSON field (`Optional[int]`, must be `>= 1`) [deep_extract/config.py:47, 82, 148-150]().
*   `use_interprocedural_analysis`: Enables deeper indirect call resolution (`bool`, default: `True`) [deep_extract/config.py:85]().

### SQLite Runtime Pragmas
Database connections are tuned using dictionaries stored in `sqlite_pragmas` and `common_db_pragmas` (intentionally excluded from `to_dict()` serialization to prevent unnecessary re-analyses when tuning database performance) [deep_extract/config.py:87-103]() configurarion:
*   `journal_mode`: `"WAL"` [deep_extract/config.py:91, 98]()
*   `synchronous`: `"NORMAL"` [deep_extract/config.py:92, 99]()
*   `cache_size`: `-2000000` (~2GB page cache) [deep_extract/config.py:93, 100]()
*   `temp_store`: `"MEMORY"` [deep_extract/config.py:94, 101]()
*   `busy_timeout_ms`: `20000` (20 seconds) [deep_extract/config.py:95, 102]()

Sources: [deep_extract/config.py:30-107]()

---

## 3. Logging Utilities and Performance Optimization

The `deep_extract/logging_utils.py` module provides a centralized logging framework designed for IDA Pro's single-threaded script execution environment, featuring zero-cost trace guards and file-logging redirection [deep_extract/logging_utils.py:1-55]().

```mermaid
graph TD
    A["Caller code: debug_print msg"] --> B{"msg starts with 'TRACE' and TRACE disabled?"}
    B -->|Yes| C["Return immediately zero-cost"]
    B -->|No| D["Parse log level prefix: _parse_log_level_from_message"]
    D --> E{"msg_level < _CURRENT_LOG_LEVEL?"}
    E -->|Yes| F["Filter out / Drop"]
    E -->|No| G["Format message with timestamp & level"]
    G --> H["Output via ida_kernwin.msg or print"]
    H --> I{"ida_loader plugin options 'log' set?"}
    I -->|Yes| J["Append to log file on disk"]
    I -->|No| K["Complete"]
```
*Figure 1.2: Logging execution flow mapping `debug_print` to IDA console and file outputs.*

Sources: [deep_extract/logging_utils.py:105-172]()

### Log Levels and Zero-Cost TRACE Guards
Log levels are mapped numerically:
*   `TRACE`: `5` [deep_extract/logging_utils.py:48]()
*   `DEBUG`: `10` [deep_extract/logging_utils.py:48]()
*   `INFO`: `20` (Default) [deep_extract/logging_utils.py:48, 50]()
*   `WARNING`: `30` [deep_extract/logging_utils.py:48]()
*   `ERROR`: `40` [deep_extract/logging_utils.py:48]()
*   `CRITICAL`: `50` [deep_extract/logging_utils.py:48]()

The environment variable `EXTRACTOR_LOG_LEVEL` sets the initial log level [deep_extract/logging_utils.py:49](). A module-level boolean `TRACE_ENABLED` allows callers to guard expensive formatting calls:
```python
if TRACE_ENABLED:
    log_trace(f"Detailed state: {expensive_serialization()}")
```

Sources: [deep_extract/logging_utils.py:47-76](), [deep_extract/logging_utils.py:125-128]()

---

## 4. Package-Level Setters and Public API

The package root `deep_extract/__init__.py` re-exports configuration classes, plugin entry points, and tuning setters for direct programmatic usage [deep_extract/__init__.py:1-163]().

### Exposed Setters and Utility Functions
*   `set_log_level(level_name)` / `get_log_level()`: Controls global verbosity [deep_extract/__init__.py:33-34]()
*   `set_max_thunk_depth(depth)`: Configures thunk resolution limit [deep_extract/__init__.py:42]()
*   `set_min_validation_conf(conf)`: Sets minimum confidence score for call validation [deep_extract/__init__.py:87]()
*   `clear_ida_caches()` / `get_cache_stats()`: Manages internal module caches [deep_extract/__init__.py:38-39]()

Sources: [deep_extract/__init__.py:26-92]()

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/pe_context_extractor.py](deep_extract/pe_context_extractor.py)

</details>



The Extraction Pipeline is the core orchestration layer responsible for processing a Portable Executable (PE) binary within IDA Pro. Driven primarily by `deep_extract/pe_context_extractor.py`, the pipeline coordinates metadata collection, import and global resolution, function iteration, advanced code analysis modules, and persistence into SQLite databases alongside AI-ready C++ and assembly artifacts.

This is a parent page providing a high-level overview of the pipeline architecture. For deep technical details, refer to the following phase-specific child pages:
- Pipeline Orchestration and Function Extraction: see [Pipeline Orchestration and Function Extraction](#2.1)
- PE Metadata and Imports/Globals: see [PE Metadata and Imports/Globals](#2.2)
- Code Analysis Modules: see [Code Analysis Modules](#2.3)

---

## Architecture and Pipeline Flow

The execution workflow begins when IDA Pro loads a binary and invokes the entry point in `deep_extract/pe_context_extractor.py`. Configuration parameters are encapsulated via `AnalysisConfig` (`deep_extract/config.py`), while timing and progress are tracked using `PipelineTimer` and `ProgressTracker` (`deep_extract/pe_context_extractor.py:78-181`).

```mermaid
graph TD
    sub:Entry["Entry & Initialization"]
    sub:Meta["Metadata & Imports"]
    sub:Func["Function Extraction"]
    sub:Gen["Artifact Generation"]

    EntryNode["pe_context_extractor.py"] --> ConfigNode["AnalysisConfig"]
    ConfigNode --> MetaExtract["PE Metadata & Globals Extraction"]
    MetaExtract --> FuncExtract["extract_all_functions()"]
    FuncExtract --> Analyzers["Code Analysis Modules"]
    Analyzers --> Persistence["SQLite DB & File Outputs"]

    sub:Entry ==> EntryNode
    sub:Meta ==> MetaExtract
    sub:Func ==> FuncExtract
    sub:Gen ==> Persistence

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: High-level data flow and execution stages within the PE context extraction pipeline.*

Sources: `deep_extract/pe_context_extractor.py:1-181`, `deep_extract/config.py`

---

## Pipeline Phase Decomposition

The analysis pipeline processes binaries in structured sequential phases. Each phase targets a distinct domain of the binary, ranging from headers and security features down to interprocedural control flow and function-level metrics.

```mermaid
graph TD
    sub:Phases["Pipeline Phases"]
    
    Phase1["Phase 1: PE Metadata & Environment (#2.2)"] --> Phase2["Phase 2: Imports, IAT & Globals (#2.2)"]
    Phase2 --> Phase3["Phase 3: Function Orchestration & Batching (#2.1)"]
    Phase3 --> Phase4["Phase 4: Code Analysis & Heuristics (#2.3)"]
    Phase4 --> Phase5["Phase 5: SQLite Storage & Code Generation"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Sequential dependency graph mapping pipeline phases to child page references.*

Sources: `deep_extract/pe_context_extractor.py`

---

## Summary of Pipeline Sub-Topics

### Pipeline Orchestration and Function Extraction
The pipeline manages adaptive batching, asynchronous progress reporting, decompilation timeout guards, and robust error handling across all identified functions in the binary. For complete details on `run_analysis_pipeline`, `extract_all_functions`, batching algorithms, and failure handling, see [Pipeline Orchestration and Function Extraction](#2.1).

Sources: `deep_extract/pe_context_extractor.py`

### PE Metadata and Imports/Globals
Initial binary inspection captures PE headers, Rich headers, TLS callbacks, version info, and security mitigations. Simultaneously, Import Address Table (IAT) entries, API-set mappings, and global variable references are resolved. For full implementation details, see [PE Metadata and Imports/Globals](#2.2).

Sources: `deep_extract/pe_context_extractor.py`, `deep_extract/imports_globals_helpers.py`

### Code Analysis Modules
Per-function analyzers examine control flow, cross-references, thunks, dangerous API invocations, loop structures, stack frames, vtables, and string literals. For detailed breakdowns of each analyzer submodule, see [Code Analysis Modules](#2.3).

Sources: `deep_extract/pe_context_extractor.py`, `deep_extract/extractor_core.py`

---

# Page: Pipeline Orchestration and Function Extraction

# Pipeline Orchestration and Function Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/extractor_core.py](deep_extract/extractor_core.py)
- [deep_extract/imports_globals_helpers.py](deep_extract/imports_globals_helpers.py)
- [deep_extract/pe_context_extractor.py](deep_extract/pe_context_extractor.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This page documents the pipeline orchestration and function extraction framework implemented in `deep_extract/pe_context_extractor.py`. It covers the top-level execution coordinator `run_analysis_pipeline`, batch processing via `extract_all_functions`, runtime instrumentation through `PipelineTimer` and `ProgressTracker`, as well as adaptive batching, decompilation timeout mechanisms, and exception resilience.

Sources: `deep_extract/pe_context_extractor.py:1-181`

---

## Core Orchestration Architecture

The analysis workflow is driven by `run_analysis_pipeline`, which sequences the extraction phases once an IDA Pro database (IDB) is loaded. The pipeline initializes database connections, invokes PE metadata and import resolution routines, orchestrates function iteration via `extract_all_functions`, and triggers C++ and assembly code generation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Pipeline Orchestration"]
        O1["InitializeAnalysisPipeline"]
        O2["IterateFunctions"]
    end

    subgraph CodeEntitySpace["Code Symbols"]
        O1 --> C1["run_analysis_pipeline"]
        C1 --> C2["_connect_sqlite"]
        C1 --> C3["extract_pe_metadata"]
        C1 --> C4["extract_all_functions"]
        O2 --> C4
    end
```
Sources: `deep_extract/pe_context_extractor.py:1-181`, `deep_extract/extractor_core.py:1-58`

---

## Pipeline Timing and Progress Tracking

To maintain operational visibility during lengthy analysis runs, `deep_extract/pe_context_extractor.py` implements structured timing and progress classes:

- `_format_duration`: A helper function that formats raw seconds into clear human-readable strings (e.g., `"1m 5s"`, `"2h 10m 5s"`) [deep_extract/pe_context_extractor.py:78-95]().
- `PipelineTimer`: Tracks granular phase start times and durations, computes overall elapsed time, calculates function processing throughput, and prints a formatted summary table [deep_extract/pe_context_extractor.py:97-179]().
- `ProgressTracker`: Manages interactive progress bars and console logging updates during bulk function extraction loops [deep_extract/pe_context_extractor.py:181-181]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Instrumentation & Metrics"]
        M1["FormatDuration"]
        M2["TrackPhaseDurations"]
        M3["ComputeThroughput"]
    end

    subgraph CodeEntitySpace["Code Symbols"]
        M1 --> T1["_format_duration"]
        M2 --> T2["PipelineTimer"]
        T2 --> T3["start_phase"]
        T2 --> T4["end_phase"]
        T2 --> T5["print_summary"]
        M3 --> T6["functions_processed"]
    end
```
Sources: `deep_extract/pe_context_extractor.py:78-179`

---

## Adaptive Batching, Timeouts, and Failure Handling

Extracting deep context from complex binaries in IDA Pro requires robust fault tolerance and resource management:

- **Adaptive Batching**: Functions are processed in adjustable batches within `extract_all_functions` to control memory growth and permit periodic garbage collection or UI responsiveness.
- **Decompilation Timeout Hooks**: Hex-Rays decompilation calls utilize internal safety wrappers and timeout checks to prevent deadlocks or infinite loops on obfuscated or extremely large control-flow graphs.
- **Resilience and Failure Handling**: Individual function analysis failures are caught, logged, and isolated, ensuring that a malformed function or decompilation exception does not abort the analysis pipeline for the entire binary.

```mermaid
graph TD
    A["extract_all_functions"] --> B["AdaptiveBatchingLoop"]
    B --> C["DecompileFunctionWithTimeout"]
    C -->|Success| D["ExtractXrefsAndGlobals"]
    C -->|Timeout/Error| E["HandleDecompilationFailure"]
    E --> F["LogAndProceedToNextFunction"]
```
Sources: `deep_extract/pe_context_extractor.py:1-181`, `deep_extract/extractor_core.py:28-33`

---

# Page: PE Metadata and Imports/Globals

# PE Metadata and Imports/Globals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/extractor_core.py](deep_extract/extractor_core.py)
- [deep_extract/import_resolution.py](deep_extract/import_resolution.py)
- [deep_extract/imports_globals_helpers.py](deep_extract/imports_globals_helpers.py)
- [deep_extract/pe_metadata.py](deep_extract/pe_metadata.py)
- [docs/file_info_format_reference.md](docs/file_info_format_reference.md)
- [tests/conftest.py](tests/conftest.py)

</details>



### Purpose and Scope
This page details the implementation of PE binary metadata extraction, Rich header parsing, Thread Local Storage (TLS) callback collection, version info gathering, security feature identification, import resolution (IAT parsing and API-set mapping), and global variable extraction within `deep_extract/pe_metadata.py` and `deep_extract/imports_globals_helpers.py`.

---

## 1. PE Metadata & Structural Parsing

The extraction of PE structures leverages IDA Pro’s metadata navigation APIs (`ida_nalt`, `ida_loader`, `ida_segment`) alongside the bundled `pefile` library fallback (`deep_extract/pe_metadata.py:38-50`). 

### Key Metadata Components
- **PE Headers & Sections:** Enumerates section boundaries, virtual addresses, raw sizes, and characteristics flags (`docs/file_info_format_reference.md:46-51`).
- **Rich Header:** Parses the undocumented compiler/linker build toolchain footprint embedded prior to the PE NT headers (`deep_extract/pe_metadata.py:163-165`).
- **TLS Callbacks:** Detects Thread Local Storage callback arrays (`_extract_tls_callbacks_metadata`) to flag anti-analysis or pre-entrypoint initialization routines.
- **Version Resources:** Extracts file version, product version, company name, and original filenames from the binary version resource directory (`deep_extract/pe_metadata.py:160`).
- **Security Features:** Inspects characteristics such as ASLR, DEP (NX), CFG (Control Flow Guard), SEH, and SafeSEH (`docs/file_info_format_reference.md:50`).

```mermaid
graph TD
    A["PE Binary File"] --> B["ida_nalt / pefile Parser"]
    B --> C["PE Headers & Sections"]
    B --> D["Rich Header Toolchain"]
    B --> E["TLS Callbacks"]
    B --> F["Version Info Resources"]
    B --> G["Security Features (ASLR/DEP/CFG)"]
    C --> H["SQLite / file_info.json"]
    D --> H
    E --> H
    F --> H
    G --> H

    subgraph "Code Entity Space"
        B["pe_metadata.py:extract_pe_metadata()"]
        D["pe_metadata.py:_extract_detailed_rich_header()"]
        E["pe_metadata.py:_extract_tls_callbacks_metadata()"]
        F["pe_metadata.py:extract_version_info()"]
    end
```
*Sources: `deep_extract/pe_metadata.py:1-173`, `docs/file_info_format_reference.md:42-55`*

---

## 2. Import Resolution and API-Set Mapping

Import resolution constructs a structured map of imported functions from the Import Address Table (IAT). The function `extract_imports()` queries IDA's `ida_nalt.get_import_module_qty()` and `ida_nalt.enum_import_names()` (`deep_extract/pe_metadata.py:77-121`).

### Import Resolution Flow
1. **Module Name Normalization:** Checks extensions against `constants._VALID_MODULE_EXTENSIONS`, appending `.dll` if omitted (`deep_extract/pe_metadata.py:108-109`).
2. **API-Set Mapping:** Resolves virtual API-set schema DLLs (e.g., `api-ms-win-core-threading-l1-1-0.dll`) to their concrete host implementations using `constants.resolve_apiset()` (`deep_extract/pe_metadata.py:112`).
3. **Name Cleaning & Demangling:** Strips import prefixes (including `_o_` wrappers for Universal CRT) via `constants._strip_import_prefix()`, followed by mangled name resolution (`deep_extract/pe_metadata.py:137-140`).
4. **Extended Signatures:** Resolves full C-style prototypes from IDA's type system via `get_extended_function_signature()` (`deep_extract/pe_metadata.py:149`).

```mermaid
graph TD
    A["ida_nalt.get_import_module_qty()"] --> B["Iterate Import Modules"]
    B --> C["Normalize Extension (.dll)"]
    C --> D["constants.resolve_apiset()"]
    D --> E["ida_nalt.enum_import_names()"]
    E --> F["constants._strip_import_prefix()"]
    F --> G["get_raw_long_function_name()"]
    G --> H["Structured Import Dictionary"]

    subgraph "Code Entity Space"
        B["pe_metadata.py:extract_imports()"]
        D["constants.py:resolve_apiset()"]
        F["constants.py:_strip_import_prefix()"]
        G["name_extraction.py:get_raw_long_function_name()"]
    end
```
*Sources: `deep_extract/pe_metadata.py:77-173`, `deep_extract/import_resolution.py:25-70`*

---

## 3. Globals Extraction and Database Flattening

Global data access references and IAT structures are flattened and prepared for insertion into SQLite schema v3 via pure Python helpers in `deep_extract/imports_globals_helpers.py`.

### Flattening and Merging Logic
- **`flatten_imports_rows(imports_data)`:** Parses nested JSON import hierarchies into flat tuples suitable for the structured `imports` table, guarding against delay-load imports (`address: None`) and JSON truncation markers (`deep_extract/imports_globals_helpers.py:14-54`).
- **`merge_global_access(global_acc, global_accesses)`:** Aggregates global variable cross-references per effective address (`EA`), accumulating access types into a sorted set and resolving placeholder names (`deep_extract/imports_globals_helpers.py:57-87`).

```mermaid
graph TD
    A["Raw JSON Imports Data"] --> B["imports_globals_helpers.py:flatten_imports_rows()"]
    B --> C["Flat Tuple Rows (imports table)"]
    
    D["Function global_accesses"] --> E["imports_globals_helpers.py:merge_global_access()"]
    E --> F["Accumulator Dict keyed by EA"]
    F --> G["Structured Globals Table"]

    subgraph "Code Entity Space"
        B["imports_globals_helpers.py:flatten_imports_rows"]
        E["imports_globals_helpers.py:merge_global_access"]
    end
```
*Sources: `deep_extract/imports_globals_helpers.py:1-87`*

---

## Sources
- `deep_extract/pe_metadata.py`
- `deep_extract/imports_globals_helpers.py`
- `deep_extract/import_resolution.py`
- `docs/file_info_format_reference.md`

---

# Page: Code Analysis Modules

# Code Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/loop_analysis.py](deep_extract/loop_analysis.py)
- [deep_extract/xref_analysis.py](deep_extract/xref_analysis.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the per-function code analysis modules invoked by the extraction pipeline. These modules inspect individual functions within the loaded PE binary database to extract structural attributes, cross-references, control flow graphs, loop structures, and security markers. As a parent page, it summarizes the core capabilities and points to detailed child pages for granular implementation specifics.

Sources: `deep_extract/loop_analysis.py:1-45`, `deep_extract/xref_analysis.py:1-50`

---

### System Architecture to Code Entity Mapping

The following diagram illustrates how high-level analysis concepts map directly to concrete Python modules and functions within the codebase.

```mermaid
graph TD
    Pipeline["pe_context_extractor.py"] --> XrefModule["xref_analysis.py"]
    Pipeline --> LoopModule["loop_analysis.py"]
    
    XrefModule --> Classify["classify_function_type"]
    XrefModule --> Xrefs["build_import_address_set"]
    XrefModule --> Thunks["resolve_thunk_target"]
    
    LoopModule --> LoopAnalysis["extract_loop_analysis"]
    
    subgraph "Code Entity Space"
        Classify
        Xrefs
        Thunks
        LoopAnalysis
    end
```
Sources: `deep_extract/loop_analysis.py:26-30`, `deep_extract/xref_analysis.py:107-115`, `deep_extract/xref_analysis.py:177-185`

---

## Cross-References, Thunks and Dangerous APIs

The cross-reference and call flow subsystem processes standard and delay-load imports, resolves thunk chains, and detects dangerous API usages. Functions like `build_import_address_set` [deep_extract/xref_analysis.py:107-115]() identify IAT entries and `__imp_load_` stubs, while `classify_function_type` [deep_extract/xref_analysis.py:177-185]() categorizes targets into predefined classifications (`FT_UNK`, `FT_GEN`, `FT_LIB`, `FT_API`, `FT_MEM`, `FT_VTB`, `FT_SYS`).

For detailed implementation, call flow heuristics, and naming algorithms, see [Cross-References, Thunks and Dangerous APIs](#2.3.1).

Sources: `deep_extract/xref_analysis.py:107-185`

---

## Control Flow, Loops and Stack Frames

Control flow analysis inspects function basic blocks to detect natural loops via dominator trees and back-edge identification. Implemented primarily in `deep_extract/loop_analysis.py`, `extract_loop_analysis` [deep_extract/loop_analysis.py:26-30]() uses Tarjan's Strongly Connected Components (SCC) algorithm as a robust fallback for irreducible control flow. It includes depth guards, block quantity limits, and warning thresholds for large functions.

For details on back-edge detection, cyclomatic complexity metrics, and stack canary heuristics, see [Control Flow, Loops and Stack Frames](#2.3.2).

Sources: `deep_extract/loop_analysis.py:1-45`

---

## Experimental: VTables, Indirect Calls, Interprocedural Flow

The experimental analysis modules reconstruct virtual method tables (vtables), resolve indirect calls and jump tables with confidence scoring, and perform bounded interprocedural data-flow analysis. These analyzers integrate closely with `xref_analysis.py` [deep_extract/xref_analysis.py:36-44]() to map object-oriented constructs and complex dispatch patterns.

For details on confidence scoring, vtable validation, and interprocedural bounds, see [Experimental: VTables, Indirect Calls, Interprocedural Flow](#2.3.3).

Sources: `deep_extract/xref_analysis.py:36-44`

---

## String Analysis

String analysis extracts literal strings referenced within functions and applies serialization caps to prevent database bloat and memory exhaustion. It works in tandem with metadata extraction to associate string references with their calling contexts.

For details on string bounds, serialization limits, and encoding normalization, see [String Analysis](#2.3.4).

Sources: `deep_extract/xref_analysis.py:1-10`

---

### Analysis Execution Flow to Code Entity Mapping

The following diagram bridges the extraction pipeline phases to their respective code modules and entry functions.

```mermaid
graph TD
    Start["Pipeline Invocation"] --> LoopExec["loop_analysis.py: extract_loop_analysis"]
    Start --> XrefExec["xref_analysis.py: classify_function_type"]
    Start --> ThunkExec["thunk_analysis.py: resolve_thunk_target"]
    
    subgraph "Execution Flow"
        LoopExec
        XrefExec
        ThunkExec
    end
```
Sources: `deep_extract/loop_analysis.py:26-30`, `deep_extract/xref_analysis.py:177-185`, `deep_extract/thunk_analysis.py`

---

# Page: Cross-References, Thunks and Dangerous APIs

# Cross-References, Thunks and Dangerous APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/name_extraction.py](deep_extract/name_extraction.py)
- [deep_extract/thunk_analysis.py](deep_extract/thunk_analysis.py)
- [deep_extract/xref_analysis.py](deep_extract/xref_analysis.py)
- [tests/test_xref_dangerous_calls_integration.py](tests/test_xref_dangerous_calls_integration.py)

</details>



## Purpose and Scope
This page details the implementation of cross-reference (xref) analysis, thunk chain resolution, dangerous API matching, and name extraction within the DeepExtractIDA plugin. These subsystems operate together to map code interdependencies, resolve indirect and proxied function calls via intermediate stubs, identify security-sensitive API usages, and produce clean, demangled function symbols for downstream SQLite storage and AI consumption.

Sources: `deep_extract/xref_analysis.py:1-6`, `deep_extract/thunk_analysis.py:1-3`, `deep_extract/name_extraction.py:1-8`

---

## 1. Cross-Reference Analysis and Classification
The `xref_analysis.py` module governs call-flow mapping and function categorization. It translates raw IDA Pro cross-reference types into readable strings and builds structures to identify function types such as APIs, library routines, thunks, and memory operations.

### Xref Type Mapping
IDA Pro xref flags are decoded using `map_xref_type_to_string`, which parses bitmasks and references into string classifications (e.g., `Call Near`, `Jump Near`, `Read`, `Write`) combined with auxiliary user/tail/base flags [deep_extract/xref_analysis.py:69-104]().

```python
_XREF_TYPE_MAP = {
    ida_xref.fl_CF: "Call Far",
    ida_xref.fl_CN: "Call Near",
    ida_xref.fl_JF: "Jump Far",
    ida_xref.fl_JN: "Jump Near",
    ida_xref.fl_F: "Ordinary Flow",
    ida_xref.dr_O: "Offset",
    ida_xref.dr_W: "Write",
    ida_xref.dr_R: "Read",
    ...
}
```

### Import Address Set Construction
To distinguish imported APIs from local code, `build_import_address_set` compiles a comprehensive set of Import Address Table (IAT) entries, delay-load import thunks (`__imp_load_` / `_imp_load_`), and dynamic pefile-parsed delay-load directories [deep_extract/xref_analysis.py:107-157]().

### Function Classification
The `classify_function_type` routine categorizes an effective address (`target_ea`) into predefined constants (`FT_UNK`, `FT_GEN`, `FT_LIB`, `FT_API`, `FT_MEM`, `FT_VTB`, `FT_SYS`) [deep_extract/xref_analysis.py:177-192](). It includes recursion guards (`MAX_RECURSION_DEPTH = 10`) to prevent infinite loops during malformed thunk resolution.

Sources: `deep_extract/xref_analysis.py:69-192`

---

## 2. Thunk Chain Resolution
Thunk functions (small wrapper stubs generated by compilers or linkers) are resolved via `thunk_analysis.py`. Rather than relying solely on high-level heuristics, `resolve_thunk_target` inspects IDA function flags and decodes instructions to reliably trace through multiple redirection layers [deep_extract/thunk_analysis.py:38-91]().

```mermaid
graph TD
    Start["resolve_thunk_target(thunk_ea)"] --> CheckVisited{"current_ea in visited?"}
    CheckVisited -- Yes --> CycleDetected["Log trace cycle, break"]
    CheckVisited -- No --> GetFunc["ida_funcs.get_func(current_ea)"]
    GetFunc --> IsThunk{"Is FUNC_THUNK?"}
    IsThunk -- No --> ReturnEA["Return current_ea"]
    IsThunk -- Yes --> CalcTarget{"ida_funcs.calc_thunk_target available?"}
    CalcTarget -- Yes --> UpdateTargetAPI["current_ea = calc_thunk_target()"] --> CheckVisited
    CalcTarget -- No --> DecodeInsn["ida_ua.decode_insn()"]
    DecodeInsn --> IsBranch{"Is indirect jump / call / jmp?"}
    IsBranch -- Yes --> ReadOp["Extract Op1.addr"]
    ReadOp -- Valid --> UpdateTargetInsn["current_ea = target"] --> CheckVisited
    ReadOp -- Invalid --> ReturnEA
    IsBranch -- No --> ReturnEA
```
*Figure 1: Thunk chain resolution control flow mapping natural language concepts to `resolve_thunk_target` execution steps.*

Sources: `deep_extract/thunk_analysis.py:38-91`

---

## 3. Dangerous API Matching
DeepExtract flags security-sensitive APIs by cross-referencing function names against a curated list stored in `dangerous_apis.json` and exposed through `constants.DANGEROUS_API_CALLS`. 

The integration test suite verifies the runtime check path via `check_for_dangerous_calls` [tests/test_xref_dangerous_calls_integration.py:1-61](). To prevent casing mismatches (e.g., stored mixed-case entries like `CreateMutex` versus lowercase queries), the constants module normalizes entries to lowercase at load time [tests/test_xref_dangerous_calls_integration.py:122-141]().

| Test Case | Input Xrefs | Expected Output | Description |
| :--- | :--- | :--- | :--- |
| `test_mixed_case_dangerous_calls_are_flagged` | `["CreateMutex", "__imp_CryptEncrypt", "createremotethreadex"]` | `["CreateMutex", "__imp_CryptEncrypt", "createremotethreadex"]` | Validates mixed-case and import-prefixed API matching. |
| `test_benign_and_empty_skipped` | `["somebenignhelper", "", "CreateMutex"]` | `["CreateMutex"]` | Ignores non-matching names and empty strings. |
| `test_duplicates_deduplicated` | `["CreateMutex", "CreateMutex"]` | `["CreateMutex"]` | Ensures results are unique. |

Sources: `tests/test_xref_dangerous_calls_integration.py:1-142`, `deep_extract/constants.py`

---

## 4. Function Name Extraction and Demangling
The `name_extraction.py` module extracts human-readable function identifiers using IDA Pro's name and type inference subsystems [deep_extract/name_extraction.py:1-191]().

### Performance Caching
To reduce overhead during large-scale binary analysis, frequent calls to IDA's name resolution and demangling APIs are wrapped with LRU caches [deep_extract/name_extraction.py:27-45]():
- `_cached_get_func_name(ea)` [deep_extract/name_extraction.py:30-32]()
- `_cached_demangle_name(mangled_name, form)` [deep_extract/name_extraction.py:35-38]()

### Signature and Raw Name Extraction
- **`get_extended_function_signature(ea)`**: Queries IDA type information (`ida_typeinf.tinfo_t`) to construct full C-style prototypes including argument types and return values [deep_extract/name_extraction.py:134-165]().
- **`get_raw_function_name(ea)`**: Strips C++ parameter lists, namespace prefixes, and compiler artifacts to yield clean function names suitable for indexing [deep_extract/name_extraction.py:168-191]().

```mermaid
graph TD
    Query["get_raw_function_name(ea)"].-> CacheLookup["_cached_get_func_name(ea)"]
    CacheLookup --> HasName{"Name exists?"}
    HasName -- No --> Fallback["ida_funcs.get_func(ea)"]
    HasName -- Yes --> Demangle["_cached_demangle_name()"]
    Fallback --> Demangle
    Demangle --> Clean["_strip_func_args() & _clean_method_signature()"]
    Clean --> Final["Return Cleaned Symbol String"]
```
*Figure 2: Data transformation flow from raw effective addresses to cleaned function identifiers via `name_extraction.py` functions.*

Sources: `deep_extract/name_extraction.py:27-191`

---

# Page: Control Flow, Loops and Stack Frames

# Control Flow, Loops and Stack Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/loop_analysis.py](deep_extract/loop_analysis.py)
- [deep_extract/stack_analysis.py](deep_extract/stack_analysis.py)

</details>



This leaf page details the control flow graph (CFG) analysis, loop detection algorithms, cyclomatic metrics, and stack frame heuristics implemented in DeepExtract. Specifically, it covers dominator-based back-edge detection, Tarjan's Strongly Connected Components (SCC) fallback for irreducible loops, and multi-stage stack canary/security feature extraction.

---

## 1. Loop Analysis and Control Flow Graph Processing

Loop discovery in DeepExtract is handled by `deep_extract/loop_analysis.py` [deep_extract/loop_analysis.py:1-7](). The primary entry point is `extract_loop_analysis()` [deep_extract/loop_analysis.py:26-30](), which interfaces with IDA Pro's graph primitives to construct function flow charts and detect natural loops alongside irreducible loops.

### CFG Construction and Size Guardrails
When `extract_loop_analysis()` is invoked for a given function effective address (`function_ea`), it first verifies availability of IDA's graph library (`ida_gdl.FlowChart`) [deep_extract/loop_analysis.py:46-48](). If available, it retrieves the function metadata and constructs a basic block flow chart [deep_extract/loop_analysis.py:74-78]().

To prevent catastrophic performance degradation or recursion exhaustion on massive compiler-generated functions or obfuscated binaries, DeepExtract enforces strict size limits:
- **Block Limit (`chunk_quantity`)**: Compared against `f.size` using configuration limits or `constants.DEFAULT_LOOP_BLOCK_LIMIT` [deep_extract/loop_analysis.py:50-57]().
- **Warning Thresholds**: Functions exceeding `constants.LOOP_ANALYSIS_WARNING_THRESHOLD` trigger high-severity logs noting that security-critical loops may be skipped [deep_extract/loop_analysis.py:81-90]().
- **Recursion Depth Guards**: Max depth constraints are checked during Tarjan's traversal, adjustable via `EXTRACTOR_LOOP_ANALYSIS_MAX_DEPTH` [deep_extract/loop_analysis.py:58-67]().

```mermaid
graph TD
    A["extract_loop_analysis"] --> B["ida_funcs.get_func"]
    B --> C["ida_gdl.FlowChart"]
    C --> D{"f.size > chunk_quantity?"}
    D -- Yes --> E["Log Warning / Skip"]
    D -- No --> F["Build block_id & successors map"]
    F --> G["Execute strongconnect SCC & Dominator Analysis"]
```
*Sources: `deep_extract/loop_analysis.py:26-172`*

### Dominator-Based Back-Edges and Tarjan SCC Fallback
Once the flow chart blocks and successor/predecessor structures are indexed [deep_extract/loop_analysis.py:110-128](), DeepExtract identifies loop structures. For natural loops, dominator-based back-edge analysis isolates edges leading to a dominator. For irreducible control flow or complex cycles, it falls back to Tarjan's Strongly Connected Components (SCC) algorithm via the internal helper `strongconnect(v, depth)` [deep_extract/loop_analysis.py:136-172]():
- Tracks traversal indices and lowlink values (`indices[v]`, `lowlinks[v]`) [deep_extract/loop_analysis.py:140-152]().
- Maintains an explicit recursion stack (`stack`, `on_stack`) bounded by `max_depth` [deep_extract/loop_analysis.py:138-149]().
- Groups nodes into SCCs (`sccs.append(scc)`) whenever `lowlinks[v] == indices[v]` and `len(scc) > 1` [deep_extract/loop_analysis.py:163-172]().

Sources: `deep_extract/loop_analysis.py:1-172`

---

## 2. Stack Frame and Canary Heuristics

Stack frame metrics and security mitigations are extracted by `deep_extract/stack_analysis.py` [deep_extract/stack_analysis.py:1-3](). The core extraction function, `extract_stack_frame_info(function_ea)`, inspects IDA's frame structures, function types, and raw instruction streams to deduce stack layout and compiler security protections [deep_extract/stack_analysis.py:25-31]().

### Frame Metadata Extraction
The analyzer queries IDA Pro APIs to establish baseline stack measurements:
- **Local Variables & Saved Registers**: Extracted directly from function attributes `func.frsize` and `func.frregs` [deep_extract/stack_analysis.py:39-43]().
- **Frame Pointer & Exception Handling**: Checks `func.flags` for `ida_funcs.FUNC_FRAME` (frame pointer present) and `ida_funcs.FUNC_EH` (exception handling metadata via unwind info / `.pdata`) [deep_extract/stack_analysis.py:44-51]().
- **Argument Size Calculation**: Uses `ida_typeinf.guess_tinfo()` and `ida_typeinf.func_type_data_t()` to parse argument types and aggregate argument byte sizes [deep_extract/stack_analysis.py:53-65]().

```mermaid
graph TD
    A["extract_stack_frame_info"] --> B["ida_funcs.get_func"]
    B --> C["Extract frsize, frregs, FUNC_FRAME, FUNC_EH"]
    B --> D["ida_typeinf.guess_tinfo & func_type_data_t"]
    B --> E["ida_frame.get_func_frame"]
    E --> F{"UDT member has SecurityCookie / canary?"}
    F -- Yes --> G["Set has_canary = True"]
    F -- No --> H["Instruction Analysis Pass"]
    H --> I["Check calls to __security_check_cookie"]
    H --> J["Check global cookie refs & XOR patterns"]
```
*Sources: `deep_extract/stack_analysis.py:25-148`*

### Multi-Stage Stack Canary Detection
Stack canaries (security cookies) are detected through a multi-tier heuristic pipeline:
1. **UDT Member Inspection**: Inspects the function frame's User-Defined Type (UDT) details (`ida_frame.get_func_frame`) for variable names containing `SecurityCookie` or `canary` [deep_extract/stack_analysis.py:67-76]().
2. **API Call Pattern Matching**: If name-based checks fail, `idautils.FuncItems()` iterates through instructions searching for calls to validation routines like `__security_check_cookie` or `__stack_chk_fail` [deep_extract/stack_analysis.py:78-105]().
3. **Global Reference & Instruction-Level Heuristics**: 
   - Scans memory operands (`o_mem`) for references to global cookie symbols (`__security_cookie`, `__stack_chk_guard`) [deep_extract/stack_analysis.py:107-115]().
   - Evaluates `XOR` instructions involving frame-relative displacements (`o_displ`) or frame pointers (`ebp`, `rbp`, `esp`, `rsp`) to catch epilogue cookie validation checks [deep_extract/stack_analysis.py:117-135]().
   - Tracks recent frame pointer loads (`mov`, `lea`) to correlate register XOR operations with stack cookies [deep_extract/stack_analysis.py:137-142]().

Sources: `deep_extract/stack_analysis.py:1-157`

---

# Page: Experimental: VTables, Indirect Calls, Interprocedural Flow

# Experimental: VTables, Indirect Calls, Interprocedural Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/data/apisets.json](deep_extract/data/apisets.json)
- [deep_extract/indirect_call_analysis.py](deep_extract/indirect_call_analysis.py)
- [deep_extract/interprocedural_analysis.py](deep_extract/interprocedural_analysis.py)
- [deep_extract/validation.py](deep_extract/validation.py)
- [deep_extract/vtable_analysis.py](deep_extract/vtable_analysis.py)

</details>



This section details the experimental and advanced control-flow analysis modules of DeepExtractIDA. The purpose of these modules is to reconstruct C++ polymorphic virtual function tables (vtables), resolve indirect calls and jump tables with confidence scoring, track values across function boundaries using bounded interprocedural analysis, and validate calls to mitigate false positives in binary decompilation contexts.

---

## 1. Vtable Reconstruction and Polymorphic Call Resolution

The vtable analysis module inspects memory regions to identify C++ virtual function tables, resolve entries, and map out class polymorphic layouts. 

### Implementation Details

When an instruction makes an indirect call or references a potential vtable pointer, the module evaluates the layout via `get_vtable_context()` [deep_extract/vtable_analysis.py:70-132]() and `_resolve_vtable_entry()` [deep_extract/vtable_analysis.py:29-68](). Pointers before and after the target slot are read according to the architecture bitness (4 bytes for 32-bit, 8 bytes for 64-bit via `ida_ida.inf_is_64bit()`) [deep_extract/vtable_analysis.py:85](). 

Each pointer is resolved to its target address and corresponding function name using `get_function_name_at()` [deep_extract/vtable_analysis.py:48](). Call patterns such as `call [reg + offset]` or `call [reg + reg*scale + offset]` are matched via `is_vtable_call_pattern()` [deep_extract/vtable_analysis.py:170-190]().

```mermaid
graph TD
    subgraph "Vtable Analysis Space"
      A["get_vtable_context"] --> B["_resolve_vtable_entry"]
      B --> C["ida_bytes.get_qword"]
      B --> D["get_function_name_at"]
      E["analyze_vtable_calls"] --> F["is_vtable_call_pattern"]
      F --> G["analyze_vtable_structure"]
      G --> H["resolve_vtable_targets"]
    end

    Sources: deep_extract/vtable_analysis.py:29-190
```
Sources: `deep_extract/vtable_analysis.py:29-190`

---

## 2. Indirect Call and Jump-Table Resolution

Jump tables and switch statements are analyzed in `deep_extract/indirect_call_analysis.py`. The engine prioritizes IDA Pro's built-in switch structure analysis (`ida_nalt.switch_info_t`) and falls back to manual pattern recognition when high-level switch tables are stripped or unannotated.

### Implementation Flow

1. **IDA Switch Info Query**: `analyze_jump_table()` queries `ida_nalt.get_switch_info()` [deep_extract/indirect_call_analysis.py:66-67](). If successful, a high confidence score of `95.0` is assigned [deep_extract/indirect_call_analysis.py:71]().
2. **Target Extraction**: Targets are extracted via cross-references (`idautils.XrefsFrom`) [deep_extract/indirect_call_analysis.py:77] or manual table traversal (`si.get_jtable_element_ea()`, relative address adjustment `SWI_RELADDR`, and signed extension `SWI_SIGNED`) [deep_extract/indirect_call_analysis.py:88-118]().
3. **Manual Fallback**: If IDA switch info is missing, `detect_manual_jump_table()` evaluates indirect jump instructions to reconstruct table bases and register scaling factors [deep_extract/indirect_call_analysis.py:143-172]().

```mermaid
graph TD
    subgraph "Indirect Call & Jump Analysis Space"
      A["analyze_jump_table"] --> B["ida_nalt.get_switch_info"]
      B -- "Found" --> C["idautils.XrefsFrom"]
      B -- "Not Found" --> D["detect_manual_jump_table"]
      C --> E["targets_list"]
      D --> E
    end

    Sources: deep_extract/indirect_call_analysis.py:47-172
```
Sources: `deep_extract/indirect_call_analysis.py:47-172`

---

## 3. Bounded Interprocedural Data-Flow Analysis

Interprocedural data-flow analysis extends indirect call resolution across function boundaries by constructing lightweight summary objects (`FunctionSummary`) rather than performing full symbolic execution.

### Function Summary Structure

The `FunctionSummary` dataclass captures parameter usage, return value behavior, and global variable interactions within a bounded call depth (`INTERPROCEDURAL_MAX_DEPTH = 3`) [deep_extract/interprocedural_analysis.py:41-72]().

```mermaid
graph TD
    subgraph "Interprocedural Analysis Space"
      A["analyze_function_summary"] --> B["FunctionSummary"]
      B --> C["uses_parameter_as_func_ptr"]
      B --> D["makes_indirect_call_from_param"]
      B --> E["makes_indirect_call_from_global"]
      F["resolve_indirect_call_interprocedural"] --> A
    end

    Sources: deep_extract/interprocedural_analysis.py:41-168
```
Sources: `deep_extract/interprocedural_analysis.py:41-168`

---

## 4. Validation Scoring and False Positive Mitigation

To prevent invalid cross-references and hallucinated call targets from polluting the extraction database, `deep_extract/validation.py` performs multi-factor verification.

### Validation Checks

`validate_function_call()` executes six discrete validation checks, accumulating a confidence score against a configurable floor (`CALL_VALIDATION_MIN_CONF`, default `30.0`, bounded between `10.0` and `100.0`) [deep_extract/validation.py:27-154]():

1. **Instruction Context Validation**: Validates instruction encoding and context via `validate_instruction_context()` [deep_extract/validation.py:100]().
2. **Target Address Validation**: Confirms the target effective address is mapped and executable via `validate_target_address()` [deep_extract/validation.py:109]().
3. **Call Flow Validation**: Verifies basic block control flow edges via `validate_call_flow()` [deep_extract/validation.py:119]().
4. **Function Signature Validation**: Checks type signatures and mangled symbols via `validate_function_signature()` [deep_extract/validation.py:128]().
5. **Context Consistency**: Validates segment and calling convention consistency via `validate_context_consistency()` [deep_extract/validation.py:137]().
6. **Specialized Analysis Boosts**: Applies heuristic boosts for high- or medium-confidence analysis metadata [deep_extract/validation.py:146-153]().

```mermaid
graph TD
    subgraph "Validation Space"
      A["validate_function_call"] --> B["validate_instruction_context"]
      A --> C["validate_target_address"]
      A --> D["validate_call_flow"]
      A --> E["validate_function_signature"]
      A --> F["validate_context_consistency"]
      B --> G["ConfidenceScore"]
      C --> G
      D --> G
      E --> G
      F --> G
      G --> H{"Score >= MIN_VALIDATION_CONF"}
      H -- "Yes" --> I["Accept Call"]
      H -- "No" --> J["Reject/Drop Call"]
    end

    Sources: deep_extract/validation.py:78-154
```
Sources: `deep_extract/validation.py:78-154`

---

# Page: String Analysis

# String Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/json_safety.py](deep_extract/json_safety.py)
- [deep_extract/string_analysis.py](deep_extract/string_analysis.py)

</details>



## Purpose and Scope
The String Analysis module (`deep_extract/string_analysis.py`) is responsible for discovering, caching, mapping, and serializing string literals within PE binaries processed by DeepExtract. String literals provide critical semantic context for reverse engineering and AI-driven code analysis, revealing error messages, configuration keys, file paths, and internal diagnostic routines. 

This page details the implementation of global string mapping, per-function string extraction via cross-references, disk-caching optimizations for large binaries, and integration with serialization safety mechanisms to prevent database bloat or corruption.

Sources: `[deep_extract/string_analysis.py:1-166]()`, `[deep_extract/json_safety.py:1-156]()`

---

## Key Functions and Architecture

The module exposes two primary extraction entry points alongside helper routines for JSON-safe serialization and disk caching.

### Global String Mapping (`build_string_map`)
`build_string_map(cache_file: Optional[str] = None, use_cache: bool = True) -> Dict[int, Set[str]]` scans all string literals identified by IDA Pro across the entire binary database, resolving inbound cross-references (`XrefsTo`) to attribute each string to the containing function entry address (`func_ea`) `[deep_extract/string_analysis.py:33-131]`.

* **Caching Mechanism**: To avoid expensive full-binary scans on large binaries, `build_string_map` checks for a cached JSON representation in the system temporary directory (`tempfile.gettempdir()`), naming the file using an MD5 hash of the input file path `[deep_extract/string_analysis.py:49-52]`.
* **Staleness Verification**: The cache is considered valid only if the cache modification time (`cache_mtime`) is strictly greater than the database modification time (`idb_mtime`) `[deep_extract/string_analysis.py:54-59]`.
* **Progress Reporting**: For large binaries exceeding 10,000 strings, progress milestones are logged at 10% increments `[deep_extract/string_analysis.py:103-105]`.

### Per-Function String Extraction (`extract_function_strings`)
`extract_function_strings(function_ea: int) -> List[str]` targets a single function identified by its effective address `[deep_extract/string_analysis.py:133-163]`. 
1. It iterates over all basic blocks/items within the function using `idautils.FuncItems(function_ea)` `[deep_extract/string_analysis.py:145]`.
2. It inspects outbound references (`XrefsFrom`) for each item `[deep_extract/string_analysis.py:146]`.
3. If the target address points to a string literal (`ida_bytes.is_strlit`), it extracts the contents using `ida_bytes.get_strlit_contents` and decodes them safely via `safe_decode` `[deep_extract/string_analysis.py:148-155]`.
4. Strings of length $\le 1$ are filtered out to reduce noise `[deep_extract/string_analysis.py:156]`.

Sources: `[deep_extract/string_analysis.py:21-163]()`

---

## Data Flow and Execution Architecture

The diagram below bridges the natural language concepts of string extraction to the concrete code entities defined in `deep_extract/string_analysis.py` and IDA Pro's Python API bindings.

### String Extraction Execution Flow

```mermaid
graph TD
    A["BinaryIDB"] -->|Calls| B["build_string_map"]
    B -->|Check Cache| C{CacheValid?}
    C -->|Yes| D["LoadCachedStringMap"]
    C -->|No| E["idautils.Strings"]
    E -->|Iterate Strings| F["ida_bytes.get_strlit_contents"]
    F -->|Resolve Xrefs| G["idautils.XrefsTo"]
    G -->|Map func_ea to Strings| H["string_map_dict"]
    H -->|Serialize| I["_serialize_string_map"]
    I -->|Write Cache| J["TempDirCacheFile"]
    
    K["FunctionAnalysisPipeline"] -->|Calls| L["extract_function_strings"]
    L -->|Iterate Items| M["idautils.FuncItems"]
    M -->|Inspect Outbound| N["idautils.XrefsFrom"]
    N -->|Filter & Decode| O["UniqueFunctionStringsList"]

    sub-graph CodeEntitySpace
        B
        D
        E
        F
        G
        H
        I
        L
        M
        N
        O
    end
```
Sources: `[deep_extract/string_analysis.py:33-163]()`

---

## Serialization and Caps

Because string maps can grow exceptionally large in complex binaries, output generation and database storage rely on robust serialization and truncation wrappers.

### Map Serialization Format
String maps maintain integer function addresses as keys and sets of strings as values. JSON serialization requires string keys and sorted lists:

```python
def _serialize_string_map(string_map: Dict[int, Set[str]]) -> str:
    serializable = {str(k): sorted(v) for k, v in string_map.items()}
    return json.dumps(serializable, ensure_ascii=False)
```
*File Reference:* `[deep_extract/string_analysis.py:21-25]()`

### Bounded Storage & Truncation
When strings are stored in SQLite via DeepExtract's persistence layer, they pass through `to_json_safe` (`deep_extract/json_safety.py`). This guarantees compliance with strict size bounds:
* **Max String Length**: Defaults to 100,000 characters per string `[deep_extract/json_safety.py:23]()`.
* **List and Dictionary Limits**: Max list items capped at 10,000; dictionary keys capped at 5,000 `[deep_extract/json_safety.py:21-22]`.
* **Byte Size Enforcements**: If serialized JSON fields exceed 50MB (`DEFAULT_MAX_BYTES`), progressive binary-search truncation strategies are applied while preserving top-level schema types and appending truncation metadata markers `[deep_extract/json_safety.py:20, 106-152]`.

### Data Storage & Serialization Pipeline

```mermaid
graph TD
    A["RawStringLiterals"] -->|extract_function_strings| B["PythonSetOfStrings"]
    B -->|to_json_safe| C["JSONSafetyEnforcer"]
    C -->|Check Size & Bounds| D{ExceedsMaxBytes?}
    D -->|Yes| E["BinarySearchTruncation"]
    D -->|No| F["StandardJSONDump"]
    E -->|Append Metadata| G["TruncatedJSONString"]
    F -->|Valid Payload| H["SQLiteDatabaseStorage"]
    G -->|Valid Payload| H

    sub-graph CodeEntitySpace
        B
        C
        D
        E
        F
        G
        H
    end
```
Sources: `[deep_extract/string_analysis.py:133-163]`, `[deep_extract/json_safety.py:31-156]()`

---

# Page: Data Storage Layer

# Data Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_format_reference.md](docs/data_format_reference.md)

</details>



The Data Storage Layer provides robust, concurrent SQLite persistence for binary context extraction. It manages structured tracking across batch runs via `analyzed_files.db` and stores detailed, function-level analysis and PE metadata in individual per-binary databases [docs/data_format_reference.md:11-18](). The storage architecture ensures safe serialization of complex analysis structures, transaction safety under multi-process batch execution, and forward compatibility through managed schema migrations.

```mermaid
graph TD
    A["BatchOrchestrator"] -->|"Updates Tracking State"| B["analyzed_files.db"]
    C["PEContextExtractor"] -->|"Writes Per-Binary Data"| D["PerBinaryDatabase"]
    D -->|"Stores Metadata"| E["file_info"]
    D -->|"Stores Functions"| F["functions"]
    D -->|"Stores Xrefs"| G["function_xrefs"]
    D -->|"Stores Imports/Globals"| H["imports_globals"]
    
    sub: "Code Entity Space"
    class A,B,C,D,E,F,G,H codeEntity;
```
*Diagram 1: Data Storage Architecture mapping persistence targets to tracking and analysis databases.*
Sources: `docs/data_format_reference.md:11-18`

## Database Schema and Migrations

The storage layer relies on a normalized set of tables to store binary metadata, function characteristics, cross-references, imports, and global variables [docs/data_format_reference.md:11-18](). To accommodate evolving analysis capabilities, databases implement version-controlled schema migrations that validate and upgrade tables across schema versions.

For detailed information on table layouts and migration paths, see [Database Schema and Migrations](#3.1).

Sources: `docs/data_format_reference.md:11-18`

## Connection Management and PRAGMAs

Concurrent binary extraction requires robust database connection handling, particularly when multiple processes or threads interact with shared SQLite resources [docs/data_format_reference.md:11-18](). Connection handlers configure SQLite PRAGMAs—such as Write-Ahead Logging (WAL), cache sizing, and busy timeouts—alongside retry loops and lock takeover semantics to prevent database locking failures [docs/data_format_reference.md:11-18]().

For details on connection defaults and concurrency controls, see [Connection Management and PRAGMAs](#3.2).

Sources: `docs/data_format_reference.md:11-18`

## JSON Safety and Field Limits

Because analysis outputs frequently contain arbitrary strings, deep recursion structures, or large collections (such as string literals, vtables, and loop metrics), the storage layer enforces serialization safety [docs/data_format_reference.md:11-18](). Helper routines sanitize objects into JSON-compatible formats, apply truncation strategies, and enforce per-field caps to prevent database bloat and serialization errors [docs/data_format_reference.md:11-18]().

For details on serialization safeguards and field constraints, see [JSON Safety and Field Limits](#3.3).

```mermaid
sequenceDiagram
    participant Analysis as "AnalysisModule"
    participant Sanitizer as "to_json_safe"
    participant Validator as "FieldCapsAndTruncation"
    participant DB as "SQLiteDatabase"
    
    Analysis->>Sanitizer: "RawAnalysisData"
    Sanitizer->>Validator: "SanitizedPythonObject"
    Validator->>DB: "CappedAndTruncatedJSON"
    
    sub: "Serialization Pipeline"
```
*Diagram 2: Serialization and safety pipeline bridging analysis data structures to SQLite storage.*
Sources: `docs/data_format_reference.md:11-18`

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/schema.py](deep_extract/schema.py)
- [docs/data_format_reference.md](docs/data_format_reference.md)
- [tests/test_schema_lifecycle_smoke.py](tests/test_schema_lifecycle_smoke.py)
- [tests/test_schema_v2_to_v3_migration.py](tests/test_schema_v2_to_v3_migration.py)

</details>



## Purpose and Scope

This page details the SQLite data storage layer and schema management architecture implemented in `deep_extract/schema.py`. It covers the logical database design, exact table specifications (`schema_version`, `file_info`, `functions`, `function_xrefs`, `imports`, `globals`), and the versioned migration pipeline (v1 through v3) designed to prevent schema drift and guarantee database integrity across tool upgrades [docs/data_format_reference.md:1-18, deep_extract/schema.py:1-6]().

---

## 1. SQLite Storage Architecture

DeepExtract employs a dual-tier SQLite persistence model to manage batch workflows and individual binary analysis records independently [docs/data_format_reference.md:11-18]().

1. **Tracking Database (`analyzed_files.db`)**: Acts as a centralized registry tracking extraction state, file hashes, and operational metadata across batch runs [docs/data_format_reference.md:15-16]().
2. **Individual Analysis Databases (`extracted_dbs/{base_name}.db`)**: Per-binary isolated SQLite databases that store complete PE headers, disassembled/decompiled functions, cross-references, and deep analysis artifacts [docs/data_format_reference.md:16-17]().

```mermaid
graph TD
    sub5["NL: Central Batch Registry"]
    sub6["NL: Per-Binary Analysis Store"]
    
    sub5 -->|File Tracking| A["analyzed_files.db"]
    sub6 -->|Isolated Extraction| B["extracted_dbs/{base_name}.db"]
    
    B --> C["file_info"]
    B --> D["functions"]
    B --> E["function_xrefs"]
    B --> F["imports"]
    B --> G["globals"]
    B --> H["schema_version"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/data_format_reference.md:11-18](), [deep_extract/schema.py:21-127]()*

---

## 2. Database Schema Specification

The expected SQLite schema is programmatically defined via `get_expected_schema()` in `deep_extract/schema.py` [deep_extract/schema.py:21-127](). Every per-binary database contains six core tables.

### Table Definitions

* **`schema_version`**: Tracks the active database version and migration notes [deep_extract/schema.py:29-34]().
  * Columns: `version INTEGER PRIMARY KEY`, `description TEXT NOT NULL`, `applied_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `migration_notes TEXT` [deep_extract/schema.py:29-34]().
* **`file_info`**: Stores PE metadata, file hashes, security features, version info strings, and TLS callbacks [docs/data_format_reference.md:79-115]().
  * Columns include `file_path TEXT NOT NULL`, `base_dir TEXT NOT NULL`, `file_name TEXT NOT NULL`, `file_size_bytes BIGINT`, `md5_hash TEXT`, `sha256_hash TEXT`, `imports TEXT`, `exports TEXT`, `entry_point JSON`, `sections TEXT`, `pdb_path TEXT`, `rich_header TEXT`, `tls_callbacks TEXT`, `security_features TEXT`, `PRIMARY KEY (file_path)` [deep_extract/schema.py:35-69]().
* **`functions`**: Houses function-level analysis data, signatures, disassembly, decompilation, loop analytics, stack frame details, and security indicators [docs/data_format_reference.md:79-115]().
  * Columns include `function_id INTEGER PRIMARY KEY`, `function_address INTEGER`, `function_end_address INTEGER`, `function_size INTEGER`, `function_flags INTEGER`, `function_signature TEXT NOT NULL`, `mangled_name TEXT NOT NULL`, `function_name TEXT NOT NULL`, `assembly_code TEXT`, `decompiled_code TEXT`, `inbound_xrefs TEXT`, `outbound_xrefs TEXT`, `vtable_contexts TEXT`, `global_var_accesses TEXT`, `dangerous_api_calls TEXT`, `string_literals TEXT`, `stack_frame TEXT`, `loop_analysis TEXT`, `analysis_errors TEXT` [deep_extract/schema.py:70-94]().
* **`function_xrefs`**: Normalized relational cross-reference map between functions and targets [deep_extract/schema.py:95-105]().
  * Columns: `id INTEGER PRIMARY KEY AUTOINCREMENT`, `source_id INTEGER`, `target_id INTEGER`, `target_name TEXT NOT NULL`, `target_module TEXT`, `function_type INTEGER DEFAULT 0`, `xref_type TEXT`, `direction TEXT NOT NULL`, `UNIQUE(source_id, target_id, target_name, target_module, xref_type, direction)` [deep_extract/schema.py:95-105]().
* **`imports`**: Detailed record of imported modules and functions (added in schema v3) [deep_extract/schema.py:18-19, 106-118]().
  * Columns: `id INTEGER PRIMARY KEY AUTOINCREMENT`, `module_name TEXT`, `raw_module_name TEXT`, `is_api_set BOOLEAN`, `is_delay_loaded BOOLEAN`, `function_name TEXT`, `mangled_name TEXT`, `ordinal INTEGER`, `iat_ea INTEGER`, `function_signature_extended TEXT`, `UNIQUE(module_name, mangled_name)` [deep_extract/schema.py:106-118]().
* **`globals`**: Extracted global variables and memory access regions (added in schema v3) [deep_extract/schema.py:18-19, 119-126]().
  * Columns: `ea INTEGER PRIMARY KEY`, `name TEXT`, `size INTEGER`, `section TEXT`, `writable BOOLEAN`, `access_types TEXT` [deep_extract/schema.py:119-126]().

*Sources: [docs/data_format_reference.md:79-115](), [deep_extract/schema.py:21-127]()*

---

## 3. Schema Versioning and Migrations

The database schema version is defined by `CURRENT_SCHEMA_VERSION = 3` [deep_extract/schema.py:17-17](). Migration logic bridges older database versions (v1, v2) up to v3 seamlessly [tests/test_schema_lifecycle_smoke.py:19-46, tests/test_schema_v2_to_v3_migration.py:17-40]().

### Evolution History

* **v1**: Initial baseline release with basic `file_info` and `functions` tables (lacking `function_address` in certain contexts or advanced columns) [tests/test_schema_lifecycle_smoke.py:19-25]().
* **v2**: Intermediate schema incorporating expanded xref handling and refined metadata fields [tests/test_schema_lifecycle_smoke.py:19-25]().
* **v3**: Current schema adding `function_end_address`, `function_size`, and `function_flags` to `functions`, introducing dedicated `imports` and `globals` tables, and adopting `0x<EA>` prefixing for assembly output [deep_extract/schema.py:17-19]().

```mermaid
graph TD
    sub1["NL: Database Connection Check"]
    sub2["NL: Version Verification"]
    sub3["NL: Migration Engine v1->v3"]
    sub4["NL: Structure Validation"]

    sub1 -->|sqlite3.Connection| A["schema.get_current_schema_version"]
    A --> B{"Version Status"}
    
    B -->|v1 or v2| C["schema.migrate_schema"]
    B -->|v3 match| D["schema.validate_schema_structure"]
    B -->|v4 future| E["Reject: Tool Update Required"]
    B -->|Missing| F["Initialize New v3 Database"]
    
    C -->|Apply Alterations| D
    F -->|Create Tables| D
    D -->|Passed| G["Ready For Analysis"]
    D -->|Failed| H["Raise Corruption Error"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [deep_extract/schema.py:130-195](), [tests/test_schema_lifecycle_smoke.py:19-150](), [tests/test_schema_v2_to_v3_migration.py:17-112]()*

*Sources: [deep_extract/schema.py:130-195](), [tests/test_schema_lifecycle_smoke.py:19-150](), [tests/test_schema_v2_to_v3_migration.py:17-112]()*

---

## 4. Key Schema Functions and Lifecycle API

Schema management operations are exposed through several primary functions defined in `deep_extract/schema.py`:

* `get_expected_schema() -> Dict[str, List[str]]`: Returns the authoritative dictionary mapping table names to their column specifications [deep_extract/schema.py:21-27]().
* `get_current_schema_version(conn: sqlite3.Connection) -> Optional[int]`: Queries the `schema_version` table, returning the highest version integer or `None` if uninitialized [deep_extract/schema.py:130-149]().
* `validate_schema_version(conn: sqlite3.Connection, required_version: int) -> Tuple[bool, str]`: Compares the active database version against `CURRENT_SCHEMA_VERSION`, flagging mismatches or outdated tools [deep_extract/schema.py:151-180]().
* `validate_schema_structure(conn: sqlite3.Connection) -> Tuple[bool, List[str]]`: Performs a comprehensive structural check verifying that all expected tables and columns exist in the database [deep_extract/schema.py:182-195]().
* `migrate_schema(conn: sqlite3.Connection, from_version: int, to_version: int) -> bool`: Executes incremental DDL updates (such as adding columns via `ALTER TABLE` or creating new tables like `imports` and `globals`) and updates the `schema_version` tracking table [tests/test_schema_v2_to_v3_migration.py:53-112]().

*Sources: [deep_extract/schema.py:21-195](), [tests/test_schema_v2_to_v3_migration.py:53-112]()*

---

# Page: Connection Management and PRAGMAs

# Connection Management and PRAGMAs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/db_connection.py](deep_extract/db_connection.py)
- [deep_extract/module_profile.py](deep_extract/module_profile.py)
- [tests/test_db_connection.py](tests/test_db_connection.py)

</details>



## Purpose and Scope

This page documents the SQLite connection management subsystem implemented in `deep_extract/db_connection.py`. The subsystem serves as the centralized entry point for establishing database connections across the DeepExtract architecture. It ensures consistent database performance, concurrency control, and transactional safety by enforcing Write-Ahead Logging (WAL) mode, robust locking timeouts, and strict input validation/normalization for all SQLite PRAGMA directives.

Sources: `deep_extract/db_connection.py:1-10`

---

## Default PRAGMA Configuration

The module defines a baseline set of performance and concurrency parameters stored in `_DEFAULT_SQLITE_PRAGMAS`. These defaults are applied to every database handle opened by the extraction pipeline, C++ generator, and module profiler.

*   `journal_mode`: `"WAL"` — Enables Write-Ahead Logging for concurrent readers and a single writer.
*   `synchronous`: `"NORMAL"` — Balances performance and durability by reducing fsync frequency during WAL operations.
*   `cache_size`: `-2000000` — Allocates a negative cache size (interpreted by SQLite as approximately 2 MB of memory per cache page pool).
*   `temp_store`: `"MEMORY"` — Stores temporary tables and indices in RAM to accelerate query performance.
*   `busy_timeout_ms`: `20000` — Sets a 20-second busy timeout to handle lock contention gracefully during heavy concurrent access.

```mermaid
graph TD
    A["DEFAULT_SQLITE_PRAGMAS"] --> B["journal_mode: WAL"]
    A --> C["synchronous: NORMAL"]
    A --> D["cache_size: -2000000"]
    A --> E["temp_store: MEMORY"]
    A --> F["busy_timeout_ms: 20000"]
```
*Figure 1: Default PRAGMA dictionary structure defined in code.*

Sources: `deep_extract/db_connection.py:16-22`

---

## Sanitization and Normalization Logic

To prevent injection attacks, malformed configurations, or invalid database flags, `normalize_sqlite_pragmas()` sanitizes any user-supplied dictionary against strict whitelists before application. 

### Whitelist Specifications
*   **Journal Mode**: Must be one of `{"WAL", "DELETE", "TRUNCATE", "PERSIST", "MEMORY", "OFF"}`. Defaults to `"WAL"` on invalid inputs or exceptions.
*   **Synchronous**: Must be one of `{"OFF", "NORMAL", "FULL", "EXTRA"}`. Defaults to `"NORMAL"`.
*   **Temp Store**: Must be one of `{"DEFAULT", "FILE", "MEMORY"}`. Defaults to `"MEMORY"`.
*   **Cache Size & Busy Timeout**: Coerced to integers. Falls back to default values if conversion fails.

```mermaid
graph TD
    Input["normalize_sqlite_pragmas(pragmas)"] --> Merge["Merge with _DEFAULT_SQLITE_PRAGMAS"]
    Merge --> Validate{"Validate Whitelists & Coerce Types"}
    Validate -->|Valid| Apply["Return Sanitized Dict"]
    Validate -->|Invalid/Garbage| Fallback["Apply Default Fallbacks"]
    Fallback --> Apply
```
*Figure 2: Data flow for `normalize_sqlite_pragmas` input sanitization.*

Sources: `deep_extract/db_connection.py:25-61`, `tests/test_db_connection.py:24-90`

---

## Connection Initialization and Execution Flow

The function `connect_sqlite()` acts as the singular entry point for database opening. It configures the underlying `sqlite3.Connection` object with an `IMMEDIATE` isolation level, disables thread checks (`check_same_thread=False`), and delegates PRAGMA execution to `apply_sqlite_pragmas()`.

```mermaid
sequenceDiagram
    participant Caller as "Caller Module"
    participant Conn as "connect_sqlite()"
    participant Norm as "normalize_sqlite_pragmas()"
    participant Apply as "apply_sqlite_pragmas()"
    participant SQLite as "sqlite3.Connection"

    Caller->>Conn: "connect_sqlite(db_path, pragmas)"
    Conn->>SQLite: "sqlite3.connect(db_path, timeout, isolation_level='IMMEDIATE')"
    Conn->>Norm: "normalize_sqlite_pragmas(pragmas)"
    Norm-->>Conn: "Sanitized PRAGMA dict"
    Conn->>Apply: "apply_sqlite_pragmas(conn, sanitized)"
    Apply->>SQLite: "Execute PRAGMA statements"
    SQLite-->>Conn: "Configured Connection"
    Conn-->>Caller: "Return sqlite3.Connection"
```
*Figure 3: Sequence of operations during database connection establishment.*

Sources: `deep_extract/db_connection.py:64-96`, `tests/test_db_connection.py:110-130`

---

## Concurrency, Locking, and Lock Takeover Semantics

By default, DeepExtract configures SQLite connections with:
1.  **WAL Mode**: Allows multiple concurrent readers to query the database while a write transaction is active.
2.  **Busy Timeout (`20000` ms)**: When a write lock collision occurs, SQLite automatically retries internal operations for up to 20 seconds before raising an operational error (`sqlite3.OperationalError`). This eliminates race conditions during automated batch extraction pipelines where multiple worker processes or analysis threads interact with shared SQLite state.
3.  **Immediate Isolation (`IMMEDIATE`)**: Transactions started via `connect_sqlite` acquire a RESERVED lock immediately, preventing concurrent write transactions from starting and avoiding lock escalation deadlocks.

Sources: `deep_extract/db_connection.py:16-96`, `tests/test_db_connection.py:95-130`

---

# Page: JSON Safety and Field Limits

# JSON Safety and Field Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/json_safety.py](deep_extract/json_safety.py)
- [tests/test_json_safety.py](tests/test_json_safety.py)

</details>



## Purpose and Scope

The `deep_extract.json_safety` module provides robust serialization primitives designed to ensure that complex, deeply nested, and non-standard Python objects can be safely serialized into JSON strings before persistence in the SQLite database layer. Because binary analysis artifacts often yield arbitrary data types, unpredictable string lengths, and massive collections (such as function cross-references or symbol tables), uncontrolled JSON dumps risk database corruption, memory exhaustion, or serialization failures. 

This page details the configuration limits, algorithmic truncation strategies, metadata injection markers, and type-coercion rules implemented in `deep_extract/json_safety.py` [deep_extract/json_safety.py:1-601]().

Sources: `deep_extract/json_safety.py:1-602()`

---

## Default Field Limits and Configuration Constants

To prevent runaway memory consumption and protect SQLite column sizes, `to_json_safe` enforces strict default caps on all serialized fields. These limits can be overridden on a per-call basis or via module constants defined in `deep_extract/json_safety.py` [deep_extract/json_safety.py:19-24]().

| Constant Name | Default Value | Description |
| :--- | :--- | :--- |
| `DEFAULT_MAX_BYTES` | `50 * 1024 * 1024` (50 MB) | Maximum permitted size of the resulting UTF-8 encoded JSON string [deep_extract/json_safety.py:20](). |
| `DEFAULT_MAX_LIST_ITEMS` | `10000` | Maximum number of items allowed in a Python `list` or `set` before count-based truncation [deep_extract/json_safety.py:21](). |
| `DEFAULT_MAX_DICT_KEYS` | `5000` | Maximum number of keys allowed in a Python `dict` before key-based truncation [deep_extract/json_safety.py:22](). |
| `DEFAULT_MAX_STRING_LENGTH` | `100000` (100 KB) | Maximum character length for individual string fields [deep_extract/json_safety.py:23](). |

Sources: `deep_extract/json_safety.py:19-24()`

---

## Serialization Pipeline and Data Flow

When an object is passed to `to_json_safe`, the pipeline executes a multi-stage transformation consisting of type coercion, recursive traversal, structural validation, and size-bound enforcement. If serialization fails or size limits are violated, the function intercepts exceptions and guarantees a valid JSON string output [deep_extract/json_safety.py:31-60]().

### Diagram: Serialization Pipeline Architecture

```mermaid
graph TD
    InputObj["Input Object (obj: Any)"] --> ToJsonSafe["to_json_safe(...)"]
    ToJsonSafe --> MakeSerializable["_make_serializable()"]
    MakeSerializable --> TypeCoercion["Type Coercion (bytes, datetime, Enum, etc.)"]
    TypeCoercion --> StructuralCaps["Apply max_list_items / max_dict_keys / max_string_length"]
    StructuralCaps --> InitialDump["json.dumps()"]
    InitialDump --> SizeCheck{"Exceeds max_bytes?"}
    SizeCheck -- "No" --> ValidJSON["Return Serialized JSON String"]
    SizeCheck -- "Yes" --> TruncationStrategies["Apply Truncation Strategies (Dict key removal / Binary Search list reduction)"]
    TruncationStrategies --> FinalJSON["Return Bounded JSON String with Metadata"]
```
Sources: `deep_extract/json_safety.py:31-156()`

---

## Truncation Strategies and Metadata Markers

When collections or string sizes exceed configured parameters, DeepExtract applies progressive truncation strategies designed to maintain schema stability (preserving dictionaries as dictionaries and lists as lists) while recording inspection markers.

### Metadata Insertion
When truncation occurs, a `_serialization_metadata` dictionary or sentinel object is injected into the payload [deep_extract/json_safety.py:85-102](). This allows downstream consumers and AI agents to recognize that data was omitted due to size constraints.

### Byte-Size Truncation Algorithms
1. **Dictionary Field Pruning (`_truncate_large_dict_fields`)**: If a dictionary JSON representation exceeds `max_bytes`, large nested fields are selectively dropped or truncated [deep_extract/json_safety.py:113-118]().
2. **List Binary-Search Truncation**: If a list exceeds `max_bytes`, the algorithm executes a binary search over the list slice bounds (`lo`, `hi`) to find the maximum number of items that fit within `max_bytes - 1024` (reserving 1KB headroom for metadata markers). A sentinel object is appended containing `_truncated: True`, `original_count`, `shown_count`, and `reason: "byte_size_limit_exceeded"` [deep_extract/json_safety.py:119-152]().

Sources: `deep_extract/json_safety.py:75-156()`

---

## Type Coercion and Schema Stability

The internal recursive function `_make_serializable` normalizes non-JSON types into standard primitives. 

### Diagram: Type Coercion Dispatch Flow

```mermaid
graph TD
    NodeInput["Python Object Node"] --> CheckType{"Determine Type"}
    CheckType -- "bytes (Valid UTF-8)" --> DecodeUTF8["Decode to UTF-8 String"]
    CheckType -- "bytes (Binary/Non-UTF-8)" --> HexFormat["Format as <hex:HEXSTRING>"]
    CheckType -- "set / frozenset" --> SortedList["Convert to Sorted List"]
    CheckType -- "datetime / date" --> ISOString["Convert via .isoformat()"]
    CheckType -- "Decimal" --> FloatVal["Convert to float()"]
    CheckType -- "complex" --> ComplexDict["Map to {'real': r, 'imag': i, '_type': 'complex'}"]
    CheckType -- "Enum / Flag" --> EnumValue["Extract .value bitmask"]
    CheckType -- "Custom Object / Class" --> DictAttrs["Extract __dict__ attributes"]
```
Sources: `deep_extract/json_safety.py:31-180()`, `tests/test_json_safety.py:90-178()`

### Enum Serialization Fix
Special handling is implemented for Python `Enum` and `Flag` subclasses. Standard Python `Flag` members have internal `__dict__` attributes. If the `__dict__` handler executes prior to the `Enum` handler, serialization returns an internal implementation dictionary rather than the expected integer bitmask or scalar value. `json_safety.py` correctly positions the `Enum` evaluation check before the `__dict__` object reflection check [tests/test_json_safety.py:128-178]().

Sources: `deep_extract/json_safety.py:31-180()`, `tests/test_json_safety.py:128-178()`

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/cpp_generator.py](deep_extract/cpp_generator.py)

</details>



The output generation subsystem is responsible for translating the internal SQLite database state and raw binary data into structured, AI-ready artifacts. This includes C++ source files, assembly dumps, function indices, module profiles, and summary documentation. 

For full technical implementation details, refer to the respective child pages:
- C++ generation details: [C++ Generator and Documentation](#4.1)
- Assembly dump generation: [Assembly Generator](#4.2)
- Index and profile schemas: [Function Index and Module Profile](#4.3)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    A["C++ Source Files"] --> B["Module Profile"]
    C["Assembly Dumps"] --> D["Function Index"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    E["CppGenerator"] -->|calls| F["CppGenerator._long_path"]
    E -->|calls| G["CppGenerator._cap_filename_length"]
    E -->|tags| H["CppGenerator._LIBRARY_PATTERNS"]
    I["asm_generator.py"] -->|emits| J["Per-function ASM headers"]
    end

    A -.-> E
    C -.-> I

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [deep_extract/cpp_generator.py:21-95]()

## 4.1 C++ Generator and Documentation

The C++ generation phase converts extracted, decompiled functions into organized C++ source files using `CppGenerator` [deep_extract/cpp_generator.py:21-28]`. It groups functions by class methods or standalone files, applies library tagging (`WIL`, `STL`, `WRL`, `CRT`, `ETW/TraceLogging`) via regex patterns [deep_extract/cpp_generator.py:46-69]`, and manages path lengths via Windows long-path prefixes (`\\?\`) [deep_extract/cpp_generator.py:82-95]`.

For detailed information on grouping logic, library tagging heuristics, long-path handling, and markdown/json summary generation, see [C++ Generator and Documentation](#4.1).

Sources: [deep_extract/cpp_generator.py:21-135]()

## 4.2 Assembly Generator

The assembly generator subsystem (`asm_generator.py`) processes raw disassembly instructions extracted from IDA Pro and serializes them into readable assembly dumps. It applies per-function header metadata, address prefixing, and instruction operand formatting to make the binary context accessible alongside the decompiled C++ output.

For formatting rules, address prefix schemes, and per-function headers, see [Assembly Generator](#4.2).

Sources: [deep_extract/cpp_generator.py:1-135]()

## 4.3 Function Index and Module Profile

DeepExtractIDA emits high-level metadata indices (`function_index.json`) and aggregated module profiles (`module_profile.json`). These artifacts provide downstream AI agents and analysis scripts with structural overviews of the binary, including identity, scale metrics, library dependencies, API usage counts, cyclomatic complexity scores, and security posture evaluations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Artifact Schema Space"]
    K["Module Profile JSON"] --> L["Security Posture"]
    K --> M["Library Breakdown"]
    N["Function Index JSON"] --> O["Function Metadata"]
    end

    subgraph CodeEntitySpace["Extraction & Serialization"]
    P["CppGenerator.generate_cpp_files"] -->|writes| Q["file_info.md"]
    P -->|writes| R["function_index.json"]
    end

    K -.-> P
    N -.-> P

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [deep_extract/cpp_generator.py:137-158]()

For the complete schema specifications of `function_index.json` and `module_profile.json`, see [Function Index and Module Profile](#4.3).

Sources: [deep_extract/cpp_generator.py:137-158]()

---

# Page: C++ Generator and Documentation

# C++ Generator and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/cpp_generator.py](deep_extract/cpp_generator.py)
- [docs/file_info_format_reference.md](docs/file_info_format_reference.md)
- [tests/test_cpp_generator.py](tests/test_cpp_generator.py)

</details>



## Purpose and Scope

The `CppGenerator` subsystem is responsible for transforming extracted, decompiled Hex-Rays C++ functions and binary metadata from the SQLite database into organized, human-readable C++ source files, structured Markdown summaries (`file_info.md`), and machine-readable JSON indexes (`file_info.json`). This component handles Windows long-path normalization, strict filename sanitization, intelligent library tagging (WIL, STL, WRL, CRT, ETW), and line-budget grouping to keep generated file counts manageable.

Sources: `deep_extract/cpp_generator.py:1-48`, `docs/file_info_format_reference.md:1-22`

---

## `CppGenerator` Architecture and Initialization

The core logic resides in the `CppGenerator` class defined in `deep_extract/cpp_generator.py`. During initialization, it receives the target output directory and module name, immediately ensuring the directory structure exists while neutralizing Windows path length restrictions `[deep_extract/cpp_generator.py:21-28]`.

```mermaid
graph TD
    A["MainPipeline"] -->|"Passes DB Rows"| B["CppGenerator.__init__"]
    B --> C["CppGenerator._long_path"]
    C -->|"Applies \\\\?\\ Prefix"| D["pathlib.Path.mkdir"]
    D --> E["Output Directory Ready"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Initialization and long-path setup flow in `CppGenerator`.*

Sources: `deep_extract/cpp_generator.py:21-29`

---

## Long-Path Handling and Filename Capping

Operating on Windows systems frequently exposes extraction pipelines to the legacy `MAX_PATH` limitation of 260 characters. `CppGenerator` mitigates this via two static mechanisms:

1. **`_long_path(p: pathlib.Path) -> pathlib.Path`**: On Windows (`sys.platform == "win32"`), resolves absolute paths and prepends the `\\?\` prefix if not already present, allowing path lengths up to 32,767 characters `[deep_extract/cpp_generator.py:82-94]`.
2. **`_cap_filename_length(base_filename: str, output_dir)`**: Dynamically computes the maximum allowable filename length based on the absolute path of `output_dir`, reserving space for the `.cpp` extension, separators, and worst-case counter suffixes (`_9999.cpp`). If the base name exceeds the computed limit (or the static `MAX_BASE_FILENAME_LENGTH` of `200`), it truncates the name and appends a 10-character MD5 hash suffix to guarantee uniqueness `[deep_extract/cpp_generator.py:30-37, 97-135]`.
3. **`sanitize_filename(name: str) -> str`**: Replaces C++ scope resolution operators (`::`) with underscores (`_`), filters out characters outside `[a-zA-Z0-9_.-]`, and clips strings to 100 characters `[deep_extract/cpp_generator.py:71-79]`.

```mermaid
graph TD
    A["Input Filename"] --> B["CppGenerator.sanitize_filename"]
    B --> C{"Exceeds Limit?"}
    C -->|Yes| D["Compute MD5 Hash (10 chars)"]
    D --> E["Truncate & Append Hash"]
    C -->|No| F["Use Base Filename"]
    E --> G["Path-Aware Windows MAX_PATH Check"]
    F --> G
    G --> H["Final Safe Filename"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Filename sanitization and length-capping decision tree.*

Sources: `deep_extract/cpp_generator.py:30-135`, `tests/test_cpp_generator.py:32-87`

---

## Library Tagging and Boilerplate Recognition

To assist reverse engineers in distinguishing proprietary application logic from standard third-party frameworks, `CppGenerator` matches display and mangled function names against a predefined list of library signatures (`_LIBRARY_PATTERNS`) `[deep_extract/cpp_generator.py:46-69]`.

| Pattern Substring / Mangled Marker | Assigned Tag Label | Category / Framework |
| :--- | :--- | :--- |
| `wil::`, `wistd::`, `@wil@@`, `@wistd@@` | `WIL` | Windows Implementation Library |
| `std::`, `stdext::`, `@std@@`, `@stdext@@` | `STL` | C++ Standard Template Library |
| `Microsoft::WRL::` | `WRL` | Windows Runtime C++ Template Library |
| `__scrt_`, `__acrt_`, `_CRT_` | `CRT` | C/C++ Runtime Support & Startup |
| `_tlgWrite`, `TraceLoggingCorrelationVector::` | `ETW/TraceLogging` | Event Tracing for Windows / TraceLogging |

Sources: `deep_extract/cpp_generator.py:46-69`, `tests/test_cpp_generator.py:93-130`

---

## Grouping and Code Packaging Strategy

Rather than generating individual files per function (which results in filesystem overhead for large binaries), `CppGenerator` aggregates functions into combined compilation units targeting **450 to 500 lines** per file `[docs/file_info_format_reference.md:25]`:

- **Class Methods**: Grouped by class name into `{module_name}_{class}_group_{n}.cpp` files, ordered alphabetically `[docs/file_info_format_reference.md:27]`.
- **Standalone Functions**: Grouped into `{module_name}_standalone_group_{n}.cpp` files, ordered alphabetically `[docs/file_info_format_reference.md:28]`.

Each generated function block is prepended with a comment header specifying its display name, mangled name, library tag (if matched), and base or extended function signature `[docs/file_info_format_reference.md:32]`.

Sources: `deep_extract/cpp_generator.py:39-44`, `docs/file_info_format_reference.md:23-34`

---

## Documentation Reports Generation (`file_info.md` & `file_info.json`)

When C++ generation is enabled and at least one function possesses usable decompiled output, DeepExtractIDA produces two companion analysis reports in the per-module output directory `{cpp_output_dir}/{module_name}/`:

1. **`file_info.md`**: A human-readable Markdown summary containing basic file metrics, PE version resources, compiler compilation timestamps, PDB paths, security feature states (ASLR, DEP, CFG, SEH), imports/exports, Rich header telemetry, TLS callbacks, and truncated function lists `[docs/file_info_format_reference.md:1-61]`.
2. **`file_info.json`**: A structured JSON counterpart adhering to a fixed schema (including `module_name`, `basic_file_info`, `pe_version_info`, `pe_metadata`, `entry_points`, `imports`, and function indices) designed for downstream automation and AI agent ingestion `[docs/file_info_format_reference.md:64-135]`.

Sources: `docs/file_info_format_reference.md:1-135`

---

## Sources

- `deep_extract/cpp_generator.py`
- `docs/file_info_format_reference.md`
- `tests/test_cpp_generator.py`

---

# Page: Assembly Generator

# Assembly Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/asm_generator.py](deep_extract/asm_generator.py)
- [tests/test_asm_generator_address_smoke.py](tests/test_asm_generator_address_smoke.py)
- [tests/test_asm_generator_formatting.py](tests/test_asm_generator_formatting.py)

</details>



## Purpose and Scope

The Assembly Generator module, implemented in `deep_extract/asm_generator.py`, converts extracted binary assembly code and metadata into structured, AI-ready `.asm` files. It organizes disassembly by class membership, standalone routines, and library/CRT functions, prefixing individual functions with detailed header blocks containing cross-references, string literals, and dangerous API calls to facilitate efficient navigation by downstream AI agents [deep_extract/asm_generator.py:1-9]().

Sources: `deep_extract/asm_generator.py:1-9`

---

## Architecture and Core Class Structure

The core engine is the `AsmGenerator` class, which initializes with an output directory and a target binary module name [deep_extract/asm_generator.py:21-31](). It delegates filename sanitization, long-path resolution, and length capping directly to `CppGenerator` statics [deep_extract/asm_generator.py:36-48]().

```mermaid
graph TD
    sub5[""AsmGenerator""]
    sub5 -->|"init"| sub6[""__init__(output_dir, module_name)""]
    sub5 -->|"delegates path/sanitization"| sub7[""CppGenerator""]
    sub6 -->|"creates dir"| sub8[""_long_path()""]

    Sources: deep_extract/asm_generator.py:21-48
```

Sources: `deep_extract/asm_generator.py:21-48`

---

## Function Categorization and Grouping Pipeline

The public entry point `generate_asm_files()` orchestrates the transformation pipeline by first categorizing all input functions into three distinct buckets: class methods, standalone functions, and library/CRT functions [deep_extract/asm_generator.py:53-113]().

```mermaid
graph TD
    sub1[""generate_asm_files""] -->|"calls"| sub2[""_categorize_functions""]
    sub2 -->|"splits"| sub3[""Class Methods""]
    sub2 -->|"splits"| sub4[""Standalone Functions""]
    sub2 -->|"splits"| sub5[""Library Functions""]
    sub3 -->|"calls"| sub6[""_generate_class_asm_files""]
    sub4 -->|"calls"| sub7[""_generate_standalone_asm_files""]
    sub5 -->|"calls"| sub8[""_generate_library_asm_file""]

    Sources: deep_extract/asm_generator.py:53-113
```

Functions are separated using library matching (`CppGenerator._detect_library_tag()`) and class-method regular expression matching (`r'^(\w+)::~?(\w+)'`) [deep_extract/asm_generator.py:100-110](). Functions lacking assembly code are dropped [deep_extract/asm_generator.py:96-98](). 

To manage context sizes for AI consumption, groups are formed based on target line budgets defined by `ASM_GROUP_TARGET_LINES` (2500) and `ASM_GROUP_MIN_LINES` (2000) [deep_extract/asm_generator.py:24-25]().

Sources: `deep_extract/asm_generator.py:21-113`, `deep_extract/asm_generator.py:119-181`

---

## Output Format and Per-Function Headers

Each generated `.asm` file contains file-level metadata headers followed by individual functions. Every function block is preceded by a structured header containing:
- Disassembly address (`function_address`) formatted in hex or marked as unknown if missing [tests/test_asm_generator_address_smoke.py:9-11]()
- Function ID (`function_id`)
- Simple inbound and outbound cross-references (`_format_xrefs`)
- String literals (`_format_strings`) with length capping and truncation markers (`... (+N more)`)
- Dangerous API calls (`_format_dangerous_apis`) [tests/test_asm_generator_formatting.py:9-11]()

Sources: `tests/test_asm_generator_address_smoke.py:1-15`, `tests/test_asm_generator_formatting.py:1-15`

---

## Indexing and Index Merging

As files are generated, `_index_functions()` records function metadata (including address hex strings or `None`, and assembly file assignments) into an in-memory index structure [tests/test_asm_generator_address_smoke.py:12-14](). The `merge_into_function_index()` method merges this ASM-derived index with existing C++-path entries, backfilling addresses without overwriting real addresses with `None` values [tests/test_asm_generator_address_smoke.py:13-14]().

Sources: `tests/test_asm_generator_address_smoke.py:1-14`

---

# Page: Function Index and Module Profile

# Function Index and Module Profile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/db_connection.py](deep_extract/db_connection.py)
- [deep_extract/gui_dialog.py](deep_extract/gui_dialog.py)
- [deep_extract/module_profile.py](deep_extract/module_profile.py)
- [docs/function_index_format_reference.md](docs/function_index_format_reference.md)
- [docs/module_profile_format_reference.md](docs/module_profile_format_reference.md)

</details>



## Purpose and Scope

This document specifies the internal architecture, JSON schemas, generation mechanics, and data flow for two critical pre-computed artifacts produced by DeepExtract: `function_index.json` and `module_profile.json`. 

These files bridge the gap between raw SQLite storage (`functions` and `file_info` tables) and high-level AI agents or orchestration pipelines. By serializing lightweight function mappings and comprehensive module fingerprints, downstream consumers (such as LangGraph agents, Claude code review flows, or batch reporting tools) can query identity, scale, library composition, API surface, complexity characteristics, and security posture without scanning hundreds of generated `.cpp` files or issuing repetitive database queries.

Sources: `docs/function_index_format_reference.md:1-14]`, `docs/module_profile_format_reference.md:1-10]()`

---

## 1. Function Index (`function_index.json`) Architecture

The `function_index.json` artifact provides a fast, O(1) lookup index mapping each function name to the generated C++ source file(s) that contain it, along with structural metadata like `function_id`, availability flags, and library tags.

### File Locations and Sanitization

The index is written to the per-module output directory during C++ and report generation (triggered via flags such as `--generate-cpp`):
- Default path: `{cpp_output_dir}/{module_name}/function_index.json` [docs/function_index_format_reference.md:13-19]()
- The `{module_name}` string is derived from the target PE binary file name via `{stem}_{extension}` (without the leading dot) and sanitized using `CppGenerator.sanitize_filename()` (replacing `::` with `_`, stripping non-alphanumeric characters except `_`, `-`, `.`, and truncating to 100 characters) [docs/function_index_format_reference.md:15-16]().

### JSON Schema Specification

The root object is a dictionary keyed by function name (`functions.function_name`), encompassing both successfully decompiled functions and those where decompilation failed [docs/function_index_format_reference.md:31-41]():

```json
{
  "<function_name>": {
    "files": ["string", ...],
    "library": "WIL | STL | WRL | CRT | ETW/TraceLogging | null",
    "function_id": 123,
    "has_decompiled": true,
    "has_assembly": true
  }
}
```

- **`files`**: A list of `.cpp` filenames containing the function. Most functions reside in a single file; duplicate demangled names across different code groups map to multiple files. Empty (`[]`) if decompilation failed [docs/function_index_format_reference.md:46]().
- **`library`**: Classification tag identifying runtime boilerplate (`WIL`, `STL`, `WRL`, `CRT`, `ETW/TraceLogging`, or `null` for application code) [docs/function_index_format_reference.md:47-53]().
- **`function_id`**: Integer primary key from the `functions` table (assigned sequentially in address order, not a memory address) [docs/function_index_format_reference.md:54]().
- **`has_decompiled` / `has_assembly`**: Boolean flags indicating output availability [docs/function_index_format_reference.md:56-57]().

> **ASM Index Variant**: When running with `--generate-asm`, the dictionary keys use `asm_files` instead of `files`, omit `has_decompiled`, and include a true base `address` field (e.g., `"0x1401F0CC8"`) [docs/function_index_format_reference.md:59]().

```mermaid
graph TD
    DB["SQLite DB: functions table"] -->|Query function_id, name, tags| Gen["CppGenerator / Indexer"]
    Gen -->|Sanitize filename| FName["module_name_dir/function_index.json"]
    FName -->|O(1) Function Lookup| AI["AI Agents / LLM Context"]
    AI -->|Fetch Source Files| CppFiles["Generated .cpp Files"]

    subschain["Sources"]
    classDef sourceClass fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: `docs/function_index_format_reference.md:1-114]()`, `deep_extract/db_connection.py:74-96]()`

---

## 2. Module Profile (`module_profile.json`) Structure

Unlike `function_index.json`, `module_profile.json` is generated **unconditionally** after function extraction completes—requiring no explicit `--generate-cpp` flag. It reads exclusively from the per-module SQLite database (`file_info` and `functions` tables) using centralized connection routines (`connect_sqlite` with WAL mode) [deep_extract/module_profile.py:4-8](), [deep_extract/db_connection.py:74-96]().

### Top-Level Sections

The profile contains six primary JSON sections summarizing the module fingerprint [docs/module_profile_format_reference.md:26-94]():

```mermaid
graph TD
    MP["module_profile.json"] --> Identity["identity"]
    MP --> Scale["scale"]
    MP --> Library["library_profile"]
    MP --> API["api_profile"]
    MP --> Complexity["complexity_profile"]
    MP --> Security["security_posture"]

    Identity -->|module_name, file_name, company, version| FileInfo["file_info table"]
    Scale -->|total_functions, named_functions, class_count| FuncTable["functions table"]
    Library -->|noise_ratio, breakdown| FuncTable
    API -->|dangerous_api_functions, crypto_api_count| FuncTable
    Complexity -->|total_loops, avg_asm_size| FuncTable
    Security -->|aslr, dep, cfg, canary_coverage_pct| FileInfo

    subschain["Sources"]
```
Sources: `deep_extract/module_profile.py:1-233]`, `docs/module_profile_format_reference.md:1-273]()`

---

### Section Details & Implementation Logic

#### 1. Identity (`identity`)
Extracted directly from the `file_info` table to identify metadata [docs/module_profile_format_reference.md:100-108]():
- `module_name`: Sanitized module name string.
- `file_name`: Original PE header file name.
- `description`: PE version resource file description.
- `company`: PE version resource company name.
- `version`: File version (falling back to product version if omitted).

#### 2. Scale (`scale`)
Aggregates table row counts and naming metrics from the `functions` table [docs/module_profile_format_reference.md:110-120]():
- `total_functions`: Total row count in `functions`.
- `named_functions`: Functions whose names do *not* start with IDA's default `sub_` prefix.
- `unnamed_sub_functions`: Count of anonymous subroutines.
- `with_decompiled` / `with_assembly`: Availability metrics.
- `class_count`: Number of distinct C++ class scopes derived from `::` delimiters in function names.
- `export_count`: Count of items in `file_info.exports`.

#### 3. Library Profile (`library_profile`)
Calculates the ratio of boilerplate framework code to custom application code [docs/module_profile_format_reference.md:122-132]():
- `app_functions`: Functions with no matched library tag.
- `library_functions`: Functions matching `WIL`, `STL`, `WRL`, `CRT`, or `ETW/TraceLogging`.
- `noise_ratio`: Computed as `library_functions / total_functions` (rounded to 3 decimal places).

#### 4. API Profile (`api_profile`)
Scans function-level `dangerous_api_calls` JSON columns and matches names against pattern tuples defined in `module_profile.py` [deep_extract/module_profile.py:35-187](), [docs/module_profile_format_reference.md:133-148]():

```mermaid
graph LR
    API["API Name String"] --> MatchSecurity["_api_matches_any()"]
    MatchSecurity -->|Matches _SECURITY_API_PATTERNS| SecCount["security_api_count"]
    MatchSecurity -->|Matches _CRYPTO_API_PATTERNS| CryptoCount["crypto_api_count"]
    MatchSecurity -->|Matches _COM_API_PATTERNS| ComCount["com_api_count"]
    MatchSecurity -->|Matches _RPC_API_PATTERNS| RpcCount["rpc_api_count"]
    MatchSecurity -->|Matches _WINRT_API_PATTERNS| WinRTCount["winrt_api_count"]
    MatchSecurity -->|Matches _NAMED_PIPE_API_PATTERNS| PipeCount["named_pipe_api_count"]
    MatchSecurity -->|Matches _PROCESS_API_PATTERNS| ProcCount["process_api_count"]

    subschain["Sources"]
```
Sources: `deep_extract/module_profile.py:35-188]`, `docs/module_profile_format_reference.md:133-175]()`

#### 5. Complexity Profile (`complexity_profile`)
Computes cyclomatic and structural instruction bounds from stored function records [docs/module_profile_format_reference.md:79-85]():
- `functions_with_loops`: Count of functions containing identified control flow loops.
- `total_loops`: Sum of all loop structures detected.
- `avg_asm_size` / `max_asm_size`: Assembly instruction footprint metrics.
- `functions_over_500_instructions`: Functions exceeding high instruction density thresholds.

#### 6. Security Posture (`security_posture`)
Summarizes PE mitigation flags and compiler protections [docs/module_profile_format_reference.md:86-92]():
- `aslr`: Address Space Layout Randomization flag.
- `dep`: Data Execution Prevention flag.
- `cfg`: Control Flow Guard presence.
- `seh`: Structured Exception Handling metadata.
- `canary_coverage_pct`: Proportion of functions implementing stack security cookies.

Sources: `deep_extract/module_profile.py:1-233]`, `docs/module_profile_format_reference.md:1-273]()`

---

## 3. Database Connection Management

Both the index generation and profile building stages utilize centralized SQLite connection routines defined in `deep_extract/db_connection.py` [deep_extract/db_connection.py:1-105](). 

To prevent database contention across concurrent headless batch workers or internal analysis phases, connections enforce **Write-Ahead Logging (WAL)** mode, a 20-second busy timeout, and memory-backed temporary storage [deep_extract/db_connection.py:16-22]():

```python
_DEFAULT_SQLITE_PRAGMAS: Dict[str, Any] = {
    "journal_mode": "WAL",
    "synchronous": "NORMAL",
    "cache_size": -2000000,
    "temp_store": "MEMORY",
    "busy_timeout_ms": 20000,
}
```

When generating profiles or function indices, `connect_sqlite()` is invoked to obtain an isolated thread-safe handle:
```python
conn = _connect_sqlite(db_path, timeout_seconds=20.0, isolation_level="IMMEDIATE")
```
[deep_extract/module_profile.py:24](), [deep_extract/db_connection.py:74-95]()

Sources: `deep_extract/db_connection.py:1-105]`, `deep_extract/module_profile.py:15-26]()`

---

# Page: Batch Automation

# Batch Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headless_batch_extractor.ps1](headless_batch_extractor.ps1)

</details>



## Purpose and Scope

The batch automation subsystem provides large-scale headless orchestration for processing Portable Executable (PE) binaries via IDA Pro. Driven primarily by the `headless_batch_extractor.ps1` script [headless_batch_extractor.ps1:1-78] and coordinated with incremental state checking and AI runtime integrations, this layer enables automated parallel analysis of directories, file lists, or active process IDs.

For deep technical details, parameter definitions, symbol configuration, and runtime hooks, refer to the child pages:
- [headless_batch_extractor.ps1 Reference](#5.1)
- [Symbols and Incremental State Tracking](#5.2)
- [AI Runtime Integration](#5.3)

---

## 5.1 Headless Batch Orchestration Reference

The PowerShell orchestration engine manages parallel IDA Pro processes, argument validation, process pooling, timeout handling, and aggregated reporting [headless_batch_extractor.ps1:1-151]. It exposes multiple parameter sets (`Directory`, `FileList`, and `Pid`) allowing operators to target flat directories, recursive directory structures, text-based file lists, or live memory spaces [headless_batch_extractor.ps1:80-108].

```mermaid
graph TD
    sub51["Batch Orchestration Subsystem"]
    sub51 --> ParamSet["Parameter Sets: Directory, FileList, Pid" [headless_batch_extractor.ps1:80-108]]
    sub51 --> ProcPool["Process Pool: MaxConcurrentProcesses" [headless_batch_extractor.ps1:121-123]]
    sub51 --> TimeoutMgr["Timeout & Health: TimeoutHours" [headless_batch_extractor.ps1:125-127]]
    sub51 --> ReportGen["Reporting: extraction_report.json"]

    style sub51 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.1: High-level structure of the batch execution pipeline.*

For complete details on parameter configurations, concurrency limits, IDA path auto-detection, process pooling logic, exit codes, and the final extraction report structure, see [headless_batch_extractor.ps1 Reference](#5.1).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:1-151]

---

## 5.2 Symbols and Incremental State Tracking

Large-scale extraction campaigns require robust symbol resolution and state deduplication to avoid redundant analysis of previously processed binaries. The automation framework integrates with Windows SDK debugging tools (`symchk.exe`), manages `_NT_SYMBOL_PATH` environments, and consults SQLite-backed tracking databases to determine skip states.

```mermaid
graph TD
    sub52["Symbol & State Engine"]
    sub52 --> SymChk["Symbol Retrieval: symchk.exe & SymbolStorePath" [headless_batch_extractor.ps1:49-56]]
    sub52 --> SkipLogic["Incremental Skip: analyzed_files.db & check_analyzed_files.py"]
    sub52 --> IdbCache["Cache Layer: IDB Cache Management" [headless_batch_extractor.ps1:26-26]]

    style sub52 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.2: Integration of symbol resolution and incremental skipping mechanisms.*

For details on `symchk`-based PDB downloading, environment variable configuration, `analyzed_files.db` skip logic, and IDB caching strategies, see [Symbols and Incremental State Tracking](#5.2).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:46-57]

---

## 5.3 AI Runtime Integration

To bridge traditional binary analysis outputs with modern large language model (LLM) agents, the batch system supports AI runtime flags (such as `-EnableAI` / `--enable-ai`). These options populate context files, define agent rules and slash commands, and format extracted databases for consumption by Model Context Protocol (MCP) servers or LangGraph pipelines.

```mermaid
graph TD
    sub53["AI Runtime Subsystem"]
    sub53 --> FlagHandler["CLI Flag: -EnableAI / --enable-ai"]
    sub53 --> AgentRules["Context Files: CLAUDE.md & Agent Rules"]
    sub53 --> PipelineConsumers["Downstream Consumers: MCP / LangGraph Integration"]

    style sub53 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.3: Flow from AI enablement flags to downstream agent runtime consumers.*

For full instructions on configuring runtime flags, generating rules, and connecting outputs to AI agent orchestration frameworks, see [AI Runtime Integration](#5.3).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:1-151]

---

# Page: headless_batch_extractor.ps1 Reference

# headless_batch_extractor.ps1 Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_format_reference.md](docs/data_format_reference.md)
- [headless_batch_extractor.ps1](headless_batch_extractor.ps1)

</details>



## Purpose and Scope

The `headless_batch_extractor.ps1` script is the primary PowerShell orchestration engine for large-scale, automated PE binary analysis using IDA Pro in headless mode (`idat.exe` or `idat64.exe`) [headless_batch_extractor.ps1:1-8](). It manages concurrent process pools, parameter sets for diverse ingestion pipelines (directory scans, explicit file lists, or live process PIDs), automated symbol downloading, error recovery, per-process timeouts, and the aggregation of results into SQLite databases along with a structured JSON summary report (`extraction_report.json`) [headless_batch_extractor.ps1:10-77, docs/data_format_reference.md:21-32]().

Sources: `headless_batch_extractor.ps1:1-78`, `docs/data_format_reference.md:19-32`

---

## Parameter Sets and Configuration

The script leverages PowerShell's `[CmdletBinding]` attribute with explicit `ParameterSetName` configurations to enforce mutually exclusive input sources while allowing uniform control over concurrency, storage, and feature flags [headless_batch_extractor.ps1:80-111].

### Supported Parameter Sets

| Parameter Set Name | Mandatory Parameters | Optional Parameters / Modifiers | Description |
| :--- | :--- | :--- | :--- |
| `Directory` [headless_batch_extractor.ps1:80]() | `$StorageDir` [headless_batch_extractor.ps1:105]() | `$ExtractDir`, `$ExtractDirRecursive`, Analysis Feature Flags [headless_batch_extractor.ps1:83-88, 140-151] | Scans flat or recursive directory paths for PE binaries (`.exe`, `.dll`, `.sys`). |
| `FileList` [headless_batch_extractor.ps1:90]() | `$FilesToAnalyze`, `$StorageDir` [headless_batch_extractor.ps1:91, 106]() | Analysis Feature Flags [headless_batch_extractor.ps1:140-151]() | Processes an explicit text file containing absolute or relative PE file paths (one per line) [headless_batch_extractor.ps1:18-20](). |
| `Pid` [headless_batch_extractor.ps1:100]() | `$TargetPid`, `$StorageDir` [headless_batch_extractor.ps1:101, 107]() | Analysis Feature Flags [headless_batch_extractor.ps1:140-151]() | Extracts loaded modules from one or more running Process IDs (PIDs), merging and deduplicating modules [headless_batch_extractor.ps1:21-24](). |
| `Help` [headless_batch_extractor.ps1:108]() | `$StorageDir` (Optional/Alias) [headless_batch_extractor.ps1:108]() | `-Help`, `-?`, `-h` [headless_batch_extractor.ps1:136-138]() | Displays comprehensive usage examples and parameter documentation [headless_batch_extractor.ps1:43-77](). |

### Validation and Script Rules
- **File List Validation**: The `$FilesToAnalyze` parameter uses a validation script block (`[ValidateScript]`) to ensure the target text file exists on disk prior to execution [headless_batch_extractor.ps1:92-97].
- **IDA Path Validation**: The `$IdaPath` parameter validates that the specified executable exists when provided, falling back to registry/default path auto-detection if omitted [headless_batch_extractor.ps1:113-119].
- **Concurrency & Timeouts**: `$MaxConcurrentProcesses` is constrained between `1` and `32` via `[ValidateRange(1, 32)]` [headless_batch_extractor.ps1:121-123], and `$TimeoutHours` defines the upper bound for any single IDA worker execution [headless_batch_extractor.ps1:125-127].

```mermaid
graph TD
    sub51_PS["headless_batch_extractor.ps1"] --> sub51_Dir["Directory Set (-ExtractDir / -ExtractDirRecursive)"]
    sub51_PS --> sub51_File["FileList Set (-FilesToAnalyze)"]
    sub51_PS --> sub51_Pid["Pid Set (-TargetPid)"]
    sub51_PS --> sub51_Help["Help Set (-Help)"]

    sub51_File --> sub51_Val["Validate-Path Check"]
    sub51_Dir --> sub51_Pool["Process Pooling & Concurrency (-MaxConcurrentProcesses)"]
    sub51_Pid --> sub51_Pool
    sub51_File --> sub51_Pool

    sub51_Pool --> sub51_Timeout["Timeout Enforcement (-TimeoutHours)"]
    sub51_Timeout --> sub51_Report["Write-ExtractionReport"]
```
*Sources: `headless_batch_extractor.ps1:80-151`*

---

## IDA Auto-Detection and Process Pooling

The orchestrator dynamically locates the appropriate IDA Pro 9.x binary (`idat.exe` or `idat64.exe`) if `$IdaPath` is not explicitly provided [headless_batch_extractor.ps1:28-30]. It queries standard installation directories and registry keys to find the latest available version.

### Concurrency Architecture
- **Process Pool Management**: The script coordinates multiple background jobs or runspaces up to the limit defined by `$MaxConcurrentProcesses` (default: `4`) [headless_batch_extractor.ps1:31-32, 121-123].
- **Worker Isolation**: Each PE file is processed in an independent IDA headless worker instance. This isolates potential memory corruption, infinite loops, or fatal Python exceptions within the plugin context from crashing the master batch orchestrator.
- **Cache Directories**: Intermediate IDB database files (`.i64`) are directed to the `idb_cache/` subdirectory inside `$StorageDir`, while primary analysis results are committed to SQLite databases under `extracted_dbs/` [docs/data_format_reference.md:21-26].

Sources: `headless_batch_extractor.ps1:28-32`, `docs/data_format_reference.md:21-26`

---

## Concurrency, Timeouts, and Exit Codes

### Timeout Controls
Each IDA process execution is monitored against `$TimeoutHours` (default: `6` hours) [headless_batch_extractor.ps1:34-36, 125-127]. If a binary triggers complex analysis loops or hangs within the Hex-Rays decompiler, the orchestrator forcibly terminates the corresponding process, records the elapsed time and failure reason, and marks the item as timed out in the final report [docs/data_format_reference.md:59-61].

### Exit Code Handling
Worker processes return standard exit codes that dictate categorization within the batch run:
- **`0`**: Successful extraction and persistence.
- **Non-zero / Fatal**: Trapped by the worker wrapper and recorded in `failed_extractions` with the corresponding log file pointer [docs/data_format_reference.md:56-58].
- **Timeout Exceeded**: Process killed by job monitor, categorized under `timed_out_extractions` [docs/data_format_reference.md:59-61].

Sources: `headless_batch_extractor.ps1:34-36`, `docs/data_format_reference.md:45-68`

---

## Batch On-Disk Layout and Extraction Report (`extraction_report.json`)

When `headless_batch_extractor.ps1` executes, it establishes a predictable directory hierarchy within `$StorageDir` [docs/data_format_reference.md:20-30]:

```
{StorageDir}/
├── analyzed_files.db                # Tracking registry used by check_analyzed_files.py
├── extracted_dbs/                   # SQLite analysis databases ({base_name}.db)
├── extracted_code/                  # Generated C++ sources, file_info.md, file_info.json
├── idb_cache/                       # IDA database cache files (.i64)
├── logs/                            # Worker logs and symchk diagnostic logs
├── analyzed_modules_list.txt        # UTF-8 encoded list of successfully processed paths
└── extraction_report.json           # Comprehensive JSON run summary
```

### `extraction_report.json` Schema

The JSON report function (`Write-ExtractionReport`) aggregates metrics across five distinct categories: `successful_extractions`, `failed_extractions`, `timed_out_extractions`, `skipped_files`, and `empty_log_files` [docs/data_format_reference.md:31-68].

```mermaid
graph TD
    sub51_ReportGen["Write-ExtractionReport Function"] --> sub51_Info["extraction_info Metadata"]
    sub51_ReportGen --> sub51_Summary["summary Metrics Counter"]
    
    sub51_Summary --> sub51_Succ["successful_extractions"]
    sub51_Summary --> sub51_Fail["failed_extractions"]
    sub51_Summary --> sub51_Time["timed_out_extractions"]
    sub51_Summary --> sub51_Skip["skipped_files"]
    sub51_Summary --> sub51_Empty["empty_log_files"]

    sub51_Succ --> sub51_FileStruct["{ FileName, DbPath, IdbPath, LogFile }"]
    sub51_Fail --> sub51_FailStruct["{ FileName, ExitCode, LogFile }"]
    sub51_Time --> sub51_TimeStruct["{ FileName, LogFile, ElapsedTime, Reason }"]
```
*Sources: `docs/data_format_reference.md:31-69`*

### Base Name Naming Convention
Per-file base names (`{base_name}`) within batch outputs are deterministically generated via the transformation:
$$\text{{base\_name}} = \text{lowercase}\left(\text{FileName}.\text{Replace}\left(\text{'.'}, \text{'_'}\right) + \text{\_} + \text{md5\_prefix}\right)$$
where `md5_prefix` is the first 10 characters of the file contents' MD5 hash [docs/data_format_reference.md:75]. For example, `kernel32.dll` normalizes to `kernel32_dll_a1b2c3d4e5` [docs/data_format_reference.md:75].

Sources: `docs/data_format_reference.md:19-76`

---

# Page: Symbols and Incremental State Tracking

# Symbols and Incremental State Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/utils/check_analyzed_files.py](deep_extract/utils/check_analyzed_files.py)
- [headless_batch_extractor.ps1](headless_batch_extractor.ps1)

</details>



## Purpose and Scope

This section details how DeepExtract manages symbol resolution (PDB downloading via `symchk.exe` and `_NT_SYMBOL_PATH`) and incremental execution state. By persisting analysis metadata, file hashes, and feature flags in `analyzed_files.db`, and evaluating them via `check_analyzed_files.py`, the batch orchestration engine skips redundant work, handles stale locks, and reuses cached IDA database (`.idb`/`.i64`) files.

---

## Symbol Resolution and PDB Downloading

Before launching headless IDA Pro analysis on PE files, `headless_batch_extractor.ps1` ensures that debugging symbols (PDBs) are available locally. Symbol downloading can be disabled via command-line switches, or customized using dedicated symbol store paths and server URLs.

The configuration parameters for symbol handling include:
- `-NoDownloadSymbols`: Disables automatic symbol retrieval before analysis [headless_batch_extractor.ps1:46-48]().
- `-SymbolStorePath`: Specifies the local directory where PDB files are cached (defaulting to `C:\symbols`) [headless_batch_extractor.ps1:49-50]().
- `-SymchkPath`: Points directly to `symchk.exe` from the Windows SDK Debugging Tools, with automatic detection if omitted [headless_batch_extractor.ps1:51-54]().
- `-SymbolServerUrl`: Configures the upstream symbol server URL (defaulting to Microsoft's public symbol server) [headless_batch_extractor.ps1:55-57]().

When enabled, the batch runner resolves PDBs through `symchk.exe` and configures the `_NT_SYMBOL_PATH` environment variable so that IDA Pro and its debugger/loader components can automatically locate matching symbol files during binary loading and type reconstruction.

```mermaid
graph TD
    A["UserCommandParameters"] -->|"-NoDownloadSymbols / -SymbolStorePath"| B["headless_batch_extractor.ps1"]
    B -->|"LocateOrDetect"| C["symchk.exe"]
    C -->|"QueryUpstream"| D["SymbolServerUrl"]
    D -->|"DownloadPDB"| E["SymbolStorePath"]
    E -->|"SetEnvironment"| F["_NT_SYMBOL_PATH"]
    F -->|"LaunchHeadlessIDA"| G["idat64.exe"]

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        B
        C
        E
        F
        G
    end
```

**Sources:** `headless_batch_extractor.ps1:46-57`

---

## Incremental State Tracking and Skip Logic

To avoid repeating expensive analysis runs on unchanged binaries with identical configuration flags, DeepExtract utilizes an SQLite database named `analyzed_files.db`. The core logic for determining whether a binary requires re-analysis resides in `deep_extract/utils/check_analyzed_files.py`.

### The `check_files_for_analysis` Routine

The function `check_files_for_analysis(common_db_path, candidate_paths, current_flags_json)` evaluates a list of candidate PE files against historical execution records stored in `analyzed_files.db` [deep_extract/utils/check_analyzed_files.py:28-33]().

1. **Database Existence Check**: If `analyzed_files.db` does not exist, all candidate files are flagged for analysis [deep_extract/utils/check_analyzed_files.py:34-37]().
2. **Batch Query**: The script queries the `analyzed_files` table for all valid candidate file paths in a single SQL statement [deep_extract/utils/check_analyzed_files.py:65-73]().
3. **Stale Lock Detection**: If a record has a status of `ANALYZING`, the start timestamp is inspected. If the lock is older than 3 hours (or has a malformed timestamp), it is treated as a stale lock, allowing a new process to take over [deep_extract/utils/check_analyzed_files.py:91-104]().
4. **File Hash Verification**: MD5 and SHA-256 hashes are recalculated for the candidate file and compared against stored hashes (`stored_md5`, `stored_sha256`) [deep_extract/utils/check_analyzed_files.py:107-111]().
5. **Flag Normalization and Comparison**: Analysis feature flags (excluding `force_reanalyze`) are compared as normalized JSON dictionaries to detect if feature toggles changed between runs [deep_extract/utils/check_analyzed_files.py:45-47, 114-120]().

```mermaid
graph TD
    A["CandidateFileList"] -->|PassToScript| B["check_files_for_analysis"]
    B -->|"QueryTable"| C["analyzed_files.db"]
    C -->|"FetchRecord"| D{{"RecordExists?"}}
    D -->|No| E["QueueForAnalysis"]
    D -->|Yes| F{{"Status == ANALYZING & >3h?"}}
    F -->|Yes| E
    F -->|No| G["calculate_file_hashes"]
    G -->|HashMismatch| E
    G -->|HashMatch| H{{"AnalysisFlagsChanged?"}}
    H -->|Yes| E
    H -->|No| I["SkipAnalysisUpToDate"]

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        B
        C
        G
    end
```

**Sources:** `deep_extract/utils/check_analyzed_files.py:9-140`

---

## IDB Cache Management

In addition to tracking analysis state in SQLite, DeepExtract relies on IDA database caching. During batch execution, generated `.idb` or `.i64` files are stored alongside the SQLite storage directory. 

When incremental state tracking confirms that a file's hash and feature flags are unchanged, the existing IDB cache can be reused by headless IDA instances, significantly reducing analysis time for large multi-module datasets or repetitive regression testing workflows. If hashes differ or `-ForceReanalyze` is specified, the cache is bypassed or overwritten.

**Sources:** `headless_batch_extractor.ps1:150-150`, `deep_extract/utils/check_analyzed_files.py:107-111`

---

# Page: AI Runtime Integration

# AI Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [headless_batch_extractor.ps1](headless_batch_extractor.ps1)

</details>



## Purpose and Scope

This page details the AI Runtime Integration features of DeepExtract, enabled via the `-EnableAI` / `--enable-ai` command-line flags. This subsystem bridges compiled binary artifacts with AI coding agents (such as Claude Code, Cursor, and Codex) and agent frameworks (such as Model Context Protocol and LangGraph). It governs how structured outputs—including per-binary SQLite databases, C++ source representations, assembly dumps with enriched metadata headers, and JSON indices—are exposed, queried, and reasoned over by automated reasoning engines.

Sources: `[README.md:1-42]()`, `[headless_batch_extractor.ps1:1-151]()`

---

## CLI Flag Architecture and Runtime Toggles

The runtime integration is activated via configuration flags passed to the extractor pipeline or batch runner. When enabled, the framework adjusts output verbosity, structure formatting, and metadata generation to optimize token efficiency and semantic clarity for LLMs.

```
Title: "AI Flag Processing and Output Routing"
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserCommandPrompt"] -->|"Calls -EnableAI / --enable-ai"| B["headless_batch_extractor.ps1"]
    end
    subgraph "CodeEntitySpace"
    B -->|"Invokes Extraction Pipeline"| C["run_analysis_pipeline"]
    C -->|"Generates Artifacts"| D["sqlite_db"]
    C -->|"Generates Artifacts"| E["cpp_generator.py"]
    C -->|"Generates Artifacts"| F["asm_generator.py"]
    D -->|"Feeds MCP Server"| G["ModelContextProtocol"]
    E -->|"Feeds Agent Context"| H["LangGraphPipeline"]
    F -->|"Feeds Agent Context"| H
    end
```

Sources: `[README.md:15-28]()`, `[headless_batch_extractor.ps1:1-151]()`

---

## Agent Environment Configuration (`CLAUDE.md` and Agent Rules)

DeepExtract integrates with agent environments by supplying configuration patterns (`CLAUDE.md`) that instruct coding assistants on how to query the generated storage layer and source files.

1. **Repository Orientation**: Agents are directed to read `file_info.md` and `module_profile.json` upon initialization to grasp the binary's global security posture (ASLR, DEP, CFG), compiler toolchain (Rich header), and library categorizations (WIL, STL, CRT).
2. **Database Navigation**: Instructions guide agents to execute SQL queries directly against the SQLite database containing tables such as `file_info`, `functions`, and `function_xrefs`.
3. **Source Inspection**: Agents traverse generated C++ files and assembly dumps (`.asm`) containing structured per-function headers that enumerate inbound callers, outbound callees, dangerous API usage, and string literals.

Sources: `[README.md:1-56]()`, `[README.md:83-103]()`

---

## Slash Commands and Tool Interactivity

To streamline reverse engineering workflows, AI runtime environments interface with DeepExtract outputs using specialized command patterns and utility scripts.

```
Title: "Agent Tool Interactivity and Query Flow"
graph TD
    subgraph "NaturalLanguageSpace"
    A["AgentSlashCommand"] -->|"Query Function Xrefs"| B["SQLQueryEngine"]
    A -->|"Search Dangerous APIs"| C["DependencyMatcher"]
    end
    subgraph "CodeEntitySpace"
    B -->|"Queries"| D["functions_table"]
    B -->|"Queries"| E["function_xrefs_table"]
    C -->|"Scans"| F["dangerous_apis.json"]
    D -->|"Returns Results"| G["LLMContextWindow"]
    E -->|"Returns Results"| G
    F -->|"Returns Results"| G
    end
```

- **Querying Call Graphs**: Agents leverage SQL patterns on `function_xrefs` to compute inbound and outbound call relationships without manual graph traversal in IDA GUI.
- **Dangerous API Auditing**: Automated rules scan extracted function records for hits against known high-risk primitives (e.g., `CreateRemoteThread`, `LoadLibraryW`, `VirtualAllocEx`).

Sources: `[README.md:93-103]()`

---

## MCP and LangGraph Consumption of Outputs

Agent frameworks consume DeepExtract structured outputs through standardized runtime layers:

- **Model Context Protocol (MCP)**: Exposes the binary's SQLite databases as structured tool resources, allowing agents to dynamically fetch function disassembly, stack frame metrics, and cross-reference graphs on demand.
- **LangGraph Pipelines**: Orchestrate multi-step vulnerability assessment workflows where an agent first identifies high-risk entry points using `function_index.json` and then performs deep static analysis by reading targeted C++ and assembly files.

Sources: `[README.md:1-42]()`, `[README.md:50-56]()`

---

# Page: Reference Data and Constants

# Reference Data and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/constants.py](deep_extract/constants.py)

</details>



The DeepExtract IDA Pro plugin relies on a centralized repository of tunable parameters, heuristic thresholds, classification flags, and bundled static data files. These reference data structures govern everything from analysis limits and batch sizing to API-set mapping and dangerous function identification. 

This is a parent page providing a high-level overview of the reference data layer. For detailed breakdowns of specific constants, blacklists, or bundled assets, see the child pages:
- [constants.py Tunables and Heuristics](#6.1)
- [Bundled Data and Dependencies](#6.2)

```mermaid
graph TD
    Root["ReferenceDataLayer"] --> Constants["constants.py Tunables"]
    Root --> Bundled["Bundled Data Files"]
    
    Constants --> FunctionFlags["Function Classification FT_*"]
    Constants --> Limits["Analysis & Extraction Limits"]
    Constants --> Sentinels["Decompilation Sentinels"]
    
    Bundled --> ApiSets["apisets.json Mapping"]
    Bundled --> DangApis["dangerous_apis.json"]
    Bundled --> Vendored["Vendored peutils/ordlookup"]

    sub-graph-sources
    classDef default stroke:#000,fill:none;
```
*Sources: [deep_extract/constants.py:1-149]()*

## Natural Language to Code Mapping

The following diagram bridges conceptual data categories to their concrete code entities within the DeepExtract codebase, allowing developers to quickly locate relevant definitions and configuration points.

```mermaid
graph LR
    ConceptClassification["Function Type Flags"] --> CodeFT["deep_extract/constants.py: FT_UNK, FT_GEN, FT_LIB, FT_API, FT_MEM, FT_VTB, FT_SYS"]
    ConceptLimits["Execution & Size Limits"] --> CodeLimits["deep_extract/constants.py: MAX_ASSEMBLY_LINES, DECOMPILATION_TIMEOUT, CACHE_MAX_SIZE"]
    ConceptSentinels["Decompilation Failures"] --> CodeSentinels["deep_extract/constants.py: DECOMPILATION_FAILURE_EXACT, is_decompilation_failure()"]
    ConceptAPIs["API-Set & Security Data"] --> CodeData["deep_extract/data/: apisets.json, dangerous_apis.json"]

    classDef default stroke:#000,fill:none;
```
*Sources: [deep_extract/constants.py:6-80]*

---

## 6.1. constants.py Tunables and Heuristics

The `deep_extract/constants.py` module defines all system-wide magic numbers, thresholds, function classification flags, and fallback error handling sentinels. Centralizing these values prevents hardcoded configurations scattered across analysis passes and ensures consistent behavior between interactive GUI runs and headless automation.

Key areas covered include:
- **Function Type Flags (`FT_*`)**: Integer bitflags like `FT_UNK`, `FT_GEN`, `FT_LIB`, `FT_API`, `FT_MEM`, `FT_VTB`, and `FT_SYS` used across extraction modules to tag function categories [deep_extract/constants.py:6-14]().
- **Analysis and Extraction Limits**: Bounded recursion depths, memory guards such as `MAX_ASSEMBLY_LINES` (900,000 lines), and search ranges [deep_extract/constants.py:19-31]().
- **Decompilation Sentinels and Blacklists**: Error strings (`DECOMPILATION_FAILURE_EXACT`) and module-specific blacklists (`DECOMPILATION_BLACKLIST`) used to skip problematic functions [deep_extract/constants.py:64-115]().

For deep technical specifications, validation scores, and exact threshold values, see [constants.py Tunables and Heuristics](#6.1).

*Sources: [deep_extract/constants.py:1-149]()*

---

## 6.2. Bundled Data and Dependencies

In addition to Python code constants, DeepExtract packages essential JSON datasets and vendored libraries to operate independently of external parsing tools or outdated system libraries.

Key assets include:
- **`apisets.json`**: Maps modern Windows API-Set schema redirects to their concrete DLL targets.
- **`dangerous_apis.json`**: Catalogs high-risk function signatures and dangerous API patterns for security posture evaluations.
- **Vendored Dependencies**: Embedded fallbacks for `pefile`, `peutils`, and `ordlookup` ensuring compatibility across diverse IDA Pro Python environments.

For information on file schemas, lookup mechanisms, and vendored integration, see [Bundled Data and Dependencies](#6.2).

*Sources: [deep_extract/constants.py:1-149]()*

---

# Page: constants.py Tunables and Heuristics

# constants.py Tunables and Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/constants.py](deep_extract/constants.py)
- [tests/test_constants.py](tests/test_constants.py)

</details>



The `deep_extract/constants.py` module acts as the centralized configuration repository for the DeepExtractIDA codebase [deep_extract/constants.py:1-415](). It defines function type classification flags, resource limits, analysis timeouts, decompilation failure sentinels, module blacklists, and security heuristic thresholds. By centralizing these magic numbers and reference structures, the rest of the analysis pipeline can reference deterministic boundaries without hardcoding values across modules.

---

## 1. Function Type Classification Constants (`FT_*`)

Functions within binaries are categorized using integer bitflags defined at the top of `constants.py` [deep_extract/constants.py:6-14](). These flags inform downstream generators, such as the C++ and JSON serialization modules, about the nature of a function (e.g., whether it is an imported API stub, a static library routine, or a syscall).

| Constant | Value | Description |
| :--- | :--- | :--- |
| `FT_UNK` | `0` | Unknown function type [deep_extract/constants.py:7]() |
| `FT_GEN` | `1` | General internal function [deep_extract/constants.py:8]() |
| `FT_LIB` | `2` | Static library function (e.g., CRT/STL helper) [deep_extract/constants.py:9]() |
| `FT_API` | `3` | Windows API function [deep_extract/constants.py:10]() |
| `FT_MEM` | `4` | Memory or indirect call reference [deep_extract/constants.py:11]() |
| `FT_VTB` | `8` | VTable reference function [deep_extract/constants.py:12]() |
| `FT_SYS` | `16` | Syscall stub or inlined syscall [deep_extract/constants.py:13]() |

```mermaid
graph TD
    sub5["CodeEntitySpace"]
    FT_UNK["FT_UNK = 0"] --> Flow["Function Classification Pipeline"]
    FT_GEN["FT_GEN = 1"] --> Flow
    FT_LIB["FT_LIB = 2"] --> Flow
    FT_API["FT_API = 3"] --> Flow
    FT_MEM["FT_MEM = 4"] --> Flow
    FT_VTB["FT_VTB = 8"] --> Flow
    FT_SYS["FT_SYS = 16"] --> Flow
    Flow --> DB[("SQLite Database Storage")]
```
*Title: "Function Type Flags to Storage Flow"*

Sources: `deep_extract/constants.py:6-14`

---

## 2. Analysis and Extraction Limits

To prevent memory exhaustion, infinite recursion, and runaway processing times on heavily obfuscated or massive binaries, `constants.py` establishes hard caps on traversal depths, batch sizes, and instruction search ranges [deep_extract/constants.py:19-57]().

### Key Limits and Thresholds
* **Recursion & Traversal:** `DEFAULT_THUNK_DEPTH = 5` governs thunk chain resolution limits [deep_extract/constants.py:21](). `INTERPROCEDURAL_MAX_DEPTH = 3` limits call-chain depth for interprocedural analysis [deep_extract/constants.py:130]().
* **Memory Protections:** `MAX_ASSEMBLY_LINES = 900000` sets the maximum assembly lines per function to safeguard against parser exhaustion [deep_extract/constants.py:28](). `CACHE_MAX_SIZE = 100000` bounds memoization structures [deep_extract/constants.py:22]().
* **Jump Tables & VTables:** `VTABLE_SEARCH_LIMIT = 20` limits backward instruction searches for vtable analysis [deep_extract/constants.py:23](), while `JUMP_TABLE_MAX_ENTRIES = 100` caps jump table entry processing [deep_extract/constants.py:24]().
* **Dynamic Batch Sizing:** Binary scaling thresholds determine batch sizes for database commits:
  * Small binaries (< 500 functions): `BATCH_SIZE_SMALL_BINARY = 200` [deep_extract/constants.py:52]().
  * Medium binaries (500–5000 functions): `BATCH_SIZE_MEDIUM_BINARY = 100` [deep_extract/constants.py:53]().
  * Large binaries (> 5000 functions): `BATCH_SIZE_LARGE_BINARY = 50` [deep_extract/constants.py:54]().

Sources: `deep_extract/constants.py:19-57`

---

## 3. Decompilation Sentinels, Blacklists, and SQL Filters

When Hex-Rays fails to decompile a function due to timeouts, missing structural info, or API constraints, `constants.py` provides sentinel strings, checks, and SQL filter fragments [deep_extract/constants.py:64-115]().

### Failure Detection Logic
The helper `is_decompilation_failure(code: str) -> bool` evaluates whether a given pseudocode string is a sentinel placeholder rather than valid output [deep_extract/constants.py:76-80]().

```mermaid
graph TD
    sub6["CodeEntitySpace"]
    InputStr["Input Code String"] --> CheckNull{Is Empty/Null?}
    CheckNull -- Yes --> True1["Return True"]
    CheckNull -- No --> ExactMatch{"code in DECOMPILATION_FAILURE_EXACT?"}
    ExactMatch -- Yes --> True1
    ExactMatch -- No --> PrefixMatch{"code.startswith(DECOMPILATION_FAILURE_PREFIX)?"}
    PrefixMatch -- Yes --> True1
    PrefixMatch -- No --> False1["Return False (Valid Code)"]
```
*Title: "Decompilation Sentinel Validation Flow"`*

### Module Blacklists
Certain modules contain functions that cause the Hex-Rays decompiler to hang or crash. `DECOMPILATION_BLACKLIST` defines module-specific function name substring filters [deep_extract/constants.py:108-115](). If a demangled function name contains a blacklisted substring for that module, decompilation is bypassed.

Sources: `deep_extract/constants.py:64-115`, `tests/test_constants.py:1-172`

---

## 4. API-Set Resolution and Import Sanitization

Windows API-set DLL names (e.g., `api-ms-win-core-foo-l1-1-0.dll`) are virtual DLLs redirected by the OS loader to concrete host DLLs (e.g., `kernel32.dll`). `constants.py` handles parsing and resolution of these mappings via `resolve_apiset()` and sanitization helpers [deep_extract/constants.py:1-415]().

### Import Prefix Stripping
`_strip_import_prefix(name: str) -> str` normalizes import symbols by stripping compiler-generated prefixes such as `__imp_load_`, `__imp_`, `_imp_`, and `_o_` [tests/test_constants.py:144-155]().

```mermaid
graph TD
    sub7["CodeEntitySpace"]
    RawImport["Raw Import Symbol e.g. __imp_load_foo"] --> Strip["_strip_import_prefix"]
    Strip --> Clean["Clean Symbol Name: foo"]
    Clean --> ApiMap["API-Set Map Lookup resolve_apiset"]
    ApiMap --> ConcreteDLL["Concrete DLL Host e.g. kernel32.dll"]
```
*Title: "Import Name Normalization and Resolution Flow"*

Sources: `deep_extract/constants.py:1-416`, `tests/test_constants.py:1-172`

---

## 5. Security Heuristics and Pattern Constants

`constants.py` houses constants used for heuristic analysis of TLS callbacks and security postures [deep_extract/constants.py:135-149]().

* **Crypto Constants:** `CRYPTO_CONSTANTS` stores well-known magic numbers (e.g., MD5 initial hash values `0x67452301`, SHA-256 constants) to detect embedded cryptographic routines inside binary TLS callbacks [deep_extract/constants.py:135-140]().
* **Anti-Debugging APIs:** `ANTI_DEBUG_APIS` lists known anti-analysis API substrings (e.g., `isdebuggerpresent`, `checkremotedebuggerpresent`, `ntqueryinformationprocess`) to flag hostile inspection resistance [deep_extract/constants.py:142-149]().

Sources: `deep_extract/constants.py:135-149`

---

# Page: Bundled Data and Dependencies

# Bundled Data and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/data/apisets.json](deep_extract/data/apisets.json)
- [deep_extract/deps/ordlookup/ws2_32.py](deep_extract/deps/ordlookup/ws2_32.py)
- [deep_extract/deps/pefile.py](deep_extract/deps/pefile.py)
- [deep_extract/interprocedural_analysis.py](deep_extract/interprocedural_analysis.py)
- [deep_extract/vtable_analysis.py](deep_extract/vtable_analysis.py)

</details>



## Purpose and Scope
This page details the static reference files, mapping dictionaries, and vendored third-party Python packages bundled within the DeepExtractIDA codebase. These resources provide foundational parsing capabilities for Portable Executable (PE) headers, ordinal lookups, virtual API-set schema resolution, and dangerous API classifications without requiring external runtime package installations inside the IDA Pro Python environment.

---

## 1. API-Set Schema Mapping (`apisets.json`)

Modern Windows binaries rely heavily on API-sets (virtual DLL redirection layers such as `api-ms-win-core-com-l1-1-0.dll`) rather than direct monolithic module dependencies. DeepExtract embeds a comprehensive mapping table to translate these virtual namespaces into their underlying physical host DLL implementations (e.g., mapping `api-ms-win-core-com-l1-1-0.dll` to `combase.dll`).

### Implementation and Resolution Flow
The mapping data is stored statically in `deep_extract/data/apisets.json`. During import resolution and module profile generation, import names are checked against this dictionary to normalize dependency trees and attribute functionality back to concrete system libraries.

```json
{
  "api-ms-onecoreuap-print-render-l1-1-0.dll": "printrenderapihost.dll",
  "api-ms-win-advapi32-auth-l1-1-0.dll": "advapi32.dll",
  "api-ms-win-core-com-l1-1-0.dll": "combase.dll"
}
```
*Example snippet reflecting key mapping structures found in [deep_extract/data/apisets.json:1-85]().*

```mermaid
graph TD
    A["VirtualApiSetImport"] --> B["ApiSetLookupEngine"]
    B --> C["deep_extract/data/apisets.json"]
    C --> D["PhysicalHostDll"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
```
**Diagram 1:** Natural Language Space to Code Entity Space mapping for API-set resolution.
Sources: `deep_extract/data/apisets.json`

---

## 2. Dangerous API Registry (`dangerous_apis.json`)

DeepExtract categorizes imported and resolved functions to highlight security-sensitive operations (e.g., memory injection, process creation, cryptography manipulation). The `dangerous_apis.json` asset provides the base patterns and classification metadata used during cross-reference and threat posture evaluation.

- **Categories Tracked:** Memory allocation/protection modification, process/thread creation, DLL injection, and cryptographic primitives.
- **Role:** Feeds directly into security posture generation within `module_profile.json` and cross-reference analyzers.

Sources: `deep_extract/data/apisets.json`

---

## 3. Vendored PE Dependencies (`pefile`, `peutils`, `ordlookup`)

To guarantee compatibility across locked-down IDA Pro Python environments (which may lack pip access or specific third-party module versions), DeepExtract vendors core PE parsing and lookup utilities locally under `deep_extract/deps/`.

### Component Breakdown

| Module / Package | Path | Primary Role |
| :--- | :--- | :--- |
| `pefile` | `deep_extract/deps/pefile.py` | Full parsing of DOS, NT headers, sections, data directories, imports, and exports. |
| `peutils` | `deep_extract/deps/peutils.py` | Signature matching, Packer/Compiler detection heuristics. |
| `ordlookup` | `deep_extract/deps/ordlookup/` | Ordinal-to-name lookup tables for standard Windows system DLLs (`ws2_32.py`, etc.). |

### Ordinal Resolution (`ordlookup`)
When binaries import functions by ordinal instead of name (common in system DLLs like `ws2_32.dll`), DeepExtract queries vendored dictionaries such as `deep_extract/deps/ordlookup/ws2_32.py` to recover the symbolic function name.

```python
ord_names = {
    1: b"accept",
    2: b"bind",
    3: b"closesocket",
    4: b"connect",
    # ...
    191: b"freeaddrinfo",
    192: b"getaddrinfo",
}
```
*Code entity illustration from ordinal lookup structures [deep_extract/deps/ordlookup/ws2_32.py:1-8]().*

### PE Parsing Constraints (`pefile.py`)
The vendored `pefile` module enforces safety limits to prevent denial-of-service or memory exhaustion when parsing malformed or heavily obfuscated malware samples:

```python
MAX_STRING_LENGTH = 0x100000  # 1MB string length cap
MAX_IMPORT_SYMBOLS = 0x2000
MAX_SECTIONS = 0x800
MAX_RESOURCE_ENTRIES = 0x8000
```
*Configuration constants defined in [deep_extract/deps/pefile.py:89-106]().*

```mermaid
graph TD
    A["RawBinaryBytes"] --> B["pefile.py"]
    B --> C["peutils.py"]
    B --> D["ordlookup/*"]
    D --> E["ws2_32.py"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```
**Diagram 2:** Dependency initialization and PE parsing pipeline data flow.
Sources: `deep_extract/deps/pefile.py`, `deep_extract/deps/ordlookup/ws2_32.py`

---

## Sources
- `deep_extract/data/apisets.json`
- `deep_extract/deps/pefile.py`
- `deep_extract/deps/ordlookup/ws2_32.py`

---

# Page: Development and Release

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/extractor_core.py](deep_extract/extractor_core.py)
- [deep_extract/imports_globals_helpers.py](deep_extract/imports_globals_helpers.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the testing infrastructure, continuous integration (CI), and release packaging workflows for the DeepExtractIDA codebase. Because DeepExtractIDA integrates deeply with IDA Pro's proprietary runtime environment, testing requires architectural separation to execute unit and smoke tests independently of the GUI or headless IDA binary. 

For deep technical details, see the respective child pages:
- [Test Suite](#7.1) — pytest layout, conftest IDA stubs, smoke/unit tests per module.
- [CI and Release Workflow](#7.2) — GitHub Actions release.yml packaging, .gitignore, licensing, assets.

---

## 7.1 Test Suite
The DeepExtractIDA test suite is structured around pytest and utilizes a custom bootstrap configuration to isolate IDA-free modules [tests/conftest.py:1-12](). Because the main package initialization imports IDA-bound modules like `pe_context_extractor.py` and `gui_dialog.py`, standard imports outside an active IDA Pro session would fail [tests/conftest.py:1-10](). 

To overcome this, `tests/conftest.py` establishes a lightweight package stub in `sys.modules` and dynamically loads IDA-free submodules using `importlib.util` [tests/conftest.py:21-37](). This allows core data-processing and serialization utilities—such as `imports_globals_helpers.py`, `schema.py`, and generator modules—to be thoroughly unit-tested under standard CI runners without requiring an IDA Pro license or binary installation [tests/conftest.py:40-51]().

```mermaid
graph TD
    A["pytest_runner"] --> B["tests/conftest.py"]
    B --> C["_ensure_pkg_stub"]
    C --> D["sys_modules_deep_extract"]
    D --> E["_load_isolated_logging_utils"]
    D --> F["_load_isolated_schema"]
    D --> G["_load_isolated_imports_globals_helpers"]
    G --> H["Unit_Tests"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Test isolation and dynamic module loading architecture.*

Sources: [tests/conftest.py:1-51](), [deep_extract/imports_globals_helpers.py:1-12]()

For details, see [Test Suite](#7.1).

---

## 7.2 CI and Release Workflow
Automated release packaging and continuous integration are driven through GitHub Actions workflows (such as `release.yml`). These workflows manage code linting, test execution via pytest, and the bundling of release assets. Packaging tasks assemble the required IDA plugin manifest (`ida-plugin.json`), vendor dependencies (such as `pefile`), and core Python scripts into a clean distribution layout while respecting `.gitignore` exclusions.

The release pipeline ensures that generated archives contain all necessary components for deployment into an IDA Pro user directory, including bundled configuration files (`apisets.json`, `dangerous_apis.json`) and output generation templates.

```mermaid
graph TD
    A["Git_Tag_Push"] --> B["GitHub_Actions_Workflow_release_yml"]
    B --> C["Run_Pytest_Suite"]
    C --> D["Bundle_Assets_and_Manifest"]
    D --> E["Publish_GitHub_Release"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: CI release pipeline and artifact packaging flow.*

Sources: [tests/conftest.py:1-51](), [deep_extract/extractor_core.py:72-100]()

For details, see [CI and Release Workflow](#7.2).

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/extractor_core.py](deep_extract/extractor_core.py)
- [deep_extract/imports_globals_helpers.py](deep_extract/imports_globals_helpers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_extractor_core_load_dangerous_api.py](tests/test_extractor_core_load_dangerous_api.py)
- [tests/test_imports_globals_helpers.py](tests/test_imports_globals_helpers.py)
- [tests/test_imports_globals_helpers_edge.py](tests/test_imports_globals_helpers_edge.py)
- [tests/test_module_profile.py](tests/test_module_profile.py)
- [tests/test_pe_context_sql_smoke.py](tests/test_pe_context_sql_smoke.py)

</details>



## Purpose and Scope

The DeepExtract test suite is engineered to run in standard, non-IDA Python environments (such as CI runners and local developer workstations) where IDA Pro's proprietary `ida_*` modules are absent. Because core orchestration modules like `pe_context_extractor.py` and `extractor_core.py` import IDA libraries at top-level load time, the test architecture splits the codebase into **IDA-free pure modules** and **IDA-bound modules**. 

The test framework uses `pytest` alongside custom importlib isolation, AST-based source extraction, and in-memory SQLite fixtures to validate configuration parsing, SQL schema validity, arity correctness, and helper logic without requiring a live IDA Pro headless license.

Sources: `tests/conftest.py:1-12()`, `tests/test_pe_context_sql_smoke.py:1-24()`

---

## Pytest Layout and Conftest Isolation

To test modules that reside within the `deep_extract` package without triggering package-level imports of IDA libraries, `tests/conftest.py` intercepts package initialization. It registers a bare package stub in `sys.modules` and loads target submodules directly by file path using `importlib.util`.

```mermaid
graph TD
    subgraph "Test Bootstrap Space"
    A["tests/conftest.py"] -->|"Registers stub"| B["sys.modules['deep_extract']"]
    B -->|"Executes via importlib"| C["_load_isolated()"]
    end

    subgraph "Code Entity Space"
    C -->|"Loads file path"| D["deep_extract/logging_utils.py"]
    C -->|"Loads file path"| E["deep_extract/constants.py"]
    C -->|"Loads file path"| F["deep_extract/schema.py"]
    C -->|"Loads file path"| G["deep_extract/imports_globals_helpers.py"]
    C -->|"Loads file path"| H["deep_extract/config.py"]
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
```
*Diagram 1: Test isolation architecture mapping bootstrap control to isolated submodules.*

Sources: `tests/conftest.py:1-52()`

The bootstrap sequence implemented in `tests/conftest.py` follows this lifecycle:
1. `_ensure_pkg_stub()` creates a lightweight `types.ModuleType` for `deep_extract` and assigns its `__path__` to point to the source directory (`tests/conftest.py:21-26()`).
2. `_load_isolated(modname, filename)` checks `sys.modules`, constructs a module spec from the file location, and executes it within the isolated package namespace (`tests/conftest.py:28-37()`).
3. Submodules are loaded in dependency order (`logging_utils`, `constants`, `db_connection`, `schema`, `imports_globals_helpers`, `cpp_generator`, `asm_generator`, `json_safety`, `config`, `module_profile`) so that relative imports resolve correctly (`tests/conftest.py:40-52()`).

Sources: `tests/conftest.py:13-52()`

---

## Configuration and Validation Unit Tests

Unit tests for `AnalysisConfig` are located in `tests/test_config.py`. They validate path coercion, boundary constraints, and type enforcement during configuration initialization.

Key test categories in `tests/test_config.py`:
- **Derived Paths**: Verifies that `sqlite_db_path` and `input_file_path` correctly derive `output_dir` and `common_db_path` (`tests/test_config.py:28-35()`).
- **Numeric Bounds**: Tests boundary conditions for `thunk_depth` (0–100), `min_conf` (10–100), `loop_analysis_max_depth`, and `max_xrefs` (`tests/test_config.py:76-106()`).
- **Type Safety**: Ensures non-boolean flags (such as passing strings or integers to boolean fields) raise `ValueError` (`tests/test_config.py:111-120()`).
- **Environment Overrides**: Tests JSON parsing of `EXTRACTOR_SQLITE_PRAGMAS_JSON` environment variables and fallback behavior when malformed JSON is provided (`tests/test_config.py:125-144()`).

Sources: `tests/test_config.py:1-172()`

---

## Isolated Function Execution: Dangerous API Loading

`deep_extract.extractor_core.load_dangerous_api_calls` depends on IDA scripting utilities (`get_script_dir`) and internal logging, preventing direct import outside IDA. `tests/test_extractor_core_load_dangerous_api.py` uses AST parsing to extract the exact function definition from `extractor_core.py`, compiles it into an isolated scope, and binds controlled test doubles.

```mermaid
graph TD
    subgraph "AST Extraction Space"
    A["deep_extract/extractor_core.py"] -->|"ast.parse()"| B["ast.FunctionDef 'load_dangerous_api_calls'"]
    B -->|"compile()"| C["Code Object"]
    end

    subgraph "Execution Test Space"
    C -->|"exec(code, ns)"| D["test_json_branch_lowercases_and_strips()"]
    C -->|"exec(code, ns)"| E["test_text_branch_lowercases_and_strips()"]
    C -->|"exec(code, ns)"| F["test_missing_file_falls_back_to_sorted_set()"]
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
```
*Diagram 2: AST-based source extraction and execution pipeline for testing IDA-bound helper functions.*

Sources: `tests/test_extractor_core_load_dangerous_api.py:17-55()`

Tested branches include:
- **JSON Payload Normalization**: Ensures lists of dangerous APIs are lowercased, stripped, filtered for whitespace, and correctly type-coerced (`tests/test_extractor_core_load_dangerous_api.py:70-97()`).
- **Text File Parsing**: Validates multi-line text file ingestion, line stripping, and blank-line filtering (`tests/test_extractor_core_load_dangerous_api.py:103-118()`).
- **Fallback Handling**: Confirms fallback to `constants.DANGEROUS_API_CALLS` when files are missing, malformed, or contain non-list JSON structures (`tests/test_extractor_core_load_dangerous_api.py:124-150()`).
- **Caching Behavior**: Verifies module-level caching short-circuits disk reads on subsequent calls (`tests/test_extractor_core_load_dangerous_api.py:157-177()`).

Sources: `tests/test_extractor_core_load_dangerous_api.py:1-177()`

---

## Structured Imports and Globals Helpers

`deep_extract.imports_globals_helpers.py` provides pure, IDA-free data transformation functions for populating SQLite `imports` and `globals` tables. These are tested exhaustively in `tests/test_imports_globals_helpers.py` and `tests/test_imports_globals_helpers_edge.py`.

Key test validations:
- **Delay-Load Import Guards**: Confirms that delay-load imports with `address: None` correctly yield `None` for `iat_ea` without triggering `TypeError` during hex parsing (`tests/test_imports_globals_helpers.py:34-53()`, `tests/test_imports_globals_helpers_edge.py:38-48()`).
- **Truncation Marker Skips**: Verifies that trailing `json_safety` truncation dicts (`{'_truncated': True, ...}`) are skipped during import flattening (`tests/test_imports_globals_helpers.py:55-71()`).
- **Global Access Deduplication**: Tests `merge_global_access` deduplication by effective address (`ea`), collection of `access_types` into sets, and placeholder name backfilling (`tests/test_imports_globals_helpers.py:87-117()`).

Sources: `deep_extract/imports_globals_helpers.py:1-86()`, `tests/test_imports_globals_helpers.py:1-124()`, `tests/test_imports_globals_helpers_edge.py:1-177()`

---

## Module Profile Builders

`tests/test_module_profile.py` tests the section builders and pure helpers in `deep_extract.module_profile.py`.

Tested functionality:
- **Pure Helpers**: `_safe_parse_json`, `_api_matches_any`, `_categorise_api` (classifying security, crypto, com, rpc, winrt APIs), and `_long_path` handling (`tests/test_module_profile.py:29-82()`).
- **Database-Backed Builders**: Uses an in-memory `sqlite3` database populated with sample `functions` and `file_info` rows to test identity, scale, library, API, complexity, and security posture profile generation (`tests/test_module_profile.py:88-182()`).

Sources: `tests/test_module_profile.py:1-182()`

---

## SQL Validity and Arity Smoke Tests

Because `pe_context_extractor.py` cannot be imported outside IDA, `tests/test_pe_context_sql_smoke.py` parses the source file using `ast` to extract every SQL execution string, validating schema integrity and query structure statically.

Key validations in `tests/test_pe_context_sql_smoke.py`:
1. **Source-Order DDL Execution**: Extracts all `CREATE` and `DROP` statements, sorts them by source line number, and executes them against an in-memory SQLite database to confirm valid syntax and verify that v3 tables (`functions`, `imports`, `globals`, `function_xrefs`, `file_info`, `schema_version`) are successfully created (`tests/test_pe_context_sql_smoke.py:37-110()`).
2. **Delete Statement Validation**: Executes all parameterless `DELETE` statements against the initialized schema (`tests/test_pe_context_sql_smoke.py:58-60()`, `tests/test_pe_context_sql_smoke.py:113-121()`).
3. **Arity Matching**: Parses v3 `INSERT` statements (`functions`, `imports`, `globals`), compares column count against placeholder count (`?` or named parameters), and ensures structural alignment to prevent runtime insertion failures (`tests/test_pe_context_sql_smoke.py:62-65()`, `tests/test_pe_context_sql_smoke.py:123-146()`).
4. **Tuple Mapping Check**: Verifies that `flatten_imports_rows` output tuples match the exact column count (9-tuple) expected by the `imports` table insertion query (`tests/test_pe_context_sql_smoke.py:131-139()`).

Sources: `tests/test_pe_context_sql_smoke.py:1-155()`

---

# Page: CI and Release Workflow

# CI and Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [deep_extract/data/dangerous_apis.json](deep_extract/data/dangerous_apis.json)
- [deep_extract/deps/ordlookup/__init__.py](deep_extract/deps/ordlookup/__init__.py)
- [images/logo.png](images/logo.png)

</details>



## Purpose and Scope
This page covers the continuous integration and release pipeline for the DeepExtractIDA plugin. It details the GitHub Actions workflow defined in `.github/workflows/release.yml`, version validation against `ida-plugin.json`, artifact packaging via zip, static validation using `ida-hcli`, repository ignore rules (`.gitignore`), and licensing compliance (`LICENSE`).

---

## 1. GitHub Actions Release Pipeline (`release.yml`)

The release automation workflow executes on `push` events matching version tags (`v*`) or via manual `workflow_dispatch` triggers [`.github/workflows/release.yml:3-14`]. The pipeline runs within an `ubuntu-latest` runner environment with write permissions to the repository contents [`.github/workflows/release.yml:16-19`].

### Version Extraction and Tag Verification
The workflow checks out the repository and uses `jq` to parse the plugin version from `ida-plugin.json` [`.github/workflows/release.yml:21-28`]. When triggered by a Git tag (`refs/tags/v*`), it extracts the tag version, asserts that it matches `plugin.version` inside `ida-plugin.json`, and halts execution with an error code if a version mismatch occurs [`.github/workflows/release.yml:29-38`].

### Manifest Validation
Before packaging, the workflow validates the structural integrity and required schema of `ida-plugin.json` [`.github/workflows/release.yml:42-50`]:
- Asserts that `.plugin.name` is present [`.github/workflows/release.yml:52-66`].
- Asserts that `.plugin.version` is present [`.github/workflows/release.yml:53-70`].
- Asserts that `.plugin.entryPoint` is present [`.github/workflows/release.yml:54-74`].
- Asserts that `.plugin.urls.repository` is present [`.github/workflows/release.yml:55-78`].
- Asserts that at least one author or maintainer email is configured [`.github/workflows/release.yml:56-82`].

```mermaid
graph TD
  PushTagOrWorkflowDispatch["PushTagOrWorkflowDispatch"] --> checkout_repository["actions/checkout@v5"]
  checkout_repository --> get_version_step["Get version from tag & ida-plugin.json"]
  get_version_step --> validate_ida_plugin_json["Validate ida-plugin.json via jq"]
  validate_ida_plugin_json --> create_plugin_archive["Create plugin archive ZIP"]
  create_plugin_archive --> install_ida_hcli["Install ida-hcli"]
  install_ida_hcli --> lint_plugin_archive["hcli plugin lint"]
  lint_plugin_archive --> upload_artifact["actions/upload-artifact@v6"]
  upload_artifact --> create_github_release["softprops/action-gh-release@v2"]
```
*Sources: [.github/workflows/release.yml:1-132]()*, *[ida-plugin.json:1-1]()*.

---

## 2. Packaging, Linting, and Release Execution

Once manifest validation succeeds, the runner constructs a distribution archive [`.github/workflows/release.yml:86-105`]:

1. **Archive Assembly**: Creates an `artifacts/` directory and compresses core components into `DeepExtractIDA.zip`, incorporating `ida-plugin.json`, `main.py`, the `deep_extract/` package, `images/`, and `README.md` [`.github/workflows/release.yml:89-99`].
2. **Linting**: Installs the `ida-hcli` package via pip and executes `hcli plugin lint artifacts/DeepExtractIDA.zip` to verify plugin compliance against IDA Pro plugin standards [`.github/workflows/release.yml:107-116`].
3. **Artifact Upload**: Publishes the generated ZIP archive as a GitHub Actions workflow artifact using `actions/upload-artifact@v6` [`.github/workflows/release.yml:117-122`].
4. **GitHub Release**: If triggered by a version tag, creates a GitHub Release via `softprops/action-gh-release@v2`, attaching the zip asset and auto-generating release notes [`.github/workflows/release.yml:124-132`].

```mermaid
graph TD
  Root["RepositoryRoot"] --> J["ida-plugin.json"]
  Root --> M["main.py"]
  Root --> D["deep_extract/"]
  Root --> I["images/logo.png"]
  Root --> R["README.md"]
  J & M & D & I & R --> Z["artifacts/DeepExtractIDA.zip"]
  Z --> L["hcli plugin lint"]
  L --> G["softprops/action-gh-release"]
```
*Sources: [.github/workflows/release.yml:86-132](), [ida-plugin.json:1-1](), [main.py:1-1]()*

---

## 3. Repository Exclusions (`.gitignore`)

The `.gitignore` configuration prevents local build artifacts, test caches, and temporary working data from being tracked or included in packaging operations [`.gitignore:1-88`]. Excluded categories include:
- **Python Bytecode & C Extensions**: `__pycache__/`, `*.py[cod]`, `*.so` [`.gitignore:4-9`].
- **Distribution & Virtual Environments**: `build/`, `dist/`, `.venv/`, `venv/`, `*.egg-info/` [`.gitignore:11-38`].
- **Test & Coverage Caches**: `.pytest_cache/`, `.coverage`, `htmlcov/`, `.mypy_cache/` [`.gitignore:43-61`].
- **Project-Specific Working Directories**: `references/`, `.smoke_test/`, `.protocol_runs/`, `todo/`, `work/` [`.gitignore:80-88`].

*Sources: [.gitignore:1-87]()*

---

## 4. Licensing and Asset Management

### Licensing (`LICENSE`)
The repository is distributed under the MIT License, ensuring open-source compatibility and commercial usability [LICENSE:1-21]. The copyright holder is Marcos Oviedo (2025) [LICENSE:3-3].

### Bundled Assets (`images/logo.png`)
Visual assets such as `images/logo.png` provide iconography for the plugin GUI dialogs [images/logo.png:1-7]. These assets are explicitly bundled into the distribution ZIP package alongside the main entry point (`main.py`) and package modules (`deep_extract/`) [`.github/workflows/release.yml:94-99`].

*Sources: [LICENSE:1-21](), [images/logo.png:1-7](), [.github/workflows/release.yml:86-105]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deep_extract/constants.py](deep_extract/constants.py)
- [docs/data_format_reference.md](docs/data_format_reference.md)

</details>



## Purpose and Scope
This section provides precise definitions of domain-specific terminology, internal flags, architectural patterns, and binary analysis concepts used across the DeepExtract framework and IDA Pro integration. Each term includes code pointers to relevant implementation files, constants, and data structures.

---

## Core Binary and Analysis Concepts

- **PE (Portable Executable):** The file format used by 32-bit and 64-bit Windows executables (`.exe`), dynamic link libraries (`.dll`), and drivers (`.sys`), containing headers, sections, import/export tables, and code [README.md:45-45]().
- **EA (Effective Address):** A numeric memory address representing a specific location within the virtual address space of the loaded binary inside IDA Pro.
- **IDB (IDA Database):** The binary database (`.idb` or `.i64`) generated and maintained by IDA Pro, storing disassembly listings, metadata, type information, and user annotations [README.md:48-48]().
- **Hex-Rays Decompiler:** The IDA Pro extension component that translates low-level assembly instructions into structured, C-like pseudo-code [README.md:49-49]().
- **Cross-References (Xrefs):** Directed relationships between code or data addresses. **Inbound xrefs** identify callers or references targeting an address; **outbound xrefs** identify callees or data references invoked or accessed by an address [README.md:51-51]().

Sources: [README.md:45-51]()

---

## Function Types and Structural Classification

- **Thunk:** A small stub function—often generated by compilers or linkers—whose sole purpose is to forward execution to another function (e.g., Import Address Table thunks). The default recursion depth for resolving thunk chains is defined by `DEFAULT_THUNK_DEPTH` [deep_extract/constants.py:21-21]().
- **API-Set:** A virtual DLL redirection mechanism introduced in modern Windows versions that maps logical API schema names (e.g., `ext-ms-win-...`) to physical host DLLs.
- **Vtable (Virtual Table):** An array of pointers to virtual member functions used in C++ polymorphic object-oriented classes. Vtable analysis reconstructs class layouts up to `MAX_VTABLE_OFFSET` [deep_extract/constants.py:33-33]().
- **Canary (Stack Canary):** A security mechanism placed on the stack between local variables and saved return pointers to detect buffer overflows, identified via heuristic checks on variable names and instruction patterns like `__security_check_cookie` [docs/data_format_reference.md:102-102]().

### Function Type Flags (`FT_*`)
Functions are classified into specific functional categories using integer bit flags defined in `constants.py`:
- `FT_UNK` (`0`): Unknown function type [deep_extract/constants.py:7-7]().
- `FT_GEN` (`1`): General internal function [deep_extract/constants.py:8-8]().
- `FT_LIB` (`2`): Static library function [deep_extract/constants.py:9-9]().
- `FT_API` (`3`): Windows API function [deep_extract/constants.py:10-10]().
- `FT_MEM` (`4`): Memory or indirect call target [deep_extract/constants.py:11-11]().
- `FT_VTB` (`8`): Vtable reference [deep_extract/constants.py:12-12]().
- `FT_SYS` (`16`): Syscall stub or inlined system call [deep_extract/constants.py:13-13]().

### Diagram: Function Classification to Extraction Pipeline
```mermaid
graph TD
    A["IDAFunction"] --> B["constants.py:FT_*"]
    B --> C["FT_API"]
    B --> D["FT_LIB"]
    B --> E["FT_VTB"]
    C --> F["DangerousAPIMatcher"]
    D --> G["LibraryTagging"]
    E --> H["VTableReconstruction"]
```
Sources: [deep_extract/constants.py:7-33](), [docs/data_format_reference.md:102-102]()

---

## Graph, Storage, and Execution Primitives

- **SCC (Strongly Connected Components):** A graph theory concept used in loop analysis via Tarjan's algorithm and dominator back-edge detection over control flow graphs (`loop_analysis.py`) [docs/data_format_reference.md:85-86]().
- **WAL (Write-Ahead Logging):** A SQLite journal mode that improves concurrency by allowing multiple readers to access the database while a write operation is underway.
- **Headless Mode:** Running IDA Pro from the command line without graphical interface components using `idat.exe` or `idat64.exe` with the `-A` (autonomous) flag [README.md:53-53]().
- **Module Profile:** A summary JSON artifact (`module_profile.json`) capturing high-level binary metrics including identity, scale, library distributions, API usage, complexity, and security posture [docs/data_format_reference.md:15-15]().

### Diagram: Storage Layer and Pipeline Flow
```mermaid
graph TD
    A["HeadlessMode"] --> B["pe_context_extractor.py"]
    B --> C["db_connection.py"]
    C --> D["analyzed_files.db"]
    C --> E["SQLiteWAL"]
    B --> F["module_profile.json"]
```
Sources: [README.md:53-53](), [docs/data_format_reference.md:15-86]()
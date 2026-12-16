<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 8 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_ida.py](sourceimp_ida.py)

</details>



This document covers how Pigaios integrates with IDA Pro to enable interactive matching and symbol import. IDA Pro integration consists of two plugins that bookend the Pigaios workflow: an export plugin that extracts features from binaries, and an import plugin that presents matches and allows selective symbol import.

For details on the binary feature extraction process, see [Binary Analysis with IDA Pro](#5). This page focuses on the overall integration architecture and the import workflow. Specific subsystems are covered in:
- [Import Plugin Overview](#8.1) - Plugin architecture and matching workflow
- [Interactive User Interface](#8.2) - The chooser interface and user commands
- [Decompiler Integration](#8.3) - Hex-Rays decompiler usage
- [Customization Hooks](#8.4) - Project-specific customization system

## IDA Integration Components

Pigaios provides two IDA Python plugins that integrate with IDA Pro's plugin architecture:

| Component | File | Purpose |
|-----------|------|---------|
| Export Plugin | `sourcexp_ida.py` | Extracts features from the binary being analyzed in IDA and creates a SQLite database |
| Import Plugin | `sourceimp_ida.py` | Loads source databases, performs matching, and imports symbols back into IDA |

Both plugins leverage IDA's Python API (`idaapi`, `idc`, `idautils`) to interact with the IDA database and optionally the Hex-Rays decompiler for enhanced analysis.

```mermaid
graph LR
    subgraph "IDA Pro Environment"
        IDB["IDA Database<br/>.idb/.i64"]
        IDAAPI["IDA Python API"]
        HEXRAYS["Hex-Rays Decompiler<br/>(Optional)"]
    end
    
    subgraph "Pigaios Plugins"
        EXPORT["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
        IMPORT["sourceimp_ida.py<br/>CIDABinaryToSourceImporter"]
    end
    
    subgraph "Databases"
        BINDB["Binary SQLite DB<br/>project-src.sqlite"]
        SRCDB["Source SQLite DB<br/>zlib.sqlite"]
    end
    
    IDB --> IDAAPI
    IDAAPI --> EXPORT
    IDAAPI --> IMPORT
    HEXRAYS -.-> IMPORT
    
    EXPORT --> BINDB
    SRCDB --> IMPORT
    BINDB --> IMPORT
    
    IMPORT --> IDAAPI
    IDAAPI --> IDB
```

**Sources:** [sourceimp_ida.py:1-68](), [sourcexp_ida.py:1-100](), Diagram 6 from high-level architecture

## Two-Plugin Architecture

### Export Plugin: Feature Extraction

The export plugin (`sourcexp_ida.py`) extracts features from the binary currently loaded in IDA. It is automatically invoked by the import plugin when needed, but can also be run standalone.

**Key class:** `CBinaryToSourceExporter` defined in [sourcexp_ida.py]()

The export plugin:
1. Iterates through all functions in the IDA database
2. Extracts features: conditions, loops, switches, callgraph relationships
3. Attempts to guess function names from string references
4. Stores debug information about source files if available
5. Saves all data to a SQLite database named `<idb_name>-src.sqlite`

### Import Plugin: Matching and Symbol Import

The import plugin (`sourceimp_ida.py`) performs the matching process and provides an interactive interface for reviewing and importing results.

**Key class:** `CIDABinaryToSourceImporter` extending `CBinaryToSourceImporter` defined in [sourceimp_ida.py:420-616]()

The import plugin:
1. Opens or creates a binary features database (automatically running export if needed)
2. Attaches the user-selected source database
3. Performs the three-stage matching algorithm
4. Presents results in an interactive chooser
5. Imports selected symbols, types, and definitions into IDA

**Sources:** [sourceimp_ida.py:420-500](), [sourcexp_ida.py:1-50](), Diagram 6 from high-level architecture

## Complete Workflow

The following diagram shows the complete workflow from IDA's perspective:

```mermaid
flowchart TB
    START["User runs sourceimp_ida.py in IDA"]
    
    DIALOG["CSrcDiffDialog<br/>Configuration Dialog"]
    
    BINCHECK{"Binary DB exists<br/>and up to date?"}
    
    EXPORT["Auto-run Export:<br/>CBinaryToSourceExporter"]
    
    BINDB["Binary Database<br/>project-src.sqlite"]
    
    ATTACH["Attach source database:<br/>db.execute('attach ... as src')"]
    
    MATCH["Run Matching Pipeline:<br/>find_initial_rows()<br/>find_callgraph_matches()<br/>choose_best_matches()"]
    
    RESULTS{"Matches found?"}
    
    CHOOSER["CDiffChooser<br/>Interactive Results View"]
    
    ACTIONS["User Actions:<br/>- View source code<br/>- Diff pseudo-code<br/>- Show match reasons<br/>- Import symbols"]
    
    IMPORT["Import to IDA:<br/>MakeName()<br/>SetType()<br/>ParseTypes()"]
    
    DONE["Complete"]
    
    START --> DIALOG
    DIALOG --> BINCHECK
    
    BINCHECK -->|No| EXPORT
    BINCHECK -->|Yes| ATTACH
    EXPORT --> BINDB
    BINDB --> ATTACH
    
    ATTACH --> MATCH
    
    MATCH --> RESULTS
    
    RESULTS -->|Yes| CHOOSER
    RESULTS -->|No| DONE
    
    CHOOSER --> ACTIONS
    ACTIONS --> IMPORT
    IMPORT --> DONE
```

**Sources:** [sourceimp_ida.py:618-650](), [sourceimp_ida.py:421-500](), [sourceimp_ida.py:572-596](), Diagram 2 from high-level architecture

## Key Classes

### CSrcDiffDialog

Configuration dialog presented to the user when launching the import plugin.

**Location:** [sourceimp_ida.py:99-121]()

**Configuration options:**
- `iFileOpen`: Path to source SQLite database to match against
- `iIndentCommand`: Command for indenting source code in diffs (e.g., `indent -kr`)
- `iMinLevel`: Minimum ratio for a match to be considered valid (0.0 = auto-calculate)
- `iMinDisplayLevel`: Minimum ratio for displaying a match in results
- `rUseDecompiler`: Whether to use Hex-Rays decompiler for enhanced matching
- `iProjectSpecificRules`: Optional Python script for project-specific hooks

```mermaid
classDiagram
    class CSrcDiffDialog {
        +Form.FileInput iFileOpen
        +Form.FileInput iProjectSpecificRules
        +Form.StringInput iIndentCommand
        +Form.StringInput iMinLevel
        +Form.StringInput iMinDisplayLevel
        +Form.ChkGroupControl rUseDecompiler
        +__init__()
    }
    
    class CIDABinaryToSourceImporter {
        +str db_filename
        +str src_db
        +bool use_decompiler
        +dict pseudo
        +hooks PigaiosHooks
        +__init__(project_script)
        +load_hooks()
        +open_or_create_database(force)
        +decompile(ea)
        +decompile_and_get(ea)
        +import_src(src_db)
        +import_items(import_items, import_definitions)
    }
    
    class CDiffChooser {
        +CIDABinaryToSourceImporter importer
        +list items
        +list selected_items
        +int cmd_diff_c
        +int cmd_show_reasons
        +int cmd_show_source
        +int cmd_import_all
        +int cmd_import_selected
        +__init__(differ, title, matches, importer_obj)
        +show()
        +OnCommand(n, cmd_id)
        +OnGetLineAttr(n)
    }
    
    class CHtmlViewer {
        +str text
        +browser QTextBrowser
        +PopulateForm()
        +Show(text, title)
    }
    
    CSrcDiffDialog ..> CIDABinaryToSourceImporter : configures
    CIDABinaryToSourceImporter --> CDiffChooser : creates
    CDiffChooser --> CHtmlViewer : creates for diffs
```

**Sources:** [sourceimp_ida.py:99-121](), [sourceimp_ida.py:420-424](), [sourceimp_ida.py:262-417](), [sourceimp_ida.py:123-145]()

### CIDABinaryToSourceImporter

Main importer class that extends `CBinaryToSourceImporter` from `sourceimp_core.py` with IDA-specific functionality.

**Location:** [sourceimp_ida.py:420-616]()

**Key methods:**

| Method | Purpose |
|--------|---------|
| `load_hooks()` | Loads project-specific customization hooks from Python script |
| `open_or_create_database(force)` | Opens or auto-creates the binary features database |
| `different_versions()` | Checks if binary DB version matches current Pigaios version |
| `decompile(ea)` | Decompiles a function at address `ea` using Hex-Rays |
| `decompile_and_get(ea)` | Decompiles and returns the function prototype |
| `import_src(src_db)` | Main entry point: attaches source DB and runs matching |
| `import_items(import_items, import_definitions)` | Applies selected matches to IDA database |

The class maintains:
- `self.pseudo`: Dictionary mapping addresses to decompiled pseudo-code lines
- `self.hooks`: Optional `PigaiosHooks` instance for customization
- `self.use_decompiler`: Flag indicating whether to use decompiler for matching

**Sources:** [sourceimp_ida.py:420-616]()

### CDiffChooser

Interactive chooser that displays match results and provides commands for user interaction.

**Location:** [sourceimp_ida.py:262-418]()

**Display columns:**
- Line number
- Source function ID
- Source function name
- Binary address
- Binary function name
- Match ratio (heuristic score)
- ML score (if ML model available)
- Average of heuristic and ML scores
- Quick ratio from decompiler comparison

**Available commands (registered via `AddCommand`):**
- `cmd_diff_c`: Display side-by-side diff of pseudo-code vs source
- `cmd_show_reasons`: Show detailed reasons for the match
- `cmd_show_source`: Display original source code with syntax highlighting
- `cmd_import_all`: Import all matched functions and definitions
- `cmd_import_selected`: Import only selected functions

**Color coding:** The chooser uses color gradients based on match confidence, with additional highlighting for functions where the binary name doesn't contain the source name (indicating a likely unnamed function).

**Sources:** [sourceimp_ida.py:262-418]()

## Database Version Management

The import plugin automatically manages database versions to ensure compatibility:

```mermaid
flowchart TD
    START["open_or_create_database()"]
    
    EXISTS{"Binary DB<br/>exists?"}
    
    VCHECK["different_versions():<br/>Query version table"]
    
    VERSIONOK{"Version matches<br/>VERSION_VALUE?"}
    
    STATUSOK{"Status = 'done'?"}
    
    ASK["Ask user:<br/>'Re-create database?'"]
    
    EXPORT["Run CBinaryToSourceExporter<br/>to create new DB"]
    
    DONE["Continue with<br/>existing DB"]
    
    START --> EXISTS
    EXISTS -->|No| EXPORT
    EXISTS -->|Yes| VCHECK
    
    VCHECK --> VERSIONOK
    VERSIONOK -->|No| ASK
    VERSIONOK -->|Yes| STATUSOK
    
    STATUSOK -->|No| ASK
    STATUSOK -->|Yes| DONE
    
    ASK -->|Yes| EXPORT
    ASK -->|No| DONE
    
    EXPORT --> DONE
```

The version check compares the `VERSION_VALUE` constant from [sourcexp_ida.py:58]() against the value stored in the database's `version` table. If they differ or if the export status is not "done", the user is prompted to re-create the database.

**Sources:** [sourceimp_ida.py:461-500](), [sourcexp_ida.py:58]()

## Symbol Import Process

When the user chooses to import symbols, the `import_items()` method applies changes to the IDA database:

```mermaid
flowchart LR
    subgraph "Input Data"
        ITEMS["import_items list:<br/>[src_id, src_name, bin_ea]"]
        DEFS["definitions table:<br/>structs, enums, typedefs"]
    end
    
    subgraph "Import Process"
        CHECKDEFS{"import_definitions<br/>= True?"}
        
        PARSEDEFS["ParseTypes():<br/>Import all definitions"]
        
        LOOP["For each function"]
        
        CHECKNAME{"is_ida_func(bin_name)?"}
        
        RENAME["MakeName(bin_ea, src_name)"]
        
        GETPROTO["Get prototype from<br/>src.functions table"]
        
        SETTYPE["SetType(bin_ea, prototype)"]
    end
    
    subgraph "IDA Database Changes"
        NAMES["Function names updated"]
        TYPES["Function prototypes set"]
        STRUCTS["Structures defined"]
        ENUMS["Enumerations defined"]
    end
    
    ITEMS --> LOOP
    DEFS --> CHECKDEFS
    
    CHECKDEFS -->|Yes| PARSEDEFS
    CHECKDEFS -->|No| LOOP
    PARSEDEFS --> LOOP
    
    LOOP --> CHECKNAME
    CHECKNAME -->|Yes| RENAME
    CHECKNAME -->|No| SETTYPE
    
    RENAME --> GETPROTO
    GETPROTO --> SETTYPE
    
    SETTYPE --> NAMES
    SETTYPE --> TYPES
    PARSEDEFS --> STRUCTS
    PARSEDEFS --> ENUMS
```

**Key IDA API functions used:**
- `MakeName(ea, name)`: Renames a function at the given address [sourceimp_ida.py:612]()
- `SetType(ea, type_str)`: Applies a function prototype [sourceimp_ida.py:615]()
- `ParseTypes(type_decl)`: Parses and imports type definitions (structs, enums, typedefs) [sourceimp_ida.py:606]()

The `is_ida_func()` helper checks if a binary function name is IDA-generated (starts with `sub_`, `j_`, `unknown`, or `nullsub_`), in which case it should be renamed. [sourceimp_ida.py:85-89]()

**Sources:** [sourceimp_ida.py:598-616](), [sourceimp_ida.py:85-89]()

## Decompiler Integration Points

The import plugin integrates with Hex-Rays at multiple points:

### 1. Match Enhancement During Comparison

When `use_decompiler` is enabled, the plugin decompiles functions to compute a "quick ratio" similarity score between pseudo-code and source code. This is handled in the `decompile()` method.

**Location:** [sourceimp_ida.py:535-567]()

### 2. Interactive Pseudo-Code Diffing

The `cmd_diff_c` command allows users to view a side-by-side HTML diff between decompiled pseudo-code and source code using the `CHtmlDiff` class.

**Location:** [sourceimp_ida.py:388-417]()

```mermaid
sequenceDiagram
    participant User
    participant CDiffChooser
    participant Decompiler as "Hex-Rays Decompiler"
    participant CHtmlDiff
    participant CHtmlViewer
    
    User->>CDiffChooser: Select function, click "Diff pseudo-code"
    CDiffChooser->>CDiffChooser: Get src_id from item
    CDiffChooser->>CDiffChooser: Query source from src.functions
    CDiffChooser->>Decompiler: decompile_and_get(ea)
    Decompiler-->>CDiffChooser: Return prototype + pseudo lines
    CDiffChooser->>CDiffChooser: indent_source() on both
    CDiffChooser->>CHtmlDiff: make_file(pseudo, source)
    CHtmlDiff-->>CDiffChooser: HTML diff content
    CDiffChooser->>CHtmlViewer: Show(html, title)
    CHtmlViewer-->>User: Display diff in Qt widget
```

**Sources:** [sourceimp_ida.py:388-417](), [sourceimp_ida.py:502-533](), [sourceimp_ida.py:147-259]()

## Configuration Persistence

The plugin uses IDA's registry API to persist configuration across sessions:

```python
# Reading saved indent command
indent_cmd = reg_read_string("PIGAIOS", "indent-cmd", "indent -kr -ci2 -cli2 -i2 -l80 -nut")

# Writing user's choice
reg_write_string("PIGAIOS", x.iIndentCommand.value, "indent-cmd")
```

**Location:** [sourceimp_ida.py:625](), [sourceimp_ida.py:636]()

This allows the indent command and other preferences to be remembered between IDA sessions.

**Sources:** [sourceimp_ida.py:618-650]()

## Error Handling and User Feedback

The plugin provides extensive user feedback through IDA's UI:

| Function | Purpose |
|----------|---------|
| `show_wait_box(msg)` | Display progress message during long operations |
| `replace_wait_box(msg)` | Update wait box message |
| `hide_wait_box()` | Close wait box |
| `info(msg)` | Display informational dialog |
| `Warning(msg)` | Display warning dialog |
| `ask_yn(default, msg)` | Ask yes/no question |

The custom `log()` function combines IDA's wait box updates with timestamped messages:

```python
def log(msg_raw):
  msg("[%s] %s\n" % (time.asctime(), msg_raw))
  replace_wait_box(msg_raw)
```

**Location:** [sourceimp_ida.py:65-67]()

This provides both console output and GUI feedback during the matching process.

**Sources:** [sourceimp_ida.py:39-42](), [sourceimp_ida.py:65-67](), [sourceimp_ida.py:426](), [sourceimp_ida.py:631]()

---


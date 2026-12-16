<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 2 Core Tools · fetched 2026-11-16 -->

# Core Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [TOOLS.md](TOOLS.md)

</details>



## Purpose and Scope

This document describes the two entry point tools that provide the primary interface for interacting with IDA Pro through IDA-Skill. These tools serve as command-line wrappers that launch IDA Pro in headless mode and execute IDAPython code against binary targets.

The core tools are:
- `init_analysis.py` - Creates IDA databases and extracts baseline information from new binary targets
- `exec_ida.py` - Executes custom IDAPython scripts or invokes built-in analysis tools against existing databases

For detailed documentation of individual tools, see [init_analysis.py](#2.1) and [exec_ida.py](#2.2). For information about the specialized analysis tools invoked via `exec_ida.py`, see [Integrated Analysis Tools](#3).

**Sources:** [SKILL.md:1-136]()

## System Role

The core tools act as the orchestration layer between AI agents (or human analysts) and IDA Pro. They abstract away the complexity of IDA Pro's command-line interface and provide a consistent, scriptable interface for automated analysis workflows.

```mermaid
graph TB
    subgraph "User/AI Agent Layer"
        Agent["AI Agent / Analyst"]
    end
    
    subgraph "IDA-Skill Core Tools (skills/ida/tools/)"
        InitTool["init_analysis.py"]
        ExecTool["exec_ida.py"]
    end
    
    subgraph "Configuration"
        Config["config.json<br/>idat_path setting"]
    end
    
    subgraph "IDA Pro Engine"
        IDAT["idat64.exe<br/>(Headless IDA Pro)"]
    end
    
    subgraph "Data Layer"
        Binary["Target Binary<br/>.exe/.dll/.sys"]
        Database["IDA Database<br/>.i64/.idb"]
    end
    
    subgraph "Outputs"
        Reports["Baseline Reports<br/>analysis.txt<br/>imports.txt<br/>strings.txt"]
        Results["Script Results<br/>stdout/files"]
    end
    
    Agent -->|"Invokes with binary path"| InitTool
    Agent -->|"Invokes with database + script"| ExecTool
    
    InitTool -->|"Reads idat_path"| Config
    ExecTool -->|"Reads idat_path"| Config
    
    Config -->|"Points to"| IDAT
    
    InitTool -->|"Launches with -A -S flags"| IDAT
    ExecTool -->|"Launches with -S flag"| IDAT
    
    Binary -->|"Input to"| InitTool
    IDAT -->|"Creates/modifies"| Database
    
    InitTool -->|"Generates"| Reports
    ExecTool -->|"Produces"| Results
    
    Database -->|"Input to"| ExecTool
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81]()

## Architecture Overview

Both core tools follow a common architectural pattern:

| Component | init_analysis.py | exec_ida.py |
|-----------|-----------------|-------------|
| **Primary Purpose** | Database creation and baseline extraction | Script execution and tool invocation |
| **IDA Pro Mode** | Automatic analysis (`-A` flag) | Script-only mode (`-S` flag) |
| **Input** | Binary file path | IDA database path + script/code |
| **Output** | `.i64` database + text reports | Script-dependent (stdout/files) |
| **Execution Model** | Subprocess launch, wait for completion | Subprocess launch, wait for completion |
| **Configuration** | Reads `config.json` for `idat_path` | Reads `config.json` for `idat_path` |

### Common Execution Pattern

```mermaid
sequenceDiagram
    participant Tool as "init_analysis.py<br/>or exec_ida.py"
    participant Config as "config.json"
    participant Process as "subprocess.run()"
    participant IDAT as "idat64.exe"
    participant Output as "Output Files"
    
    Tool->>Config: "Read idat_path setting"
    Config-->>Tool: "Return path to idat64.exe"
    
    Tool->>Tool: "Build command-line arguments"
    Note over Tool: "IDA flags: -A (auto), -S (script), etc."
    
    Tool->>Process: "Launch IDA Pro subprocess"
    Process->>IDAT: "Execute with arguments"
    
    IDAT->>IDAT: "Load binary/database"
    IDAT->>IDAT: "Execute IDAPython code"
    
    IDAT->>Output: "Write results"
    IDAT-->>Process: "Exit with return code"
    
    Process-->>Tool: "Return execution status"
    Tool->>Tool: "Process results"
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81]()

## init_analysis.py - Database Initialization

The `init_analysis.py` tool performs initial automated analysis of binary files. It launches IDA Pro in automatic analysis mode (`-A` flag), which triggers IDA's built-in disassembly and analysis passes, then executes an embedded IDAPython script to extract baseline information.

### Key Responsibilities

1. **Database Creation** - Generates `.i64` or `.idb` database files from binary targets
2. **Automatic Analysis** - Triggers IDA's full analysis pipeline (function detection, code flow analysis, etc.)
3. **Baseline Extraction** - Runs embedded script to extract:
   - Binary metadata (architecture, entry point, image base)
   - Export table (for DLLs)
   - Import table (API dependencies)
   - String literals (categorized by encoding, filtered for noise)
   - Original Entry Point (OEP) decompilation

### Command-Line Interface

```bash
# Basic usage - outputs to current directory
python skills/ida/tools/init_analysis.py target.exe

# Specify output directory
python skills/ida/tools/init_analysis.py target.exe ./output_dir
```

### Output Files

| File | Content | Purpose |
|------|---------|---------|
| `analysis.txt` | Basic metadata + Export table + OEP decompiled code | Initial reconnaissance |
| `imports.txt` | Import Address Table (IAT) | API usage analysis |
| `strings_use_subagent_to_analyse.txt` | Categorized string literals (UTF-8, UTF-16, ASCII) | String-based function location |

### Workflow Diagram

```mermaid
graph LR
    Binary["target.exe"]
    Init["init_analysis.py"]
    Config["config.json"]
    IDAT["idat64.exe -A"]
    DB["target.i64"]
    Script["Embedded<br/>IDAPython<br/>Script"]
    
    subgraph "Output Reports"
        AnalysisTxt["analysis.txt"]
        ImportsTxt["imports.txt"]
        StringsTxt["strings_use_subagent_to_analyse.txt"]
    end
    
    Binary -->|"Argument 1"| Init
    Init -->|"Reads idat_path"| Config
    Init -->|"Launches"| IDAT
    IDAT -->|"Analyzes"| Binary
    IDAT -->|"Creates"| DB
    IDAT -->|"Executes"| Script
    Script -->|"Reads"| DB
    Script -->|"Writes"| AnalysisTxt
    Script -->|"Writes"| ImportsTxt
    Script -->|"Writes"| StringsTxt
```

For complete documentation of command-line arguments, output format, and embedded script details, see [init_analysis.py](#2.1).

**Sources:** [SKILL.md:12-26]()

## exec_ida.py - Script Execution Engine

The `exec_ida.py` tool executes arbitrary IDAPython code against existing IDA databases. It supports two execution modes: inline code execution and script file execution. This tool serves as the primary interface for invoking specialized analysis tools and custom analysis logic.

### Key Responsibilities

1. **Code Execution** - Runs IDAPython code snippets via `--code` argument
2. **Script Invocation** - Executes IDAPython script files via `--file` argument
3. **Tool Orchestration** - Invokes built-in analysis tools via `--tool` argument
4. **Parameter Passing** - Forwards additional arguments to invoked scripts

### Command-Line Interface

```bash
# Execute inline code
python tools/exec_ida.py target.i64 --code "print('Entry Point:', hex(idc.get_inf_attr(idc.INF_START_EA)))"

# Execute script file
python tools/exec_ida.py target.i64 --file custom_analysis.py

# Invoke built-in tool with arguments
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze

# Tool invocation with flags
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error
```

### Execution Modes

```mermaid
graph TB
    ExecIDA["exec_ida.py"]
    
    subgraph "Mode Selection"
        CodeMode["--code MODE"]
        FileMode["--file MODE"]
        ToolMode["--tool MODE"]
    end
    
    subgraph "Code Sources"
        InlineCode["Inline Python<br/>Code String"]
        ScriptFile["Custom Script<br/>File (.py)"]
        BuiltInTool["Built-in Tool<br/>(tools/*.py)"]
    end
    
    subgraph "IDAPython Execution Context"
        IDAT["idat64.exe -S<script>"]
        Database["target.i64"]
        IDAPythonAPI["IDAPython API<br/>(ida_*, idc, idautils)"]
    end
    
    ExecIDA -->|"Selects"| CodeMode
    ExecIDA -->|"Selects"| FileMode
    ExecIDA -->|"Selects"| ToolMode
    
    CodeMode -->|"Wraps in temp script"| InlineCode
    FileMode -->|"Passes path"| ScriptFile
    ToolMode -->|"Resolves path"| BuiltInTool
    
    InlineCode -->|"Executed by"| IDAT
    ScriptFile -->|"Executed by"| IDAT
    BuiltInTool -->|"Executed by"| IDAT
    
    IDAT -->|"Loads"| Database
    IDAT -->|"Provides"| IDAPythonAPI
```

### Built-in Tool Integration

When invoked with `--tool`, `exec_ida.py` automatically resolves tool paths from the `tools/` directory and forwards all additional positional arguments and flags to the tool script. This enables seamless integration with specialized analysis tools:

| Tool | Primary Function | Typical Arguments |
|------|-----------------|-------------------|
| `reai.py` | LLM-based semantic analysis | `<address> <mode> [--skip-error]` |
| `findcrypt.py` | Cryptographic constant detection | None |
| `mkyara.py` | YARA rule generation | `<start> <end> <mode> <output>` |
| `dump.py` | Memory region export | `<address> <size> <output>` or `--seg <name>` |
| `export_check.py` | Export table anomaly detection | None |

### Argument Forwarding Example

```bash
# Command
python tools/exec_ida.py target.i64 --tool reai.py 0x401000 analyze --skip-error

# Arguments forwarded to reai.py
sys.argv = ['reai.py', '0x401000', 'analyze', '--skip-error']
```

For detailed documentation of command-line parsing, temporary script generation, and error handling, see [exec_ida.py](#2.2).

**Sources:** [SKILL.md:69-81](), [TOOLS.md:1-67]()

## Execution Flow Comparison

The following diagram illustrates the distinct execution patterns of the two core tools:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant InitPy as "init_analysis.py"
    participant ExecPy as "exec_ida.py"
    participant ConfigJson as "config.json"
    participant IDAT as "idat64.exe"
    participant Binary as "target.exe"
    participant DB as "target.i64"
    participant Tool as "reai.py"
    
    rect rgb(240, 240, 240)
        Note over Agent,Tool: Initialization Workflow
        Agent->>InitPy: "python init_analysis.py target.exe"
        InitPy->>ConfigJson: "Read idat_path"
        InitPy->>IDAT: "Launch: idat64.exe -A -Sscript.py target.exe"
        IDAT->>Binary: "Load and auto-analyze"
        IDAT->>DB: "Create database"
        IDAT->>IDAT: "Execute embedded extraction script"
        IDAT-->>InitPy: "Exit with status 0"
        InitPy-->>Agent: "Generated: analysis.txt, imports.txt, strings.txt"
    end
    
    rect rgb(240, 240, 240)
        Note over Agent,Tool: Script Execution Workflow
        Agent->>ExecPy: "python exec_ida.py target.i64 --tool reai.py 0x401000 analyze"
        ExecPy->>ConfigJson: "Read idat_path"
        ExecPy->>ExecPy: "Resolve tool path: tools/reai.py"
        ExecPy->>IDAT: "Launch: idat64.exe -Sreai.py target.i64"
        Note over IDAT: "sys.argv = ['reai.py', '0x401000', 'analyze']"
        IDAT->>DB: "Load existing database"
        IDAT->>Tool: "Import and execute tool"
        Tool->>DB: "Read function data"
        Tool->>Tool: "Perform analysis"
        Tool->>DB: "Write analysis results"
        Tool-->>IDAT: "Return"
        IDAT-->>ExecPy: "Exit with status 0"
        ExecPy-->>Agent: "stdout/stderr + modified database"
    end
```

**Sources:** [SKILL.md:12-26](), [SKILL.md:69-81](), [TOOLS.md:8-19]()

## Configuration Dependencies

Both core tools rely on a shared configuration file to locate the IDA Pro installation:

### config.json Structure

```json
{
  "idat_path": "C:\\Program Files\\IDA Pro 8.4\\idat64.exe"
}
```

The `idat_path` setting must point to the IDA Pro headless executable (`idat64.exe` on Windows, `idat64` on Linux/macOS). Both `init_analysis.py` and `exec_ida.py` read this configuration at runtime to construct the subprocess command.

### Path Resolution Flow

```mermaid
graph LR
    Tool["init_analysis.py<br/>or<br/>exec_ida.py"]
    ConfigFile["skills/ida/config.json"]
    IDATPath["idat_path value"]
    Validation["Path Validation"]
    IDAT["idat64.exe"]
    Error["ConfigurationError"]
    
    Tool -->|"Opens and parses"| ConfigFile
    ConfigFile -->|"Extract"| IDATPath
    IDATPath -->|"Check exists"| Validation
    Validation -->|"Valid"| IDAT
    Validation -->|"Invalid"| Error
    
    Error -->|"Raises exception"| Tool
```

For complete configuration documentation, see [Configuration Reference](#6).

**Sources:** [SKILL.md:12-81]()

## Integration with Analysis Workflow

The core tools implement a two-stage analysis pattern that AI agents and analysts follow:

### Stage 1: Initialization
- **Tool:** `init_analysis.py`
- **Input:** Raw binary
- **Output:** Database + baseline reports
- **Purpose:** Establish foundation for further analysis

### Stage 2: Deep Analysis
- **Tool:** `exec_ida.py`
- **Input:** Database + analysis objectives
- **Output:** Domain-specific results
- **Purpose:** Execute targeted analysis using specialized tools or custom scripts

### Typical Analysis Session

```mermaid
graph TB
    Start["Receive Binary Target"]
    
    Init["Run init_analysis.py"]
    ReviewReports["Review Baseline Reports"]
    
    Decision{"Analysis<br/>Strategy"}
    
    Crypto["Detect Crypto<br/>findcrypt.py"]
    Semantic["Analyze Functions<br/>reai.py"]
    Signature["Generate Rules<br/>mkyara.py"]
    Export["Check Exports<br/>export_check.py"]
    Custom["Custom Script<br/>--file or --code"]
    
    Synthesize["Synthesize Findings"]
    Report["Generate Final Report"]
    
    Start --> Init
    Init --> ReviewReports
    ReviewReports --> Decision
    
    Decision -->|"Suspected encryption"| Crypto
    Decision -->|"Need semantic understanding"| Semantic
    Decision -->|"Create detection rules"| Signature
    Decision -->|"DLL analysis"| Export
    Decision -->|"Specialized analysis"| Custom
    
    Crypto --> Synthesize
    Semantic --> Synthesize
    Signature --> Synthesize
    Export --> Synthesize
    Custom --> Synthesize
    
    Synthesize --> Report
```

This pattern allows the AI agent to first gather context (imports, strings, exports, OEP code) via `init_analysis.py`, then make informed decisions about which specialized tools to invoke via `exec_ida.py`.

**Sources:** [SKILL.md:29-48](), [SKILL.md:106-113]()

## Summary

The core tools provide a stable, scriptable interface layer between analysis logic and IDA Pro:

- **init_analysis.py** handles the computationally expensive automatic analysis phase and extracts baseline intelligence
- **exec_ida.py** provides a flexible execution environment for targeted analysis using built-in tools or custom scripts
- Both tools abstract IDA Pro's command-line complexity and provide consistent error handling
- The two-stage workflow (initialize → analyze) enables efficient, context-aware analysis by AI agents

For implementation details of each tool, see their respective documentation pages: [init_analysis.py](#2.1) and [exec_ida.py](#2.2).

**Sources:** [SKILL.md:1-136](), [TOOLS.md:1-67]()

---


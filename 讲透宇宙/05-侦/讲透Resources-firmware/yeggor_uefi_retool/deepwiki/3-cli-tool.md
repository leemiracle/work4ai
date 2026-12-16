<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 3 CLI Tool · fetched 2026-11-16 -->

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser/prot_explorer.py](ida_plugin/uefi_analyser/prot_explorer.py)
- [ida_plugin/uefi_analyser/ui.py](ida_plugin/uefi_analyser/ui.py)
- [requirements.txt](requirements.txt)
- [uefi_retool.py](uefi_retool.py)

</details>



The CLI Tool (`uefi_retool.py`) serves as the primary command-line interface for automated UEFI firmware analysis. It orchestrates the complete analysis workflow from firmware extraction through batch processing to result aggregation. The CLI tool is designed for large-scale firmware analysis scenarios where multiple UEFI modules need to be processed automatically without manual intervention.

This document covers the command-line interface functionality and batch processing capabilities. For interactive analysis features using the IDA Pro plugin, see [IDA Pro Plugin](#4). For detailed information about the analysis algorithms and protocol detection, see [Analysis Features](#5).

## CLI Architecture

The CLI tool follows a straightforward pipeline architecture that processes firmware images through multiple stages. The system is built using the Click framework and integrates with IDA Pro for automated reverse engineering tasks.

### CLI System Overview

```mermaid
graph TB
    subgraph "Command Entry Points"
        CLI_MAIN["uefi_retool.py<br/>Main CLI Entry"]
        GET_IMAGES["get-images<br/>Firmware Extraction"]
        GET_INFO["get-info<br/>Full Analysis"]
        GET_PP["get-pp<br/>Proprietary Protocols"]
    end
    
    subgraph "Configuration Management"
        CONFIG_JSON["config.json<br/>System Configuration"]
        PATHS["Directory Paths<br/>PE_DIR, DUMP_DIR, LOGS_DIR"]
        IDA_PATHS["IDA Executables<br/>IDA_PATH, IDA64_PATH"]
    end
    
    subgraph "Firmware Processing Pipeline"
        CLEAR_DIRS["clear_all()<br/>Directory Cleanup"]
        GET_EFI["get_efi_images()<br/>PE Module Extraction"]
        ANALYSE_ALL["analyse_all()<br/>Batch IDA Analysis"]
        GET_LOG["get_log()<br/>Result Aggregation"]
    end
    
    subgraph "IDA Integration"
        IDA_BATCH["IDA Batch Mode<br/>-c -A -S flags"]
        LOG_ALL["log_all.py<br/>Full Analysis Script"]
        LOG_PP["log_pp_guids.py<br/>Protocol Analysis Script"]
    end
    
    subgraph "Output Generation"
        TEMP_LOGS["Temporary Logs<br/>uefi-retool-* dirs"]
        JSON_OUTPUT["Final JSON Files<br/>{firmware}-all-info.json"]
        PP_OUTPUT["Protocol JSON<br/>{firmware}-pp-guids.json"]
    end
    
    CLI_MAIN --> GET_IMAGES
    CLI_MAIN --> GET_INFO
    CLI_MAIN --> GET_PP
    
    CONFIG_JSON --> PATHS
    CONFIG_JSON --> IDA_PATHS
    
    GET_IMAGES --> CLEAR_DIRS
    GET_INFO --> CLEAR_DIRS
    GET_PP --> CLEAR_DIRS
    
    CLEAR_DIRS --> GET_EFI
    GET_EFI --> ANALYSE_ALL
    ANALYSE_ALL --> GET_LOG
    
    ANALYSE_ALL --> IDA_BATCH
    IDA_BATCH --> LOG_ALL
    IDA_BATCH --> LOG_PP
    
    LOG_ALL --> TEMP_LOGS
    LOG_PP --> TEMP_LOGS
    TEMP_LOGS --> GET_LOG
    
    GET_LOG --> JSON_OUTPUT
    GET_LOG --> PP_OUTPUT
    
    PATHS --> GET_EFI
    PATHS --> ANALYSE_ALL
    PATHS --> GET_LOG
    IDA_PATHS --> ANALYSE_ALL
```

Sources: [uefi_retool.py:1-156](), [README.md:1-117]()

### Command Processing Flow

```mermaid
flowchart TD
    START["User Command"]
    
    subgraph "Input Validation"
        PARSE_ARGS["Click Argument Parsing"]
        VALIDATE_FW["Firmware Path Validation"]
        LOAD_CONFIG["Load config.json"]
    end
    
    subgraph "Pre-Processing"
        CLEAR_TEMP["clear_all()<br/>Clean temporary directories"]
        EXTRACT_IMAGES["get_efi_images()<br/>Extract PE/TE modules"]
    end
    
    subgraph "Analysis Execution"
        FIRST_MODULE["analyse_module()<br/>Process first module"]
        PARALLEL_BATCH["ProcessPoolExecutor<br/>Parallel module analysis"]
        IDA_AUTOMATION["IDA Pro Batch Mode<br/>Script execution per module"]
    end
    
    subgraph "Result Collection"
        COLLECT_LOGS["Collect temporary logs"]
        AGGREGATE_JSON["Aggregate to final JSON"]
        OUTPUT_RESULT["Write to LOGS_DIR"]
    end
    
    START --> PARSE_ARGS
    PARSE_ARGS --> VALIDATE_FW
    VALIDATE_FW --> LOAD_CONFIG
    
    LOAD_CONFIG --> CLEAR_TEMP
    CLEAR_TEMP --> EXTRACT_IMAGES
    
    EXTRACT_IMAGES --> FIRST_MODULE
    FIRST_MODULE --> PARALLEL_BATCH
    PARALLEL_BATCH --> IDA_AUTOMATION
    
    IDA_AUTOMATION --> COLLECT_LOGS
    COLLECT_LOGS --> AGGREGATE_JSON
    AGGREGATE_JSON --> OUTPUT_RESULT
```

Sources: [uefi_retool.py:115-155](), [uefi_retool.py:56-72](), [uefi_retool.py:89-108]()

## Commands Overview

The CLI tool provides three main commands, each serving different analysis use cases:

| Command | Purpose | Output | Use Case |
|---------|---------|---------|-----------|
| `get-images` | Extract executable modules | PE/TE files in modules/ | Initial firmware exploration |
| `get-info` | Complete firmware analysis | Full JSON analysis report | Comprehensive security assessment |
| `get-pp` | Proprietary protocol analysis | Proprietary protocols JSON | Vendor-specific protocol research |

### Command Options Matrix

| Option | get-images | get-info | get-pp | Description |
|--------|------------|----------|--------|-------------|
| `firmware_path` | ✓ | ✓ | ✓ | Path to UEFI firmware image |
| `-w, --workers` | ✗ | ✓ | ✓ | Number of parallel workers (default: 8) |

Sources: [uefi_retool.py:115-148](), [README.md:18-102]()

## get-images Command

The `get-images` command performs firmware extraction without analysis. It parses the UEFI firmware structure and extracts all executable PE and TE modules to the configured modules directory.

### Usage Pattern

```bash
python uefi_retool.py get-images FIRMWARE_PATH
```

### Processing Steps

1. **Directory Cleanup**: Calls `clear_all()` to remove previous extraction artifacts
2. **Firmware Parsing**: Uses `uefi-firmware` library to parse firmware structure  
3. **Module Extraction**: Extracts PE/TE executables via `get_efi_images()`
4. **Output Notification**: Reports completion with modules directory location

### Implementation Details

The command implementation is minimal, focusing on extraction without analysis:

```python
def get_images(firmware_path):
    """Get executable images from UEFI firmware. Images are stored in "modules" directory."""
    clear_all()
    get_efi_images(firmware_path)
    print(f"{DONE} check .{os.sep}modules directory")
```

Sources: [uefi_retool.py:141-148](), [README.md:36-56]()

## get-info Command

The `get-info` command performs comprehensive UEFI firmware analysis, processing all extracted modules through IDA Pro to generate complete analysis reports including protocols, boot services, and dependency information.

### Usage Pattern

```bash
python uefi_retool.py get-info [-w WORKERS] FIRMWARE_PATH
```

### Processing Pipeline

1. **Preparation Phase**: 
   - Clears all temporary and output directories
   - Extracts PE/TE modules from firmware
   
2. **Analysis Phase**:
   - Processes first module synchronously to validate setup
   - Launches parallel analysis using `ProcessPoolExecutor`
   - Each worker runs IDA Pro with `log_all.py` script
   
3. **Aggregation Phase**:
   - Collects individual module analysis results
   - Merges into single JSON file: `{firmware_name}-all-info.json`

### Parallel Processing Architecture

The command uses parallel processing to handle multiple modules efficiently:

```mermaid
graph TB
    subgraph "Analysis Coordination"
        MAIN_THREAD["Main Thread<br/>get_info()"]
        EXECUTOR["ProcessPoolExecutor<br/>max_workers parameter"]
        PROGRESS["tqdm Progress Bar<br/>Module completion tracking"]
    end
    
    subgraph "Worker Processes"
        WORKER1["Worker 1<br/>analyse_module()"]
        WORKER2["Worker 2<br/>analyse_module()"]
        WORKERN["Worker N<br/>analyse_module()"]
    end
    
    subgraph "IDA Process Per Worker"
        IDA1["IDA Instance 1<br/>log_all.py script"]
        IDA2["IDA Instance 2<br/>log_all.py script"]  
        IDAN["IDA Instance N<br/>log_all.py script"]
    end
    
    subgraph "Temporary Output"
        TEMP_DIR["uefi-retool-all-info/<br/>Individual module logs"]
        LOG1["module1.json"]
        LOG2["module2.json"]
        LOGN["moduleN.json"]
    end
    
    MAIN_THREAD --> EXECUTOR
    EXECUTOR --> WORKER1
    EXECUTOR --> WORKER2  
    EXECUTOR --> WORKERN
    
    WORKER1 --> IDA1
    WORKER2 --> IDA2
    WORKERN --> IDAN
    
    IDA1 --> LOG1
    IDA2 --> LOG2
    IDAN --> LOGN
    
    LOG1 --> TEMP_DIR
    LOG2 --> TEMP_DIR
    LOGN --> TEMP_DIR
    
    EXECUTOR --> PROGRESS
```

Sources: [uefi_retool.py:115-126](), [uefi_retool.py:56-72](), [README.md:58-79]()

## get-pp Command

The `get-pp` command focuses specifically on identifying proprietary protocols within UEFI firmware. It runs a targeted analysis that filters for vendor-specific protocol GUIDs not found in standard EDK2 databases.

### Usage Pattern

```bash
python uefi_retool.py get-pp [-w WORKERS] FIRMWARE_PATH
```

### Processing Differences

The `get-pp` command follows the same pipeline as `get-info` but uses the `log_pp_guids.py` analysis script instead of `log_all.py`. This results in:

- **Focused Analysis**: Only protocol-related code is analyzed
- **Reduced Output**: Smaller JSON files containing only proprietary protocol information
- **Faster Processing**: Shorter analysis time per module due to limited scope

### Output Structure

Results are saved as `{firmware_name}-pp-guids.json` containing:
- Proprietary protocol GUIDs not in known databases
- Installation and location call sites
- Module relationships for proprietary protocols

Sources: [uefi_retool.py:128-139](), [README.md:81-102]()

## Configuration System

The CLI tool relies on `config.json` for system configuration. All paths and executable locations are centralized in this configuration file.

### Configuration Schema

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `PE_DIR` | String | Directory for extracted PE/TE modules | `"modules"` |
| `DUMP_DIR` | String | Directory for firmware filesystem dumps | `"all"` |
| `LOGS_DIR` | String | Directory for final analysis results | `"logs"` |
| `IDA_PATH` | String | Path to 32-bit IDA Pro executable | `"C:/IDA/ida.exe"` |
| `IDA64_PATH` | String | Path to 64-bit IDA Pro executable | `"C:/IDA/ida64.exe"` |

### Configuration Loading

The configuration is loaded at module initialization:

```python
# read configuration data
with open(CONFIG_FILE, "rb") as cfile:
    CONFIG = json.load(cfile)
```

### Architecture-Specific IDA Selection

The system automatically selects the appropriate IDA executable based on PE file architecture:

```python
def analyse_module(module, scr_name):
    module_path = os.path.join(CONFIG["PE_DIR"], module)
    machine_type = utils.get_machine_type(module_path)
    ida_exe = IDA64_PATH
    if machine_type == utils.IMAGE_FILE_MACHINE_I386:
        ida_exe = IDA_PATH
```

Sources: [uefi_retool.py:15-26](), [uefi_retool.py:39-54](), [README.md:10-14]()

## Data Flow and Directory Management

The CLI tool manages multiple directories and temporary locations throughout the analysis process.

### Directory Structure and Lifecycle

```mermaid
graph TB
    subgraph "Configuration Directories"
        PE_DIR["CONFIG[PE_DIR]<br/>Extracted PE/TE modules"]
        DUMP_DIR["CONFIG[DUMP_DIR]<br/>Firmware filesystem dump"]
        LOGS_DIR["CONFIG[LOGS_DIR]<br/>Final analysis results"]
    end
    
    subgraph "Temporary Directories"
        PP_TEMP["uefi-retool-pp-guids<br/>Temporary PP analysis logs"]
        ALL_TEMP["uefi-retool-all-info<br/>Temporary full analysis logs"]
    end
    
    subgraph "Processing Flow"
        CLEAR["clear_all()<br/>Clean all directories"]
        EXTRACT["get_efi_images()<br/>Populate PE_DIR and DUMP_DIR"]
        ANALYZE["analyse_all()<br/>Generate temporary logs"]
        AGGREGATE["get_log()<br/>Combine to final JSON"]
    end
    
    subgraph "Final Output"
        ALL_JSON["{firmware}-all-info.json"]
        PP_JSON["{firmware}-pp-guids.json"]
    end
    
    CLEAR --> PE_DIR
    CLEAR --> DUMP_DIR
    CLEAR --> PP_TEMP
    CLEAR --> ALL_TEMP
    
    EXTRACT --> PE_DIR
    EXTRACT --> DUMP_DIR
    
    ANALYZE --> PP_TEMP
    ANALYZE --> ALL_TEMP
    
    AGGREGATE --> ALL_JSON
    AGGREGATE --> PP_JSON
    
    ALL_JSON --> LOGS_DIR
    PP_JSON --> LOGS_DIR
```

### Temporary Directory Management

The system uses temporary directories for intermediate results:

```python
# directories with logs
PP_GUIDS_LOGS = os.path.join(tempfile.gettempdir(), "uefi-retool-pp-guids")
ALL_INFO_LOGS = os.path.join(tempfile.gettempdir(), "uefi-retool-all-info")
```

These directories are cleaned at the start of each analysis to ensure fresh results.

Sources: [uefi_retool.py:27-30](), [uefi_retool.py:74-87](), [uefi_retool.py:89-108]()

## Integration with Analysis Scripts

The CLI tool integrates with IDA Pro analysis scripts that perform the actual UEFI reverse engineering work.

### Analysis Script Integration

```mermaid
graph TB
    subgraph "CLI Tool Process"
        ANALYSE_MODULE["analyse_module()<br/>Per-module processing"]
        ARCH_DETECT["Architecture Detection<br/>get_machine_type()"]
        IDA_SELECT["IDA Executable Selection<br/>IDA_PATH vs IDA64_PATH"]
        CMD_BUILD["Command Line Construction<br/>-c -A -S flags"]
    end
    
    subgraph "IDA Pro Integration"
        IDA_BATCH["IDA Batch Mode<br/>No GUI, automated"]
        SCRIPT_LOAD["Script Loading<br/>-S parameter"]
        AUTO_ANALYZE["Automatic Analysis<br/>-A flag"]
        CLOSE_EXIT["Close on Completion<br/>-c flag"]
    end
    
    subgraph "Analysis Scripts"
        LOG_ALL["log_all.py<br/>Complete UEFI analysis"]
        LOG_PP["log_pp_guids.py<br/>Proprietary protocol focus"]
    end
    
    subgraph "Script Output"
        IDB_FILES["IDA Database Files<br/>.i64, .idb"]
        TEMP_JSON["Temporary JSON Logs<br/>Per-module results"]
    end
    
    ANALYSE_MODULE --> ARCH_DETECT
    ARCH_DETECT --> IDA_SELECT
    IDA_SELECT --> CMD_BUILD
    CMD_BUILD --> IDA_BATCH
    
    IDA_BATCH --> SCRIPT_LOAD
    IDA_BATCH --> AUTO_ANALYZE
    IDA_BATCH --> CLOSE_EXIT
    
    SCRIPT_LOAD --> LOG_ALL
    SCRIPT_LOAD --> LOG_PP
    
    LOG_ALL --> IDB_FILES
    LOG_ALL --> TEMP_JSON
    LOG_PP --> IDB_FILES
    LOG_PP --> TEMP_JSON
```

### Command Line Construction

The CLI tool constructs IDA Pro command lines with specific flags for automation:

```python
analyser = os.path.join("plugins", "uefi_analyser", scr_name)
cmd = " ".join([ida_exe, f"-c -A -S{analyser}", module_path])
```

Where:
- `-c`: Close IDA after script completion
- `-A`: Perform automatic analysis
- `-S`: Execute specified script

Sources: [uefi_retool.py:39-54](), [uefi_retool.py:45-48]()

---


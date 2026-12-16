<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 8 Logging and Output · fetched 2026-11-16 -->

# Logging and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/log_all.py](ida_plugin/uefi_analyser/log_all.py)
- [ida_plugin/uefi_analyser/log_pp_guids.py](ida_plugin/uefi_analyser/log_pp_guids.py)

</details>



This document describes the logging and output systems used by uefi_retool to capture and store analysis results. The system generates structured JSON logs containing UEFI protocol information, boot services usage, and dependency data for both individual modules and complete firmware images.

For information about the analysis features that generate this logged data, see [Analysis Features](#5). For details about configuration of output directories, see [Configuration System](#7.3).

## Overview

The uefi_retool system produces two main categories of output:

1. **Temporary analysis logs** - Generated during IDA Pro batch processing in temporary directories
2. **Final aggregated logs** - Consolidated results stored in the configured logs directory

The logging system uses JSON format for structured data exchange between the IDA Pro plugin components and the CLI orchestration tool.

## Log File Structure and Formats

### Comprehensive Analysis Logs

The `log_all.py` script generates complete analysis logs containing both boot services and protocol information. The JSON structure includes:

| Field | Type | Description |
|-------|------|-------------|
| `module_name` | string | Filename of the analyzed PE/TE module |
| `boot_services` | array | List of detected boot service calls |
| `protocols` | array | List of detected protocol usage |

Each boot service entry contains:
- `address` - Hexadecimal address of the service call
- `bs_name` - Boot service name in format `EFI_BOOT_SERVICES->ServiceName`

Each protocol entry contains:
- `address` - Hexadecimal address of protocol usage
- `service` - Boot service that handles the protocol (`LocateProtocol`, `InstallProtocol`, etc.)
- `protocol_name` - Human-readable protocol name or "ProprietaryProtocol"
- `protocol_place` - Context where protocol was found (`first_argument`, `local_variable`, etc.)
- `guid` - Protocol GUID in string format

### Proprietary Protocol Logs

The `log_pp_guids.py` script generates filtered logs containing only proprietary (unknown) protocols. This format focuses on protocols not found in the known GUID databases:

| Field | Type | Description |
|-------|------|-------------|
| `module_name` | string | Filename of the analyzed module |
| `protocols` | array | List of proprietary protocols only |

Each proprietary protocol entry contains:
- `guid` - Unknown protocol GUID
- `service` - Boot service handling the protocol
- `address` - Hexadecimal address of usage

Sources: [ida_plugin/uefi_analyser/log_all.py:47-71](), [ida_plugin/uefi_analyser/log_pp_guids.py:16-47]()

## Output Directory Structure

The logging system uses a hierarchical directory structure to organize analysis results:

```mermaid
graph TD
    TEMP["Temporary Directory<br/>/tmp or %TEMP%"]
    
    subgraph "Temporary Analysis Logs"
        ALLINFO["uefi-retool-all-info/<br/>Complete analysis results"]
        PPGUIDS["uefi-retool-pp-guids/<br/>Proprietary protocols only"]
    end
    
    subgraph "Final Output Location"
        LOGSDIR["logs/<br/>Configured output directory"]
        ALLJSON["all.json<br/>Aggregated complete results"]
        PPJSON["pp.json<br/>Aggregated proprietary protocols"]
    end
    
    subgraph "File Naming"
        MD5NAME["<md5_hash>.json<br/>Per-module temporary files"]
    end
    
    TEMP --> ALLINFO
    TEMP --> PPGUIDS
    
    ALLINFO --> MD5NAME
    PPGUIDS --> MD5NAME
    
    ALLINFO --> LOGSDIR
    PPGUIDS --> LOGSDIR
    
    LOGSDIR --> ALLJSON
    LOGSDIR --> PPJSON
```

### Temporary Directory Management

During batch analysis, each IDA Pro instance writes individual module results to temporary directories:

- **Complete analysis**: `<temp>/uefi-retool-all-info/`
- **Proprietary protocols**: `<temp>/uefi-retool-pp-guids/`

File names use the MD5 hash of the input PE file to ensure uniqueness and prevent conflicts during parallel processing.

Sources: [ida_plugin/uefi_analyser/log_all.py:60-67](), [ida_plugin/uefi_analyser/log_pp_guids.py:36-43]()

## Analysis Logging Workflow

The logging system integrates with the IDA Pro analysis engine through a structured workflow:

```mermaid
flowchart TD
    START["IDA Pro Batch Analysis"]
    
    subgraph "Analysis Phase"
        ANALYZER["Analyser Class<br/>Core analysis engine"]
        AUTOWAIT["idc.auto_wait()<br/>Wait for IDA analysis"]
        BOOTSERVICES["analyser.get_boot_services()<br/>Detect boot service calls"]
        PROTOCOLS["analyser.get_protocols()<br/>Identify protocol usage"]
        PROTNAMES["analyser.get_prot_names()<br/>Resolve protocol names"]
    end
    
    subgraph "Data Extraction"
        GETBS["get_boot_services()<br/>Extract BS data"]
        GETPROTS["get_protocols()<br/>Extract protocol data"]
        FILTER["Filter Logic<br/>All vs Proprietary only"]
    end
    
    subgraph "Log Generation"
        BUILDDATA["Build JSON Structure<br/>module_name, protocols, boot_services"]
        TEMPDIR["Create Temp Directory<br/>uefi-retool-*"]
        MD5HASH["Generate Filename<br/>MD5 of input file"]
        WRITEJSON["Write JSON File<br/>json.dump()"]
    end
    
    subgraph "Process Control"
        QEXIT["idc.qexit()<br/>Exit IDA Pro"]
    end
    
    START --> ANALYZER
    ANALYZER --> AUTOWAIT
    AUTOWAIT --> BOOTSERVICES
    BOOTSERVICES --> PROTOCOLS
    PROTOCOLS --> PROTNAMES
    
    PROTNAMES --> GETBS
    PROTNAMES --> GETPROTS
    
    GETBS --> FILTER
    GETPROTS --> FILTER
    
    FILTER --> BUILDDATA
    BUILDDATA --> TEMPDIR
    TEMPDIR --> MD5HASH
    MD5HASH --> WRITEJSON
    
    WRITEJSON --> QEXIT
```

### Error Handling

Both logging scripts implement basic error handling:

- Invalid analysis results cause IDA to exit with status `-1`
- Missing temporary directories are created automatically
- JSON serialization errors are not explicitly handled

Sources: [ida_plugin/uefi_analyser/log_all.py:48-71](), [ida_plugin/uefi_analyser/log_pp_guids.py:16-47]()

## Integration with CLI Tool

The CLI tool orchestrates the logging workflow by:

1. **Launching IDA Pro instances** in batch mode with logging scripts
2. **Collecting temporary results** from the temp directories
3. **Aggregating individual logs** into final output files
4. **Cleaning up temporary files** after aggregation

The CLI commands that utilize logging include:

- `get-info` - Uses `log_all.py` for comprehensive analysis
- `get-pp` - Uses `log_pp_guids.py` for proprietary protocol detection

### File Identification System

The logging system uses MD5 hashing for robust file identification:

```python
log_fname = f"{binascii.hexlify(ida_nalt.retrieve_input_file_md5()).decode()}.json"
```

This approach ensures:
- **Unique identification** of each analyzed module
- **Parallel processing safety** during batch analysis
- **Consistent naming** across analysis runs

Sources: [ida_plugin/uefi_analyser/log_all.py:63](), [ida_plugin/uefi_analyser/log_pp_guids.py:39]()

## Data Processing Pipeline

The complete logging pipeline transforms raw IDA analysis into structured JSON output:

```mermaid
flowchart LR
    subgraph "IDA Analysis Data"
        GBOOTSERVICES["analyser.gBServices<br/>Boot service addresses"]
        PROTOCOLS["analyser.Protocols['all']<br/>Protocol detection results"]
        ROOTFILENAME["idaapi.get_root_filename()<br/>Module identifier"]
    end
    
    subgraph "Data Transformation"
        ADDRESSFORMAT["Address Formatting<br/>f'{addr:#x}'"]
        GUIDFORMAT["GUID Conversion<br/>get_guid_str()"]
        NAMERESOLUTION["Protocol Name Resolution<br/>analyser.get_prot_names()"]
    end
    
    subgraph "JSON Structure"
        MODULENAME["module_name field"]
        BOOTSERVICESARRAY["boot_services array"]
        PROTOCOLSARRAY["protocols array"]
    end
    
    subgraph "Output Files"
        TEMPJSON["<md5>.json<br/>Temporary results"]
        FINALJSON["Aggregated JSON<br/>Final output"]
    end
    
    GBOOTSERVICES --> ADDRESSFORMAT
    PROTOCOLS --> GUIDFORMAT
    PROTOCOLS --> NAMERESOLUTION
    ROOTFILENAME --> MODULENAME
    
    ADDRESSFORMAT --> BOOTSERVICESARRAY
    GUIDFORMAT --> PROTOCOLSARRAY
    NAMERESOLUTION --> PROTOCOLSARRAY
    
    MODULENAME --> TEMPJSON
    BOOTSERVICESARRAY --> TEMPJSON
    PROTOCOLSARRAY --> TEMPJSON
    
    TEMPJSON --> FINALJSON
```

The transformation process ensures consistent data formatting and enables reliable aggregation of results from multiple analysis runs.

Sources: [ida_plugin/uefi_analyser/log_all.py:16-44](), [ida_plugin/uefi_analyser/log_pp_guids.py:24-35]()

---


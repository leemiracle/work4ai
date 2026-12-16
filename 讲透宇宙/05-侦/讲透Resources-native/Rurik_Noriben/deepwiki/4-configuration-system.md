<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 4 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

The Configuration System is the central mechanism by which Noriben and its automation components are customized for different environments, analysis scenarios, and operational requirements. This page provides an architectural overview of how configuration data flows through the system, how different configuration sources interact, and how configuration values are consumed by the core analysis engine and automation scripts.

For detailed information about specific configuration settings, see [Noriben.config Reference](#4.1). For filtering rules specifically, see [Approvelist System](#4.2) and [Procmon Filter Configuration](#4.3).

---

## Configuration Architecture Overview

Noriben's configuration system is organized into three distinct layers that serve different components of the analysis workflow:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DEFAULT["Noriben.config<br/>(Default Location)"]
        USER["--config<br/>(User-Specified File)"]
        CLI["Command-Line<br/>Arguments"]
    end
    
    subgraph "Configuration Sections"
        NORIBEN_SECT["[Noriben]<br/>Core Analysis Settings"]
        HOST_SECT["[Noriben_host]<br/>Sandbox VM Settings"]
        FILTER_SECT["[Filters]<br/>Approvelist Rules"]
    end
    
    subgraph "Loading Process"
        READ_CONFIG["read_config()<br/>Noriben.py:225-271"]
        PARSE["configparser.ConfigParser"]
        GLOBAL_VARS["Global Variables<br/>config, *_approvelist"]
    end
    
    subgraph "Consuming Components"
        NORIBEN_PY["Noriben.py<br/>Analysis Engine"]
        SANDBOX_PY["NoribenSandbox.py<br/>Automation Layer"]
        INTEGRATIONS["External Integrations<br/>(Procmon, YARA, VT)"]
    end
    
    DEFAULT --> READ_CONFIG
    USER -.->|"Override"| READ_CONFIG
    CLI -.->|"Override"| GLOBAL_VARS
    
    READ_CONFIG --> PARSE
    PARSE --> NORIBEN_SECT
    PARSE --> HOST_SECT
    PARSE --> FILTER_SECT
    
    NORIBEN_SECT --> GLOBAL_VARS
    HOST_SECT --> GLOBAL_VARS
    FILTER_SECT --> GLOBAL_VARS
    
    GLOBAL_VARS --> NORIBEN_PY
    GLOBAL_VARS --> SANDBOX_PY
    NORIBEN_PY --> INTEGRATIONS
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:1196-1202](), [Noriben.config:1-337]()

---

## Configuration Sources and Precedence

Configuration values are obtained from three sources with increasing precedence:

| Precedence | Source | File Path | When Applied |
|------------|--------|-----------|--------------|
| 1 (Lowest) | Default Config | `Noriben.config` (script directory) | Always loaded first |
| 2 | User Config | Path specified via `--config` | Overrides default values |
| 3 (Highest) | CLI Arguments | Command-line flags | Overrides all file-based config |

### Configuration Loading Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Parser as "argparse.ArgumentParser"
    participant ReadCfg as "read_config()"
    participant CfgParser as "configparser.ConfigParser"
    participant Globals as "Global Variables"
    
    Main->>Main: "Determine script_cwd"
    Main->>ReadCfg: "read_config('Noriben.config')"
    activate ReadCfg
    
    ReadCfg->>CfgParser: "ConfigParser(inline_comment_prefixes)"
    ReadCfg->>CfgParser: "read_file(config_filename)"
    CfgParser-->>ReadCfg: "file_config object"
    
    ReadCfg->>ReadCfg: "Parse [Noriben] section"
    ReadCfg->>ReadCfg: "Parse [Filters] section"
    ReadCfg->>Globals: "Set global_approvelist"
    ReadCfg->>Globals: "Set reg_approvelist"
    ReadCfg->>Globals: "Set file_approvelist"
    ReadCfg->>Globals: "Set cmd_approvelist"
    ReadCfg->>Globals: "Set net_approvelist"
    ReadCfg->>Globals: "Set hash_approvelist"
    ReadCfg-->>Main: "config dict"
    deactivate ReadCfg
    
    Main->>Parser: "parse_args()"
    Parser-->>Main: "args"
    
    alt args.config exists
        Main->>ReadCfg: "read_config(args.config)"
        ReadCfg-->>Main: "Updated config dict"
    end
    
    Main->>Main: "Apply CLI overrides<br/>(debug, timeout, output, etc.)"
    Main->>Globals: "Update config dict"
```

**Sources:** [Noriben.py:1156-1295](), [Noriben.py:225-271]()

---

## Configuration Sections

### Section Structure

The configuration file is divided into three INI-style sections:

```mermaid
graph LR
    CONFIG["Noriben.config"]
    
    CONFIG --> NORIBEN["[Noriben]"]
    CONFIG --> HOST["[Noriben_host]"]
    CONFIG --> FILTERS["[Filters]"]
    
    NORIBEN --> N1["procmon"]
    NORIBEN --> N2["timeout_seconds"]
    NORIBEN --> N3["debug"]
    NORIBEN --> N4["generalize_paths"]
    NORIBEN --> N5["virustotal_api_key"]
    NORIBEN --> N6["yara_folder"]
    NORIBEN --> N7["hash_type"]
    NORIBEN --> N8["output_folder"]
    
    HOST --> H1["vm_user"]
    HOST --> H2["vm_pass"]
    HOST --> H3["vmrun"]
    HOST --> H4["vmx"]
    HOST --> H5["vboxmanage"]
    HOST --> H6["guest_python_path"]
    HOST --> H7["noriben_path"]
    
    FILTERS --> F1["global_approvelist"]
    FILTERS --> F2["file_approvelist"]
    FILTERS --> F3["reg_approvelist"]
    FILTERS --> F4["cmd_approvelist"]
    FILTERS --> F5["net_approvelist"]
    FILTERS --> F6["hash_approvelist"]
```

**Sources:** [Noriben.config:1-337]()

### Configuration Section Mapping

| Section | Purpose | Consumed By | Key Settings |
|---------|---------|-------------|--------------|
| `[Noriben]` | Core analysis engine behavior | `Noriben.py` | `procmon`, `timeout_seconds`, `debug`, `generalize_paths`, `virustotal_api_key`, `yara_folder`, `hash_type`, `output_folder` |
| `[Noriben_host]` | VM automation and sandbox orchestration | `NoribenSandbox.py` | `vm_user`, `vm_pass`, `vmrun`, `vmx`, `vboxmanage`, `guest_python_path`, `noriben_path` |
| `[Filters]` | Event filtering and noise reduction | `Noriben.py` via approvelist globals | Six approvelist types (global, file, reg, cmd, net, hash) |

**Sources:** [Noriben.config:1-16](), [Noriben.config:18-52](), [Noriben.config:55-336]()

---

## Configuration Loading Implementation

### The read_config() Function

The `read_config()` function is responsible for parsing configuration files and populating global variables:

```mermaid
graph TB
    ENTRY["read_config(config_filename)"]
    
    ENTRY --> OPEN["Open file with UTF-8 encoding<br/>Noriben.py:241"]
    OPEN --> PARSER["ConfigParser with inline comments<br/>Noriben.py:240"]
    PARSER --> READ["read_file() to parse INI<br/>Noriben.py:242"]
    
    READ --> NORIBEN_OPT["Process [Noriben] options<br/>Noriben.py:245-251"]
    READ --> FILTER_OPT["Process [Filters] options<br/>Noriben.py:253-258"]
    
    NORIBEN_OPT --> BOOL_CONV["Convert 'true'/'false' strings<br/>to boolean<br/>Noriben.py:248-249"]
    NORIBEN_OPT --> CONFIG_DICT["Build config dictionary"]
    
    FILTER_OPT --> SPLIT["Split comma-separated lists<br/>Noriben.py:253-258"]
    FILTER_OPT --> GLOBALS["Set global approvelist variables<br/>global_approvelist, etc."]
    
    GLOBALS --> APPEND["Append procmon executable<br/>to global_approvelist<br/>Noriben.py:261-262"]
    
    CONFIG_DICT --> RETURN["Return config dict"]
    GLOBALS --> RETURN
    
    READ --> ERROR_HANDLER["Exception Handlers<br/>Noriben.py:264-270"]
    ERROR_HANDLER --> EXIT["sys.exit(12)"]
```

**Sources:** [Noriben.py:225-271]()

### Global Configuration Variables

The configuration system maintains several global variables that are accessed throughout the codebase:

| Variable | Type | Purpose | Initialized At |
|----------|------|---------|----------------|
| `config` | `dict` | Core configuration settings from `[Noriben]` section | [Noriben.py:178]() |
| `global_approvelist` | `list[str]` | Universal filter rules applied to all event types | [Noriben.py:179]() |
| `reg_approvelist` | `list[str]` | Registry-specific filter rules | [Noriben.py:180]() |
| `file_approvelist` | `list[str]` | File system filter rules | [Noriben.py:181]() |
| `cmd_approvelist` | `list[str]` | Process/command filter rules | [Noriben.py:182]() |
| `net_approvelist` | `list[str]` | Network activity filter rules | [Noriben.py:183]() |
| `hash_approvelist` | `list[str]` | File hash filter rules | [Noriben.py:184]() |

**Sources:** [Noriben.py:178-184](), [Noriben.py:234-236]()

---

## Command-Line Override System

Command-line arguments provide the highest precedence configuration mechanism, allowing runtime customization without modifying configuration files:

```mermaid
graph TB
    CLI["Command-Line Arguments"]
    
    CLI --> CONFIG_FILE["--config<br/>Specify alternate config file<br/>Noriben.py:1177"]
    CLI --> CSV_FILE["--csv<br/>Re-analyze existing CSV<br/>Noriben.py:1174"]
    CLI --> PML_FILE["--pml<br/>Re-analyze existing PML<br/>Noriben.py:1175"]
    CLI --> FILTER["--filter<br/>Alternate Procmon PMC filter<br/>Noriben.py:1176"]
    CLI --> HASH["--hash<br/>Hash approvelist file<br/>Noriben.py:1178"]
    CLI --> HASHTYPE["--hashtype<br/>Hash algorithm (MD5/SHA1/SHA256)<br/>Noriben.py:1179"]
    CLI --> TIMEOUT["--timeout<br/>Analysis duration in seconds<br/>Noriben.py:1183"]
    CLI --> OUTPUT["--output<br/>Output directory path<br/>Noriben.py:1184"]
    CLI --> YARA["--yara<br/>YARA rules directory<br/>Noriben.py:1185"]
    CLI --> CMD["--cmd<br/>Command line to execute<br/>Noriben.py:1186"]
    CLI --> DEBUG["--debug<br/>Enable debug logging<br/>Noriben.py:1187"]
    CLI --> HEADLESS["--headless<br/>No GUI on VM<br/>Noriben.py:1180"]
    CLI --> HUMAN["--human<br/>Emulate human activity<br/>Noriben.py:1182"]
    CLI --> TROUBLE["--troubleshoot<br/>Pause before exit<br/>Noriben.py:1188"]
    
    CONFIG_FILE --> OVERRIDE1["Replaces entire config<br/>Noriben.py:1198-1202"]
    DEBUG --> OVERRIDE2["config['debug'] = True<br/>Noriben.py:1204-1205"]
    HEADLESS --> OVERRIDE3["config['headless'] = True<br/>Noriben.py:1221-1222"]
    HASHTYPE --> OVERRIDE4["config['hash_type'] = args.hashtype<br/>Noriben.py:1224-1225"]
    TIMEOUT --> OVERRIDE5["config['timeout_seconds'] = args.timeout<br/>Noriben.py:1357-1358"]
    OUTPUT --> OVERRIDE6["config['output_folder'] = args.output<br/>Noriben.py:1265-1272"]
    YARA --> OVERRIDE7["config['yara_folder'] = args.yara<br/>Noriben.py:1276-1284"]
```

**Sources:** [Noriben.py:1173-1190](), [Noriben.py:1196-1284](), [Noriben.py:1357-1363]()

---

## Configuration Usage by Components

### Noriben.py Core Engine

The core analysis engine accesses configuration through the global `config` dictionary and approvelist variables:

| Configuration Key | Usage Location | Purpose |
|-------------------|----------------|---------|
| `config['procmon']` | [Noriben.py:686](), [Noriben.py:1260]() | Locate Procmon executable |
| `config['debug']` | [Noriben.py:339](), [Noriben.py:1289]() | Control debug logging |
| `config['timeout_seconds']` | [Noriben.py:1411-1430]() | Set analysis duration |
| `config['generalize_paths']` | [Noriben.py:890](), [Noriben.py:925]() | Enable path generalization |
| `config['output_folder']` | [Noriben.py:1267-1272](), [Noriben.py:1368]() | Set output directory |
| `config['yara_folder']` | [Noriben.py:867-870](), [Noriben.py:904-905]() | Enable YARA scanning |
| `config['virustotal_api_key']` | [Noriben.py:451](), [Noriben.py:502]() | Enable VirusTotal queries |
| `config['hash_type']` | [Noriben.py:713-719](), [Noriben.py:928]() | Select hash algorithm |
| `config['troubleshoot']` | [Noriben.py:315-317]() | Pause on exit for debugging |
| `config['headless']` | Referenced in automation | Suppress GUI output |

**Sources:** [Noriben.py:339](), [Noriben.py:686](), [Noriben.py:713-719](), [Noriben.py:867-870](), [Noriben.py:1411-1430]()

### Approvelist Filter System

Approvelist configuration is consumed by the `approvelist_scan()` function:

```mermaid
graph TB
    PARSE_CSV["parse_csv()<br/>Noriben.py:850"]
    
    PARSE_CSV --> PROC_CHECK["Process Create Event<br/>Noriben.py:885-897"]
    PARSE_CSV --> FILE_CHECK["File Events<br/>Noriben.py:899-944"]
    PARSE_CSV --> REG_CHECK["Registry Events<br/>Noriben.py:971-1023"]
    PARSE_CSV --> NET_CHECK["Network Events<br/>Noriben.py:1025-1067"]
    
    PROC_CHECK --> AL_SCAN1["approvelist_scan(cmd_approvelist)<br/>Noriben.py:886"]
    FILE_CHECK --> AL_SCAN2["approvelist_scan(file_approvelist)<br/>Noriben.py:900"]
    REG_CHECK --> AL_SCAN3["approvelist_scan(reg_approvelist)<br/>Noriben.py:972"]
    NET_CHECK --> AL_SCAN4["approvelist_scan(net_approvelist)<br/>Noriben.py:1026"]
    
    AL_SCAN1 --> AL_FUNC["approvelist_scan()<br/>Noriben.py:750-771"]
    AL_SCAN2 --> AL_FUNC
    AL_SCAN3 --> AL_FUNC
    AL_SCAN4 --> AL_FUNC
    
    AL_FUNC --> COMBINE["Combine specific + global_approvelist<br/>Noriben.py:761"]
    COMBINE --> REGEX["Regex match each filter<br/>Noriben.py:764-766"]
    REGEX --> RESULT["Return True if match found"]
```

**Sources:** [Noriben.py:750-771](), [Noriben.py:886](), [Noriben.py:900](), [Noriben.py:972](), [Noriben.py:1026]()

### NoribenSandbox.py Automation

The automation layer uses configuration from the `[Noriben_host]` section. While NoribenSandbox.py is not shown in the provided files, the configuration structure indicates it consumes these settings:

| Configuration Key | Purpose |
|-------------------|---------|
| `vm_user` | Guest VM username for authentication |
| `vm_pass` | Guest VM password for authentication |
| `vmrun` | Path to VMware vmrun executable |
| `vmx` | Path to VMware .vmx file |
| `vboxmanage` | Path to VirtualBox VBoxManage executable |
| `vbox_uuid` | VirtualBox VM UUID |
| `guest_python_path` | Python interpreter path in guest VM |
| `noriben_path` | Noriben installation path in guest |
| `guest_malware_path` | Temporary malware storage path |
| `error_tolerance` | Maximum errors before abort |

**Sources:** [Noriben.config:18-52]()

---

## Configuration File Format

### INI-Style Syntax

Configuration files use standard INI format with special handling:

```mermaid
graph LR
    FORMAT["INI File Format"]
    
    FORMAT --> SECTIONS["[Section] Headers"]
    FORMAT --> KEYVAL["key = value pairs"]
    FORMAT --> COMMENTS["# and ; inline comments<br/>Noriben.py:240"]
    FORMAT --> MULTILINE["Multiline values<br/>(comma-separated)"]
    
    SECTIONS --> VALIDATION["Section validation"]
    KEYVAL --> EXPANSION["os.path.expandvars()<br/>for %% variables<br/>Noriben.py:762"]
    MULTILINE --> SPLIT["split(',') processing<br/>Noriben.py:253-258"]
```

**Key Syntax Features:**

- **Section Headers:** `[Noriben]`, `[Noriben_host]`, `[Filters]`
- **Inline Comments:** Both `#` and `;` prefixes supported [Noriben.py:240]()
- **Environment Variables:** Double percent signs `%%` are expanded (e.g., `%%WinDir%%`) [Noriben.py:762]()
- **Boolean Values:** Strings `"true"` and `"false"` converted to Python booleans [Noriben.py:248-249]()
- **List Values:** Comma-separated strings split into Python lists [Noriben.py:253-258]()
- **Regex Patterns:** Filter values treated as regular expressions [Noriben.py:764]()

**Sources:** [Noriben.py:240](), [Noriben.py:248-249](), [Noriben.py:253-258](), [Noriben.py:762]()

---

## Error Handling

Configuration errors are handled with specific exit codes:

| Error Code | Condition | Location |
|------------|-----------|----------|
| 12 | Missing section header in config file | [Noriben.py:264-266]() |
| 12 | Generic config parsing exception | [Noriben.py:267-270]() |
| 14 | Configuration issue (general) | [Noriben.py:206]() |

```mermaid
graph TB
    READ["read_config()"]
    
    READ --> TRY["try: Parse config file"]
    TRY --> SUCCESS["Return config dict"]
    
    TRY --> CATCH1["except MissingSectionHeaderError<br/>Noriben.py:264"]
    TRY --> CATCH2["except Exception<br/>Noriben.py:267"]
    
    CATCH1 --> PRINT1["Print error message"]
    CATCH2 --> PRINT2["Print exception"]
    
    PRINT1 --> EXIT1["sys.exit(12)"]
    PRINT2 --> SLEEP["time.sleep(5)"]
    SLEEP --> EXIT2["sys.exit(12)"]
```

**Sources:** [Noriben.py:191-208](), [Noriben.py:264-270]()

---

## Configuration Validation

### Procmon Executable Validation

The `check_procmon()` function validates the configured Procmon path:

```mermaid
graph TB
    CHECK["check_procmon()<br/>Noriben.py:679-701"]
    
    CHECK --> TEST1["Test config['procmon'] path<br/>Noriben.py:686-690"]
    TEST1 -->|"exists"| RETURN1["Return path"]
    
    TEST1 -->|"not found"| TEST2["Search PATH environment<br/>Noriben.py:692-696"]
    TEST2 -->|"found"| RETURN2["Return path"]
    
    TEST2 -->|"not found"| TEST3["Check script_cwd<br/>Noriben.py:698-699"]
    TEST3 -->|"found"| RETURN3["Return path"]
    
    TEST3 -->|"not found"| RETURN_EMPTY["Return empty string"]
    RETURN_EMPTY --> ERROR["Error 2: Unable to find procmon.exe<br/>Noriben.py:1260-1261"]
```

**Sources:** [Noriben.py:679-701](), [Noriben.py:1258-1261]()

### Output Folder Validation

Output directory validation with automatic creation:

```mermaid
graph TB
    MAIN["main()"]
    
    MAIN --> CHECK_ARG["args.output specified?<br/>Noriben.py:1265"]
    CHECK_ARG -->|"yes"| OVERRIDE["config['output_folder'] = args.output<br/>Noriben.py:1266"]
    
    OVERRIDE --> EXISTS["os.path.exists()?<br/>Noriben.py:1267"]
    EXISTS -->|"no"| MKDIR["os.mkdir()<br/>Noriben.py:1269"]
    MKDIR --> SUCCESS["Continue"]
    
    EXISTS -->|"yes"| SUCCESS
    
    MKDIR --> OSERROR["except OSError"]
    OSERROR --> EXIT["Error 3: Unable to create directory<br/>Noriben.py:1271-1272"]
```

**Sources:** [Noriben.py:1265-1273]()

---

## Best Practices

### Configuration File Management

1. **Keep Default Clean:** Maintain `Noriben.config` with environment-agnostic defaults
2. **Use Custom Configs:** Create environment-specific config files (e.g., `Noriben.lab.config`, `Noriben.prod.config`)
3. **Version Control:** Track configuration files separately from code to preserve custom filter rules
4. **Document Customizations:** Add comments explaining non-obvious filter rules

### Command-Line Usage

1. **One-Off Changes:** Use CLI arguments for temporary overrides (e.g., `--timeout 600`)
2. **Persistent Changes:** Modify configuration files for repeated use
3. **Testing:** Use `--debug` and `--troubleshoot` flags when developing new configurations

### Filter Development

1. **Start Broad:** Begin with permissive filters and tighten based on results
2. **Test Incrementally:** Add filters one at a time to identify which reduces desired events
3. **Use Regex Carefully:** Test regex patterns to avoid unintended matches
4. **Environment Variables:** Prefer `%%Variable%%` format over hardcoded paths for portability

**Sources:** [Noriben.config:56-61]()

---


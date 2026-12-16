<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 3 Core Analysis Engine · fetched 2026-11-16 -->

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



The Core Analysis Engine is the central component of Noriben, implemented in `Noriben.py`. This script orchestrates Procmon to capture system activity, processes the resulting logs, applies filtering rules, enriches data with external intelligence sources, and generates comprehensive analysis reports. It serves as both a standalone malware analysis tool for interactive use and as the execution engine called by automation scripts.

For information about automated VM-based execution using this engine, see [Automated Sandbox System](#5). For configuration details, see [Configuration System](#4). For understanding the generated output files, see [Analysis Output and Reports](#6).

## Architecture Overview

The Core Analysis Engine follows a linear pipeline architecture where each stage transforms data from one format to another, progressively refining raw system events into actionable intelligence.

**Primary Execution Flow**

```mermaid
flowchart TD
    Start["main()"] --> ConfigLoad["read_config()<br/>Load configuration"]
    ConfigLoad --> ArgParse["Parse command-line<br/>arguments"]
    ArgParse --> Mode{Execution<br/>Mode?}
    
    Mode -->|Reanalyze PML| PMLMode["Process existing<br/>PML file"]
    Mode -->|Reanalyze CSV| CSVMode["Process existing<br/>CSV file"]
    Mode -->|Live Capture| LiveMode["Launch new<br/>capture"]
    
    PMLMode --> PMLConvert["process_pml_to_csv()"]
    PMLConvert --> ParseStage
    
    CSVMode --> ParseStage
    
    LiveMode --> CheckProcmon["check_procmon()<br/>Locate executable"]
    CheckProcmon --> LaunchCapture["launch_procmon_capture()<br/>Start Procmon"]
    LaunchCapture --> ExecMalware{Execute<br/>Malware?}
    ExecMalware -->|Yes| RunCmd["subprocess.Popen()<br/>Execute --cmd"]
    ExecMalware -->|No| ManualExec["Wait for manual<br/>execution"]
    RunCmd --> Wait["Sleep for<br/>timeout_seconds"]
    ManualExec --> Wait
    Wait --> Terminate["terminate_procmon()"]
    Terminate --> Convert["process_pml_to_csv()"]
    Convert --> ParseStage["parse_csv()"]
    
    ParseStage --> Generate["Generate report<br/>and timeline"]
    Generate --> Output["Write TXT and CSV<br/>output files"]
    Output --> Done["terminate_self()"]
```

**Sources:** [Noriben.py:1156-1460]()

The engine supports three distinct operational modes:

| Mode | Trigger | Purpose | Function Entry Point |
|------|---------|---------|---------------------|
| Live Capture | Default execution | Monitor malware execution in real-time | `main()` → `launch_procmon_capture()` |
| PML Reanalysis | `--pml <file>` | Reprocess existing Procmon binary log | `main()` → `process_pml_to_csv()` |
| CSV Reanalysis | `--csv <file>` | Reparse existing CSV with updated filters | `main()` → `parse_csv()` |

**Sources:** [Noriben.py:1297-1355]()

## Core Components

### Configuration Management

The engine uses a hierarchical configuration system where settings cascade from multiple sources with increasing precedence:

```mermaid
flowchart LR
    Default["Noriben.config<br/>(default location)"] --> ConfigDict["config dictionary"]
    UserConfig["--config <file><br/>(user-specified)"] -.->|Override| ConfigDict
    CLIArgs["Command-line<br/>arguments"] -.->|Override| ConfigDict
    
    ConfigDict --> GlobalApprove["global_approvelist"]
    ConfigDict --> RegApprove["reg_approvelist"]
    ConfigDict --> FileApprove["file_approvelist"]
    ConfigDict --> CmdApprove["cmd_approvelist"]
    ConfigDict --> NetApprove["net_approvelist"]
    ConfigDict --> HashApprove["hash_approvelist"]
    
    ConfigDict --> ProcmonPath["procmon executable path"]
    ConfigDict --> OutputPath["output_folder"]
    ConfigDict --> YaraPath["yara_folder"]
    ConfigDict --> VTKey["virustotal_api_key"]
    ConfigDict --> Timeout["timeout_seconds"]
    ConfigDict --> HashType["hash_type"]
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:1195-1295]()

The `read_config()` function parses the configuration file and populates six global approvelist variables along with operational parameters. Configuration sections include:

- **[Noriben]**: Core operational settings (procmon path, output folder, timeout, debug mode)
- **[Filters]**: Six category-specific approvelist arrays for filtering events

**Sources:** [Noriben.py:225-271]()

### Procmon Orchestration

The engine controls the Procmon executable through three primary functions that manage its lifecycle:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Launch as launch_procmon_capture()
    participant Procmon as Procmon.exe
    participant Term as terminate_procmon()
    participant Convert as process_pml_to_csv()
    
    Main->>Launch: Start capture
    Launch->>Procmon: /BackingFile /Quiet /Minimized
    Note over Launch: Sleep 3 seconds
    Launch-->>Main: Process started
    
    Note over Main: Malware execution<br/>+ timeout period
    
    Main->>Term: Stop capture
    Term->>Procmon: /Terminate
    Procmon-->>Term: Graceful shutdown
    Note over Term: timeout=600s
    Term-->>Main: Capture complete
    
    Main->>Convert: Convert PML to CSV
    Convert->>Procmon: /OpenLog /SaveApplyFilter /saveas
    Procmon-->>Convert: CSV file created
    Convert-->>Main: Conversion complete
```

**Sources:** [Noriben.py:805-848](), [Noriben.py:774-803]()

**Function: `launch_procmon_capture(procmonexe, pml_file, pmc_file)`**

Initiates Procmon with a backing file for event capture. The command line constructed is:

```
"{procmon}" /BackingFile "{pml_file}" /Quiet /Minimized [/LoadConfig "{pmc_file}"]
```

The function starts the process asynchronously using `subprocess.Popen()` and sleeps for 3 seconds to ensure Procmon initializes before returning control.

**Sources:** [Noriben.py:805-824]()

**Function: `terminate_procmon(procmonexe)`**

Cleanly terminates Procmon capture using the `/Terminate` flag. Implements a 600-second timeout to prevent indefinite hangs. If the timeout expires, the process is forcibly killed using `process.kill()`.

**Sources:** [Noriben.py:827-848]()

**Function: `process_pml_to_csv(procmonexe, pml_file, pmc_file, csv_file)`**

Converts the binary PML format to CSV for parsing. The command line is:

```
"{procmon}" /OpenLog "{pml_file}" /SaveApplyFilter /saveas "{csv_file}" [/LoadConfig "{pmc_file}"]
```

The `/SaveApplyFilter` flag ensures that any PMC filter rules are applied during conversion. This function is synchronous and waits for completion.

**Sources:** [Noriben.py:774-803]()

### Event Processing Pipeline

The `parse_csv()` function is the heart of the analysis engine, transforming raw Procmon events into categorized, enriched intelligence.

```mermaid
flowchart TD
    Start["parse_csv(csv_file, report, timeline)"] --> Init["Initialize output lists:<br/>process_output[]<br/>file_output[]<br/>reg_output[]<br/>net_output[]<br/>error_output[]"]
    
    Init --> YaraCheck{yara_folder<br/>configured?}
    YaraCheck -->|Yes| YaraLoad["yara_import_rules()<br/>Load YARA rules"]
    YaraCheck -->|No| StartParse
    YaraLoad --> StartParse["Open CSV with<br/>csv.DictReader()"]
    
    StartParse --> LoopStart["For each row<br/>in CSV"]
    LoopStart --> EventType{Operation<br/>Type?}
    
    EventType -->|Process Create| ProcCreate["Check cmd_approvelist<br/>Extract cmdline & PID<br/>generalize_var() if enabled"]
    EventType -->|CreateFile| FileCreate["Check file_approvelist<br/>hash_file()<br/>yara_filescan()<br/>virustotal_query_hash()"]
    EventType -->|SetDispositionInformationFile| FileDelete["Check file_approvelist<br/>Extract path"]
    EventType -->|SetRenameInformationFile| FileRename["Check file_approvelist<br/>Extract from/to paths"]
    EventType -->|RegCreateKey| RegCreate["Check reg_approvelist<br/>Deduplicate entries"]
    EventType -->|RegSetValue| RegSet["Check reg_approvelist<br/>Parse Length & Data fields"]
    EventType -->|RegDeleteValue/Key| RegDelete["Check reg_approvelist"]
    EventType -->|UDP Send/Receive| UDPNet["Check net_approvelist<br/>protocol_replace()"]
    EventType -->|TCP Send/Receive| TCPNet["Check net_approvelist<br/>protocol_replace()"]
    
    ProcCreate --> Append["Append to process_output[]<br/>& timeline[]"]
    FileCreate --> Append
    FileDelete --> Append
    FileRename --> Append
    RegCreate --> Append
    RegSet --> Append
    RegDelete --> Append
    UDPNet --> Append
    TCPNet --> Append
    
    Append --> LoopStart
    LoopStart -->|Done| BuildReport["Build report sections:<br/>Header, Processes,<br/>Files, Registry,<br/>Network, Unique Hosts"]
    BuildReport --> Return["Return via<br/>report[] and timeline[]"]
```

**Sources:** [Noriben.py:850-1153]()

#### Event Categories and Operations

The parser recognizes and processes nine distinct Procmon operation types:

| Category | Operations Monitored | Approvelist Applied | Enrichment |
|----------|---------------------|--------------------|--------------|
| Process | `Process Create` | `cmd_approvelist` | Command line, PIDs |
| File | `CreateFile`, `SetDispositionInformationFile`, `SetRenameInformationFile` | `file_approvelist` | MD5/SHA1/SHA256, YARA, VirusTotal |
| Registry | `RegCreateKey`, `RegSetValue`, `RegDeleteValue`, `RegDeleteKey` | `reg_approvelist` | Data values (if Length > 0) |
| Network | `UDP Send`, `UDP Receive`, `TCP Send`, `TCP Receive` | `net_approvelist` | Protocol resolution, unique hosts |

**Sources:** [Noriben.py:885-1067]()

#### Filtering Mechanism

The `approvelist_scan()` function implements the filtering system:

```python
def approvelist_scan(approvelist, data):
    for event in data.values():
        for good_item in approvelist + global_approvelist:
            good_item = os.path.expandvars(good_item).replace('\\', '\\\\')
            search_result = re.search(good_item, event, flags=re.IGNORECASE)
            if search_result:
                return True
    return False
```

This function:
1. Merges category-specific approvelist with `global_approvelist`
2. Expands environment variables in patterns (e.g., `%WinDir%`)
3. Performs case-insensitive regex matching against all event fields
4. Returns `True` if any pattern matches (event is filtered out)

**Sources:** [Noriben.py:750-771]()

### Path Generalization

The engine can transform absolute Windows paths into portable environment variable representations:

```mermaid
flowchart LR
    Init["generalize_vars_init()"] --> BuildList["Build path_general_list[]<br/>from environment variables"]
    BuildList --> Vars["Environment variables:<br/>%AllUsersProfile%<br/>%LocalAppData%<br/>%AppData%<br/>%ProgramFiles%<br/>%ProgramData%<br/>%Public%<br/>%Temp%<br/>%UserProfile%<br/>%WinDir%"]
    
    Vars --> Expand["os.path.expandvars()<br/>Resolve to actual paths"]
    Expand --> Store["Store as [var, path] tuples"]
    
    Parse["parse_csv() encounters path"] --> Check{generalize_paths<br/>enabled?}
    Check -->|Yes| GenFunc["generalize_var(path_string)"]
    Check -->|No| Output
    GenFunc --> Replace["re.sub() replace each<br/>resolved path with variable"]
    Replace --> Output["Generalized path"]
```

**Sources:** [Noriben.py:356-412](), [Noriben.py:890-891](), [Noriben.py:925-926]()

This feature is particularly valuable for IOC (Indicator of Compromise) generation, as it makes file paths portable across different systems. For example:

- `C:\Users\analyst\AppData\Roaming\malware.exe` → `%AppData%\malware.exe`
- `C:\Windows\System32\cmd.exe` → `%WinDir%\System32\cmd.exe`

## External Service Integrations

### YARA Pattern Matching

The engine integrates YARA for signature-based file detection:

```mermaid
flowchart TD
    Config{yara_folder<br/>specified?} -->|Yes| Import["yara_import_rules(yara_path)"]
    Config -->|No| Skip["Skip YARA scanning"]
    
    Import --> ListFiles["os.listdir()<br/>Find .yar files"]
    ListFiles --> Validate["yara_rule_check()<br/>Compile & validate each"]
    Validate --> CompileAll["yara.compile(filepaths=yara_files)"]
    CompileAll --> RulesObj["Return yara.Rules object"]
    
    RulesObj --> UsedIn["Used in parse_csv()"]
    UsedIn --> FileEvent["CreateFile event<br/>SUCCESS result"]
    FileEvent --> ScanCall["yara_filescan(path, rules)"]
    ScanCall --> Match["rules.match(file_path)"]
    Match --> Result{Matches<br/>found?}
    Result -->|Yes| Format["Format as:<br/>[YARA: rule1, rule2]"]
    Result -->|No| Empty["Return empty string"]
    Format --> AppendOutput
    Empty --> AppendOutput["Append to file_output[]"]
```

**Sources:** [Noriben.py:560-641](), [Noriben.py:904-905]()

**Function: `yara_import_rules(yara_path)`**

Scans a directory for `.yar` files, validates each through compilation, and returns a unified `yara.Rules` object. Invalid rules are logged to debug output but do not halt execution.

**Sources:** [Noriben.py:580-612]()

**Function: `yara_filescan(file_path, rules)`**

Scans a single file against loaded rules. Returns a formatted string like `[YARA: Trojan.Generic, Backdoor.RAT]` if matches are found, or an empty string otherwise. Handles `yara.Error` exceptions gracefully (e.g., file access denied).

**Sources:** [Noriben.py:615-640]()

### VirusTotal Intelligence

When a valid API key is configured, the engine queries VirusTotal for file reputation data:

```mermaid
flowchart TD
    Start["CreateFile event detected"] --> Hash["hash_file(path)<br/>Compute hash"]
    Hash --> ApproveCheck{Hash in<br/>hash_approvelist?}
    ApproveCheck -->|Yes| Skip["Skip VirusTotal query"]
    ApproveCheck -->|No| VTEnabled{use_virustotal<br/>enabled?}
    VTEnabled -->|No| Continue["Continue without VT"]
    VTEnabled -->|Yes| Cache{Hash in<br/>vt_results?}
    Cache -->|Yes| UseCached["Return cached result"]
    Cache -->|No| Query["virustotal_query_hash(hash, path)"]
    
    Query --> HTTPReq["requests.post()<br/>VT API v2"]
    HTTPReq --> Status{HTTP Status}
    
    Status -->|200 OK| ParseResp["Parse JSON response"]
    Status -->|204 Rate Limit| Sleep["Sleep 60s<br/>Retry"]
    Status -->|404 Not Found| Upload["virustotal_upload_file(path)<br/>Submit sample"]
    
    ParseResp --> RespCode{response_code}
    RespCode -->|1 SUCCESS| Format["Format as:<br/>[VT: X/Y]"]
    RespCode -->|-2 IN_QUEUE| WaitRetry["Sleep 30s<br/>Retry query"]
    RespCode -->|0 NOT_EXIST| Upload
    
    Upload --> RetryQuery["Recursive call:<br/>virustotal_query_hash()"]
    
    Format --> StoreCache["vt_results[hash] = result<br/>vt_dump.append(data)"]
    StoreCache --> Return["Return result string"]
    UseCached --> Return
    Skip --> Return
    Continue --> Return
```

**Sources:** [Noriben.py:434-558](), [Noriben.py:922-923]()

**Function: `virustotal_query_hash(hashval, path)`**

Implements intelligent caching and rate limiting:

1. **Cache Check**: First checks `vt_results` dictionary for previous queries
2. **Rate Limiting**: Automatically sleeps 60 seconds on HTTP 204 responses
3. **Auto-Upload**: Submits files not in VT database using `virustotal_upload_file()`
4. **Queue Handling**: Retries after 30 seconds for samples in analysis queue
5. **Result Format**: Returns `[VT: positives/total]` (e.g., `[VT: 42/70]`)

The function also populates the `vt_dump` list with full JSON responses for debug logging.

**Sources:** [Noriben.py:460-557]()

### Hash Whitelisting

The engine supports MD5/SHA1/SHA256 hash whitelists to filter known-good files:

```mermaid
flowchart LR
    CLI["--hash <file>"] --> Read["read_hash_file(hash_filename)"]
    Read --> Parse["csv.DictReader()<br/>Parse file"]
    Parse --> Validate["Validate hex format<br/>& length (32/40/64)"]
    Validate --> Append["Append to<br/>hash_approvelist[]"]
    
    FileEvent["CreateFile event"] --> HashCalc["hash_file(path)"]
    HashCalc --> HashCheck{Hash in<br/>hash_approvelist?}
    HashCheck -->|Yes| Skip["Skip event<br/>(filtered)"]
    HashCheck -->|No| Process["Process normally<br/>with VT/YARA"]
```

**Sources:** [Noriben.py:415-431](), [Noriben.py:917-919]()

This feature is particularly useful for filtering out legitimate system files when analyzing malware that touches many Windows components.

## Error Handling

The engine uses a centralized error code system defined in the `noriben_errors` dictionary:

| Code | Error Name | Description |
|------|-----------|-------------|
| 0 | Successful execution | Normal termination |
| 1 | PML file was not found | Procmon log missing after capture |
| 2 | Unable to find procmon.exe | Procmon executable not in path or script directory |
| 3 | Unable to create output directory | Filesystem permissions issue |
| 4 | Windows refusing execution | File permissions or policy block |
| 5 | Could not create CSV | PML conversion failure |
| 6 | Could not find malware file | `--cmd` target doesn't exist |
| 7 | Error converting PML to CSV | Procmon conversion error |
| 8 | Error creating PML | Procmon capture failure |
| 10 | Invalid arguments given | Command-line argument error |
| 11 | Missing Python module | Required library not installed |
| 12 | Error in host module configuration | Config file parse error |
| 13 | Required file not found | General file not found |
| 14 | Configuration issue | Invalid configuration value |
| 50 | General error | Catch-all error code |

**Sources:** [Noriben.py:191-222]()

The `terminate_self(error)` function provides graceful shutdown:

1. Prints error code and message using `get_error(code)`
2. If `troubleshoot` mode is enabled, pauses for user input
3. Calls `sys.exit(error)` with the appropriate code

**Sources:** [Noriben.py:304-318]()

## Logging and Debugging

The engine implements a two-phase logging system through the `log_debug()` function:

**Phase 1: Pre-initialization**
- Debug messages append to `debug_messages[]` list
- File path not yet determined

**Phase 2: Post-initialization**
- `debug_file` path is set (e.g., `Noriben_<timestamp>.log`)
- Buffer is flushed to file using `logging.basicConfig()`
- Subsequent messages write directly to log file

**Sources:** [Noriben.py:321-353]()

When `debug` mode is enabled, the engine logs:
- Configuration values loaded
- Each Procmon command line executed
- Each event type encountered during parsing
- YARA and VirusTotal query details
- Full VirusTotal JSON responses (saved as `.vt.json` file)

## Output Generation

The engine produces three primary output formats:

```mermaid
flowchart TD
    ParseComplete["parse_csv() complete"] --> BuildReport["Build report[] list"]
    BuildReport --> Sections["Add sections:<br/>Header w/ timing<br/>Processes Created<br/>File Activity<br/>Registry Activity<br/>Network Traffic<br/>Unique Hosts<br/>Errors (if any)"]
    
    Sections --> WriteTXT["Write TXT file:<br/>codecs.open().write()<br/>Join with \\r\\n"]
    Sections --> WriteTimeline["Write Timeline CSV:<br/>csv.writer()<br/>Chronological events"]
    Sections --> WriteVT["Write VT JSON:<br/>json.dump()<br/>(if debug enabled)"]
    
    WriteTXT --> Files["Noriben_<timestamp>.txt<br/>Noriben_<timestamp>.csv<br/>Noriben_<timestamp>_timeline.csv<br/>Noriben_<timestamp>.log"]
    WriteTimeline --> Files
    WriteVT --> Files
    
    Files --> Open{headless<br/>mode?}
    Open -->|No| Launch["open_file_with_assoc()<br/>Open TXT in default app"]
    Open -->|Yes| Skip["Skip opening"]
    
    Launch --> Done
    Skip --> Done["terminate_self(0)"]
```

**Sources:** [Noriben.py:1083-1150](), [Noriben.py:1448-1455]()

**Text Report Structure:**
```
-=] Sandbox Analysis Report generated by Noriben v2.0.1
-=] https://github.com/Rurik/Noriben

-=] Analysis of command line: <cmd>
-=] Execution time: X.XX seconds
-=] Processing time: X.XX seconds
-=] Analysis time: X.XX seconds

Processes Created:
==================
[CreateProcess] process.exe:1234 > "C:\path\to\child.exe --arg"  [Child PID: 5678]

File Activity:
==================
[CreateFile] process.exe:1234 > C:\path\to\file.dat  [SHA256: abc...] [YARA: rule] [VT: 5/70]
[DeleteFile] process.exe:1234 > C:\temp\victim.txt
[RenameFile] process.exe:1234 > C:\old.dat => C:\new.dat

Registry Activity:
==================
[RegCreateKey] process.exe:1234 > HKLM\Software\Malware\Key
[RegSetValue] process.exe:1234 > HKCU\...\Value  =  Data

Network Traffic:
==================
[TCP] process.exe:1234 > 192.168.1.1:443
[UDP] process.exe:1234 > 8.8.8.8:53

Unique Hosts:
==================
192.168.1.1
8.8.8.8
malicious-domain.com
```

**Timeline CSV Format:**
```
Timestamp,Category,Operation,Process,PID,Details,...
13:45:22.123,Process,CreateProcess,malware.exe,1234,"cmd.exe",5678
13:45:23.456,File,CreateFile,malware.exe,1234,C:\temp\payload.dll,SHA256,abc123...
13:45:24.789,Registry,RegSetValue,malware.exe,1234,HKCU\Run\Startup,=,payload.dll
13:45:25.012,Network,TCP Send,malware.exe,1234,192.168.1.1:443
```

**Sources:** [Noriben.py:1083-1150]()

## Session Management

The engine uses timestamp-based session identifiers generated by `get_session_name()`:

```python
datetime.datetime.now().strftime('%d_%b_%y__%H_%M_%f')
# Example: 15_Nov_23__14_23_456789
```

This identifier prefixes all output files for a given execution, enabling correlation of TXT, CSV, PML, and log files from the same analysis session.

**Sources:** [Noriben.py:723-730](), [Noriben.py:1367-1373]()

---


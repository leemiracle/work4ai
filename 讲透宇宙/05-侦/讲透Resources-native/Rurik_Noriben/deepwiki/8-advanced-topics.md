<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



This section covers advanced usage patterns, optimization techniques, and power-user features that extend beyond basic malware analysis workflows. These capabilities enable analysts to process samples at scale, customize analysis behavior, reduce false positives through refined filtering, and efficiently re-analyze previously captured data.

For basic usage patterns, see [Quick Start - Manual Analysis](#2.2) and [Quick Start - Automated Sandbox](#2.3). For detailed configuration reference, see [Configuration System](#4).

---

## Overview of Advanced Capabilities

Noriben provides several advanced features for analysts who need more control over the analysis process or need to handle large-scale malware processing:

| Feature | Primary Use Case | Key Files |
|---------|-----------------|-----------|
| **Batch Processing** | Analyzing multiple samples automatically with minimal intervention | [NoribenSandbox.py:611-764]() |
| **Custom Filtering** | Reducing false positives by tailoring approvelists to specific environments | [Noriben.py:225-271](), [Noriben.config]() |
| **Path Generalization** | Creating portable IOCs that work across different system configurations | [Noriben.py:356-412]() |
| **Log Re-analysis** | Re-processing existing PML/CSV files with updated filters or integrations | [Noriben.py:1298-1355]() |
| **Dynamic Script Updates** | Updating analysis scripts in the guest VM without recreating snapshots | [NoribenSandbox.py:268-333]() |
| **Post-Execution Automation** | Collecting additional artifacts or running cleanup commands | [NoribenSandbox.py:472-533]() |

---

## Batch Processing Architecture

The `NoribenSandbox.py` automation layer supports analyzing entire directories of malware samples through its `--dir` and `--recursive` options. This enables unattended processing of sample collections.

### Batch Processing Workflow

```mermaid
flowchart TD
    START[["--dir specified"]] --> GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK["os.walk() directory tree"]
    WALK --> FILTER{{"Apply --ignore filters"}}
    
    FILTER -->|"Skip ignored files"| WALK
    FILTER -->|"Accept file"| MAGIC["get_magic() analysis"]
    
    MAGIC --> CHECKTYPE{{"PE32 EXE?<br/>(not DLL)"}}
    CHECKTYPE -->|"No"| SKIP1["Skip file"]
    CHECKTYPE -->|"Yes"| CHECKSKIP{{"--skip flag set?"}}
    
    CHECKSKIP -->|"Yes"| EXISTS{{"*_NoribenReport.zip<br/>exists?"}}
    EXISTS -->|"Yes"| SKIP2["Skip already processed"]
    EXISTS -->|"No"| EXECUTE
    
    CHECKSKIP -->|"No"| EXECUTE["run_file()"]
    
    EXECUTE --> CHECKERR{{"error_count >=<br/>error_tolerance?"}}
    CHECKERR -->|"Yes"| ABORT["Exit with code 100"]
    CHECKERR -->|"No"| NEXT{{"More files?"}}
    
    NEXT -->|"Yes"| WALK
    NEXT -->|"No"| COMPLETE["Report total execution time"]
    
    SKIP1 --> NEXT
    SKIP2 --> NEXT
    
    style EXECUTE fill:#f9f9f9
    style ABORT fill:#f9f9f9
    style COMPLETE fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:713-764]()

### Key Command-Line Options for Batch Processing

The following flags control batch processing behavior:

**`--dir <directory>`** - Specifies the directory containing malware samples to process. Without `--recursive`, only processes files in the specified directory.

**`--recursive`** - When combined with `--dir`, recursively processes all subdirectories. The walk operation at [NoribenSandbox.py:723-738]() will traverse the entire directory tree unless this flag is omitted.

**`--skip`** - Checks for existing `*_NoribenReport.zip` files and skips samples that have already been processed. Implemented at [NoribenSandbox.py:746-748](). Useful for resuming interrupted batch runs.

**`--ignore <terms>`** - Comma-delimited list of terms to exclude files/folders from processing. For example, `--ignore benign,test,sample` will skip any file or folder containing these strings (case-insensitive). Logic at [NoribenSandbox.py:728-733]().

**Error Tolerance:** The `error_tolerance` configuration value in `Noriben.config` determines how many errors can occur before batch processing aborts. Checked at [NoribenSandbox.py:742-744]().

**Sources:** [NoribenSandbox.py:599-628](), [NoribenSandbox.py:742-764]()

---

## Advanced Filtering Techniques

Noriben implements a six-tier approvelist system to filter benign system activity. Understanding and customizing these filters is critical for reducing analyst workload in specific environments.

### Approvelist Architecture

```mermaid
graph TB
    subgraph "Filter Configuration"
        CONFIG["Noriben.config<br/>[Filters] section"]
        GLOBAL["global_approvelist"]
        REG["reg_approvelist"]
        FILE["file_approvelist"]
        CMD["cmd_approvelist"]
        NET["net_approvelist"]
        HASH["hash_approvelist"]
    end
    
    subgraph "Runtime Filter Application"
        PARSE["parse_csv()<br/>Main parsing loop"]
        PROC_EVENT["Process Event"]
        FILE_EVENT["File Event"]
        REG_EVENT["Registry Event"]
        NET_EVENT["Network Event"]
    end
    
    subgraph "Filtering Functions"
        APPROVE["approvelist_scan()<br/>line 750-771"]
        REGEX["re.search()<br/>Regex matching"]
    end
    
    CONFIG --> GLOBAL
    CONFIG --> REG
    CONFIG --> FILE
    CONFIG --> CMD
    CONFIG --> NET
    CONFIG --> HASH
    
    PARSE --> PROC_EVENT
    PARSE --> FILE_EVENT
    PARSE --> REG_EVENT
    PARSE --> NET_EVENT
    
    PROC_EVENT --> APPROVE
    FILE_EVENT --> APPROVE
    REG_EVENT --> APPROVE
    NET_EVENT --> APPROVE
    
    GLOBAL --> APPROVE
    REG --> APPROVE
    FILE --> APPROVE
    CMD --> APPROVE
    NET --> APPROVE
    HASH --> APPROVE
    
    APPROVE --> REGEX
    REGEX -->|"Match found"| DROP["Drop event"]
    REGEX -->|"No match"| INCLUDE["Include in report"]
    
    style APPROVE fill:#f9f9f9
    style PARSE fill:#f9f9f9
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:750-771]()

### Approvelist Types and Application

Each approvelist type applies to specific event categories during CSV parsing:

| Approvelist | Applied To | Configuration Lines | Usage Example |
|-------------|-----------|-------------------|---------------|
| `global_approvelist` | All events | [Noriben.py:253]() | System processes: `explorer.exe`, `svchost.exe` |
| `cmd_approvelist` | Process Create events | [Noriben.py:256]() | Benign command patterns: `WerFault.exe` |
| `file_approvelist` | File operations | [Noriben.py:255]() | Temporary directories: `C:\\Windows\\Temp` |
| `reg_approvelist` | Registry operations | [Noriben.py:254]() | System keys: `HKLM\\SOFTWARE\\Microsoft\\Windows NT` |
| `net_approvelist` | Network operations | [Noriben.py:257]() | Microsoft domains: `microsoft.com`, `windowsupdate.com` |
| `hash_approvelist` | File hashes | [Noriben.py:258]() | Known-good file hashes (SHA256/SHA1/MD5) |

The `approvelist_scan()` function at [Noriben.py:750-771]() performs regex matching against event data. Each entry in an approvelist is treated as a regular expression pattern, allowing for flexible matching:

```python
# Example approvelist patterns (from Noriben.config)
global_approvelist = [
    'procmon\.exe',           # Literal match
    'C:\\\\Windows\\\\System32\\\\.*',  # Wildcard match
    '.*\.mui$'                # Extension match
]
```

**Critical:** The procmon executable itself is automatically added to `global_approvelist` at [Noriben.py:261-262]() to prevent recursive logging.

**Sources:** [Noriben.py:253-262](), [Noriben.py:750-771](), [Noriben.config:Filters]()

### Strategy: Environment-Specific Filters

To create custom filters for a specific analysis environment:

1. **Baseline the environment:** Run Noriben without a malware sample (`--timeout 60` with no `--cmd`) to capture normal system activity
2. **Identify noise patterns:** Review the resulting report for repetitive, benign activity
3. **Create regex patterns:** Add patterns to the appropriate approvelist in `Noriben.config`
4. **Re-analyze:** Use `--csv` to re-process the baseline capture with new filters
5. **Iterate:** Repeat until the baseline report is minimal

This is covered in depth in [Custom Filtering Strategies](#8.2).

**Sources:** [Noriben.py:1333-1355]()

---

## Path Generalization System

The `generalize_paths` feature replaces absolute Windows paths with environment variable representations, making IOCs portable across different system configurations and languages.

### Generalization Function Flow

```mermaid
flowchart LR
    subgraph Initialization
        INIT["generalize_vars_init()<br/>line 356-394"]
        ENVLIST["envvar_list<br/>11 environment variables"]
        EXPAND["os.path.expandvars()<br/>Resolve actual paths"]
        PATHLIST["path_general_list<br/>Global mapping"]
    end
    
    subgraph "Event Processing"
        FIELD["CSV field value"]
        GENERAL["generalize_var()<br/>line 397-412"]
        REGEX["re.sub() replacement"]
        OUTPUT["Generalized output"]
    end
    
    INIT --> ENVLIST
    ENVLIST --> EXPAND
    EXPAND --> PATHLIST
    
    FIELD --> GENERAL
    PATHLIST --> GENERAL
    GENERAL --> REGEX
    REGEX --> OUTPUT
    
    style GENERAL fill:#f9f9f9
    style INIT fill:#f9f9f9
```

**Sources:** [Noriben.py:356-412]()

### Environment Variable Mapping

The system resolves and maps the following Windows environment variables:

| Environment Variable | Typical Resolution | Usage |
|---------------------|-------------------|-------|
| `%UserProfile%` | `C:\Users\analyst` | User home directory |
| `%AppData%` | `C:\Users\analyst\AppData\Roaming` | Application data |
| `%LocalAppData%` | `C:\Users\analyst\AppData\Local` | Local application data |
| `%Temp%` | `C:\Users\analyst\AppData\Local\Temp` | Temporary files |
| `%ProgramFiles%` | `C:\Program Files` | 64-bit programs |
| `%ProgramFiles(x86)%` | `C:\Program Files (x86)` | 32-bit programs on 64-bit Windows |
| `%WinDir%` | `C:\Windows` | Windows directory |
| `%ProgramData%` | `C:\ProgramData` | Shared application data |
| `%Public%` | `C:\Users\Public` | Public user directory |
| `%CommonProgramFiles%` | `C:\Program Files\Common Files` | Common program files |
| `%AllUsersProfile%` | `C:\ProgramData` | All users profile |

**Special Case:** On 64-bit systems, `%ProgramFiles%` is resolved from `%ProgramW6432%` at [Noriben.py:385-386]() to ensure correct path mapping regardless of process bitness.

### Example Transformation

Without generalization:
```
[CreateFile] malware.exe:1234 > C:\Users\analyst\AppData\Local\Temp\evil.dll
```

With generalization enabled (`generalize_paths = True`):
```
[CreateFile] malware.exe:1234 > %LocalAppData%\Temp\evil.dll
```

This transformation occurs during CSV parsing at multiple points:
- Process command lines: [Noriben.py:890-891]()
- File paths: [Noriben.py:907-908, 925-926, 937-938, 950-951, 963-964]()

**Configuration:** Set `generalize_paths = True` in the `[Noriben]` section of `Noriben.config` to enable this feature globally. The initialization occurs at [Noriben.py:1218-1219]() when this option is set.

**Sources:** [Noriben.py:356-412](), [Noriben.py:1218-1219](), [Noriben.config:generalize_paths]()

---

## Re-analyzing Previously Captured Data

Noriben supports re-processing existing log files without re-executing malware. This is valuable when filters need refinement, new YARA rules become available, or VirusTotal integration is added post-capture.

### Re-analysis Architecture

```mermaid
flowchart TD
    subgraph "Input Options"
        PML_FLAG["--pml <file.pml>"]
        CSV_FLAG["--csv <file.csv>"]
    end
    
    subgraph "PML Re-analysis Path"
        PML_CHECK{"file_exists()"}
        CONVERT["process_pml_to_csv()<br/>line 774-803"]
        CSV_CREATE["Generate new CSV"]
    end
    
    subgraph "CSV Processing Path"
        CSV_CHECK{"file_exists()"}
        PARSE["parse_csv()<br/>line 850-1153"]
        APPLY["Apply current filters"]
        ENRICH["Apply YARA/VT if configured"]
    end
    
    subgraph "Output Generation"
        REPORT["Generate TXT report"]
        TIMELINE["Generate timeline CSV"]
        OPEN["open_file_with_assoc()"]
    end
    
    PML_FLAG --> PML_CHECK
    PML_CHECK -->|"Exists"| CONVERT
    PML_CHECK -->|"Missing"| ERROR1["Exit code 1"]
    CONVERT --> CSV_CREATE
    CSV_CREATE --> PARSE
    
    CSV_FLAG --> CSV_CHECK
    CSV_CHECK -->|"Exists"| PARSE
    CSV_CHECK -->|"Missing"| ERROR2["Exit code 10"]
    
    PARSE --> APPLY
    APPLY --> ENRICH
    ENRICH --> REPORT
    REPORT --> TIMELINE
    TIMELINE --> OPEN
    
    style PARSE fill:#f9f9f9
    style CONVERT fill:#f9f9f9
```

**Sources:** [Noriben.py:1298-1355]()

### PML Re-analysis

Process Monitor's native PML (Process Monitor Log) format is binary and must be converted to CSV before analysis. The `--pml` flag triggers this workflow:

```bash
python Noriben.py --pml "C:\logs\Noriben_01_Jan_24__10_30_000000.pml"
```

**Workflow:**
1. Validate PML file exists at [Noriben.py:1299]()
2. Determine output directory from PML location at [Noriben.py:1302]() (or use `--output` override)
3. Construct output filenames from PML basename at [Noriben.py:1303-1307]()
4. Convert PML to CSV using `process_pml_to_csv()` at [Noriben.py:1309]()
5. Parse CSV with current configuration at [Noriben.py:1314]()
6. Generate reports and timeline at [Noriben.py:1316-1323]()

**Conversion Details:** The PML-to-CSV conversion at [Noriben.py:774-803]() invokes Procmon's command-line interface:
```
procmon.exe /OpenLog "file.pml" /SaveApplyFilter /saveas "file.csv" [/LoadConfig "filter.pmc"]
```

The PMC filter file is applied during conversion if `use_pmc` is enabled and the filter file exists.

**Sources:** [Noriben.py:1298-1330](), [Noriben.py:774-803]()

### CSV Re-analysis

Re-analyzing CSV files is faster than PML re-analysis because conversion is skipped. This is ideal for iterating on filter configurations:

```bash
python Noriben.py --csv "C:\logs\Noriben_01_Jan_24__10_30_000000.csv"
```

**Workflow:**
1. Validate CSV file exists at [Noriben.py:1334]()
2. Determine output directory from CSV location at [Noriben.py:1337]()
3. Construct output filenames from CSV basename at [Noriben.py:1338-1341]()
4. Parse CSV with current configuration at [Noriben.py:1343]()
5. Generate reports and timeline at [Noriben.py:1345-1349]()

**Use Cases for Re-analysis:**
- **Filter refinement:** Add new patterns to approvelists in `Noriben.config`, then re-run to see impact
- **YARA rule updates:** Add `--yara <folder>` to scan files against new rules without re-executing malware
- **VirusTotal integration:** Enable VT API key in config to query hashes from existing logs
- **Hash whitelisting:** Add known-good hashes with `--hash <file>` to filter false positives
- **Output format changes:** Modify report structure by changing `generalize_paths` or `hash_type` settings

**Performance Note:** CSV re-analysis at [Noriben.py:1343]() processes the entire CSV line-by-line using `csv.DictReader` at [Noriben.py:874-875](). Large CSV files (>100MB) may take several minutes to process, especially with VirusTotal integration enabled due to API rate limiting.

**Sources:** [Noriben.py:1333-1355](), [Noriben.py:850-1153]()

---

## Dynamic Script Updates

The `--update` flag in `NoribenSandbox.py` automatically copies the latest version of `Noriben.py`, `Noriben.config`, and `virustotal.api` from the host to the guest VM before analysis. This eliminates the need to recreate VM snapshots when scripts are updated.

### Update Mechanism

```mermaid
flowchart TD
    UPDATE_FLAG["--update flag specified"]
    
    subgraph "Host Path Resolution"
        HOST_CONFIG{"config['host_noriben_path']<br/>specified?"}
        USE_CONFIG["Use configured path"]
        USE_SCRIPT["Use sys.argv[0] directory"]
        HOST_DIR["Resolve absolute path"]
    end
    
    subgraph "File Transfer Operations"
        SCRIPT_CHECK{"Noriben.py<br/>exists?"}
        CONFIG_CHECK{"Noriben.config<br/>exists?"}
        VT_CHECK{"virustotal.api<br/>exists?"}
        
        COPY_SCRIPT["copyFileFromHostToGuest<br/>Noriben.py"]
        COPY_CONFIG["copyFileFromHostToGuest<br/>Noriben.config"]
        COPY_VT["copyFileFromHostToGuest<br/>virustotal.api"]
    end
    
    UPDATE_FLAG --> HOST_CONFIG
    HOST_CONFIG -->|"Yes"| USE_CONFIG
    HOST_CONFIG -->|"No"| USE_SCRIPT
    USE_CONFIG --> HOST_DIR
    USE_SCRIPT --> HOST_DIR
    
    HOST_DIR --> SCRIPT_CHECK
    SCRIPT_CHECK -->|"Yes"| COPY_SCRIPT
    SCRIPT_CHECK -->|"No"| ERROR["Error and continue"]
    
    COPY_SCRIPT --> CONFIG_CHECK
    CONFIG_CHECK -->|"Yes"| COPY_CONFIG
    CONFIG_CHECK -->|"No"| WARN1["Warn and continue"]
    
    COPY_CONFIG --> VT_CHECK
    COPY_VT --> CONTINUE["Continue analysis"]
    VT_CHECK -->|"Yes"| COPY_VT
    VT_CHECK -->|"No"| CONTINUE
    WARN1 --> VT_CHECK
    
    style COPY_SCRIPT fill:#f9f9f9
    style COPY_CONFIG fill:#f9f9f9
    style COPY_VT fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:268-333]()

### Implementation Details

**Host Path Determination:** At [NoribenSandbox.py:269-273](), the script determines the source directory:
- If `host_noriben_path` is configured in `Noriben.config`, use that path
- Otherwise, use the directory containing `NoribenSandbox.py` itself

**File Transfer Commands:**

For **VMware** hypervisor (lines [NoribenSandbox.py:280-283](), [300-303](), [318-321]()):
```bash
vmrun -gu <user> -gp <pass> copyFileFromHostToGuest <vmx> "host_file" "guest_file"
```

For **VirtualBox** hypervisor (lines [NoribenSandbox.py:284-288](), [304-308](), [322-326]()):
```bash
VBoxManage guestcontrol <uuid> copyto --username <user> --password <pass> "host_file" "guest_file"
```

**Error Handling:**
- Missing `Noriben.py`: Error printed at [NoribenSandbox.py:294-296](), execution continues (may fail later)
- Missing `Noriben.config`: Warning printed at [NoribenSandbox.py:314](), not critical
- Missing `virustotal.api`: Silently skipped at [NoribenSandbox.py:331-333](), expected in most cases

**Guest Paths:** Constructed using the `guest_noriben_path` configuration value, formatted with `vm_user`:
- `guest_noriben_path_script`: `{guest_noriben_path}\Noriben.py` (line [NoribenSandbox.py:196]())
- `guest_noriben_path_config`: `{guest_noriben_path}\Noriben.config` (line [NoribenSandbox.py:197]())
- `guest_noriben_path_vt`: `{guest_noriben_path}\virustotal.api` (line [NoribenSandbox.py:198]())

**Typical Usage:**
```bash
python NoribenSandbox.py --update -f malware.exe
```

This ensures the guest VM has the latest analysis logic before detonation, without requiring snapshot maintenance.

**Sources:** [NoribenSandbox.py:268-333](), [NoribenSandbox.py:196-198]()

---

## Post-Execution Scripting

The `--post` flag allows execution of a custom script after malware analysis completes but before the VM is reverted. This enables collection of additional artifacts, execution of cleanup commands, or custom data processing.

### Post-Execution Script Format

Post-execution scripts are text files with one command per line. Four command types are supported:

| Command | Syntax | Purpose | Implementation |
|---------|--------|---------|---------------|
| `collect` | `collect <guest_path>` | Copy file to report archive | [NoribenSandbox.py:495-500]() |
| `exec` | `exec "<path>" "<args>"` | Execute command without waiting | [NoribenSandbox.py:511-530]() |
| `execwait` | `execwait "<path>" "<args>"` | Execute command and wait for completion | [NoribenSandbox.py:511-530]() |
| `sleep` | `sleep <seconds>` | Pause execution | [NoribenSandbox.py:502-509]() |

Lines starting with `#` are treated as comments and ignored (line [NoribenSandbox.py:492-493]()).

### Script Processing Flow

```mermaid
flowchart TD
    START["--post <script> specified"] --> OPEN["io.open() with UTF-8"]
    OPEN --> READLINE["Read line"]
    
    READLINE --> CHECKEMPTY{{"len(line) <= 1?"}}
    CHECKEMPTY -->|"Yes"| READLINE
    CHECKEMPTY -->|"No"| CHECKCOMMENT{{"Starts with #?"}}
    
    CHECKCOMMENT -->|"Yes"| READLINE
    CHECKCOMMENT -->|"No"| PARSECMD{{"Parse command type"}}
    
    PARSECMD -->|"collect"| COLLECT["copy_file_to_zip()"]
    PARSECMD -->|"sleep"| SLEEP["time.sleep()"]
    PARSECMD -->|"exec"| EXEC["execute() with -noWait"]
    PARSECMD -->|"execwait"| EXECWAIT["execute() blocking"]
    
    COLLECT --> MORE{{"More lines?"}}
    SLEEP --> MORE
    EXEC --> MORE
    EXECWAIT --> MORE
    
    MORE -->|"Yes"| READLINE
    MORE -->|"No"| COMPLETE["Continue to ZIP creation"]
    
    style COLLECT fill:#f9f9f9
    style EXEC fill:#f9f9f9
    style EXECWAIT fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:472-533]()

### Collect Command Implementation

The `collect` command copies a file from the guest VM's filesystem to the analysis report archive. Implementation at [NoribenSandbox.py:534-573]():

1. **Verify file exists** in guest using `fileExistsInGuest` (lines [549-556]())
2. **Copy to log folder** using `xcopy.exe` (lines [557-563]()) - required because some system files cannot be directly zipped
3. **Add to ZIP** using `guest_zip_path` (lines [565-572]())

**Example:**
```
collect C:\Windows\System32\drivers\etc\hosts
collect C:\Users\analyst\AppData\Roaming\malware_config.dat
```

### Exec Command Implementation

The `exec` and `execwait` commands execute arbitrary programs in the guest VM. The distinction is whether the script waits for completion:

**Command Parsing:** Uses `shlex.split()` at [NoribenSandbox.py:513]() to properly handle quoted arguments:
```
execwait "C:\Program Files\Tool\scanner.exe" "--scan C:\Users --output C:\scan.txt"
```

This parses to:
- `cmd_type`: "execwait"
- `cmd_path`: "C:\Program Files\Tool\scanner.exe"  
- `cmd_args`: "--scan C:\Users --output C:\scan.txt"

**VMware Execution:** Constructed at [NoribenSandbox.py:526]():
```bash
vmrun -gu <user> -gp <pass> runProgramInGuest <vmx> [-noWait] "<cmd_path>" "<cmd_args>"
```

The `-noWait` flag is added for `exec` commands but omitted for `execwait`.

**Example Script:**
```bash
# Post-execution script example
sleep 5
execwait "C:\Windows\System32\reg.exe" "export HKCU\Software\malware C:\logs\registry.reg"
collect C:\logs\registry.reg
exec "C:\Windows\System32\shutdown.exe" "/r /t 0"
```

**Sources:** [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573]()

---

## Advanced Configuration Options

Several configuration values in `Noriben.config` enable advanced behaviors:

### Host-Level Configuration

| Parameter | Section | Purpose | Default |
|-----------|---------|---------|---------|
| `error_tolerance` | `[Noriben_host]` | Maximum errors before batch abort | 5 |
| `debug` | `[Noriben_host]` | Enable verbose logging | False |
| `host_noriben_path` | `[Noriben_host]` | Override default script location for `--update` | (empty) |
| `report_path_structure` | `[Noriben_host]` | Format string for report paths | `{0}\\{1}_NoribenReport.zip` |

### Guest-Level Configuration

| Parameter | Section | Purpose | Default |
|-----------|---------|---------|---------|
| `timeout_seconds` | `[Noriben]` | Default analysis duration | 300 |
| `generalize_paths` | `[Noriben]` | Enable environment variable substitution | True |
| `hash_type` | `[Noriben]` | Hash algorithm (MD5/SHA1/SHA256) | SHA256 |
| `debug` | `[Noriben]` | Enable guest debugging | False |
| `headless` | `[Noriben]` | Suppress GUI output | False |
| `output_folder` | `[Noriben]` | Default output directory | `C:\Noriben_Logs` |

### Integration Configuration

| Parameter | Section | Purpose | Usage |
|-----------|---------|---------|-------|
| `yara_folder` | `[Noriben]` | Path to YARA rules | Scan created files against signatures |
| `virustotal_api_key` | `[Noriben]` | VT API key | Query hash reputation |
| `virustotal_upload` | `[Noriben]` | Upload unknown files | Submit new samples to VT |

**Sources:** [Noriben.config](), [Noriben.py:225-271](), [NoribenSandbox.py:127-158]()

---

## Integration with External Tools

### YARA Signature Scanning

When `yara_folder` is configured, Noriben scans each created file against loaded YARA rules. Implementation spans [Noriben.py:560-640]():

**Rule Loading:** The `yara_import_rules()` function at [Noriben.py:580-612]() loads all `.yar` files from the specified folder, validates syntax with `yara_rule_check()` at [Noriben.py:560-577](), and compiles them into a `yara.Rules` object.

**File Scanning:** During CSV parsing, each `CreateFile` event triggers `yara_filescan()` at [Noriben.py:615-640]() if the file still exists on disk. Matches are appended to the file output line at [Noriben.py:905]().

**Output Format:**
```
[CreateFile] malware.exe:1234 > %Temp%\dropper.dll  [SHA256: abc123...]  [YARA: Win32.Trojan.Generic, Persistence.AutoRun]
```

### VirusTotal Integration

When `virustotal_api_key` is configured and `has_internet` is True, Noriben queries VirusTotal for file reputation. Implementation at [Noriben.py:434-557]():

**Hash Querying:** The `virustotal_query_hash()` function at [Noriben.py:460-557]() submits SHA256 hashes to VT's `/file/report` endpoint. 

**Rate Limiting:** HTTP 204 responses trigger 60-second sleeps at [Noriben.py:514-517]() to respect API limits.

**Automatic Upload:** If a hash is not found (response code 0), and `virustotal_upload` is enabled, `virustotal_upload_file()` at [Noriben.py:434-457]() submits the file to VT.

**Output Format:**
```
[CreateFile] malware.exe:1234 > %Temp%\payload.exe  [SHA256: def456...]  [VT: 45/68]
```

The `[VT: 45/68]` indicates 45 out of 68 AV engines flagged the file as malicious.

**Sources:** [Noriben.py:560-640](), [Noriben.py:434-557]()

---

## Staging and Non-Execution Modes

Two flags allow analysts to prepare the VM environment without executing malware:

**`--dontrun` (NoribenSandbox.py):** Executes Noriben in the guest, but does not execute the malware sample. The `--cmd` argument is omitted from the Noriben invocation at [NoribenSandbox.py:377-378](). Useful for:
- Testing Noriben configuration changes
- Collecting baseline system activity
- Verifying VM connectivity and file transfer

**`--dontrunanything` (NoribenSandbox.py):** Copies files to the guest VM and exits at [NoribenSandbox.py:337-339]() without running Noriben or malware. Useful for:
- Manual analysis preparation
- Troubleshooting VM configuration
- Setting up custom analysis environments

**Sources:** [NoribenSandbox.py:183-185](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:377-378]()

---

## Summary

This section introduced the advanced capabilities of Noriben that extend beyond basic single-sample analysis:

- **Batch Processing** enables unattended processing of malware collections with error tolerance and resume capability
- **Advanced Filtering** reduces false positives through six-tier approvelist customization with regex patterns  
- **Path Generalization** creates portable IOCs by substituting environment variables for absolute paths
- **Log Re-analysis** allows iterative refinement of filters and integration of new intelligence sources
- **Dynamic Updates** eliminate snapshot recreation by copying latest scripts before each run
- **Post-Execution Scripts** collect additional artifacts and perform cleanup operations

For detailed implementation guidance on each topic, see the subsections:
- [Batch Processing](#8.1)
- [Custom Filtering Strategies](#8.2)
- [Path Generalization](#8.3)
- [Re-analyzing Existing Logs](#8.4)

---


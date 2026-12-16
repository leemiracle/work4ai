<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 5 Automated Sandbox System · fetched 2026-11-16 -->

# Automated Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

The Automated Sandbox System is Noriben's orchestration layer that manages virtual machine lifecycles and automates malware analysis workflows. This system enables hands-free processing of malware samples by controlling hypervisors, managing snapshots, transferring files between host and guest, executing analysis tasks, and retrieving results.

For information about the core analysis engine that runs within the guest VM, see [Core Analysis Engine](#3). For details about specific automation scripts, see [NoribenSandbox.py](#5.1), [VM Lifecycle Management](#5.2), [Hypervisor Support](#5.3), and [Platform-Specific Scripts](#5.4).

---

## Architecture Overview

The automation layer sits between the host operating system and the guest VM, providing an abstraction layer over hypervisor-specific commands. The primary automation script is `NoribenSandbox.py`, which supports both VMware and VirtualBox across multiple host platforms.

```mermaid
graph TB
    subgraph "Host System"
        CLI["Command Line Interface<br/>argparse arguments"]
        CONFIG["Configuration<br/>read_config()"]
        MAIN["main()<br/>Entry Point"]
        RUN_FILE["run_file()<br/>Core Execution Logic"]
        EXECUTE["execute()<br/>Command Wrapper"]
        POSTEXEC["run_postexec_script()<br/>Post-Processing"]
        MAGIC["get_magic()<br/>File Type Detection"]
    end
    
    subgraph "Hypervisor Layer"
        VMRUN["vmrun CLI<br/>VMware Interface"]
        VBOX["VBoxManage CLI<br/>VirtualBox Interface"]
    end
    
    subgraph "Guest VM"
        NORIBEN["Noriben.py<br/>Analysis Engine"]
        PROCMON["Procmon.exe<br/>System Monitor"]
        MALWARE["Malware Sample<br/>Target Executable"]
        ZIP["7za.exe<br/>Report Archiver"]
    end
    
    CLI --> MAIN
    CONFIG --> MAIN
    MAIN --> RUN_FILE
    RUN_FILE --> MAGIC
    RUN_FILE --> EXECUTE
    EXECUTE --> VMRUN
    EXECUTE --> VBOX
    VMRUN --> NORIBEN
    VBOX --> NORIBEN
    RUN_FILE --> POSTEXEC
    POSTEXEC --> EXECUTE
    NORIBEN --> PROCMON
    NORIBEN --> MALWARE
    NORIBEN --> ZIP
```

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:110-124]()

---

## Core Components and Data Flow

The automation system consists of several key components that work together to orchestrate the analysis workflow:

| Component | File/Function | Purpose |
|-----------|---------------|---------|
| Entry Point | `main()` | Parses arguments, loads configuration, initiates execution |
| Configuration Parser | `read_config()` | Loads settings from `Noriben.config` |
| File Type Detector | `get_magic()` | Identifies file type using python-magic library |
| Execution Engine | `run_file()` | Orchestrates VM operations and analysis |
| Command Executor | `execute()` | Wraps subprocess calls with debugging and error handling |
| Post-Execution Handler | `run_postexec_script()` | Processes post-analysis automation scripts |
| File Collector | `copy_file_to_zip()` | Adds files from guest to result archive |
| Error Mapper | `get_error()` | Translates error codes to descriptions |

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:127-158](), [NoribenSandbox.py:446-469](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:110-124](), [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573](), [NoribenSandbox.py:72-83]()

---

## Execution Workflow

The automation system follows a deterministic workflow for each malware sample. This sequence ensures consistent, reproducible analysis results:

```mermaid
sequenceDiagram
    participant User as User/Host Script
    participant Main as main()
    participant Config as read_config()
    participant Magic as get_magic()
    participant RunFile as run_file()
    participant Execute as execute()
    participant Hypervisor as vmrun/VBoxManage
    participant Guest as Guest VM
    participant PostExec as run_postexec_script()
    
    User->>Main: Launch with arguments
    Main->>Config: Load Noriben.config
    Config-->>Main: Configuration dict
    
    alt Single File Mode
        Main->>Magic: Determine file type
        Magic-->>Main: Magic signature
        Main->>RunFile: Process sample
    else Directory Mode
        loop For each file in directory
            Main->>Magic: Determine file type
            Magic-->>Main: Magic signature
            Main->>RunFile: Process sample
        end
    end
    
    activate RunFile
    
    alt --norevert not specified
        RunFile->>Execute: revertToSnapshot command
        Execute->>Hypervisor: Revert VM
        Hypervisor->>Guest: Restore snapshot
    end
    
    RunFile->>Execute: start VM command
    Execute->>Hypervisor: Power on VM
    Hypervisor->>Guest: Boot guest OS
    
    RunFile->>Execute: copyFileFromHostToGuest
    Execute->>Hypervisor: Transfer malware
    Hypervisor->>Guest: Write to guest_malware_path
    
    opt --update flag
        RunFile->>Execute: Copy Noriben.py
        Execute->>Hypervisor: Transfer script
        Hypervisor->>Guest: Update analysis files
    end
    
    opt --raw flag
        RunFile->>Execute: Delete Procmon filter
        Execute->>Hypervisor: Remove PMC file
    end
    
    RunFile->>Execute: runProgramInGuest Noriben.py
    Execute->>Hypervisor: Execute in guest
    Hypervisor->>Guest: Run Noriben + malware
    Note over Guest: Analysis runs for<br/>timeout_seconds
    Guest-->>Hypervisor: Analysis complete
    
    opt --post script
        RunFile->>PostExec: Execute postexec.txt
        loop For each script command
            PostExec->>Execute: exec/collect/sleep
            Execute->>Hypervisor: Run command
        end
    end
    
    RunFile->>Execute: Create ZIP archive
    Execute->>Hypervisor: Package results
    Guest-->>Hypervisor: _NoribenReport.zip
    
    RunFile->>Execute: copyFileFromGuestToHost
    Execute->>Hypervisor: Transfer ZIP
    Hypervisor-->>RunFile: ZIP on host
    
    opt --screenshot
        RunFile->>Execute: captureScreen
        Execute->>Hypervisor: Screenshot VM
        Hypervisor-->>RunFile: PNG file
    end
    
    opt --shutdown or --suspend
        RunFile->>Execute: stop/suspend VM
        Execute->>Hypervisor: Power off/suspend
    end
    
    deactivate RunFile
    
    RunFile-->>Main: Return code
    Main-->>User: Execution complete
```

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:472-533]()

---

## Configuration System

The automation system uses a dual-source configuration approach: default values from `Noriben.config` combined with command-line overrides. Configuration parsing occurs in `read_config()`:

### Configuration Loading Process

```mermaid
flowchart TD
    START["Script Launch"] --> ARGS["Parse Command Line<br/>argparse.parse_args()"]
    ARGS --> CHECK_CONFIG{"--config<br/>specified?"}
    
    CHECK_CONFIG -->|Yes| CHECK_ARG_PATH{"File exists at<br/>args.config?"}
    CHECK_CONFIG -->|No| CHECK_DEFAULT{"Noriben.config<br/>in script_cwd?"}
    
    CHECK_ARG_PATH -->|Yes| READ_ARG["read_config(args.config)"]
    CHECK_ARG_PATH -->|No| CHECK_DEFAULT
    
    CHECK_DEFAULT -->|Yes| READ_DEFAULT["read_config('Noriben.config')"]
    CHECK_DEFAULT -->|No| ERROR["Exit with error 14"]
    
    READ_ARG --> PARSE["ConfigParser.read_file()"]
    READ_DEFAULT --> PARSE
    
    PARSE --> ITERATE["Iterate options in<br/>[Noriben_host] section"]
    ITERATE --> CONVERT{"Value type?"}
    
    CONVERT -->|"'true'/'false'"| BOOL["config[option] = getboolean()"]
    CONVERT -->|Other| STRING["config[option] = get()"]
    
    BOOL --> STORE["Store in global config dict"]
    STRING --> STORE
    
    STORE --> OVERRIDE{"Command line<br/>overrides?"}
    OVERRIDE -->|--timeout| SET_TIMEOUT["config['timeout_seconds'] = args.timeout"]
    OVERRIDE -->|--vmx| SET_VMX["config['vmx'] = args.vmx"]
    OVERRIDE -->|--snapshot| SET_SNAP["config['vm_snapshot'] = args.snapshot"]
    OVERRIDE -->|None| VALIDATE
    
    SET_TIMEOUT --> VALIDATE["Validation Checks"]
    SET_VMX --> VALIDATE
    SET_SNAP --> VALIDATE
    
    VALIDATE --> READY["Configuration Ready"]
```

### Key Configuration Parameters

| Parameter | Type | Purpose | Override |
|-----------|------|---------|----------|
| `vmrun` | Path | VMware vmrun executable location | N/A |
| `vboxmanage` | Path | VirtualBox VBoxManage executable | N/A |
| `vmx` | Path | VMware .vmx file location | `--vmx` |
| `vbox_uuid` | String | VirtualBox VM UUID | N/A |
| `vm_snapshot` | String | Snapshot name to revert to | `--snapshot` |
| `vm_user` | String | Guest OS username | N/A |
| `vm_pass` | String | Guest OS password (required) | N/A |
| `timeout_seconds` | Integer | Analysis duration | `--timeout` |
| `guest_noriben_path` | Path | Noriben.py location in guest | N/A |
| `guest_malware_path` | Path | Malware staging directory | N/A |
| `guest_log_path` | Path | Output directory in guest | N/A |
| `guest_temp_zip` | Path | ZIP archive path in guest | N/A |
| `guest_python_path` | Path | Python interpreter in guest | N/A |
| `guest_zip_path` | Path | 7za.exe location in guest | N/A |
| `report_path_structure` | String | Host output path template | N/A |
| `debug` | Boolean | Enable verbose output | `--debug` |
| `error_tolerance` | Integer | Max errors before abort | N/A |

**Sources:** [NoribenSandbox.py:127-158](), [NoribenSandbox.py:632-695]()

---

## Hypervisor Integration

The automation system abstracts hypervisor-specific commands through conditional logic based on the `vm_hypervisor` global variable. This variable is set to either `'vmw'` (VMware) or `'vbox'` (VirtualBox).

### Hypervisor Command Mapping

```mermaid
graph LR
    subgraph "High-Level Operations"
        REVERT["Revert to Snapshot"]
        START["Start VM"]
        STOP["Stop VM"]
        SUSPEND["Suspend VM"]
        COPY_TO["Copy to Guest"]
        COPY_FROM["Copy from Guest"]
        EXEC["Execute in Guest"]
        CAPTURE["Capture Screen"]
    end
    
    subgraph "VMware Commands"
        VMW_REVERT["vmrun revertToSnapshot"]
        VMW_START["vmrun start"]
        VMW_STOP["vmrun stop"]
        VMW_SUSPEND["vmrun suspend"]
        VMW_COPY_TO["vmrun copyFileFromHostToGuest"]
        VMW_COPY_FROM["vmrun copyFileFromGuestToHost"]
        VMW_EXEC["vmrun runProgramInGuest"]
        VMW_CAPTURE["vmrun captureScreen"]
    end
    
    subgraph "VirtualBox Commands"
        VBOX_REVERT["VBoxManage snapshot restore"]
        VBOX_POWEROFF["VBoxManage controlvm poweroff"]
        VBOX_START["VBoxManage startvm"]
        VBOX_COPY_TO["VBoxManage guestcontrol copyto"]
        VBOX_COPY_FROM["VBoxManage guestcontrol copyfrom"]
        VBOX_EXEC["VBoxManage guestcontrol start"]
    end
    
    REVERT -.->|vm_hypervisor='vmw'| VMW_REVERT
    REVERT -.->|vm_hypervisor='vbox'| VBOX_POWEROFF
    REVERT -.->|vm_hypervisor='vbox'| VBOX_REVERT
    
    START -.->|vm_hypervisor='vmw'| VMW_START
    START -.->|vm_hypervisor='vbox'| VBOX_START
    
    STOP -.->|vm_hypervisor='vmw'| VMW_STOP
    
    SUSPEND -.->|vm_hypervisor='vmw'| VMW_SUSPEND
    
    COPY_TO -.->|vm_hypervisor='vmw'| VMW_COPY_TO
    COPY_TO -.->|vm_hypervisor='vbox'| VBOX_COPY_TO
    
    COPY_FROM -.->|vm_hypervisor='vmw'| VMW_COPY_FROM
    COPY_FROM -.->|vm_hypervisor='vbox'| VBOX_COPY_FROM
    
    EXEC -.->|vm_hypervisor='vmw'| VMW_EXEC
    EXEC -.->|vm_hypervisor='vbox'| VBOX_EXEC
    
    CAPTURE -.->|vm_hypervisor='vmw'| VMW_CAPTURE
```

### VMware Implementation Details

VMware operations use the `vmrun` command-line utility with the `-T ws` (Workstation) product type. Guest operations require `-gu` (guest username) and `-gp` (guest password) authentication:

**Snapshot Revert:**
```
vmrun -T ws revertToSnapshot <vmx_path> <snapshot_name>
```
[NoribenSandbox.py:207-210]()

**Start VM:**
```
vmrun -T ws start <vmx_path>
```
[NoribenSandbox.py:234]()

**Copy File to Guest:**
```
vmrun -gu <user> -gp <pass> copyFileFromHostToGuest <vmx_path> <host_file> <guest_file>
```
[NoribenSandbox.py:251-253]()

**Execute Program in Guest:**
```
vmrun -T ws -gu <user> -gp <pass> runProgramInGuest <vmx_path> [-activeWindow] -interactive <program> <args>
```
[NoribenSandbox.py:365-369]()

### VirtualBox Implementation Details

VirtualBox operations use the `VBoxManage` command-line utility, addressing VMs by UUID. Guest operations use `guestcontrol` with `--username` and `--password` flags:

**Snapshot Revert (Two Steps):**
```
VBoxManage controlvm <uuid> poweroff
VBoxManage snapshot <uuid> restore <snapshot_name>
```
[NoribenSandbox.py:217-226]()

**Start VM:**
```
VBoxManage startvm <uuid>
```
[NoribenSandbox.py:236]()

**Copy File to Guest:**
```
VBoxManage guestcontrol <uuid> copyto --username <user> --password <pass> <host_file> <guest_file>
```
[NoribenSandbox.py:255-257]()

**Execute Program in Guest:**
```
VBoxManage guestcontrol <uuid> start --username <user> --password <pass> --exe <program> -- <args>
```
[NoribenSandbox.py:371-376]()

**Sources:** [NoribenSandbox.py:206-230](), [NoribenSandbox.py:233-247](), [NoribenSandbox.py:250-263](), [NoribenSandbox.py:359-389]()

---

## Batch Processing and Directory Mode

The automation system supports processing multiple malware samples through directory mode (`--dir`). This mode iterates over files in a specified directory, optionally recursing into subdirectories (`--recursive`).

### Directory Processing Flow

```mermaid
flowchart TD
    START["--dir specified"] --> EXISTS{"Directory<br/>exists?"}
    EXISTS -->|No| ERROR["Print error, exit"]
    EXISTS -->|Yes| START_TIMER["exec_time = time.time()"]
    
    START_TIMER --> BUILD_LIST["files = []"]
    BUILD_LIST --> GLOB["glob.iglob(args.dir)"]
    
    GLOB --> WALK["os.walk(result)"]
    WALK --> ITERATE["For each filename"]
    
    ITERATE --> CHECK_IGNORE{"--ignore<br/>keywords?"}
    CHECK_IGNORE -->|Yes| MATCH{"Keyword in<br/>path/name?"}
    CHECK_IGNORE -->|No| ADD_FILE
    
    MATCH -->|Yes| SKIP["Skip file"]
    MATCH -->|No| ADD_FILE["files.append(path)"]
    
    ADD_FILE --> CHECK_RECURSIVE{"--recursive<br/>flag?"}
    CHECK_RECURSIVE -->|No| BREAK["break (stop at current dir)"]
    CHECK_RECURSIVE -->|Yes| CONTINUE["Continue to subdirs"]
    
    SKIP --> CHECK_RECURSIVE
    BREAK --> PROCESS_LIST
    CONTINUE --> MORE{"More<br/>files?"}
    MORE -->|Yes| ITERATE
    MORE -->|No| PROCESS_LIST
    
    PROCESS_LIST --> LOOP["For each file in files"]
    LOOP --> CHECK_ERRORS{"error_count >=<br/>error_tolerance?"}
    CHECK_ERRORS -->|Yes| ABORT["Exit with code 100"]
    CHECK_ERRORS -->|No| CHECK_SKIP
    
    CHECK_SKIP{"--skip and<br/>report exists?"}
    CHECK_SKIP -->|Yes| SKIP_FILE["Print 'already performed'"]
    CHECK_SKIP -->|No| GET_MAGIC["get_magic(filename)"]
    
    GET_MAGIC --> CHECK_TYPE{"PE32 and<br/>not DLL?"}
    CHECK_TYPE -->|No| SKIP_TYPE["Print 'skipped as not EXE'"]
    CHECK_TYPE -->|Yes| RUN["run_file(filename)"]
    
    SKIP_FILE --> NEXT
    SKIP_TYPE --> NEXT
    RUN --> NEXT{"More files?"}
    NEXT -->|Yes| LOOP
    NEXT -->|No| CALC_TIME
    
    CALC_TIME["exec_time_diff = time.time() - exec_time"]
    CALC_TIME --> DONE["Print total execution time"]
```

### Directory Mode Options

| Flag | Purpose | Implementation |
|------|---------|----------------|
| `--dir <path>` | Specify directory to process | `args.dir` drives execution mode [NoribenSandbox.py:713-764]() |
| `--recursive` | Process subdirectories | Controls `os.walk()` break condition [NoribenSandbox.py:737-738]() |
| `--skip` | Skip files with existing reports | Checks for `*_NoribenReport.zip` [NoribenSandbox.py:746-748]() |
| `--ignore <terms>` | Exclude files/folders by keyword | Comma-delimited exclusion list [NoribenSandbox.py:727-733]() |

### File Type Filtering

Directory mode automatically filters files using the `python-magic` library. Only files matching PE32 executables (excluding DLLs) are processed by default:

```python
if magic_result and magic_result.startswith('PE32') and 'DLL' not in magic_result:
    run_file(args, magic_result, filename)
```
[NoribenSandbox.py:752-755]()

DOS batch files are also supported when explicitly specified as a single file [NoribenSandbox.py:186-189]().

**Sources:** [NoribenSandbox.py:713-764](), [NoribenSandbox.py:446-469](), [NoribenSandbox.py:751-758]()

---

## Error Handling and Tolerance

The automation system implements a comprehensive error handling mechanism with predefined error codes, soft error counting, and configurable tolerance thresholds.

### Error Code Dictionary

The `noriben_errors` dictionary maps error codes to descriptions:

```python
noriben_errors = {
    1: 'PML file was not found',
    2: 'Unable to find procmon.exe',
    3: 'Unable to create output directory',
    4: 'Windows is refusing execution based upon permissions',
    5: 'Could not create CSV',
    6: 'Could not find malware file',
    7: 'Error creating CSV',
    8: 'Error creating PML',
    9: 'Unknown error',
    10: 'Invalid arguments given',
    11: 'Missing Python module',
    12: 'Error in host module configuration',
    13: 'Required file not found',
    14: 'Configuration issue',
    50: 'General error'
}
```
[NoribenSandbox.py:46-62]()

### Error Tolerance Mechanism

The `error_count` global variable tracks cumulative errors during batch processing. When `error_count` exceeds the `error_tolerance` configuration value, execution terminates:

```mermaid
stateDiagram-v2
    [*] --> Normal: error_count = 0
    
    Normal --> ErrorOccurred: Operation fails
    ErrorOccurred --> IncrementCount: error_count += 1
    IncrementCount --> CheckThreshold: Compare to error_tolerance
    
    CheckThreshold --> Normal: error_count < error_tolerance
    CheckThreshold --> AbortExecution: error_count >= error_tolerance
    
    AbortExecution --> [*]: Exit with code 100
```

**Soft Error Handling:** Non-critical errors increment `error_count` but allow execution to continue:

- Failed screenshot capture [NoribenSandbox.py:417-421]()
- Missing Procmon filter file [NoribenSandbox.py:352-356]()
- Failed file collection in post-execution [NoribenSandbox.py:553-572]()
- ZIP creation failures [NoribenSandbox.py:399-401]()

**Hard Error Handling:** Critical errors cause immediate exit:

- Configuration file not found: exit code 14 [NoribenSandbox.py:641-642]()
- Invalid arguments: exit code 13 [NoribenSandbox.py:647-652]()
- Missing vmrun executable: exit code 1 [NoribenSandbox.py:654-656]()
- Missing VM password: exit code 1 [NoribenSandbox.py:666-668]()

**Sources:** [NoribenSandbox.py:46-62](), [NoribenSandbox.py:742-744](), [NoribenSandbox.py:172-247](), [NoribenSandbox.py:386-389]()

---

## Command-Line Interface

The automation system provides extensive command-line options for controlling execution behavior. Argument parsing uses the `argparse` library:

### Core Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `-f, --file` | String | None | Path to single malware file to analyze |
| `-d, --debug` | Flag | False | Enable verbose command output |
| `-t, --timeout` | Integer | Config value | Override analysis duration in seconds |
| `-x, --dontrun` | Flag | False | Execute Noriben but not the malware sample |
| `-xx, --dontrunanything` | Flag | False | Stage files only, do not execute anything |

### VM Control Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | String | 'Noriben.config' | Path to configuration file |
| `--vmx` | String | Config value | Override VMX file path |
| `--snapshot` | String | Config value | Override snapshot name to revert to |
| `--norevert` | Flag | False | Skip snapshot revert step |
| `--shutdown` | Flag | False | Power off VM after execution |
| `--suspend` | Flag | False | Suspend VM after execution |
| `--vbox` | Flag | False | Use VirtualBox instead of VMware |

### Processing Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--dir` | String | None | Process all executables in directory |
| `--recursive` | Flag | False | Recursively process subdirectories |
| `--skip` | Flag | False | Skip files with existing reports |
| `--ignore` | String | None | Comma-delimited exclusion keywords |
| `--magic` | String | None | Path to magic file database |

### Output Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--nolog` | Flag | False | Do not retrieve logs from guest |
| `--screenshot` | Flag | False | Capture desktop screenshot (PNG) |
| `--post` | String | None | Path to post-execution script |

### Special Modes

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--raw` | Flag | False | Delete Procmon filter for unfiltered capture |
| `--update` | Flag | False | Copy newest Noriben.py to guest before execution |

**Sources:** [NoribenSandbox.py:599-628](), [NoribenSandbox.py:631-695]()

---

## File Operations and Path Handling

The automation system manages file transfers between host and guest environments, constructing paths appropriately for Windows guests regardless of host OS.

### Path Construction Strategy

Guest paths are manually constructed as Windows paths to ensure cross-platform compatibility:

```python
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
guest_noriben_path_config = '{}\\{}'.format(guest_noriben_path, 'Noriben.config')
guest_noriben_path_vt = '{}\\{}'.format(guest_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:196-198]()

### File Transfer Operations

```mermaid
flowchart LR
    subgraph "Host File System"
        HOST_MALWARE["Malware Sample<br/>User-specified path"]
        HOST_NORIBEN["Noriben.py<br/>host_noriben_path"]
        HOST_CONFIG["Noriben.config<br/>host_noriben_path"]
        HOST_VT["virustotal.api<br/>host_noriben_path"]
        HOST_REPORT["Report Archive<br/>report_path_structure"]
        HOST_SCREENSHOT["Screenshot<br/>host_screenshot_path_structure"]
    end
    
    subgraph "Guest File System"
        GUEST_MALWARE["Malware Copy<br/>guest_malware_path"]
        GUEST_NORIBEN["Noriben.py<br/>guest_noriben_path"]
        GUEST_CONFIG["Noriben.config<br/>guest_noriben_path"]
        GUEST_VT["virustotal.api<br/>guest_noriben_path"]
        GUEST_ZIP["_NoribenReport.zip<br/>guest_temp_zip"]
    end
    
    HOST_MALWARE -->|"copyFileFromHostToGuest<br/>[251-253]()"| GUEST_MALWARE
    HOST_NORIBEN -->|"--update flag<br/>[281-288]()"| GUEST_NORIBEN
    HOST_CONFIG -->|"--update flag<br/>[300-307]()"| GUEST_CONFIG
    HOST_VT -->|"--update flag<br/>[318-325]()"| GUEST_VT
    
    GUEST_ZIP -->|"copyFileFromGuestToHost<br/>[405-410]()"| HOST_REPORT
    GUEST_ZIP -.->|"captureScreen<br/>[414-421]()"| HOST_SCREENSHOT
```

### File Naming and Extension Handling

The system determines target filenames based on magic signatures:

```python
host_malware_name_base = os.path.split(malware_file)[-1].split('.')[0]

if 'DOS batch' in magic_result:
    filename = '{}{}.bat'.format(config['guest_malware_path'], host_malware_name_base)
else:
    filename = '{}{}.exe'.format(config['guest_malware_path'], host_malware_name_base)
```
[NoribenSandbox.py:182-189]()

### Report Archive Structure

The output ZIP file follows a naming convention based on the malware filename:

```
<host_malware_path>/<host_malware_name_base>_NoribenReport.zip
```

This is constructed using `report_path_structure` format string: `'{}\{}_NoribenReport.zip'` [NoribenSandbox.py:403]()

**Sources:** [NoribenSandbox.py:182-198](), [NoribenSandbox.py:251-263](), [NoribenSandbox.py:268-333](), [NoribenSandbox.py:405-410]()

---

## Post-Execution Scripting

The automation system supports extensible post-execution scripts via the `--post` argument. Scripts are plain text files with one command per line, processed by `run_postexec_script()`.

### Supported Commands

```mermaid
flowchart TD
    START["Parse postexec.txt<br/>line by line"] --> CHECK_EMPTY{"Line length<br/><= 1?"}
    CHECK_EMPTY -->|Yes| SKIP_EMPTY["Skip line"]
    CHECK_EMPTY -->|No| CHECK_COMMENT{"Line starts<br/>with '#'?"}
    
    CHECK_COMMENT -->|Yes| SKIP_COMMENT["Skip comment"]
    CHECK_COMMENT -->|No| PARSE_CMD{"Parse command<br/>type"}
    
    PARSE_CMD -->|"collect"| COLLECT["collect <file_path>"]
    PARSE_CMD -->|"sleep"| SLEEP["sleep <seconds>"]
    PARSE_CMD -->|"exec"| EXEC["exec <program> <args>"]
    PARSE_CMD -->|"execwait"| EXECWAIT["execwait <program> <args>"]
    
    COLLECT --> COPY_FILE["copy_file_to_zip()"]
    COPY_FILE --> FILE_EXISTS{"File exists<br/>in guest?"}
    FILE_EXISTS -->|Yes| XCOPY["xcopy to guest_log_path"]
    FILE_EXISTS -->|No| ERROR1["Increment error_count"]
    XCOPY --> ZIP_ADD["Add to guest_temp_zip"]
    
    SLEEP --> PAUSE["time.sleep(seconds)"]
    
    EXEC --> BUILD_CMD["cmd_nowait = '-noWait'"]
    EXECWAIT --> BUILD_CMD2["cmd_nowait = ''"]
    BUILD_CMD --> RUN["execute(cmd_base + cmd_nowait)"]
    BUILD_CMD2 --> RUN
    
    ERROR1 --> NEXT
    ZIP_ADD --> NEXT
    PAUSE --> NEXT
    RUN --> NEXT{"More<br/>lines?"}
    
    SKIP_EMPTY --> NEXT
    SKIP_COMMENT --> NEXT
    
    NEXT -->|Yes| START
    NEXT -->|No| COMPLETE["Script complete"]
```

### Command Details

**collect <file_path>**
- Copies a file from the guest VM into the report ZIP archive
- Uses two-step process: xcopy to `guest_log_path`, then add to ZIP
- Example: `collect C:\Users\User\AppData\Roaming\malware.log`
- Implementation: [NoribenSandbox.py:495-500](), [NoribenSandbox.py:534-573]()

**sleep <seconds>**
- Pauses script execution for specified duration
- Example: `sleep 30`
- Implementation: [NoribenSandbox.py:502-509]()

**exec <program> <args>**
- Executes a program in the guest without waiting for completion
- Uses `-noWait` flag for asynchronous execution
- Example: `exec C:\Windows\System32\ipconfig.exe /all > C:\output.txt`
- Implementation: [NoribenSandbox.py:511-530]()

**execwait <program> <args>**
- Executes a program in the guest and waits for completion
- Blocks until program exits
- Example: `execwait C:\Tools\collector.exe --dump-memory`
- Implementation: [NoribenSandbox.py:511-530]()

### Script Parsing

Commands are parsed using `shlex.split()` with `posix=False` to handle Windows-style paths:

```python
items = shlex.split(line, posix=False)
cmd_type = items[0]      # 'exec' or 'execwait'
cmd_path = items[1]      # Program path
cmd_args = ' '.join(items[2::])  # Arguments
```
[NoribenSandbox.py:513-516]()

**Sources:** [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573](), [NoribenSandbox.py:392-393]()

---

## Update Mode and Version Synchronization

The `--update` flag enables automatic synchronization of analysis components from host to guest before execution. This eliminates the need to create new snapshots when Noriben is modified.

### Update Process

```mermaid
flowchart TD
    START["--update flag specified"] --> DETERMINE{"host_noriben_path<br/>in config?"}
    DETERMINE -->|Yes| USE_CONFIG["host_noriben_path = config value"]
    DETERMINE -->|No| USE_SCRIPT["host_noriben_path = sys.argv[0] dir"]
    
    USE_CONFIG --> CHECK_NORIBEN
    USE_SCRIPT --> CHECK_NORIBEN{"Noriben.py<br/>exists?"}
    
    CHECK_NORIBEN -->|Yes| COPY_NORIBEN["copyFileFromHostToGuest<br/>Noriben.py"]
    CHECK_NORIBEN -->|No| ERROR_NORIBEN["Print error<br/>Increment error_count"]
    
    COPY_NORIBEN --> CHECK_CONFIG{"Noriben.config<br/>exists?"}
    CHECK_CONFIG -->|Yes| COPY_CONFIG["copyFileFromHostToGuest<br/>Noriben.config"]
    CHECK_CONFIG -->|No| SKIP_CONFIG["Print notice<br/>Continue"]
    
    COPY_CONFIG --> CHECK_VT
    SKIP_CONFIG --> CHECK_VT{"virustotal.api<br/>exists?"}
    
    CHECK_VT -->|Yes| COPY_VT["copyFileFromHostToGuest<br/>virustotal.api"]
    CHECK_VT -->|No| SKIP_VT["Silent skip<br/>Expected"]
    
    ERROR_NORIBEN --> FAIL["Return with error"]
    COPY_VT --> SUCCESS["Update complete"]
    SKIP_VT --> SUCCESS
```

### Files Updated

| File | Required | Behavior if Missing |
|------|----------|---------------------|
| `Noriben.py` | Yes | Error, increment `error_count`, return [NoribenSandbox.py:293-296]() |
| `Noriben.config` | No | Print notice, continue [NoribenSandbox.py:312-314]() |
| `virustotal.api` | No | Silent skip (expected in most cases) [NoribenSandbox.py:330-333]() |

### Host Path Resolution

```python
if config['host_noriben_path']:
    host_noriben_path = config['host_noriben_path']
else:
    host_noriben_path = sys.argv[0]
host_noriben_path = os.path.dirname(os.path.abspath(host_noriben_path))

host_noriben_path_script = os.path.join(host_noriben_path, 'Noriben.py')
host_noriben_path_config = os.path.join(host_noriben_path, 'Noriben.config')
host_noriben_path_vt     = os.path.join(host_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:269-277]()

### Guest Path Targets

Files are copied to their configured guest locations:

```python
guest_noriben_path = os.path.expanduser(config['guest_noriben_path'].format(config['vm_user']))
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
guest_noriben_path_config = '{}\\{}'.format(guest_noriben_path, 'Noriben.config')
guest_noriben_path_vt = '{}\\{}'.format(guest_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:180](), [NoribenSandbox.py:196-198]()

**Sources:** [NoribenSandbox.py:268-333](), [NoribenSandbox.py:609]()

---

## Special Execution Modes

### Raw Capture Mode (`--raw`)

Deletes the Procmon filter configuration file in the guest before analysis, causing Procmon to capture all events with default filters. This is useful for comprehensive data collection when approvelists are too aggressive.

```python
if args.raw:
    procmon_config_path = config['procmon_config_path'].format(config['vm_user'])
    cmd = '"{}" -T ws -gu {} -gp {} deleteFileInGuest {} "{}"'.format(
        config['vmrun'], config['vm_user'], config['vm_pass'], 
        os.path.expanduser(config['vmx']), procmon_config_path)
    return_code = execute(cmd)
```
[NoribenSandbox.py:345-349]()

Errors from this operation are soft errors (filter file may not exist) [NoribenSandbox.py:352-356]().

### Don't Run Modes

**`--dontrun` (Execute Noriben but not malware):**
- Sets `dontrun = True` global variable [NoribenSandbox.py:659]()
- Noriben executes but `--cmd` argument is omitted [NoribenSandbox.py:377-378]()
- Useful for testing Noriben installation in guest
- Filename changes to not include extension [NoribenSandbox.py:184-185]()

**`--dontrunanything` (Stage files only):**
- Copies malware and optional updates to guest
- Exits before any execution [NoribenSandbox.py:337-339]()
- Enables manual takeover for interactive analysis
- Useful for setting up debugging sessions

### No Revert Mode (`--norevert`)

Skips snapshot revert step, starting analysis in the current VM state. Useful when:
- VM is manually prepared for specific execution scenario
- Snapshot doesn't exist or is invalid
- Iterative testing without full resets

```python
if not args.norevert and not config['vm_snapshot'] == 'NO_SNAPSHOT_SPECIFIED':
    # Perform revert operations
```
[NoribenSandbox.py:205]()

### Screenshot Mode (`--screenshot`)

Captures desktop image after execution completes:

```python
if args.screenshot:
    host_screenshot_path = config['host_screenshot_path_structure'].format(
        host_malware_path, host_malware_name_base)
    cmd = '"{}" -gu {} -gp {} captureScreen {} "{}"'.format(
        config['vmrun'], config['vm_user'], config['vm_pass'], 
        config['vmx'], host_screenshot_path)
```
[NoribenSandbox.py:412-415]()

Screenshot failures are soft errors [NoribenSandbox.py:417-421]().

**Note:** Screenshots use VMware-specific `captureScreen` command [NoribenSandbox.py:360-363](). Requires `activeWindow` flag to be disabled.

**Sources:** [NoribenSandbox.py:345-356](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:604-607](), [NoribenSandbox.py:205](), [NoribenSandbox.py:412-421]()

---

## Platform-Specific Scripts

While `NoribenSandbox.py` is the recommended cross-platform solution, platform-specific shell and batch scripts provide alternatives for Unix and Windows hosts respectively.

### NoribenSandbox.sh (Unix/macOS)

Shell script for VMware automation on Unix-like systems. Supports basic operations:
- VMware Fusion/Workstation integration via `vmrun`
- Snapshot revert and VM power control
- File transfers between host and guest
- Basic error handling

**Limitations:**
- VMware only (no VirtualBox support)
- Reduced command-line flexibility compared to Python version
- No batch processing or directory mode
- No post-execution scripting

### NoribenSandbox.bat (Windows)

Batch script for VMware automation on Windows hosts. Provides:
- VMware Workstation integration via `vmrun.exe`
- Basic VM lifecycle management
- File copy operations
- Command-line execution in guest

**Limitations:**
- VMware only (no VirtualBox support)
- Minimal error handling
- No advanced features (update mode, post-exec scripts, etc.)
- Limited to single-file execution

### Feature Comparison

| Feature | NoribenSandbox.py | NoribenSandbox.sh | NoribenSandbox.bat |
|---------|-------------------|-------------------|---------------------|
| Platform Support | Windows, macOS, Linux | macOS, Linux | Windows |
| VMware Support | ✓ | ✓ | ✓ |
| VirtualBox Support | ✓ | ✗ | ✗ |
| Configuration File | ✓ | Partial | Partial |
| Directory Mode | ✓ | ✗ | ✗ |
| Recursive Processing | ✓ | ✗ | ✗ |
| Update Mode | ✓ | ✗ | ✗ |
| Post-Exec Scripts | ✓ | ✗ | ✗ |
| Screenshot Capture | ✓ | ✗ | ✗ |
| Error Tolerance | ✓ | ✗ | ✗ |
| Magic File Detection | ✓ | ✗ | ✗ |

### Recommendation

The Python script (`NoribenSandbox.py`) is the canonical implementation and should be preferred for all automation tasks. Platform-specific scripts are maintained primarily for legacy compatibility and simple use cases where Python dependencies are unavailable.

**Sources:** [README.md:32](), High-level diagrams (Diagram 6)

---


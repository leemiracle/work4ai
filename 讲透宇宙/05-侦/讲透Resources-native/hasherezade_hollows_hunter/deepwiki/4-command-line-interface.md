<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_params.h](hh_params.h)
- [main.cpp](main.cpp)
- [params_info/params.h](params_info/params.h)

</details>



This page documents the command-line interface for Hollows Hunter, explaining how to use the tool from the command line, the available parameters, and common usage patterns. For information about the underlying parameter management system, see [Parameter System](#3.3).

## Overview

Hollows Hunter provides a comprehensive command-line interface that allows users to control all aspects of the scanning process. The command-line parameters are organized into logical groups for easier navigation and usage:

1. Scan targets - specify which processes to scan
2. Scanner settings - control general scanner behavior
3. Scan exclusions - specify what to exclude from scanning
4. Scan options - configure detection methods
5. Dump options - control how detected malicious content is dumped
6. Post-scan actions - actions to take when suspicious processes are found
7. Output options - control how results are reported

## Parameter System Architecture

The command-line interface in Hollows Hunter is implemented through a parameter management system that processes arguments, validates them, and maps them to the appropriate configuration settings.

**Diagram: Command Line Parameter Flow**

```mermaid
flowchart LR
    subgraph "Input"
        CLI["Command Line Arguments"]
    end
    
    subgraph "Parameter Processing"
        HHParams["HHParams Class"]
        Parse["parse()"]
        Fill["fillStruct()"]
    end
    
    subgraph "Configuration"
        HH["t_hh_params"]
        PESieve["pesieve::t_params"]
    end
    
    subgraph "Execution"
        Scanner["HHScanner"]
        PESieveLib["PE-sieve Library"]
    end
    
    CLI --> Parse
    Parse --> HHParams
    HHParams --> Fill
    Fill --> HH
    Fill --> PESieve
    HH --> Scanner
    PESieve --> PESieveLib
    Scanner --> PESieveLib
```

Sources: [main.cpp:86-114](), [params_info/params.h:424-477]()

**Diagram: Parameter Organization**

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    
    subgraph "1. Scan Targets"
        Pid["--pid"]
        PName["--pname"]
        PTimes["--ptimes"]
    end
    
    subgraph "2. Scanner Settings"
        Quiet["--quiet"]
        Reflection["--refl"]
        Cache["--cache"]
        Loop["--loop"]
    end
    
    subgraph "3. Scan Exclusions"
        DotNet["--dnet"]
        ModIgnore["--mignore"]
        ProcIgnore["--pignore"]
    end
    
    subgraph "4. Scan Options"
        Data["--data"]
        IAT["--iat"]
        Shellcode["--shellc"]
        Obfuscated["--obfusc"]
        Threads["--threads"]
        Hooks["--hooks"]
        Pattern["--pattern"]
        ETW["--etw"]
    end
    
    subgraph "5. Dump Options"
        Minidump["--minidmp"]
        ImpRec["--imp"]
        DumpMode["--dmode"]
        Rebase["--rebase"]
    end
    
    subgraph "6. Post-Scan Actions"
        Kill["--kill"]
        Suspend["--suspend"]
    end
    
    subgraph "7. Output Options"
        Dir["--dir"]
        Json["--json"]
        JsonLevel["--jlvl"]
        OutFilter["--ofilter"]
        Report["--report"]
        Log["--log"]
        UniqueDir["--uniqd"]
    end
    
    CLI --> "1. Scan Targets"
    CLI --> "2. Scanner Settings"
    CLI --> "3. Scan Exclusions"
    CLI --> "4. Scan Options"
    CLI --> "5. Dump Options"
    CLI --> "6. Post-Scan Actions"
    CLI --> "7. Output Options"
```

Sources: [params_info/params.h:340-389]()

## Basic Usage

The basic syntax for using Hollows Hunter is:

```
hollows_hunter.exe [options]
```

If run without any parameters, Hollows Hunter will execute with default settings, scanning all accessible processes:

```
hollows_hunter.exe
```

To scan a specific process by PID:

```
hollows_hunter.exe --pid 1234
```

To scan processes by name:

```
hollows_hunter.exe --pname explorer.exe,chrome.exe
```

## Parameter Reference

### 1. Scan Targets

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--pid` | Scan only processes with given PIDs | `--pid 5367,0xa90` |
| `--pname` | Scan only processes with given names | `--pname iexplore.exe,firefox.exe` |
| `--ptimes` | Scan only processes created N seconds before HH, or later | `--ptimes 60` |

Sources: [params_info/params.h:123-158](), [params_info/params.h:380-384]()

### 2. Scanner Settings

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--quiet` | Print only the summary, no logs during scan | `--quiet` |
| `--refl` | Make a process reflection before scan | `--refl` |
| `--cache` | Set modules caching mode [D/A/E] | `--cache E` |
| `--loop` | Enable continuous scanning | `--loop` |

Sources: [params_info/params.h:223-286](), [params_info/params.h:349-355]()

### 3. Scan Exclusions

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--dnet` | Policy for scanning managed (.NET) processes | `--dnet 1` |
| `--mignore` | Do not scan module(s) with given name(s) | `--mignore kernel32.dll,user32.dll` |
| `--pignore` | Do not scan process(es) with given name(s) | `--pignore explorer.exe,conhost.exe` |

Sources: [params_info/params.h:214-221](), [params_info/params.h:147-154](), [params_info/params.h:374-378]()

### 4. Scan Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--data` | Set if non-executable pages should be scanned | `--data 1` |
| `--iat` | Scan for IAT hooks | `--iat 1` |
| `--shellc` | Detect shellcode implants | `--shellc P` |
| `--obfusc` | Detect encrypted content and obfuscated shellcodes | `--obfusc 1` |
| `--threads` | Scan threads' callstack for shellcodes | `--threads` |
| `--hooks` | Detect inline hooks and in-memory patches | `--hooks` |
| `--pattern` | Set additional shellcode patterns file | `--pattern my_patterns.sig` |
| `--etw` | Use ETW for real-time monitoring | `--etw` |

Sources: [params_info/params.h:247-275](), [params_info/params.h:168-172](), [params_info/params.h:356-366]()

### 5. Dump Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--minidmp` | Create a minidump of suspicious processes | `--minidmp` |
| `--imp` | Import table recovery mode | `--imp 1` |
| `--dmode` | Set dump mode for detected PE files | `--dmode 1` |
| `--rebase` | Rebase module to original base if known | `--rebase` |

Sources: [params_info/params.h:182-190](), [params_info/params.h:240-246](), [params_info/params.h:324-336](), [params_info/params.h:367-372]()

### 6. Post-Scan Actions

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--kill` | Kill processes detected as suspicious | `--kill` |
| `--suspend` | Suspend processes detected as suspicious | `--suspend` |

Sources: [params_info/params.h:159-166](), [params_info/params.h:386-389]()

### 7. Output Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--dir` | Set root directory for output | `--dir C:\scan_results` |
| `--json` | Print the JSON report as the summary | `--json` |
| `--jlvl` | Set JSON detail level | `--jlvl 2` |
| `--ofilter` | Filter the dumped output | `--ofilter 2` |
| `--report` | Define what type of results are reported | `--report S` |
| `--log` | Append each scan summary to the log | `--log` |
| `--uniqd` | Create unique timestamped directory for each scan | `--uniqd` |

Sources: [params_info/params.h:192-242](), [params_info/params.h:335-336](), [params_info/params.h:140-146](), [params_info/params.h:340-347]()

## Command Execution Flow

When parameters are provided to Hollows Hunter, they follow a specific execution flow from the command line to the actual scanning operation.

**Diagram: Command Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant HHParams as "HHParams"
    participant StructFill as "fillStruct()"
    participant Deploy as "deploy_scan()"
    participant Scanner as "HHScanner"
    
    User->>Main: hollows_hunter.exe [options]
    Main->>Main: Initialize g_hh_args
    Main->>HHParams: Create and initialize
    Main->>HHParams: parse(argc, argv)
    Main->>StructFill: fillStruct(g_hh_args)
    Note over StructFill: Populate t_hh_params and<br/>pesieve::t_params structures
    Main->>Deploy: deploy_scan()
    
    alt ETW Scan Enabled
        Deploy->>Scanner: ETWstart(profile)
        Note over Scanner: Start ETW monitoring
    else Normal Scan
        Deploy->>Scanner: Create HHScanner(g_hh_args)
        Deploy->>Scanner: scan()
        Scanner->>Scanner: summarizeScan()
    end
```

Sources: [main.cpp:40-84](), [main.cpp:86-114](), [params_info/params.h:424-477]()

## Command Line Examples

Here are some common usage examples for Hollows Hunter:

### Basic Scan

```
hollows_hunter.exe
```

Performs a basic scan of all processes with default settings.

### Targeted Scan

```
hollows_hunter.exe --pname chrome.exe --json
```

Scans only Chrome processes and outputs results in JSON format.

### Advanced Detection

```
hollows_hunter.exe --hooks --iat 1 --shellc P --threads
```

Performs a scan with advanced detection options:
- Detects inline hooks
- Scans for IAT hooks
- Detects shellcode implants using pattern matching
- Scans threads' callstack

### Continuous Monitoring

```
hollows_hunter.exe --loop --cache E --log --dir C:\monitoring
```

Sets up continuous scanning with:
- Loop scanning enabled
- Caching enabled for better performance
- Results logged to file
- Output saved to specified directory

### Real-time Monitoring with ETW

```
hollows_hunter.exe --etw --kill --json --jlvl 2
```

Enables real-time monitoring using ETW:
- Uses ETW for event-based monitoring
- Automatically kills suspicious processes
- Outputs detailed JSON reports

### Custom Exclusions

```
hollows_hunter.exe --pignore svchost.exe,csrss.exe --mignore ntdll.dll,kernel32.dll
```

Scans all processes except:
- Processes named svchost.exe or csrss.exe
- Modules named ntdll.dll or kernel32.dll

## Parameter Defaults

When run without specific parameters, Hollows Hunter uses these default settings:

1. Scan all accessible processes
2. Do not suspend or kill suspicious processes
3. No continuous scanning
4. Output results to "hollows_hunter.dumps" directory
5. Basic detection without advanced options
6. No caching in single scan mode

The default parameters are initialized in [hh_params.h:38]() via the `init()` method.

Sources: [main.cpp:88](), [hh_params.h:7-40]()

---


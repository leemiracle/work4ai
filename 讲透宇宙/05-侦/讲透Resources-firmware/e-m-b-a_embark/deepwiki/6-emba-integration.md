<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 6 EMBA Integration · fetched 2026-11-16 -->

# EMBA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [test/porter/f50_test.csv](test/porter/f50_test.csv)

</details>



This document covers how EMBArk integrates with the EMBA (Embedded Analyzer) firmware security scanner as its core analysis engine. This includes the Git submodule configuration, command invocation, result parsing, and execution orchestration across local and remote worker environments.

For information about the analysis execution engine that manages EMBA processes, see [Analysis Execution Engine](#3.2). For worker management and distributed analysis, see [Worker Management System](#3.3).

## Git Submodule Integration

EMBArk includes EMBA as a Git submodule, providing direct access to the latest EMBA scanner functionality without requiring separate installation or version management.

### Submodule Configuration

The EMBA scanner is configured as a Git submodule pointing to the official EMBA repository:

| Property | Value |
|----------|-------|
| Submodule Path | `emba` |
| Repository URL | `https://github.com/e-m-b-a/emba` |
| Integration Type | Git Submodule |

### EMBA Repository Integration

```mermaid
graph TB
    subgraph "EMBArk Repository"
        EMBArk[EMBArk Application<br/>Main Repository]
        GitModules[".gitmodules<br/>Submodule Configuration"]
        SubmoduleDir["emba/<br/>EMBA Submodule Directory"]
    end
    
    subgraph "EMBA Repository"
        EMBARepo["github.com/e-m-b-a/emba<br/>Official EMBA Scanner"]
        EMBAScripts["Analysis Scripts<br/>emba, modules/, helpers/"]
        EMBAProfiles["Scan Profiles<br/>scan-profiles/*.emba"]
    end
    
    GitModules --> SubmoduleDir
    SubmoduleDir --> EMBARepo
    EMBARepo --> EMBAScripts
    EMBARepo --> EMBAProfiles
    EMBArk --> GitModules
```

**Sources:** [.gitmodules:1-4]()

## Command Line Interface Integration

EMBArk invokes EMBA through its command line interface, passing firmware files, configuration parameters, and output directories to control the analysis process.

### EMBA Command Structure

The basic EMBA command structure used by EMBArk follows this pattern:

```
./emba -f <firmware_path> -l <log_directory> -p <scan_profile>
```

### Command Parameters

| Parameter | Flag | Purpose | Example Value |
|-----------|------|---------|---------------|
| Firmware File | `-f` | Path to firmware binary | `/tmp/firmware.bin` |
| Log Directory | `-l` | Output directory for analysis logs | `/emba_logs/analysis_123` |
| Scan Profile | `-p` | Analysis configuration profile | `scan-profiles/default-scan.emba` |

### Analysis Command Example

Based on the test data, a typical EMBA command executed by EMBArk looks like:

```bash
./emba -f /DIR300B5_FW214WWB01.bin -l /emba_logs/default -p scan-profiles/default-scan.emba
```

**Sources:** [test/porter/f50_test.csv:2]()

## Analysis Output Format

EMBA generates comprehensive analysis results that EMBArk parses and stores in its database. The output includes security metrics, vulnerability data, and system information.

### Core Analysis Metrics

```mermaid
graph LR
    subgraph "System Information"
        Arch["architecture_verified<br/>MIPS, ARM, x86"]
        OS["os_verified<br/>Linux versions"]
        Files["files<br/>File count"]
        Dirs["directories<br/>Directory count"]
    end
    
    subgraph "Security Analysis"
        Entropy["entropy_value<br/>Randomness measure"]
        Scripts["shell_scripts<br/>Script count"]
        Vulns["shell_script_vulns<br/>Vulnerability count"]
        Yara["yara_rules_match<br/>Pattern matches"]
    end
    
    subgraph "Binary Analysis"
        RELRO["relro<br/>Security hardening"]
        NX["nx<br/>No-execute protection"]
        PIE["pie<br/>Position independence"]
        Stripped["stripped<br/>Symbol removal"]
    end
    
    subgraph "Vulnerability Data"
        CVEHigh["cve_high<br/>Critical vulnerabilities"]
        CVEMed["cve_medium<br/>Medium severity CVEs"]
        CVELow["cve_low<br/>Low severity CVEs"]
        Exploits["exploits<br/>Available exploits"]
    end
```

### Analysis Output Structure

EMBA produces structured output that EMBArk processes into database records:

| Data Category | Fields | Description |
|---------------|--------|-------------|
| System Info | `architecture_verified`, `os_verified` | Hardware and OS identification |
| File Analysis | `files`, `directories`, `entropy_value` | Filesystem structure and entropy |
| Security Metrics | `relro`, `nx`, `pie`, `stripped` | Binary hardening measures |
| Vulnerabilities | `cve_high`, `cve_medium`, `cve_low` | CVE severity breakdown |
| Exploits | `exploits`, `metasploit_modules` | Available exploit information |
| Version Details | `version_details` | Component versions and associated risks |

**Sources:** [test/porter/f50_test.csv:3-67]()

## Integration Architecture

EMBArk integrates EMBA through multiple layers, from command execution to result processing and real-time monitoring.

### EMBA Integration Flow

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant BE as "BoundedExecutor"
    participant EMBA as "EMBA Scanner"
    participant FS as "File System"
    participant DB as "Database"
    participant LR as "LogReader"
    
    UI->>BE: "Submit firmware analysis"
    BE->>FS: "Prepare working directory"
    BE->>EMBA: "./emba -f firmware.bin -l logs/ -p profile.emba"
    
    loop "Analysis Progress"
        EMBA->>FS: "Write log files"
        LR->>FS: "Monitor log changes"
        LR->>UI: "Send progress updates"
    end
    
    EMBA->>FS: "Generate final reports"
    BE->>DB: "Parse and store results"
    BE->>UI: "Analysis complete"
```

### Local vs Remote Execution

```mermaid
graph TB
    subgraph "Local Execution"
        LocalBE["BoundedExecutor<br/>Local Process"]
        LocalEMBA["./emba<br/>Direct Invocation"]
        LocalFS["Local File System<br/>Firmware & Logs"]
    end
    
    subgraph "Remote Execution"
        RemoteBE["BoundedExecutor<br/>SSH Orchestrator"]
        SSHTransfer["SSH File Transfer<br/>scp/rsync"]
        RemoteWorker["Remote Worker Node<br/>SSH Connection"]
        RemoteEMBA["./emba<br/>Remote Invocation"]
        RemoteFS["Remote File System<br/>Worker Storage"]
    end
    
    LocalBE --> LocalEMBA
    LocalEMBA --> LocalFS
    
    RemoteBE --> SSHTransfer
    SSHTransfer --> RemoteWorker
    RemoteWorker --> RemoteEMBA
    RemoteEMBA --> RemoteFS
    RemoteWorker --> RemoteBE
```

### Result Processing Pipeline

The analysis results flow through EMBArk's processing pipeline:

| Stage | Component | Function |
|-------|-----------|----------|
| Execution | `BoundedExecutor` | Manages EMBA process lifecycle |
| Monitoring | `LogReader` | Tracks analysis progress |
| Collection | Result Parser | Extracts structured data |
| Storage | Database Models | Persists analysis results |
| Presentation | Report Generator | Creates web dashboards |

**Sources:** Based on system architecture from provided diagrams

## Configuration and Profiles

EMBA uses scan profiles to configure analysis depth and scope. EMBArk leverages these profiles to provide different analysis modes.

### Scan Profile Integration

```mermaid
graph LR
    subgraph "EMBA Profiles"
        DefaultProfile["scan-profiles/default-scan.emba<br/>Standard Analysis"]
        FullProfile["scan-profiles/full-scan.emba<br/>Comprehensive Analysis"]
        QuickProfile["scan-profiles/quick-scan.emba<br/>Fast Scan"]
    end
    
    subgraph "EMBArk Configuration"
        ProfileSelector["Profile Selection<br/>Web Interface"]
        CommandBuilder["Command Builder<br/>Parameter Assembly"]
        ExecutionEngine["BoundedExecutor<br/>Process Management"]
    end
    
    ProfileSelector --> CommandBuilder
    CommandBuilder --> DefaultProfile
    CommandBuilder --> FullProfile
    CommandBuilder --> QuickProfile
    CommandBuilder --> ExecutionEngine
```

### Profile-Based Analysis Options

| Profile Type | Analysis Depth | Execution Time | Use Case |
|--------------|----------------|----------------|----------|
| Quick Scan | Basic security checks | Fast | Initial assessment |
| Default Scan | Standard vulnerability analysis | Medium | Regular analysis |
| Full Scan | Comprehensive security audit | Slow | Thorough evaluation |

**Sources:** [test/porter/f50_test.csv:2]()

## Error Handling and Monitoring

EMBArk implements comprehensive monitoring and error handling for EMBA integration to ensure reliable analysis execution.

### EMBA Process Monitoring

```mermaid
graph TB
    subgraph "Process Monitoring"
        ProcessStart["EMBA Process Start<br/>Command Execution"]
        LogMonitor["Real-time Log Monitoring<br/>LogReader Component"]
        ProgressTracker["Progress Updates<br/>WebSocket Notifications"]
        ErrorDetection["Error Detection<br/>Exit Code & Log Analysis"]
    end
    
    subgraph "Error Handling"
        Timeout["Process Timeout<br/>Maximum Execution Time"]
        Retry["Retry Logic<br/>Transient Failures"]
        Cleanup["Resource Cleanup<br/>Temporary Files"]
        Notification["User Notification<br/>Error Messages"]
    end
    
    ProcessStart --> LogMonitor
    LogMonitor --> ProgressTracker
    LogMonitor --> ErrorDetection
    ErrorDetection --> Timeout
    ErrorDetection --> Retry
    ErrorDetection --> Cleanup
    Cleanup --> Notification
```

This integration provides EMBArk with comprehensive firmware analysis capabilities while maintaining clean separation between the web interface and the core EMBA scanning engine.

**Sources:** Based on system architecture and monitoring components from provided diagrams

---


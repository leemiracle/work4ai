<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 6 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [base/META-INF/com/google/android/updater-script](base/META-INF/com/google/android/updater-script)
- [base/utils.sh](base/utils.sh)

</details>



This document provides diagnostic procedures and solutions for common MagiskFrida issues. It covers installation problems, runtime failures, and methods for collecting diagnostic information. For installation instructions, see [Installation](#2.1). For understanding the module architecture, see [Module Architecture](#4).

## Overview of Common Issues

MagiskFrida troubleshooting typically falls into several categories based on the system's architecture:

```mermaid
flowchart TD
    START["MagiskFrida Issue"] --> INSTALL{{"Installation Failed?"}}
    START --> RUNTIME{{"Runtime Failed?"}}
    START --> DETECTION{{"Detection Failed?"}}
    
    INSTALL -->|"Yes"| ARCH["Architecture Mismatch"]
    INSTALL -->|"Yes"| PERM["Permission Issues"]
    INSTALL -->|"Yes"| ROOT["Root Framework Issues"]
    
    RUNTIME -->|"Yes"| BOOT["Boot Integration Failed"]
    RUNTIME -->|"Yes"| FRIDAPROC["frida-server Process Issues"]
    RUNTIME -->|"Yes"| WAITBOOT["wait_for_boot Timeout"]
    
    DETECTION -->|"Yes"| ADB["ADB Connection Issues"]
    DETECTION -->|"Yes"| FRIDACLIENT["Frida Client Connection"]
    
    ARCH --> LOGS["Check logs/utils.log"]
    PERM --> LOGS
    ROOT --> LOGS
    BOOT --> LOGS
    FRIDAPROC --> CHECKUP["check_frida_is_up function"]
    WAITBOOT --> BOOTPROP["sys.boot_completed property"]
    ADB --> EXTERNAL["External Tools"]
    FRIDACLIENT --> EXTERNAL
    
    LOGS --> SOLUTION["Apply Solution"]
    CHECKUP --> SOLUTION
    BOOTPROP --> SOLUTION
    EXTERNAL --> SOLUTION
```

**Troubleshooting Flow Diagram**

Sources: [base/utils.sh:9-31](), [base/utils.sh:33-43]()

## Initial Diagnostic Steps

Before investigating specific issues, perform these baseline checks from the existing troubleshooting guide:

| Check | Command | Expected Result |
|-------|---------|----------------|
| ADB connectivity | `adb devices` | Device listed |
| ADB shell access | `adb shell` | Working shell prompt |
| Manual frida-server | Run frida-server via ADB | Process starts successfully |
| Root framework | Check Magisk/KernelSU status | Framework active and stable |
| ROM compatibility | Verify AOSP-based ROM | Compatible Android variant |

Additional checks specific to MagiskFrida:

| Component | Check Location | Purpose |
|-----------|----------------|---------|
| Module status | Magisk/KernelSU manager | Module enabled |
| Architecture match | Module logs | Correct binary selected |
| Boot completion | `getprop sys.boot_completed` | System fully booted |
| Process status | `pgrep frida-server` | frida-server running |

Sources: [TROUBLESHOOTING.md:3-9]()

## Runtime Diagnostic Functions

The module includes built-in diagnostic functions that provide detailed status information:

```mermaid
sequenceDiagram
    participant BOOT as "Android Boot"
    participant SERVICE as "service.sh"
    participant UTILS as "utils.sh"
    participant PROP as "module.prop"
    participant LOG as "logs/utils.log"
    
    BOOT->>SERVICE: "Boot process starts"
    SERVICE->>UTILS: "Source utils.sh"
    UTILS->>UTILS: "wait_for_boot()"
    
    loop "Boot completion check"
        UTILS->>BOOT: "getprop sys.boot_completed"
        BOOT-->>UTILS: "0 or 1"
        alt "Boot not complete"
            UTILS->>UTILS: "sleep 3"
        else "Boot complete"
            UTILS->>UTILS: "break loop"
        end
    end
    
    UTILS->>UTILS: "Start frida-server"
    UTILS->>UTILS: "check_frida_is_up()"
    
    loop "Process verification"
        UTILS->>UTILS: "busybox pgrep frida-server"
        alt "Process found"
            UTILS->>PROP: "Update: active status"
            UTILS->>LOG: "Log: Frida-server running"
        else "Process not found"
            UTILS->>UTILS: "counter++"
            UTILS->>UTILS: "sleep 1.5"
        end
    end
    
    alt "Timeout reached"
        UTILS->>PROP: "Update: failed status"
        UTILS->>LOG: "Log: Status check timeout"
    end
```

**Runtime Diagnostic Sequence**

### check_frida_is_up Function

The primary diagnostic function monitors frida-server process status:

```bash
# Function parameters
check_frida_is_up [timeout_seconds]
```

Function behavior from [base/utils.sh:9-31]():
- Default timeout: 4 seconds
- Check interval: 1.5 seconds  
- Uses `busybox pgrep 'frida-server'` for process detection
- Updates `module.prop` description field with status
- Logs all operations to `logs/utils.log`

Status indicators:
- Success: "Run frida-server on boot: ✅ (active)"
- Failure: "Run frida-server on boot: ❌ (failed)"

### wait_for_boot Function

Ensures Android system is fully initialized before starting frida-server:

Function behavior from [base/utils.sh:33-43]():
- Monitors `sys.boot_completed` property
- 3-second check intervals
- Exits with code 1 if property access fails
- Continues until property value equals "1"

Sources: [base/utils.sh:9-43]()

## Log Collection and Analysis

### Primary Log Location

All module operations log to: `$MODPATH/logs/utils.log`

Log configuration from [base/utils.sh:5-7]():
```bash
exec 2> $MODPATH/logs/utils.log
set -x
```

This redirects stderr and enables command tracing for comprehensive debugging.

### Log Analysis Patterns

| Log Pattern | Meaning | Action |
|-------------|---------|---------|
| "Frida-server is running" | Process started successfully | Normal operation |
| "Checking Frida-server status: N" | Startup in progress | Wait for completion |
| "getprop" errors | Boot detection issues | Check Android system state |
| Permission denied | Binary execution failed | Verify file permissions |
| Architecture mismatch | Wrong binary selected | Check device architecture |

### Diagnostic Commands

```bash
# Check module path and logs
ls -la /data/adb/modules/MagiskFrida/
cat /data/adb/modules/MagiskFrida/logs/utils.log

# Verify frida-server binary
ls -la /data/adb/modules/MagiskFrida/system/bin/frida-server
file /data/adb/modules/MagiskFrida/system/bin/frida-server

# Check process status
pgrep frida-server
ps | grep frida

# Verify boot completion
getprop sys.boot_completed
```

Sources: [base/utils.sh:5-7]()

## Architecture and Compatibility Issues

### Architecture Detection Problems

MagiskFrida packages multiple architecture binaries. Installation selects the appropriate binary based on device architecture. Common issues:

| Architecture | Binary Location | Common Problems |
|-------------|-----------------|-----------------|
| arm64 | `system/bin/frida-server` | Most common, usually works |
| arm | `system/bin/frida-server` | Legacy devices |
| x86_64 | `system/bin/frida-server` | Emulator compatibility |
| x86 | `system/bin/frida-server` | Old emulator support |

### Root Framework Compatibility

The module supports multiple root solutions. Path configuration from [base/utils.sh:3]():

```bash
PATH=$PATH:/data/adb/ap/bin:/data/adb/magisk:/data/adb/ksu/bin
```

This adds paths for:
- `/data/adb/ap/bin` - APatch
- `/data/adb/magisk` - Magisk
- `/data/adb/ksu/bin` - KernelSU

### Boot Integration Issues

```mermaid
flowchart LR
    BOOTSTART["Android Boot Start"] --> INITRC["init.rc Processing"]
    INITRC --> MAGISK["Magisk/KernelSU Init"]
    MAGISK --> POSTFS["post-fs-data.sh"]
    MAGISK --> SERVICE["service.sh"]
    
    SERVICE --> UTILS["utils.sh sourced"]
    UTILS --> WAITBOOT["wait_for_boot()"]
    WAITBOOT --> BOOTCHECK["sys.boot_completed check"]
    
    BOOTCHECK -->|"Property = 1"| STARTFRIDA["Start frida-server"]
    BOOTCHECK -->|"Property = 0"| SLEEP["sleep 3"]
    SLEEP --> BOOTCHECK
    
    STARTFRIDA --> CHECKUP["check_frida_is_up()"]
    CHECKUP --> PGREP["busybox pgrep"]
    PGREP -->|"Process found"| SUCCESS["Update module.prop: active"]
    PGREP -->|"No process"| RETRY["Increment counter"]
    RETRY --> TIMEOUT{{"Timeout reached?"}}
    TIMEOUT -->|"No"| PGREP
    TIMEOUT -->|"Yes"| FAILURE["Update module.prop: failed"]
```

**Boot Integration Flow**

Common boot integration failures:
- `wait_for_boot()` timeout: Android system not completing boot process
- Property access failure: Root framework integration issues  
- frida-server startup failure: Binary execution or permission problems

Sources: [base/utils.sh:33-43](), [base/utils.sh:9-31]()

## Advanced Troubleshooting

### Manual Process Management

For debugging runtime issues, manually control frida-server:

```bash
# Stop any running instance
pkill frida-server

# Start manually with debugging
/data/adb/modules/MagiskFrida/system/bin/frida-server &

# Check startup logs
logcat | grep frida
```

### Module State Inspection

Check module activation state:

```bash
# Verify module is enabled
cat /data/adb/modules/MagiskFrida/module.prop

# Check for disable file
ls -la /data/adb/modules/MagiskFrida/disable

# Verify system integration
ls -la /data/adb/modules/MagiskFrida/system/bin/
```

### Network and Client Connection

Test frida-server accessibility:

```bash
# Check listening ports
netstat -ln | grep 27042

# Test local connection
frida-ps -U

# Test remote connection (if applicable)
frida-ps -H device_ip:27042
```

Sources: [base/utils.sh:1-46](), [TROUBLESHOOTING.md:1-12]()

## Recovery Procedures

### Complete Module Reset

1. Remove module: Delete `/data/adb/modules/MagiskFrida/`
2. Clear logs: Remove any cached log files
3. Reboot device
4. Reinstall fresh module package
5. Verify installation via module manager

### Selective Component Reset

1. Stop frida-server: `pkill frida-server`
2. Clear logs: `rm /data/adb/modules/MagiskFrida/logs/utils.log`
3. Remove disable file: `rm /data/adb/modules/MagiskFrida/disable`
4. Restart module services
5. Monitor new log output

Sources: [base/utils.sh:5-7]()
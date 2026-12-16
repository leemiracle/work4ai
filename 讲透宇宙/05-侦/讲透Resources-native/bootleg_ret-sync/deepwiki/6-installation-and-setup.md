<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 6 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_ida/retsync/rsconfig.py](ext_ida/retsync/rsconfig.py)

</details>



This document provides comprehensive installation and setup instructions for all ret-sync components across supported platforms. It covers the installation of debugger plugins, disassembler plugins, configuration management, and verification procedures.

For information about using ret-sync after installation, see [User Guide](#7). For details about the communication protocols and internal architecture, see [System Architecture](#2).

## Prerequisites and Architecture Overview

ret-sync requires specific prerequisites depending on the components being installed. The system follows a modular architecture where debugger plugins communicate through a central dispatcher to disassembler plugins.

### Core Requirements

| Component Type | Python Requirement | Additional Dependencies |
|---|---|---|
| IDA Pro Plugin | Python 2.7+ or Python 3.x | IDA Pro 7.x+ |
| GDB Plugin | Python 2.7+ or Python 3.x | GNU GDB |
| Ghidra Plugin | Java | Gradle (for building) |
| Binary Ninja Plugin | Python 3.x only | Binary Ninja 2.2+ |
| WinDbg Extension | None (native C++) | Visual Studio 2017+ (for building) |

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Process"
        Prerequisites["Prerequisites Check<br/>Python/Java/Build Tools"]
        ConfigFile[".sync Configuration File<br/>rsconfig.py constants"]
        
        subgraph "Debugger Plugins"
            GDB_Install["ext_gdb/sync.py<br/>Copy to GDB directory"]
            WinDbg_Build["ext_windbg/sync.dll<br/>Build or download binary"]
            x64dbg_Build["ext_x64dbg/x64dbg_sync<br/>Build or download binary"]
            LLDB_Install["ext_lldb/sync.py<br/>Load via command script"]
            Olly_Build["ext_olly1, ext_olly2<br/>Build or download binary"]
        end
        
        subgraph "Disassembler Plugins"
            IDA_Install["ext_ida/SyncPlugin.py<br/>retsync/ folder to plugins"]
            Ghidra_Install["ext_ghidra/dist/*.zip<br/>Install via Extensions"]
            BN_Install["ext_bn/retsync/<br/>Copy to plugins folder"]
        end
        
        subgraph "Core Components"
            Broker["retsync/broker.py<br/>Spawned by disassembler"]
            Dispatcher["retsync/dispatcher.py<br/>Central communication hub"]
            RSConfig["retsync/rsconfig.py<br/>Configuration management"]
        end
    end
    
    Prerequisites --> ConfigFile
    ConfigFile --> GDB_Install
    ConfigFile --> WinDbg_Build
    ConfigFile --> x64dbg_Build
    ConfigFile --> LLDB_Install
    ConfigFile --> Olly_Build
    ConfigFile --> IDA_Install
    ConfigFile --> Ghidra_Install
    ConfigFile --> BN_Install
    
    IDA_Install --> Broker
    Ghidra_Install --> Broker
    BN_Install --> Broker
    Broker --> Dispatcher
    RSConfig --> Broker
    RSConfig --> Dispatcher
```

Sources: [README.md:96-1126](), [ext_ida/retsync/rsconfig.py:1-274]()

## Configuration System

ret-sync uses a hierarchical configuration system based on `.sync` files that can be placed globally or locally per project.

### Configuration File Locations and Priority

```mermaid
graph TD
    subgraph "Configuration Priority (Highest to Lowest)"
        LocalIDA["Project-specific .sync<br/>IDB directory"]
        LocalGhidra["Project-specific .sync<br/>Ghidra project.rep directory"]
        GlobalHome["Global .sync<br/>User home directory"]
        DefaultConfig["Default Values<br/>rsconfig.py constants"]
    end
    
    subgraph "Configuration Sections"
        Interface["[INTERFACE]<br/>host, port settings"]
        Aliases["[ALIASES]<br/>module name mapping"]
        General["[GENERAL]<br/>logging, addressing options"]
        Init["[INIT]<br/>embedded device context"]
    end
    
    subgraph "Core Configuration Constants"
        HostDefault["HOST = '127.0.0.1'<br/>rsconfig.py:47"]
        PortDefault["PORT = 9100<br/>rsconfig.py:48"]
        LogLevel["LOG_LEVEL = logging.INFO<br/>rsconfig.py:80"]
        DialectDict["DBG_DIALECTS dict<br/>rsconfig.py:92-141"]
    end
    
    LocalIDA --> Interface
    LocalGhidra --> Interface
    GlobalHome --> Interface
    DefaultConfig --> Interface
    
    Interface --> HostDefault
    Aliases --> HostDefault
    General --> LogLevel
    Init --> DialectDict
```

### Configuration File Structure

The configuration file follows INI format with specific sections:

```ini
[INTERFACE]
host=192.168.1.100
port=9234

[ALIASES]
ntoskrnl_vuln.exe=ntkrnlmp.exe
target_renamed.exe=original.exe

[GENERAL]
use_tmp_logging_file=false
use_raw_addr=true

[INIT]
context = {
    "pid": 200,
    "mappings": [ [0x400000, 0x7A81158, 0x7681158, "firmware.bin"] ]
}
```

Sources: [README.md:115-247](), [ext_ida/retsync/rsconfig.py:247-274]()

## Component Installation

### Disassembler Plugin Installation

#### IDA Pro Plugin Installation

The IDA Pro plugin consists of the main plugin file and supporting modules that must be copied to IDA's plugins directory.

**Installation Steps:**

1. **Locate IDA plugins directory:**
   - Windows: `C:\Program Files\IDA Pro 7.x\plugins` or `%APPDATA%\Hex-Rays\IDA Pro\plugins`
   - Linux/macOS: `~/.idapro/plugins`

2. **Copy plugin files:**
   - Copy `SyncPlugin.py` from `ext_ida/` to plugins directory
   - Copy entire `retsync/` folder from `ext_ida/` to plugins directory

3. **Verify Python interpreter detection:**
   The plugin automatically detects Python interpreters using the search logic in `get_python_interpreter()`.

| Platform | Search Locations |
|---|---|
| Windows | `PY_WIN_DEFAULTS`, `PY_WIN_LOCAL_DEFAULTS` paths |
| Linux/macOS | `/usr/bin/python` |

**Plugin Activation:**
- In IDA: `Alt-Shift-S` or `Edit` → `Plugins` → `ret-sync`
- Expected output: `[sync] plugin loaded`, `[sync] broker started`

Sources: [README.md:248-301](), [ext_ida/retsync/rsconfig.py:201-246]()

#### Ghidra Plugin Installation

Ghidra plugin installation requires either using pre-built archives or building from source.

**Pre-built Installation:**
1. Open Ghidra Project Manager
2. Navigate to `File` → `Install Extensions...`
3. Click `+` and select `ext_ghidra/dist/ghidra_*_retsync.zip`
4. Restart Ghidra
5. In CodeBrowser, configure plugin when prompted
6. Enable `RetSyncPlugin` in configuration

**Build from Source:**
```bash
cd ext_ghidra
gradle -PGHIDRA_INSTALL_DIR=$GHIDRA_DIR
```

**Plugin Activation:**
- Enable: `Alt-S`
- Disable: `Alt-Shift-S`
- Restart: `Alt-R`

Sources: [README.md:302-348]()

#### Binary Ninja Plugin Installation

Binary Ninja requires manual plugin installation as it's not yet available through the Plugin Manager.

**Installation Steps:**
1. Copy contents of `ext_bn/` folder to Binary Ninja plugins directory:
   - Windows: `%APPDATA%\Binary Ninja\plugins`
   - Linux/macOS: Binary Ninja plugins folder
2. Restart Binary Ninja
3. Verify installation: `[sync] commands added` in console

**Requirements:**
- Binary Ninja 2.2+
- Python 3 (Python 2 not supported)

Sources: [README.md:349-376]()

### Debugger Plugin Installation

#### WinDbg Extension Installation

WinDbg extension can be installed using pre-built binaries or compiled from source.

**Build Process:**
1. Use Visual Studio 2017 solution in `ext_windbg/`
2. Build target: `x64\release\sync.dll`

**Installation Locations:**

| WinDbg Version | Installation Path |
|---|---|
| WinDbg Classic | `C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\winext\sync.dll` |
| WinDbg Preview | `C:\Users\user\AppData\Local\Microsoft\WindowsApps\sync.dll` |

**Loading Extension:**
```
0:000> .load sync
[sync.dll] DebugExtensionInitialize, ExtensionApis loaded
0:000> !sync
[sync] sync success, sock 0x5a8
```

Sources: [README.md:377-473]()

#### GDB Plugin Installation

GDB plugin installation involves copying the Python script and loading it in GDB.

**Installation Steps:**
1. Copy `ext_gdb/sync.py` to desired directory
2. Load in GDB session:
```
gdb> source sync.py
[sync] configuration file loaded 192.168.52.1:9100
[sync] commands added
```

**Auto-load Configuration:**
Add to `~/.gdbinit` for automatic loading:
```
source /path/to/sync.py
```

Sources: [README.md:474-483]()

#### x64dbg Plugin Installation

x64dbg plugin requires building or using pre-built binaries with specific naming conventions.

**Build Requirements:**
- Visual Studio solution in `ext_x64dbg/`
- x64dbg plugin SDK (copy to `ext_x64dbg/x64dbg_sync/pluginsdk/`)

**Installation:**
1. Build plugin: `x64dbg_sync.dp32` (32-bit) or `x64dbg_sync.dp64` (64-bit)
2. Copy to x64dbg plugins directory
3. Load with `!sync` command

Sources: [README.md:509-518]()

### Binary Release System

ret-sync provides pre-built binaries through Azure DevOps pipeline for Windows-based debugger extensions.

**Available Pre-built Components:**
- WinDbg extension (`sync.dll`)
- OllyDbg plugins
- x64dbg plugins
- Ghidra plugin archive

**Access Method:**
1. Navigate to Azure DevOps pipeline
2. Select latest successful build
3. Download from "Related" section artifacts

Sources: [README.md:102-113]()

## Installation Verification

### Verification Procedures

#### IDA Pro Plugin Verification

```mermaid
graph LR
    Start["Start IDA Pro"] --> LoadIDB["Open IDB file"]
    LoadIDB --> RunPlugin["Alt-Shift-S or Plugins menu"]
    RunPlugin --> CheckOutput["Check output window"]
    CheckOutput --> Success["[sync] plugin loaded<br/>[sync] broker started<br/>[sync] << broker << connected"]
    CheckOutput --> Failure["Error messages"]
    Failure --> Troubleshoot["Check rsconfig.py<br/>LOG_LEVEL = logging.DEBUG<br/>LOG_TO_FILE_ENABLE = True"]
    Success --> Ready["Ready for debugger connection"]
```

#### Debugger Plugin Verification

| Debugger | Load Command | Success Indicator |
|---|---|---|
| GDB | `source sync.py` | `[sync] commands added` |
| WinDbg | `.load sync` then `!sync` | `[sync] sync success, sock 0x...` |
| x64dbg | `!sync` | Connection established message |
| LLDB | `command script import sync` | No error messages |

### Connection Testing

**End-to-End Test Procedure:**
1. Start disassembler plugin (IDA/Ghidra/Binary Ninja)
2. Verify broker and dispatcher are running
3. Connect debugger plugin
4. Check for connection confirmation in both tools
5. Test basic synchronization (step in debugger, verify disassembler updates)

Sources: [README.md:267-285](), [README.md:415-436]()

## Troubleshooting Common Issues

### Configuration Issues

**Python Interpreter Not Found (IDA):**
- Error: `plugin initialization failed: Python interpreter not found`
- Solution: Verify Python installation in paths defined in `rsconfig.py` or modify `PYTHON_PATHS`
- Check: UWP Python installations are explicitly filtered out

**Extension Load Failures (WinDbg):**
- Error: `Win32 error 0n2 "The system cannot find the file specified"`
- Solution: Verify `sync.dll` is in correct WinDbg extension path
- Error: `Win32 error 0n193 "%1 is not a valid Win32 application"`
- Solution: Verify architecture match (x86 vs x64), rename x86 version to `sync32.dll`

### Network Connection Issues

**Port Conflicts:**
- Default port 9100 may conflict with Logitech Updater
- Solution: Use `.sync` configuration file to specify different port:
```ini
[INTERFACE]
host=127.0.0.1
port=9234
```

**Remote Debugging Setup:**
- Configure matching host/port in `.sync` files on both machines
- Ensure firewall allows connections on specified port
- Use real IP addresses, not `0.0.0.0`

### Debugging Configuration

**Enable Debug Logging (IDA):**
Modify `rsconfig.py`:
```python
LOG_LEVEL = logging.DEBUG
LOG_TO_FILE_ENABLE = True
```

Log files are created in `%TMP%` directory with pattern `retsync.%s.err`

Sources: [README.md:286-301](), [README.md:444-473](), [README.md:1089-1099](), [ext_ida/retsync/rsconfig.py:75-90]()

---


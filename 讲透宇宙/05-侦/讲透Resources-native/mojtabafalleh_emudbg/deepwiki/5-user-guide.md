<!-- source: DeepWiki mcp.deepwiki.com · repo mojtabafalleh/emudbg · page 5 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical guidance for using EmuDbg, including installation, command-line usage, configuration options, and operational modes. It covers the end-user perspective of running the emulator and debugger system for reverse engineering Windows executables.

For detailed information about the internal architecture and implementation, see [Core Architecture](#2). For build system setup and development environment configuration, see [Development and Build](#4).

## Overview

EmuDbg is a hybrid emulator-debugger that combines fast instruction emulation with Windows debug API integration. The system operates by launching target executables in debug mode, then selectively emulating CPU instructions while allowing Windows API calls to execute natively through debugger stepping.

### Basic Usage Flow

```mermaid
graph TD
    User["User"] --> CLI["emudbg.exe command"]
    CLI --> Parse["Parse Arguments"]
    Parse --> Target["Launch target.exe"]
    Target --> Debug["CreateProcessW with DEBUG_ONLY_THIS_PROCESS"]
    Debug --> Wait["WaitForDebugEvent loop"]
    Wait --> Event["Debug Event Received"]
    Event --> CPU["CPU emulation"]
    CPU --> Zydis["Disassemble instruction"]
    Zydis --> Emulate["Execute instruction"]
    Emulate --> Continue["ContinueDebugEvent"]
    Continue --> Wait
    
    subgraph "Configuration"
        Config["cpu.hpp flags"]
        Config --> Stealth["Stealth_Mode_ENABLED"]
        Config --> Full["FUll_user_MODE"]
        Config --> Multi["Multithread_the_MultiThread"]
        Config --> Log["LOG_ENABLED"]
    end
    
    CLI --> Config
```

**Sources:** [README.md:1-118]()

## Command Line Interface

The `emudbg.exe` executable accepts the following command-line syntax:

```bash
emudbg.exe <exe_path> [-m target.dll] [-b software|hardware|noexec] [-r rva]
```

### Arguments Reference

| Argument | Required | Description |
|----------|----------|-------------|
| `<exe_path>` | ✅ | Path to the target Windows executable |
| `-m <target.dll>` | ❌ | Wait for specific DLL module to load before setting breakpoints |
| `-b <type>` | ❌ | Breakpoint type: `software` (default), `hardware`, or `noexec` |
| `-r <rva>` | ❌ | Set breakpoint at Relative Virtual Address within target module |

### Usage Examples

#### Basic Execution
```bash
# Default software breakpoints on entry point and TLS callbacks
emudbg.exe C:\Samples\MyApp.exe

# Explicit software breakpoint specification
emudbg.exe C:\Samples\MyApp.exe -b software
```

#### Module-Specific Targeting
```bash
# Wait for DLL load, then set hardware breakpoints
emudbg.exe C:\Samples\MyApp.exe -m target.dll -b hardware

# Hardware breakpoint at specific RVA in loaded module
emudbg.exe C:\Games\MyGame.exe -m target.dll -r 0x12A400 -b hardware
```

#### Memory Protection Mode
```bash
# Use memory protection breakpoints (incompatible with RVA)
emudbg.exe C:\Games\MyGame.exe -m target.dll -b noexec
```

### Breakpoint Types Implementation

```mermaid
graph TD
    BreakpointType["Breakpoint Type Selection"]
    BreakpointType --> Software["software breakpoint"]
    BreakpointType --> Hardware["hardware breakpoint"] 
    BreakpointType --> NoExec["noexec breakpoint"]
    
    Software --> INT3["INT3 instruction insertion"]
    Hardware --> DR["Debug register configuration"]
    NoExec --> VirtualProtect["VirtualProtect memory modification"]
    
    INT3 --> TLS["TLS callback interception"]
    INT3 --> EntryPoint["Entry point interception"]
    DR --> RVA["RVA-specific targeting"]
    VirtualProtect --> Module["Module-wide protection"]
```

**Sources:** [README.md:75-117]()

## Configuration System

EmuDbg behavior is controlled through preprocessor flags defined in the CPU emulation core. These flags must be modified before compilation to change runtime behavior.

### Core Configuration Flags

The primary configuration interface is located in `cpu.hpp` with the following control flags:

| Flag | Default | Purpose |
|------|---------|---------|
| `analyze_ENABLED` | 1 | Enable detailed analysis logging |
| `LOG_ENABLED` | 0 | Enable comprehensive instruction logging |
| `DB_ENABLED` | 0 | Enable real CPU testing mode |
| `Stealth_Mode_ENABLED` | 1 | Enable anti-debugging evasion |
| `FUll_user_MODE` | 1 | Emulate all user-mode DLL instructions |
| `Multithread_the_MultiThread` | 0 | Enable multi-threaded emulation |
| `AUTO_PATCH_HW` | 0 | Auto-patch hardware checks (experimental) |

### Configuration Impact Diagram

```mermaid
graph LR
    subgraph "cpu.hpp Configuration"
        AnalyzeFlag["analyze_ENABLED"]
        LogFlag["LOG_ENABLED"]
        DbFlag["DB_ENABLED"]
        StealthFlag["Stealth_Mode_ENABLED"]
        FullModeFlag["FUll_user_MODE"]
        MultiFlag["Multithread_the_MultiThread"]
        PatchFlag["AUTO_PATCH_HW"]
    end
    
    subgraph "Runtime Behavior"
        Analysis["TEB/PEB Analysis"]
        Logging["Instruction Logging"]
        RealCPU["Hardware CPU Access"]
        AntiDebug["Anti-Debug Evasion"]
        DLLEmulation["DLL Emulation"]
        Threading["Thread Management"]
        Patching["Hardware Patching"]
    end
    
    AnalyzeFlag --> Analysis
    LogFlag --> Logging
    DbFlag --> RealCPU
    StealthFlag --> AntiDebug
    FullModeFlag --> DLLEmulation
    MultiFlag --> Threading
    PatchFlag --> Patching
```

**Sources:** [README.md:39-69]()

## Runtime Modes

### Pure Emulation Mode

Setting all configuration flags to `0` enables pure emulation mode:

```cpp
#define analyze_ENABLED 0
#define LOG_ENABLED 0
#define DB_ENABLED 0
#define Stealth_Mode_ENABLED 0
#define FUll_user_MODE 0
#define Multithread_the_MultiThread 0
#define AUTO_PATCH_HW 0
```

This mode provides basic instruction emulation without additional analysis or logging overhead.

### Analysis Mode

Default configuration with `analyze_ENABLED 1` enables:
- TEB (Thread Environment Block) analysis
- PEB (Process Environment Block) analysis  
- RVA collection and mapping
- KUSER_SHARED_DATA monitoring

### Stealth Mode

`Stealth_Mode_ENABLED 1` activates anti-debugging evasion techniques to avoid detection by anti-analysis mechanisms in target executables.

### Full User Mode

`FUll_user_MODE 1` extends emulation to cover all user-mode DLL instructions rather than just the main executable, providing comprehensive coverage for complex applications.

**Sources:** [README.md:42-69]()

## Execution Model

EmuDbg operates using a hybrid execution model that combines emulation and native execution:

```mermaid
graph TD
    Instruction["Instruction at RIP"]
    Instruction --> Disassemble["Zydis disassembly"]
    Disassemble --> Check["Instruction type check"]
    
    Check --> Regular["Regular instruction"]
    Check --> WinAPI["Windows API call"]
    
    Regular --> Emulate["Direct emulation"]
    WinAPI --> Skip["Debugger stepping"]
    
    Emulate --> UpdateRegs["Update CPU registers"]
    Skip --> NativeExec["Native execution"]
    
    UpdateRegs --> Continue["Continue execution"]
    NativeExec --> Continue
    
    Continue --> NextInstruction["Next instruction"]
    NextInstruction --> Instruction
```

This approach provides the speed benefits of selective emulation while maintaining compatibility with Windows API calls and system interactions.

**Sources:** [README.md:7-24]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 14 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This document provides diagnostic guidance for resolving issues encountered when using decomp2dbg. It covers general troubleshooting methodology, system health verification, and error message interpretation. For detailed solutions to specific problem categories, see:
- Connection failures between debugger and decompiler: [Connection Issues](#14.1)
- Symbol synchronization and mapping problems: [Symbol Problems](#14.2)
- Performance tuning for large binaries: [Performance Optimization](#14.3)

For installation guidance, see [Installation](#2). For architectural details that may help understand failure modes, see [Architecture Overview](#4).

## General Diagnostic Approach

### System Requirements Verification

Before troubleshooting specific issues, verify that your system meets the basic requirements:

| Component | Requirement | Verification Command |
|-----------|------------|---------------------|
| Python | >= 3.6 | `python3 --version` |
| GDB | Any version | `gdb --version` |
| gcc (Linux only) | For native symbol support | `gcc --version` |
| objcopy (Linux only) | Part of binutils | `objcopy --version` |
| Network port | 3662 (default) accessible | `netstat -ln \| grep 3662` |
| Decompiler | IDA >= 7.0, Binja >= 2.4, Ghidra >= 11.3.1, or angr >= 9.0 | Check decompiler version |

**Sources**: [decomp2dbg/clients/gdb/symbol_mapper.py:117-126](), [README.md:20-31]()

### Basic Diagnostic Commands

```bash
# Check connection status and configuration
(gdb) decompiler info

# Verify decompiler command is available
(gdb) help decompiler

# Check if symbols were loaded
(gdb) info functions
(gdb) info variables

# Verify process is running
(gdb) info proc
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

## Common Failure Points

### System Component Diagram

```mermaid
graph TB
    User["User"]
    GDB["GDB Process"]
    D2DScript["d2d.py Client Script"]
    GDBClient["GDBDecompilerClient"]
    SymMapper["SymbolMapper"]
    Network["XML-RPC Network<br/>TCP Port 3662"]
    DecServer["Decompiler Server<br/>IDA/Binja/Ghidra/angr"]
    
    User -->|"1. Start debugger"| GDB
    GDB -->|"2. Source d2d.py"| D2DScript
    D2DScript -->|"3. Initialize"| GDBClient
    GDBClient -->|"4. connect() call"| Network
    Network -->|"5. Establish TCP connection"| DecServer
    DecServer -->|"6. function_headers()<br/>global_vars()"| Network
    Network -->|"7. Return symbol data"| GDBClient
    GDBClient -->|"8. add_native_symbols()"| SymMapper
    
    User -.->|"Failure Point A:<br/>d2d.py not sourced<br/>or sourced before GEF/pwndbg"| D2DScript
    GDBClient -.->|"Failure Point B:<br/>Network unreachable<br/>firewall blocking port<br/>wrong host/port specified"| Network
    DecServer -.->|"Failure Point C:<br/>Server not started<br/>decompiler crashed<br/>wrong binary loaded"| Network
    SymMapper -.->|"Failure Point D:<br/>gcc/objcopy missing<br/>base address unknown<br/>PIE handling failed"| SymMapper
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:19-366](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-261]()

### Troubleshooting Decision Tree

```mermaid
graph TD
    Start["Issue Encountered"]
    
    Start --> Q1{"Can you execute<br/>'decompiler connect'?"}
    
    Q1 -->|"No"| InstallIssue["Installation Problem:<br/>Check .gdbinit configuration<br/>Verify d2d.py sourced after GEF/pwndbg"]
    Q1 -->|"Yes"| Q2{"Does 'decompiler connect'<br/>succeed?"}
    
    Q2 -->|"No - Connection Failed"| ConnectionIssue["See Connection Issues 14.1<br/>Check network, port, server status"]
    Q2 -->|"Yes"| Q3{"Are symbols visible<br/>in GDB?<br/>Try: info functions"}
    
    Q3 -->|"No"| SymbolIssue["See Symbol Problems 14.2<br/>Check gcc/objcopy, base address"]
    Q3 -->|"Yes"| Q4{"Is decompilation<br/>displayed at<br/>breakpoints?"}
    
    Q4 -->|"No"| VarIssue["Check DecompilerPane<br/>Verify breakpoint in correct address range"]
    Q4 -->|"Yes"| Q5{"Is system<br/>slow or hanging?"}
    
    Q5 -->|"Yes"| PerfIssue["See Performance Optimization 14.3<br/>Large binary, too many globals"]
    Q5 -->|"No"| Success["System working correctly"]
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:210-321](), [README.md:71-103]()

## Error Message Reference

### Connection-Related Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"Failed to connect to decompiler!"` | [gdb_client.py:297]() | XML-RPC connection failed | See [14.1](#14.1) |
| `"Connection refused"` | Network layer | Nothing listening on port | Verify server started |
| `"Connection timed out"` | Network layer | Server not responding | Wait for analysis, check firewall |

### Symbol-Related Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"Native symbol support is required to run decomp2dbg, assure you have coreutils installed."` | [gdb_client.py:64]() | gcc or objcopy not available | Install binutils |
| `"Failed to set symbols natively: {e}"` | [gdb_client.py:83]() | Symbol injection failed | Check gcc/objcopy, see [14.2](#14.2) |
| `"Base address of the binary has not been discovered yet, please run the binary and try again."` | [symbol_mapper.py:61]() | Binary not running in GDB | Start/run the binary before connecting |
| `"Native symbol support not supported on this platform."` | [symbol_mapper.py:56]() | Non-Linux platform | Native symbols Linux-only |

### Configuration Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"You must use --base-addr-start and --base-addr-end together"` | [gdb_client.py:283]() | Only one flag provided | Provide both flags for shared libraries |
| `"Your provided base-addr-start must be smaller than your base-addr-end"` | [gdb_client.py:287]() | Invalid address range | Correct address values |
| `"You must provide a decompiler name when using this command!"` | [gdb_client.py:279]() | Missing required argument | Specify decompiler name |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:64-308](), [decomp2dbg/clients/gdb/symbol_mapper.py:55-62]()

## Component Health Checks

### Debugger Side (Client) Verification

```mermaid
graph LR
    subgraph "Client Health Check Steps"
        Step1["Step 1:<br/>Verify .gdbinit"]
        Step2["Step 2:<br/>Check d2d.py loaded"]
        Step3["Step 3:<br/>Verify 'decompiler' command"]
        Step4["Step 4:<br/>Check network connectivity"]
        Step5["Step 5:<br/>Verify gcc and objcopy"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
    end
```

**Verification Commands**:

```bash
# Step 1: Check .gdbinit configuration
cat ~/.gdbinit | grep -i "d2d.py"
# Should show: source ~/.d2d.py (or similar)

# Step 2: Verify command registration
gdb -ex 'help decompiler' -ex quit
# Should show decompiler command help

# Step 3: Test if decompiler command exists
gdb -ex 'decompiler info' -ex quit
# Should execute without "undefined command" error

# Step 4: Test network connectivity
nc -zv localhost 3662
# Should show: Connection to localhost 3662 port [tcp/*] succeeded!

# Step 5: Verify required tools
which gcc
which objcopy
# Both should return paths
```

**Checklist**:
- [ ] `.gdbinit` contains `source` line for `d2d.py` or `~/.d2d.py`
- [ ] `d2d.py` is sourced **after** GEF or pwndbg (if using them)
- [ ] `decompiler` command is available in GDB
- [ ] `gcc` and `objcopy` are in PATH (Linux only)
- [ ] Binary is running in GDB before connecting
- [ ] Port 3662 (or custom port) is reachable

**Sources**: [README.md:44-45](), [README.md:65-69](), [decomp2dbg/clients/gdb/gdb_client.py:323-366]()

### Decompiler Side (Server) Verification

```mermaid
graph TB
    subgraph "Server Startup States"
        NotStarted["Not Started<br/>No server active"]
        Starting["Starting<br/>Analyzing binary<br/>Building caches"]
        Running["Running<br/>Listening on port 3662"]
        Error["Error State<br/>Server failed to start"]
        
        NotStarted -->|"User: Ctrl-Shift-D<br/>or menu selection"| Starting
        Starting -->|"Success<br/>Message: Registered<br/>decompilation server"| Running
        Starting -->|"Failure<br/>Port in use<br/>or analysis error"| Error
        Error -->|"Restart decompiler"| NotStarted
    end
```

**Expected Console Messages**:

```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

**Checklist**:
- [ ] Plugin appears in decompiler's plugin menu
- [ ] Server started with hotkey (Ctrl-Shift-D) or menu option
- [ ] Console shows "Starting XMLRPC server" message
- [ ] Console shows "Registered decompilation server" message
- [ ] Binary loaded in decompiler matches binary in debugger
- [ ] Decompiler has completed initial analysis (progress bar finished)

**Sources**: [README.md:72-79](), [README.md:94-98]()

## Installation Verification

### GDB Script Installation

```bash
# Check .gdbinit contains correct source line
grep -i "d2d.py" ~/.gdbinit

# For GEF/pwndbg users, verify ordering
cat ~/.gdbinit
# Correct order example:
# source ~/gef.py          # GEF must be first
# source ~/.d2d.py         # d2d.py must be after
```

**Common mistake**: Sourcing `d2d.py` **before** GEF or pwndbg. This causes the `decompiler` command to not register correctly.

**Sources**: [README.md:44-45](), [README.md:65-69]()

### Decompiler Plugin Installation

| Decompiler | Plugin Location | Files to Verify |
|-----------|----------------|----------------|
| IDA Pro | `<IDA_DIR>/plugins/` | `d2d_ida.py`, `d2d_ida/` directory with `server.py` |
| Binary Ninja | `<BINJA_DIR>/plugins/` | `d2d_binja.py`, `d2d_binja/` directory |
| Ghidra | `<GHIDRA_DIR>/Extensions/` | `d2d-ghidra-plugin.zip` (must enable in Extensions manager) |
| angr-management | `<ANGR_DIR>/plugins/` | `d2d_angr/` directory |

**Verification**: Each decompiler should show decomp2dbg in its plugin menu after installation.

**Sources**: [README.md:47-69](), [decompilers/d2d_binja/plugin.json:1-28]()

## Connection Establishment Tracing

### Connection Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant DecompilerCommand
    participant GDBDecompilerClient
    participant Network
    participant Server
    
    User->>GDB: decompiler connect ida
    GDB->>DecompilerCommand: invoke()
    DecompilerCommand->>DecompilerCommand: _handle_connect()
    
    Note over DecompilerCommand: Validate arguments<br/>lines 277-293
    
    alt Manual Base Address
        DecompilerCommand->>DecompilerCommand: Set base_addr_start/end<br/>Set base_manually_set = True
    end
    
    DecompilerCommand->>GDBDecompilerClient: connect(name, host, port)
    
    GDBDecompilerClient->>Network: Establish XML-RPC connection
    
    alt Connection Succeeds
        Network->>Server: TCP handshake
        Server-->>Network: Accept connection
        Network-->>GDBDecompilerClient: Connected
        
        GDBDecompilerClient->>Network: function_headers()
        Network->>Server: XML-RPC call
        Server-->>Network: Return function dict
        Network-->>GDBDecompilerClient: Functions received
        
        GDBDecompilerClient->>Network: global_vars()
        Network->>Server: XML-RPC call
        Server-->>Network: Return globals dict
        Network-->>GDBDecompilerClient: Globals received
        
        GDBDecompilerClient->>GDBDecompilerClient: update_symbols()
        GDBDecompilerClient->>GDB: "[+] Connected to decompiler!"
    else Connection Fails
        Network-->>GDBDecompilerClient: Connection error
        GDBDecompilerClient->>GDB: "Failed to connect to decompiler!"
    end
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-308](), [decomp2dbg/clients/gdb/gdb_client.py:49-93](), [decomp2dbg/clients/gdb/gdb_client.py:355-359]()

### Symbol Synchronization Sequence

```mermaid
sequenceDiagram
    participant GDBClient
    participant GDBDecompilerClient
    participant SymbolMapper
    participant GCC
    participant Objcopy
    participant GDB
    
    GDBClient->>GDBDecompilerClient: on_decompiler_connected()
    GDBDecompilerClient->>GDBDecompilerClient: update_symbols()
    
    GDBDecompilerClient->>GDBDecompilerClient: update_function_headers()
    Note over GDBDecompilerClient: Returns cached function_headers
    
    GDBDecompilerClient->>GDBDecompilerClient: update_global_vars()
    Note over GDBDecompilerClient: Returns cached global_vars
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols(syms_to_add)
    
    SymbolMapper->>SymbolMapper: check_native_symbol_support()
    SymbolMapper->>GCC: which("gcc")
    GCC-->>SymbolMapper: Path or FileNotFoundError
    SymbolMapper->>Objcopy: which("objcopy")
    Objcopy-->>SymbolMapper: Path or FileNotFoundError
    
    alt Tools Available
        SymbolMapper->>SymbolMapper: _construct_small_elf()
        SymbolMapper->>GCC: Compile minimal ELF
        GCC-->>SymbolMapper: /tmp/xyz.debug
        
        loop For each symbol batch
            SymbolMapper->>Objcopy: Add symbols to ELF
            Objcopy-->>SymbolMapper: Modified ELF
            SymbolMapper->>SymbolMapper: _force_update_sym_sizes()
            SymbolMapper->>GDB: add-symbol-file /tmp/xyz.debug
        end
        
        SymbolMapper-->>GDBDecompilerClient: Success
    else Tools Missing
        SymbolMapper-->>GDBDecompilerClient: Error: "Native symbol support not supported"
    end
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-260]()

## Network Debugging

### Testing Server Availability

```bash
# Check if server is listening on port 3662
netstat -an | grep 3662
# Should show: tcp 0 0 127.0.0.1:3662 0.0.0.0:* LISTEN

# Test TCP connection
nc -zv localhost 3662
# Should show: Connection to localhost 3662 port [tcp/*] succeeded!

# Monitor XML-RPC traffic (requires root)
sudo tcpdump -i lo -A port 3662

# Test from remote machine (if using --host)
nc -zv <remote_host> 3662
```

### Firewall Configuration

If connecting to a remote decompiler:

```bash
# Linux: Allow inbound on port 3662
sudo ufw allow 3662/tcp

# Check firewall status
sudo ufw status
```

**Note**: Port 3662 is the default. If using a custom port with `--port`, adjust firewall rules accordingly.

**Sources**: [README.md:43-44](), [README.md:86-90]()

## Known Limitations and Workarounds

| Limitation | Impact | Workaround |
|-----------|--------|-----------|
| Single decompiler connection only | Cannot debug main binary and shared library simultaneously | Disconnect current decompiler before connecting to another. See [11.4](#11.4) |
| Native symbols Linux-only | Symbol mapping not available on macOS/Windows | Use Linux or WSL for full functionality |
| Initial connection delay (up to 30s) | Appears hung on first connect | Wait patiently, especially for binaries with many globals |
| d2d.py must be sourced after GEF/pwndbg | `decompiler` command not available | Edit `.gdbinit` to correct source order |
| PIE binaries require running process | Base address unknown until runtime | Run binary (`r` command) before connecting |
| Shared libraries need manual base address | Automatic base address only for main binary | Use `--base-addr-start` and `--base-addr-end` flags. See [11.2](#11.2) |

**Sources**: [README.md:44-45](), [README.md:94](), [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:282-292](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

## Quick Reference Commands

```bash
# Connection management
decompiler connect <name> [--host HOST] [--port PORT]
decompiler connect <name> --base-addr-start 0xABCD --base-addr-end 0xEF00
decompiler disconnect <name>
decompiler info

# Symbol verification
info functions          # List all functions (including synced symbols)
info variables          # List all global variables
info symbol <address>   # Lookup symbol at address

# Address and memory information
info proc mappings      # Show memory layout
x/i $pc                 # Examine instruction at program counter

# GEF-specific (if using GEF)
vmmap                   # Show virtual memory layout
checksec                # Security properties of binary
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:238-268](), [README.md:81-152]()

## Getting Further Help

If these troubleshooting steps don't resolve your issue:

1. **Check GitHub Issues**: [https://github.com/mahaloz/decomp2dbg/issues](https://github.com/mahaloz/decomp2dbg/issues)
   - Search for similar problems
   - Create new issue with full error messages and system info

2. **Join BinSync Discord**: Interactive community support
   - Link available in README.md
   - Active developers and users

3. **Watch Tutorial Video**: [CactusCon 2023 talk](https://youtu.be/-J8fGMt6UmE?t=22442)
   - Demonstrates remote debugging workflow
   - Shows correct usage patterns

4. **Consult Specific Troubleshooting Sections**:
   - [Connection Issues](#14.1) - Server connectivity, network problems
   - [Symbol Problems](#14.2) - Native symbol support, mapping failures
   - [Performance Optimization](#14.3) - Large binaries, caching issues

**Sources**: [README.md:13-18]()

---


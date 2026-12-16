<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 3 Quick Start Guide · fetched 2026-11-16 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



This guide provides a step-by-step walkthrough of a typical debugging session using decomp2dbg. It covers the basic workflow from starting a decompiler server to actively debugging with synchronized symbols and decompilation context.

**Scope**: This guide assumes you have already completed installation (see [Installation](#2)). For detailed architecture information, see [Architecture Overview](#4). For debugger-specific integration details, see [GDB Client Implementation](#5).

**Prerequisites**:
- decomp2dbg installed via pip
- Decompiler plugin installed (IDA Pro, Binary Ninja, Ghidra, or angr-management)
- GDB client script sourced in `~/.gdbinit`
- Binary loaded in both decompiler and debugger

## Typical Workflow

The decomp2dbg workflow follows a client-server model where the decompiler acts as the server and the debugger acts as the client. Here's the high-level sequence:

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as "Decompiler<br/>(Server)"
    participant GDB as "GDB<br/>(Client)"
    participant Binary as "Target Binary"
    
    User->>Decompiler: 1. Load binary and analyze
    User->>Decompiler: 2. Start server (Ctrl-Shift-D)
    Decompiler-->>Decompiler: Listen on port 3662
    
    User->>GDB: 3. Start debugging session
    User->>GDB: decompiler connect ida
    GDB->>Decompiler: XML-RPC connection
    Decompiler-->>GDB: function_headers()
    Decompiler-->>GDB: global_vars()
    GDB-->>GDB: Inject symbols via SymbolMapper
    GDB-->>User: "[+] Connected to decompiler!"
    
    User->>GDB: b main
    Note over GDB: Symbol 'main' now recognized
    User->>GDB: run
    Binary-->>GDB: Breakpoint hit
    GDB->>Decompiler: decompile(addr)
    Decompiler-->>GDB: Decompiled code + current line
    GDB->>Decompiler: function_data(addr)
    Decompiler-->>GDB: Stack vars + register vars
    GDB-->>GDB: Map to convenience vars ($v1, $a1, etc)
    GDB-->>User: Display decompilation pane
```

**Sources**: [README.md:71-103](), [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

## Step 1: Start the Decompiler Server

In your decompiler, start the decomp2dbg server after the binary has finished its initial analysis.

### IDA Pro
1. Press **Ctrl-Shift-D** or navigate to **Edit → Plugins → Decomp2DBG: configure**
2. In the dialog, configure:
   - **Host**: `localhost` (default)
   - **Port**: `3662` (default)
3. Click **OK**

Expected output in IDA's console:
```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

### Binary Ninja
1. Press **Ctrl-Shift-D** or navigate to **Plugins → decomp2dbg: configure**
2. Configure host and port (same defaults as IDA)
3. Click **Start Server**

### Ghidra
1. Navigate to **Tools → decomp2dbg**
2. Configure and start the server

### angr-management
1. Navigate to **Plugins → decomp2dbg**
2. Configure and start the server

**Note**: The server must be running before attempting to connect from GDB. You can verify the server is running by checking the console output in your decompiler.

**Sources**: [README.md:72-79](), [decompilers/d2d_ida/d2d_ida/plugin.py:71-159]()

For more details, see [Starting the Decompiler Server](#3.1).

## Step 2: Connect from GDB

In your GDB session with the same binary loaded, establish a connection to the decompiler:

```bash
# Basic connection (local decompiler)
decompiler connect ida

# Remote decompiler
decompiler connect ida --host 10.211.55.2 --port 3662

# Shared library debugging (manual base address)
decompiler connect ida --base-addr-start 0x7ffff7452000 --base-addr-end 0x7ffff766d000
```

### Connection Process

```mermaid
graph LR
    Connect["decompiler connect ida"]
    Validate["Validate<br/>Arguments"]
    SetBase["Set Base<br/>Address"]
    EstablishConn["Establish<br/>XML-RPC<br/>Connection"]
    FetchSyms["Fetch Symbols"]
    InjectSyms["Inject via<br/>SymbolMapper"]
    RegisterPane["Register<br/>DecompilerPane"]
    Success["Connection<br/>Complete"]
    
    Connect --> Validate
    Validate --> SetBase
    SetBase --> EstablishConn
    EstablishConn --> FetchSyms
    FetchSyms --> InjectSyms
    InjectSyms --> RegisterPane
    RegisterPane --> Success
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-300](), [decomp2dbg/clients/gdb/gdb_client.py:355-359]()

### First Connection Timing

The initial connection can take **10-30 seconds** depending on:
- Number of functions in the binary
- Number of global variables
- Network latency (if remote)

During this time, the client is:
1. Fetching all function headers via `function_headers()` RPC call
2. Fetching all global variables via `global_vars()` RPC call
3. Generating temporary ELF files with symbols
4. Injecting symbols into GDB's native symbol table

Expected output on success:
```bash
[+] Connected to decompiler!
```

**Sources**: [README.md:94-98](), [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

For more details, see [Connecting from GDB](#3.2).

## Step 3: Use Synchronized Symbols

Once connected, decompiler symbols are available as native GDB symbols.

### Function Names

All functions from the decompiler are now available:

```bash
# Set breakpoint on decompiler function name
(gdb) b sub_46340
Breakpoint 1 at 0x46340

# Examine function instructions
(gdb) x/10i sub_46340
   0x46340 <sub_46340>:    push   rbp
   0x46341 <sub_46340+1>:  mov    rbp,rsp
   ...

# Disassemble function
(gdb) disas sub_46340
```

### Global Variables

Global variables are accessible by name:

```bash
# Print global variable value
(gdb) p dword_267A2C
$1 = 0x1234

# Examine memory at global variable
(gdb) x/4wx dword_267A2C
0x267a2c:    0x1234  0x5678  0x9abc  0xdef0

# Examine as string (if applicable)
(gdb) x/s g_config_path
0x267a30:    "/etc/config.ini"
```

### Local Variables (Stack and Register)

Local variables are mapped to GDB convenience variables:

```bash
# Print register variable (function argument)
(gdb) p $a1
$2 = 0x7fffffffe100

# Print stack variable (shows address)
(gdb) p $v4
$3 = 0x7fffffffe0d0

# Dereference stack variable to see value
(gdb) x $v4
0x7fffffffe0d0:    0x00000042

# Cast and print
(gdb) p *(int*)$v4
$4 = 66
```

### Variable Naming Convention

| Variable Type | Naming Pattern | Example | Scope |
|--------------|----------------|---------|-------|
| Function arguments | `$a1`, `$a2`, `$a3`, ... | `$a1` = first arg | Current function |
| Register variables | `$reg_<name>` | `$reg_rax` | Current function |
| Stack variables | `$v1`, `$v2`, `$v3`, ... | `$v4` = 4th stack var | Current function |

**Important**: Stack and register variables are only valid within their function scope. When execution leaves the function, these convenience variables may be remapped or invalidated.

**Sources**: [README.md:108-140](), [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

For more details, see [Using Synced Symbols](#3.3).

## Step 4: View Decompilation Context

On each breakpoint or step event, decomp2dbg automatically displays the decompiled function with the current execution line highlighted.

### Decompilation Pane Display

```mermaid
graph TB
    BreakEvent["Breakpoint/Step<br/>Event Triggered"]
    GetPC["Get Program<br/>Counter"]
    CheckRange["Check if PC in<br/>Base Address Range"]
    RebaseAddr["Rebase Address<br/>(if PIE)"]
    FetchDecomp["decompile(addr)<br/>RPC Call"]
    FetchVars["function_data(addr)<br/>RPC Call"]
    MapVars["Map Stack/Reg Vars<br/>to Convenience Vars"]
    Display["Display Decompilation<br/>with Highlighted Line"]
    
    BreakEvent --> GetPC
    GetPC --> CheckRange
    CheckRange -->|In Range| RebaseAddr
    CheckRange -->|Out of Range| Skip["Skip Display"]
    RebaseAddr --> FetchDecomp
    FetchDecomp --> FetchVars
    FetchVars --> MapVars
    MapVars --> Display
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:337-341](), [README.md:104-106]()

### Example Decompilation Output

When you hit a breakpoint, you'll see:
```c
════════════════════════════════ Decompilation at 0x46340 ════════════════════════════════
int sub_46340(char *a1, int a2)
{
  int v3;
  char *v4;
  
  v4 = a1;
→ v3 = strlen(v4);          // ← Current execution line
  if ( v3 > 10 )
    return process_long_string(v4);
  return process_short_string(v4);
}
═══════════════════════════════════════════════════════════════════════════════════════════
```

The arrow (`→`) indicates the current line of execution corresponding to the program counter.

## Step 5: Debug with Context

Now you can debug with full decompilation context:

```bash
# Run to main with decompiler symbols
(gdb) b main
Breakpoint 1 at 0x1189

(gdb) run
# Decompilation pane shows main() with current line

# Step through with live decompilation updates
(gdb) n
# Decompilation updates to show new line

# Access local variables by name
(gdb) p $v4
$1 = 0x7fffffffe0d0

(gdb) p *(char**)$v4
$2 = 0x555555556004 "/bin/bash"

# Set breakpoints on decompiler functions
(gdb) b sub_123456
Breakpoint 2 at 0x123456

(gdb) c
# Execution continues to next breakpoint
# Decompilation automatically switches to sub_123456
```

## Common Commands Reference

| Command | Description | Example |
|---------|-------------|---------|
| `decompiler connect <name>` | Connect to decompiler server | `decompiler connect ida` |
| `decompiler connect <name> --host <ip>` | Connect to remote decompiler | `decompiler connect ida --host 192.168.1.10` |
| `decompiler disconnect <name>` | Disconnect from decompiler | `decompiler disconnect ida` |
| `decompiler info` | Show connection information | `decompiler info` |
| `b <function_name>` | Set breakpoint on decompiler function | `b sub_46340` |
| `p <global_var>` | Print global variable | `p dword_267A2C` |
| `p $<local_var>` | Print local variable | `p $v4` |
| `x $<local_var>` | Examine memory at local variable | `x $v4` |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:238-269]()

## Troubleshooting Quick Tips

| Issue | Solution |
|-------|----------|
| Connection fails | Verify decompiler server is running and port 3662 is not blocked |
| Symbols not appearing | Wait 30 seconds for initial sync to complete |
| "No decompilation" message | Ensure PC is within binary's address range |
| Stack variables incorrect | Use `x $var` to dereference, don't print directly |
| Multiple decompilers | Only one decompiler can be connected at a time |

For detailed troubleshooting, see [Troubleshooting](#14).

## Next Steps

- **[Starting the Decompiler Server](#3.1)**: Detailed server configuration for each decompiler
- **[Connecting from GDB](#3.2)**: Advanced connection options and validation
- **[Using Synced Symbols](#3.3)**: Comprehensive guide to symbol types and usage patterns
- **[Remote Debugging](#11.1)**: Debugging remote targets and cross-architecture scenarios
- **[Shared Library Debugging](#11.2)**: Using `--base-addr-start/end` for library debugging

**Sources**: [README.md:71-163](), [decomp2dbg/__init__.py:1-8]()

---


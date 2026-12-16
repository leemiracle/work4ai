<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 11 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This page covers advanced usage scenarios and edge cases for decomp2dbg that go beyond the basic connection and debugging workflow. Topics include remote debugging setups, debugging shared libraries with custom base addresses, detailed mechanics of variable mapping, and limitations regarding multiple concurrent decompiler connections.

For basic connection and initial setup, see [Quick Start Guide](#3). For architectural details about how symbols flow between decompiler and debugger, see [Symbol Synchronization](#4.3) and [Native Symbol Support](#5.2).

---

## Remote Debugging

decomp2dbg supports connecting to a decompiler server running on a different machine, enabling scenarios such as debugging on a VM while running the decompiler on the host, or analyzing remote targets.

### Network Configuration

When connecting to a remote decompiler, specify the host and port explicitly:

```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

The default port is 3662 for all decompilers. The host can be any network-reachable address (IP or hostname).

**Sources:** [README.md:86-89](), [decomp2dbg/clients/gdb/gdb_client.py:256-260]()

### Connection Flow for Remote Debugging

```mermaid
sequenceDiagram
    participant GDB as "GDB (Local Machine)"
    participant Client as "GDBDecompilerClient"
    participant Network as "Network (TCP)"
    participant Server as "Decompiler Server<br/>(Remote Machine)"
    
    GDB->>Client: decompiler connect ida --host 10.211.55.2
    Client->>Network: Connect to 10.211.55.2:3662
    Network->>Server: Establish TCP connection
    Server-->>Client: Connection established
    
    Client->>Network: binary_path()
    Network->>Server: Request binary path
    Server-->>Client: /path/on/remote/machine/binary
    
    Note over Client: Detect remote debugging via is_remote_debug()
    
    Client->>Client: find_text_segment_base_addr(is_remote=True)
    Note over Client: Uses local memory map for base address
    
    Client->>Network: function_headers()
    Network->>Server: Request all functions
    Server-->>Client: {addr: {name, size}, ...}
    
    Client->>Client: add_native_symbols()
    Note over Client: Symbols added to local GDB
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:343-357]()

### Remote vs Local Base Address Detection

The system differentiates between local and remote debugging when determining the text segment base address:

- **Local debugging:** Reads the base address from the local process memory map
- **Remote debugging:** Still reads from the local process, but the binary may have a different path

The `is_remote_debug()` utility function detects remote debugging sessions, and this information is passed to `find_text_segment_base_addr()`:

```python
# From gdb_client.py
if self.base_addr_start is None:
    self.base_addr_start = self.find_text_segment_base_addr(is_remote=is_remote_debug())
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:356-357](), [decomp2dbg/clients/gdb/utils.py]() (referenced)

### Network Security Considerations

The XML-RPC protocol used by decomp2dbg is unencrypted and unauthenticated. When connecting across networks:

| Consideration | Recommendation |
|--------------|----------------|
| **Firewall** | Allow inbound connections on port 3662 (or custom port) |
| **Network Security** | Use only on trusted networks or within SSH tunnels |
| **Exposure** | Do not expose decompiler servers directly to the internet |
| **SSH Tunneling** | For untrusted networks, tunnel the connection through SSH |

Example SSH tunnel command:
```bash
ssh -L 3662:localhost:3662 user@remote-machine
# Then connect to localhost:3662 from GDB
```

**Sources:** [README.md:43]()

---

## Shared Library Debugging

When debugging shared libraries or any code that is not part of the main binary, manual base address configuration is required because the decompiler's addresses do not match the runtime addresses.

### The Base Address Problem

Shared libraries are loaded at runtime by the dynamic linker at addresses determined by ASLR. The decompiler analyzes the library file with its default base address (typically 0x0 for libraries), but at runtime the library exists at a completely different address range in memory.

```mermaid
graph LR
    subgraph "Decompiler View"
        D1["Library .text<br/>Base: 0x0000"]
        D2["function_a<br/>0x1000"]
        D3["function_b<br/>0x2000"]
    end
    
    subgraph "Runtime Memory"
        R1["Library .text<br/>Base: 0x7ffff7452000"]
        R2["function_a<br/>0x7ffff7453000"]
        R3["function_b<br/>0x7ffff7454000"]
    end
    
    D1 -.->|"Address Translation<br/>Required"| R1
    D2 -.->|"+0x7ffff7452000"| R2
    D3 -.->|"+0x7ffff7452000"| R3
```

**Sources:** [README.md:143-152]()

### Using --base-addr-start and --base-addr-end

To debug a shared library, you must provide both the start and end addresses of the library's memory region:

```bash
decompiler connect ida --base-addr-start 0x00007ffff7452000 --base-addr-end 0x00007ffff766d000
```

Both parameters are mandatory and validated:

| Validation | Behavior |
|-----------|----------|
| Only `--base-addr-start` provided | Error: must use both together |
| Only `--base-addr-end` provided | Error: must use both together |
| Start > End | Error: start must be smaller than end |
| Both provided correctly | Sets `base_manually_set = True` |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:262-292]()

### Finding Library Address Range

Use debugger memory mapping commands to locate the library's address range. With GEF or pwndbg:

```bash
gef> vmmap
# Look for your library name in the output
0x00007ffff7452000 0x00007ffff766d000 0x0000000000000000 r-x /lib/x86_64-linux-gnu/libc.so.6
```

The first two columns are your `--base-addr-start` and `--base-addr-end` values.

**Sources:** [README.md:152]()

### Address Rebasing Implementation

Once manual base addresses are set, all address translation uses the `rebase_addr()` method:

```mermaid
graph TB
    Input["Decompiler Address<br/>(from server)"]
    
    Check{"is_pie OR<br/>base_manually_set?"}
    
    Up["up = False:<br/>Runtime → Decompiler<br/>addr - text_base_addr"]
    
    Down["up = True:<br/>Decompiler → Runtime<br/>addr + text_base_addr"]
    
    NoRebase["Return addr<br/>unchanged"]
    
    Input --> Check
    Check -->|Yes| Direction{Direction?}
    Check -->|No| NoRebase
    
    Direction -->|"up=False"| Up
    Direction -->|"up=True"| Down
```

The `rebase_addr()` method handles bidirectional translation:
- **up=False** (default): Converts runtime addresses to decompiler addresses before API calls
- **up=True**: Converts decompiler addresses to runtime addresses after receiving data

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:39-47]()

### Current Limitations

| Limitation | Reason |
|-----------|--------|
| Only 1 decompiler connected at a time | Client maintains single base address mapping |
| Decompilation only shown in range | `DecompilerPane` checks if PC is within base_addr_start/end |
| Must disconnect to switch libraries | Requires clearing previous base address configuration |

To switch to a different library:
```bash
decompiler disconnect
# Then reconnect with new base addresses
decompiler connect ida --base-addr-start <new_start> --base-addr-end <new_end>
```

**Sources:** [README.md:144](), [decomp2dbg/clients/gdb/gdb_client.py:330-332]()

---

## Variable Mapping Details

decomp2dbg maps decompiler variables (register variables and stack variables) to GDB convenience variables, enabling inspection and manipulation of local variables using their decompiler-assigned names.

### Variable Mapping Architecture

```mermaid
graph TB
    Server["Decompiler Server<br/>function_data(addr)"]
    
    Response["{<br/>reg_vars: [...],<br/>stack_vars: [...]<br/>}"]
    
    Client["GDBDecompilerClient<br/>update_function_data()"]
    
    RegProc["Register Variable Processing"]
    StackProc["Stack Variable Processing"]
    
    RegExpr["Generate Expression:<br/>(type_t)($reg_name)"]
    StackExpr["Generate Expression:<br/>(type_t*)($sp + offset)"]
    
    GDBSet["gdb.execute<br/>'set $var_name = expr'"]
    
    Fallback["Fallback:<br/>Remove type casting"]
    
    Server --> Response
    Response --> Client
    Client --> RegProc
    Client --> StackProc
    
    RegProc --> RegExpr
    StackProc --> StackExpr
    
    RegExpr --> GDBSet
    StackExpr --> GDBSet
    
    GDBSet -->|"Type unknown<br/>exception"| Fallback
    Fallback --> GDBSet
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

### Register Variable Mapping

Register variables are mapped directly to GDB convenience variables with their register contents cast to the appropriate type:

```python
# Example from the implementation
for var in reg_vars:
    name = var["name"]                    # e.g., "a1", "v4"
    type_str = self._clean_type_str(var['type'])  # e.g., "int", "char*"
    reg_name = var['reg_name']            # e.g., "rdi", "rax"
    
    expr = f"""(({type_str}) (${reg_name}))"""
    gdb.execute(f"set ${name} = {expr}")
```

The mapping attempts to cast to the decompiler-provided type first. If the type is unknown to GDB, it falls back to the raw register value:

| Stage | Expression | Purpose |
|-------|-----------|---------|
| Primary | `set $a1 = ((int) ($rdi))` | Typed access to register |
| Fallback | `set $a1 = ($rdi)` | Raw register value if type unknown |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:141-157]()

### Stack Variable Mapping

Stack variables are more complex because they require calculating addresses relative to stack pointers or frame pointers. The system supports two approaches:

#### Stack Pointer Based (Preferred)

When the decompiler provides `from_sp` (offset from stack pointer):

```python
from_sp: int = int(from_sp_str, 0)
gdb.execute(f"set ${var_name} = ({type_str}*) ($sp + {from_sp})")
```

The convenience variable holds the **address** of the stack variable, not its value:

```bash
# To see the address:
p $v4
# Output: $1 = (int *) 0x7fffffffe120

# To see the value (dereference):
x $v4
# Output: 0x7fffffffe120: 0x00000042
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:159-182]()

#### Frame Pointer Based (Fallback)

When only `from_frame` is available, the system attempts to extract the frame address:

```mermaid
sequenceDiagram
    participant Client as "GDBDecompilerClient"
    participant GDB as "GDB"
    participant Parser as "Frame Parser"
    
    Client->>GDB: info frame
    GDB-->>Client: "Stack level 0, frame at 0x7fffffffe130:..."
    Client->>Parser: Extract frame address via regex
    Parser-->>Client: frame_addr = 0x7fffffffe130
    Note over Client: GDB returns one ptr past retaddr
    Client->>Client: Adjust: frame_addr - ptr_size()
    Client->>GDB: set $var = (type*)(frame_addr - from_frame)
```

The frame-based approach is less reliable because:
- Frame address may not be available at binary entrypoint (returns 0)
- Requires parsing text output from `info frame`
- GDB's frame address is one pointer past the return address

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:111-134](), [decomp2dbg/clients/gdb/gdb_client.py:183-203]()

### Type String Cleaning

Before using decompiler type strings in GDB expressions, they are normalized:

| Original Type | Cleaned Type | Transformation |
|--------------|--------------|----------------|
| `__int64` | `int64_t` | Remove `__` prefix, add `_t` suffix |
| `__int32[10]` | `int32_t[10]` | Handle arrays specially |
| `unsigned int` | `uint` | Abbreviate `unsigned` to `u` |

```python
def _clean_type_str(self, type_str):
    if "__" in type_str:
        type_str = type_str.replace("__", "")
        idx = type_str.find("[")
        if idx != -1:
            type_str = type_str[:idx] + "_t" + type_str[idx:]
        else:
            type_str += "_t"
    type_str = type_str.replace("unsigned ", "u")
    return type_str
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-105]()

### Variable Lifetime and Scope

Variable mappings are **function-scoped**:

```mermaid
stateDiagram-v2
    [*] --> FunctionEntry: Breakpoint in function_a
    FunctionEntry --> VariablesMapped: update_function_data()
    VariablesMapped --> VariablesActive: $v4, $a1 available
    VariablesActive --> FunctionExit: step out or continue
    FunctionExit --> VariablesRemapped: Different function
    VariablesRemapped --> [*]: $v4 may now be different variable
```

When execution leaves a function:
- Convenience variables may be unmapped
- Or remapped to variables in the new function
- No guarantee of persistence across function boundaries

**Sources:** [README.md:139-140]()

### Error Handling

The implementation uses a two-stage fallback strategy for both register and stack variables:

```python
try:
    gdb.execute(f"set ${name} = {typed_expr}")
    type_unknown = False
except Exception:
    type_unknown = True

if type_unknown:
    try:
        gdb.execute(f"set ${name} = {untyped_expr}")
    except Exception:
        continue  # Skip this variable entirely
```

This ensures:
1. Type information is used when possible
2. Variables are still accessible even if types fail
3. Fatal errors don't crash the debugging session

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:148-157](), [decomp2dbg/clients/gdb/gdb_client.py:174-182]()

---

## Multiple Decompiler Connections

Currently, decomp2dbg supports only **one active decompiler connection at a time**. This is a fundamental architectural limitation with specific workarounds.

### Current Architecture Limitation

```mermaid
graph TB
    subgraph "GDBClient (Singleton)"
        Client[GDBClient]
        DecClient[GDBDecompilerClient]
        SymMapper[SymbolMapper]
        
        Client --> DecClient
        Client --> SymMapper
    end
    
    subgraph "State Variables"
        Name["self.name<br/>(single value)"]
        BaseStart["self.base_addr_start<br/>(single value)"]
        BaseEnd["self.base_addr_end<br/>(single value)"]
    end
    
    subgraph "Servers"
        IDA[IDA Server<br/>Port 3662]
        Ghidra[Ghidra Server<br/>Port 3662]
        Binja[Binja Server<br/>Port 3662]
    end
    
    Client --> Name
    Client --> BaseStart
    Client --> BaseEnd
    
    DecClient -.->|"Can only connect<br/>to one at a time"| IDA
    DecClient -.->|"Not simultaneous"| Ghidra
    DecClient -.->|"Not simultaneous"| Binja
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:323-333]()

### Why Only One Connection?

The limitation stems from several design choices:

| Component | Constraint | Reason |
|-----------|-----------|--------|
| `GDBClient.name` | Single value | Tracks connected decompiler name |
| `base_addr_start/end` | Single value | Cannot maintain multiple address spaces |
| `SymbolMapper` | Single symbol table | GDB's symbol table is global, not per-decompiler |
| `DecompilerPane` | Single pane | Only displays one decompilation context at a time |

Allowing multiple decompilers would require:
- Maintaining separate symbol namespaces (not supported by GDB)
- Managing multiple base address mappings
- Disambiguating which decompiler's symbols/decompilation to use

**Sources:** [README.md:144](), [decomp2dbg/clients/gdb/gdb_client.py:329-332]()

### Disconnection Cleanup

When disconnecting, the system performs cleanup:

```python
def on_decompiler_disconnected(self, decompiler_name):
    self.deregister_decompiler_context_pane(decompiler_name)
    self.name = None
    self.base_addr_start = None
    self.base_addr_end = None
```

This reset allows connecting to a different decompiler:

1. **Deregisters stop event handler:** Prevents decompilation pane from displaying
2. **Clears name:** Allows new connection
3. **Resets base addresses:** Clears address translation state

However, symbols already loaded into GDB persist until:
- GDB is restarted, or
- `remove-symbol-file` is explicitly called

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:361-365]()

### Workflow for Switching Decompilers

To switch between decompilers:

```bash
# Currently connected to IDA
gef> decompiler info
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: None

# Disconnect from IDA
gef> decompiler disconnect ida
[+] Disconnected decompiler!

# Connect to Ghidra
gef> decompiler connect ghidra --port 3662
[+] Connected to decompiler!
```

**Note:** Symbol conflicts may occur if both decompilers used different names for the same function. GDB will use the most recently loaded symbol definition.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:302-308](), [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

### Server Port Considerations

While only one decompiler can be connected from the debugger, you can have multiple decompiler servers running simultaneously on different machines or different ports:

```bash
# IDA running on port 3662
# Ghidra running on port 3663
# Binary Ninja running on port 3664

# Connect to whichever one you need:
decompiler connect ida --port 3662
# Later, disconnect and switch:
decompiler disconnect ida
decompiler connect ghidra --port 3663
```

This is useful for comparing decompiler outputs by switching between them, though not simultaneously.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:256-260]()

---


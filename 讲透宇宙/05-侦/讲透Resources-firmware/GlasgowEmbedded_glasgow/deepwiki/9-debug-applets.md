<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 9 Debug Applets · fetched 2026-11-16 -->

# Debug Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)

</details>



Debug applets provide processor debugging capabilities for ARM, MIPS, and ARC architectures via hardware debug interfaces (JTAG, SWD, EJTAG). These applets implement GDB Remote Serial Protocol servers, allowing standard debuggers like GDB to connect to and control target processors through Glasgow.

## Overview

Glasgow's debug applets bridge hardware debug interfaces (JTAG/SWD) with software debug protocols (GDB Remote), enabling:

- **Processor Control**: Halt, continue, single-step execution
- **Register Access**: Read/write CPU and coprocessor registers
- **Memory Operations**: Read/write physical and virtual memory
- **Breakpoint Management**: Hardware instruction/data breakpoints and software breakpoints
- **GDB Integration**: Full GDB Remote Serial Protocol implementation for native debugger support

Each debug applet consists of:
1. Low-level hardware interface (JTAG/SWD communication)
2. Debug architecture implementation (ARM CoreSight, MIPS EJTAG, ARC JTAG)
3. GDB Remote Protocol server
4. Processor-specific control logic

## Architecture

**Debug Applet Layering**

```mermaid
graph TD
    GDBClient["GDB Client"]
    GDBRemote["GDBRemote Abstract Base<br/>protocol/gdb_remote.py"]
    DebugApplet["Debug Applet<br/>DebugARCApplet<br/>DebugMIPSApplet"]
    DebugInterface["Debug Interface<br/>ARCDebugInterface<br/>EJTAGDebugInterface"]
    JTAGProbe["JTAG Probe<br/>JTAGProbeInterface<br/>BaseJTAGProbeInterface"]
    JTAGGateware["JTAG Gateware<br/>Controller<br/>JTAGProbeDriver"]
    Target["Target Processor<br/>ARC/MIPS/ARM"]
    
    GDBClient -->|"GDB Protocol<br/>TCP/Unix Socket"| GDBRemote
    GDBRemote -->|"target_*() methods"| DebugInterface
    DebugApplet -->|"contains"| DebugInterface
    DebugInterface -->|"JTAG commands"| JTAGProbe
    JTAGProbe -->|"USB pipes"| JTAGGateware
    JTAGGateware -->|"TCK/TMS/TDI/TDO"| Target
```

Debug applets inherit from `JTAGProbeApplet` to access JTAG hardware, then layer processor-specific debug logic and GDB protocol handling on top. The `GDBRemote` abstract base class defines the interface between GDB clients and target implementations.

Sources: [software/glasgow/applet/debug/arc/__init__.py:1-172](), [software/glasgow/applet/debug/mips/__init__.py:1-50](), [software/glasgow/applet/interface/jtag_probe/__init__.py:1-100]()

## Debug ARC Applet

The `DebugARCApplet` provides debugging support for ARC processors via JTAG. It uses the ARC JTAG interface to access processor memory, core registers, and auxiliary registers.

**ARC Debug Interface Components**

```mermaid
graph TD
    DebugARCApplet["DebugARCApplet<br/>applet/debug/arc"]
    ARCDebugInterface["ARCDebugInterface"]
    JTAGProbeInterface["JTAGProbeInterface<br/>TAP operations"]
    
    identify["identify()<br/>Read IDCODE"]
    read["read(address, space)<br/>memory/core/aux"]
    write["write(address, data, space)<br/>memory/core/aux"]
    is_halted["is_halted()"]
    force_halt["force_halt()"]
    set_halted["set_halted(halted)"]
    
    wait_txn["_wait_txn()<br/>Poll DR_STATUS"]
    
    DebugARCApplet -->|"creates"| ARCDebugInterface
    ARCDebugInterface -->|"uses"| JTAGProbeInterface
    ARCDebugInterface --> identify
    ARCDebugInterface --> read
    ARCDebugInterface --> write
    ARCDebugInterface --> is_halted
    ARCDebugInterface --> force_halt
    ARCDebugInterface --> set_halted
    read --> wait_txn
    write --> wait_txn
```

The ARC debug interface performs transactions by:
1. Writing address to `IR_ADDRESS` / `DR_ADDRESS`
2. Writing command to `IR_TXN_COMMAND` / `DR_TXN_COMMAND`
3. Pulsing TCK in Run-Test/Idle state (required by ARC JTAG)
4. Polling `IR_STATUS` / `DR_STATUS` until `RD` bit is set
5. Reading data from `IR_DATA` / `DR_DATA`

ARC JTAG requires that all transactions are initiated by a TCK pulse in Run-Test/Idle state.

Sources: [software/glasgow/applet/debug/arc/__init__.py:1-172]()

## Debug MIPS Applet

The `DebugMIPSApplet` implements MIPS EJTAG debugging with full GDB server support. It uses the PrAcc (Processor Access) mechanism to execute code on the target processor while halted.

**MIPS EJTAG Debug Architecture**

```mermaid
graph TD
    DebugMIPSApplet["DebugMIPSApplet<br/>applet/debug/mips"]
    EJTAGDebugInterface["EJTAGDebugInterface<br/>implements GDBRemote"]
    JTAGProbeInterface["JTAGProbeInterface"]
    
    subgraph "EJTAG Registers"
        IR_IMPCODE["IR_IMPCODE<br/>Device info"]
        IR_CONTROL["IR_CONTROL<br/>Debug control"]
        IR_ADDRESS["IR_ADDRESS<br/>PrAcc address"]
        IR_DATA["IR_DATA<br/>PrAcc data"]
    end
    
    subgraph "PrAcc Operations"
        exec_pracc["_exec_pracc()<br/>Execute code in DMSEG"]
        pracc_read_word["_pracc_read_word()"]
        pracc_write_word["_pracc_write_word()"]
        pracc_read_memory["_pracc_read_memory()"]
        pracc_write_memory["_pracc_write_memory()"]
        pracc_get_registers["_pracc_get_registers()"]
        pracc_set_registers["_pracc_set_registers()"]
    end
    
    subgraph "GDB Target Methods"
        target_stop["target_stop()"]
        target_continue["target_continue()"]
        target_single_step["target_single_step()"]
        target_set_software_breakpt["target_set_software_breakpt()"]
        target_set_instr_breakpt["target_set_instr_breakpt()"]
        target_read_memory["target_read_memory()"]
        target_write_memory["target_write_memory()"]
    end
    
    DebugMIPSApplet --> EJTAGDebugInterface
    EJTAGDebugInterface --> JTAGProbeInterface
    EJTAGDebugInterface --> IR_IMPCODE
    EJTAGDebugInterface --> IR_CONTROL
    EJTAGDebugInterface --> IR_ADDRESS
    EJTAGDebugInterface --> IR_DATA
    
    exec_pracc --> pracc_read_word
    exec_pracc --> pracc_write_word
    exec_pracc --> pracc_read_memory
    exec_pracc --> pracc_write_memory
    exec_pracc --> pracc_get_registers
    exec_pracc --> pracc_set_registers
    
    target_stop --> exec_pracc
    target_continue --> exec_pracc
    target_read_memory --> pracc_read_memory
    target_write_memory --> pracc_write_memory
```

**PrAcc (Processor Access) Mechanism**

The EJTAG PrAcc mechanism allows the debugger to execute arbitrary code on the target while in debug mode:

1. Target enters debug mode (halt)
2. Debugger writes code to DMSEG (0xFF200200) via JTAG
3. Target fetches instructions from DMSEG via PrAcc handshake:
   - Target asserts `PrAcc` in `DR_CONTROL`
   - Target presents address in `DR_ADDRESS`
   - Debugger provides instruction/data via `DR_DATA`
   - Debugger clears `PrAcc` to complete transaction
4. Code can access registers, memory, CP0 registers
5. Code branches back to start to suspend in debug mode

This mechanism enables all debug operations: reading/writing registers and memory, single-stepping, cache synchronization, etc.

Sources: [software/glasgow/applet/debug/mips/__init__.py:1-830]()

## Breakpoint Management

Debug applets support both software and hardware breakpoints with architecture-specific implementations.

**Software Breakpoints**

Software breakpoints replace instructions with trap instructions:

| Architecture | Trap Instruction | Saved Value |
|--------------|------------------|-------------|
| MIPS | `SDBBP` (0x0000003F) | Original 32-bit instruction |
| ARM | `BKPT` | Original instruction |
| ARC | Breakpoint instruction | Original instruction |

**Software Breakpoint Flow (MIPS Example)**

```mermaid
sequenceDiagram
    participant GDB
    participant EJTAGDebugInterface
    participant Target as "MIPS Processor"
    
    GDB->>EJTAGDebugInterface: target_set_software_breakpt(0x80001234)
    EJTAGDebugInterface->>Target: Read instruction at 0x80001234
    Target-->>EJTAGDebugInterface: 0x24020005 (addiu v0, zero, 5)
    EJTAGDebugInterface->>EJTAGDebugInterface: Save 0x24020005 in _softw_brkpts[0x80001234]
    EJTAGDebugInterface->>Target: Write SDBBP (0x0000003F) to 0x80001234
    EJTAGDebugInterface->>Target: Sync I-cache for 0x80001234
    EJTAGDebugInterface-->>GDB: OK
    
    Note over Target: Program continues, hits breakpoint
    Target->>EJTAGDebugInterface: SDBBP trap → debug mode
    
    GDB->>EJTAGDebugInterface: target_clear_software_breakpt(0x80001234)
    EJTAGDebugInterface->>Target: Write 0x24020005 to 0x80001234
    EJTAGDebugInterface->>Target: Sync I-cache for 0x80001234
    EJTAGDebugInterface->>EJTAGDebugInterface: Delete _softw_brkpts[0x80001234]
    EJTAGDebugInterface-->>GDB: OK
```

**Hardware Breakpoints (MIPS EJTAG)**

MIPS EJTAG provides instruction breakpoint registers in the DRSEG (Debug Register Segment):
- `DRSEG_IBS`: Breakpoint status (number of breakpoints available)
- `DRSEG_IBAn`: Breakpoint address registers
- `DRSEG_IBCn`: Breakpoint control registers
- `DRSEG_IBMn`: Breakpoint mask registers

Hardware breakpoints don't modify code, making them suitable for ROM or shared code.

Sources: [software/glasgow/applet/debug/mips/__init__.py:715-756]()

## Processor Control

Debug applets provide consistent processor control operations through the GDB Remote Protocol interface.

**Processor States**

```mermaid
stateDiagram-v2
    [*] --> Probe: Initial connection
    Probe --> Running: _probe() complete
    Running --> Interrupted: Debug interrupt
    Interrupted --> Stopped: Enter debug mode
    Stopped --> PrAcc: Execute code
    PrAcc --> Stopped: Code complete
    Stopped --> Running: Debug return
    Running --> [*]: Detach
```

**Control Operations (MIPS Example)**

| Operation | GDB Command | Implementation |
|-----------|-------------|----------------|
| Stop | Ctrl+C | `target_stop()` → `_ejtag_debug_interrupt()` → Assert `EjtagBrk` in `DR_CONTROL` |
| Continue | `c` | `target_continue()` → `_pracc_debug_return()` → Execute `DERET` instruction |
| Single Step | `s` | `target_single_step()` → Set `SSt` bit in `CP0_Debug` → `DERET` → Clear `SSt` |
| Get Registers | `g` | `target_get_registers()` → `_pracc_get_registers()` → Execute save sequence via PrAcc |
| Set Register | `P` | `target_set_register(n, val)` → `_pracc_set_gpr(n, val)` → Execute load sequence |

**Single-Step Implementation**

Single-stepping is implemented by setting the `SSt` (Single Step) bit in the `CP0_Debug` register before returning from debug mode:

1. Read `CP0_Debug` register
2. Set `SSt` bit (bit 8)
3. Write back `CP0_Debug`
4. Execute `DERET` to return to program execution
5. Processor executes one instruction
6. Processor automatically re-enters debug mode
7. Clear `SSt` bit

This mechanism is architecture-specific; not all MIPS processors support single-stepping (indicated by `NoSSt` bit in `CP0_Debug`).

Sources: [software/glasgow/applet/debug/mips/__init__.py:336-359](), [software/glasgow/applet/debug/mips/__init__.py:678-700]()

## GDB Server Integration

All debug applets implement the `GDBRemote` abstract base class to provide GDB server functionality. The applet's `run()` method typically calls `gdb_run()` to start the GDB server.

**GDB Remote Protocol Mapping**

| GDB Command | Method | Description |
|-------------|--------|-------------|
| `?` | - | Return last signal (S05 = SIGTRAP) |
| `g` | `target_get_registers()` | Read all registers as hex string |
| `G` | `target_set_registers()` | Write all registers from hex string |
| `p`*n* | `target_get_register(n)` | Read single register |
| `P`*n*`=`*val* | `target_set_register(n, val)` | Write single register |
| `m`*addr*`,`*len* | `target_read_memory(addr, len)` | Read memory |
| `M`*addr*`,`*len*`:data` | `target_write_memory(addr, data)` | Write memory |
| `Z0,`*addr*`,`*kind* | `target_set_software_breakpt()` | Set software breakpoint |
| `z0,`*addr*`,`*kind* | `target_clear_software_breakpt()` | Clear software breakpoint |
| `Z1,`*addr*`,`*kind* | `target_set_instr_breakpt()` | Set hardware breakpoint |
| `z1,`*addr*`,`*kind* | `target_clear_instr_breakpt()` | Clear hardware breakpoint |
| `c` | `target_continue()` | Continue execution |
| `s` | `target_single_step()` | Single step |
| `qSupported` | `target_features()` | Query supported features |
| `qXfer:features:read` | - | Send target XML description |

**Register Format**

Registers are returned as concatenated hex bytes in target byte order. For MIPS (big-endian, 32-bit):

```
Registers: $0-$31 (32 GPRs), sr (CP0.Status), lo, hi, bad (CP0.BadVAddr), cause (CP0.Cause), pc (CP0.DEPC)
Format: 38 words × 8 hex digits = 304 hex characters
Example: "00000000000000020000000000000000..." (152 bytes for 32-bit, 304 bytes for 64-bit)
```

Sources: [software/glasgow/applet/debug/mips/__init__.py:667-670](), [software/glasgow/applet/debug/mips/__init__.py:758-797]()

## Protocol Server Implementations

Glasgow provides server implementations for various protocols:

```mermaid
graph LR
    subgraph "Protocol Servers"
        NBDServer["NBDServer<br/>Network Block Device"]
        GDBServer["GDB Remote Server<br/>GDBRemote.gdb_run()"]
    end
    
    subgraph "Server Operations"
        Handshake["Protocol Handshake"]
        CommandLoop["Command Processing Loop"]
        DataTransfer["Data Transfer Operations"]
    end
    
    subgraph "Client Communication"
        ServerEndpoint2["ServerEndpoint<br/>Connection Management"]
        ProtocolFraming["Protocol Framing<br/>Message Parsing"]
    end
    
    NBDServer --> Handshake
    GDBServer --> Handshake
    Handshake --> CommandLoop
    CommandLoop --> DataTransfer
    
    NBDServer --> ServerEndpoint2
    GDBServer --> ServerEndpoint2
    ServerEndpoint2 --> ProtocolFraming
```

Sources: [software/glasgow/protocol/nbd.py:88-266](), [software/glasgow/protocol/gdb_remote.py:116-207]()

These protocol servers handle client connections, implement protocol-specific handshaking and command processing, and provide abstraction layers for accessing underlying hardware or emulated devices.

---


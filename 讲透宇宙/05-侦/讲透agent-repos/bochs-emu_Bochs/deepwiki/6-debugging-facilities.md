<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 6 Debugging Facilities · fetched 2026-11-19 -->

# Debugging Facilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bx_debug/dbg_breakpoints.cc](bochs/bx_debug/dbg_breakpoints.cc)
- [bochs/bx_debug/dbg_main.cc](bochs/bx_debug/dbg_main.cc)
- [bochs/bx_debug/debug.h](bochs/bx_debug/debug.h)
- [bochs/cpu/debugstuff.cc](bochs/cpu/debugstuff.cc)

</details>



The Bochs emulator includes a powerful set of debugging facilities to assist in low-level system and software development. This page provides an overview of the debugger architecture, command interface, and key debugging capabilities available in Bochs. For more detailed information about specific debugger commands and their syntax, see [Internal Debugger](#6.1).

## Debugger Architecture

The Bochs debugging system is conditionally compiled with the `BX_DEBUGGER` macro and can be enabled at build time. It integrates tightly with the CPU emulation to provide real-time debugging and inspection capabilities.

### Debugger Core Components

```mermaid
graph TD
    subgraph "Debugger Core"
        dbgMain["bx_dbg_main"]
        userInput["bx_dbg_user_input_loop"]
        cmdInterp["bx_dbg_interpret_line"]
        parser["bxparse"]
        lexer["bxlex"]
    end
    
    subgraph "Breakpoint System"
        breakpoints["Breakpoint Management"]
        vbreak["Virtual Address Breakpoints<br>(CS:EIP)"]
        lbreak["Linear Address Breakpoints"]
        pbreak["Physical Address Breakpoints"]
        wpoints["Memory Watchpoints<br>(Read/Write)"]
    end
    
    subgraph "CPU Interfacing"
        execHooks["Execution Hooks"]
        memHooks["Memory Access Hooks"]
        excepHooks["Exception/Interrupt Hooks"]
    end
    
    subgraph "UI Integration"
        txtUI["Text UI<br>(readline support)"]
        guiDBG["GUI Debugger<br>(Optional)"]
    end
    
    dbgMain --> userInput
    userInput --> cmdInterp
    cmdInterp --> parser
    parser --> lexer
    
    dbgMain --> breakpoints
    breakpoints --> vbreak
    breakpoints --> lbreak
    breakpoints --> pbreak
    breakpoints --> wpoints
    
    dbgMain --> execHooks
    dbgMain --> memHooks
    dbgMain --> excepHooks
    
    userInput --> txtUI
    userInput --> guiDBG
```

The debugger initialization happens in `bx_dbg_init()` which sets up the default state for the debugger, including batch DMA settings, guard flags, and auto-disassemble options. The main debugger entry point is `bx_dbg_main()`, which initializes the debugger log, sets up signal handlers, and enters the user input loop.

Sources: [bochs/bx_debug/dbg_main.cc:214-232](), [bochs/bx_debug/debug.h:29-85](), [bochs/bx_debug/dbg_breakpoints.cc:26-301](), [bochs/bx_debug/dbg_main.cc:329-359]()

## Debugger-CPU Integration

The Bochs debugger hooks into the CPU emulation at various points to monitor execution, check for breakpoints, and analyze memory accesses.

### Execution Flow and Breakpoint Handling

```mermaid
sequenceDiagram
    participant CPU as "CPU Emulation"
    participant BP as "Breakpoint System"
    participant WP as "Watchpoint System"
    participant DBG as "Debugger Core"
    participant UI as "User Interface"
    
    Note over CPU,UI: Normal Execution
    CPU->>BP: Check instruction breakpoints
    BP-->>CPU: Continue if no breakpoint hit
    CPU->>WP: Check memory watchpoints on access
    WP-->>CPU: Continue if no watchpoint hit
    
    Note over CPU,UI: Breakpoint Hit
    CPU->>BP: Instruction matches breakpoint
    BP->>DBG: Notify breakpoint hit
    DBG->>UI: Display current state
    UI->>DBG: Wait for user command
    DBG->>CPU: Resume execution when requested
    
    Note over CPU,UI: Exception/Interrupt
    CPU->>DBG: Notify exception (bx_dbg_exception)
    DBG-->>CPU: Continue execution
    CPU->>DBG: Notify interrupt (bx_dbg_interrupt)
    DBG-->>CPU: Continue execution
```

The debugger receives notifications from the CPU through callback functions:
- `bx_dbg_exception()` - Called when CPU generates an exception
- `bx_dbg_interrupt()` - Called when an interrupt occurs
- `bx_dbg_halt()` - Called when CPU enters halt state
- `bx_dbg_lin_memory_access()` - Called on linear memory accesses
- `bx_dbg_phy_memory_access()` - Called on physical memory accesses

Memory watchpoints are checked through the `bx_dbg_check_memory_watchpoints()` function, which is called on every memory access when watchpoints are enabled.

Sources: [bochs/bx_debug/dbg_main.cc:549-588](), [bochs/bx_debug/dbg_main.cc:609-633](), [bochs/bx_debug/dbg_main.cc:687-777]()

## Command Interface and User Interaction

The Bochs debugger provides a command-line interface for interacting with the emulator. Commands can be entered directly or loaded from script files.

### Command Processing Flow

```mermaid
graph TD
    subgraph "Command Flow"
        input["User Input<br>(stdin/GUI)"]
        lexParse["Lexical Analysis & Parsing<br>(bx_add_lex_input, bxparse)"]
        cmdExec["Command Execution<br>(Command-specific functions)"]
        result["Result Display<br>(dbg_printf)"]
    end
    
    subgraph "Command Categories"
        execCtrl["Execution Control<br>continue, step, etc."]
        breaks["Breakpoint Management<br>vbreak, lbreak, pbreak"]
        inspect["System Inspection<br>info, examine, disassemble"]
        memMgmt["Memory Management<br>setmem, writemem, etc."]
        tracing["Tracing & Logging<br>trace, trace-reg, trace-mem"]
    end
    
    input --> lexParse
    lexParse --> cmdExec
    cmdExec --> result
    
    cmdExec --> execCtrl
    cmdExec --> breaks
    cmdExec --> inspect
    cmdExec --> memMgmt
    cmdExec --> tracing
```

The command processing flow begins with `bx_dbg_user_input_loop()` which reads input from the user or script file. The input is then passed to `bx_dbg_interpret_line()` which adds it to the lexical analyzer with `bx_add_lex_input()` and calls `bxparse()` to parse and execute the command.

The debugger supports command history and readline functionality when compiled with libreadline support. It also supports nested script files through the `source` command, which is handled by `bx_nest_infile()`.

Sources: [bochs/bx_debug/dbg_main.cc:307-367](), [bochs/bx_debug/dbg_main.cc:369-464](), [bochs/bx_debug/dbg_main.cc:466-488]()

### Key Command Categories

| Category | Example Commands | Description | Implementation |
|----------|-----------------|-------------|----------------|
| Execution Control | `continue`, `step`, `quit` | Control execution flow | `bx_dbg_continue_command()`, `bx_dbg_stepN_command()`, `bx_dbg_quit_command()` |
| Breakpoints | `vbreak`, `lbreak`, `pbreak` | Set breakpoints | `bx_dbg_vbreakpoint_command()`, `bx_dbg_lbreakpoint_command()`, `bx_dbg_pbreakpoint_command()` |
| CPU State | `info registers`, `info flags` | Display CPU state | `bx_dbg_info_registers_command()`, `bx_dbg_info_flags()` |
| Memory | `x` (examine), `setmem`, `writemem` | View/modify memory | `bx_dbg_examine_command()`, `bx_dbg_setpmem_command()`, `bx_dbg_writemem_command()` |
| Debugging | `trace`, `trace-reg`, `trace-mem` | Enable tracing | `bx_dbg_trace_command()`, `bx_dbg_trace_reg_command()`, `bx_dbg_trace_mem_command()` |
| Disassembly | `disassemble`, `u` (unassemble) | Disassemble code | `bx_dbg_disassemble_command()` |

Sources: [bochs/bx_debug/dbg_main.cc:1290-1315](), [bochs/bx_debug/debug.h:94-176]()

## Breakpoint and Watchpoint System

The Bochs debugger supports several types of breakpoints and watchpoints to monitor program execution and memory access.

### Types of Breakpoints

| Type | Command | Description | Implementation |
|------|---------|-------------|----------------|
| Virtual | `vbreak CS:EIP` | Breaks on specific CS:EIP combination | `bx_dbg_vbreakpoint_command()` |
| Linear | `lbreak ADDR` | Breaks when linear address is executed | `bx_dbg_lbreakpoint_command()` |
| Physical | `pbreak ADDR` | Breaks when physical address is executed | `bx_dbg_pbreakpoint_command()` |
| Mode | `modebp` | Breaks on CPU mode switches | `bx_dbg_modebp_command()` |
| VMExit | `vmexitbp` | Breaks on VM exits (with VMX) | `bx_dbg_vmexitbp_command()` |
| Time | `tb` | Breaks after specific time period | `bx_dbg_timebp_command()` |

The breakpoint system is implemented through the `bx_guard_t` structure, which contains arrays for different types of breakpoints:

```mermaid
graph TD
    subgraph "bx_guard_t Structure"
        guard["bx_guard_t"]
        iaddr["iaddr (Instruction Address Breakpoints)"]
        vir["vir[] (Virtual Breakpoints)"]
        lin["lin[] (Linear Breakpoints)"]
        phy["phy[] (Physical Breakpoints)"]
        flags["guard_for (Enabled Breakpoint Types)"]
    end
    
    guard --> iaddr
    iaddr --> vir
    iaddr --> lin
    iaddr --> phy
    guard --> flags
```

Each breakpoint type has a corresponding implementation function that adds the breakpoint to the appropriate array and updates the `guard_for` flags to enable checking for that type of breakpoint.

### Watchpoints for Memory Access

The debugger can monitor read and write accesses to physical memory addresses:

```
watch [read|write] ADDR [LEN]
```

Watchpoints are stored in the global arrays `read_watchpoint[]` and `write_watchpoint[]`. When a memory access matches a watchpoint, execution is paused (unless watchpoint continuation is enabled with `watch continue`).

Memory access checking is performed by `bx_dbg_check_memory_watchpoints()`, which is called from the memory access hooks `bx_dbg_lin_memory_access()` and `bx_dbg_phy_memory_access()`.

Sources: [bochs/bx_debug/dbg_main.cc:598-607](), [bochs/bx_debug/dbg_main.cc:609-641](), [bochs/bx_debug/dbg_breakpoints.cc:211-301](), [bochs/bx_debug/debug.h:233-313]()

## CPU and Memory Inspection

Bochs provides comprehensive facilities for examining CPU state and memory contents.

### Register State Display

The debugger can display different categories of registers through the `info registers` command with various flags:

| Command | Register Type | Description | Implementation |
|---------|---------------|-------------|----------------|
| `info registers` | General Purpose | RAX/EAX, RBX/EBX, etc. | `bx_dbg_info_registers_command(BX_INFO_GENERAL_PURPOSE_REGS)` |
| `info registers fpu` | FPU | Floating-point registers (ST0-ST7) | `bx_dbg_print_fpu_state()` |
| `info registers mmx` | MMX | MMX registers (MM0-MM7) | `bx_dbg_print_mmx_state()` |
| `info registers sse` | SSE | XMM registers | `bx_dbg_print_sse_state()` |
| `info registers ymm` | AVX | YMM registers | `bx_dbg_print_avx_state(BX_VL256)` |
| `info registers zmm` | AVX-512 | ZMM registers | `bx_dbg_print_avx_state(BX_VL512)` |
| `info registers amx` | AMX | AMX tile registers | `bx_dbg_print_amx_state()` |

The register display functions access CPU state through the Bochs parameter tree, using `SIM->get_param_num()` to retrieve register values from the appropriate CPU.

```mermaid
graph TD
    subgraph "Register Display Commands"
        infoRegs["info registers"]
        gpRegs["General Purpose Registers"]
        fpuRegs["FPU Registers"]
        mmxRegs["MMX Registers"]
        sseRegs["SSE Registers"]
        avxRegs["AVX Registers"]
        amxRegs["AMX Registers"]
    end
    
    subgraph "Implementation Functions"
        infoRegsCmd["bx_dbg_info_registers_command()"]
        printFpu["bx_dbg_print_fpu_state()"]
        printMmx["bx_dbg_print_mmx_state()"]
        printSse["bx_dbg_print_sse_state()"]
        printAvx["bx_dbg_print_avx_state()"]
        printAmx["bx_dbg_print_amx_state()"]
    end
    
    infoRegs --> infoRegsCmd
    infoRegsCmd --> gpRegs
    infoRegsCmd --> fpuRegs
    infoRegsCmd --> mmxRegs
    infoRegsCmd --> sseRegs
    infoRegsCmd --> avxRegs
    infoRegsCmd --> amxRegs
    
    fpuRegs --> printFpu
    mmxRegs --> printMmx
    sseRegs --> printSse
    avxRegs --> printAvx
    amxRegs --> printAmx
```

Sources: [bochs/bx_debug/dbg_main.cc:807-948](), [bochs/bx_debug/dbg_main.cc:1176-1284](), [bochs/bx_debug/debug.h:138-146]()

### Memory Examination

Memory can be inspected using the `x` (examine) command with various format options:

```
x /[format][size] ADDR
```

Where:
- Format can be x (hex), d (decimal), u (unsigned), o (octal), t (binary), or c (char)
- Size can be b (byte), h (half-word), w (word), g (giant word)

The memory examination is implemented in `bx_dbg_examine_command()`, which uses `bx_dbg_read_linear()` or `bx_dbg_phy_indirect()` to read memory contents based on the address type. The memory contents are then formatted according to the specified format and size.

Memory can also be saved or loaded using:
- `writemem FILENAME LADDR LEN` - Save memory to a file
- `loadmem FILENAME LADDR` - Load memory from a file
- `setpmem ADDR LEN VAL` - Set physical memory to a value

Sources: [bochs/bx_debug/dbg_main.cc:645-693](), [bochs/bx_debug/dbg_main.cc:1424-1492]()

## Tracing and Logging

Bochs provides several facilities for tracing execution and logging system events.

### Trace Types

| Command | Description | Implementation |
|---------|-------------|----------------|
| `trace on` | Traces all instructions executed | `bx_dbg_trace_command(true)` |
| `trace-reg on` | Traces register changes | `bx_dbg_trace_reg_command(true)` |
| `trace-mem on` | Traces memory accesses | `bx_dbg_trace_mem_command(true)` |

Each trace command sets a corresponding flag in the CPU object:
- `trace` - Controls instruction tracing
- `trace_reg` - Controls register tracing
- `trace_mem` - Controls memory access tracing

The trace output includes detailed information about each instruction executed, register changes, or memory accesses, depending on the trace type enabled.

### Memory Access Tracing

When memory access tracing is enabled, the debugger logs details about each read and write through the `bx_dbg_lin_memory_access()` and `bx_dbg_phy_memory_access()` functions:

```
[CPU0 RD]: LIN 0x10000 PHY 0x10000 (len=4, MEM): 0x12345678
[CPU0 WR]: LIN 0x20000 PHY 0x20000 (len=1, MEM): 0x42
```

The memory access hooks also check for watchpoints by calling `bx_dbg_check_memory_watchpoints()`.

### Debugger Logging

The debugger can log all commands and output to a file specified by the `debugger_log_filename` parameter. Output is written using the `dbg_printf()` function, which writes to both the debugger log file and the debugger output interface.

```mermaid
graph TD
    subgraph "Tracing System"
        traceCmd["trace command"]
        traceRegCmd["trace-reg command"]
        traceMemCmd["trace-mem command"]
        cpuTrace["CPU.trace flag"]
        cpuTraceReg["CPU.trace_reg flag"]
        cpuTraceMem["CPU.trace_mem flag"]
        memAccess["Memory Access"]
        memAccessHook["bx_dbg_lin/phy_memory_access()"]
        output["dbg_printf() Output"]
        logFile["Debugger Log File"]
    end
    
    traceCmd --> cpuTrace
    traceRegCmd --> cpuTraceReg
    traceMemCmd --> cpuTraceMem
    
    memAccess --> memAccessHook
    cpuTraceMem --> memAccessHook
    memAccessHook --> output
    output --> logFile
```

Sources: [bochs/bx_debug/dbg_main.cc:1296-1315](), [bochs/bx_debug/dbg_main.cc:695-777](), [bochs/bx_debug/dbg_main.cc:138-150](), [bochs/bx_debug/dbg_main.cc:244-254]()

## Command Mapping (User Space to Code Space)

This diagram shows how user-facing commands map to internal code functions in the debugger. The command parser (`bxparse`) identifies commands and calls the appropriate implementation functions.

```mermaid
graph LR
    subgraph "User Commands"
        cmd1["continue"]
        cmd2["step N"]
        cmd3["vbreak CS:EIP"]
        cmd4["lbreak ADDR"]
        cmd5["pbreak ADDR"]
        cmd6["info registers"]
        cmd7["examine /fmt ADDR"]
        cmd8["trace on/off"]
        cmd9["modebp"]
        cmd10["vmexitbp"]
        cmd11["watch read/write ADDR"]
    end
    
    subgraph "Bochs Code Functions"
        func1["bx_dbg_continue_command()"]
        func2["bx_dbg_stepN_command()"]
        func3["bx_dbg_vbreakpoint_command()"]
        func4["bx_dbg_lbreakpoint_command()"]
        func5["bx_dbg_pbreakpoint_command()"]
        func6["bx_dbg_info_registers_command()"]
        func7["bx_dbg_examine_command()"]
        func8["bx_dbg_trace_command()"]
        func9["bx_dbg_modebp_command()"]
        func10["bx_dbg_vmexitbp_command()"]
        func11["bx_dbg_watch()"]
    end
    
    cmd1 --> func1
    cmd2 --> func2
    cmd3 --> func3
    cmd4 --> func4
    cmd5 --> func5
    cmd6 --> func6
    cmd7 --> func7
    cmd8 --> func8
    cmd9 --> func9
    cmd10 --> func10
    cmd11 --> func11
```

The command processing flow:
1. User enters a command
2. `bx_dbg_user_input_loop()` reads the command
3. `bx_dbg_interpret_line()` passes it to the lexer/parser
4. `bxparse()` parses the command and calls the appropriate function
5. The function executes the command and outputs results via `dbg_printf()`

Sources: [bochs/bx_debug/dbg_main.cc:307-367](), [bochs/bx_debug/debug.h:94-176](), [bochs/bx_debug/dbg_main.cc:1290-1422]()

## Conditional Breakpoints

Bochs supports conditional breakpoints, allowing breakpoints to be triggered only when a specified condition is true:

```
vbreak CS:EIP if CONDITION
lbreak ADDR if CONDITION
pbreak ADDR if CONDITION
```

The condition can be any expression that evaluates to a boolean value. For example:

```
vbreak 0x1000:0x1234 if EAX == 0x42
```

This breakpoint will only trigger if EAX contains the value 0x42 when execution reaches CS:EIP 0x1000:0x1234.

Conditions are stored as strings in the breakpoint structure and evaluated when the breakpoint is hit using `bx_dbg_eval_condition()`. The condition string is prepared by the `prepare_condition()` function, which adds a newline character to the end of the condition string to ensure proper parsing.

```mermaid
graph TD
    subgraph "Conditional Breakpoint Flow"
        bpCmd["Breakpoint Command<br>with Condition"]
        prepCond["prepare_condition()"]
        storeCond["Store in Breakpoint Structure"]
        bpHit["Breakpoint Hit"]
        evalCond["bx_dbg_eval_condition()"]
        decision{"Condition True?"}
        stop["Stop Execution"]
        cont["Continue Execution"]
    end
    
    bpCmd --> prepCond
    prepCond --> storeCond
    bpHit --> evalCond
    evalCond --> decision
    decision -->|"Yes"| stop
    decision -->|"No"| cont
```

Sources: [bochs/bx_debug/dbg_breakpoints.cc:200-210](), [bochs/bx_debug/debug.h:176]()

## Integration with Bochs GUI

The debugger can operate in either text mode or through a graphical user interface (GUI). When using the GUI:

- Commands can be entered through the GUI's command input
- Results are displayed in the GUI's output area
- The CPU state can be visualized in the GUI
- Memory and disassembly can be viewed in dedicated windows

The code detects whether a GUI debugger is available through `SIM->has_debug_gui()` and adapts its behavior accordingly. When a GUI debugger is present, the debugger gets commands from the GUI using `SIM->debug_get_next_command()` instead of reading from stdin.

```mermaid
graph TD
    subgraph "Debugger UI Integration"
        getCmd["bx_get_command()"]
        hasGui{"SIM->has_debug_gui()?"}
        guiCmd["SIM->debug_get_next_command()"]
        readlineCmd["readline() or fgets()"]
        processCmd["Process Command"]
        outputResult["dbg_printf() Output"]
        guiDisplay["GUI Display"]
        textDisplay["Text Console Display"]
    end
    
    getCmd --> hasGui
    hasGui -->|"Yes"| guiCmd
    hasGui -->|"No"| readlineCmd
    guiCmd --> processCmd
    readlineCmd --> processCmd
    processCmd --> outputResult
    outputResult --> guiDisplay
    outputResult --> textDisplay
```

The debugger also handles Ctrl-C interrupts differently based on whether a GUI is present. With a GUI, it checks if the interrupt is coming from the simulator thread to avoid GUI deadlocks.

Key integration points:
- `SIM->has_debug_gui()` - Checks if a GUI debugger is available
- `SIM->debug_get_next_command()` - Gets commands from the GUI
- `SIM->debug_puts()` - Sends output to the GUI
- `bx_debug_ctrlc_handler()` - Handles Ctrl-C interrupts

Sources: [bochs/bx_debug/dbg_main.cc:268-273](), [bochs/bx_debug/dbg_main.cc:369-394](), [bochs/bx_debug/dbg_main.cc:523-547](), [bochs/bx_debug/dbg_main.cc:138-150]()

## Conclusion

The Bochs debugger provides a comprehensive set of tools for debugging system-level code, operating systems, and applications running in the emulated environment. Its tight integration with the CPU emulation allows for precise control and inspection of the emulated system state.

For specific details on debugger commands and usage, refer to the [Internal Debugger](#6.1) and [Logging and Tracing](#6.2) pages.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cfile.c](libr/core/cfile.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/libs.c](libr/core/libs.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_lib.h](libr/include/r_lib.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/io/io_plugin.c](libr/io/io_plugin.c)
- [libr/main/radare2.c](libr/main/radare2.c)
- [libr/util/lib.c](libr/util/lib.c)
- [libr/util/print.c](libr/util/print.c)
- [man/radare2.1](man/radare2.1)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/unit/test_bin.c](test/unit/test_bin.c)

</details>



The Core Framework provides the foundational infrastructure that integrates all radare2 subsystems into a unified reverse engineering platform. It manages the central `RCore` context, processes user commands, handles configuration, manages console I/O, and coordinates plugin loading across analysis, binary parsing, I/O, and debugging subsystems.

For information about specific subsystems like binary analysis, see [Binary Analysis Pipeline](#3). For debugging functionality, see the relevant sections in the architecture overview.

## Architecture Overview

The Core Framework consists of five primary components working together to provide a cohesive user experience:

```mermaid
graph TB
    subgraph "Core Framework Components"
        RCore["RCore<br/>Central Context"]
        CmdDispatch["Command Dispatcher<br/>libr/core/cmd.c"]
        RConfig["RConfig<br/>Configuration Manager"]
        RCons["RCons<br/>Console & Output"]
        RLib["RLib<br/>Plugin Loader"]
    end
    
    subgraph "Subsystems"
        RAnal["RAnal<br/>Analysis Engine"]
        RBin["RBin<br/>Binary Parser"]
        RIO["RIO<br/>I/O System"]
        RDebug["RDebug<br/>Debugger"]
        RAsm["RAsm<br/>Assembler"]
    end
    
    subgraph "User Interaction"
        CLI["Command Line Input"]
        VisualMode["Visual Modes"]
        WebUI["HTTP Server"]
    end
    
    CLI --> CmdDispatch
    VisualMode --> CmdDispatch
    WebUI --> CmdDispatch
    
    CmdDispatch --> RCore
    RCore --> RConfig
    RCore --> RCons
    RCore --> RLib
    
    RCore --> RAnal
    RCore --> RBin
    RCore --> RIO
    RCore --> RDebug
    RCore --> RAsm
    
    RConfig -.configuration callbacks.-> RAnal
    RConfig -.configuration callbacks.-> RBin
    RConfig -.configuration callbacks.-> RIO
    
    RLib -.loads plugins for.-> RAnal
    RLib -.loads plugins for.-> RBin
    RLib -.loads plugins for.-> RIO
```

Sources: [libr/include/r_core.h:1-400](), [libr/core/core.c:1-100]()

## RCore Structure

The `RCore` structure serves as the central context containing all subsystem instances and maintaining global state:

```mermaid
graph LR
    subgraph "RCore Data Structure"
        Core["RCore"]
        
        subgraph "Subsystem Instances"
            anal["RAnal *anal"]
            bin["RBin *bin"]
            io["RIO *io"]
            dbg["RDebug *dbg"]
            rasm["RAsm *rasm"]
            cons["RCons *cons"]
            config["RConfig *config"]
            flags["RFlag *flags"]
        end
        
        subgraph "State Management"
            addr["ut64 addr<br/>current offset"]
            blocksize["int blocksize"]
            block["ut8 *block"]
            visual["RCoreVisual visual"]
            tasks["RCoreTaskScheduler tasks"]
        end
        
        subgraph "Command System"
            rcmd["RCmd *rcmd"]
            lastcmd["char *lastcmd"]
            cmdrepeat["bool cmdrepeat"]
        end
    end
    
    Core --> anal
    Core --> bin
    Core --> io
    Core --> dbg
    Core --> rasm
    Core --> cons
    Core --> config
    Core --> flags
    
    Core --> addr
    Core --> blocksize
    Core --> block
    Core --> visual
    Core --> tasks
    
    Core --> rcmd
    Core --> lastcmd
    Core --> cmdrepeat
```

Sources: [libr/include/r_core.h:286-600]()

### RCore Initialization

The `r_core_new()` and `r_core_init()` functions establish the core context and initialize all subsystems:

| Initialization Phase | Function | Key Operations |
|---------------------|----------|----------------|
| **Allocation** | `r_core_new()` | Allocate RCore structure |
| **Subsystem Setup** | `r_core_init()` | Initialize anal, bin, io, debug, etc. |
| **Configuration** | `r_core_config_init()` | Set up configuration variables with callbacks |
| **Binding** | `r_core_bind()` | Establish subsystem cross-references |
| **Event Registration** | `on_fcn_new()`, `on_fcn_delete()` | Register analysis event callbacks |

Sources: [libr/core/core.c:387-600](), [libr/core/cconfig.c:1-100]()

### RCoreBind: Subsystem Integration

The `RCoreBind` structure provides function pointers that allow subsystems to call back into core functionality without direct dependencies:

```mermaid
graph TB
    subgraph "RCoreBind Interface"
        Bind["RCoreBind"]
        
        subgraph "Command Execution"
            cmd["cmd(char *cmdstr)"]
            cmdf["cmdf(const char *fmt, ...)"]
            cmdStr["cmdStr(char *cmd)"]
            callAt["callAt(ut64 addr, char *cmd)"]
        end
        
        subgraph "Configuration Access"
            cfgGetB["cfgGetB(const char *key)"]
            cfgGetI["cfgGetI(const char *key)"]
            cfgGet["cfgGet(const char *key)"]
        end
        
        subgraph "Utility Functions"
            getName["getName(ut64 addr)"]
            getNameDelta["getNameDelta(ut64 addr)"]
            numGet["numGet(const char *expr)"]
            isMapped["isMapped(ut64 addr, int perm)"]
        end
    end
    
    Bind --> cmd
    Bind --> cmdf
    Bind --> cmdStr
    Bind --> callAt
    
    Bind --> cfgGetB
    Bind --> cfgGetI
    Bind --> cfgGet
    
    Bind --> getName
    Bind --> getNameDelta
    Bind --> numGet
    Bind --> isMapped
```

Sources: [libr/core/core.c:335-358](), [libr/include/r_bind.h]()

## Command Processing System

Commands flow through a multi-stage processing pipeline that handles special characters, temporal seeks, output filters, and command chaining:

```mermaid
graph TD
    Input["User Input"]
    Parser["r_core_cmd0()"]
    
    subgraph "Special Character Processing"
        Quote["Quote Handler<br/>\" or '"]
        TmpSeek["Temporal Seek<br/>@ modifier"]
        Grep["Grep Filter<br/>~ operator"]
        Pipe["Shell Pipe<br/>| operator"]
        Chain["Command Chain<br/>; separator"]
    end
    
    subgraph "Command Dispatch"
        CmdTable["Command Table Lookup"]
        CmdFile["cmd.c dispatch"]
        
        subgraph "Command Modules"
            CmdAnal["cmd_anal.inc.c<br/>analysis commands"]
            CmdPrint["cmd_print.inc.c<br/>print commands"]
            CmdDebug["cmd_debug.inc.c<br/>debug commands"]
            CmdWrite["cmd_write.inc.c<br/>write commands"]
            CmdOther["20+ other modules"]
        end
    end
    
    subgraph "Execution"
        SubCmd["Execute Subsystem<br/>Function"]
        Output["Buffer Output<br/>in RCons"]
    end
    
    Input --> Parser
    Parser --> Quote
    Quote --> TmpSeek
    TmpSeek --> CmdTable
    CmdTable --> CmdFile
    
    CmdFile --> CmdAnal
    CmdFile --> CmdPrint
    CmdFile --> CmdDebug
    CmdFile --> CmdWrite
    CmdFile --> CmdOther
    
    CmdAnal --> SubCmd
    CmdPrint --> SubCmd
    CmdDebug --> SubCmd
    CmdWrite --> SubCmd
    CmdOther --> SubCmd
    
    SubCmd --> Output
    Output --> Grep
    Grep --> Pipe
    Pipe --> Chain
```

Sources: [libr/core/cmd.c:1-200](), [libr/core/cmd.c:21-46]()

### Command Special Characters

The command parser recognizes several special character sequences with specific semantics defined in [libr/core/cmd.c:21-22]():

| Operator | Syntax | Function | Implementation |
|----------|--------|----------|----------------|
| **Temporal Seek** | `cmd @ addr` | Execute command at address, restore offset | `r_core_cmd_subst_i()` |
| **Grep Filter** | `cmd ~ pattern` | Filter output through internal grep | Applied in RCons after execution |
| **Shell Pipe** | `cmd \| program` | Pipe output to external command | `r_cons_flush()` to pipe |
| **Command Chain** | `cmd1 ; cmd2` | Execute multiple commands sequentially | Split and execute in loop |
| **Quote Protection** | `"cmd"` or `'cmd'` | Prevent special character evaluation | Parse as literal string |
| **Numeric Repeat** | `3cmd` | Repeat command N times | Parse prefix number |

Sources: [libr/core/cmd.c:21-46](), [libr/core/cmd.c:56-120]()

### Command Module Architecture

Commands are organized into separate `.inc.c` files included into `cmd.c`, each handling a specific subsystem:

```mermaid
graph TB
    CmdMain["libr/core/cmd.c<br/>Main Dispatcher"]
    
    subgraph "Included Command Modules"
        CmdQuit["cmd_quit.inc.c<br/>q - quit"]
        CmdHash["cmd_hash.inc.c<br/># - hashing"]
        CmdDebugInc["cmd_debug.inc.c<br/>d - debugging"]
        CmdLog["cmd_log.inc.c<br/>log commands"]
        CmdFlag["cmd_flag.inc.c<br/>f - flags"]
        CmdWrite["cmd_write.inc.c<br/>w - write"]
        CmdEval["cmd_eval.inc.c<br/>e - eval"]
        CmdAnal["cmd_anal.inc.c<br/>a - analysis"]
        CmdOpen["cmd_open.inc.c<br/>o - open"]
        CmdPrint["cmd_print.inc.c<br/>p - print"]
        CmdSeek["cmd_seek.inc.c<br/>s - seek"]
        CmdSearch["cmd_search.inc.c<br/>/ - search"]
    end
    
    CmdMain --> CmdQuit
    CmdMain --> CmdHash
    CmdMain --> CmdDebugInc
    CmdMain --> CmdLog
    CmdMain --> CmdFlag
    CmdMain --> CmdWrite
    CmdMain --> CmdEval
    CmdMain --> CmdAnal
    CmdMain --> CmdOpen
    CmdMain --> CmdPrint
    CmdMain --> CmdSeek
    CmdMain --> CmdSearch
```

Sources: [libr/core/cmd.c:79-105]()

## Configuration System (RConfig)

The `RConfig` subsystem manages all configuration variables using a key-value store with type-aware setters, getters, and callback mechanisms:

```mermaid
graph TB
    subgraph "RConfig Architecture"
        Config["RConfig"]
        
        subgraph "Storage"
            HT["RHashTable<br/>config variables"]
            Node["RConfigNode<br/>individual settings"]
        end
        
        subgraph "Node Properties"
            Name["char *name"]
            Value["char *value"]
            IValue["ut64 i_value"]
            Callback["RConfigCallback setter"]
            Getter["RConfigCallback getter"]
            Options["RList *options<br/>valid values"]
            Desc["char *desc"]
        end
        
        subgraph "Common Callbacks"
            CBAnalArch["cb_analarch()<br/>switch analysis arch"]
            CBAsmBits["cb_asmbits()<br/>set instruction bits"]
            CBColor["cb_color()<br/>enable/disable color"]
            CBDebug["cb_debug_*()<br/>debug settings"]
        end
    end
    
    Config --> HT
    HT --> Node
    
    Node --> Name
    Node --> Value
    Node --> IValue
    Node --> Callback
    Node --> Getter
    Node --> Options
    Node --> Desc
    
    Callback --> CBAnalArch
    Callback --> CBAsmBits
    Callback --> CBColor
    Callback --> CBDebug
```

Sources: [libr/core/cconfig.c:8-25](), [libr/include/r_config.h]()

### Configuration Callbacks

Configuration callbacks enable reactive updates across subsystems when settings change:

| Callback Function | Configuration Variable | Action Performed |
|------------------|------------------------|------------------|
| `cb_analarch()` | `anal.arch` | Switch analysis architecture plugin |
| `cb_asmarch()` | `asm.arch` | Change assembler architecture |
| `cb_asmbits()` | `asm.bits` | Update instruction bit width |
| `cb_archbits()` | `arch.bits` | Set RArch bit configuration |
| `cb_analvars()` | `anal.vars` | Enable/disable variable analysis |
| `cb_debug_hitinfo()` | `debug.hitinfo` | Configure breakpoint hit info |

Sources: [libr/core/cconfig.c:236-246](), [libr/core/cconfig.c:91-116]()

## Console and Output System (RCons)

`RCons` manages all console I/O, including buffered output, color palettes, interactive input, and output filtering. It uses a context-based system defined in `RConsContext` [libr/include/r_cons.h:351]().

### Color Palette System

The console maintains a comprehensive color palette for syntax highlighting via the `RConsPalette` structure [libr/include/r_cons.h:163-239]().

| Palette Entry | Purpose | Configuration Variable |
|--------------|---------|----------------------|
| `pal.comment` | Comments in disassembly | `scr.color.comment` |
| `pal.jmp` | Jump instructions | `scr.color.jmp` |
| `pal.call` | Call instructions | `scr.color.call` |
| `pal.push` | Stack push operations | `scr.color.push` |
| `pal.trap` | Trap/interrupt instructions | `scr.color.trap` |
| `pal.ret` | Return instructions | `scr.color.ret` |
| `pal.flag` | Flag names | `scr.color.flag` |
| `pal.addr` | Address offsets | `scr.color.addr` |
| `pal.num` | Numeric literals | `scr.color.num` |
| `pal.reg` | Register names | `scr.color.reg` |

Sources: [libr/include/r_cons.h:163-239](), [libr/core/disasm.c:227-266]()

## Plugin System Integration

The Core Framework integrates plugins through the `RLib` and `RLibStore` architectures [libr/include/r_lib.h:128-156]().

### Core Command Plugins

Core plugins extend radare2's command namespace with custom functionality:

```mermaid
graph LR
    subgraph "RCorePlugin Structure"
        Plugin["RCorePlugin"]
        Meta["RPluginMeta<br/>name, version, license"]
        Init["init(RCorePluginSession)"]
        Fini["fini(RCorePluginSession)"]
        Call["call(RCorePluginSession, input)"]
    end
    
    Plugin --> Meta
    Plugin --> Init
    Plugin --> Fini
    Plugin --> Call
    
    subgraph "Plugin Session"
        Session["RCorePluginSession"]
        CoreRef["RCore *core"]
        PluginRef["RCorePlugin *plugin"]
        Data["void *data<br/>plugin state"]
    end
    
    Session --> CoreRef
    Session --> PluginRef
    Session --> Data
```

Sources: [libr/include/r_core.h:107-112]()

## Visual Modes and UI

The Core Framework provides several visual modes for interactive exploration:

| Visual Mode | Entry Command | Description | Implementation |
|------------|---------------|-------------|----------------|
| **Visual Mode** | `V` | Hex/disasm browser | [libr/core/visual.c]() |
| **Visual Panels** | `V!` or `!` in visual | Multi-panel layout | [libr/core/panels.c]() |
| **Visual Graph** | `VV` or `agfv` | Interactive CFG | [libr/core/agraph.c]() |

Sources: [libr/core/visual.c:22-93](), [libr/core/panels.c:119-180]()

### Visual State Management

The `RCoreVisual` structure maintains visual mode state [libr/include/r_core.h:240-290]().

```mermaid
graph TB
    subgraph "RCoreVisual State"
        Visual["RCoreVisual"]
        
        subgraph "Mode Configuration"
            PrintIdx["printidx<br/>print mode"]
            DisMode["disMode<br/>disassembly mode"]
            HexMode["hexMode<br/>hex display format"]
        end
        
        subgraph "Layout State"
            Tabs["RList *tabs<br/>visual tabs"]
            SplitView["splitView<br/>split screen"]
            SplitPtr["splitPtr<br/>split offset"]
        end
        
        subgraph "Display Config"
            Blocksize["blocksize"]
            AutoBlockSize["autoblocksize"]
            SnowMode["snowMode"]
        end
    end
    
    Visual --> PrintIdx
    Visual --> DisMode
    Visual --> HexMode
    Visual --> Tabs
    Visual --> SplitView
    Visual --> SplitPtr
    Visual --> Blocksize
    Visual --> AutoBlockSize
    Visual --> SnowMode
```

Sources: [libr/include/r_core.h:240-290]()

## Summary

The Core Framework provides:

1. **Central Context**: `RCore` structure integrating all subsystems.
2. **Command Processing**: Multi-stage pipeline with special character handling via `cmd_*.inc.c` modules.
3. **Configuration**: Reactive key-value system (`RConfig`) with callbacks for cross-subsystem propagation.
4. **Console I/O**: Buffered output (`RCons`) with syntax highlighting via `RConsPalette`.
5. **Plugin Integration**: Dynamic loading of core command plugins through `RLib`.
6. **Visual Modes**: Interactive exploration interfaces including Panels and Visual modes.

Sources: [libr/core/cmd.c:1-105](), [libr/core/core.c:1-200](), [libr/core/cconfig.c:1-116](), [libr/include/r_core.h:1-300]()

---


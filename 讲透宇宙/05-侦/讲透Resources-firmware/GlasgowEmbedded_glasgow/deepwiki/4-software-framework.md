<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 4 Software Framework · fetched 2026-11-16 -->

# Software Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/abstract.py](software/glasgow/abstract.py)
- [software/glasgow/applet/__init__.py](software/glasgow/applet/__init__.py)
- [software/glasgow/cli.py](software/glasgow/cli.py)
- [software/glasgow/hardware/assembly.py](software/glasgow/hardware/assembly.py)
- [software/glasgow/legacy.py](software/glasgow/legacy.py)
- [software/glasgow/simulation/assembly.py](software/glasgow/simulation/assembly.py)

</details>



The Glasgow software framework provides the core architecture for building specialized interface applets that communicate with target hardware through the Glasgow device. This framework encompasses the plugin system for applet discovery, hardware abstraction layers that support both real devices and simulation, and the communication infrastructure for data transfer and control.

For information about specific applets that implement communication protocols, see [Interface Applets](#5). For details about the command-line interface that uses this framework, see [Command Line Interface](#4.1).

## System Architecture Overview

The software framework implements a layered architecture that abstracts hardware details while providing efficient communication channels:

```mermaid
graph TD
    subgraph "Plugin Discovery"
        EP["Entry Points<br/>glasgow.applet.*"]
        PMeta["PluginMetadata<br/>GROUP_NAME"]
        OOT["Out-of-Tree<br/>External Plugins"]
    end
    
    subgraph "Applet Framework"
        GAV2["GlasgowAppletV2<br/>Base Class"]
        GAArgs["GlasgowAppletArguments<br/>Pin/Voltage Args"]
        GATool["GlasgowAppletTool<br/>Offline Tools"]
    end
    
    subgraph "Abstract Layer"
        AbstractAsm["AbstractAssembly<br/>Common Interface"]
        AbstractPipes["AbstractInPipe<br/>AbstractOutPipe<br/>AbstractInOutPipe"]
        AbstractRegs["AbstractRORegister<br/>AbstractRWRegister"]
    end
    
    subgraph "Hardware Implementation"
        HWAsm["HardwareAssembly<br/>Real Device"]
        HWPipes["HardwareInPipe<br/>HardwareOutPipe<br/>HardwareInOutPipe"]
        HWRegs["HardwareRORegister<br/>HardwareRWRegister"]
    end
    
    subgraph "Simulation Implementation"
        SimAsm["SimulationAssembly<br/>Testing"]
        SimPipes["SimulationPipe<br/>Combined I/O"]
        SimRegs["SimulationRORegister<br/>SimulationRWRegister"]
    end
    
    subgraph "Communication Support"
        TQ["TaskQueue<br/>Async Pipeline"]
        CFIFO["ChunkedFIFO<br/>Zero-Copy Buffer"]
        Legacy["DeprecatedTarget<br/>DeprecatedMultiplexer"]
    end
    
    EP --> PMeta
    OOT --> PMeta
    PMeta --> GAV2
    GAV2 --> GAArgs
    GAV2 --> AbstractAsm
    
    AbstractAsm --> HWAsm
    AbstractAsm --> SimAsm
    AbstractPipes --> HWPipes
    AbstractPipes --> SimPipes
    AbstractRegs --> HWRegs
    AbstractRegs --> SimRegs
    
    HWPipes --> TQ
    HWPipes --> CFIFO
    GAV2 -.-> GATool
    GAV2 -.-> Legacy
    
    style EP fill:#e1f5fe
    style GAV2 fill:#f3e5f5
    style AbstractAsm fill:#e8f5e8
    style TQ fill:#fff3e0
```

**Sources:** [software/glasgow/applet/__init__.py:1-396](), [software/glasgow/abstract.py:1-352](), [software/glasgow/hardware/assembly.py:1-823](), [software/glasgow/simulation/assembly.py:1-267]()

## Applet Plugin System

The framework uses Python entry points for dynamic applet discovery and loading:

### Plugin Discovery Architecture

```mermaid
graph LR
    subgraph "Entry Point Groups"
        AppletEP["glasgow.applet<br/>Main Applets"]
        ToolEP["glasgow.applet.tool<br/>Offline Tools"]
    end
    
    subgraph "Metadata Classes"
        GAMeta["GlasgowAppletMetadata<br/>GROUP_NAME='glasgow.applet'"]
        GATMeta["GlasgowAppletToolMetadata<br/>GROUP_NAME='glasgow.applet.tool'"]
    end
    
    subgraph "Base Classes"
        GAV2Base["GlasgowAppletV2<br/>preview, help, description<br/>required_revision"]
        GAToolBase["GlasgowAppletTool<br/>applet parameter"]
    end
    
    AppletEP --> GAMeta
    ToolEP --> GATMeta
    GAMeta --> GAV2Base
    GATMeta --> GAToolBase
    
    GAV2Base --> |"build()"| Assembly["AbstractAssembly"]
    GAV2Base --> |"setup()"| Device["Setup Phase"]
    GAV2Base --> |"run()"| Runtime["Runtime Phase"]
    GAV2Base --> |"repl()"| REPL["Interactive Mode"]
```

### Applet Lifecycle

The `GlasgowAppletV2` class defines the standard applet lifecycle:

| Phase | Method | Purpose |
|-------|--------|---------|
| Build | `add_build_arguments()` | Define build-time arguments |
| Build | `build()` | Configure hardware assembly |
| Setup | `add_setup_arguments()` | Define setup arguments |
| Setup | `setup()` | Initialize applet state |
| Runtime | `add_run_arguments()` | Define runtime arguments |
| Runtime | `run()` / `repl()` / `script()` | Execute applet functionality |

**Sources:** [software/glasgow/applet/__init__.py:32-141](), [software/glasgow/support/plugin.py]()

## Hardware Abstraction Layer

The abstract assembly pattern enables applets to work with both real hardware and simulation without code changes:

### Assembly Architecture

```mermaid
graph TD
    subgraph "Abstract Interface"
        AA["AbstractAssembly<br/>sys_clk_period<br/>DEFAULT_FIFO_DEPTH=512"]
        APin["add_platform_pin()<br/>add_port()<br/>add_port_group()"]
        APipe["add_in_pipe()<br/>add_out_pipe()<br/>add_inout_pipe()"]
        AReg["add_ro_register()<br/>add_rw_register()<br/>add_clock_divisor()"]
    end
    
    subgraph "Hardware Implementation"
        HA["HardwareAssembly<br/>_HEALTH_ADDR=0x00<br/>_PIPE_RST_ADDR=0x01"]
        HPin["GlasgowPin → io.PortLike<br/>FXMA108BQX Buffers"]
        HPipe["HardwareInPipe<br/>HardwareOutPipe<br/>USB Bulk Transfers"]
        HReg["I2CRegisters<br/>HardwareRWRegister"]
    end
    
    subgraph "Simulation Implementation"
        SA["SimulationAssembly<br/>sys_clk_period=1/1000000"]
        SPin["io.SimulationPort<br/>Jumper Connections"]
        SPipe["SimulationPipe<br/>bytearray Buffers"]
        SReg["Signal Direct Access<br/>ctx.get()/ctx.set()"]
    end
    
    AA --> APin
    AA --> APipe
    AA --> AReg
    
    APin --> HPin
    APin --> SPin
    APipe --> HPipe
    APipe --> SPipe
    AReg --> HReg
    AReg --> SReg
    
    HA --> |"artifact()"| GBP["GlasgowBuildPlan<br/>Bitstream Generation"]
    SA --> |"run()"| Sim["Amaranth Simulator<br/>VCD Output"]
```

### Pin and Port Management

The framework provides flexible pin assignment through `GlasgowPin` parsing and `GlasgowAppletArguments`:

```mermaid
graph LR
    subgraph "Pin Specification"
        PinStr["Pin String<br/>'A0,B1:3,A7#'"]
        PinParse["GlasgowPin.parse()<br/>port, number, invert"]
        PinObj["GlasgowPin Objects<br/>A0, B1, B2, B3, A7#"]
    end
    
    subgraph "Argument Processing"
        GAArgs["GlasgowAppletArguments<br/>add_pins_argument()"]
        VoltArgs["add_voltage_argument()<br/>GlasgowVio.parse()"]
        FreePins["_free_pins<br/>Auto-allocation"]
    end
    
    subgraph "Hardware Mapping"
        PlatPin["Platform Pin<br/>glasgow_pins"]
        IOPort["io.PortLike<br/>Amaranth I/O"]
        Buffers["Level Translation<br/>Pull Resistors"]
    end
    
    PinStr --> PinParse
    PinParse --> PinObj
    PinObj --> GAArgs
    GAArgs --> VoltArgs
    GAArgs --> FreePins
    
    GAArgs --> PlatPin
    PlatPin --> IOPort
    IOPort --> Buffers
```

**Sources:** [software/glasgow/abstract.py:99-352](), [software/glasgow/hardware/assembly.py:449-823](), [software/glasgow/simulation/assembly.py:90-267]()

## Communication Infrastructure

The framework provides high-performance, async communication channels through pipes and registers:

### Pipe Architecture

```mermaid
graph TD
    subgraph "Abstract Pipes"
        AIP["AbstractInPipe<br/>recv(), recv_until()<br/>readable property"]
        AOP["AbstractOutPipe<br/>send(), flush()<br/>writable property"]
        AIOP["AbstractInOutPipe<br/>Combined Interface"]
    end
    
    subgraph "Hardware Pipes"
        HIP["HardwareInPipe<br/>_in_buffer_size<br/>_in_tasks: TaskQueue"]
        HOP["HardwareOutPipe<br/>_out_buffer_size<br/>_out_tasks: TaskQueue"]
        HIOP["HardwareInOutPipe<br/>Dual Interface"]
    end
    
    subgraph "USB Layer"
        USB["USB Bulk Transfers<br/>_packets_per_xfer=128<br/>_xfers_per_queue=32"]
        FIFO["ChunkedFIFO<br/>Zero-copy Buffering"]
        TQ["TaskQueue<br/>Pipelined Operations"]
    end
    
    subgraph "Simulation Pipes"
        SP["SimulationPipe<br/>_i_buffer, _o_buffer<br/>bytearray Storage"]
        ST["stream_get(), stream_put()<br/>Amaranth Stream Interface"]
    end
    
    AIP --> HIP
    AOP --> HOP
    AIOP --> HIOP
    
    HIP --> USB
    HOP --> USB
    USB --> FIFO
    USB --> TQ
    
    AIP --> SP
    AOP --> SP
    SP --> ST
```

### Register System

Hardware control is managed through I2C registers with async access patterns:

```mermaid
graph LR
    subgraph "Abstract Registers"
        ARO["AbstractRORegister<br/>get(), shape"]
        ARW["AbstractRWRegister<br/>set(), __await__()"]
    end
    
    subgraph "Hardware Registers"
        HRO["HardwareRORegister<br/>I2C Read Access"]
        HRW["HardwareRWRegister<br/>I2C Write Access"]
        I2CRegs["I2CRegisters<br/>Address Mapping"]
    end
    
    subgraph "Special Registers"
        Health["HEALTH_ADDR=0x00<br/>0xa5 Constant"]
        PipeRst["PIPE_RST_ADDR=0x01<br/>Per-Endpoint Reset"]
        ClkDiv["ClockDivisor<br/>Frequency Control"]
    end
    
    ARO --> HRO
    ARW --> HRW
    HRO --> I2CRegs
    HRW --> I2CRegs
    
    I2CRegs --> Health
    I2CRegs --> PipeRst
    ARW --> ClkDiv
```

**Sources:** [software/glasgow/hardware/assembly.py:87-447](), [software/glasgow/support/task_queue.py:1-115](), [software/glasgow/support/chunked_fifo.py:1-128]()

## Async Operation Management

The `TaskQueue` class provides efficient pipelining for high-throughput operations:

| Method | Purpose |
|--------|---------|
| `submit(coro)` | Queue async operation |
| `wait_one()` | Wait for next completion |
| `wait_all()` | Wait for all completions |
| `cancel()` | Cancel all operations |
| `poll()` | Check for completed tasks |

The `ChunkedFIFO` enables zero-copy buffering with these key features:

- Discontiguous storage without data copying
- `read()` and `read_until()` methods for flexible consumption
- Automatic memory view management
- Statistics tracking for performance analysis

**Sources:** [software/glasgow/support/task_queue.py:9-115](), [software/glasgow/support/chunked_fifo.py:7-128]()

## Legacy Compatibility

The framework maintains backward compatibility through deprecated wrapper classes:

```mermaid
graph LR
    subgraph "Legacy Interface"
        DT["DeprecatedTarget<br/>platform, sys_clk_freq"]
        DR["DeprecatedRegisters<br/>add_ro(), add_rw()"]
        DM["DeprecatedMultiplexer<br/>claim_interface()"]
    end
    
    subgraph "Legacy Pipes"
        DMI["DeprecatedMultiplexerInterface<br/>get_in_fifo(), get_out_fifo()"]
        DDI["DeprecatedDemultiplexerInterface<br/>read(), write(), flush()"]
        FRP["DeprecatedFIFOReadPort<br/>r_data, r_rdy, r_en"]
        FWP["DeprecatedFIFOWritePort<br/>w_data, w_en, w_rdy"]
    end
    
    subgraph "Modern Framework"
        AA["AbstractAssembly<br/>Current API"]
        Pipes["Modern Pipe Classes"]
    end
    
    DT --> DR
    DT --> DM
    DM --> DMI
    DMI --> FRP
    DMI --> FWP
    DMI --> DDI
    
    DT -.-> AA
    FRP -.-> Pipes
    FWP -.-> Pipes
```

Legacy applets using the old API are automatically wrapped to work with the modern framework while maintaining their original interface contracts.

**Sources:** [software/glasgow/legacy.py:1-279](), [software/glasgow/applet/_legacy.py]()

---


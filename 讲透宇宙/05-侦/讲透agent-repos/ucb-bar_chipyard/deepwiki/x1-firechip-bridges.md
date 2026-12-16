<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · extra page FireChip Bridges · fetched 2026-11-19 -->

# FireChip Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala](generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala)
- [generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc](generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h](generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/test/dwarftest.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/test/dwarftest.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc)
- [generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h](generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h)
- [generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala](generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala)
- [generators/firechip/chip/src/main/scala/BridgeBinders.scala](generators/firechip/chip/src/main/scala/BridgeBinders.scala)
- [generators/firechip/chip/src/main/scala/TargetConfigs.scala](generators/firechip/chip/src/main/scala/TargetConfigs.scala)
- [generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala](generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala)

</details>



## Purpose and Scope

The `generators/firechip` subprojects provide the integration layer between Chipyard-based SoC designs and FireSim (specifically Golden Gate, FireSim's compiler/simulation generator). FireChip bridges enable cycle-accurate or decoupled FPGA-accelerated simulation of target SoC peripherals (such as UART, block devices, NICs, serial links, debug modules, memory systems, and custom cross-chip interfaces) by instantiating host-target communication channels, Chisel bridge stubs, C++ driver routines, and configuration binders.

Sources: `generators/firechip/chip/src/main/scala/TargetConfigs.scala:1-146`(), `generators/firechip/chip/src/main/scala/BridgeBinders.scala:1-179`()

---

## Architecture & Directory Layout

The `generators/firechip` package is organized into four primary subprojects corresponding to distinct phases of bridge synthesis and simulation:

1. **`bridgeinterfaces`**: Defines target-side Chisel `Bundle` classes and interfaces (e.g., `CTCBridgeTargetIO`) that tap into target IO structures.
2. **`bridgestubs`**: Contains Chisel `BlackBox` stubs that connect to target interfaces and expose FireSim `HostPort` interfaces, along with C++ simulation drivers (`bridgestubs/src/main/cc/bridges/`).
3. **`goldengateimplementations`**: Implements the Golden Gate widget logic in Chisel (e.g., `CTCBridgeModule`, adapters, and FIFOs) that translates host-side streaming data into target-side protocol transactions.
4. **`chip`**: Defines CDE configuration fragments (`TargetConfigs.scala`) and FireSim harness binders (`BridgeBinders.scala`) to assemble the bridge infrastructure into full system designs.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TargetSoC["Target SoC Peripherals"]
        BridgeStub["Chisel Bridge Stub"]
        GoldenGateWidget["Golden Gate Widget Module"]
        CPUDriver["C++ Simulation Driver"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BridgeTargetIO["generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27"]
        BlackBoxStub["generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26"]
        GGModule["generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-172"]
        CppDriver["generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-117"]
    end

    TargetSoC --> BridgeTargetIO
    BridgeStub --> BlackBoxStub
    GoldenGateWidget --> GGModule
    CPUDriver --> CppDriver
```

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`(), `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26`(), `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-172`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-117`()

---

## Target Configurations (`TargetConfigs.scala`)

The `firechip.chip` package supplies CDE configurations that tune target SoCs specifically for FireSim simulation requirements, such as disabling incompatible hardware features, adjusting clock frequencies, and injecting bridge support.

- **`WithoutClockGating`**: Disables target clock-gating primitives because they interfere with Golden Gate's FAME-1 transformation passes (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:25-28`()).
- **`WithFireSimHarnessClockBridgeInstantiator`**: Configures the test harness to use `FireSimClockBridgeInstantiator` for managing decoupled clock domains (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:31-33`()).
- **`WithFireSimDesignTweaks`**: Applies core design requirements for FireSim, including disabling clock taps, narrowing the Serial TL interface width to `4`, expanding UART FIFO depths to `256` entries, adding trace IO, and incorporating block device support (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:75-92`()).
- **`WithFireSimHighPerfClocking`**: Establishes high-performance multi-clock domains (e.g., `3.2 GHz` uncore buses and a separate `1 GHz` memory bus domain for FASED timing models) (`generators/firechip/chip/src/main/scala/TargetConfigs.scala:95-114`()).

Sources: `generators/firechip/chip/src/main/scala/TargetConfigs.scala:25-114`()

---

## Bridge Binders (`BridgeBinders.scala`)

Harness binders map target-level IO ports exposed by the SoC generator to specific FireSim bridge stubs within the `FireSim` test harness (`th`).

| Binder Class Name | Target Port Type | Associated Bridge Stub / Action | Source Location |
| :--- | :--- | :--- | :--- |
| `WithTSIBridgeAndHarnessRAMOverSerialTL` | `SerialTLPort` | Instantiates `SerialRAM` and attaches `TSIBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:59-77`() |
| `WithCTCBridge` | `CTCPort` | Connects chip-to-chip interfaces to `CTCBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:79-87`() |
| `WithDMIBridge` | `DMIPort` | Attaches `DMIBridge` for debug module access | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:89-100`() |
| `WithNICBridge` | `NICPort` | Attaches `NICBridge` for Ethernet simulation | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:102-106`() |
| `WithUARTBridge` | `UARTPort` | Requests a synchronized UART clock and instantiates `UARTBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:108-112`() |
| `WithBlockDeviceBridge` | `BlockDevicePort` | Connects block device queues to `BlockDevBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:114-118`() |
| `WithFASEDBridge` | `AXI4MemPort` | Converts AXI4 memory ports to Nasti IO and instantiates `FASEDBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:121-134`() |
| `WithTracerVBridge` | `TracePort` | Maps tile trace outputs to `TracerVBridge` | `generators/firechip/chip/src/main/scala/BridgeBinders.scala:136-140`() |

Sources: `generators/firechip/chip/src/main/scala/BridgeBinders.scala:59-140`()

---

## Bridge Implementation Case Study: Chip-to-Chip (CTC) Bridge

The Chip-to-Chip (CTC) bridge serves as a concrete reference for how data flows from target logic through the bridge interface, Golden Gate widget, host streaming engine, and into the C++ driver.

### Data Flow Diagram

```mermaid
graph LR
    subgraph TargetSoC ["Target SoC Domain"]
        CTCIOCore["CTCBridgeTargetIO generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23"]
    end

    subgraph GoldenGate ["Golden Gate Widget Domain"]
        BlackBox["CTCBridge BlackBox generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14"]
        Widget["CTCBridgeModule generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101"]
        Adapter["CTCToHostAdapter / HostToCTCAdapter generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34"]
    end

    subgraph HostDriver ["Host Driver Domain"]
        StreamEngine["StreamEngine"]
        CppBridge["ctc_t Driver generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26"]
    end

    CTCIOCore --> BlackBox
    BlackBox --> Widget
    Widget --> Adapter
    Adapter --> StreamEngine
    StreamEngine --> CppBridge
```

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`(), `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-26`(), `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34-103`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:26-37`()

### 1. Bridge Interface (`bridgeinterfaces`)
The target interface defines decoupled flit channels for client and manager sub-interfaces:
- `CTCBridgeTargetIO` wraps `CTCBridgeIO` with a target clock and reset (`generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:23-27`()).
- `CTC` object defines the standard `WIDTH = 32` (`generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:19-21`()).

Sources: `generators/firechip/bridgeinterfaces/src/main/scala/CTC.scala:1-27`()

### 2. Bridge Stub (`bridgestubs`)
The Chisel `BlackBox` stub exposes the target IO and wraps it in a FireSim `HostPort`:
- `CTCBridge` extends `BlackBox` with `Bridge[HostPortIO[CTCBridgeTargetIO]]` (`generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:14-16`()).
- The companion object `CTCBridge.apply` wires target interface signals to the black box IO ports (`generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:28-53`()).

Sources: `generators/firechip/bridgestubs/src/main/scala/ctc/CTCBridge.scala:1-54`()

### 3. Golden Gate Implementation (`goldengateimplementations`)
`CTCBridgeModule` implements the FPGA-synthesizable bridge widget:
- Mixes in `StreamToHostCPU` and `StreamFromHostCPU` traits to use FireSim's streaming engines (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:101-103`()).
- Uses `CTCToHostAdapter` and `HostToCTCAdapter` to pack 32-bit tokens into 512-bit PCIe-width packets (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:34-99`()).
- Emits C++ constructor generation metadata pointing to `ctc_t` (`generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:159-171`()).

Sources: `generators/firechip/goldengateimplementations/src/main/scala/CTCBridge.scala:1-172`()

### 4. C++ Simulation Driver (`bridgestubs/src/main/cc/bridges/ctc.cc`)
The `ctc_t` class drives the simulation runtime on the host:
- Parses plusargs (`+macaddr`, `+connectid`, `+fifofile`, `+ctclatency`) to configure multi-chip FIFO interconnects (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:39-110`()).
- `init()` opens named pipes (FIFOs) for inter-simulator communication and primes the token stream (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:123-155`()).
- `tick()` pulls tokens from the target simulation stream, writes them to the peer chip's FIFO, reads response tokens from its own FIFO, and pushes them back into the target stream (`generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:157-199`()).

Sources: `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.cc:1-199`(), `generators/firechip/bridgestubs/src/main/cc/bridges/ctc.h:22-55`()

---

## TracerV and DWARF/ELF Parsing Support

FireChip includes host-side TracerV C++ utility classes that parse ELF files and DWARF debugging information to decode target program execution counters and correlate PC addresses with source functions/symbols.

- **`elf_t`**: Manages libelf descriptors (`elf_begin`, `elf_memory`), iterates over ELF section headers, extracts executable sections, and parses symbol tables (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc:32-173`()).
- **`dwarf_t`**: Manages libdwarf handles (`dwarf_init_b`), walks compilation units (`dwarf_next_cu_header_d`), extracts subprograms (`DW_TAG_subprogram`), and records call sites for trace analysis (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:44-167`()).
- **`subroutine_map` / `subroutine_find`**: Maps instruction addresses to `subroutine_t` metadata structures for fast PC lookup during trace logging (`generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:215-226`()).

Sources: `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.cc:1-173`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.cc:1-226`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_dwarf.h:1-65`(), `generators/firechip/bridgestubs/src/main/cc/bridges/tracerv/tracerv_elf.h:1-23`()

---


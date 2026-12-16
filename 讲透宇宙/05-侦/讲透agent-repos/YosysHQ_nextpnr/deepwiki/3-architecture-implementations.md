<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 3 Architecture Implementations · fetched 2026-11-19 -->

# Architecture Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/relptr.h](common/kernel/relptr.h)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [gui/machxo2/mainwindow.cc](gui/machxo2/mainwindow.cc)
- [himbaechel/uarch/gowin/constids.inc](himbaechel/uarch/gowin/constids.inc)
- [himbaechel/uarch/gowin/cst.cc](himbaechel/uarch/gowin/cst.cc)
- [himbaechel/uarch/gowin/globals.cc](himbaechel/uarch/gowin/globals.cc)
- [himbaechel/uarch/gowin/gowin.cc](himbaechel/uarch/gowin/gowin.cc)
- [himbaechel/uarch/gowin/gowin.h](himbaechel/uarch/gowin/gowin.h)
- [himbaechel/uarch/gowin/gowin_arch_gen.py](himbaechel/uarch/gowin/gowin_arch_gen.py)
- [himbaechel/uarch/gowin/gowin_utils.cc](himbaechel/uarch/gowin/gowin_utils.cc)
- [himbaechel/uarch/gowin/gowin_utils.h](himbaechel/uarch/gowin/gowin_utils.h)
- [himbaechel/uarch/gowin/pack.cc](himbaechel/uarch/gowin/pack.cc)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)
- [machxo2/arch.cc](machxo2/arch.cc)
- [machxo2/arch.h](machxo2/arch.h)
- [machxo2/arch_place.cc](machxo2/arch_place.cc)
- [machxo2/archdefs.h](machxo2/archdefs.h)
- [machxo2/baseconfigs.cc](machxo2/baseconfigs.cc)
- [machxo2/bitstream.cc](machxo2/bitstream.cc)
- [machxo2/cells.cc](machxo2/cells.cc)
- [machxo2/cells.h](machxo2/cells.h)
- [machxo2/constids.inc](machxo2/constids.inc)
- [machxo2/facade_import.py](machxo2/facade_import.py)
- [machxo2/lpf.cc](machxo2/lpf.cc)
- [machxo2/machxo2_available.h.in](machxo2/machxo2_available.h.in)
- [machxo2/main.cc](machxo2/main.cc)
- [machxo2/pack.cc](machxo2/pack.cc)
- [mistral/arch.cc](mistral/arch.cc)
- [mistral/arch.h](mistral/arch.h)
- [mistral/archdefs.cc](mistral/archdefs.cc)
- [mistral/archdefs.h](mistral/archdefs.h)
- [mistral/bitstream.cc](mistral/bitstream.cc)
- [mistral/constids.inc](mistral/constids.inc)
- [mistral/delay.cc](mistral/delay.cc)
- [mistral/globals.cc](mistral/globals.cc)
- [mistral/io.cc](mistral/io.cc)
- [mistral/lab.cc](mistral/lab.cc)
- [mistral/m10k.cc](mistral/m10k.cc)
- [mistral/main.cc](mistral/main.cc)
- [mistral/pack.cc](mistral/pack.cc)
- [mistral/pins.cc](mistral/pins.cc)
- [mistral/qsf.cc](mistral/qsf.cc)
- [nexus/arch.cc](nexus/arch.cc)
- [nexus/arch.h](nexus/arch.h)
- [nexus/arch_place.cc](nexus/arch_place.cc)
- [nexus/archdefs.h](nexus/archdefs.h)
- [nexus/bba_version.inc](nexus/bba_version.inc)
- [nexus/constids.inc](nexus/constids.inc)
- [nexus/fasm.cc](nexus/fasm.cc)
- [nexus/global.cc](nexus/global.cc)
- [nexus/io.cc](nexus/io.cc)
- [nexus/main.cc](nexus/main.cc)
- [nexus/pack.cc](nexus/pack.cc)
- [nexus/pdc.cc](nexus/pdc.cc)
- [nexus/pins.cc](nexus/pins.cc)
- [nexus/post_place.cc](nexus/post_place.cc)

</details>



This document explains how different FPGA architectures are implemented in nextpnr. It describes the framework for adding support for new FPGA families and how existing architectures are organized. For information about specific architecture details, see the respective architecture-specific pages like [ECP5 Architecture](#3.1), [iCE40 Architecture](#3.2), or [Nexus Architecture](#3.3).

## Architecture Class Structure

The nextpnr codebase uses a flexible approach to support different FPGA architectures. Each architecture implements the Architecture API defined by the base system, specializing it for the specific needs and capabilities of that FPGA family.

```mermaid
classDiagram
    class BaseArch {
        +init_cell_types()
        +init_bel_buckets()
        +getChipName()
        +archArgs()
        +place()
        +route()
        +createArch()
    }
    
    class ArchAPI {
        +getBelByName()
        +getWireByName()
        +getPipByName()
        +checkBelAvail()
        +getBoundBelCell()
        +estimateDelay()
    }
    
    class Arch_ICE40 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        -getChipName()
        +place()
        +route()
    }
    
    class Arch_ECP5 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        -speed_grade: SpeedGradePOD*
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_Nexus {
        -chip_info: ChipInfoPOD*
        -speed_grade
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_MachXO2 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_Himbaechel {
        -api: HimbaechelAPI*
        +getChipName()
        +place()
        +route()
    }
    
    ArchAPI <|-- BaseArch
    BaseArch <|-- Arch_ICE40
    BaseArch <|-- Arch_ECP5
    BaseArch <|-- Arch_Nexus
    BaseArch <|-- Arch_MachXO2
    BaseArch <|-- Arch_Himbaechel
    
    note for BaseArch "Common architecture interface"
    note for Arch_ICE40 "Lattice iCE40 implementation"
    note for Arch_ECP5 "Lattice ECP5 implementation"
    note for Arch_Nexus "Lattice Nexus implementation"
    note for Arch_MachXO2 "Lattice MachXO2 implementation"
    note for Arch_Himbaechel "Framework for multiple vendors"
```

Sources: [ecp5/arch.h:446-472](), [ice40/arch.h:397-429](), [nexus/arch.h:246-293](), [machxo2/arch.h:344-372]()

## ChipDB and Architecture Data

Each architecture implementation loads and uses its own chip database (ChipDB) that contains details about the FPGA's structure. The ChipDB includes information about bels, wires, pips, timing characteristics, and other architecture-specific details.

```mermaid
flowchart TD
    subgraph "ChipDB Generation"
        chipdb_py["Architecture-specific\nChipDB Generator"]
        bba_file["BBA Files"]
        bbasm["bbasm Compiler"]
        binary_db["Binary ChipDB"]
        
        chipdb_py --> bba_file
        bba_file --> bbasm
        bbasm --> binary_db
    end
    
    subgraph "Runtime Loading"
        binary_db --> get_chip_info["get_chip_info()"]
        get_chip_info --> arch_constructor["Arch Constructor"]
        arch_constructor --> loaded_chipdb["Loaded ChipDB\nPointers"]
    end
    
    subgraph "Resource Representation"
        loaded_chipdb --> bels["Bels\n(LUTs, FFs, etc.)"]
        loaded_chipdb --> wires["Wires\n(Routing Resources)"]
        loaded_chipdb --> pips["Pips\n(Interconnect Points)"]
        loaded_chipdb --> packages["Package Info\n(Pin Mappings)"]
        loaded_chipdb --> timing["Timing Info"]
    end
```

Sources: [ecp5/arch.cc:54-72](), [ice40/arch.cc:49-70](), [nexus/arch.cc:49-65]()

### Resource Data Structures

Each architecture implements similar data structures for FPGA resources but tailors them to the specific needs and organization of the target FPGA family:

| Resource | Purpose | Key Fields |
|----------|---------|------------|
| BelId | Identifies a basic element (LUT, FF, etc.) | location (x, y), index |
| WireId | Identifies a routing wire | location (x, y), index |
| PipId | Identifies a programmable interconnect point | location (x, y), index |
| BelPin | Identifies a pin on a bel | bel, pin |
| Location | Represents a position on the FPGA | x, y |

Sources: [ecp5/arch.h:186-229](), [ice40/arch.h:228-253](), [nexus/arch.h:303-365]()

## Supported Architectures

### ECP5 Architecture

The ECP5 implementation supports Lattice's ECP5 family, including variants like LFE5U, LFE5UM, and LFE5UM5G in various sizes (12K, 25K, 45K, 85K). It handles the specialized resources of the ECP5 architecture, such as its DSP blocks, block RAMs, and IO capabilities.

The ECP5 architecture implementation includes:
- Support for different package variants
- Handling of specialized resources
- Timing-driven placement and routing
- Support for DDR inputs/outputs
- Detailed slice and LUT packing

Sources: [ecp5/arch.h:447-466](), [ecp5/arch.cc:89-195]()

### iCE40 Architecture

The iCE40 implementation supports Lattice's iCE40 family, including LP/HX variants (1K, 4K, 8K), UP variants (3K, 5K), and the newer iCE5LP series (1K, 2K, 4K). The implementation is tailored to the simple grid-based architecture of the iCE40 chips.

Key features include:
- Support for SB_LUT4 and carry chains
- SB_RAM40 block RAM support
- SB_IO configuration for different IO standards
- Global buffer and clock network handling

Sources: [ice40/arch.h:397-429](), [ice40/arch.cc:93-167]()

### Nexus Architecture

The Nexus implementation supports Lattice's CrossLink-NX and Certus-NX devices (LIFCL architecture). This is a newer architecture with a more complex structure compared to older Lattice devices.

The Nexus architecture includes:
- Support for LIFCL series
- Advanced DSP block handling
- Memory configuration for different modes
- Global routing network with branches and spines
- Specialized IO with DDR and SERDES capabilities

Sources: [nexus/arch.h:246-293](), [nexus/arch.cc:48-64]()

### MachXO2 Architecture

The MachXO2 implementation supports Lattice's MachXO2 family, which is designed for embedded applications. It handles the specific capabilities of these devices, such as their flash memory and low-power modes.

Sources: [machxo2/arch.h:344-372](), [machxo2/arch.cc:51-113]()

### Mistral Architecture

The Mistral architecture implementation supports Intel's Cyclone V FPGAs. This is a newer addition to nextpnr and demonstrates the flexibility of the architecture API.

### Himbächel Architecture

The Himbächel architecture is unique in that it provides a framework for supporting multiple different vendors' FPGA architectures through "microarchitectures". This meta-architecture delegates to specific microarchitecture implementations for different vendor families.

Current microarchitectures include:
- Gowin
- Xilinx
- NG-Ultra

Himbächel uses a plugin-based approach where each microarchitecture implements a common API that Himbächel uses to perform place and route operations.

Source: [himbaechel/uarch/gowin/gowin.h:1-17](), [himbaechel/uarch/gowin/gowin.cc:22-60]()

## Architecture API Implementation

Each architecture must implement a common set of methods defined in the Architecture API. These methods enable nextpnr's core algorithms to work with the specific details of each FPGA family.

```mermaid
sequenceDiagram
    participant Core as "nextpnr Core"
    participant Arch as "Architecture Implementation"
    participant ChipDB as "Chip Database"
    
    Core->>Arch: create(ArchArgs)
    Arch->>ChipDB: load()
    ChipDB-->>Arch: chip_info, package_info
    
    Core->>Arch: place()
    activate Arch
    Arch->>Arch: pack_luts()
    Arch->>Arch: pack_ffs()
    Arch->>Arch: pack_io()
    Arch->>Core: placement result
    deactivate Arch
    
    Core->>Arch: route()
    activate Arch
    Arch->>Arch: route_globals()
    Arch->>Arch: route_nets()
    Arch->>Core: routing result
    deactivate Arch
    
    Core->>Arch: getBelsByTile(x,y)
    Arch-->>Core: BelRange
    
    Core->>Arch: getWiresByTile(x,y)
    Arch-->>Core: WireRange
    
    Core->>Arch: getPipsByTile(x,y)
    Arch-->>Core: PipRange
```

Key API methods that each architecture must implement include:

1. Resource queries
   - `getBelByName()` - Get a BelId from its name
   - `getWireByName()` - Get a WireId from its name
   - `getPipByName()` - Get a PipId from its name
   - `getBelsByTile()` - Get all Bels in a tile

2. Element binding
   - `bindBel()` - Bind a cell to a Bel
   - `unbindBel()` - Unbind a cell from a Bel
   - `bindWire()` - Bind a net to a Wire
   - `unbindWire()` - Unbind a net from a Wire

3. Timing analysis
   - `estimateDelay()` - Estimate delay between points
   - `predictDelay()` - Predict delay for placement
   - `getCellDelay()` - Get delay through a cell

4. Place and route
   - `place()` - Place cells onto Bels
   - `route()` - Route nets through Pips

Sources: [ecp5/arch.cc:636-709](), [ice40/arch.cc:636-742](), [nexus/arch.cc:1005-1038]()

## Packing Implementation

Each architecture provides specialized packing algorithms to map logical elements to the physical resources of the FPGA. This involves combining LUTs, flip-flops, and other elements into the basic tiles of the architecture.

```mermaid
flowchart TD
    netlist["Input Netlist\n(JSON Format)"] --> |load| ctx["Context"]
    ctx --> |pack| packer["Architecture Packer"]
    
    subgraph "Architecture Packing"
        packer --> pack_constants["Pack Constants"]
        packer --> pack_luts["Pack LUTs"]
        packer --> pack_ffs["Pack FFs"]
        packer --> pack_carries["Pack Carry Chains"]
        packer --> pack_io["Pack IO"]
        packer --> pack_rams["Pack RAMs"]
        packer --> promote_globals["Promote Globals"]
    end
    
    subgraph "Clustered Cells"
        pack_luts --> luts["LUT Cells"]
        pack_ffs --> ffs["FF Cells"]
        pack_luts --> lut5["LUT5+ Cells"]
        pack_carries --> carries["Carry Cells"]
        pack_io --> io["IO Cells"]
        pack_rams --> rams["RAM Cells"]
    end
```

The packing process typically involves:

1. Identifying cells that can be combined (e.g., LUTs and FFs that can share a slice)
2. Creating constraints to ensure these cells are placed together
3. Handling specialized resources (e.g., carry chains, RAMs, IOs)
4. Mapping logical cells to architecture-specific cells (e.g., `LUT4` to `TRELLIS_COMB`)

For example, in ECP5:
- `pack_luts()` converts logical LUTs to `TRELLIS_COMB` cells
- `pack_ffs()` pairs flip-flops with LUTs where possible
- `pack_io()` handles IO buffer insertion and configuration

Sources: [ecp5/pack.cc:117-126](), [ecp5/pack.cc:229-282](), [nexus/pack.cc:213-235]()

## Place and Route

Each architecture implements its own versions of the place and route algorithms, tailoring them to the specific constraints and capabilities of the FPGA family.

### Placement

The placement implementation typically builds on common algorithms like simulated annealing or heap-based analytical placement, but adds architecture-specific cost functions and constraints.

For example, in ECP5:
```cpp
bool Arch::place()
{
    std::string placer = str_or_default(settings, id_placer, defaultPlacer);

    if (placer == "heap") {
        PlacerHeapCfg cfg(getCtx());
        // ECP5-specific configuration
        cfg.criticalityExponent = 4;
        cfg.ioBufTypes.insert(id_TRELLIS_IO);
        // ...
        if (!placer_heap(getCtx(), cfg))
            return false;
    } else if (placer == "sa") {
        if (!placer1(getCtx(), Placer1Cfg(getCtx())))
            return false;
    } else {
        log_error("ECP5 architecture does not support placer '%s'\n", placer.c_str());
    }
    
    // Post-placement fixes
    remap_dsp_blocks();
    
    return true;
}
```

Sources: [ecp5/arch.cc:636-684](), [ice40/arch.cc:644-725](), [nexus/arch.cc:1005-1022]()

### Routing

The routing implementation handles architecture-specific routing resources and constraints. This typically involves:

1. Routing global networks first (e.g., clocks, resets)
2. Using one of several routing algorithms depending on the complexity
3. Handling architecture-specific routing constraints

For example:
```cpp
bool Arch::route()
{
    std::string router = str_or_default(settings, id_router, defaultRouter);
    
    // Architecture-specific pre-routing setup
    route_ecp5_globals(getCtx());
    
    if (router == "router1") {
        result = router1(getCtx(), Router1Cfg(getCtx()));
    } else if (router == "router2") {
        router2(getCtx(), Router2Cfg(getCtx()));
        result = true;
    } else {
        log_error("Architecture does not support router '%s'\n", router.c_str());
    }
    
    return result;
}
```

Sources: [ecp5/arch.cc:686-709](), [ice40/arch.cc:727-742](), [nexus/arch.cc:1024-1038]()

## Adding a New Architecture

To add a new architecture to nextpnr, you need to:

1. Create a new directory for your architecture
2. Implement the `Arch` class that inherits from `BaseArch<ArchRanges>`
3. Define the chip database format and create a generator
4. Implement all required methods of the Architecture API
5. Implement architecture-specific packing, placement, and routing optimizations
6. Add the new architecture to the build system

The most straightforward approach is to study an existing architecture implementation (like iCE40 which is relatively simple) and adapt it to your needs.

## Himbächel Multi-Vendor Architecture

Himbächel deserves special mention as it takes a different approach from the other architecture implementations. Rather than directly implementing the architecture API, it provides a framework for supporting multiple vendors' architectures through microarchitectures.

```mermaid
flowchart TD
    subgraph "Himbächel Architecture"
        himbaechel["Himbächel API"]
        
        himbaechel --> gowin["Gowin Microarchitecture"]
        himbaechel --> xilinx["Xilinx Microarchitecture"]
        himbaechel --> ng_ultra["NG-Ultra Microarchitecture"]
        
        gowin --> gowin_db["Gowin ChipDB"]
        xilinx --> xilinx_db["Xilinx ChipDB"]
        ng_ultra --> ng_ultra_db["NG-Ultra ChipDB"]
    end
    
    subgraph "nextpnr Core"
        core["Core Algorithms"]
        core <--> himbaechel
    end
```

The `HimbaechelAPI` defines methods that each microarchitecture must implement, and the Himbächel architecture delegates to the appropriate microarchitecture based on the target device.

Sources: [himbaechel/uarch/gowin/gowin.cc:22-37](), [himbaechel/uarch/gowin/gowin_arch_gen.py:16-42]()

## Conclusion

The architecture implementations in nextpnr provide a flexible framework for supporting different FPGA families. Each architecture implements a common API but tailors the implementation to the specific capabilities and constraints of the target FPGA family.

Adding support for a new architecture requires implementing this API and creating a chip database that describes the resources and connectivity of the target FPGA. The Himbächel meta-architecture provides an alternative approach for supporting multiple vendor architectures through a common interface.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo HewlettPackard/mcpat · page 5 Input File Format · fetched 2026-11-22 -->

# Input File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ProcessorDescriptionFiles/Xeon.xml](ProcessorDescriptionFiles/Xeon.xml)

</details>



This page documents the structure and format of XML input files used by McPAT (Multicore Power, Area, and Timing) to describe processor architectures. The input file serves as a comprehensive specification of processor components, their configurations, and performance statistics that McPAT uses to estimate power, area, and timing characteristics.

For information about the processor modeling approach, see [Processor Architecture Modeling](#2). For details on how McPAT performs calculations based on these inputs, see [Power Analysis Methodology](#3) and [Area Analysis Methodology](#4).

## XML Structure Overview

McPAT uses a hierarchical XML structure to model processor components. Each input file follows a consistent organization pattern.

```mermaid
graph TD
    subgraph "Input File Structure"
        Root["component id='root'"] --> System["component id='system'"]
        System --> S_params["System Parameters<br>clock rate, tech node, etc."]
        System --> S_stats["System Statistics<br>cycles, utilization, etc."]
        System --> Cores["Cores<br>component id='system.coreX'"]
        System --> Caches["Caches<br>component id='system.L2X'<br>component id='system.L3X'"]
        System --> Dirs["Directories<br>component id='system.L1DirectoryX'<br>component id='system.L2DirectoryX'"]
        System --> NoC["Network-on-Chip<br>component id='system.NoCX'"]
        System --> MemCtrl["Memory Controller<br>component id='system.mc'"]
        System --> IO["I/O Components<br>system.niu, system.pcie, system.flashc"]
        
        Cores --> Core_params["Core Parameters<br>pipeline, execution units, etc."]
        Cores --> Core_stats["Core Statistics<br>instructions, accesses, etc."]
        Cores --> Core_subcomp["Core Subcomponents<br>predictor, BTB, caches, etc."]
    end
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:1-452]()

## Key XML Elements

The input file uses two primary types of XML elements:

1. **Components** (`<component>`) - Represent hardware structures with attributes:
   - `id`: Unique identifier
   - `name`: Descriptive name

2. **Configuration Elements** - Define component properties:
   - `<param>`: Configuration parameters that define the architecture
   - `<stat>`: Runtime statistics for power calculations

```mermaid
graph LR
    subgraph "XML Element Types"
        Component["&lt;component&gt;<br>Hardware structure"] --> param["&lt;param&gt;<br>Architecture configuration"]
        Component --> stat["&lt;stat&gt;<br>Runtime behavior"]
        
        param --> p_examples["Examples:<br>number_of_cores<br>clock_rate<br>cache_config"]
        stat --> s_examples["Examples:<br>total_cycles<br>read_accesses<br>write_misses"]
    end
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:2-450]()

## System-Level Parameters

System-level parameters define the overall processor configuration and provide global settings for the modeling process.

| Parameter Category | Example Parameters | Description |
|-------------------|-------------------|-------------|
| Processor Configuration | `number_of_cores`, `number_of_L2s`, `number_of_L3s` | Defines the basic processor organization |
| Homogeneity | `homogeneous_cores`, `homogeneous_L2s` | Specifies if components are identical across the chip |
| Technology | `core_tech_node`, `target_core_clockrate` | Defines manufacturing process and clock speed |
| Memory System | `number_cache_levels`, `physical_address_width` | Memory hierarchy organization |
| Simulation | `total_cycles`, `busy_cycles`, `idle_cycles` | Execution statistics for power modeling |

Sources: [ProcessorDescriptionFiles/Xeon.xml:3-37]()

## Core Component Parameters

Core components (`system.coreX`) represent individual processor cores and contain the most detailed set of parameters.

```mermaid
graph TD
    subgraph "Core Component Structure"
        Core["system.core0"] --> C_params["Basic Parameters<br>clock_rate, vdd, etc."]
        Core --> C_fetch["Fetch Unit<br>fetch_width, instruction_buffer_size"]
        Core --> C_decode["Decode/Rename<br>decode_width, rename_scheme"]
        Core --> C_exe["Execution<br>ALU_per_core, FPU_per_core"]
        Core --> C_mem["Memory System<br>LSU_order, memory_ports"]
        Core --> C_reg["Register Files<br>physical/architectural registers"]
        Core --> C_branch["Branch Prediction<br>RAS_size"]
        
        Core --> C_subcomp["Subcomponents"]
        C_subcomp --> Predictor["system.core0.predictor<br>Branch predictor"]
        C_subcomp --> ITLB["system.core0.itlb<br>Instruction TLB"]
        C_subcomp --> DTLB["system.core0.dtlb<br>Data TLB"]
        C_subcomp --> ICache["system.core0.icache<br>Instruction cache"]
        C_subcomp --> DCache["system.core0.dcache<br>Data cache"]
        C_subcomp --> BTB["system.core0.BTB<br>Branch Target Buffer"]
    end
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:39-260]()

### Core Architecture Parameters

| Parameter Category | Example Parameters | Description |
|-------------------|-------------------|-------------|
| Basic Configuration | `clock_rate`, `vdd`, `instruction_length` | Core operating parameters |
| Pipeline Configuration | `machine_type` (in/out-of-order), `pipeline_depth` | Execution model |
| Fetch/Decode | `fetch_width`, `decode_width`, `issue_width` | Front-end configuration |
| Execution Resources | `ALU_per_core`, `MUL_per_core`, `FPU_per_core` | Execution units available |
| Out-of-Order Execution | `instruction_window_size`, `ROB_size` | Resources for OoO execution |
| Register Files | `archi_Regs_IRF_size`, `phy_Regs_IRF_size` | Register file configuration |
| Memory Subsystem | `store_buffer_size`, `load_buffer_size` | Load-store unit configuration |

Sources: [ProcessorDescriptionFiles/Xeon.xml:40-124]()

### Core Statistics

Core statistics represent the runtime behavior of the processor during simulation.

| Statistic Category | Example Statistics | Description |
|-------------------|-------------------|-------------|
| Instruction Mix | `total_instructions`, `int_instructions`, `fp_instructions` | Types of instructions executed |
| Branch Behavior | `branch_instructions`, `branch_mispredictions` | Branch prediction performance |
| Memory Operations | `load_instructions`, `store_instructions` | Memory access patterns |
| Pipeline Utilization | `pipeline_duty_cycle`, `total_cycles` | How effectively the pipeline is used |
| Component Access | `rename_reads`, `inst_window_writes`, `ROB_reads` | Access counts for microarchitectural components |
| Execution Unit Usage | `ialu_accesses`, `fpu_accesses`, `mul_accesses` | Usage patterns of execution units |

Sources: [ProcessorDescriptionFiles/Xeon.xml:125-200]()

## Cache and Memory Hierarchy

The cache hierarchy is modeled through several components:

1. **Core caches**: L1 icache and dcache within each core
2. **Last-level caches**: L2 and L3 caches shared among cores
3. **Directory controllers**: For coherence in multi-core systems

### Cache Configuration Format

Cache configurations are specified in a compact string format:

```
<capacity>,<block_width>,<associativity>,<bank>,<throughput>,<latency>,<output_width>,<cache_policy>
```

For example: `"16384,16,4,1,3,3,16,1"` represents:
- 16384 bytes capacity
- 16-byte block width
- 4-way set associative
- 1 bank
- Throughput of 3 cycles
- Latency of 3 cycles
- 16-byte output width
- Write-back policy (1)

Sources: [ProcessorDescriptionFiles/Xeon.xml:227-229](), [ProcessorDescriptionFiles/Xeon.xml:244-245](), [ProcessorDescriptionFiles/Xeon.xml:308-310](), [ProcessorDescriptionFiles/Xeon.xml:328-329]()

### Cache Hierarchy Components

```mermaid
graph TD
    subgraph "Cache Hierarchy in Input File"
        Core["system.core0"] --> ICache["system.core0.icache<br>L1 Instruction Cache"]
        Core --> DCache["system.core0.dcache<br>L1 Data Cache"]
        
        System["system"] --> L1Dir["system.L1Directory0<br>L1 Directory Controller"]
        System --> L2Dir["system.L2Directory0<br>L2 Directory Controller"]
        System --> L2["system.L20<br>L2 Cache"]
        System --> L3["system.L30<br>L3 Cache"]
        
        ICache --> ICache_params["icache_config<br>buffer_sizes"]
        ICache --> ICache_stats["read_accesses<br>read_misses"]
        
        DCache --> DCache_params["dcache_config<br>buffer_sizes"]
        DCache --> DCache_stats["read_accesses<br>write_accesses<br>misses"]
        
        L2 --> L2_params["L2_config<br>ports<br>buffer_sizes"]
        L2 --> L2_stats["accesses<br>misses<br>conflicts"]
        
        L3 --> L3_params["L3_config<br>ports<br>buffer_sizes"]
        L3 --> L3_stats["accesses<br>misses<br>conflicts"]
    end
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:224-323](), [ProcessorDescriptionFiles/Xeon.xml:327-344]()

## Interconnect and I/O Components

The input file also models the on-chip network and I/O components:

### Network-on-Chip (NoC)

Parameters for the on-chip network include:
- `type`: Bus or NoC
- Topology: `horizontal_nodes`, `vertical_nodes`
- Performance: `link_throughput`, `link_latency`
- Router configuration: `input_ports`, `output_ports`, `flit_bits`

Sources: [ProcessorDescriptionFiles/Xeon.xml:346-375]()

### Memory Controller

Memory controller parameters model the interface to off-chip memory:
- `type`: Low power or high performance
- `mc_clock`: DIMM I/O bus clock rate
- `peak_transfer_rate`: Maximum bandwidth
- Configuration: `block_size`, `memory_channels_per_mc`, `number_ranks`
- Interface: `databus_width`, `addressbus_width`

Sources: [ProcessorDescriptionFiles/Xeon.xml:377-404]()

### I/O Controllers

The input file can also model various I/O controllers:
- Network Interface Unit (NIU): [ProcessorDescriptionFiles/Xeon.xml:406-419]()
- PCIe Controller: [ProcessorDescriptionFiles/Xeon.xml:421-436]()
- Flash Controller: [ProcessorDescriptionFiles/Xeon.xml:438-449]()

## Parameter vs. Statistics

It's important to understand the difference between parameters and statistics in the input file:

```mermaid
graph LR
    subgraph "Parameter vs. Statistics Role"
        param["Parameters<br>&lt;param&gt;"] --> architecture["Define the architecture<br>- Physical configuration<br>- Design choices<br>- Component sizes"]
        
        stat["Statistics<br>&lt;stat&gt;"] --> behavior["Define runtime behavior<br>- Access counts<br>- Execution frequencies<br>- Utilization rates"]
        
        architecture --> modeling["Used for<br>- Area calculation<br>- Static power<br>- Timing analysis"]
        
        behavior --> dynamics["Used for<br>- Dynamic power<br>- Runtime performance<br>- Bottleneck analysis"]
    end
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:1-452]()

## Example Input File Structure

Below is a simplified representation of the XML structure from the Xeon.xml example file:

```
<component id="root" name="root">
  <component id="system" name="system">
    <!-- System parameters -->
    <param name="number_of_cores" value="2"/>
    <param name="number_of_L2s" value="1"/>
    ...
    <stat name="total_cycles" value="100000"/>
    ...
    
    <!-- Core definition -->
    <component id="system.core0" name="core0">
      <param name="clock_rate" value="3400"/>
      ...
      <stat name="total_instructions" value="400000"/>
      ...
      
      <!-- Core subcomponents -->
      <component id="system.core0.predictor" name="PBT">...</component>
      <component id="system.core0.itlb" name="itlb">...</component>
      <component id="system.core0.icache" name="icache">...</component>
      <component id="system.core0.dtlb" name="dtlb">...</component>
      <component id="system.core0.dcache" name="dcache">...</component>
      <component id="system.core0.BTB" name="BTB">...</component>
    </component>
    
    <!-- Cache hierarchy components -->
    <component id="system.L1Directory0" name="L1Directory0">...</component>
    <component id="system.L2Directory0" name="L2Directory0">...</component>
    <component id="system.L20" name="L20">...</component>
    <component id="system.L30" name="L30">...</component>
    
    <!-- On-chip network -->
    <component id="system.NoC0" name="noc0">...</component>
    
    <!-- Memory and I/O controllers -->
    <component id="system.mc" name="mc">...</component>
    <component id="system.niu" name="niu">...</component>
    <component id="system.pcie" name="pcie">...</component>
    <component id="system.flashc" name="flashc">...</component>
  </component>
</component>
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:1-452]()

## Best Practices for Input File Creation

1. **Start from an example**: Use one of the provided example files as a template
2. **Required parameters**: Ensure all required parameters are specified for each component
3. **Consistency**: Maintain logical consistency between related parameters (e.g., cache levels)
4. **Statistics accuracy**: Provide detailed statistics for accurate power estimation
5. **Component hierarchy**: Maintain proper nesting of components following the processor architecture
6. **Performance factors**: Pay special attention to parameters affecting performance (clock rates, cache sizes, memory bandwidth)

By following the input file format documented here, users can create accurate processor models for McPAT to analyze power, area, and timing characteristics.

---


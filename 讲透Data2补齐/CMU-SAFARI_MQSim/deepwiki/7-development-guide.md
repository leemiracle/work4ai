<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 7 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MQSim.vcxproj](MQSim.vcxproj)
- [MQSim.vcxproj.filters](MQSim.vcxproj.filters)
- [MQSim.vcxproj.user](MQSim.vcxproj.user)
- [Makefile](Makefile)

</details>



This document provides guidance for developers who want to extend, modify, or contribute to the MQSim SSD simulation framework. It covers the codebase structure, architectural patterns, key extension points, and development practices.

For information about configuring and running simulations, see [Configuration](#3). For detailed documentation of individual subsystems, see [SSD Device](#5) and [Host System](#4).

## Code Organization

MQSim is organized into a modular hierarchy of directories, each containing related functionality. The codebase follows a clear separation between simulation orchestration, host-side modeling, and device-side modeling.

### Directory Structure

```mermaid
graph TD
    ROOT["MQSim Root"]
    SRC["src/"]
    
    EXEC["exec/"]
    HOST["host/"] 
    NVMCHIP["nvm_chip/"]
    FLASH["flash_memory/"]
    SIM["sim/"]
    SSD["ssd/"]
    UTILS["utils/"]
    RAPIDXML["rapidxml/"]
    
    ROOT --> SRC
    SRC --> EXEC
    SRC --> HOST
    SRC --> NVMCHIP
    SRC --> SIM
    SRC --> SSD
    SRC --> UTILS
    
    NVMCHIP --> FLASH
    UTILS --> RAPIDXML
    
    EXEC -.-> |"Parameter_Set_Base<br/>Execution_Parameter_Set<br/>Device_Parameter_Set"| CLASSES1["Configuration Classes"]
    HOST -.-> |"IO_Flow_Base<br/>PCIe_Root_Complex<br/>SATA_HBA"| CLASSES2["Host Infrastructure"]
    SSD -.-> |"Host_Interface_Base<br/>FTL<br/>Address_Mapping_Unit_Base"| CLASSES3["SSD Components"]
    SIM -.-> |"Engine<br/>Sim_Object<br/>EventTree"| CLASSES4["Simulation Framework"]
```

**Sources:** [MQSim.vcxproj.filters:1-478]()

### Key Modules

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `exec/` | Configuration management and top-level orchestration | `Host_System`, `SSD_Device`, parameter set classes |
| `host/` | Host system simulation including I/O flows and PCIe/SATA | `IO_Flow_Base`, `PCIe_Root_Complex`, `SATA_HBA` |
| `ssd/` | SSD device internal components | `Host_Interface_NVMe`, `FTL`, `Address_Mapping_Unit_Page_Level` |
| `sim/` | Discrete event simulation engine | `Engine`, `Sim_Object`, `EventTree` |
| `nvm_chip/` | Flash memory physical layer | `Flash_Chip`, `Die`, `Block`, `Page` |
| `utils/` | Shared utilities and XML processing | `RandomGenerator`, `XMLWriter`, `Helper_Functions` |

**Sources:** [MQSim.vcxproj:21-83]()

## Build System

MQSim supports both Linux (via Makefile) and Windows (via Visual Studio) build systems.

### Linux Build

The Makefile uses a modular approach that automatically discovers source files in each directory:

```mermaid
graph LR
    MODULES["MODULES = exec host nvm_chip<br/>nvm_chip/flash_memory sim ssd utils"]
    SRCDIR["SRC_DIR = src/exec src/host<br/>src/nvm_chip etc."]
    BUILDDIR["BUILD_DIR = build/exec<br/>build/host etc."]
    OBJ["Object Files<br/>build/*.o"]
    BINARY["MQSim Executable"]
    
    MODULES --> SRCDIR
    SRCDIR --> BUILDDIR
    SRCDIR --> OBJ
    OBJ --> BINARY
```

Key build settings:
- Compiler: `g++` with C++11 standard
- Optimization: `-O3` for release builds
- Debug symbols: `-g` included

**Sources:** [Makefile:1-38]()

### Windows Build

Visual Studio project configuration supports multiple platforms and configurations:

| Configuration | Platform | Optimization | Debug Info |
|---------------|----------|--------------|------------|
| Debug | Win32/x64 | Disabled | Full |
| Release | Win32/x64 | MaxSpeed | Minimal |

**Sources:** [MQSim.vcxproj:182-207](), [MQSim.vcxproj:267-302]()

## Core Architectural Patterns

### Simulation Object Hierarchy

MQSim uses a discrete event simulation framework where all major components inherit from `Sim_Object`:

```mermaid
classDiagram
    class Sim_Object {
        +ID() string
        +Type() Sim_Object_Type
        +Execute_simulator_event()
        +Validate_simulator_events()
    }
    
    class Host_System {
        +Generate_next_request()
        +Submit_io_request()
        +Handle_response()
    }
    
    class SSD_Device {
        +Host_interface Host_Interface_Base*
        +Firmware NVM_Firmware*
        +Setup_triggers()
    }
    
    class Host_Interface_Base {
        +Fetch_next_request()
        +Send_read_message_to_backend()
        +Send_write_message_to_backend()
    }
    
    class NVM_Firmware {
        +Address_mapping_unit Address_Mapping_Unit_Base*
        +BlockManager Flash_Block_Manager*
        +GC_and_WL_unit GC_and_WL_Unit_Base*
        +TSU TSU_Base*
    }
    
    Sim_Object <|-- Host_System
    Sim_Object <|-- SSD_Device
    Sim_Object <|-- Host_Interface_Base
    Sim_Object <|-- NVM_Firmware
```

**Sources:** [src/sim/Sim_Object.h](), [src/exec/Host_System.h](), [src/exec/SSD_Device.h](), [src/ssd/Host_Interface_Base.h](), [src/ssd/NVM_Firmware.h]()

### Parameter Set Pattern

Configuration is managed through a hierarchy of parameter set classes that handle XML parsing and validation:

```mermaid
classDiagram
    class Parameter_Set_Base {
        +XML_serialize()
        +XML_deserialize()
        +Validate_parameters()
    }
    
    class Execution_Parameter_Set {
        +Host_Configuration Host_Parameter_Set
        +SSD_Device_Configuration Device_Parameter_Set
        +Load_from_XML()
    }
    
    class IO_Flow_Parameter_Set {
        +Type IO_Flow_Type
        +Priority_Class IO_Flow_Priority_Class
        +Working_Set_Percentage double
    }
    
    class Device_Parameter_Set {
        +Enabled_Host_Interfaces set~Host_Interface_Type~
        +IO_Queue_Depth unsigned int
        +Queue_Fetch_Size unsigned int
    }
    
    Parameter_Set_Base <|-- Execution_Parameter_Set
    Parameter_Set_Base <|-- IO_Flow_Parameter_Set  
    Parameter_Set_Base <|-- Device_Parameter_Set
```

**Sources:** [src/exec/Parameter_Set_Base.h](), [src/exec/Execution_Parameter_Set.h](), [src/exec/IO_Flow_Parameter_Set.h](), [src/exec/Device_Parameter_Set.h]()

## Key Extension Points

### Adding New I/O Flow Types

To implement custom workload generation, extend `IO_Flow_Base`:

```mermaid
classDiagram
    class IO_Flow_Base {
        +Generate_next_request()
        +NVMe_consume_io_request()
        +SATA_consume_io_request()
        +Get_generated_request_count()
        +Progress_status double
    }
    
    class IO_Flow_Synthetic {
        +Generate_synthetic_address()
        +Generate_request_size()
        +Update_statistics()
    }
    
    class IO_Flow_Trace_Based {
        +Read_next_trace_line()
        +Parse_trace_line()
        +Replay_trace_line()
    }
    
    class Custom_IO_Flow {
        +Custom_generation_logic()
        +Custom_address_pattern()
        +Custom_timing_model()
    }
    
    IO_Flow_Base <|-- IO_Flow_Synthetic
    IO_Flow_Base <|-- IO_Flow_Trace_Based
    IO_Flow_Base <|-- Custom_IO_Flow
```

Key methods to implement:
- `Generate_next_request()`: Create next I/O request
- `NVMe_consume_io_request()`: Handle request submission via NVMe
- `SATA_consume_io_request()`: Handle request submission via SATA

**Sources:** [src/host/IO_Flow_Base.h](), [src/host/IO_Flow_Synthetic.h](), [src/host/IO_Flow_Trace_Based.h]()

### Adding New Address Mapping Schemes

Extend `Address_Mapping_Unit_Base` to implement custom logical-to-physical address translation:

```mermaid
classDiagram
    class Address_Mapping_Unit_Base {
        +Translate_lpa_to_ppa()
        +Allocate_new_page_for_gc()
        +Allocate_pages_in_block()
        +Is_lpa_locked_for_gc()
    }
    
    class Address_Mapping_Unit_Page_Level {
        +CMT Cached_Mapping_Table
        +GTD Global_Translation_Directory
        +Store_mapping_table_on_flash()
        +Load_mapping_table_from_flash()
    }
    
    class Address_Mapping_Unit_Hybrid {
        +Log_pages_per_block unsigned int
        +Data_pages_per_block unsigned int  
        +Handle_log_block_merge()
    }
    
    class Custom_Address_Mapping {
        +Custom_translation_algorithm()
        +Custom_caching_strategy()
        +Custom_gc_coordination()
    }
    
    Address_Mapping_Unit_Base <|-- Address_Mapping_Unit_Page_Level
    Address_Mapping_Unit_Base <|-- Address_Mapping_Unit_Hybrid
    Address_Mapping_Unit_Base <|-- Custom_Address_Mapping
```

**Sources:** [src/ssd/Address_Mapping_Unit_Base.h](), [src/ssd/Address_Mapping_Unit_Page_Level.h](), [src/ssd/Address_Mapping_Unit_Hybrid.h]()

### Adding New Transaction Scheduling Policies

Extend `TSU_Base` to implement custom flash transaction scheduling:

```mermaid
classDiagram
    class TSU_Base {
        +Submit_transaction()
        +Schedule_transaction()
        +Handle_transaction_completion()
        +FLIN Flash_Transaction_Queue*
    }
    
    class TSU_FLIN {
        +Process_first_level_queue()
        +Process_second_level_queue()
        +Round_robin_resource_allocation()
    }
    
    class TSU_OutofOrder {
        +Reorder_for_efficiency()
        +Check_resource_availability()
        +Priority_based_scheduling()
    }
    
    class TSU_Priority_OutofOrder {
        +User_request_priority_levels()
        +GC_request_handling()
        +Preemption_mechanisms()
    }
    
    TSU_Base <|-- TSU_FLIN
    TSU_Base <|-- TSU_OutofOrder
    TSU_Base <|-- TSU_Priority_OutofOrder
```

**Sources:** [src/ssd/TSU_Base.h](), [src/ssd/TSU_FLIN.h](), [src/ssd/TSU_OutofOrder.h](), [src/ssd/TSU_Priority_OutofOrder.h]()

## Development Workflow

### Debug Configuration

The Visual Studio project includes pre-configured debug settings for rapid development:

```mermaid
graph LR
    CONFIG["Debug Configuration"]
    ARGS["Command Line Args<br/>-i ssdconfig.xml -w workload.xml"]
    DEBUGGER["WindowsLocalDebugger"]
    
    CONFIG --> ARGS
    CONFIG --> DEBUGGER
```

**Sources:** [MQSim.vcxproj.user:3-10]()

### Adding New Components

1. **Create base interface**: Define abstract base class with pure virtual methods
2. **Implement concrete classes**: Inherit from base and implement functionality
3. **Update parameter sets**: Add configuration options for new component
4. **Register with factory**: Enable instantiation through configuration
5. **Add to build system**: Update Makefile modules or Visual Studio project

### Testing Strategy

- **Unit testing**: Test individual components in isolation
- **Integration testing**: Verify component interactions
- **Regression testing**: Compare against known baselines
- **Performance testing**: Validate simulation accuracy against real hardware

### Code Style Guidelines

- Use descriptive class and method names that indicate functionality
- Follow the existing naming convention (e.g., `Address_Mapping_Unit_Page_Level`)
- Implement proper inheritance hierarchies with virtual destructors
- Use const correctness and appropriate parameter passing
- Include comprehensive parameter validation in constructors

**Sources:** [MQSim.vcxproj:21-172](), [Makefile:5-37]()
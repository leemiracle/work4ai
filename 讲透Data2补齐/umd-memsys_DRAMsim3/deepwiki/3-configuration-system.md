<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 3 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3_1Gb_x8_1333.ini](configs/DDR3_1Gb_x8_1333.ini)
- [configs/DDR4_8Gb_x8_2400.ini](configs/DDR4_8Gb_x8_2400.ini)
- [configs/GDDR5X_8Gb_x32.ini](configs/GDDR5X_8Gb_x32.ini)
- [configs/GDDR5_8Gb_x32.ini](configs/GDDR5_8Gb_x32.ini)
- [scripts/final_PowerTemperature_map.py](scripts/final_PowerTemperature_map.py)
- [src/configuration.cc](src/configuration.cc)
- [src/configuration.h](src/configuration.h)

</details>



The Configuration System in DRAMsim3 provides a flexible framework for defining and managing simulation parameters. This system enables users to specify various aspects of DRAM behavior, from hardware organization to timing constraints, through configuration files. For specific information about address mapping configurations, see [Address Mapping](#3.1).

## Overview

The Configuration System centralizes all parameters that control the simulation of different memory technologies. It processes configuration files, validates inputs, calculates derived parameters, and makes configuration data available to other simulator components.

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["Configuration File (.ini)"]
        ConfigClass["Config Class"]
        INIReader["INIReader"]
    end
    
    subgraph "Consumers"
        MemSys["MemorySystem"]
        Controller["Controller"]
        Timing["Timing Parameters"]
        DRAMSys["DRAM System"]
        Refresh["Refresh Mechanism"]
        AddrMapping["Address Mapping"]
    end
    
    ConfigFile --> INIReader
    INIReader --> ConfigClass
    ConfigClass --> MemSys
    ConfigClass --> Controller
    ConfigClass --> Timing
    ConfigClass --> DRAMSys
    ConfigClass --> Refresh
    ConfigClass --> AddrMapping
```

Sources: [src/configuration.h:34-201](), [src/configuration.cc:11-31]()

## Configuration Files

DRAMsim3 uses INI-formatted configuration files to define simulation parameters. These files are organized into sections that group related parameters:

| Section | Purpose |
|---------|---------|
| `dram_structure` | Defines memory organization (protocol, banks, rows, etc.) |
| `timing` | Sets memory timing parameters (tCK, CL, tRCD, etc.) |
| `power` | Specifies power-related parameters (voltage, current) |
| `system` | Controls system-level configurations (channels, mapping) |
| `other` | Contains miscellaneous settings (output options) |
| `thermal` | Optional section for thermal modeling parameters |

Here's a simplified example of a configuration file structure:

```
[dram_structure]
protocol = DDR4
bankgroups = 4
banks_per_group = 4
rows = 65536
columns = 1024
device_width = 8
BL = 8

[timing]
tCK = 0.83
CL = 17
...

[system]
channel_size = 16384
channels = 1
address_mapping = rochrababgco
...
```

Sources: [configs/DDR4_8Gb_x8_2400.ini:1-76](), [configs/DDR3_1Gb_x8_1333.ini:1-69]()

## The Config Class

The `Config` class is the core component of the Configuration System. It reads parameters from the INI file and makes them available to the rest of the simulator. The class maintains numerous member variables for different parameter categories.

```mermaid
classDiagram
    class Config {
        +protocol: DRAMProtocol
        +channels: int
        +ranks: int
        +banks: int
        +rows: int
        +columns: int
        +tCK: double
        +CL: int
        +address_mapping: string
        +Config(config_file, out_dir)
        +AddressMapping(hex_addr)
        -InitSystemParams()
        -InitDRAMParams()
        -InitTimingParams()
        -InitPowerParams()
        -InitOtherParams()
        -InitThermalParams()
        -SetAddressMapping()
        -CalculateSize()
    }
    
    class DRAMProtocol {
        <<enumeration>>
        DDR3
        DDR4
        GDDR5
        GDDR5X
        GDDR6
        LPDDR
        LPDDR3
        LPDDR4
        HBM
        HBM2
        HMC
    }
    
    class RefreshPolicy {
        <<enumeration>>
        RANK_LEVEL_SIMULTANEOUS
        RANK_LEVEL_STAGGERED
        BANK_LEVEL_STAGGERED
    }
    
    Config --> DRAMProtocol
    Config --> RefreshPolicy
```

The `Config` constructor follows a sequential initialization process:

1. Loads the configuration file using INIReader
2. Initializes system parameters (channels, address mapping)
3. Initializes DRAM structure parameters (protocol, banks, rows)
4. Calculates memory size
5. Sets up address mapping
6. Initializes timing parameters (tCK, CL, etc.)
7. Initializes power parameters
8. Initializes other parameters (output settings)
9. Initializes thermal parameters (if enabled)

Sources: [src/configuration.h:34-201](), [src/configuration.cc:11-31]()

## Parameter Categories

### System Parameters

System parameters define the high-level organization of the memory system:

| Parameter | Description |
|-----------|-------------|
| `channel_size` | Size of each channel in MB |
| `channels` | Number of memory channels |
| `bus_width` | Width of memory bus in bits |
| `address_mapping` | Scheme for address mapping |
| `queue_structure` | Command queue organization |
| `refresh_policy` | Policy for refresh operations |
| `row_buf_policy` | Row buffer management policy |

These parameters are initialized in the `InitSystemParams()` method.

Sources: [src/configuration.cc:217-248](), [src/configuration.h:123-135]()

### DRAM Structure Parameters

DRAM structure parameters define the physical organization of memory:

| Parameter | Description |
|-----------|-------------|
| `protocol` | Memory protocol (DDR3, DDR4, HBM, etc.) |
| `bankgroups` | Number of bank groups |
| `banks_per_group` | Banks in each bank group |
| `rows` | Number of rows per bank |
| `columns` | Number of columns per row |
| `device_width` | Width of each memory device in bits |
| `BL` | Burst length |

These parameters are initialized in the `InitDRAMParams()` method.

Sources: [src/configuration.cc:87-152](), [src/configuration.h:38-51]()

### Timing Parameters

Timing parameters define the temporal constraints of memory operations:

| Parameter | Description |
|-----------|-------------|
| `tCK` | Clock cycle time in nanoseconds |
| `CL` | CAS latency |
| `tRCD` | RAS to CAS delay |
| `tRP` | Row precharge time |
| `tRAS` | Row active time |
| `tRFC` | Refresh cycle time |
| `tREFI` | Refresh interval |

These parameters are initialized in the `InitTimingParams()` method.

Sources: [src/configuration.cc:295-345](), [src/configuration.h:58-94]()

### Power Parameters

Power parameters define the electrical characteristics for power calculation:

| Parameter | Description |
|-----------|-------------|
| `VDD` | Supply voltage |
| `IDD0` | Operating one bank active-precharge current |
| `IDD2P` | Precharge power-down current |
| `IDD2N` | Precharge standby current |
| `IDD4W` | Operating burst write current |
| `IDD4R` | Operating burst read current |
| `IDD5AB` | All bank auto-refresh current |

These parameters and derived energy values are initialized in the `InitPowerParams()` method.

Sources: [src/configuration.cc:183-215](), [src/configuration.h:102-112]()

### Other Parameters

Other parameters control simulator behavior and output:

| Parameter | Description |
|-----------|-------------|
| `epoch_period` | Statistics reporting interval |
| `output_level` | Detail level for output |
| `output_dir` | Directory for output files |
| `output_prefix` | Prefix for output filenames |

These parameters are initialized in the `InitOtherParams()` method.

Sources: [src/configuration.cc:154-181](), [src/configuration.h:138-144]()

## Address Mapping

The address mapping configuration determines how memory addresses are translated to physical locations in the DRAM system. This is a critical aspect of memory performance.

```mermaid
graph LR
    subgraph "Memory Address"
        HexAddr["Memory Address (hex)"]
    end
    
    subgraph "Physical Location"
        Channel["Channel"]
        Rank["Rank"]
        BankGroup["Bank Group"]
        Bank["Bank"]
        Row["Row"]
        Column["Column"]
    end
    
    HexAddr --> Config["Config.AddressMapping()"]
    Config --> Channel
    Config --> Rank
    Config --> BankGroup
    Config --> Bank
    Config --> Row
    Config --> Column
```

The address mapping configuration is specified by a string like `"rochrababgco"` where each two characters represent a field:
- `ch` - channel
- `ra` - rank
- `bg` - bank group
- `ba` - bank
- `ro` - row
- `co` - column

The order of these fields in the string determines the address bits' mapping.

The `SetAddressMapping()` method configures bit positions and masks for each field based on the specified mapping.

Sources: [src/configuration.cc:347-404](), [src/configuration.cc:33-42](), [src/configuration.h:53-56]()

## Thermal Configuration

When compiled with the `THERMAL` flag, DRAMsim3 includes thermal modeling capabilities. The thermal configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `const_logic_power` | Constant logic power |
| `mat_dim_x` | Matrix dimension in x direction |
| `mat_dim_y` | Matrix dimension in y direction |
| `chip_dim_x` | Chip dimension in x direction |
| `chip_dim_y` | Chip dimension in y direction |
| `amb_temp` | Ambient temperature |

These parameters are initialized in the `InitThermalParams()` method when thermal modeling is enabled.

Sources: [src/configuration.cc:250-292](), [src/configuration.h:165-182]()

## Configuration Workflow

The configuration workflow follows these steps:

1. The user provides a configuration file path
2. The `Config` constructor loads and parses the file
3. Various initialization methods process different parameter categories
4. Derived parameters are calculated based on the loaded configuration
5. Other components access configuration parameters as needed during simulation

```mermaid
sequenceDiagram
    participant User as "User"
    participant MemSys as "MemorySystem"
    participant Config as "Config"
    participant Reader as "INIReader"
    
    User->>MemSys: Create(config_file, output_dir)
    MemSys->>Config: Create(config_file, output_dir)
    Config->>Reader: Parse(config_file)
    Reader-->>Config: Return parsed data
    
    Config->>Config: InitSystemParams()
    Config->>Config: InitDRAMParams()
    Config->>Config: CalculateSize()
    Config->>Config: SetAddressMapping()
    Config->>Config: InitTimingParams()
    Config->>Config: InitPowerParams()
    Config->>Config: InitOtherParams()
    
    alt THERMAL enabled
        Config->>Config: InitThermalParams()
    end
    
    Config-->>MemSys: Return configured instance
    MemSys->>MemSys: Initialize with configuration
```

Sources: [src/configuration.cc:11-31]()

## Supported Memory Technologies

The Configuration System supports a wide range of memory technologies through the `DRAMProtocol` enumeration:

| Protocol | Description |
|----------|-------------|
| DDR3 | Double Data Rate 3 |
| DDR4 | Double Data Rate 4 |
| GDDR5 | Graphics Double Data Rate 5 |
| GDDR5X | Graphics Double Data Rate 5X |
| GDDR6 | Graphics Double Data Rate 6 |
| LPDDR | Low Power Double Data Rate |
| LPDDR3 | Low Power Double Data Rate 3 |
| LPDDR4 | Low Power Double Data Rate 4 |
| HBM | High Bandwidth Memory |
| HBM2 | High Bandwidth Memory 2 |
| HMC | Hybrid Memory Cube |

The `GetDRAMProtocol()` method converts the protocol string from the configuration file to the corresponding enumeration value.

Sources: [src/configuration.cc:65-80](), [src/configuration.h:12-25]()

---


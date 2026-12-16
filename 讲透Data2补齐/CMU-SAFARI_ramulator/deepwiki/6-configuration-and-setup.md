<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 6 Configuration and Setup · fetched 2026-11-22 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3-config.cfg](configs/DDR3-config.cfg)
- [src/Config.cpp](src/Config.cpp)
- [src/Config.h](src/Config.h)
- [src/Request.h](src/Request.h)

</details>



This document covers how to configure and set up Ramulator simulations, including the configuration file format, key parameters, and the underlying configuration system architecture. Configuration is essential for specifying DRAM standards, memory hierarchy parameters, simulation modes, and performance tuning options.

For detailed information about the `Config` class implementation and `Request` structures used throughout the system, see [Configuration System](#6.1). For comprehensive coverage of configuration file syntax and available parameters for different DRAM standards, see [Configuration Files](#6.2).

## Configuration File Structure

Ramulator uses text-based configuration files to specify simulation parameters. The configuration format follows a simple key-value pair structure with support for comments and parameter validation.

### Configuration File Format

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(.cfg)"]
    
    subgraph "File Structure"
        Comments["Comments<br/># prefix"]
        KeyValue["Key-Value Pairs<br/>parameter = value"]
        Delimiters["Delimiters<br/>space, tab, equals"]
        EmptyLines["Empty Lines<br/>(ignored)"]
    end
    
    subgraph "Parameter Categories"
        DRAMParams["DRAM Parameters<br/>standard, speed, org"]
        MemoryHierarchy["Memory Hierarchy<br/>channels, ranks, subarrays"]
        SimulationControl["Simulation Control<br/>cpu_tick, mem_tick"]
        ProcessorConfig["Processor Config<br/>cache, translation, early_exit"]
        TracingOptions["Tracing Options<br/>record_cmd_trace, print_cmd_trace"]
        MulticoreParams["Multicore Parameters<br/>expected_limit_insts, warmup_insts"]
    end
    
    ConfigFile --> Comments
    ConfigFile --> KeyValue
    ConfigFile --> Delimiters
    ConfigFile --> EmptyLines
    
    KeyValue --> DRAMParams
    KeyValue --> MemoryHierarchy
    KeyValue --> SimulationControl
    KeyValue --> ProcessorConfig
    KeyValue --> TracingOptions
    KeyValue --> MulticoreParams
```

Sources: [configs/DDR3-config.cfg:1-32](), [src/Config.cpp:10-64]()

## Core Configuration Parameters

The following table outlines the essential configuration parameters available in Ramulator:

| Parameter | Description | Example Values | Usage |
|-----------|-------------|----------------|-------|
| `standard` | DRAM standard specification | `DDR3`, `DDR4`, `HBM`, `LPDDR4` | Selects DRAM technology |
| `channels` | Number of memory channels | `1`, `2`, `4`, `8` | Memory parallelism |
| `ranks` | Number of ranks per channel | `1`, `2`, `4` | Rank-level parallelism |
| `speed` | Speed/timing configuration | `DDR3_1600K`, `DDR4_2400R` | Performance specification |
| `org` | Organization specification | `DDR3_2Gb_x8`, `DDR4_4Gb_x8` | Capacity and width |
| `cpu_tick` | CPU clock tick ratio | `4`, `8` | Processor timing |
| `mem_tick` | Memory clock tick ratio | `1`, `2` | Memory timing |
| `cache` | Cache configuration | `no`, `L1L2`, `L3`, `all` | Cache hierarchy |

Sources: [configs/DDR3-config.cfg:5-28](), [src/Config.h:18-25]()

## Configuration System Architecture

The configuration system is built around the `Config` class, which parses configuration files and provides access to parameters throughout the simulation.

### Config Class Structure and Methods

```mermaid
graph TB
    subgraph "Config Class Components"
        ConfigClass["Config"]
        OptionsMap["std::map&lt;std::string, std::string&gt;<br/>options"]
        MemberVars["Member Variables<br/>channels, ranks, subarrays<br/>cpu_tick, mem_tick, core_num<br/>expected_limit_insts, warmup_insts"]
    end
    
    subgraph "Parsing Methods"
        Constructor["Config(const std::string& fname)"]
        ParseMethod["parse(const std::string& fname)"]
        TokenParser["Token Parser<br/>Delimiter: space, tab, equals"]
        CommentFilter["Comment Filter<br/># prefix detection"]
    end
    
    subgraph "Access Methods"
        OperatorBracket["operator[](const std::string& name)"]
        ContainsMethod["contains(const std::string& name)"]
        AddMethod["add(const std::string& name, value)"]
        GetterMethods["Getter Methods<br/>get_channels(), get_ranks()<br/>get_cpu_tick(), get_mem_tick()<br/>get_core_num(), get_expected_limit_insts()"]
    end
    
    subgraph "Configuration Queries"
        CacheQueries["Cache Queries<br/>has_l3_cache(), has_core_caches()"]
        SimulationQueries["Simulation Queries<br/>is_early_exit(), calc_weighted_speedup()"]
        TracingQueries["Tracing Queries<br/>record_cmd_trace(), print_cmd_trace()"]
    end
    
    ConfigClass --> OptionsMap
    ConfigClass --> MemberVars
    
    Constructor --> ParseMethod
    ParseMethod --> TokenParser
    ParseMethod --> CommentFilter
    TokenParser --> OptionsMap
    
    OperatorBracket --> OptionsMap
    ContainsMethod --> OptionsMap
    AddMethod --> OptionsMap
    GetterMethods --> MemberVars
    
    CacheQueries --> OptionsMap
    SimulationQueries --> OptionsMap
    TracingQueries --> OptionsMap
```

Sources: [src/Config.h:14-115](), [src/Config.cpp:6-64]()

## Configuration Parameter Categories

### DRAM Standard Configuration

DRAM standard parameters define the memory technology and its characteristics:

- **`standard`**: Specifies the DRAM technology (DDR3, DDR4, HBM, etc.)
- **`speed`**: Defines timing parameters and frequency specifications  
- **`org`**: Sets memory organization including capacity and data width

### Memory Hierarchy Configuration

Memory hierarchy parameters control the physical memory system structure:

- **`channels`**: Number of independent memory channels for parallelism
- **`ranks`**: Number of ranks per channel for additional parallelism
- **`subarrays`**: Number of subarrays for advanced parallelism techniques

### Simulation Control Parameters

These parameters control simulation timing and execution behavior:

- **`cpu_tick`** and **`mem_tick`**: Define the ratio between CPU and memory clock domains
- **`early_exit`**: Controls whether multicore simulations terminate when the first core finishes
- **`expected_limit_insts`**: Sets instruction limits for performance analysis
- **`warmup_insts`**: Specifies warmup period before statistics collection

Sources: [configs/DDR3-config.cfg:5-28](), [src/Config.h:47-64]()

## Request Structure Integration

The configuration system works closely with the `Request` structure, which represents memory requests throughout the simulation:

```mermaid
graph LR
    subgraph "Request Class Structure"
        RequestClass["Request"]
        AddressInfo["Address Information<br/>addr (long)<br/>addr_vec (vector&lt;int&gt;)"]
        RequestType["Request::Type<br/>READ, WRITE, REFRESH<br/>POWERDOWN, SELFREFRESH<br/>EXTENSION"]
        TimingInfo["Timing Information<br/>arrive, depart (long)"]
        CoreInfo["Core Information<br/>coreid (int)"]
        CallbackInfo["Callback Function<br/>function&lt;void(Request&)&gt; callback"]
        CommandFlag["Command Flag<br/>is_first_command (bool)"]
    end
    
    subgraph "Configuration Impact"
        ChannelMapping["Channel Mapping<br/>Based on channels config"]
        RankMapping["Rank Mapping<br/>Based on ranks config"]
        AddressTranslation["Address Translation<br/>Based on translation config"]
        CoreConfiguration["Core Configuration<br/>Based on core_num config"]
    end
    
    RequestClass --> AddressInfo
    RequestClass --> RequestType
    RequestClass --> TimingInfo
    RequestClass --> CoreInfo
    RequestClass --> CallbackInfo
    RequestClass --> CommandFlag
    
    AddressInfo --> ChannelMapping
    AddressInfo --> RankMapping
    AddressInfo --> AddressTranslation
    CoreInfo --> CoreConfiguration
```

Sources: [src/Request.h:12-49](), [src/Config.h:55-64]()

## Configuration Usage in Simulation

The configuration system integrates with all major simulation components through standardized interfaces and parameter access patterns. The `Config` object is typically passed to constructors and initialization methods throughout the simulation framework, ensuring consistent parameter access across memory controllers, DRAM models, and processor components.

Configuration parameters directly influence memory system instantiation through the factory pattern, determine simulation execution modes, and control performance analysis features such as statistics collection and trace generation.

Sources: [src/Config.h:14-115](), [src/Config.cpp:6-64](), [configs/DDR3-config.cfg:1-32]()

---


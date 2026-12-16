<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 6 CPU Interface · fetched 2026-11-22 -->

# CPU Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu.cc](src/cpu.cc)
- [src/cpu.h](src/cpu.h)
- [src/main.cc](src/main.cc)
- [src/memory_system.cc](src/memory_system.cc)
- [src/memory_system.h](src/memory_system.h)

</details>



The CPU Interface in DRAMsim3 provides the primary mechanism for CPU models to interact with the memory system. This page details how applications can issue memory requests to the DRAMsim3 memory system, monitor request completion, and integrate with the cycle-based simulation framework. For information about the trace-based simulation specifically, see [Trace-Based Simulation](#6.1).

## Interface Architecture

The CPU interface in DRAMsim3 follows a transaction-based design where memory requests are submitted to the memory system as transactions, and completion notifications are received through callback functions.

```mermaid
classDiagram
    class Application {
        Create MemorySystem
        Issue memory requests
        Process callbacks
    }
    
    class MemorySystem {
        +ClockTick()
        +AddTransaction(addr, is_write)
        +WillAcceptTransaction(addr, is_write)
        +RegisterCallbacks(read_cb, write_cb)
        +PrintStats()
    }
    
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    class DRAMImplementations {
        JedecDRAMSystem
        HMCMemorySystem
        IdealDRAMSystem
    }
    
    Application --> MemorySystem : uses
    MemorySystem *-- BaseDRAMSystem : contains
    BaseDRAMSystem <|-- DRAMImplementations : implements
    MemorySystem --> Application : callbacks
```

Sources: [src/memory_system.h:13-39](), [src/memory_system.cc:4-52]()

## Memory System Interface

The `MemorySystem` class provides the primary API for CPU models to interact with the DRAMsim3 memory subsystem. It encapsulates the underlying DRAM system and exposes a simplified interface for memory transactions.

### Key Methods

| Method | Description |
|--------|-------------|
| `MemorySystem(config_file, output_dir, read_callback, write_callback)` | Constructor that initializes the memory system with configuration and callbacks |
| `ClockTick()` | Advances the memory system simulation by one cycle |
| `WillAcceptTransaction(hex_addr, is_write)` | Checks if the memory system can accept a new transaction |
| `AddTransaction(hex_addr, is_write)` | Adds a new transaction to the memory system |
| `RegisterCallbacks(read_callback, write_callback)` | Registers callback functions for transaction completion |
| `PrintStats()` | Outputs performance statistics |
| `ResetStats()` | Resets collected statistics |

Sources: [src/memory_system.h:16-31](), [src/memory_system.cc:4-51]()

### Transaction Flow

```mermaid
sequenceDiagram
    participant App as "Application/CPU"
    participant MemSys as "MemorySystem"
    participant DRAM as "DRAM System"
    
    App->>MemSys: WillAcceptTransaction(addr, is_write)
    MemSys->>DRAM: WillAcceptTransaction(addr, is_write)
    DRAM-->>MemSys: true/false
    MemSys-->>App: true/false
    
    alt Transaction Accepted
        App->>MemSys: AddTransaction(addr, is_write)
        MemSys->>DRAM: AddTransaction(addr, is_write)
        DRAM-->>MemSys: true
        MemSys-->>App: true
        
        loop For each cycle
            App->>MemSys: ClockTick()
            MemSys->>DRAM: ClockTick()
            
            alt Transaction completed
                DRAM-->>MemSys: Invoke callback
                MemSys-->>App: Invoke read/write callback(addr)
            end
        end
    end
```

Sources: [src/memory_system.cc:24-47](), [src/cpu.cc:5-90]()

## Callback Mechanism

The MemorySystem uses callbacks to notify the CPU when read or write transactions complete. These callbacks are registered during MemorySystem initialization or via the `RegisterCallbacks()` method.

```mermaid
graph LR
    subgraph "CPU"
        ReadCB["Read Callback Function"]
        WriteCB["Write Callback Function"]
    end
    
    subgraph "MemorySystem"
        MS["Memory System"]
    end
    
    subgraph "DRAM System"
        DS["DRAM System Implementation"]
    end
    
    MS --"RegisterCallbacks()"--> DS
    DS --"Transaction Complete"--> MS
    MS --"Callback Invocation"--> ReadCB
    MS --"Callback Invocation"--> WriteCB
```

Sources: [src/memory_system.h:17-22](), [src/memory_system.cc:34-38]()

## CPU Models

DRAMsim3 provides several CPU model implementations that demonstrate how to interact with the memory system interface.

### Base CPU Class

The `CPU` class serves as a base class for all CPU models in DRAMsim3. It initializes the memory system and defines callback functions.

```mermaid
classDiagram
    class CPU {
        <<abstract>>
        #MemorySystem memory_system_
        #uint64_t clk_
        +CPU(config_file, output_dir)
        +virtual ClockTick() = 0
        +ReadCallBack(addr)
        +WriteCallBack(addr)
        +PrintStats()
    }
    
    class RandomCPU {
        -uint64_t last_addr_
        -bool last_write_
        -std::mt19937_64 gen
        -bool get_next_
        +ClockTick()
    }
    
    class StreamCPU {
        -uint64_t addr_a_, addr_b_, addr_c_, offset_
        -std::mt19937_64 gen
        -bool inserted_a_, inserted_b_, inserted_c_
        -const uint64_t array_size_
        -const int stride_
        +ClockTick()
    }
    
    class TraceBasedCPU {
        -std::ifstream trace_file_
        -Transaction trans_
        -bool get_next_
        +ClockTick()
    }
    
    CPU <|-- RandomCPU : extends
    CPU <|-- StreamCPU : extends
    CPU <|-- TraceBasedCPU : extends
```

Sources: [src/cpu.h:12-28]()

### CPU Model Implementations

DRAMsim3 includes three CPU model implementations:

1. **RandomCPU**: Generates random memory access patterns, which is useful for testing the parallelism of DRAM protocols.
2. **StreamCPU**: Simulates streaming memory accesses (reading from two arrays and writing to a third), which can demonstrate buffer hit behaviors.
3. **TraceBasedCPU**: Replays memory accesses from a trace file, allowing for more realistic or application-specific memory access patterns.

Sources: [src/cpu.h:30-68](), [src/cpu.cc:5-90]()

## Usage Example

The main application shows how to initialize and use a CPU model with the memory system:

```mermaid
sequenceDiagram
    participant Main as main()
    participant CPU as CPU Model
    participant MemSys as MemorySystem
    
    Main->>CPU: Create CPU (config, output_dir, trace)
    CPU->>MemSys: Create MemorySystem
    
    loop For each simulation cycle
        Main->>CPU: ClockTick()
        CPU->>MemSys: ClockTick()
        CPU->>MemSys: WillAcceptTransaction(addr, is_write)
        MemSys-->>CPU: true/false
        
        alt Will accept transaction
            CPU->>MemSys: AddTransaction(addr, is_write)
        end
        
        alt Transaction completed
            MemSys-->>CPU: ReadCallBack/WriteCallBack(addr)
        end
    end
    
    Main->>CPU: PrintStats()
    CPU->>MemSys: PrintStats()
```

Sources: [src/main.cc:7-72]()

## Integration Steps

To integrate DRAMsim3 into your own CPU model or simulator:

1. **Initialize the Memory System**:
   - Create a `MemorySystem` instance with the appropriate configuration
   - Register callback functions for read and write completions

2. **Issue Memory Requests**:
   - Check if the memory system will accept a transaction using `WillAcceptTransaction()`
   - If accepted, add the transaction using `AddTransaction()`

3. **Advance Simulation**:
   - Call `ClockTick()` to advance the memory system simulation by one cycle
   - Process any callbacks that may be invoked when transactions complete

4. **Gather Statistics**:
   - Use `PrintStats()` to output performance statistics

Sources: [src/memory_system.h:13-39](), [src/cpu.h:12-28](), [src/main.cc:52-69]()

## External Integration

The `MemorySystem` class is designed to be easily integrated with external simulators. The key methods are exposed through a well-defined API, and the `GetMemorySystem()` function provides a C-compatible entry point for creating a memory system.

```mermaid
graph TD
    subgraph "External Simulator"
        Sim["Simulator"]
    end
    
    subgraph "DRAMsim3"
        GetMemSys["GetMemorySystem()"]
        MemSys["MemorySystem"]
        DRAMSys["DRAM System Implementations"]
    end
    
    Sim --"Initialize"--> GetMemSys
    GetMemSys --"Create"--> MemSys
    MemSys --"Initialize"--> DRAMSys
    
    Sim --"AddTransaction()"--> MemSys
    Sim --"ClockTick()"--> MemSys
    MemSys --"Callbacks"--> Sim
```

Sources: [src/memory_system.cc:53-57](), [src/memory_system.cc:60-65]()

---


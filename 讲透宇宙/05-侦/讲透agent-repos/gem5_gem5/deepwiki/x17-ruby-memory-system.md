<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Ruby Memory System · fetched 2026-11-19 -->

# Ruby Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/example/noc_config/2x4.py](configs/example/noc_config/2x4.py)
- [configs/ruby/CHI.py](configs/ruby/CHI.py)
- [configs/ruby/CHI_config.py](configs/ruby/CHI_config.py)
- [configs/ruby/MESI_Three_Level_HTM.py](configs/ruby/MESI_Three_Level_HTM.py)
- [configs/topologies/CustomMesh.py](configs/topologies/CustomMesh.py)
- [src/mem/ruby/common/Address.cc](src/mem/ruby/common/Address.cc)
- [src/mem/ruby/common/Address.hh](src/mem/ruby/common/Address.hh)
- [src/mem/ruby/common/DataBlock.cc](src/mem/ruby/common/DataBlock.cc)
- [src/mem/ruby/common/DataBlock.hh](src/mem/ruby/common/DataBlock.hh)
- [src/mem/ruby/common/TypeDefines.hh](src/mem/ruby/common/TypeDefines.hh)
- [src/mem/ruby/common/WriteMask.cc](src/mem/ruby/common/WriteMask.cc)
- [src/mem/ruby/common/WriteMask.hh](src/mem/ruby/common/WriteMask.hh)
- [src/mem/ruby/network/Network.cc](src/mem/ruby/network/Network.cc)
- [src/mem/ruby/network/Network.hh](src/mem/ruby/network/Network.hh)
- [src/mem/ruby/network/Network.py](src/mem/ruby/network/Network.py)
- [src/mem/ruby/network/simple/PerfectSwitch.cc](src/mem/ruby/network/simple/PerfectSwitch.cc)
- [src/mem/ruby/network/simple/PerfectSwitch.hh](src/mem/ruby/network/simple/PerfectSwitch.hh)
- [src/mem/ruby/network/simple/SimpleNetwork.cc](src/mem/ruby/network/simple/SimpleNetwork.cc)
- [src/mem/ruby/network/simple/SimpleNetwork.hh](src/mem/ruby/network/simple/SimpleNetwork.hh)
- [src/mem/ruby/network/simple/SimpleNetwork.py](src/mem/ruby/network/simple/SimpleNetwork.py)
- [src/mem/ruby/network/simple/Switch.cc](src/mem/ruby/network/simple/Switch.cc)
- [src/mem/ruby/network/simple/Switch.hh](src/mem/ruby/network/simple/Switch.hh)
- [src/mem/ruby/network/simple/Throttle.cc](src/mem/ruby/network/simple/Throttle.cc)
- [src/mem/ruby/network/simple/Throttle.hh](src/mem/ruby/network/simple/Throttle.hh)
- [src/mem/ruby/profiler/AccessTraceForAddress.cc](src/mem/ruby/profiler/AccessTraceForAddress.cc)
- [src/mem/ruby/profiler/AccessTraceForAddress.hh](src/mem/ruby/profiler/AccessTraceForAddress.hh)
- [src/mem/ruby/profiler/AddressProfiler.cc](src/mem/ruby/profiler/AddressProfiler.cc)
- [src/mem/ruby/profiler/AddressProfiler.hh](src/mem/ruby/profiler/AddressProfiler.hh)
- [src/mem/ruby/profiler/Profiler.cc](src/mem/ruby/profiler/Profiler.cc)
- [src/mem/ruby/profiler/Profiler.hh](src/mem/ruby/profiler/Profiler.hh)
- [src/mem/ruby/profiler/StoreTrace.cc](src/mem/ruby/profiler/StoreTrace.cc)
- [src/mem/ruby/profiler/StoreTrace.hh](src/mem/ruby/profiler/StoreTrace.hh)
- [src/mem/ruby/protocol/MESI_Three_Level_HTM.slicc](src/mem/ruby/protocol/MESI_Three_Level_HTM.slicc)
- [src/mem/ruby/protocol/MOESI_AMD_Base-RegionBuffer.sm](src/mem/ruby/protocol/MOESI_AMD_Base-RegionBuffer.sm)
- [src/mem/ruby/protocol/RubySlicc_Exports.sm](src/mem/ruby/protocol/RubySlicc_Exports.sm)
- [src/mem/ruby/protocol/RubySlicc_MemControl.sm](src/mem/ruby/protocol/RubySlicc_MemControl.sm)
- [src/mem/ruby/protocol/RubySlicc_Types.sm](src/mem/ruby/protocol/RubySlicc_Types.sm)
- [src/mem/ruby/protocol/RubySlicc_Util.sm](src/mem/ruby/protocol/RubySlicc_Util.sm)
- [src/mem/ruby/protocol/chi/CHI-cache-actions.sm](src/mem/ruby/protocol/chi/CHI-cache-actions.sm)
- [src/mem/ruby/protocol/chi/CHI-cache-funcs.sm](src/mem/ruby/protocol/chi/CHI-cache-funcs.sm)
- [src/mem/ruby/protocol/chi/CHI-cache-ports.sm](src/mem/ruby/protocol/chi/CHI-cache-ports.sm)
- [src/mem/ruby/protocol/chi/CHI-cache-transitions.sm](src/mem/ruby/protocol/chi/CHI-cache-transitions.sm)
- [src/mem/ruby/protocol/chi/CHI-cache.sm](src/mem/ruby/protocol/chi/CHI-cache.sm)
- [src/mem/ruby/protocol/chi/CHI-dvm-misc-node-ports.sm](src/mem/ruby/protocol/chi/CHI-dvm-misc-node-ports.sm)
- [src/mem/ruby/protocol/chi/CHI-dvm-misc-node.sm](src/mem/ruby/protocol/chi/CHI-dvm-misc-node.sm)
- [src/mem/ruby/protocol/chi/CHI-mem.sm](src/mem/ruby/protocol/chi/CHI-mem.sm)
- [src/mem/ruby/protocol/chi/CHI-msg.sm](src/mem/ruby/protocol/chi/CHI-msg.sm)
- [src/mem/ruby/protocol/chi/CHI.slicc](src/mem/ruby/protocol/chi/CHI.slicc)
- [src/mem/ruby/slicc_interface/AbstractCacheEntry.cc](src/mem/ruby/slicc_interface/AbstractCacheEntry.cc)
- [src/mem/ruby/slicc_interface/AbstractCacheEntry.hh](src/mem/ruby/slicc_interface/AbstractCacheEntry.hh)
- [src/mem/ruby/slicc_interface/AbstractController.cc](src/mem/ruby/slicc_interface/AbstractController.cc)
- [src/mem/ruby/slicc_interface/AbstractController.hh](src/mem/ruby/slicc_interface/AbstractController.hh)
- [src/mem/ruby/slicc_interface/Controller.py](src/mem/ruby/slicc_interface/Controller.py)
- [src/mem/ruby/slicc_interface/Message.hh](src/mem/ruby/slicc_interface/Message.hh)
- [src/mem/ruby/slicc_interface/RubyRequest.cc](src/mem/ruby/slicc_interface/RubyRequest.cc)
- [src/mem/ruby/slicc_interface/RubyRequest.hh](src/mem/ruby/slicc_interface/RubyRequest.hh)
- [src/mem/ruby/slicc_interface/RubySlicc_Util.hh](src/mem/ruby/slicc_interface/RubySlicc_Util.hh)
- [src/mem/ruby/structures/BankedArray.cc](src/mem/ruby/structures/BankedArray.cc)
- [src/mem/ruby/structures/BankedArray.hh](src/mem/ruby/structures/BankedArray.hh)
- [src/mem/ruby/structures/CacheMemory.cc](src/mem/ruby/structures/CacheMemory.cc)
- [src/mem/ruby/structures/CacheMemory.hh](src/mem/ruby/structures/CacheMemory.hh)
- [src/mem/ruby/structures/DirectoryMemory.cc](src/mem/ruby/structures/DirectoryMemory.cc)
- [src/mem/ruby/structures/DirectoryMemory.hh](src/mem/ruby/structures/DirectoryMemory.hh)
- [src/mem/ruby/structures/MN_TBEStorage.hh](src/mem/ruby/structures/MN_TBEStorage.hh)
- [src/mem/ruby/structures/MN_TBETable.cc](src/mem/ruby/structures/MN_TBETable.cc)
- [src/mem/ruby/structures/MN_TBETable.hh](src/mem/ruby/structures/MN_TBETable.hh)
- [src/mem/ruby/structures/PerfectCacheMemory.hh](src/mem/ruby/structures/PerfectCacheMemory.hh)
- [src/mem/ruby/structures/RubyPrefetcherProxy.cc](src/mem/ruby/structures/RubyPrefetcherProxy.cc)
- [src/mem/ruby/structures/RubyPrefetcherProxy.hh](src/mem/ruby/structures/RubyPrefetcherProxy.hh)
- [src/mem/ruby/system/CacheRecorder.cc](src/mem/ruby/system/CacheRecorder.cc)
- [src/mem/ruby/system/CacheRecorder.hh](src/mem/ruby/system/CacheRecorder.hh)
- [src/mem/ruby/system/DMASequencer.cc](src/mem/ruby/system/DMASequencer.cc)
- [src/mem/ruby/system/DMASequencer.hh](src/mem/ruby/system/DMASequencer.hh)
- [src/mem/ruby/system/RubyPort.cc](src/mem/ruby/system/RubyPort.cc)
- [src/mem/ruby/system/RubyPort.hh](src/mem/ruby/system/RubyPort.hh)
- [src/mem/ruby/system/RubySystem.cc](src/mem/ruby/system/RubySystem.cc)
- [src/mem/ruby/system/RubySystem.hh](src/mem/ruby/system/RubySystem.hh)
- [src/mem/ruby/system/RubySystem.py](src/mem/ruby/system/RubySystem.py)
- [src/mem/ruby/system/SConscript](src/mem/ruby/system/SConscript)
- [src/mem/ruby/system/Sequencer.cc](src/mem/ruby/system/Sequencer.cc)
- [src/mem/ruby/system/Sequencer.hh](src/mem/ruby/system/Sequencer.hh)
- [src/mem/ruby/system/Sequencer.py](src/mem/ruby/system/Sequencer.py)
- [src/mem/slicc/ast/EnqueueStatementAST.py](src/mem/slicc/ast/EnqueueStatementAST.py)
- [src/mem/slicc/ast/EnumDeclAST.py](src/mem/slicc/ast/EnumDeclAST.py)
- [src/mem/slicc/ast/FuncCallExprAST.py](src/mem/slicc/ast/FuncCallExprAST.py)
- [src/mem/slicc/ast/FuncDeclAST.py](src/mem/slicc/ast/FuncDeclAST.py)
- [src/mem/slicc/ast/InPortDeclAST.py](src/mem/slicc/ast/InPortDeclAST.py)
- [src/mem/slicc/ast/MachineAST.py](src/mem/slicc/ast/MachineAST.py)
- [src/mem/slicc/ast/MethodCallExprAST.py](src/mem/slicc/ast/MethodCallExprAST.py)
- [src/mem/slicc/ast/ObjDeclAST.py](src/mem/slicc/ast/ObjDeclAST.py)
- [src/mem/slicc/ast/PeekStatementAST.py](src/mem/slicc/ast/PeekStatementAST.py)
- [src/mem/slicc/ast/StateDeclAST.py](src/mem/slicc/ast/StateDeclAST.py)
- [src/mem/slicc/ast/TypeDeclAST.py](src/mem/slicc/ast/TypeDeclAST.py)
- [src/mem/slicc/ast/VarExprAST.py](src/mem/slicc/ast/VarExprAST.py)
- [src/mem/slicc/ast/__init__.py](src/mem/slicc/ast/__init__.py)
- [src/mem/slicc/parser.py](src/mem/slicc/parser.py)
- [src/mem/slicc/symbols/Func.py](src/mem/slicc/symbols/Func.py)
- [src/mem/slicc/symbols/StateMachine.py](src/mem/slicc/symbols/StateMachine.py)
- [src/mem/slicc/symbols/SymbolTable.py](src/mem/slicc/symbols/SymbolTable.py)
- [src/mem/slicc/symbols/Type.py](src/mem/slicc/symbols/Type.py)
- [src/mem/slicc/symbols/Var.py](src/mem/slicc/symbols/Var.py)

</details>



This document covers the Ruby coherent memory system in gem5, which provides detailed simulation of cache coherence protocols and memory hierarchies. Ruby offers an alternative to the classic cache hierarchy with more sophisticated protocol modeling capabilities using the SLICC (Specification Language for Implementing Cache Coherence) domain-specific language.

## Architecture Overview

The Ruby memory system consists of several key components that work together to simulate coherent memory systems. The main components include sequencers (CPU interfaces), controllers (protocol implementations), and the interconnection network.

```mermaid
graph TB
    subgraph "CPU/DMA Interface Layer"
        SEQ["Sequencer<br/>(src/mem/ruby/system/Sequencer.hh)"]
        DMASEQ["DMASequencer<br/>(src/mem/ruby/system/DMASequencer.cc)"]
        RUBYPORT["RubyPort<br/>(src/mem/ruby/system/RubyPort.hh)"]
    end
    
    subgraph "Protocol Layer (SLICC Generated)"
        CTRL["AbstractController<br/>(src/mem/ruby/slicc_interface/AbstractController.hh)"]
        L1CTRL["L1Cache_Controller"]
        L2CTRL["L2Cache_Controller"]
DIRCTRL["Directory_Controller"]
    end
    
    subgraph "Network Layer"
        NET["Network<br/>(src/mem/ruby/network/Network.hh)"]
        MSGBUF["MessageBuffer<br/>(src/mem/ruby/network/MessageBuffer.hh)"]
    end
    
    subgraph "System Coordination"
        RUBYSYS["RubySystem<br/>(src/mem/ruby/system/RubySystem.hh)"]
        PROF["Profiler<br/>(src/mem/ruby/profiler/Profiler.hh)"]
    end
    
    SEQ --> RUBYPORT
    DMASEQ --> RUBYPORT
    RUBYPORT --> CTRL
    CTRL --> L1CTRL
    CTRL --> L2CTRL
    CTRL --> DIRCTRL
    
    L1CTRL --> MSGBUF
    L2CTRL --> MSGBUF
    DIRCTRL --> MSGBUF
    MSGBUF --> NET
    
    RUBYSYS --> SEQ
    RUBYSYS --> CTRL
    RUBYSYS --> NET
    RUBYSYS --> PROF
```

Sources: [src/mem/ruby/system/Sequencer.hh:85-150](), [src/mem/ruby/system/RubyPort.hh:58-86](), [src/mem/ruby/slicc_interface/AbstractController.hh:85-122](), [src/mem/ruby/system/RubySystem.py:33-41]()

## Sequencer: CPU-Ruby Interface

The `Sequencer` class serves as the primary interface between CPU models and the Ruby memory system. It inherits from `RubyPort` and handles memory request processing, deadlock detection, and statistics collection.

### Sequencer Request Processing Flow

```mermaid
graph TD
    CPU["CPU Memory Request (PacketPtr)"] --> MAKEREQ["Sequencer::makeRequest()"]
    MAKEREQ --> INSERTREQ["Sequencer::insertRequest()"]
    INSERTREQ --> REQTABLE["m_RequestTable<br/>(std::unordered_map<Addr, SequencerRequest>)"]
    
    REQTABLE -- "Request ready" --> ISSREQ["Sequencer::issueRequest()"]
    ISSREQ -- "Enqueue RubyRequest" --> MANDQ["m_mandatory_q_ptr<br/>(MessageBuffer)"]
    
    MANDQ -- "Message arrives" --> CONTROLLER["AbstractController::wakeup()"]
    CONTROLLER -- "Protocol logic" --> CALLBACK["Protocol hitCallback / writeCallback / readCallback"]
    
    CALLBACK -- "Data ready" --> READCB["Sequencer::readCallback()"]
    CALLBACK -- "Data ready" --> WRITECB["Sequencer::writeCallback()"]
    CALLBACK -- "Data ready" --> ATOMICCB["Sequencer::atomicCallback()"]
    
    READCB --> COMPLETEHITCB["Sequencer::completeHitCallback()"]
    WRITECB --> COMPLETEHITCB
    ATOMICCB --> COMPLETEHITCB
    
    COMPLETEHITCB --> RESPONSE["RubyPort::ruby_hit_callback()"]
    RESPONSE --> CPU_RESPONSE["CPU receives response (PacketPtr)"]
```

The `Sequencer` maintains a request table, `m_RequestTable`, which is an `std::unordered_map<Addr, SequencerRequest>` [src/mem/ruby/system/Sequencer.hh:244-247](). It is responsible for translating gem5 `PacketPtr` objects into `RubyRequest` objects that the SLICC-generated controllers can understand [src/mem/ruby/protocol/chi/CHI-cache-actions.sm:136-171](). The `makeRequest` method is the entry point for CPU requests [src/mem/ruby/system/Sequencer.hh:147-147](). Upon completion, `readCallback`, `writeCallback`, or `atomicCallback` are invoked, which then call `completeHitCallback` to return the `PacketPtr` to the CPU [src/mem/ruby/system/Sequencer.hh:104-143]().

Sources: [src/mem/ruby/system/Sequencer.cc:312-382](), [src/mem/ruby/system/Sequencer.hh:85-150](), [src/mem/ruby/system/Sequencer.cc:630-750](), [src/mem/ruby/protocol/chi/CHI-cache-actions.sm:136-171]()

### LL/SC and Atomic Support

The sequencer handles synchronization primitives like Load-Linked (LL) and Store-Conditional (SC).
- `llscLoadLinked(const Addr claddr)`: Sets a lock bit on the cache line in the associated `CacheMemory` [src/mem/ruby/system/Sequencer.cc:152-162]().
- `llscClearMonitor(const Addr claddr)`: Clears the lock bit, typically on a store or eviction [src/mem/ruby/system/Sequencer.cc:164-176]().
- `llscStoreConditional(const Addr claddr)`: Checks if the lock is still held by the version (CPU) before allowing the store [src/mem/ruby/system/Sequencer.cc:179-204]().

Sources: [src/mem/ruby/system/Sequencer.cc:152-204]()

## AbstractController: Protocol Implementation Base

All cache and directory controllers in Ruby inherit from `AbstractController`. This class provides the interface for the SLICC-generated state machines to interact with the rest of gem5.

### Key Controller Functions
- `getMandatoryQueue()`: Returns the `MessageBuffer` where the `Sequencer` places new CPU requests [src/mem/ruby/slicc_interface/AbstractController.hh:103-103]().
- `stallBuffer(MessageBuffer* buf, Addr addr)`: Used by the protocol to stall a message when a resource (like a TBE) is unavailable. It records the stalled buffer and address [src/mem/ruby/slicc_interface/AbstractController.cc:149-160]().
- `wakeUpBuffer(MessageBuffer* buf, Addr addr)`: Re-analyzes messages for a specific address once a state transition completes, potentially unstalling the buffer [src/mem/ruby/slicc_interface/AbstractController.cc:163-174]().

Sources: [src/mem/ruby/slicc_interface/AbstractController.hh:85-180](), [src/mem/ruby/slicc_interface/AbstractController.cc:149-200]()

## SLICC: State Machine Language

SLICC is used to define the coherence protocols. It generates C++ code for states, events, and transitions.

### SLICC Entity Mapping

```mermaid
graph TD
    SLICC_FILE["Protocol.slicc"] --> SLICC_PARSER["slicc.parser.SLICC"]
    SLICC_PARSER --> SYMTAB["slicc.symbols.SymbolTable"]
    
    subgraph "SLICC Concepts"
        MACHINE_CONCEPT["machine 'ControllerType'"]
        ACTION_CONCEPT["action 'ActionName'"]
        TRANS_CONCEPT["transition 'State' 'Event' => 'NextState' 'ActionList'"]
        MESSAGEBUFFER_CONCEPT["MessageBuffer 'buffer_name'"]
    end
    
    subgraph "Generated C++ Entities"
        STATEMACHINE_CLASS["class ControllerType : public AbstractController<br/>(src/mem/ruby/slicc_interface/Controller.py)"]
        ACTION_FUNCTION["void ActionName(MsgType msg)"]
        TRANSITION_LOGIC["doTransition(State, Event)"]
        MESSAGEBUFFER_CLASS["MessageBuffer class<br/>(src/mem/ruby/network/MessageBuffer.hh)"]
    end
    
    MACHINE_CONCEPT --> STATEMACHINE_CLASS
    ACTION_CONCEPT --> ACTION_FUNCTION
    TRANS_CONCEPT --> TRANSITION_LOGIC
    MESSAGEBUFFER_CONCEPT --> MESSAGEBUFFER_CLASS
    
    SYMTAB --> STATEMACHINE_CLASS
    SYMTAB --> ACTION_FUNCTION
    SYMTAB --> TRANSITION_LOGIC
    SYMTAB --> MESSAGEBUFFER_CLASS
```

| SLICC Concept | Code Entity / Mapping | Purpose |
|---------------|-----------------------|---------|
| `machine` | `StateMachine` class (Python) / `ControllerType` C++ class | Defines a controller type (L1, L2, Dir) [src/mem/slicc/symbols/StateMachine.py:71-72]() |
| `action` | C++ function in Controller | Atomic operations performed during transitions [src/mem/slicc/symbols/StateMachine.py:149-163]() |
| `transition` | `doTransition()` logic | Changes state based on (State, Event) pair [src/mem/slicc/symbols/StateMachine.py:172-173]() |
| `MessageBuffer` | `RubyWireBuffer` / `MessageBuffer` | Communication channels between machines [src/mem/slicc/symbols/StateMachine.py:63-63]() |

Sources: [src/mem/slicc/symbols/StateMachine.py:48-69](), [src/mem/slicc/symbols/StateMachine.py:111-121](), [src/mem/slicc/parser.py:147-177]()

### CHI Protocol Example
The AMBA CHI protocol implementation in gem5 demonstrates complex state handling.
- **Actions**: `AllocateTBE_Request` reserves a Transaction Buffer Entry (TBE) for a request [src/mem/ruby/protocol/chi/CHI-cache-actions.sm:43-73](). `AllocateTBE_SeqRequest` specifically handles requests originating from a `Sequencer` [src/mem/ruby/protocol/chi/CHI-cache-actions.sm:128-174]().
- **Transitions**: Defined in `.sm` files, mapping events like `Load` to actions like `AllocateTBE_SeqRequest` [src/mem/ruby/protocol/chi/CHI-cache-transitions.sm]().

Sources: [src/mem/ruby/protocol/chi/CHI-cache-actions.sm:43-174](), [src/mem/ruby/protocol/chi/CHI-cache-transitions.sm]()

## Network Models

Ruby supports multiple network models to interconnect controllers.

### Simple Network
The `SimpleNetwork` provides a fast, analytical model of a network. It uses `Switch` and `MessageBuffer` components to simulate hop-based latency without detailed cycle-by-cycle contention modeling [src/mem/ruby/network/simple/SimpleNetwork.cc:62-92](). It connects `MessageBuffer` instances from controllers to `Switch` instances via `SimpleExtLink` and `SimpleIntLink` [src/mem/ruby/network/simple/SimpleNetwork.cc:106-158]().

### Garnet Network
Garnet (not shown in detail in these snippets but referenced) provides a cycle-accurate interconnection network model with virtual channels and pipeline stages.

Sources: [src/mem/ruby/network/simple/SimpleNetwork.cc:62-158](), [src/mem/ruby/network/Network.hh:64-100]()

## Ruby Configuration System

Ruby is highly configurable via Python. The `Ruby.py` script orchestrates the creation of the system.

### Memory Controller Integration
`setup_memory_controllers` connects directory controllers to actual DRAM models. It handles address interleaving and NUMA mapping [configs/ruby/Ruby.py:134-208]().

```python
# From configs/ruby/Ruby.py
for dir_cntrl in dir_cntrls:
    # ... logic to create DRAMInterface ...
    mem_ctrl = m5.objects.MemCtrl(dram=dram_intf)
    mem_ctrl.port = dir_cntrl.memory_out_port
```

Sources: [configs/ruby/Ruby.py:134-208]()

### GPU Integration (VIPER)
The VIPER protocol is used for GPU simulation. It includes specialized components like the `VIPERCoalescer` which aggregates multiple GPU lane requests into single cache line requests [configs/ruby/GPU_VIPER.py:172-184]().

Sources: [configs/ruby/GPU_VIPER.py:104-193]()

## Protocol Summary Table

| Protocol | Implementation File | Key Characteristics |
|----------|---------------------|---------------------|
| **CHI** | `CHI-cache.sm` | Scalable, tile-based Arm CHI protocol [src/mem/ruby/protocol/chi/CHI-cache.sm]() |
| **MOESI_hammer** | `MOESI_hammer.py` | AMD-style broadcast/probe protocol [configs/ruby/MOESI_hammer.py:1-40]() |
| **MESI_Three_Level** | `MESI_Three_Level.py` | L0, L1, L2 hierarchy [configs/ruby/MESI_Three_Level.py:1-20]() |
| **MI_example** | `MI_example.py` | Simple 1-level protocol for education |

Sources: [configs/ruby/MOESI_hammer.py:1-40](), [src/mem/ruby/protocol/chi/CHI-cache.sm:1-50]()

---


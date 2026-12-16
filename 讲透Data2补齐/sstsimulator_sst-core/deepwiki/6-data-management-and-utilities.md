<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 6 Data Management and Utilities · fetched 2026-11-22 -->

# Data Management and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/Makefile.am](src/sst/core/Makefile.am)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/serialization/impl/get_array_size.h](src/sst/core/serialization/impl/get_array_size.h)
- [src/sst/core/serialization/impl/mapper.h](src/sst/core/serialization/impl/mapper.h)
- [src/sst/core/serialization/impl/serialize_optional.h](src/sst/core/serialization/impl/serialize_optional.h)
- [src/sst/core/serialization/impl/serialize_string.h](src/sst/core/serialization/impl/serialize_string.h)
- [src/sst/core/serialization/impl/serialize_unique_ptr.h](src/sst/core/serialization/impl/serialize_unique_ptr.h)
- [src/sst/core/serialization/impl/serialize_variant.h](src/sst/core/serialization/impl/serialize_variant.h)
- [src/sst/core/serialization/objectMap.cc](src/sst/core/serialization/objectMap.cc)
- [src/sst/core/serialization/objectMap.h](src/sst/core/serialization/objectMap.h)
- [src/sst/core/serialization/objectMapDeferred.h](src/sst/core/serialization/objectMapDeferred.h)
- [src/sst/core/serialization/serialize.h](src/sst/core/serialization/serialize.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/testElements/coreTest_Serialization.cc](src/sst/core/testElements/coreTest_Serialization.cc)
- [src/sst/core/timeLord.cc](src/sst/core/timeLord.cc)
- [src/sst/core/unitAlgebra.cc](src/sst/core/unitAlgebra.cc)
- [src/sst/core/unitAlgebra.h](src/sst/core/unitAlgebra.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)
- [tests/refFiles/test_UnitAlgebra.out](tests/refFiles/test_UnitAlgebra.out)
- [tests/test_UnitAlgebra.py](tests/test_UnitAlgebra.py)
- [tests/testsuite_default_Serialization.py](tests/testsuite_default_Serialization.py)

</details>



SST-Core provides essential utilities for managing simulation data, including serialization for checkpointing and cross-rank communication, runtime object introspection, element library discovery, and physical unit handling. These systems support simulation state persistence, debugging, and proper handling of time and memory quantities with units.

The key data management systems include:
- **Serialization System**: Multi-mode serialization framework supporting checkpoint/restart, MPI communication, and object mapping
- **ObjectMap**: Runtime introspection system for navigating and modifying simulation object state
- **SST Info Tool**: Command-line utility for discovering and documenting element libraries
- **UnitAlgebra**: Type-safe arithmetic on physical quantities with automatic unit conversion

This page provides an overview of these utilities and how they integrate within SST-Core. For detailed information on specific subsystems, see sections 6.1-6.4.

## Serialization and Checkpointing Overview

The serialization system provides a multi-mode framework for converting C++ objects to/from binary format, supporting checkpoint/restart, MPI synchronization, and runtime introspection. The `serializer` class operates in four distinct modes, each serving a different purpose in the simulation lifecycle.

**Serialization Modes**

Diagram: Serialization System Modes and Flow
```mermaid
flowchart LR
    Object["C++ Object"] --> Serializer["serializer"]
    
    Serializer --> SIZER["SIZER Mode"]
    Serializer --> PACK["PACK Mode"]
    Serializer --> UNPACK["UNPACK Mode"]
    Serializer --> MAP["MAP Mode"]
    
    SIZER --> SizeCalc["Calculate buffer size"]
    PACK --> PackBuf["Write to buffer"]
    UNPACK --> UnpackBuf["Restore from buffer"]
    MAP --> ObjMap["Create ObjectMap tree"]
    
    SizeCalc --> SizeInfo["size_t bufferSize"]
    PackBuf --> Buffer["char* buffer"]
    UnpackBuf --> NewObj["Restored Object"]
    ObjMap --> Introspect["Runtime Inspection"]
```

Sources: [src/sst/core/serialization/serializer.h:65-115](), [src/sst/core/serialization/serialize.h:86-108]()

**Core Serialization Classes**

Diagram: Key Serialization Classes
```mermaid
classDiagram
    class serializer {
        +SERIALIZE_MODE mode_
        +ser_sizer sizer_
        +ser_packer packer_
        +ser_unpacker unpacker_
        +ser_mapper mapper_
        +start_sizing()
        +start_packing(char*, size_t)
        +start_unpacking(char*, size_t)
        +start_mapping(ObjectMap*)
        +enable_pointer_tracking()
    }
    
    class serialize_impl~T~ {
        +operator()(T&, serializer&, ser_opt_t)
    }
    
    class serializable {
        +serialize_order(serializer&)
    }
    
    class pvt_sst_ser_object {
        <<function>>
    }
    
    serializer --> "ser_sizer" : sizing
    serializer --> "ser_packer" : packing
    serializer --> "ser_unpacker" : unpacking
    serializer --> "ser_mapper" : mapping
    
    pvt_sst_ser_object --> serialize_impl : invokes
    serialize_impl --> serializable : calls serialize_order
```

Sources: [src/sst/core/serialization/serializer.h:118-299](), [src/sst/core/serialization/serialize.h:130-170](), [src/sst/core/serialization/serialize.h:172-246]()

The serialization process uses the `SST_SER` macro to serialize member variables, with optional flags controlling behavior:

| SerOption Flag | Purpose |
|----------------|---------|
| `SerOption::none` | Default serialization |
| `SerOption::as_ptr` | Track non-pointer objects like pointers |
| `SerOption::as_ptr_elem` | Pass as_ptr to container elements |
| `SerOption::map_read_only` | Mark variable read-only in MAP mode |
| `SerOption::no_map` | Exclude from MAP mode |

Sources: [src/sst/core/serialization/serialize.h:53-84](), [src/sst/core/serialization/serialize.h:414-421]()

**Specialized Type Support**

The system provides specialized `serialize_impl` templates for:
- Primitive types via [src/sst/core/serialization/impl/serialize_trivial.h]()
- STL containers via [src/sst/core/serialization/impl/serialize_insertable.h]()
- Arrays via [src/sst/core/serialization/impl/serialize_array.h]()
- Smart pointers via [src/sst/core/serialization/impl/serialize_shared_ptr.h](), [src/sst/core/serialization/impl/serialize_unique_ptr.h]()
- Optional types via [src/sst/core/serialization/impl/serialize_optional.h]()
- Variants via [src/sst/core/serialization/impl/serialize_variant.h]()
- Strings via [src/sst/core/serialization/impl/serialize_string.h]()

Sources: [src/sst/core/serialization/serialize.h:453-467]()

## ObjectMap Introspection System

The `ObjectMap` class hierarchy provides runtime introspection of serialized objects, enabling debugging tools to navigate object hierarchies, inspect values, and modify state. This system is created when `serializer::start_mapping()` is called, generating a navigable tree structure representing the object graph.

**ObjectMap Class Hierarchy**

Diagram: ObjectMap Class Structure
```mermaid
classDiagram
    class ObjectMap {
        #ObjectMapMetaData* mdata_
        #bool read_only_
        +getVariables() ObjectMultimap&
        +getAddr() void*
        +getType() string
        +getName() string
        +getFullName() string
        +selectParent() ObjectMap*
        +selectVariable(string, bool&) ObjectMap*
        +get() string
        +set(string)
        +isFundamental() bool
        +isContainer() bool
    }
    
    class ObjectMapFundamental~T~ {
        #T* addr_
        +get() string
        +set_impl(string)
        +isFundamental() bool
        +getAddr() void*
    }
    
    class ObjectMapClass {
        #void* addr_
        #ObjectMultimap variables_
        +getVariables() ObjectMultimap&
        +addVariable(string, ObjectMap*)
        +removeVariable(string)
    }
    
    class ObjectMapContainer~T~ {
        #T* addr_
        #ObjectMultimap variables_
        +isContainer() bool
        +getVariables() ObjectMultimap&
    }
    
    class ObjectMapDeferred~T~ {
        #T* addr_
        #ObjectMap* obj_
        +activate_callback()
        +deactivate_callback()
    }
    
    ObjectMap <|-- ObjectMapFundamental : specializes
    ObjectMap <|-- ObjectMapClass : specializes
    ObjectMap <|-- ObjectMapContainer : specializes
    ObjectMap <|-- ObjectMapDeferred : specializes
```

Sources: [src/sst/core/serialization/objectMap.h:185-557](), [src/sst/core/serialization/objectMap.h:610-730](), [src/sst/core/serialization/objectMapDeferred.h:28-124]()

**Navigating Object Hierarchies**

Each `ObjectMap` maintains a `ObjectMapMetaData*` pointer that tracks the traversal path through the object graph. This enables:
- `selectVariable(name, loop_detected)` - Navigate to child object
- `selectParent()` - Navigate to parent object
- `getFullName()` - Get full hierarchical path
- Loop detection when circular references exist

The `ObjectMultimap` container stores child variables using `ObjectMultimapCmp` for smart key comparison (numeric keys are compared numerically, not lexicographically).

Sources: [src/sst/core/serialization/objectMap.h:79-102](), [src/sst/core/serialization/objectMap.h:44-63](), [src/sst/core/serialization/objectMap.cc:22-186]()

**Watch Points and Comparisons**

The `ObjectMapComparison` class enables setting watch points on variables:

Diagram: ObjectMapComparison Watch Point System
```mermaid
classDiagram
    class ObjectMapComparison {
        #string name_
        #ObjectMap* obj_
        +compare() bool
        +getCurrentValue() string
        +getVar() void*
        +print(ostream&)
    }
    
    class ObjectMapComparisonFundamental~T~ {
        #T* var1_
        #T* var2_
        #Op op_
        #T value_
        #vector~T~ history_
        +compare() bool
        +getCurrentValue() string
    }
    
    class Op {
        <<enumeration>>
        LT
        LTE
        GT
        GTE
        EQ
        NEQ
        CHANGED
        INVALID
    }
    
    ObjectMapComparison <|-- ObjectMapComparisonFundamental : implements
    ObjectMapComparison --> Op : uses
```

Sources: [src/sst/core/serialization/objectMap.h:114-176](), [src/sst/core/serialization/objectMap.h:747-938]()

**ObjectBuffer for Memory Inspection**

The `ObjectBuffer` class provides direct memory access for advanced debugging:

```cpp
// Defined in objectMap.h
class ObjectBuffer {
    void* addr_;
    size_t size_;
public:
    void* getBuffer() const { return addr_; }
    size_t getSize() const { return size_; }
};
```

Sources: [src/sst/core/serialization/objectMap.h:1062-1096]()

## SST Info Tool Architecture

The `sst-info` utility queries element libraries to display component metadata, parameters, ports, and statistics. It uses the `ElemLoader` to dynamically load libraries and the `ELI::InfoDatabase` to retrieve element information.

**SST Info Execution Flow**

Diagram: SST Info Tool Architecture
```mermaid
flowchart TD
    CLI["sst-info command"] --> SSTInfoConfig["SSTInfoConfig::parseCmdLine()"]
    SSTInfoConfig --> ElemLoader["ElemLoader"]
    
    ElemLoader --> SearchPaths["searchPaths string"]
    ElemLoader --> LoadLib["loadLibrary(elemlib, err_os)"]
    LoadLib --> dlopen["dlopen(libname.so)"]
    dlopen --> ELI["ELI::LoadedLibraries"]
    
    ELI --> InfoDB["ELI::InfoDatabase"]
    InfoDB --> CompLib["getLibrary~Component~(elemlib)"]
    InfoDB --> SubLib["getLibrary~SubComponent~(elemlib)"]
    InfoDB --> ModLib["getLibrary~Module~(elemlib)"]
    
    CompLib --> SSTLibInfo["SSTLibraryInfo"]
    SubLib --> SSTLibInfo
    ModLib --> SSTLibInfo
    
    SSTLibInfo --> Output{"Output Format"}
    Output -->|"Human"| HumanOut["outputHumanReadable()"]
    Output -->|"XML"| XMLOut["outputXML()"]
    Output -->|"Interactive"| IntOut["InteractiveWindow"]
```

Sources: [src/sst/core/sstinfo.cc:143-187](), [src/sst/core/sstinfo.cc:615-650](), [src/sst/core/elemLoader.cc:145-294]()

**Key Classes**

| Class | File | Purpose |
|-------|------|---------|
| `SSTInfoConfig` | [src/sst/core/sstinfo.h:42-156]() | Command-line parsing and configuration |
| `SSTLibraryInfo` | [src/sst/core/sstinfo.h:164-316]() | Per-library information container |
| `ElemLoader` | [src/sst/core/elemLoader.h:23-53]() | Dynamic library loading |
| `Factory` | [src/sst/core/factory.h:54-387]() | Element instantiation and validation |

**Interactive Mode Commands**

When invoked with `-i`, SST Info provides an ncurses-based interface (if available):

| Command | Syntax | Purpose |
|---------|--------|---------|
| `list` | `list [all\|libraries\|lib[.comp]]` | Display library/component information |
| `find` | `find <field> <search>` | Search components by field content |
| `help` | `help [command]` | Display help information |
| `quit` | `quit` | Exit interactive mode |

The search fields include: `description`, `version`, `compiledate`, `category`, `interface`, `parameters`, `ports`, `subcomponents`, `statistics`, `profile`, `attributes`.

Sources: [src/sst/core/sstinfo.cc:189-306](), [src/sst/core/sstinfo.cc:326-426]()

**Library Information Storage**

Diagram: SSTLibraryInfo Structure
```mermaid
classDiagram
    class SSTLibraryInfo {
        -string m_name
        -map~string,vector~ComponentInfo~~ m_components
        -bool m_libraryFilter
        -vector~string~ m_componentFilters
        -vector~string~ m_componentNames
        +setAllLibraryInfo()
        +setLibraryInfo(baseName, compName, info)
        +outputText(stringstream&)
        +filterSearch(stringstream&, tag, searchTerm)
    }
    
    class ComponentInfo {
        +string componentName
        +vector~string~ stringIndexer
        +map~string,string~ infoMap
    }
    
    SSTLibraryInfo --> ComponentInfo : contains
    
    class ELI_InfoDatabase {
        <<template>>
        +getLibrary~BaseType~(libname) InfoLibrary*
    }
    
    SSTLibraryInfo ..> ELI_InfoDatabase : queries
```

Sources: [src/sst/core/sstinfo.h:164-316](), [src/sst/core/sstinfo.cc:843-1041]()

## UnitAlgebra for Physical Quantities

The `UnitAlgebra` class provides type-safe arithmetic on physical quantities with automatic unit checking and conversion. It uses the `Units` class to track numerator/denominator units and `sst_big_num` (a `decimal_fixedpoint<3,3>` type) for high-precision values.

**UnitAlgebra Architecture**

Diagram: UnitAlgebra Class Structure
```mermaid
classDiagram
    class UnitAlgebra {
        -Units unit
        -sst_big_num value
        +UnitAlgebra(string)
        +operator+=(UnitAlgebra&)
        +operator-=(UnitAlgebra&)
        +operator*=(UnitAlgebra&)
        +operator/=(UnitAlgebra&)
        +operator==(UnitAlgebra&) bool
        +operator~(UnitAlgebra&) bool
        +toString(precision) string
        +toStringBestSI(precision) string
        +hasUnits(string) bool
        +getValue() sst_big_num
        +getRoundedValue() int64_t
        +invert() UnitAlgebra&
    }
    
    class Units {
        -vector~unit_id_t~ numerator
        -vector~unit_id_t~ denominator
        +Units(string, sst_big_num&)
        +operator*=(Units&)
        +operator/=(Units&)
        +operator==(Units&) bool
        +invert() Units&
        +toString() string
        +static registerBaseUnit(string)
        +static registerCompoundUnit(string, string)
    }
    
    class sst_big_num {
        <<typedef decimal_fixedpoint~3,3~>>
        +operator+=(sst_big_num&)
        +operator-=(sst_big_num&)
        +operator*=(sst_big_num&)
        +operator/=(sst_big_num&)
        +toString(precision) string
    }
    
    UnitAlgebra --> Units : contains
    UnitAlgebra --> sst_big_num : contains
```

Sources: [src/sst/core/unitAlgebra.h:106-308](), [src/sst/core/unitAlgebra.h:41-98](), [src/sst/core/decimal_fixedpoint.h:34-1276]()

**Unit System**

Base units are registered in static maps:

| Map | Type | Purpose |
|-----|------|---------|
| `valid_base_units` | `map<string, unit_id_t>` | Base units (s, B, b, events) |
| `valid_compound_units` | `map<string, pair<Units, sst_big_num>>` | Compound units (Hz, Bps, bps) |
| `unit_strings` | `map<unit_id_t, string>` | ID to name mapping |

SI prefixes (a, f, p, n, u, m, k, K, M, G, T, P, E) and binary prefixes (Ki, Mi, Gi, Ti, Pi, Ei) are handled in `si_unit_map()`.

Sources: [src/sst/core/unitAlgebra.cc:44-56](), [src/sst/core/unitAlgebra.h:41-63](), [src/sst/core/unitAlgebra.cc:165-213]()

**Parsing and Arithmetic**

The `UnitAlgebra(const string&)` constructor parses strings like `"10ns"`, `"2GHz"`, `"4MiB"`. The `Units::addUnit()` method handles SI prefix extraction and unit lookup:

```
Format: NUMBER UNITS
  UNITS = NUMERATOR [/ DENOMINATOR]
  NUMERATOR|DENOMINATOR = UNIT[-UNIT]*
  UNIT = [SI_PREFIX] BASE|COMPOUND_UNIT
```

Arithmetic operations check unit compatibility:
- Addition/subtraction: Units must match
- Multiplication: Units are combined (numerators concatenated)
- Division: Units are inverted and combined
- Comparison: Units must match

Sources: [src/sst/core/unitAlgebra.cc:251-437](), [src/sst/core/unitAlgebra.cc:92-163]()

**Integration with TimeLord**

The `TimeLord` class uses `UnitAlgebra` to convert between time strings and simulation cycles:

```cpp
// In TimeLord
TimeConverter* getTimeConverter(const UnitAlgebra& ts) {
    UnitAlgebra period = ts;
    UnitAlgebra uaFactor = period / timeBase;  // Convert to cycles
    SimTime_t simCycles = uaFactor.getRoundedValue();
    return getTimeConverter(simCycles);
}
```

Sources: [src/sst/core/timeLord.cc:59-116]()

**ObjectMap Integration**

`UnitAlgebra` provides specialized `ObjectMapFundamental<UnitAlgebra>` for runtime inspection, displaying values in SI format via `toStringBestSI()`.

Sources: [src/sst/core/unitAlgebra.h:409-462](), [src/sst/core/timeLord.cc:185-261]()



## Thread Safety Utilities

SST-Core provides several thread-safe data structures and synchronization primitives in the `ThreadSafe` namespace to assist with parallel simulation. These utilities help manage concurrent access to data and synchronization between threads.

### Key Components

```mermaid
classDiagram
    class Barrier {
        -size_t origCount
        -atomic<bool> enabled
        -atomic<size_t> count
        -atomic<size_t> generation
        +Barrier(size_t)
        +wait()
        +resize()
        +disable()
    }
    
    class Spinlock {
        -atomic_flag latch
        +lock()
        +unlock()
    }
    
    class EmptySpinlock {
        +lock()
        +unlock()
    }
    
    class BoundedQueue~T~ {
        -cell_t* data
        -atomic<size_t> rPtr
        -atomic<size_t> wPtr
        +initialize(size_t)
        +size()
        +empty()
        +try_insert(T)
        +try_remove(T&)
        +remove()
    }
    
    class UnboundedQueue~T~ {
        -Node* first
        -Node* last
        -Spinlock consumerLock
        -Spinlock producerLock
        +insert(T)
        +try_remove(T&)
        +remove()
    }
    
    Spinlock <|-- EmptySpinlock : specialization
```

### Thread Synchronization

The `Barrier` class provides thread synchronization functionality similar to pthreads barriers. It allows multiple threads to wait until all threads have reached a certain point in code execution.

Usage example:
```cpp
SST::Core::ThreadSafe::Barrier barrier(numThreads);

// In each thread:
barrier.wait();  // Wait for all threads to reach this point
```

### Thread-Safe Containers

The thread-safe containers provide concurrent access to queue data structures:

1. **BoundedQueue**: A fixed-size lock-free queue using atomic operations
2. **UnboundedQueue**: A dynamically-sized queue using spinlocks

Usage example:
```cpp
// Create a bounded queue
SST::Core::ThreadSafe::BoundedQueue<Event*> eventQueue(1024);

// Producer thread
eventQueue.try_insert(newEvent);

// Consumer thread
Event* event = eventQueue.remove();
```

### Locking Primitives

1. **Spinlock**: A lightweight spin-based mutex implementation
2. **EmptySpinlock**: A no-op spinlock for when locking is conditionally needed

Additionally, helper functions for atomic operations include:
- `atomic_fetch_max`: Atomically updates a value to the maximum of current and new value
- `atomic_fetch_min`: Atomically updates a value to the minimum of current and new value

Sources: [src/sst/core/threadsafe.h:1-359]().

## Memory Management

SST-Core provides memory management utilities to optimize allocation for frequently created and destroyed objects, particularly events and activities during simulation.

### Memory Pool System

The `MemPoolItem` base class serves as the foundation for classes that use memory pools, providing efficient allocation and deallocation of objects that are created and destroyed frequently.

```mermaid
classDiagram
    class MemPoolItem {
        +void* operator new(size_t)
        +void operator delete(void*)
        +toString()
        +print()
    }
    
    class serializable {
        +serialize_order()
    }
    
    MemPoolItem --|> serializable : inherits
    
    class Activity {
        +execute()
        +getDeliveryTime()
    }
    
    class Event {
        +serialize_order()
        +getDeliveryTime()
    }
    
    Activity --|> MemPoolItem : inherits
    Event --|> Activity : inherits
```

Key features:
1. Custom memory allocation for pool-managed objects
2. Reduced allocation overhead for frequently created objects
3. Integration with the serialization system for checkpoint/restart capability
4. String representation for debugging and logging

### Usage

Classes that need to benefit from memory pooling should inherit from `MemPoolItem`:

```cpp
class MyEvent : public SST::Core::MemPoolItem {
public:
    // Custom constructors and methods
    
    // Override if custom string representation is needed
    std::string toString() const override {
        return "MyEvent: " + std::to_string(someValue);
    }
    
private:
    int someValue;
};

// Objects will now use memory pooling
MyEvent* event = new MyEvent();
// When done
delete event;  // Returns to memory pool instead of free()
```

Sources: [src/sst/core/mempool.h:1-61]().

## Interactive Debugging

SST-Core provides tools for interactive debugging during simulation runs, allowing inspection and manipulation of simulation state.

### SimpleDebugger

The `SimpleDebugger` class provides an interactive command-line interface that can be launched during simulation, allowing users to:

1. Examine component state
2. Inspect variable values
3. Navigate component hierarchy
4. Set watch points
5. Control simulation execution

```mermaid
flowchart TD
    A["Simulation"] --> B["Interactive Console"]
    B --> C["SimpleDebugger"]
    
    C --> D["Command Interpreter"]
    D --> E["pwd command"]
    D --> F["ls command"]
    D --> G["cd command"]
    D --> H["print command"]
    D --> I["set command"]
    D --> J["time command"]
    D --> K["run command"]
    D --> L["watch command"]
    D --> M["unwatch command"]
    
    E --> N["ObjectMap System"]
    F --> N
    G --> N
    H --> N
    I --> N
    
    L --> O["WatchPoint System"]
    M --> O
    
    J --> P["Simulation Control"]
    K --> P
```

### Command Reference

| Command | Description |
|---------|-------------|
| pwd | Print current component path |
| ls | List subcomponents and variables |
| cd [component] | Change to another component |
| print [variable] | Display variable value |
| set [variable] [value] | Set variable value |
| time | Show current simulation time |
| run [cycles] | Run simulation for specified cycles |
| watch [component.variable] | Set a watchpoint |
| unwatch [id] | Remove a watchpoint |

### ObjectMap System

The debugging interface uses the `ObjectMap` system from the serialization infrastructure to access and modify component state during runtime. This provides a unified view of the simulation object hierarchy and their state.

Sources: [src/sst/core/impl/interactive/simpleDebug.h:1-84](). [src/sst/core/impl/interactive/simpleDebug.cc:1-125](). [src/sst/core/serialization/objectMapDeferred.h]().

## Profiling Tools

SST-Core includes profiling tools to help measure and analyze simulation performance, particularly focusing on event and clock handler execution times.

### Core Profiling Infrastructure

The core profiling system provides timing functions to measure execution time of code segments:

```cpp
// Get the current time
SST::Core::Profile::ProfData_t start = SST::Core::Profile::now();

// Code to measure
// ...

// Calculate elapsed time
double elapsed = SST::Core::Profile::getElapsed(start);
```

### Handler Profiling Tools

SST provides specialized tools for profiling different handler types:

1. **EventHandlerProfileTool**: Profiles event handler execution
2. **ClockHandlerProfileTool**: Profiles clock handler execution

```mermaid
classDiagram
    class ProfileTool {
        <<abstract>>
        +registerProfilePoint()
        +output()
    }
    
    class EventHandlerProfileTool {
        -Profile_Level profile_level_
        -bool track_ports_
        -bool profile_sends_
        -bool profile_receives_
        +beforeHandler()
        +afterHandler()
        +eventSent()
    }
    
    class ClockHandlerProfileTool {
        -Profile_Level profile_level_
        +beforeHandler()
        +afterHandler()
    }
    
    ProfileTool <|-- EventHandlerProfileTool : extends
    ProfileTool <|-- ClockHandlerProfileTool : extends
    
    class EventHandlerProfileToolCount {
        -map~string,event_data_t~ data_
        +beforeHandler()
        +afterHandler()
        +eventSent()
        +output()
    }
    
    class EventHandlerProfileToolTime {
        -map~string,timing_data_t~ data_
        +beforeHandler()
        +afterHandler()
        +output()
    }
    
    EventHandlerProfileTool <|-- EventHandlerProfileToolCount : extends
    EventHandlerProfileTool <|-- EventHandlerProfileToolTime : extends
```

### Using Profiling Tools

Profiling tools can be configured in the SST input file:

```python
# In your SST Python configuration
sst.setProfileInfo({
    "handler": {
        "module": "sst.profile.handler.event.time",
        "params": {
            "level": "component",
            "track_ports": "true",
            "profile_sends": "false",
            "profile_receives": "true"
        }
    }
})
```

The profiling system can generate reports showing:
- Call counts for handlers
- Total time spent in handlers
- Average execution time
- Statistics by component type, individual component, or globally

Sources: [src/sst/core/profile.h:1-67](). [src/sst/core/profile/eventHandlerProfileTool.h:1-295](). [src/sst/core/profile/clockHandlerProfileTool.h:1-167]().

## Warning Macros

SST-Core provides a set of warning macros to help manage compiler warnings across different compiler versions and platforms. These macros standardize the way warnings are suppressed, making the codebase more portable.

### Key Macros

```mermaid
flowchart TD
    A["SST Warning Macros"] --> B["Compiler Detection"]
    B --> C["GCC Macros"]
    B --> D["Clang Macros"]
    B --> E["Other Compiler Macros"]
    
    C --> F["GCC Warning Controls"]
    D --> G["Clang Warning Controls"]
    E --> H["No-op Macros"]
    
    F --> I["DISABLE_WARN_..."]
    G --> I
    H --> I
    
    I --> J["REENABLE_WARNING"]
```

Common warning control macros include:

| Macro | Purpose |
|-------|---------|
| DISABLE_WARN_DEPRECATED_REGISTER | Suppress warnings about deprecated 'register' keyword |
| DISABLE_WARN_FORMAT_SECURITY | Suppress format security warnings |
| DISABLE_WARN_MAYBE_UNINITIALIZED | Suppress potentially uninitialized variable warnings |
| DISABLE_WARN_STRICT_ALIASING | Suppress strict aliasing warnings |
| DISABLE_WARN_MISSING_OVERRIDE | Suppress missing override/virtual warnings |
| DISABLE_WARN_DEPRECATED_DECLARATION | Suppress deprecated declaration warnings |
| REENABLE_WARNING | Re-enable warnings previously disabled |

### Usage Example

```cpp
// Disable a specific warning for a section of code
DISABLE_WARN_DEPRECATED_DECLARATION
someDeprecatedFunction();
REENABLE_WARNING
```

The system automatically detects the compiler being used (GCC, Clang, or other) and applies appropriate pragmas to control warnings.

Sources: [src/sst/core/warnmacros.h:1-95]().

## Element Library Interface (ELI)

While the Element Library Interface (ELI) system is covered in detail in [Element Library Interface](#5.3), it's worth noting some utility functions for categorizing components.

### Category Information Utilities

The ELI system provides a mechanism for categorizing elements:

```cpp
// In component class definition
SST_ELI_CATEGORY_INFO(COMPONENT_CATEGORY_PROCESSOR)
```

Predefined categories include:
- COMPONENT_CATEGORY_PROCESSOR
- COMPONENT_CATEGORY_MEMORY
- COMPONENT_CATEGORY_NETWORK
- COMPONENT_CATEGORY_SYSTEM
- COMPONENT_CATEGORY_UNCATEGORIZED

This categorization helps with organization in the SST Info Tool and documentation.

Sources: [src/sst/core/eli/categoryInfo.h:1-69](). [src/sst/core/eli/interfaceInfo.h:1-70]().

## Miscellaneous Utilities

SST-Core provides several additional utility classes and functions:

### Serialization Utility Functions

The serialization system includes utility helper functions for template type matching and comparison:

- `is_same_template_v`: Determines if two template types are the same
- `is_same_type_template_v`: Checks if a type matches a specific template

```cpp
// Example usage in serialization code
template <typename T>
constexpr bool is_adapter_v = is_same_type_template_v<T, std::stack> || 
                             is_same_type_template_v<T, std::queue>;
```

Sources: [src/sst/core/serialization/impl/serialize_utility.h:1-40]().

### Additional Resources

For complete details about specific utilities, refer to the source code in the SST-Core repository. The utilities and tools described here are designed to make simulation development, debugging, and analysis more efficient within the SST framework.

---


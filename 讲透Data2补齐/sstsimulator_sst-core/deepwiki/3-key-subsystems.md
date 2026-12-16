<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 3 Key Subsystems · fetched 2026-11-22 -->

# Key Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/statapi/stataccumulator.h](src/sst/core/statapi/stataccumulator.h)
- [src/sst/core/statapi/statbase.cc](src/sst/core/statapi/statbase.cc)
- [src/sst/core/statapi/statbase.h](src/sst/core/statapi/statbase.h)
- [src/sst/core/statapi/statengine.cc](src/sst/core/statapi/statengine.cc)
- [src/sst/core/statapi/statengine.h](src/sst/core/statapi/statengine.h)
- [src/sst/core/statapi/statfieldinfo.cc](src/sst/core/statapi/statfieldinfo.cc)
- [src/sst/core/statapi/statfieldinfo.h](src/sst/core/statapi/statfieldinfo.h)
- [src/sst/core/statapi/stathistogram.h](src/sst/core/statapi/stathistogram.h)
- [src/sst/core/statapi/statnull.h](src/sst/core/statapi/statnull.h)
- [src/sst/core/statapi/statuniquecount.h](src/sst/core/statapi/statuniquecount.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)

</details>



## Overview

This document provides a detailed overview of the core subsystems that comprise the Structural Simulation Toolkit (SST) Core. These subsystems form the foundation upon which simulation models are built, providing essential services including parameter handling, component creation, statistics collection, and more. Understanding these subsystems is critical for both users creating simulation models and developers extending SST's capabilities.

This page focuses on the internal architecture of the major subsystems rather than their usage patterns. For information about developing components, see the Component System documentation [2.2](#2.2). For information about the overall simulation engine, see [2.1](#2.1).

## Parameter Management System

The Parameter Management System provides infrastructure for defining, storing, and retrieving configuration values used by components and subcomponents. It supports various data types, parameter validation, and shared parameter sets.

```mermaid
classDiagram
    class Params {
        +find<T>(string key, T defaultValue)
        +find<T>(string key, bool& found)
        +find_array<T>(string key, vector<T>& vec)
        +find_set<T>(string key, set<T>& set)
        +find_map<keyT, valT>(string key, map<keyT, valT>& map)
        +insert(string key, string value)
        +contains(string key)
        +verifyKey(string key)
        -std::map<uint32_t, string> my_data
        -vector<KeySet_t> allowedKeys
    }
    
    class Component {
        -Params params
        +getParams()
    }
    
    class SubComponent {
        -Params params
        +getParams()
    }
    
    Component --> Params : uses
    SubComponent --> Params : uses
    
    class ConfigGraph {
        +addComponent()
        +addLink()
    }
    
    ConfigGraph --> Params : creates and populates
```

The `Params` class is a key-value store that handles parameter management with the following capabilities:

- **Type Conversion**: Automatically converts string values to appropriate types (ints, floats, booleans, etc.) when retrieving values
- **Parameter Validation**: Verifies parameters against allowed parameter lists
- **Default Values**: Supports default values when parameters aren't found
- **Shared Parameters**: Allows parameter sets to be shared between components
- **Nested Data Structures**: Supports arrays, sets, and maps through string parsing of formatted inputs
- **Scoped Parameters**: Provides access to subsets of parameters using a scoped prefix

Parameter values can come from various sources:
- Python/JSON model definition files
- Command line options
- Shared parameter sets

Example of basic parameter retrieval:

```cpp
// Get a parameter as int32_t, with default value 0
int32_t value = params.find<int32_t>("my_param", 0);

// Get a parameter as string, checking if it exists
bool found = false;
std::string value = params.find<std::string>("my_param", found);
if (found) {
    // Use value
}
```

Example of complex parameter types:
```cpp
// Retrieve an array parameter
std::vector<int> array_values;
params.find_array<int>("array_param", array_values);

// Retrieve a map parameter
std::map<std::string, int> map_values;
params.find_map<std::string, int>("map_param", map_values);
```

Sources: [src/sst/core/params.h:45-956](), [src/sst/core/params.cc:27-492](), [tests/test_ParamComponent.py:1-109](), [tests/refFiles/test_ParamComponent.out:1-37]()

## Factory System

The Factory System is responsible for discovering, loading, and instantiating components, subcomponents, statistics, and other SST elements. It implements a factory pattern to dynamically create objects based on their type identifiers.

```mermaid
classDiagram
    class Factory {
        +CreateComponent(ComponentId_t id, string type, Params& params)
        +Create<BaseT>(string type, ARGS... args)
        +CreateWithParams<BaseT>(string type, Params& params, ARGS... args)
        +requireLibrary(string lib)
        +doesSubComponentExist(string type)
        +findLibrary(string name)
        +getParamNames(string type)
        -loadLibrary(string name)
        -static Factory* instance
        -searchPaths
        -ElemLoader* loader
    }
    
    class ElemLoader {
        +loadLibrary(string name)
    }
    
    class ELI {
        <<Element Library Interface>>
        +InfoDatabase
        +BuilderDatabase
    }
    
    class Component {
    }
    
    class SubComponent {
    }
    
    class Statistic {
    }
    
    Factory --> ElemLoader : uses
    Factory --> ELI : queries
    Factory ..> Component : creates
    Factory ..> SubComponent : creates
    Factory ..> Statistic : creates
    ElemLoader --> "dyn libs" : loads
```

The Factory provides methods to:

1. **Create Components**: Instantiates simulation components by name
2. **Create SubComponents**: Creates subcomponents attached to components
3. **Create Statistics**: Instantiates statistics collection objects
4. **Load Libraries**: Dynamically loads element libraries containing components
5. **Validate Interfaces**: Checks ports, parameters, statistics for compatibility

The Factory uses Element Library Interface (ELI) metadata to discover available elements and their interfaces, parameters, ports, and other characteristics.

Key operations:

```cpp
// Create a component of specific type with parameters
Component* comp = Factory::getFactory()->CreateComponent(id, "library.componentname", params);

// Create a statistic with specific type and component
Statistic<T>* stat = Factory::getFactory()->CreateStatistic<T>(type, comp, statName, statSubId, params);

// Create a generic module with parameters
Module* mod = Factory::getFactory()->CreateWithParams<Module>(type, params);
```

The Factory serves as the central access point for all element creation in SST. During simulation initialization, it:

1. Parses simulation model to identify required components
2. Loads required libraries using `ElemLoader`
3. Instantiates components and connects them
4. Creates statistics and other supporting objects

Sources: [src/sst/core/factory.h:31-352](), [src/sst/core/factory.cc:46-655]()

## Statistics System

The Statistics System provides a framework for collecting, processing, and outputting statistical data from simulation components. It supports different statistic types, collection methods, and output formats.

```mermaid
classDiagram
    class StatisticBase {
        +enable()
        +disable()
        +clearStatisticData()
        +getCompName()
        +getStatName()
        +incrementCollectionCount()
        #registerOutputFields()
        #outputStatisticFields()
        -StatisticInfo* info_
    }
    
    class Statistic~T~ {
        +addData(T data)
        +addDataNTimes(uint64_t N, T data)
        #addData_impl(T data)
    }
    
    class StatisticOutput {
        +output(StatisticBase* stat)
        +startOfSimulation()
        +endOfSimulation()
        +registerStatistic(StatisticBase* stat)
    }
    
    class StatisticOutputCSV {
    }
    
    class StatisticOutputJSON {
    }
    
    class StatisticOutputTXT {
    }
    
    class StatisticProcessingEngine {
        +performStatisticOutput(StatisticBase* stat)
        +performGlobalStatisticOutput()
        +registerStatisticWithEngine(StatisticBase* stat)
        -handleStatisticEngineClockEvent()
        -m_EventStatisticArray
        -m_PeriodicStatisticMap
    }
    
    class AccumulatorStatistic {
        +getSum()
        +getMax()
        +getMin()
        +getArithmeticMean()
    }
    
    class HistogramStatistic {
        +getBinCount()
        +getBinStart()
        +getBinWidth()
        +getCountForBin(int bin)
    }
    
    StatisticBase <|-- Statistic~T~
    Statistic~T~ <|-- AccumulatorStatistic
    Statistic~T~ <|-- HistogramStatistic
    
    StatisticOutput <|-- StatisticOutputCSV
    StatisticOutput <|-- StatisticOutputJSON
    StatisticOutput <|-- StatisticOutputTXT
    
    StatisticProcessingEngine --> StatisticBase : manages
    StatisticProcessingEngine --> StatisticOutput : uses
    Component --> StatisticBase : owns
```

Key components of the Statistics System include:

1. **StatisticBase**: Base class for all statistics
2. **Statistic<T>**: Template class for type-specific statistics
3. **Statistics Implementations**: Specialized statistics types:
   - **AccumulatorStatistic**: Collects sum, min, max, mean
   - **HistogramStatistic**: Collects data distribution in bins
   - **UniqueCountStatistic**: Counts unique values
4. **StatisticProcessingEngine**: Central manager of statistics collection and output
5. **StatisticOutput**: Base class for output formats (CSV, JSON, TXT, HDF5)

Statistics collection modes:

- **Periodic**: Statistics output at regular time intervals
- **Count**: Statistics output after a specific number of data points
- **End-of-Simulation**: Statistics output at simulation end

The Statistics System workflow is:

1. Components register statistics during initialization
2. During simulation, components add data to statistics
3. Based on collection mode, the StatisticProcessingEngine triggers output
4. StatisticOutput implementations format and write the data

Example statistics usage:

```cpp
// Register an accumulator statistic in a component
Statistic<uint64_t>* myStat = registerStatistic<uint64_t>("stat_name");

// Add data to the statistic during simulation
myStat->addData(value);

// Add the same value multiple times
myStat->addDataNTimes(10, value);
```

Statistics can be configured via simulation parameters:
- Collection frequency
- Output format
- Start/stop times
- Reset behavior

Sources: [src/sst/core/statapi/statbase.h:47-495](), [src/sst/core/statapi/statbase.cc:37-296](), [src/sst/core/statapi/statengine.h:56-167](), [src/sst/core/statapi/statengine.cc:31-604](), [src/sst/core/statapi/stataccumulator.h:44-309]()

## Component System

The Component System defines the hierarchical structure of simulation elements. It consists of Components (top-level simulation entities) and SubComponents (modular parts that extend component functionality).

```mermaid
classDiagram
    class BaseComponent {
        +registerClock(string freq, ClockHandler* handler)
        +registerStatistic<T>(string name)
        +configureSelfLink(string name, TimeConverter* tc)
        +configureLink(string name, TimeConverter* tc)
        #getId() ComponentId_t
        #getName() string
        #init(phase)
        #setup()
        #finish()
    }
    
    class Component {
        +setPrimaryComponent()
        +primaryComponentDoNotEndSim()
        +primaryComponentOKToEndSim()
    }
    
    class SubComponent {
        +SubComponent(ComponentId_t id)
    }
    
    class Link {
        +send(Event* ev)
        +recv()
        +setFunctor(HandlerBase* functor)
    }
    
    class Module {
        <<Interface>>
    }
    
    BaseComponent <|-- Component
    BaseComponent <|-- SubComponent
    Module <|-- BaseComponent
    BaseComponent --> Link : uses
    Component o-- SubComponent : contains
```

The core classes in the Component System are:

1. **BaseComponent**: Abstract base class providing core functionality:
   - Link configuration and event handling
   - Clock registration
   - Statistics registration
   - Parameter access
   - Lifecycle hooks (init, setup, finish)

2. **Component**: Represents a top-level simulation entity
   - Created directly by the simulation engine
   - Can serve as a primary component (controls simulation end)
   - Contains and manages SubComponents

3. **SubComponent**: Modular, reusable components
   - Extends Component functionality
   - Created by parent Component or other SubComponents
   - Shares same API as Component
   - Can be dynamically loaded and configured

The Component lifecycle consists of:

1. **Construction**: Component objects created by Factory
2. **Initialization**: `init()` called in phases until no more data is exchanged
3. **Setup**: `setup()` called after initialization but before simulation starts
4. **Run**: Simulation executes, components process events
5. **Finish**: `finish()` called after simulation ends
6. **Destruction**: Component objects destroyed

Components communicate with each other through:
- **Links**: For exchanging events with other components
- **SubComponents**: For internal structure and modularity
- **Shared Parameters**: For common configuration values

SubComponents provide a way to:
- Create reusable, modular component pieces
- Support plug-in architectures within components
- Implement complex component behaviors without monolithic classes

Sources: [src/sst/core/component.h:29-85](), [src/sst/core/component.cc:26-41](), [src/sst/core/subcomponent.h:28-86](), [src/sst/core/subcomponent.cc:20-33]()

## Configuration and Model Definition

SST Core supports multiple ways to define simulation models, with Python being the primary approach and JSON as an alternative format. The Configuration System manages the creation and representation of the simulation graph.

```mermaid
flowchart TD
    subgraph "Model Definition"
        PythonModel["Python Model\n.py files"]
        JSONModel["JSON Model\n.json files"]
    end
    
    subgraph "Configuration"
        ConfigGraph["ConfigGraph"]
        ConfigComponent["ConfigComponent"]
        ConfigLink["ConfigLink"]
        Params["Params"]
    end
    
    subgraph "Runtime"
        Factory["Factory"]
        Component["Components"]
        Links["Links"]
    end
    
    PythonModel --> ConfigGraph
    JSONModel --> ConfigGraph
    
    ConfigGraph --> ConfigComponent
    ConfigGraph --> ConfigLink
    ConfigComponent --> Params
    
    ConfigGraph --> Factory
    Factory --> Component
    Factory --> Links
```

The key elements of the Configuration System are:

1. **ConfigGraph**: Represents the complete simulation model
   - Contains components, links, and statistics
   - Serves as the intermediate representation between model definition and runtime objects

2. **ConfigComponent**: Configuration data for a component
   - Type, name, parameters
   - Links and statistics
   - Rank/thread assignments for parallel simulations

3. **ConfigLink**: Configuration data for links between components
   - Connected components and ports
   - Latency settings
   - Name and properties

4. **Model Serialization**: Models can be saved and loaded in JSON format
   - Supports checkpointing and saving model state
   - Enables model inspection and visualization
   - Facilitates model distribution and reuse

SST supports multiple model definition approaches:

**Python Model Definition**:
- Primary method for defining simulations
- Uses Python API to create components and links
- Full programming language capabilities (loops, conditionals, etc.)
- Interactive debugging and development

**JSON Model Definition**:
- Alternative representation for simulations
- Human and machine-readable format
- Supports all the same configuration options as Python
- Easier to generate programmatically or by tools

The JSON model format includes:
- Component definitions (type, parameters, statistics)
- Link configuration
- Simulation options
- Statistics configuration
- Shared parameter sets

The model configuration process:
1. Model file is parsed (Python or JSON)
2. ConfigGraph is constructed with components and links
3. Factory creates actual Component objects from ConfigGraph
4. Components are initialized and connected
5. Simulation begins

Sources: [src/sst/core/model/json/jsonmodel.h:14-81](), [src/sst/core/model/json/jsonmodel.cc:15-657](), [src/sst/core/cfgoutput/jsonConfigOutput.h:14-35](), [src/sst/core/cfgoutput/jsonConfigOutput.cc:15-305]()

## Factory and Element Library Interface (ELI)

The Element Library Interface (ELI) provides a mechanism for components, subcomponents, and other SST elements to register themselves with the Factory system. It enables dynamic discovery of available elements and their capabilities.

```mermaid
classDiagram
    class Factory {
        +CreateComponent()
        +Create~T~()
        +requireLibrary()
    }
    
    class ELI {
        +ElementInfo
        +ComponentInfo
        +InfoLibrary
        +BuilderLibrary
    }
    
    class InfoDatabase {
        +getLibrary~T~(string name)
        +getInfo(string name)
    }
    
    class BuilderDatabase {
        +getFactory(string name)
        +create(args...)
    }
    
    class Component {
        +SST_ELI_REGISTER_COMPONENT()
    }
    
    class SubComponent {
        +SST_ELI_REGISTER_SUBCOMPONENT()
    }
    
    Factory --> ELI : uses
    ELI --> InfoDatabase : contains
    ELI --> BuilderDatabase : contains
    Component ..> ELI : registers with
    SubComponent ..> ELI : registers with
```

The ELI system provides:

1. **Element Registration**: Macros for registering component types with metadata
2. **Information Database**: Stores metadata about elements (parameters, ports, etc.)
3. **Builder Database**: Stores factory functions to create element instances
4. **Interface Discovery**: Allows querying of element capabilities

Key ELI registration macros include:

```cpp
// Register a component
SST_ELI_REGISTER_COMPONENT(
    MyComponent,         // Class name
    "mylib",             // Library name
    "MyComponent",       // Component name
    SST_ELI_ELEMENT_VERSION(1,0,0),  // Version
    "My component description",       // Description
    COMPONENT_CATEGORY_PROCESSOR      // Category
)

// Register a subcomponent
SST_ELI_REGISTER_SUBCOMPONENT(
    MySubComponent,      // Class name
    "mylib",             // Library name
    "MySubComponent",    // SubComponent name
    SST_ELI_ELEMENT_VERSION(1,0,0),  // Version
    "My subcomponent description",    // Description
    SubComponentInterface           // Interface type
)
```

Elements can register:
- **Parameters**: Input parameters with descriptions and default values
- **Ports**: Communication ports with supported event types
- **Statistics**: Available statistics with data types and descriptions
- **SubComponent Slots**: Slots where subcomponents can be attached
- **Interfaces**: APIs implemented by the element

The registration information is used by:
- **Factory**: To create component instances
- **Validation**: To check parameter and port names
- **Documentation**: To generate component documentation
- **Tools**: For discovery of available components

The Factory uses ELI to:
1. Discover available libraries and components
2. Validate component configurations
3. Create component instances
4. Check interface compatibility

Sources: [src/sst/core/factory.h:45-167](), [src/sst/core/factory.cc:198-556]()

## Standard Interfaces

SST Core provides several standard interfaces that components can implement or use to interact with the simulation system and other components.

```mermaid
classDiagram
    class Module {
        <<Interface>>
    }
    
    class BaseComponent {
        +registerClock()
        +registerStatistic()
        +configureLink()
    }
    
    class Link {
        +send()
        +recv()
        +setFunctor()
    }
    
    class Clock {
        +registerHandler()
        +unregisterHandler()
    }
    
    class TimeConverter {
        +getFactor()
        +convertFromCoreTime()
        +convertToCoreTime()
    }
    
    class OneShot {
        +registerHandler()
    }
    
    class Event {
        <<Interface>>
        +serialize_order()
    }
    
    class StatisticBase {
        +enable()
        +disable()
        +getStatName()
    }
    
    class Output {
        +fatal()
        +verbose()
        +debug()
    }
    
    Module <|-- BaseComponent
    BaseComponent --> Link : uses
    BaseComponent --> Clock : uses
    BaseComponent --> OneShot : uses
    BaseComponent --> StatisticBase : uses
    BaseComponent --> Output : uses
    Link ..> Event : sends/receives
    Clock --> TimeConverter : uses
    OneShot --> TimeConverter : uses
```

Key interfaces include:

1. **Module Interface**:
   - Base for all loadable elements
   - Provides common functionality
   - Used for generic element handling

2. **Link Interface**:
   - Connects components together
   - Passes Events between components
   - Supports latency and bandwidth modeling
   - Can use handler functors for event processing

3. **Clock Interface**:
   - Registers clock handlers for periodic functions
   - Manages simulation timing
   - Supports different clock domains
   - Calls handlers at specified frequencies

4. **Statistics Interface**:
   - Collects numerical data from components
   - Supports different statistic types (counters, histograms, etc.)
   - Provides data processing and output options
   - Can be enabled/disabled dynamically

5. **Parameter Interface**:
   - Retrieves configuration values
   - Handles type conversion
   - Supports default values
   - Validates parameter names

6. **Event Interface**:
   - Base for all events passed between components
   - Supports serialization for parallel simulation
   - Can carry payload data
   - Used to model communication and synchronization

7. **Output Interface**:
   - Provides structured message output
   - Supports different verbosity levels
   - Controls debug and error messaging
   - Formats output consistently

8. **Time Management**:
   - TimeConverter for converting between time units
   - UnitAlgebra for manipulating time values
   - SimTime_t for representing simulation time
   - Cycle_t for representing clock cycles

These interfaces provide a standardized way for components to interact with the simulation system and each other, promoting modularity and reusability.

Sources: [src/sst/core/component.h:29-85](), [src/sst/core/subcomponent.h:28-86](), [src/sst/core/params.h:56-175](), [src/sst/core/factory.h:95-227]()

## Python Integration

SST Core provides Python integration for model definition and configuration. This allows users to create simulations using Python's powerful language features while leveraging SST's simulation capabilities.

```mermaid
flowchart TD
    subgraph "Python Script"
        PythonModel["Python Script\n.py file"]
        ImportSST["import sst"]
        CreateComponents["Create Components\nsst.Component()"]
        ConnectLinks["Connect Links\ncomp.addLink()"]
        SetParams["Set Parameters\ncomp.addParam()"]
    end
    
    subgraph "SST Core"
        PythonModule["SSTElementPythonModule"]
        ConfigGraph["ConfigGraph"]
        Factory["Factory"]
        SimulationEngine["Simulation Engine"]
    end
    
    PythonModel --> ImportSST
    ImportSST --> CreateComponents
    CreateComponents --> ConnectLinks
    CreateComponents --> SetParams
    
    PythonModule <--> ImportSST
    CreateComponents --> ConfigGraph
    ConnectLinks --> ConfigGraph
    SetParams --> ConfigGraph
    
    ConfigGraph --> Factory
    Factory --> SimulationEngine
```

Key aspects of the Python integration include:

1. **Python API**:
   - Import SST module (`import sst`)
   - Create components (`sst.Component()`)
   - Connect components (`comp.addLink()`)
   - Set parameters (`comp.addParam()`)
   - Configure statistics (`comp.enableStatistics()`)

2. **Python Module System**:
   - Each element library can provide Python modules
   - Modules expose component creation functions
   - Component configuration and customization
   - Support for complex model generation

3. **Model Generation**:
   - Full programming language capabilities (loops, conditionals, functions)
   - Dynamic model creation based on parameters
   - Support for model reuse and composition
   - Integration with other Python libraries for configuration

4. **Parameter Handling**:
   - Native Python data types converted to SST parameters
   - Lists, dictionaries, and sets supported
   - Complex parameter structures (nested collections)
   - Type conversion handled automatically

Example Python model:

```python
import sst

# Create components
comp1 = sst.Component("component1", "library.ComponentType")
comp2 = sst.Component("component2", "library.ComponentType")

# Set parameters
comp1.addParam("param1", 100)
comp1.addParam("param2", "string value")
comp1.addParam("array_param", [1, 2, 3, 4])

# Connect components
link = sst.Link("link1")
link.connect((comp1, "port1", "1ns"), (comp2, "port2", "1ns"))

# Enable statistics
comp1.enableStatistics(["stat1", "stat2"], {"rate": "10ns"})
```

The Python integration process:
1. SST runs the Python script
2. The script creates a ConfigGraph through the SST Python API
3. SST Core converts the ConfigGraph to simulation components
4. The simulation runs

Sources: [src/sst/core/factory.cc:530-554](), [tests/test_ParamComponent.py:1-109]()

## JSON Model Support

SST Core supports JSON as an alternative format for defining simulation models. This provides a structured, human-readable format that can be generated by tools or created manually.

```mermaid
flowchart TD
    subgraph "JSON Model"
        JSONFile["JSON File\n.json"]
        Components["Components Section"]
        Links["Links Section"]
        Params["Params Section"]
        SharedParams["Shared Params Section"]
        Statistics["Statistics Section"]
    end
    
    subgraph "SST Core"
        JSONModel["SSTJSONModelDefinition"]
        ConfigGraph["ConfigGraph"]
        Factory["Factory"]
        SimulationEngine["Simulation Engine"]
    end
    
    JSONFile --> JSONModel
    Components --> JSONModel
    Links --> JSONModel
    Params --> JSONModel
    SharedParams --> JSONModel
    Statistics --> JSONModel
    
    JSONModel --> ConfigGraph
    ConfigGraph --> Factory
    Factory --> SimulationEngine
```

The JSON model format includes several key sections:

1. **Components**: Defines simulation components
   - Type, name, and parameters
   - SubComponents and their configuration
   - Statistics configuration
   - Partition information for parallel simulation

2. **Links**: Defines connections between components
   - Connected components and ports
   - Latency settings
   - Special properties (no_cut for parallel simulation)

3. **Shared Parameters**: Defines parameter sets shared by multiple components
   - Named parameter collections
   - Reusable configuration

4. **Statistics**: Configures statistics collection
   - Output formats and settings
   - Collection frequencies
   - Statistic groups

5. **Program Options**: Simulation configuration settings
   - Timing information
   - Debug settings
   - Output preferences

Example JSON model structure:

```json
{
  "components": [
    {
      "name": "component1",
      "type": "library.ComponentType",
      "params": {
        "param1": "value1",
        "param2": 123
      },
      "statistics": [
        {
          "name": "stat1",
          "params": { "rate": "10ns" }
        }
      ],
      "subcomponents": [
        {
          "slot_name": "slot1",
          "slot_number": 0,
          "type": "library.SubComponentType",
          "params": { "subparam1": "value" }
        }
      ]
    }
  ],
  "links": [
    {
      "name": "link1",
      "left": {
        "component": "component1",
        "port": "port1",
        "latency": "1ns"
      },
      "right": {
        "component": "component2",
        "port": "port2",
        "latency": "1ns"
      }
    }
  ],
  "shared_params": {
    "common_set": {
      "param1": "shared_value",
      "param2": 456
    }
  }
}
```

The `SSTJSONModelDefinition` class parses JSON models and converts them to a ConfigGraph that the simulation can use. It supports:

- Component and subcomponent creation
- Link configuration
- Parameter handling
- Statistics setup
- Model validation

The JSON model support allows:
- Tool-generated simulation configurations
- Human-readable model representations
- Serialization of simulation models
- Interchange with other systems

Sources: [src/sst/core/model/json/jsonmodel.h:14-81](), [src/sst/core/model/json/jsonmodel.cc:15-657](), [src/sst/core/cfgoutput/jsonConfigOutput.h:14-35](), [src/sst/core/cfgoutput/jsonConfigOutput.cc:15-305]()

---


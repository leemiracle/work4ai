<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 13 Python Bindings · fetched 2026-11-22 -->

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/bindings/callbacks_list.py](src/mmwave/bindings/callbacks_list.py)
- [src/mmwave/bindings/modulegen__gcc_ILP32.py](src/mmwave/bindings/modulegen__gcc_ILP32.py)
- [src/mmwave/bindings/modulegen__gcc_LP64.py](src/mmwave/bindings/modulegen__gcc_LP64.py)

</details>



This document describes the Python bindings for the ns3-mmwave module, which allow simulation scripts to be written in Python instead of C++. These bindings provide Python access to the classes, functions, and other elements of the mmwave module through a Python API that closely mirrors the native C++ API.

## Purpose and Architecture

The Python bindings serve several key purposes:

1. **Ease of Use**: Python's simpler syntax and dynamic nature make it easier to create and modify simulation scripts quickly.
2. **Rapid Prototyping**: Python allows for faster iteration cycles during the prototyping phase.
3. **Integration**: Enables the use of Python libraries (e.g., NumPy, Matplotlib) for processing and visualizing simulation results.
4. **Learning Curve**: Lowers the barrier to entry for users less familiar with C++.

The mmwave module's Python bindings are automatically generated using a tool called PyBindGen. This tool creates wrapper code that bridges between the C++ implementation and Python.

```mermaid
graph TD
    subgraph "Python Binding Architecture"
        PY["Python Script"]
        BIND["Python Bindings"]
        CPP["C++ Implementation"]
        
        PY --> |"Calls"| BIND
        BIND --> |"Wraps"| CPP
        CPP --> |"Returns Data"| BIND
        BIND --> |"Returns Python Objects"| PY
    end
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:1-20]()

## Binding Generation Process

The bindings are generated using a specific process that transforms C++ declarations into Python-compatible wrappers. The key components in this process are:

```mermaid
flowchart TB
    subgraph "Binding Generation Process"
        SCAN["Scan Module Headers"]
        MODULE["Create Module Structure"]
        REGISTER["Register Types"]
        CALLBACKS["Register Callbacks"]
        GENERATE["Generate Binding Code"]
        
        SCAN --> MODULE
        MODULE --> REGISTER
        REGISTER --> CALLBACKS
        CALLBACKS --> GENERATE
    end
```

The key files involved in this process:

1. **modulegen files**: Define the module structure and register types ([src/mmwave/bindings/modulegen__gcc_LP64.py]() and [src/mmwave/bindings/modulegen__gcc_ILP32.py]())
2. **callbacks_list.py**: Contains the callbacks definitions that will be exposed to Python ([src/mmwave/bindings/callbacks_list.py]())

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:1-50](), [src/mmwave/bindings/callbacks_list.py:1-10]()

## Module Structure

The Python bindings create a module called `ns.mmwave` that contains all the wrapped classes and functions. This module exists within the broader ns-3 Python ecosystem.

```mermaid
graph TD
    subgraph "NS-3 Python Module Hierarchy"
        NS3["ns3"]
        CORE["ns.core"]
        NETWORK["ns.network"]
        LTE["ns.lte"]
        MMWAVE["ns.mmwave"]
        
        NS3 --> CORE
        NS3 --> NETWORK
        NS3 --> LTE
        NS3 --> MMWAVE
    end
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:15-20]()

## Key Classes and Types

The mmwave Python bindings expose a wide variety of classes and types. The diagram below shows the most important classes and their relationships:

```mermaid
classDiagram
    class MmWaveHelper {
        Configure()
        CreateChannelModel()
        Install()
    }
    
    class MmWaveEnbNetDevice {
        GetPhy()
        GetMac()
        GetRrc()
    }
    
    class MmWaveUeNetDevice {
        GetPhy()
        GetMac()
        GetRrc()
    }
    
    class McUeNetDevice {
        GetMmWaveRrc()
        GetLteRrc()
    }
    
    class MmWavePhyMacCommon {
        GetNumRb()
        GetNumRefScPerSymbol()
    }
    
    class MmWaveSpectrumPhy {
        CreateChannelModel()
    }
    
    class ThreeGppChannelModel {
        SetAttribute()
        GetChannelParams()
    }
    
    MmWaveHelper --> MmWaveEnbNetDevice: creates
    MmWaveHelper --> MmWaveUeNetDevice: creates
    MmWaveHelper --> McUeNetDevice: creates
    MmWaveHelper --> ThreeGppChannelModel: configures
    MmWaveEnbNetDevice --> MmWaveSpectrumPhy: contains
    MmWaveUeNetDevice --> MmWaveSpectrumPhy: contains
    MmWaveSpectrumPhy --> ThreeGppChannelModel: uses
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:132-145]()

## Type Conversion

The Python bindings include type conversion mechanisms that allow Python types to be converted to C++ types and vice versa. The table below shows some of the key type conversions:

| Python Type | C++ Type |
|-------------|----------|
| int | uint16_t, uint32_t, etc. |
| float | double, long double |
| str | std::string |
| list | std::vector, std::list |
| dict | std::map |
| tuple | custom structs |
| None | nullptr |
| bool | bool |

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:49-52](), [src/mmwave/bindings/modulegen__gcc_LP64.py:344-346]()

## Callback Handling

Callbacks are an important part of ns-3, allowing for event-driven programming. In the Python bindings, callbacks are represented as Python callables (functions or methods) that can be passed to C++ code.

```mermaid
sequenceDiagram
    participant PyScript as "Python Script"
    participant Bindings as "Python Bindings"
    participant C++ as "C++ Implementation"
    
    PyScript->>Bindings: Register callback function
    Bindings->>C++: Create C++ callback
    C++-->>Bindings: Store callback
    
    Note over C++: Event occurs
    
    C++->>Bindings: Invoke callback
    Bindings->>PyScript: Call Python function
    PyScript-->>Bindings: Return result
    Bindings-->>C++: Convert and return result
```

The `callbacks_list.py` file defines all the callback signatures that are available in the Python bindings:

Sources: [src/mmwave/bindings/callbacks_list.py:1-57]()

## Using the Python Bindings

To use the mmwave Python bindings, you need to:

1. Build ns-3 with Python bindings enabled
2. Import the required modules in your Python script
3. Create and configure your simulation using the Python API

Here's the basic structure of a Python script using the mmwave module:

```python
# Import ns-3 modules
import ns.core
import ns.network
import ns.mobility
import ns.internet
import ns.mmwave
import ns.lte

# Create simulation helpers
mmwave_helper = ns.mmwave.MmWaveHelper()
epc_helper = ns.mmwave.MmWavePointToPointEpcHelper()
mmwave_helper.SetEpcHelper(epc_helper)

# Configure the mmwave module
mmwave_helper.SetSchedulerType("ns3::MmWaveFlexTtiMacScheduler")
mmwave_helper.SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel")

# Create nodes
ue_nodes = ns.network.NodeContainer()
enb_nodes = ns.network.NodeContainer()
ue_nodes.Create(1)
enb_nodes.Create(1)

# Install mmwave devices
mmwave_helper.InstallEnbDevice(enb_nodes)
mmwave_helper.InstallUeDevice(ue_nodes)

# Run the simulation
ns.core.Simulator.Stop(ns.core.Seconds(1.0))
ns.core.Simulator.Run()
ns.core.Simulator.Destroy()
```

## Example Use Cases

The Python bindings are particularly useful for:

1. **Parameter sweeps**: Quickly testing different parameter combinations
2. **Complex scenarios**: Building sophisticated simulation scenarios with fewer lines of code
3. **Data analysis**: Processing and visualizing simulation results using Python's data science libraries
4. **Integration with other tools**: Connecting ns-3 simulations with other Python-based systems

## Available Python Bindings

The mmwave module includes Python bindings for many key components:

1. **Helper classes**: MmWaveHelper, MmWavePointToPointEpcHelper
2. **Physical layer**: MmWaveSpectrumPhy, MmWaveEnbPhy, MmWaveUePhy
3. **MAC layer**: MmWaveEnbMac, MmWaveUeMac
4. **Scheduling**: MmWaveFlexTtiMacScheduler and its variants
5. **Propagation models**: ThreeGppChannelModel, BuildingsObstaclePropagationLossModel
6. **Device models**: MmWaveEnbNetDevice, MmWaveUeNetDevice, McUeNetDevice
7. **Beamforming**: MmWaveBeamformingModel and derived classes

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:132-145]()

## Error Handling

The Python bindings include error handling to manage exceptions that might occur in the C++ code:

```mermaid
flowchart LR
    subgraph "Error Handling"
        PY["Python Code"]
        WRAPPER["Binding Wrapper"]
        CPP["C++ Function"]
        HANDLER["Error Handler"]
        
        PY --> WRAPPER
        WRAPPER --> CPP
        CPP -- "Exception" --> HANDLER
        HANDLER -- "Python Warning" --> PY
    end
```

This is implemented through an `ErrorHandler` class that converts C++ exceptions to Python warnings.

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:4-11](), [src/mmwave/bindings/modulegen__gcc_ILP32.py:4-11]()

## Limitations

While the Python bindings provide access to most of the mmwave module's functionality, there are some limitations to be aware of:

1. **Performance**: Python simulations may run slower than equivalent C++ simulations
2. **Memory usage**: The Python interpreter and bindings introduce additional memory overhead
3. **API coverage**: Not all C++ functions and classes may have Python equivalents
4. **Debug information**: Stack traces may be less informative due to crossing the language boundary

## Conclusion

The Python bindings for the ns3-mmwave module provide a powerful and flexible way to create and run mmWave network simulations using Python. They combine the comprehensive simulation capabilities of ns-3 with the ease of use and rich ecosystem of Python, making them an excellent choice for research, development, and educational purposes.
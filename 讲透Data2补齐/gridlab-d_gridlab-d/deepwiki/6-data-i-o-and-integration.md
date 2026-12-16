<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 6 Data I/O and Integration · fetched 2026-11-22 -->

# Data I/O and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/License.rtf](Resources/License.rtf)
- [Resources/Welcome.rtf](Resources/Welcome.rtf)
- [connection/helics_msg.cpp](connection/helics_msg.cpp)
- [connection/helics_msg.h](connection/helics_msg.h)
- [m4/ax_lib_hdf5.m4](m4/ax_lib_hdf5.m4)
- [m4/ax_lib_superlu.m4](m4/ax_lib_superlu.m4)
- [m4/ax_lib_xerces.m4](m4/ax_lib_xerces.m4)
- [reliability/external_events_handler.h](reliability/external_events_handler.h)
- [tape/Makefile.mk](tape/Makefile.mk)
- [tape/autotest/test_metrics_collector.glm](tape/autotest/test_metrics_collector.glm)
- [tape/histogram.cpp](tape/histogram.cpp)
- [tape/histogram.h](tape/histogram.h)
- [tape/metrics_collector.cpp](tape/metrics_collector.cpp)
- [tape/metrics_collector.h](tape/metrics_collector.h)
- [tape/metrics_collector_writer.cpp](tape/metrics_collector_writer.cpp)
- [tape/metrics_collector_writer.h](tape/metrics_collector_writer.h)
- [tape/multi_recorder.h](tape/multi_recorder.h)
- [tape/tape.h](tape/tape.h)
- [tape_file/tape_file.cpp](tape_file/tape_file.cpp)
- [tape_file/tape_file.h](tape_file/tape_file.h)
- [tape_plot/tape_plot.cpp](tape_plot/tape_plot.cpp)
- [utilities/cleanwc](utilities/cleanwc)

</details>



This page documents the data input/output and integration capabilities of GridLAB-D, focusing on how the system reads data from external sources, writes simulation results to various formats, and integrates with other simulation tools. These capabilities are essential for importing real-world data, exporting simulation results for analysis, and participating in co-simulation with other tools.

For information about the core simulation engine, see [Power Flow Module](#2). For information about specific domain modules, see [Residential Module](#3), [Generators Module](#4), and [Market Module](#5).

## Overview of Data I/O Architecture

GridLAB-D provides several mechanisms for data input and output, organized into a modular architecture that allows for different file formats and integration methods.

```mermaid
flowchart TD
    subgraph "GridLAB-D Core"
        CORE["Core Simulation Engine"]
    end
    
    subgraph "Tape Module"
        PLAYER["Player"]
        RECORDER["Recorder"]
        MULTI["Multi-Recorder"]
        COLLECTOR["Collector"]
        METRICS["Metrics Collector"]
        HISTOGRAM["Histogram"]
    end
    
    subgraph "Connection Module"
        HELICS["HELICS Interface"]
        FNCS["FNCS Interface"]
    end
    
    subgraph "External Data Sources/Sinks"
        FILES["Files (CSV, JSON, etc.)"]
        DATABASES["Databases (MySQL, etc.)"]
        COSIM["Co-Simulation Tools"]
    end
    
    CORE <--> PLAYER
    CORE <--> RECORDER
    CORE <--> MULTI
    CORE <--> COLLECTOR
    CORE <--> METRICS
    CORE <--> HISTOGRAM
    
    CORE <--> HELICS
    CORE <--> FNCS
    
    PLAYER <--> FILES
    RECORDER <--> FILES
    MULTI <--> FILES
    COLLECTOR <--> FILES
    METRICS <--> FILES
    HISTOGRAM <--> FILES
    
    RECORDER <--> DATABASES
    COLLECTOR <--> DATABASES
    
    HELICS <--> COSIM
    FNCS <--> COSIM
```

Sources: [tape/tape.h:1-71](), [connection/helics_msg.h:1-238]()

## Tape Module Components

The Tape module provides the primary mechanisms for reading input data and recording output data in GridLAB-D. It includes several key components:

### Player

The Player object reads time-series data from files and applies the values to specified properties of objects in the simulation. This allows for importing real-world data such as load profiles, weather data, or price signals.

### Recorder

The Recorder object captures the values of specified properties at each timestep and writes them to output files. This is useful for tracking the behavior of individual objects over time.

### Multi-Recorder

The Multi-Recorder extends the Recorder functionality to record multiple properties from multiple objects in a single output file, making it easier to analyze related data.

### Collector

The Collector aggregates data from multiple objects and records summary statistics, useful for analyzing system-wide behavior.

### Metrics Collector

The Metrics Collector specializes in gathering performance metrics from various GridLAB-D objects, particularly useful for analyzing power system performance indicators.

### Histogram

The Histogram object collects statistical distributions of property values, useful for analyzing the frequency distribution of values over time.

Sources: [tape/tape.h:15-41](), [tape/histogram.h:1-76](), [tape/metrics_collector.h:1-321](), [tape/metrics_collector_writer.h:1-465](), [tape/multi_recorder.h:1-15]()

## Data Formats and Storage

GridLAB-D supports multiple data formats for both input and output:

```mermaid
flowchart TD
    subgraph "Data Formats"
        CSV["CSV (Comma-Separated Values)"]
        JSON["JSON (JavaScript Object Notation)"]
        HDF5["HDF5 (Hierarchical Data Format)"]
        CUSTOM["Custom Formats"]
    end
    
    subgraph "Storage Mechanisms"
        FILES["File System"]
        MEMORY["In-Memory"]
        MYSQL["MySQL Database"]
        ODBC["ODBC Connections"]
    end
    
    subgraph "Tape Objects"
        PLAYER["Player"]
        RECORDER["Recorder"]
        MULTI["Multi-Recorder"]
        COLLECTOR["Collector"]
        METRICS["Metrics Collector"]
        HISTOGRAM["Histogram"]
    end
    
    PLAYER --> CSV
    PLAYER --> CUSTOM
    
    RECORDER --> CSV
    RECORDER --> JSON
    RECORDER --> HDF5
    
    MULTI --> CSV
    MULTI --> JSON
    
    COLLECTOR --> CSV
    COLLECTOR --> JSON
    
    METRICS --> JSON
    METRICS --> HDF5
    
    CSV --> FILES
    JSON --> FILES
    HDF5 --> FILES
    CUSTOM --> FILES
    
    CSV --> MEMORY
    JSON --> MEMORY
    
    JSON --> MYSQL
    CSV --> MYSQL
    
    CSV --> ODBC
```

Sources: [tape/metrics_collector_writer.cpp:1-384](), [tape_file/tape_file.cpp:1-323](), [tape_plot/tape_plot.cpp:1-339]()

### CSV Format

CSV (Comma-Separated Values) is the most basic and widely used format in GridLAB-D. It's supported by all tape objects and is ideal for simple time-series data.

Example CSV output from a Recorder:
```
# file...... output.csv
# date...... Mon Jan 10 12:00:00 2022
# user...... jsmith
# host...... server1
# target.... house 1234
# trigger... (none)
# interval.. 3600
# limit..... 8760
# timestamp,air_temperature
2022-01-01 00:00:00,68.5
2022-01-01 01:00:00,68.2
2022-01-01 02:00:00,67.9
...
```

### JSON Format

JSON (JavaScript Object Notation) is supported for more complex data structures, particularly by the Metrics Collector. It allows for hierarchical organization of data and is more suitable for complex object relationships.

### HDF5 Format

HDF5 (Hierarchical Data Format) is supported by the Metrics Collector for storing large datasets efficiently. It provides better performance for large simulations and supports complex data structures.

Sources: [tape/metrics_collector_writer.cpp:201-236](), [tape/metrics_collector_writer.h:151-313]()

## Integration with External Tools

GridLAB-D provides mechanisms for integrating with other simulation tools through co-simulation interfaces:

### HELICS Integration

The Hierarchical Engine for Large-scale Infrastructure Co-Simulation (HELICS) interface allows GridLAB-D to participate in co-simulation with other tools. This is implemented through the `helics_msg` class in the connection module.

Key features of HELICS integration:

1. **Value Publications**: GridLAB-D can publish property values to other simulators
2. **Value Subscriptions**: GridLAB-D can subscribe to values from other simulators
3. **Endpoints**: For message-based communication between simulators
4. **Time Synchronization**: Ensures all simulators advance time consistently

```mermaid
flowchart TD
    subgraph "GridLAB-D"
        GLD["GridLAB-D Core"]
        HELICS_MSG["helics_msg Object"]
    end
    
    subgraph "HELICS Federation"
        BROKER["HELICS Broker"]
        SIM1["Other Simulator 1"]
        SIM2["Other Simulator 2"]
    end
    
    GLD <--> HELICS_MSG
    HELICS_MSG <--> BROKER
    BROKER <--> SIM1
    BROKER <--> SIM2
    
    subgraph "Communication Types"
        PUB["Value Publications"]
        SUB["Value Subscriptions"]
        EP["Message Endpoints"]
    end
    
    HELICS_MSG --> PUB
    HELICS_MSG --> SUB
    HELICS_MSG --> EP
```

Sources: [connection/helics_msg.h:1-238](), [connection/helics_msg.cpp:1-100]()

### FNCS Integration

The Framework for Network Co-Simulation (FNCS) provides another co-simulation interface, similar to HELICS but with a different API.

## Metrics Collection System

The Metrics Collection system is a specialized subsystem for gathering, processing, and storing performance metrics from various GridLAB-D objects. It consists of two main components:

1. **Metrics Collector**: Attached to individual objects to collect metrics
2. **Metrics Collector Writer**: Aggregates data from multiple collectors and writes to output files

```mermaid
flowchart TD
    subgraph "GridLAB-D Objects"
        METER["Meter/Triplex_Meter"]
        HOUSE["House"]
        WH["Water Heater"]
        INV["Inverter"]
        CAP["Capacitor"]
        REG["Regulator"]
        TRANS["Transformer"]
        LINE["Line"]
        SWING["Swing Bus"]
    end
    
    subgraph "Metrics Collection"
        MC_METER["Metrics Collector\n(for Meter)"]
        MC_HOUSE["Metrics Collector\n(for House)"]
        MC_WH["Metrics Collector\n(for Water Heater)"]
        MC_INV["Metrics Collector\n(for Inverter)"]
        MC_CAP["Metrics Collector\n(for Capacitor)"]
        MC_REG["Metrics Collector\n(for Regulator)"]
        MC_TRANS["Metrics Collector\n(for Transformer)"]
        MC_LINE["Metrics Collector\n(for Line)"]
        MC_SWING["Metrics Collector\n(for Swing Bus)"]
        
        MCW["Metrics Collector Writer"]
    end
    
    subgraph "Output Files"
        JSON_METER["billing_meter.json"]
        JSON_HOUSE["house.json"]
        JSON_INV["inverter.json"]
        JSON_CAP["capacitor.json"]
        JSON_REG["regulator.json"]
        JSON_TRANS["transformer.json"]
        JSON_LINE["line.json"]
        JSON_FEEDER["feeder.json"]
        
        HDF5["*.h5 (HDF5 files)"]
    end
    
    METER --> MC_METER
    HOUSE --> MC_HOUSE
    WH --> MC_WH
    INV --> MC_INV
    CAP --> MC_CAP
    REG --> MC_REG
    TRANS --> MC_TRANS
    LINE --> MC_LINE
    SWING --> MC_SWING
    
    MC_METER --> MCW
    MC_HOUSE --> MCW
    MC_WH --> MCW
    MC_INV --> MCW
    MC_CAP --> MCW
    MC_REG --> MCW
    MC_TRANS --> MCW
    MC_LINE --> MCW
    MC_SWING --> MCW
    
    MCW --> JSON_METER
    MCW --> JSON_HOUSE
    MCW --> JSON_INV
    MCW --> JSON_CAP
    MCW --> JSON_REG
    MCW --> JSON_TRANS
    MCW --> JSON_LINE
    MCW --> JSON_FEEDER
    
    MCW --> HDF5
```

The Metrics Collector system is designed to collect a wide range of metrics from different object types:

| Object Type | Metrics Collected |
|-------------|-------------------|
| Meter/Triplex Meter | Real/reactive power, energy, voltage, bill amount, voltage violations |
| House | Total load, HVAC load, air temperature, setpoints, system mode |
| Water Heater | Load, setpoint, demand, temperature |
| Inverter | Real/reactive power |
| Capacitor | Operation count |
| Regulator | Operation count |
| Transformer | Overload percentage |
| Line | Overload percentage |
| Swing Bus | Feeder-level metrics: power, energy, losses |

Sources: [tape/metrics_collector.h:16-139](), [tape/metrics_collector_writer.h:56-149](), [tape/metrics_collector.cpp:1-200](), [tape/metrics_collector_writer.cpp:177-381]()

## Usage Examples

### Basic Data Recording

To record the voltage of a meter over time:

```
object recorder {
    parent my_meter;
    property voltage_A;
    interval 300;
    file "voltage_data.csv";
}
```

### Metrics Collection

To collect metrics from multiple objects and write to JSON files:

```
object metrics_collector_writer {
    interval 3600;
    filename "simulation_metrics";
    extension "json";
}

object metrics_collector {
    parent my_meter;
    interval 3600;
}

object metrics_collector {
    parent my_house;
    interval 3600;
}
```

### HELICS Co-Simulation

To set up a HELICS co-simulation:

```
object helics_msg {
    configure "helics_config.json";
    message_type GENERAL;
}
```

## Implementation Details

### Tape Module Structure

The Tape module is implemented as a set of C++ classes that inherit from a common base class. The module uses a plugin architecture to support different file formats and storage mechanisms.

```mermaid
classDiagram
    class TAPEOPS {
        +open()
        +read()
        +write()
        +rewind()
        +close()
        +flush()
    }
    
    class TAPEFUNCS {
        +mode
        +player
        +shaper
        +recorder
        +collector
        +histogram
    }
    
    class player {
        +open()
        +read()
        +rewind()
        +close()
    }
    
    class recorder {
        +open()
        +write()
        +close()
        +flush()
    }
    
    class collector {
        +open()
        +write()
        +close()
        +flush()
    }
    
    class histogram {
        +open()
        +write()
        +close()
    }
    
    class metrics_collector {
        +create()
        +init()
        +postsync()
        +commit()
    }
    
    class metrics_collector_writer {
        +create()
        +init()
        +postsync()
        +commit()
        +write_line()
    }
    
    TAPEOPS <|-- player
    TAPEOPS <|-- recorder
    TAPEOPS <|-- collector
    TAPEOPS <|-- histogram
    
    TAPEFUNCS --> TAPEOPS
    
    metrics_collector --> metrics_collector_writer
```

Sources: [tape/tape.h:22-41](), [tape/metrics_collector.h:152-314](), [tape/metrics_collector_writer.h:319-458]()

### HELICS Integration Implementation

The HELICS integration is implemented through the `helics_msg` class, which manages the communication between GridLAB-D and other simulators through the HELICS interface.

```mermaid
classDiagram
    class helics_msg {
        +create()
        +init()
        +precommit()
        +presync()
        +sync()
        +postsync()
        +commit()
        +publishVariables()
        +subscribeVariables()
        +publishJsonVariables()
        +subscribeJsonVariables()
    }
    
    class helics_value_publication {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +helicscpp::Publication HelicsPublication
    }
    
    class helics_value_subscription {
        +string objectName
        +string propertyName
        +string target
        +gld_property* pObjectProperty
        +helicscpp::Input HelicsSubscription
    }
    
    class helics_endpoint_publication {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +string destination
        +helicscpp::Endpoint HelicsPublicationEndpoint
    }
    
    class helics_endpoint_subscription {
        +string objectName
        +string propertyName
        +string name
        +gld_property* pObjectProperty
        +helicscpp::Endpoint HelicsSubscriptionEndpoint
    }
    
    helics_msg --> helics_value_publication
    helics_msg --> helics_value_subscription
    helics_msg --> helics_endpoint_publication
    helics_msg --> helics_endpoint_subscription
```

Sources: [connection/helics_msg.h:84-169](), [connection/helics_msg.cpp:48-169]()

## Best Practices

1. **Choose the Right Tool**: Use Player for input data, Recorder for simple output, Multi-Recorder for related outputs, and Metrics Collector for performance analysis.

2. **File Format Selection**: 
   - CSV for simple time-series data and compatibility with other tools
   - JSON for complex data structures
   - HDF5 for large datasets and high-performance requirements

3. **Sampling Intervals**: Choose appropriate sampling intervals to balance data resolution and file size.

4. **Co-Simulation Configuration**: When using HELICS or FNCS, carefully configure the time synchronization to ensure consistent results.

5. **Performance Considerations**: For large simulations, consider using HDF5 format and appropriate sampling intervals to manage file size and I/O performance.

## Conclusion

GridLAB-D provides a comprehensive set of tools for data input/output and integration with other simulation tools. The Tape module offers flexible mechanisms for reading and writing data in various formats, while the Connection module enables co-simulation with other tools through standardized interfaces like HELICS and FNCS. The Metrics Collection system provides specialized capabilities for gathering and analyzing performance metrics from different types of GridLAB-D objects.

These capabilities make GridLAB-D a powerful platform for power system simulation that can easily integrate with real-world data and other simulation tools.

---


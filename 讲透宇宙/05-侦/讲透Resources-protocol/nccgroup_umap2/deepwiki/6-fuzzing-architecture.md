<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 6 Fuzzing Architecture · fetched 2026-11-16 -->

# Fuzzing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/emulate.py](umap2/apps/emulate.py)
- [umap2/apps/makestages.py](umap2/apps/makestages.py)
- [umap2/fuzz/fuzz_engine.py](umap2/fuzz/fuzz_engine.py)

</details>



## Purpose and Scope

This document describes the fuzzing architecture used in Umap2, a USB host security assessment tool. This architecture enables systematic testing of USB host implementations for potential vulnerabilities through controlled input generation and manipulation. For information about running fuzzing tests, see [Running Fuzzing Tests](#6.3).

## Fuzzing Architecture Overview

The Umap2 fuzzing architecture combines USB device emulation with the Kitty fuzzing framework to create an effective USB host fuzzing system. The architecture follows a two-phase approach:

1. **Stage Generation**: Recording USB communication sequences during device emulation
2. **Fuzzing Execution**: Using the recorded stages to guide the fuzzing process

```mermaid
graph TD
    subgraph "Phase 1: Stage Generation"
        StageGen["umap2stages"]
        StageFile["Stage File"]
        StageLogger["StageLogger"]
    end
    
    subgraph "Phase 2: Fuzzing Execution"
        KittyFuzz["umap2kitty"]
        ClientFuzzer["ClientFuzzer"]
        Model["GraphModel"]
        Templates["Fuzzing Templates"]
        Controller["UmapController"]
        Target["ClientTarget"]
    end
    
    StageGen --> StageLogger
    StageLogger --> StageFile
    StageFile --> KittyFuzz
    KittyFuzz --> ClientFuzzer
    ClientFuzzer --> Model
    ClientFuzzer --> Target
    Templates --> Model
    Target --> Controller
    Controller --> USBHost["USB Host"]
```

Sources: [umap2/apps/makestages.py:1-51](), [umap2/fuzz/fuzz_engine.py:1-186]()

## Stage Generation

Stage generation is the process of recording valid USB communication sequences during device emulation. This creates a "roadmap" for the fuzzer to follow, ensuring that the fuzzing process focuses on meaningful interactions.

### Umap2Stages Tool

The `umap2stages` tool (implemented as `Umap2MakeStagesApp`) extends the standard device emulation functionality to record stages. It uses a `StageLogger` to capture the sequence of USB operations.

```mermaid
sequenceDiagram
    participant User as "User"
    participant StagesApp as "Umap2MakeStagesApp"
    participant StageLogger as "StageLogger"
    participant Device as "USB Device"
    participant Host as "USB Host"
    
    User->>StagesApp: "Run umap2stages"
    StagesApp->>StageLogger: "Create and start"
    StagesApp->>Device: "Load device"
    Device->>Host: "Connect to host"
    Host->>Device: "USB requests"
    Device->>StageLogger: "Log stages"
    Note over Device,StageLogger: Each USB interaction is logged as a stage
    StagesApp->>Device: "Disconnect after timeout"
    StageLogger->>File: "Write stages to file"
```

The stage generation process:

1. Runs a real USB device emulation
2. Logs each USB interaction (setup, enumeration, class-specific operations)
3. Disconnects after a timeout (default 5 seconds)
4. Outputs the stages to a file

Sources: [umap2/apps/makestages.py:25-42]()

## Fuzzing Engine

The fuzzing engine, implemented as `umap2kitty`, takes the stage file and uses it to guide the fuzzing process. It integrates the Kitty fuzzing framework to generate malformed USB messages.

### Architecture Components

```mermaid
classDiagram
    class ClientFuzzer {
        +model: GraphModel
        +target: ClientTarget
        +interface: WebInterface
        +set_model()
        +set_target()
        +set_interface()
    }
    
    class GraphModel {
        +stages: List~Template~
        +connect()
    }
    
    class Template {
        +name: String
        +fields: List~Field~
        +fuzzable: Boolean
    }
    
    class UmapController {
        +pre_disconnect_delay: Float
        +post_disconnect_delay: Float
        +transmit()
        +teardown()
    }
    
    class ClientTarget {
        +controller: UmapController
        +set_controller()
    }
    
    ClientFuzzer --> GraphModel
    ClientFuzzer --> ClientTarget
    GraphModel --> Template
    ClientTarget --> UmapController
```

Sources: [umap2/fuzz/fuzz_engine.py:149-174]()

### Model Generation

The fuzzing model is created from:

1. The stage file, which defines the sequence of operations
2. Templates for different USB message types

The model generation process:

1. Parse the stage file to get a dictionary of stages and their occurrence counts
2. For each stage, find the corresponding template
3. Add the template to the graph model with appropriate connections
4. For stages that appear multiple times, create "pseudo-templates" to represent repeated stages

Sources: [umap2/fuzz/fuzz_engine.py:50-131]()

## Fuzzing Templates

Templates define the structure of USB messages that can be fuzzed. Umap2 includes templates for various USB device classes:

| Template Module | Description |
|-----------------|-------------|
| audio           | USB Audio device messages |
| cdc             | Communication Device Class messages |
| enum            | USB enumeration messages |
| generic         | Generic USB messages |
| hid             | Human Interface Device messages |
| hub             | USB Hub messages |
| mass_storage    | Mass Storage device messages |
| smart_card      | Smart Card device messages |

Each template defines a specific message type with fields that can be mutated during fuzzing.

```mermaid
graph TD
    subgraph "Template Collection"
        Audio["Audio Templates"]
        CDC["CDC Templates"]
        Enum["Enumeration Templates"]
        Generic["Generic Templates"]
        HID["HID Templates"]
        Hub["Hub Templates"]
        MassStorage["Mass Storage Templates"]
        SmartCard["Smart Card Templates"]
    end
    
    subgraph "Template Structure"
        Template["Template"]
        Meta["Meta"]
        Field1["Field 1"]
        Field2["Field 2"]
        FieldN["Field N"]
    end
    
    Audio --> Template
    CDC --> Template
    Enum --> Template
    Generic --> Template
    HID --> Template
    Hub --> Template
    MassStorage --> Template
    SmartCard --> Template
    
    Template --> Meta
    Template --> Field1
    Template --> Field2
    Template --> FieldN
```

The templates are collected and used to build the fuzzing model, associating each stage name with its corresponding template.

Sources: [umap2/fuzz/fuzz_engine.py:29-47](), [umap2/fuzz/fuzz_engine.py:107-125]()

## Fuzzing Controller

The `UmapController` manages the communication between the fuzzer and the USB device being emulated. It handles:

1. Sending fuzzed USB messages to the host
2. Managing the connection and disconnection of the USB device
3. Controlling timing between tests to ensure accurate correlation between tests and failures

The controller implementation includes configurable delays before and after device disconnection. These delays help ensure that any crashes or failures in the USB host can be accurately attributed to specific test cases.

Sources: [umap2/fuzz/fuzz_engine.py:134-147]()

## Fuzzing Execution Flow

The complete fuzzing execution flow is as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Kitty as "umap2kitty"
    participant Fuzzer as "ClientFuzzer"
    participant Model as "GraphModel"
    participant Target as "ClientTarget"
    participant Controller as "UmapController"
    participant Host as "USB Host"
    
    User->>Kitty: "Run with stage file"
    Kitty->>Fuzzer: "Initialize"
    Kitty->>Model: "Create from stages"
    Kitty->>Target: "Create and configure"
    Target->>Controller: "Set controller"
    Fuzzer->>Model: "Set model"
    Fuzzer->>Target: "Set target"
    Fuzzer->>Fuzzer: "Start fuzzing"
    
    loop For each test case
        Fuzzer->>Model: "Get next message"
        Model->>Fuzzer: "Return fuzzed message"
        Fuzzer->>Target: "Transmit message"
        Target->>Controller: "Send to device"
        Controller->>Host: "Send USB message"
        Host->>Controller: "Respond"
        Controller->>Target: "Return response"
        Target->>Fuzzer: "Report result"
        
        alt If test completed
            Controller->>Host: "Disconnect device"
            Controller->>Controller: "Wait post_disconnect_delay"
            Controller->>Host: "Reconnect device"
        end
    end
```

Sources: [umap2/fuzz/fuzz_engine.py:149-186](), [umap2/apps/emulate.py:31-48]()

## Integration with Kitty Fuzzing Framework

Umap2's fuzzing architecture is built on top of the Kitty fuzzing framework. The integration provides:

1. A web interface for monitoring the fuzzing process
2. Detailed reporting of fuzzing results
3. Sophisticated mutation strategies for generating test cases
4. A client-server architecture that separates the fuzzing logic from the device emulation

The ClientFuzzer from Kitty is used as the main fuzzing engine, with custom extensions for USB-specific functionality.

Sources: [umap2/fuzz/fuzz_engine.py:16-20](), [umap2/fuzz/fuzz_engine.py:149-174]()

## Summary

The Umap2 fuzzing architecture provides a comprehensive framework for testing USB host implementations. By combining realistic device emulation with systematic fuzzing, it enables the discovery of potential vulnerabilities in USB hosts. The two-phase approach of stage generation followed by fuzzing execution ensures that the fuzzing process explores meaningful USB communication patterns while generating malformed inputs that could trigger implementation flaws.

---


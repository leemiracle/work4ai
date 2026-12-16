<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 4 Hardware Integration · fetched 2026-11-19 -->

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/cirq_aqt/__init__.py](cirq-aqt/cirq_aqt/__init__.py)
- [cirq-core/cirq/contrib/graph_device/graph_device.py](cirq-core/cirq/contrib/graph_device/graph_device.py)
- [cirq-core/cirq/contrib/graph_device/graph_device_test.py](cirq-core/cirq/contrib/graph_device/graph_device_test.py)
- [cirq-core/cirq/devices/device.py](cirq-core/cirq/devices/device.py)
- [cirq-core/cirq/devices/device_test.py](cirq-core/cirq/devices/device_test.py)
- [cirq-core/cirq/devices/named_topologies.py](cirq-core/cirq/devices/named_topologies.py)
- [cirq-core/cirq/devices/named_topologies_test.py](cirq-core/cirq/devices/named_topologies_test.py)
- [cirq-google/cirq_google/__init__.py](cirq-google/cirq_google/__init__.py)
- [cirq-google/cirq_google/devices/__init__.py](cirq-google/cirq_google/devices/__init__.py)
- [cirq-google/cirq_google/json_resolver_cache.py](cirq-google/cirq_google/json_resolver_cache.py)
- [cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.json](cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.json)
- [cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.repr](cirq-google/cirq_google/json_test_data/cirq.google.HardcodedQubitPlacer.repr)
- [cirq-google/cirq_google/json_test_data/spec.py](cirq-google/cirq_google/json_test_data/spec.py)
- [cirq-google/cirq_google/ops/__init__.py](cirq-google/cirq_google/ops/__init__.py)
- [cirq-google/cirq_google/workflow/__init__.py](cirq-google/cirq_google/workflow/__init__.py)
- [cirq-google/cirq_google/workflow/quantum_executable.py](cirq-google/cirq_google/workflow/quantum_executable.py)
- [cirq-google/cirq_google/workflow/quantum_executable_test.py](cirq-google/cirq_google/workflow/quantum_executable_test.py)
- [cirq-pasqal/cirq_pasqal/__init__.py](cirq-pasqal/cirq_pasqal/__init__.py)
- [cirq-pasqal/cirq_pasqal/json_resolver_cache.py](cirq-pasqal/cirq_pasqal/json_resolver_cache.py)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.json)
- [cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr](cirq-pasqal/cirq_pasqal/json_test_data/PasqalGateset.repr)
- [cirq-pasqal/cirq_pasqal/json_test_data/spec.py](cirq-pasqal/cirq_pasqal/json_test_data/spec.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device.py](cirq-pasqal/cirq_pasqal/pasqal_device.py)
- [cirq-pasqal/cirq_pasqal/pasqal_device_test.py](cirq-pasqal/cirq_pasqal/pasqal_device_test.py)
- [cirq-web/cirq_web/__init__.py](cirq-web/cirq_web/__init__.py)
- [docs/named_topologies.ipynb](docs/named_topologies.ipynb)

</details>



This document explains how Cirq connects to quantum computing hardware through its hardware integration modules, focusing on the Engine interface for Google's Quantum Computing Service and support for other hardware providers. It covers how to submit circuits to quantum processors, monitor job execution, retrieve results, and work with processor-specific data like calibrations.

For quantum circuit representations, see [Core Circuit Representation](#2). For simulation capabilities without real hardware, see [Simulation Framework](#3).

## System Overview

Cirq-Google's hardware integration system provides the infrastructure needed to run quantum circuits on Google's quantum processors. The system consists of several key components:

```mermaid
graph TD
    subgraph "User Code Space"
        Circuit["cirq.Circuit"]
        QE["QuantumExecutable"]
    end
    
    subgraph "Engine API Space (cirq_google.engine)"
        Engine["Engine\n(Main interface)"]
        EngineProcessor["EngineProcessor\n(Processor-specific interface)"]
        EngineProgram["EngineProgram\n(Program container)"]
        EngineJob["EngineJob\n(Execution instance)"]
        Sampler["ProcessorSampler\n(cirq.Sampler implementation)"]
    end
    
    subgraph "Communication Layer"
        EngineClient["EngineClient\n(gRPC communication)"]
        Serializer["CircuitSerializer\n(Protobuf serialization)"]
    end
    
    subgraph "Hardware Execution"
        Processor["Quantum Processor\n(e.g., Sycamore)"]
        Results["Execution Results"]
    end
    
    Circuit -- "Wrapped in" --> QE
    QE -- "Submitted via" --> Engine
    Engine -- "Creates" --> EngineProgram
    Engine -- "Accesses" --> EngineProcessor
    EngineProcessor -- "Creates" --> Sampler
    EngineProgram -- "Creates" --> EngineJob
    
    EngineJob -- "Uses" --> EngineClient
    Sampler -- "Uses" --> EngineClient
    EngineClient -- "Serializes via" --> Serializer
    EngineClient -- "Communicates with" --> Processor
    Processor -- "Returns" --> Results
    Results -- "Returned to" --> EngineJob
```

Sources:
- [cirq-google/cirq_google/engine/engine.py:147-693]()
- [cirq-google/cirq_google/engine/engine_processor.py:44-440]()
- [cirq-google/cirq_google/engine/engine_program.py:31-443]()
- [cirq-google/cirq_google/engine/engine_job.py:43-596]()
- [cirq-google/cirq_google/engine/processor_sampler.py:25-134]()
- [cirq-google/cirq_google/serialization/circuit_serializer.py:38-65]()

## Google Quantum Computing Service

The `cirq_google` module provides the primary interface for Google's hardware. The `Engine` class manages the lifecycle of quantum programs, from creation to execution on specific processors like `Sycamore`.

For details, see [Google Quantum Computing Service](#4.1).

### Engine and Processors
The `Engine` class [cirq-google/cirq_google/engine/engine.py:147-177]() serves as the central hub. It allows users to:
- Retrieve an `EngineProcessor` [cirq-google/cirq_google/engine/engine_processor.py:44-88]() representing a specific hardware device.
- Obtain a `ProcessorSampler` [cirq-google/cirq_google/engine/processor_sampler.py:25-86]() which implements the standard `cirq.Sampler` interface for hardware execution.

### Workflow and Executables
For complex experiments, Cirq uses a workflow API centered around `QuantumExecutable` [cirq-google/cirq_google/workflow/quantum_executable.py:126-153](). This object bundles a `cirq.Circuit` with its measurement requirements, parameter resolvers, and metadata.

Sources:
- [cirq-google/cirq_google/__init__.py:29-47]()
- [cirq-google/cirq_google/workflow/quantum_executable.py:126-153]()

## Circuit Serialization

Before a circuit can be sent to Google's hardware, it must be serialized into a format the service understands, typically Google's internal protocol buffer (protobuf) format.

For details, see [Circuit Serialization](#4.2).

### Serializers and Deserializers
- **Protobuf Serialization**: The `CircuitSerializer` [cirq-google/cirq_google/serialization/circuit_serializer.py:38-65]() handles the conversion of Cirq circuits to the hardware-compatible protobuf format.
- **JSON Serialization**: Cirq also maintains a JSON registry for all `cirq_google` objects in `json_resolver_cache.py` [cirq-google/cirq_google/json_resolver_cache.py:32-96]() to ensure experimental setups can be persisted and shared.

Sources:
- [cirq-google/cirq_google/serialization/__init__.py:85-92]()
- [cirq-google/cirq_google/json_resolver_cache.py:32-96]()

## Google Device and Noise Models

Cirq represents physical hardware constraints using the `Device` class. For Google hardware, this is specialized into `GridDevice`.

For details, see [Google Device and Noise Models](#4.3).

### Device Representation
- **GridDevice**: Represents processors like `Sycamore` [cirq-google/cirq_google/devices/__init__.py:21-27]() where qubits are arranged in a 2D grid.
- **DeviceMetadata**: Contains information about qubit connectivity and supported gate sets [cirq-core/cirq/devices/device.py:107-139]().
- **Noise Models**: Calibration data retrieved from the `Engine` can be converted into `GoogleNoiseProperties` [cirq-google/cirq_google/devices/__init__.py:21-27]() to provide realistic simulations of the hardware's behavior.

Sources:
- [cirq-core/cirq/devices/device.py:29-60]()
- [cirq-google/cirq_google/devices/__init__.py:21-27]()

## Other Hardware Providers

Cirq is designed to be provider-agnostic, supporting several other quantum hardware vendors through dedicated modules.

For details, see [Other Hardware Providers](#4.4).

### Supported Providers
| Provider | Qubit Type | Integration Point |
| :--- | :--- | :--- |
| **Pasqal** | `ThreeDQubit`, `TwoDQubit` | `PasqalDevice` [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]() |
| **AQT** | Ion-based | `cirq_aqt` module [cirq-aqt/cirq_aqt/__init__.py:1-20]() |
| **IonQ** | Trapped Ion | `cirq_ionq` module |

### Pasqal Integration Example
Pasqal hardware uses neutral atoms in optical tweezers. The `PasqalDevice` [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]() enforces constraints such as the `control_radius` for multi-qubit gates in 3D space.

```mermaid
graph LR
    subgraph "Pasqal Space (cirq_pasqal)"
        PD["PasqalDevice"]
        PVD["PasqalVirtualDevice"]
        PGS["PasqalGateset"]
    end
    
    subgraph "Core Interface"
        CD["cirq.Device"]
    end
    
    PD -- "Inherits" --> CD
    PVD -- "Inherits" --> PD
    PD -- "Uses" --> PGS
```

Sources:
- [cirq-pasqal/cirq_pasqal/pasqal_device.py:30-40]()
- [cirq-pasqal/cirq_pasqal/pasqal_device.py:164-171]()
- [cirq-aqt/cirq_aqt/__init__.py:1-20]()

---


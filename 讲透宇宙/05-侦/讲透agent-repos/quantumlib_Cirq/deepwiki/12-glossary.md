<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-aqt/setup.py](cirq-aqt/setup.py)
- [cirq-core/cirq/__init__.py](cirq-core/cirq/__init__.py)
- [cirq-core/cirq/circuits/circuit.py](cirq-core/cirq/circuits/circuit.py)
- [cirq-core/cirq/circuits/circuit_operation.py](cirq-core/cirq/circuits/circuit_operation.py)
- [cirq-core/cirq/circuits/circuit_operation_test.py](cirq-core/cirq/circuits/circuit_operation_test.py)
- [cirq-core/cirq/circuits/circuit_test.py](cirq-core/cirq/circuits/circuit_test.py)
- [cirq-core/cirq/circuits/frozen_circuit.py](cirq-core/cirq/circuits/frozen_circuit.py)
- [cirq-core/cirq/circuits/frozen_circuit_test.py](cirq-core/cirq/circuits/frozen_circuit_test.py)
- [cirq-core/cirq/circuits/moment.py](cirq-core/cirq/circuits/moment.py)
- [cirq-core/cirq/circuits/moment_test.py](cirq-core/cirq/circuits/moment_test.py)
- [cirq-core/cirq/contrib/acquaintance/bipartite_test.py](cirq-core/cirq/contrib/acquaintance/bipartite_test.py)
- [cirq-core/cirq/contrib/acquaintance/permutation_test.py](cirq-core/cirq/contrib/acquaintance/permutation_test.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator.py](cirq-core/cirq/contrib/quimb/mps_simulator.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator_test.py](cirq-core/cirq/contrib/quimb/mps_simulator_test.py)
- [cirq-core/cirq/json_resolver_cache.py](cirq-core/cirq/json_resolver_cache.py)
- [cirq-core/cirq/ops/__init__.py](cirq-core/cirq/ops/__init__.py)
- [cirq-core/cirq/ops/clifford_gate.py](cirq-core/cirq/ops/clifford_gate.py)
- [cirq-core/cirq/ops/clifford_gate_test.py](cirq-core/cirq/ops/clifford_gate_test.py)
- [cirq-core/cirq/ops/dense_pauli_string.py](cirq-core/cirq/ops/dense_pauli_string.py)
- [cirq-core/cirq/ops/dense_pauli_string_test.py](cirq-core/cirq/ops/dense_pauli_string_test.py)
- [cirq-core/cirq/ops/gate_operation.py](cirq-core/cirq/ops/gate_operation.py)
- [cirq-core/cirq/ops/linear_combinations.py](cirq-core/cirq/ops/linear_combinations.py)
- [cirq-core/cirq/ops/linear_combinations_test.py](cirq-core/cirq/ops/linear_combinations_test.py)
- [cirq-core/cirq/ops/pauli_interaction_gate_test.py](cirq-core/cirq/ops/pauli_interaction_gate_test.py)
- [cirq-core/cirq/ops/pauli_string.py](cirq-core/cirq/ops/pauli_string.py)
- [cirq-core/cirq/ops/pauli_string_phasor.py](cirq-core/cirq/ops/pauli_string_phasor.py)
- [cirq-core/cirq/ops/pauli_string_phasor_test.py](cirq-core/cirq/ops/pauli_string_phasor_test.py)
- [cirq-core/cirq/ops/pauli_string_test.py](cirq-core/cirq/ops/pauli_string_test.py)
- [cirq-core/cirq/ops/raw_types.py](cirq-core/cirq/ops/raw_types.py)
- [cirq-core/cirq/ops/raw_types_test.py](cirq-core/cirq/ops/raw_types_test.py)
- [cirq-core/cirq/protocols/__init__.py](cirq-core/cirq/protocols/__init__.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol.py)
- [cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py](cirq-core/cirq/protocols/circuit_diagram_info_protocol_test.py)
- [cirq-core/cirq/protocols/commutes_protocol.py](cirq-core/cirq/protocols/commutes_protocol.py)
- [cirq-core/cirq/protocols/json_test_data/Moment.json](cirq-core/cirq/protocols/json_test_data/Moment.json)
- [cirq-core/cirq/protocols/json_test_data/Moment.repr](cirq-core/cirq/protocols/json_test_data/Moment.repr)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.json)
- [cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr](cirq-core/cirq/protocols/json_test_data/PauliStringPhasor.repr)
- [cirq-core/cirq/protocols/json_test_data/spec.py](cirq-core/cirq/protocols/json_test_data/spec.py)
- [cirq-core/cirq/protocols/measurement_key_protocol.py](cirq-core/cirq/protocols/measurement_key_protocol.py)
- [cirq-core/cirq/protocols/measurement_key_protocol_test.py](cirq-core/cirq/protocols/measurement_key_protocol_test.py)
- [cirq-core/cirq/qis/clifford_tableau.py](cirq-core/cirq/qis/clifford_tableau.py)
- [cirq-core/cirq/qis/clifford_tableau_test.py](cirq-core/cirq/qis/clifford_tableau_test.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator.py](cirq-core/cirq/sim/clifford/clifford_simulator.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator_test.py](cirq-core/cirq/sim/clifford/clifford_simulator_test.py)
- [cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py](cirq-core/cirq/sim/clifford/clifford_tableau_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_ch_form_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py](cirq-core/cirq/sim/clifford/stabilizer_simulation_state.py)
- [cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py](cirq-core/cirq/sim/clifford/stabilizer_state_ch_form.py)
- [cirq-core/cirq/sim/density_matrix_simulator.py](cirq-core/cirq/sim/density_matrix_simulator.py)
- [cirq-core/cirq/sim/density_matrix_simulator_test.py](cirq-core/cirq/sim/density_matrix_simulator_test.py)
- [cirq-core/cirq/sim/simulator.py](cirq-core/cirq/sim/simulator.py)
- [cirq-core/cirq/sim/simulator_base.py](cirq-core/cirq/sim/simulator_base.py)
- [cirq-core/cirq/sim/simulator_base_test.py](cirq-core/cirq/sim/simulator_base_test.py)
- [cirq-core/cirq/sim/simulator_test.py](cirq-core/cirq/sim/simulator_test.py)
- [cirq-core/cirq/sim/sparse_simulator.py](cirq-core/cirq/sim/sparse_simulator.py)
- [cirq-core/cirq/sim/sparse_simulator_test.py](cirq-core/cirq/sim/sparse_simulator_test.py)
- [cirq-core/cirq/sim/state_vector_simulator.py](cirq-core/cirq/sim/state_vector_simulator.py)
- [cirq-core/cirq/sim/state_vector_simulator_test.py](cirq-core/cirq/sim/state_vector_simulator_test.py)
- [cirq-core/cirq/transformers/__init__.py](cirq-core/cirq/transformers/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/__init__.py](cirq-core/cirq/transformers/analytical_decompositions/__init__.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition.py)
- [cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py](cirq-core/cirq/transformers/analytical_decompositions/pauli_string_decomposition_test.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation.py)
- [cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py](cirq-core/cirq/transformers/analytical_decompositions/two_qubit_state_preparation_test.py)
- [cirq-core/setup.py](cirq-core/setup.py)
- [cirq-google/cirq_google/api/v2/program.proto](cirq-google/cirq_google/api/v2/program.proto)
- [cirq-google/cirq_google/api/v2/program_pb2.py](cirq-google/cirq_google/api/v2/program_pb2.py)
- [cirq-google/cirq_google/api/v2/program_pb2.pyi](cirq-google/cirq_google/api/v2/program_pb2.pyi)
- [cirq-google/cirq_google/engine/abstract_processor.py](cirq-google/cirq_google/engine/abstract_processor.py)
- [cirq-google/cirq_google/engine/engine.py](cirq-google/cirq_google/engine/engine.py)
- [cirq-google/cirq_google/engine/engine_client.py](cirq-google/cirq_google/engine/engine_client.py)
- [cirq-google/cirq_google/engine/engine_client_test.py](cirq-google/cirq_google/engine/engine_client_test.py)
- [cirq-google/cirq_google/engine/engine_processor.py](cirq-google/cirq_google/engine/engine_processor.py)
- [cirq-google/cirq_google/engine/engine_processor_test.py](cirq-google/cirq_google/engine/engine_processor_test.py)
- [cirq-google/cirq_google/engine/engine_test.py](cirq-google/cirq_google/engine/engine_test.py)
- [cirq-google/cirq_google/engine/processor_config.py](cirq-google/cirq_google/engine/processor_config.py)
- [cirq-google/cirq_google/engine/processor_config_test.py](cirq-google/cirq_google/engine/processor_config_test.py)
- [cirq-google/cirq_google/engine/processor_sampler.py](cirq-google/cirq_google/engine/processor_sampler.py)
- [cirq-google/cirq_google/engine/processor_sampler_test.py](cirq-google/cirq_google/engine/processor_sampler_test.py)
- [cirq-google/cirq_google/engine/simulated_local_job.py](cirq-google/cirq_google/engine/simulated_local_job.py)
- [cirq-google/cirq_google/engine/simulated_local_job_test.py](cirq-google/cirq_google/engine/simulated_local_job_test.py)
- [cirq-google/cirq_google/engine/simulated_local_processor.py](cirq-google/cirq_google/engine/simulated_local_processor.py)
- [cirq-google/cirq_google/engine/simulated_local_processor_test.py](cirq-google/cirq_google/engine/simulated_local_processor_test.py)
- [cirq-google/cirq_google/serialization/arg_func_langs.py](cirq-google/cirq_google/serialization/arg_func_langs.py)
- [cirq-google/cirq_google/serialization/arg_func_langs_test.py](cirq-google/cirq_google/serialization/arg_func_langs_test.py)
- [cirq-google/cirq_google/serialization/circuit_serializer.py](cirq-google/cirq_google/serialization/circuit_serializer.py)
- [cirq-google/cirq_google/serialization/circuit_serializer_test.py](cirq-google/cirq_google/serialization/circuit_serializer_test.py)
- [cirq-google/cirq_google/serialization/op_deserializer.py](cirq-google/cirq_google/serialization/op_deserializer.py)
- [cirq-google/cirq_google/serialization/op_deserializer_test.py](cirq-google/cirq_google/serialization/op_deserializer_test.py)
- [cirq-google/cirq_google/serialization/op_serializer.py](cirq-google/cirq_google/serialization/op_serializer.py)
- [cirq-google/cirq_google/serialization/op_serializer_test.py](cirq-google/cirq_google/serialization/op_serializer_test.py)
- [cirq-google/setup.py](cirq-google/setup.py)
- [cirq-ionq/setup.py](cirq-ionq/setup.py)
- [cirq-pasqal/setup.py](cirq-pasqal/setup.py)
- [cirq-web/setup.py](cirq-web/setup.py)
- [dev_tools/modules_test_data/mod1/setup.py](dev_tools/modules_test_data/mod1/setup.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout Cirq. It provides a mapping between quantum computing theory and the specific implementation details found in the `cirq-core` and `cirq-google` modules.

## Core Domain Concepts

### Qid (Quantum Identifier)
The fundamental unit of quantum identification. While "qubit" is the most common, Cirq uses `Qid` as a base class to support qudits (quantum digits with dimension $d > 2$).
*   **Implementation**: `Qid` defines comparability via `_comparison_key`, which determines the canonical ordering of qubits in circuits and simulators [cirq-core/cirq/ops/raw_types.py:43-58]().
*   **Key Subclasses**:
    *   `GridQubit`: Qubits identified by $(row, col)$ coordinates on a 2D lattice, primarily used for Google hardware [cirq-core/cirq/devices/grid_qubit.py:1-20]().
    *   `LineQubit`: Qubits identified by a single integer index on a 1D line [cirq-core/cirq/devices/line_qubit.py:1-20]().
    *   `NamedQubit`: Qubits identified by a string name [cirq-core/cirq/ops/named_qubit.py:1-20]().

### Gate
A logical quantum operation that can be applied to a specific number of qubits/qids. It does not contain information about *which* qubits it acts upon until it is bound to them to create an `Operation`.
*   **Implementation**: `Gate` is an abstract base class that uses the `ABCMetaImplementAnyOneOf` metaclass [cirq-core/cirq/ops/raw_types.py:181-197]().
*   **Protocols**: Gates typically implement `_unitary_`, `_decompose_`, or `_circuit_diagram_info_` [cirq-core/cirq/ops/raw_types.py:192-197]().

### Operation
The binding of a `Gate` to a specific set of `Qid` objects.
*   **Implementation**: Defined in `Operation` [cirq-core/cirq/ops/raw_types.py:435-450]().
*   **Data Flow**: `Gate.on(*qubits)` produces an `Operation` [cirq-core/cirq/ops/raw_types.py:184-187]().

### Moment
A horizontal slice of a `Circuit`. All `Operation` objects within a `Moment` must act on disjoint sets of qubits, representing operations that can (theoretically) be executed in parallel.
*   **Implementation**: `Moment` [cirq-core/cirq/circuits/moment.py:1-30]().
*   **Validation**: The `Circuit` class ensures that moments maintain the disjoint qubit constraint during insertion [cirq-core/cirq/circuits/circuit.py:17-20]().

### Circuit
The primary data structure in Cirq, representing a collection of `Moment` objects.
*   **Implementation**: `Circuit` [cirq-core/cirq/circuits/circuit.py:104-136]().
*   **FrozenCircuit**: An immutable version of a circuit that is hashable and can be used as a gate inside another circuit via `CircuitOperation` [cirq-core/cirq/circuits/frozen_circuit.py:1-30]().

## System Entity Mapping

The following diagram maps high-level quantum concepts to their specific class implementations and file locations within the Cirq codebase.

### Natural Language to Code Entity Space: Circuit Structures
```mermaid
graph TD
    subgraph "Quantum Logic"
        A["Logical Gate (e.g. H, X)"]
        B["Applied Action"]
        C["Parallel Step"]
        D["Program"]
    end

    subgraph "Cirq Code Entities"
        A1["cirq.Gate"]
        B1["cirq.Operation"]
        C1["cirq.Moment"]
        D1["cirq.Circuit"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -- "gate.on(q1)" --> B1
    B1 -- "added to" --> C1
    C1 -- "list of" --> D1

    style A1 fill:none,stroke-width:2px
    style B1 fill:none,stroke-width:2px
    style C1 fill:none,stroke-width:2px
    style D1 fill:none,stroke-width:2px
```
**Sources**: [cirq-core/cirq/circuits/circuit.py:15-20](), [cirq-core/cirq/ops/raw_types.py:181-197]().

## Google Hardware Specifics

### Engine
The client-side interface for interacting with Google's Quantum Computing Service.
*   **Implementation**: `cirq_google.Engine` [cirq-google/cirq_google/engine/engine.py:175-185]().
*   **EngineClient**: The low-level gRPC wrapper that handles raw protocol buffer communication with the `QuantumEngineService` [cirq-google/cirq_google/engine/engine_client.py:65-72]().

### Serialization (v2)
The process of converting Cirq objects into Google-specific Protocol Buffer messages for hardware execution.
*   **CircuitSerializer**: Converts `cirq.Circuit` to `v2.program_pb2.Program` [cirq-google/cirq_google/serialization/circuit_serializer.py:65-80]().
*   **Constants Table**: An optimization in the v2 format where repeated objects (like Qubits or large Gate definitions) are stored once in a table and referenced by index in the operation list [cirq-google/cirq_google/serialization/circuit_serializer.py:114-122]().

### Natural Language to Code Entity Space: Google Cloud Execution
```mermaid
graph LR
    subgraph "Hardware Interface"
        API["Quantum Engine API"]
        PB["Proto Messages"]
    end

    subgraph "Cirq Google Classes"
        E["Engine"]
        EC["EngineClient"]
        CS["CircuitSerializer"]
        V2["v2.program_pb2"]
    end

    E --> EC
    EC -- "gRPC" --> API
    E --> CS
    CS -- "generates" --> V2
    V2 --- PB

    style E fill:none,stroke-width:2px
    style EC fill:none,stroke-width:2px
    style CS fill:none,stroke-width:2px
```
**Sources**: [cirq-google/cirq_google/engine/engine.py:81-100](), [cirq-google/cirq_google/serialization/circuit_serializer.py:65-74](), [cirq-google/cirq_google/engine/engine_client.py:107-116]().

## Simulation Terms

### Clifford Tableau
A representation of a stabilizer state or Clifford operation using $2n \times 2n$ matrices of bits, enabling efficient simulation of Clifford circuits.
*   **Implementation**: `CliffordTableau` [cirq-core/cirq/qis/clifford_tableau.py:1-30]().
*   **Usage**: Used by the stabilizer simulator and for Clifford gate analysis [cirq-core/cirq/ops/clifford_gate.py:54-80]().

### Pauli String
A tensor product of Pauli operators ($I, X, Y, Z$) acting on specific qubits, often with a scalar coefficient.
*   **Implementation**: `PauliString` [cirq-core/cirq/ops/pauli_string.py:1-40]().
*   **DensePauliString**: A memory-efficient representation for cases where most qubits in a register are involved [cirq-core/cirq/ops/pauli_string.py:1-40]().

## Infrastructure and Tooling

### JSON Resolver
A registry that maps string identifiers in JSON files to Python classes/factories, allowing for cross-version serialization compatibility.
*   **Implementation**: `_class_resolver_dictionary` in `json_resolver_cache.py` [cirq-core/cirq/json_resolver_cache.py:43-104]().

### Metapackage
The `cirq` package itself is a "metapackage" that does not contain much code but instead installs sub-packages like `cirq-core`, `cirq-google`, and `cirq-ionq`.
*   **Implementation**: Managed via `setup.py` using `dev_tools.modules.list_modules()` [setup.py:31-42]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **InsertStrategy** | `cirq.circuits.InsertStrategy` | Defines how operations are placed into moments when appending to a circuit. |
| **Sweep** | `cirq.study.Sweep` | A collection of parameter assignments for running a circuit multiple times with different values. |
| **Result** | `cirq.study.Result` | The data returned from a simulator or hardware run, containing measurement outcomes. |
| **Transformer** | `cirq.transformers` | A function or class that modifies a circuit (e.g., optimization, decomposition). |

**Sources**: [cirq-core/cirq/circuits/circuit.py:51-54](), [cirq-core/cirq/__init__.py:67-118](), [cirq-core/cirq/json_resolver_cache.py:104-170]().
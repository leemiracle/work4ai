<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 3 Simulation Framework · fetched 2026-11-19 -->

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/noise_models/noise_models.py](cirq-core/cirq/contrib/noise_models/noise_models.py)
- [cirq-core/cirq/contrib/noise_models/noise_models_test.py](cirq-core/cirq/contrib/noise_models/noise_models_test.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator.py](cirq-core/cirq/contrib/quimb/mps_simulator.py)
- [cirq-core/cirq/contrib/quimb/mps_simulator_test.py](cirq-core/cirq/contrib/quimb/mps_simulator_test.py)
- [cirq-core/cirq/devices/insertion_noise_model.py](cirq-core/cirq/devices/insertion_noise_model.py)
- [cirq-core/cirq/devices/insertion_noise_model_test.py](cirq-core/cirq/devices/insertion_noise_model_test.py)
- [cirq-core/cirq/devices/noise_model.py](cirq-core/cirq/devices/noise_model.py)
- [cirq-core/cirq/devices/noise_model_test.py](cirq-core/cirq/devices/noise_model_test.py)
- [cirq-core/cirq/devices/thermal_noise_model.py](cirq-core/cirq/devices/thermal_noise_model.py)
- [cirq-core/cirq/devices/thermal_noise_model_test.py](cirq-core/cirq/devices/thermal_noise_model_test.py)
- [cirq-core/cirq/protocols/approximate_equality_protocol.py](cirq-core/cirq/protocols/approximate_equality_protocol.py)
- [cirq-core/cirq/protocols/approximate_equality_protocol_test.py](cirq-core/cirq/protocols/approximate_equality_protocol_test.py)
- [cirq-core/cirq/protocols/equal_up_to_global_phase_protocol.py](cirq-core/cirq/protocols/equal_up_to_global_phase_protocol.py)
- [cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.json](cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.json)
- [cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.repr](cirq-core/cirq/protocols/json_test_data/InsertionNoiseModel.repr)
- [cirq-core/cirq/protocols/pow_protocol.py](cirq-core/cirq/protocols/pow_protocol.py)
- [cirq-core/cirq/protocols/resolve_parameters.py](cirq-core/cirq/protocols/resolve_parameters.py)
- [cirq-core/cirq/protocols/resolve_parameters_test.py](cirq-core/cirq/protocols/resolve_parameters_test.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator.py](cirq-core/cirq/sim/clifford/clifford_simulator.py)
- [cirq-core/cirq/sim/clifford/clifford_simulator_test.py](cirq-core/cirq/sim/clifford/clifford_simulator_test.py)
- [cirq-core/cirq/sim/clifford/stabilizer_sampler.py](cirq-core/cirq/sim/clifford/stabilizer_sampler.py)
- [cirq-core/cirq/sim/density_matrix_simulation_state.py](cirq-core/cirq/sim/density_matrix_simulation_state.py)
- [cirq-core/cirq/sim/density_matrix_simulation_state_test.py](cirq-core/cirq/sim/density_matrix_simulation_state_test.py)
- [cirq-core/cirq/sim/density_matrix_simulator.py](cirq-core/cirq/sim/density_matrix_simulator.py)
- [cirq-core/cirq/sim/density_matrix_simulator_test.py](cirq-core/cirq/sim/density_matrix_simulator_test.py)
- [cirq-core/cirq/sim/mux.py](cirq-core/cirq/sim/mux.py)
- [cirq-core/cirq/sim/simulation_state.py](cirq-core/cirq/sim/simulation_state.py)
- [cirq-core/cirq/sim/simulation_state_test.py](cirq-core/cirq/sim/simulation_state_test.py)
- [cirq-core/cirq/sim/simulator.py](cirq-core/cirq/sim/simulator.py)
- [cirq-core/cirq/sim/simulator_base.py](cirq-core/cirq/sim/simulator_base.py)
- [cirq-core/cirq/sim/simulator_base_test.py](cirq-core/cirq/sim/simulator_base_test.py)
- [cirq-core/cirq/sim/simulator_test.py](cirq-core/cirq/sim/simulator_test.py)
- [cirq-core/cirq/sim/sparse_simulator.py](cirq-core/cirq/sim/sparse_simulator.py)
- [cirq-core/cirq/sim/sparse_simulator_test.py](cirq-core/cirq/sim/sparse_simulator_test.py)
- [cirq-core/cirq/sim/state_vector_simulation_state.py](cirq-core/cirq/sim/state_vector_simulation_state.py)
- [cirq-core/cirq/sim/state_vector_simulation_state_test.py](cirq-core/cirq/sim/state_vector_simulation_state_test.py)
- [cirq-core/cirq/sim/state_vector_simulator.py](cirq-core/cirq/sim/state_vector_simulator.py)
- [cirq-core/cirq/sim/state_vector_simulator_test.py](cirq-core/cirq/sim/state_vector_simulator_test.py)
- [cirq-core/cirq/testing/consistent_act_on.py](cirq-core/cirq/testing/consistent_act_on.py)
- [cirq-core/cirq/work/observable_grouping.py](cirq-core/cirq/work/observable_grouping.py)
- [cirq-core/cirq/work/observable_measurement.py](cirq-core/cirq/work/observable_measurement.py)
- [cirq-core/cirq/work/observable_measurement_data.py](cirq-core/cirq/work/observable_measurement_data.py)
- [cirq-core/cirq/work/observable_measurement_data_test.py](cirq-core/cirq/work/observable_measurement_data_test.py)
- [cirq-core/cirq/work/observable_measurement_test.py](cirq-core/cirq/work/observable_measurement_test.py)
- [cirq-core/cirq/work/observable_settings.py](cirq-core/cirq/work/observable_settings.py)
- [cirq-core/cirq/work/observable_settings_test.py](cirq-core/cirq/work/observable_settings_test.py)
- [cirq-core/cirq/work/sampler.py](cirq-core/cirq/work/sampler.py)
- [cirq-core/cirq/work/sampler_test.py](cirq-core/cirq/work/sampler_test.py)
- [cirq-google/cirq_google/api/v1/programs.py](cirq-google/cirq_google/api/v1/programs.py)
- [cirq-google/cirq_google/engine/validating_sampler.py](cirq-google/cirq_google/engine/validating_sampler.py)
- [cirq-google/cirq_google/engine/validating_sampler_test.py](cirq-google/cirq_google/engine/validating_sampler_test.py)

</details>



The Cirq Simulation Framework provides the infrastructure to simulate quantum circuits using different simulation techniques. It enables users to run quantum programs without physical quantum hardware, observe quantum state evolution, and obtain measurement results. This framework is central to Cirq's capabilities for testing and developing quantum algorithms.

## Overview of the Simulation Architecture

The simulation framework in Cirq is built around a set of key abstractions that enable different simulation strategies while maintaining a consistent interface.

```mermaid
classDiagram
    class "SimulatesSamples" {
        <<interface>>
        +run(program, param_resolver, repetitions)
        +run_sweep(program, params, repetitions)
        +_run()* 
    }
    
    class "SimulatesAmplitudes" {
        <<interface>>
        +compute_amplitudes(program, bitstrings, param_resolver, qubit_order)
        +compute_amplitudes_sweep(program, bitstrings, params, qubit_order)
    }
    
    class "SimulatesExpectationValues" {
        <<interface>>
        +simulate_expectation_values(program, observables, param_resolver, qubit_order, initial_state)
        +simulate_expectation_values_sweep(program, observables, params, qubit_order, initial_state)
    }
    
    class "SimulatesFinalState" {
        <<interface>>
        +simulate(program, param_resolver, qubit_order, initial_state)
        +simulate_sweep(program, params, qubit_order, initial_state)
    }
    
    class "SimulatesIntermediateState" {
        <<interface>>
        +simulate_moment_steps(circuit, param_resolver, qubit_order, initial_state)
    }
    
    SimulatesIntermediateState --|> SimulatesFinalState
    
    class "SimulatorBase" {
        <<abstract>>
        +noise: NoiseModel
        +_create_partial_simulation_state()*
        +_create_step_result()*
        +_core_iterator()
        +_run()
    }
    
    SimulatorBase --|> SimulatesIntermediateState
    SimulatorBase --|> SimulatesSamples

    class "Simulator" {
        +__init__(dtype, noise, seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    class "DensityMatrixSimulator" {
        +__init__(dtype, noise, seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    class "CliffordSimulator" {
        +__init__(seed, split_untangled_states)
        +_create_partial_simulation_state()
        +_create_step_result()
    }
    
    Simulator --|> SimulatorBase
    Simulator --|> SimulatesExpectationValues
    
    DensityMatrixSimulator --|> SimulatorBase
    DensityMatrixSimulator --|> SimulatesExpectationValues
    
    CliffordSimulator --|> SimulatorBase
```

Sources: [cirq-core/cirq/sim/simulator.py:17-51](), [cirq-core/cirq/sim/simulator_base.py:46-80](), [cirq-core/cirq/sim/sparse_simulator.py:31-135](), [cirq-core/cirq/sim/density_matrix_simulator.py:32-152](), [cirq-core/cirq/sim/clifford/clifford_simulator.py:1-100]()

## Simulator Interface Hierarchy

The simulation framework defines several interfaces that represent different simulation capabilities. `SimulatesSamples` mimics hardware behavior, while `SimulatesIntermediateState` provides deep access to the evolving quantum state.

```mermaid
flowchart TD
    subgraph "Base Simulation Capabilities"
        A["SimulatesSamples"] --> |"Mimics hardware\nsampling"| S["cirq.Result"]
        B["SimulatesAmplitudes"] --> |"Computes\nprobability amplitudes"| P["complex[]"]
        C["SimulatesExpectationValues"] --> |"Calculates\nobservable expectations"| E["float"]
        D["SimulatesFinalState"] --> |"Provides final\nquantum state"| F["SimulationTrialResult"]
        E1["SimulatesIntermediateState"] --> |"Provides step-by-step\nstate access"| I["StepResult"]
    end

    subgraph "Concrete Simulator Implementations"
        Sim["Simulator\n(State Vector)"]
        DMS["DensityMatrixSimulator"]
        CS["CliffordSimulator"]
        MPS["MPSSimulator\n(contrib/quimb)"]
    end

    SB["SimulatorBase"] --> Sim
    SB --> DMS
    SB --> CS
    SB --> MPS
    
    E1 --> D
    
    SB --> A
    SB --> E1
    
    Sim --> B
    Sim --> C
    
    DMS --> C
```

Sources: [cirq-core/cirq/sim/simulator.py:51-118](), [cirq-core/cirq/sim/simulator.py:119-211](), [cirq-core/cirq/sim/simulator.py:315-442](), [cirq-core/cirq/sim/simulator.py:444-539](), [cirq-core/cirq/sim/simulator.py:541-570]()

## Core Components of the Simulation Framework

### Simulation State

The simulation state represents the quantum state during simulation. `SimulationStateBase` [cirq-core/cirq/sim/simulation_state_base.py:28-100]() provides the interface for applying operations. `SimulationProductState` [cirq-core/cirq/sim/simulation_product_state.py:1-50]() allows for optimizing simulations by splitting unentangled qubits into independent sub-states.

```mermaid
classDiagram
    class "SimulationStateBase" {
        <<abstract>>
        +qubits: Tuple[Qid]
        +classical_data: ClassicalDataStore
        +apply_operation()
    }
    
    class "StateVectorSimulationState" {
        +target_tensor: ndarray
        +sample()
    }
    
    class "DensityMatrixSimulationState" {
        +target_tensor: ndarray
        +sample()
    }
    
    SimulationStateBase <|-- StateVectorSimulationState
    SimulationStateBase <|-- DensityMatrixSimulationState
    
    class "SimulationProductState" {
        +states: Dict[Optional[Qid], StateType]
        +merge()
    }
    
    SimulationProductState --> SimulationStateBase: manages
```

Sources: [cirq-core/cirq/sim/simulator_base.py:109-114](), [cirq-core/cirq/sim/state_vector_simulation_state.py:34-45](), [cirq-core/cirq/sim/density_matrix_simulation_state.py:147-160]()

### Simulation Results

The results of a simulation are encapsulated in different result classes. `SimulationTrialResult` [cirq-core/cirq/sim/simulator.py:444-539]() is the base container for measurements and final states.

- **StateVectorTrialResult**: Provides access to the final complex state vector via `final_state_vector` [cirq-core/cirq/sim/state_vector_simulator.py:107-145]().
- **DensityMatrixTrialResult**: Provides the density matrix representing mixed states [cirq-core/cirq/sim/density_matrix_simulator.py:32-118]().
- **CliffordTrialResult**: Returns a `CliffordTableau` representing the stabilizer state.

Sources: [cirq-core/cirq/sim/simulator.py:62-105](), [cirq-core/cirq/sim/state_vector_simulator.py:107-185](), [cirq-core/cirq/sim/density_matrix_simulator.py:27-147]()

## State Vector Simulation

The state vector simulator (`cirq.Simulator` or `SparseSimulator`) represents quantum states as complex vectors. It uses `numpy`'s `einsum` for efficient matrix operations [cirq-core/cirq/sim/sparse_simulator.py:15-34]().

For details on the underlying linear algebra and state vector utilities, see [Quantum Information and Linear Algebra](#3.3).

Sources: [cirq-core/cirq/sim/sparse_simulator.py:31-135](), [cirq-core/cirq/sim/state_vector_simulator.py:38-98]()

## Density Matrix Simulation

`DensityMatrixSimulator` is designed for noisy quantum circuits. It can handle quantum channels represented as Kraus operators, mixtures of unitaries, or unitary gates [cirq-core/cirq/sim/density_matrix_simulator.py:40-56](). It is the primary tool for modeling decoherence and environmental noise.

Sources: [cirq-core/cirq/sim/density_matrix_simulator.py:120-152](), [cirq-core/cirq/sim/density_matrix_simulator_test.py:58-111]()

## Clifford and Stabilizer Simulation

The `CliffordSimulator` provides efficient simulation of Clifford circuits using the stabilizer formalism. It is capable of simulating thousands of qubits as long as the gates are restricted to the Clifford group.

For details, see [Clifford Gates and Stabilizer Simulation](#3.2).

Sources: [cirq-core/cirq/sim/clifford/clifford_simulator.py:1-66]()

## Matrix Product State (MPS) Simulation

The `MPSSimulator` (located in `cirq.contrib.quimb`) represents quantum states as tensor networks. This is particularly useful for circuits with limited entanglement where the bond dimension remains small [cirq-core/cirq/contrib/quimb/mps_simulator.py:14-68]().

Sources: [cirq-core/cirq/contrib/quimb/mps_simulator.py:57-87](), [cirq-core/cirq/contrib/quimb/mps_simulator_test.py:18-44]()

## Performance Optimizations

Cirq simulators include several architectural optimizations:

1. **Split Untangled States**: If `split_untangled_states` is `True`, the simulator tracks unentangled groups of qubits independently using `SimulationProductState` [cirq-core/cirq/sim/simulator_base.py:95-102]().
2. **Repetition Optimization**: When all measurements are terminal, `Simulator._run` avoids re-simulating the unitary prefix of a circuit [cirq-core/cirq/sim/simulator_base.py:67-73]().
3. **Parameter Sweeps**: Simulators efficiently handle `cirq.Sweepable` parameters by reusing intermediate results where possible [cirq-core/cirq/sim/simulator.py:62-81]().

Sources: [cirq-core/cirq/sim/simulator_base.py:81-103](), [cirq-core/cirq/sim/simulator_base_test.py:119-150]()

## Sub-topics

### Pauli Operators and Linear Combinations
Explain Pauli strings, sums, and operations which are essential for defining Hamiltonians and quantum operations. Covers `PauliString`, `PauliSum`, `DensePauliString`, and `PauliStringPhasor`.
For details, see [Pauli Operators and Linear Combinations](#3.1).

### Clifford Gates and Stabilizer Simulation
Describe Clifford operations and the efficient simulation of stabilizer circuits using Clifford tableaus. Covers `CliffordGate`, `CliffordTableau`, and the stabilizer simulator.
For details, see [Clifford Gates and Stabilizer Simulation](#3.2).

### Quantum Information and Linear Algebra
Describe the mathematical foundations used in Cirq's simulation: state vector and density matrix utilities, quantum channels, measures (fidelity, entropy), and linear algebra decompositions used for gate synthesis.
For details, see [Quantum Information and Linear Algebra](#3.3).

---


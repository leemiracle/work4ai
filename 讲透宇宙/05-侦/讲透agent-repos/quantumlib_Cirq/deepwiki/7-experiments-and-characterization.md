<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 7 Experiments and Characterization · fetched 2026-11-19 -->

# Experiments and Characterization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/_import.py](cirq-core/cirq/_import.py)
- [cirq-core/cirq/contrib/routing/initialization.py](cirq-core/cirq/contrib/routing/initialization.py)
- [cirq-core/cirq/contrib/routing/router_test.py](cirq-core/cirq/contrib/routing/router_test.py)
- [cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py](cirq-core/cirq/devices/superconducting_qubits_noise_properties_test.py)
- [cirq-core/cirq/experiments/__init__.py](cirq-core/cirq/experiments/__init__.py)
- [cirq-core/cirq/experiments/purity_estimation.py](cirq-core/cirq/experiments/purity_estimation.py)
- [cirq-core/cirq/experiments/qubit_characterizations.py](cirq-core/cirq/experiments/qubit_characterizations.py)
- [cirq-core/cirq/experiments/qubit_characterizations_test.py](cirq-core/cirq/experiments/qubit_characterizations_test.py)
- [cirq-core/cirq/experiments/random_quantum_circuit_generation.py](cirq-core/cirq/experiments/random_quantum_circuit_generation.py)
- [cirq-core/cirq/experiments/random_quantum_circuit_generation_test.py](cirq-core/cirq/experiments/random_quantum_circuit_generation_test.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix.py](cirq-core/cirq/experiments/readout_confusion_matrix.py)
- [cirq-core/cirq/experiments/readout_confusion_matrix_test.py](cirq-core/cirq/experiments/readout_confusion_matrix_test.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration.py](cirq-core/cirq/experiments/single_qubit_readout_calibration.py)
- [cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py](cirq-core/cirq/experiments/single_qubit_readout_calibration_test.py)
- [cirq-core/cirq/experiments/t1_decay_experiment.py](cirq-core/cirq/experiments/t1_decay_experiment.py)
- [cirq-core/cirq/experiments/t1_decay_experiment_test.py](cirq-core/cirq/experiments/t1_decay_experiment_test.py)
- [cirq-core/cirq/experiments/t2_decay_experiment.py](cirq-core/cirq/experiments/t2_decay_experiment.py)
- [cirq-core/cirq/experiments/t2_decay_experiment_test.py](cirq-core/cirq/experiments/t2_decay_experiment_test.py)
- [cirq-core/cirq/experiments/two_qubit_xeb.py](cirq-core/cirq/experiments/two_qubit_xeb.py)
- [cirq-core/cirq/experiments/two_qubit_xeb_test.py](cirq-core/cirq/experiments/two_qubit_xeb_test.py)
- [cirq-core/cirq/experiments/xeb_fitting.py](cirq-core/cirq/experiments/xeb_fitting.py)
- [cirq-core/cirq/experiments/xeb_fitting_test.py](cirq-core/cirq/experiments/xeb_fitting_test.py)
- [cirq-core/cirq/experiments/xeb_sampling.py](cirq-core/cirq/experiments/xeb_sampling.py)
- [cirq-core/cirq/experiments/xeb_sampling_test.py](cirq-core/cirq/experiments/xeb_sampling_test.py)
- [cirq-core/cirq/experiments/xeb_simulation.py](cirq-core/cirq/experiments/xeb_simulation.py)
- [cirq-core/cirq/experiments/xeb_simulation_test.py](cirq-core/cirq/experiments/xeb_simulation_test.py)
- [cirq-core/cirq/experiments/z_phase_calibration.py](cirq-core/cirq/experiments/z_phase_calibration.py)
- [cirq-core/cirq/experiments/z_phase_calibration_test.py](cirq-core/cirq/experiments/z_phase_calibration_test.py)
- [cirq-core/cirq/linalg/combinators.py](cirq-core/cirq/linalg/combinators.py)
- [cirq-core/cirq/linalg/tolerance.py](cirq-core/cirq/linalg/tolerance.py)
- [cirq-core/cirq/ops/fsim_gate.py](cirq-core/cirq/ops/fsim_gate.py)
- [cirq-core/cirq/ops/fsim_gate_test.py](cirq-core/cirq/ops/fsim_gate_test.py)
- [cirq-core/cirq/ops/projector.py](cirq-core/cirq/ops/projector.py)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.json](cirq-core/cirq/protocols/json_test_data/MeasurementGate.json)
- [cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr](cirq-core/cirq/protocols/json_test_data/MeasurementGate.repr)
- [cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr](cirq-core/cirq/protocols/json_test_data/SingleQubitReadoutCalibrationResult.repr)
- [cirq-core/cirq/study/sweepable.py](cirq-core/cirq/study/sweepable.py)
- [cirq-core/cirq/vis/heatmap.py](cirq-core/cirq/vis/heatmap.py)
- [cirq-core/cirq/vis/heatmap_test.py](cirq-core/cirq/vis/heatmap_test.py)
- [cirq-core/cirq/vis/histogram.py](cirq-core/cirq/vis/histogram.py)
- [cirq-core/cirq/vis/histogram_test.py](cirq-core/cirq/vis/histogram_test.py)
- [cirq-core/cirq/vis/state_histogram.py](cirq-core/cirq/vis/state_histogram.py)
- [cirq-core/cirq/vis/state_histogram_test.py](cirq-core/cirq/vis/state_histogram_test.py)
- [cirq-core/requirements.txt](cirq-core/requirements.txt)
- [dev_tools/requirements/deps/ipython.txt](dev_tools/requirements/deps/ipython.txt)
- [docs/start/intro.ipynb](docs/start/intro.ipynb)
- [examples/qubit_characterizations_example.py](examples/qubit_characterizations_example.py)
- [examples/stabilizer_code.py](examples/stabilizer_code.py)

</details>



Cirq provides a robust suite of tools for characterizing quantum hardware and executing experimental protocols. These tools range from low-level qubit characterization (T1/T2 decay) to sophisticated gate fidelity estimations like Cross-Entropy Benchmarking (XEB) and Randomized Benchmarking (RB). The `cirq.experiments` module contains the core logic for generating experiment circuits, analyzing results, and fitting data to physical models.

### Characterization Workflow
The general workflow for characterization in Cirq involves generating specific circuit patterns, executing them via a `cirq.Sampler`, and passing the resulting data to analysis functions that return structured result objects.

The following diagram maps the high-level characterization concepts to their corresponding entities in the `cirq.experiments` namespace:

**Entity Mapping: Characterization Framework**
```mermaid
graph TD
    subgraph "Experiment Logic"
        A["single_qubit_rb"] -->|"returns"| B["RandomizedBenchMarkResult"]
        C["t1_decay"] -->|"returns"| D["T1DecayResult"]
        E["t2_decay"] -->|"returns"| F["T2DecayResult"]
        G["measure_confusion_matrix"] -->|"returns"| H["TensoredConfusionMatrices"]
    end

    subgraph "Data Analysis"
        B -->|"uses"| I["curve_fit"]
        D -->|"uses"| I
        H -->|"mitigates"| J["Readout Errors"]
    end

    subgraph "Code Entities"
        ce_rb["cirq.experiments.qubit_characterizations"]
        ce_t1["cirq.experiments.t1_decay_experiment"]
        ce_ro["cirq.experiments.readout_confusion_matrix"]
    end

    A -.-> ce_rb
    C -.-> ce_t1
    G -.-> ce_ro
```
Sources: [cirq-core/cirq/experiments/__init__.py:16-93](), [cirq-core/cirq/experiments/qubit_characterizations.py:74-139](), [cirq-core/cirq/experiments/readout_confusion_matrix.py:34-61]()

---

## Randomized Benchmarking (RB)
Randomized Benchmarking is used to estimate the average error per gate by applying sequences of random Clifford gates that compose to the identity. Cirq supports single-qubit, two-qubit, and parallel RB.

*   **Clifford Group:** Cirq defines the single-qubit Clifford group and its decompositions into elementary gates (e.g., X, Y, Z rotations) in the `Cliffords` dataclass [cirq-core/cirq/experiments/qubit_characterizations.py:49-72]().
*   **Analysis:** The `RandomizedBenchMarkResult` class provides a `pauli_error()` method that infers the Pauli error from the exponential decay of ground state probability [cirq-core/cirq/experiments/qubit_characterizations.py:139-155]().
*   **Visualization:** Results can be visualized using the `plot()` method, which shows the data points alongside the exponential fit [cirq-core/cirq/experiments/qubit_characterizations.py:113-137]().

Sources: [cirq-core/cirq/experiments/qubit_characterizations.py:1-167](), [cirq-core/cirq/experiments/qubit_characterizations_test.py:107-170]()

---

## Cross-Entropy Benchmarking (XEB)
XEB is a powerful technique for characterizing the fidelity of quantum gates, particularly multi-qubit gates like `FSimGate` or `CZ`. It compares the experimental output distribution of random circuits to their simulated ideal distributions.

*   **Parallel XEB:** The `parallel_two_qubit_xeb` function allows for simultaneous characterization of multiple qubit pairs [cirq-core/cirq/experiments/two_qubit_xeb.py:81-86]().
*   **Fidelity Estimation:** Functions like `linear_xeb_fidelity` and `log_xeb_fidelity` provide different statistical estimators for the benchmarking process [cirq-core/cirq/experiments/__init__.py:29-36]().
*   **Z-Phase Calibration:** XEB is often used in a workflow to calibrate parasitic Z-phases, implemented in `calibrate_z_phases` [cirq-core/cirq/experiments/z_phase_calibration.py:91-92]().

For details, see [Cross-Entropy Benchmarking (XEB)](#7.1).

Sources: [cirq-core/cirq/experiments/two_qubit_xeb.py:107-206](), [cirq-core/cirq/experiments/xeb_fitting.py:48-78]()

---

## Physical Characterization (T1, T2, and Readout)
Cirq includes experiments to measure the fundamental coherence times of qubits and the quality of measurement.

| Experiment | Code Entity | Description |
| :--- | :--- | :--- |
| **T1 Decay** | `t1_decay` | Measures the longitudinal relaxation time (energy loss) [cirq-core/cirq/experiments/t1_decay_experiment.py:68-70](). |
| **T2 Decay** | `t2_decay` | Measures the transverse dephasing time [cirq-core/cirq/experiments/t2_decay_experiment.py:73-75](). |
| **Readout Calibration** | `estimate_single_qubit_readout_errors` | Estimates probabilities of bit-flips during measurement [cirq-core/cirq/experiments/single_qubit_readout_calibration.py:61-65](). |
| **Confusion Matrix** | `TensoredConfusionMatrices` | Captures correlated readout errors across multiple qubits for mitigation [cirq-core/cirq/experiments/readout_confusion_matrix.py:34-61](). |

Sources: [cirq-core/cirq/experiments/__init__.py:50-75](), [cirq-core/cirq/experiments/readout_confusion_matrix.py:37-52]()

---

## Algorithm Examples
Cirq includes a library of reference implementations for standard quantum algorithms and protocols. These serve as both educational resources and benchmarks for hardware performance.

*   **Textbook Algorithms:** Implementations of Grover's search, Shor's factoring, and the Quantum Fourier Transform (QFT).
*   **NISQ Protocols:** Demonstrations of Quantum Approximate Optimization Algorithm (QAOA) and Variational Quantum Eigensolver (VQE).
*   **Communication:** Protocols such as Quantum Teleportation and Superdense Coding.

For details, see [Algorithm Examples](#7.2).

Sources: [cirq-core/cirq/experiments/__init__.py:14-15](), [docs/start/intro.ipynb:63-66]()

---

## Random Circuit Generation
Many experiments rely on the ability to generate structured random circuits. The `cirq.experiments.random_quantum_circuit_generation` module provides utilities for creating these circuits, often following patterns used in hardware supremacy demonstrations.

**Circuit Generation Architecture**
```mermaid
graph LR
    subgraph "Patterns"
        P1["GRID_STAGGERED_PATTERN"]
        P2["GRID_ALIGNED_PATTERN"]
    end

    subgraph "Generators"
        G1["random_rotations_between_grid_interaction_layers_circuit"]
        G2["random_rotations_between_two_qubit_circuit"]
    end

    subgraph "Components"
        C1["GridInteractionLayer"]
        C2["FSimGate / CZ"]
    end

    P1 --> G1
    P2 --> G1
    C1 --> P1
    C2 --> G2
```
Sources: [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:38-168](), [cirq-core/cirq/experiments/random_quantum_circuit_generation.py:171-205]()

---


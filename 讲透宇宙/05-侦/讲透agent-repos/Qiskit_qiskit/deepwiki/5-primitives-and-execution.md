<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 5 Primitives and Execution · fetched 2026-11-19 -->

# Primitives and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/dagcircuit/dagdependency_v2.py](qiskit/dagcircuit/dagdependency_v2.py)
- [qiskit/passmanager/compilation_status.py](qiskit/passmanager/compilation_status.py)
- [qiskit/primitives/__init__.py](qiskit/primitives/__init__.py)
- [qiskit/primitives/backend_estimator_v2.py](qiskit/primitives/backend_estimator_v2.py)
- [qiskit/primitives/backend_sampler_v2.py](qiskit/primitives/backend_sampler_v2.py)
- [qiskit/primitives/base/__init__.py](qiskit/primitives/base/__init__.py)
- [qiskit/primitives/base/base_estimator.py](qiskit/primitives/base/base_estimator.py)
- [qiskit/primitives/base/base_sampler.py](qiskit/primitives/base/base_sampler.py)
- [qiskit/primitives/containers/__init__.py](qiskit/primitives/containers/__init__.py)
- [qiskit/primitives/containers/estimator_pub.py](qiskit/primitives/containers/estimator_pub.py)
- [qiskit/primitives/containers/sampler_pub.py](qiskit/primitives/containers/sampler_pub.py)
- [qiskit/primitives/statevector_estimator.py](qiskit/primitives/statevector_estimator.py)
- [qiskit/primitives/statevector_sampler.py](qiskit/primitives/statevector_sampler.py)
- [qiskit/primitives/utils.py](qiskit/primitives/utils.py)
- [qiskit/providers/__init__.py](qiskit/providers/__init__.py)
- [qiskit/providers/backend.py](qiskit/providers/backend.py)
- [qiskit/providers/basic_provider/basic_simulator.py](qiskit/providers/basic_provider/basic_simulator.py)
- [qiskit/providers/exceptions.py](qiskit/providers/exceptions.py)
- [qiskit/providers/job.py](qiskit/providers/job.py)
- [qiskit/providers/jobstatus.py](qiskit/providers/jobstatus.py)
- [qiskit/providers/options.py](qiskit/providers/options.py)
- [qiskit/providers/providerutils.py](qiskit/providers/providerutils.py)
- [qiskit/version.py](qiskit/version.py)
- [test/python/primitives/containers/test_estimator_pub.py](test/python/primitives/containers/test_estimator_pub.py)
- [test/python/primitives/containers/test_sampler_pub.py](test/python/primitives/containers/test_sampler_pub.py)
- [test/python/primitives/test_backend_estimator_v2.py](test/python/primitives/test_backend_estimator_v2.py)
- [test/python/primitives/test_backend_sampler_v2.py](test/python/primitives/test_backend_sampler_v2.py)
- [test/python/primitives/test_statevector_estimator.py](test/python/primitives/test_statevector_estimator.py)
- [test/python/primitives/test_statevector_sampler.py](test/python/primitives/test_statevector_sampler.py)
- [test/python/providers/basic_provider/__init__.py](test/python/providers/basic_provider/__init__.py)
- [test/python/providers/basic_provider/test_basic_simulator.py](test/python/providers/basic_provider/test_basic_simulator.py)
- [test/python/providers/test_backend_v2.py](test/python/providers/test_backend_v2.py)
- [test/python/providers/test_options.py](test/python/providers/test_options.py)

</details>



## Purpose and Scope

This document describes Qiskit's execution model for running quantum circuits on quantum hardware or simulators. It covers the high-level **primitive** interfaces (`Sampler` and `Estimator`) used for circuit execution, and explains how they relate to the lower-level `Backend` abstraction. For detailed information about the primitive implementations and their Rust-accelerated computation routines, see [Sampler and Estimator](#5.1). For information about hardware abstraction and provider interfaces, see [Backend Interface](#5.2).

## Execution Model Overview

Qiskit provides two levels of abstraction for executing quantum circuits:

**High-level Primitives** provide task-oriented interfaces:
- **Sampler**: Executes circuits and returns samples of measurement outcomes (bitstrings). The V2 interface is defined by `BaseSamplerV2` [qiskit/primitives/base/base_sampler.py:35-57]().
- **Estimator**: Computes expectation values of observables for given circuits. The V2 interface is defined by `BaseEstimatorV2` [qiskit/primitives/base/base_estimator.py:41-70]().

**Low-level Backend Interface** provides direct hardware access:
- **BackendV2**: Abstract interface implemented by hardware providers for vendor-specific execution [qiskit/providers/backend.py:38-78]().

The primitive approach is recommended because it allows runtime services to apply optimizations (error suppression, error mitigation) transparently. The backend interface offers more control but requires manual handling of these concerns.

Sources: [qiskit/primitives/__init__.py:20-39](), [qiskit/providers/__init__.py:120-145](), [qiskit/primitives/base/base_sampler.py:35-57](), [qiskit/primitives/base/base_estimator.py:41-70]()

## Primitive and Backend Execution Flow

```mermaid
graph TB
    subgraph "User Code Space"
        QC["QuantumCircuit<br/>(qiskit.circuit.QuantumCircuit)"]
        Obs["ObservablesArrayLike<br/>(Pauli, SparsePauliOp, str)"]
        Params["BindingsArrayLike<br/>(parameter values)"]
    end
    
    subgraph "Primitive Interface Space"
        BSV2["BaseSamplerV2<br/>(qiskit.primitives.base.base_sampler)"]
        BEV2["BaseEstimatorV2<br/>(qiskit.primitives.base.base_estimator)"]
        PUB["Primitive Unified Bloc (PUB)<br/>(SamplerPub / EstimatorPub)"]
    end
    
    subgraph "Execution Entities"
        SVS["StatevectorSampler<br/>(qiskit.primitives.statevector_sampler)"]
        SVE["StatevectorEstimator<br/>(qiskit.primitives.statevector_estimator)"]
        BSV2_Impl["BackendSamplerV2<br/>(qiskit.primitives.backend_sampler_v2)"]
    end
    
    subgraph "Hardware Abstraction"
        BV2["BackendV2<br/>(qiskit.providers.backend)"]
        Targ["Target<br/>(qiskit.transpiler.target)"]
        Job["JobV1<br/>(qiskit.providers.job)"]
    end
    
    QC --> PUB
    Obs --> PUB
    Params --> PUB
    
    PUB -- "run(pubs)" --> BSV2
    PUB -- "run(pubs)" --> BEV2
    
    BSV2 -. "implemented by" .-> SVS
    BSV2 -. "implemented by" .-> BSV2_Impl
    BEV2 -. "implemented by" .-> SVE
    
    BSV2_Impl -- "calls .run()" --> BV2
    BV2 -- "returns" --> Job
    BV2 -- "exposes" --> Targ
```

**Figure 1: Execution Model Layers**

This diagram bridges user-level objects to the internal execution entities. Circuits and data are bundled into **Primitive Unified Blocs (PUBs)** [qiskit/primitives/__init__.py:47-58](). These are then processed by implementations of `BaseSamplerV2` or `BaseEstimatorV2`. Reference implementations like `StatevectorSampler` perform local simulation, while `BackendSamplerV2` wraps a `BackendV2` instance to execute on specific hardware or simulators [qiskit/primitives/backend_sampler_v2.py:1-50]().

Sources: [qiskit/primitives/__init__.py:20-71](), [qiskit/primitives/base/base_sampler.py:35-74](), [qiskit/primitives/base/base_estimator.py:41-93](), [qiskit/providers/backend.py:38-78](), [qiskit/primitives/statevector_sampler.py:51-134]()

## Primitive Interfaces and Implementations

### Interface Contracts

The `BaseSamplerV2` and `BaseEstimatorV2` abstract base classes define the contracts for primitive implementations.

| Primitive | Input | Output | Purpose |
|-----------|-------|--------|---------|
| `BaseSamplerV2` | `Iterable[SamplerPubLike]` | `BasePrimitiveJob[PrimitiveResult[SamplerPubResult]]` | Sampling measurement outcomes [qiskit/primitives/base/base_sampler.py:59-74]() |
| `BaseEstimatorV2` | `Iterable[EstimatorPubLike]` | `BasePrimitiveJob[PrimitiveResult[PubResult]]` | Computing observable expectation values [qiskit/primitives/base/base_estimator.py:78-93]() |

Both primitives accept **Pub** objects that package circuits with their parameter bindings and execution options. This allows batching multiple related executions in a single job.

For details, see [Sampler and Estimator](#5.1).

Sources: [qiskit/primitives/base/base_sampler.py:35-74](), [qiskit/primitives/base/base_estimator.py:41-93]()

### Reference Implementations

Qiskit provides statevector-based reference implementations for local simulation:

- **`StatevectorSampler`**: Simulates perfect measurement by computing the statevector and sampling from the resulting probability distribution [qiskit/primitives/statevector_sampler.py:51-134]().
- **`StatevectorEstimator`**: Computes expectation values from the statevector. It can be exact or stochastic (if noise is added via precision) [qiskit/primitives/statevector_estimator.py:31-112]().

Sources: [qiskit/primitives/statevector_sampler.py:51-134](), [qiskit/primitives/statevector_estimator.py:31-112]()

## Expectation Value Computation Pipeline

The `Estimator` primitive computes expectation values of observables. Qiskit provides highly optimized implementations for this computation, utilizing Rust for performance-critical math.

```mermaid
graph TD
    subgraph "Python Orchestration"
        SVE_run["StatevectorEstimator._run_pub()<br/>qiskit.primitives.statevector_estimator"]
        SVC_gen["_statevector_from_circuit()<br/>qiskit.primitives.utils"]
    end
    
    subgraph "Rust Acceleration (qiskit._accelerate)"
        P_EV["pauli_exp_val.rs"]
        EV_NoX["expval_pauli_no_x()<br/>(Diagonal Z/I)"]
        EV_WithX["expval_pauli_with_x()<br/>(Off-diagonal X/Y)"]
    end
    
    subgraph "Low-Level Optimization"
        SIMD["pulp SIMD<br/>(AVX/NEON)"]
        Rayon["Rayon<br/>(Parallel Iteration)"]
    end
    
    SVE_run -- "generates SV" --> SVC_gen
    SVE_run -- "dispatches to Rust" --> P_EV
    P_EV -- "diagonal" --> EV_NoX
    P_EV -- "non-diagonal" --> EV_WithX
    EV_NoX --> SIMD
    EV_WithX --> SIMD
    EV_NoX --> Rayon
    EV_WithX --> Rayon
```

**Figure 2: Expectation Value Computation Path**

The `StatevectorEstimator` uses `_statevector_from_circuit` to evolve a statevector [qiskit/primitives/utils.py:23-40](). The resulting amplitudes are passed to Rust routines in `pauli_exp_val.rs` which use SIMD (via the `pulp` crate) and multi-threading (via `rayon`) to compute `⟨ψ|O|ψ⟩` efficiently [crates/accelerate/src/pauli_exp_val.rs:26-123]().

Sources: [qiskit/primitives/statevector_estimator.py:150-175](), [qiskit/primitives/utils.py:23-40](), [crates/accelerate/src/pauli_exp_val.rs:26-123]()

## Backend Interface

The `BackendV2` class is the primary interface for hardware providers [qiskit/providers/backend.py:38-78](). It provides:

- **Target**: A `Target` object describing the backend's qubits, gates, and their properties (errors, durations) [qiskit/providers/backend.py:149-153]().
- **Run Method**: A `run()` method that accepts `QuantumCircuit` objects and returns a `Job` [qiskit/providers/backend.py:182-200]().
- **Options**: A way to configure runtime parameters like `shots` [qiskit/providers/backend.py:48-52]().

For details, see [Backend Interface](#5.2).

Sources: [qiskit/providers/backend.py:38-200](), [qiskit/providers/__init__.py:120-145]()

## Performance Optimizations

### SIMD and Parallelism
The Rust-based expectation value routines use a `PARALLEL_THRESHOLD` (typically 19 qubits) to decide when to invoke multi-threaded computation via `rayon` [crates/accelerate/src/pauli_exp_val.rs:24](). SIMD acceleration is applied to the summation of probabilities or cross-terms using the `fast_sum_with_simd` helper [crates/accelerate/src/pauli_exp_val.rs:26-34]().

### Circuit Binding
To avoid expensive deep copies during execution, the `bound_circuit_to_instruction` utility is used to wrap a `QuantumCircuit` (with all parameters already bound) into an `Instruction` object [qiskit/primitives/utils.py:43-72]().

Sources: [crates/accelerate/src/pauli_exp_val.rs:24-64](), [qiskit/primitives/utils.py:43-72]()

---


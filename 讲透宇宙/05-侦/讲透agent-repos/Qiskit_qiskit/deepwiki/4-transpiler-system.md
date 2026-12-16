<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 4 Transpiler System · fetched 2026-11-19 -->

# Transpiler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/compiler/transpiler.py](qiskit/compiler/transpiler.py)
- [qiskit/transpiler/__init__.py](qiskit/transpiler/__init__.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [qiskit/transpiler/passmanager_config.py](qiskit/transpiler/passmanager_config.py)
- [qiskit/transpiler/preset_passmanagers/__init__.py](qiskit/transpiler/preset_passmanagers/__init__.py)
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py](qiskit/transpiler/preset_passmanagers/builtin_plugins.py)
- [qiskit/transpiler/preset_passmanagers/common.py](qiskit/transpiler/preset_passmanagers/common.py)
- [qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py](qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py)
- [qiskit/transpiler/preset_passmanagers/level0.py](qiskit/transpiler/preset_passmanagers/level0.py)
- [qiskit/transpiler/preset_passmanagers/level1.py](qiskit/transpiler/preset_passmanagers/level1.py)
- [qiskit/transpiler/preset_passmanagers/level2.py](qiskit/transpiler/preset_passmanagers/level2.py)
- [qiskit/transpiler/preset_passmanagers/level3.py](qiskit/transpiler/preset_passmanagers/level3.py)
- [qiskit/transpiler/preset_passmanagers/plugin.py](qiskit/transpiler/preset_passmanagers/plugin.py)
- [test/python/compiler/test_transpiler.py](test/python/compiler/test_transpiler.py)
- [test/python/transpiler/test_clifford_t_passmanager.py](test/python/transpiler/test_clifford_t_passmanager.py)
- [test/python/transpiler/test_passmanager_config.py](test/python/transpiler/test_passmanager_config.py)
- [test/python/transpiler/test_passmanager_run.py](test/python/transpiler/test_passmanager_run.py)
- [test/python/transpiler/test_preset_passmanagers.py](test/python/transpiler/test_preset_passmanagers.py)

</details>



The Transpiler System is the compilation pipeline that transforms quantum circuits to be compatible with target hardware. It converts abstract circuit representations into executable programs by performing layout selection, qubit routing, gate translation, optimization, and scheduling. The system operates through a staged pass manager architecture with configurable optimization levels and a plugin interface for extensibility.

For information about individual transpiler stages and passes, see [Transpiler Architecture and Pipeline](#4.1), [Layout Passes](#4.3), [Routing and Basis Translation](#4.4), and [High-Level Synthesis](#4.5). For details on pre-configured levels, see [Preset Pass Managers and Optimization Levels](#4.2). For the plugin interface, see [Plugin System](#4.6).

## System Architecture

The transpiler is accessed through the `transpile()` function, which constructs a `StagedPassManager` containing up to seven execution stages. Each stage runs a `PassManager` containing specific transformation passes.

### Transpiler Flow and Code Entities

The following diagram maps high-level transpilation concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "User Interface"
        transpile["transpile() [qiskit/compiler/transpiler.py]"]
    end
    
    subgraph "Pass Manager Generation"
        generate_preset["generate_preset_pass_manager()"]
        level0["level_0_pass_manager() [qiskit/transpiler/preset_passmanagers/level0.py]"]
        level1["level_1_pass_manager() [qiskit/transpiler/preset_passmanagers/level1.py]"]
        level2["level_2_pass_manager() [qiskit/transpiler/preset_passmanagers/level2.py]"]
        level3["level_3_pass_manager() [qiskit/transpiler/preset_passmanagers/level3.py]"]
    end
    
    subgraph "Configuration"
        PMConfig["PassManagerConfig [qiskit/transpiler/passmanager_config.py]"]
        Target["Target [qiskit/transpiler/target.py]"]
    end
    
    subgraph "Execution Pipeline"
        StagedPM["StagedPassManager [qiskit/transpiler/passmanager.py]"]
        PreInit["pre_init stage"]
        Init["init stage"]
        Layout["layout stage"]
        Routing["routing stage"]
        Translation["translation stage"]
        Optimization["optimization stage"]
        Scheduling["scheduling stage"]
    end
    
    transpile --> generate_preset
    generate_preset --> PMConfig
    Target --> PMConfig
    generate_preset --> level0
    generate_preset --> level1
    generate_preset --> level2
    generate_preset --> level3
    
    level0 --> StagedPM
    level1 --> StagedPM
    level2 --> StagedPM
    level3 --> StagedPM
    
    StagedPM --> PreInit
    PreInit --> Init
    Init --> Layout
    Layout --> Routing
    Routing --> Translation
    Translation --> Optimization
    Optimization --> Scheduling
```

**Sources:**
- [qiskit/compiler/transpiler.py:38-63]()
- [qiskit/transpiler/preset_passmanagers/level0.py:26-50]()
- [qiskit/transpiler/preset_passmanagers/level1.py:26-58]()
- [qiskit/transpiler/preset_passmanagers/level2.py:27-60]()
- [qiskit/transpiler/preset_passmanagers/level3.py:27-61]()

## Entry Point: transpile() Function

The `transpile()` function is the primary user-facing interface. It accepts circuits, target constraints, and transpilation options, then constructs and executes an appropriate pass manager.

```mermaid
graph LR
    subgraph "Input Space"
        circuits["circuits: QuantumCircuit | List[QuantumCircuit]"]
        backend["backend: BackendV2"]
        target["target: Target"]
        opt_level["optimization_level: int (0-3)"]
    end
    
    subgraph "Code Logic: transpile()"
        parse["_parse_coupling_map()"]
        generate["generate_preset_pass_manager()"]
        parallel["Parallel execution logic [qiskit/utils]"]
    end
    
    subgraph "Output Space"
        output["Transpiled QuantumCircuit(s)"]
    end
    
    circuits --> generate
    target --> generate
    opt_level --> generate
    
    generate --> parallel
    parallel --> output
```

**Key Parameters:**
- `circuits`: Input quantum circuit(s) to transpile [qiskit/compiler/transpiler.py:38]()
- `backend`: Target device for compilation. If loose constraints like `basis_gates` are set, they override backend properties [qiskit/compiler/transpiler.py:99-104]()
- `target`: Explicit `Target` object with hardware constraints (takes priority over `backend`) [qiskit/compiler/transpiler.py:56]()
- `optimization_level`: 0 (minimal), 1 (light), 2 (heavy), 3 (heavier) optimization [qiskit/compiler/transpiler.py:51]()
- `initial_layout`: User-specified initial qubit mapping [qiskit/compiler/transpiler.py:43]()
- `layout_method`, `routing_method`, `translation_method`, `scheduling_method`: Strings used to select stage plugins [qiskit/compiler/transpiler.py:44-47]()
- `hls_config`: Configuration for `HighLevelSynthesis` [qiskit/compiler/transpiler.py:57]()
- `seed_transpiler`: Random seed for stochastic passes like `SabreSwap` [qiskit/compiler/transpiler.py:50]()

**Sources:**
- [qiskit/compiler/transpiler.py:38-63]()
- [qiskit/compiler/transpiler.py:97-155]()

## The Seven-Stage Pipeline

The `StagedPassManager` executes up to seven sequential stages. Each stage is a `PassManager` obtained from plugin implementations or built-in generators. For details, see [Transpiler Architecture and Pipeline](#4.1).

### Stage Execution Flow

```mermaid
graph TD
    Input["Input: QuantumCircuit"]
    
    PreInit["pre_init: Control Flow Validation"]
    Init["init: High-Level Optimization & 3q+ Unrolling"]
    Layout["layout: Qubit Mapping"]
    Routing["routing: SWAP Insertion"]
    Translation["translation: Basis Gate Conversion"]
    Optimization["optimization: Circuit Optimization"]
    Scheduling["scheduling: Timing & Delays"]
    
    Output["Output: Transpiled QuantumCircuit"]
    
    Input --> PreInit
    PreInit --> Init
    Init --> Layout
    Layout --> Routing
    Routing --> Translation
    Translation --> Optimization
    Optimization --> Scheduling
    Scheduling --> Output
```

**Sources:**
- [qiskit/transpiler/preset_passmanagers/level1.py:101-108]()
- [qiskit/transpiler/preset_passmanagers/level3.py:102-110]()

### Stage Overviews

*   **pre_init**: Validates that control flow operations in the circuit are supported by the target using `ContainsInstruction`. [qiskit/transpiler/preset_passmanagers/common.py:161]()
*   **init**: Performs high-level optimization and reduces circuits to 1- and 2-qubit operations. Key passes include `UnitarySynthesis`, `HighLevelSynthesis`, and `Unroll3qOrMore`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:139-165]()
*   **layout**: Maps virtual qubits to physical qubits. Common passes include `TrivialLayout`, `DenseLayout`, `SabreLayout`, and `VF2Layout`. For details, see [Layout Passes](#4.3).
*   **routing**: Inserts `SwapGate` instructions to satisfy connectivity. Primary pass is `SabreSwap`. For details, see [Routing and Basis Translation](#4.4).
*   **translation**: Converts all gates to the target basis gates using `BasisTranslator`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:182-205]()
*   **optimization**: Performs hardware-aware optimizations like `CommutativeCancellation` and `Optimize1qGatesDecomposition`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:663-913]()
*   **scheduling**: Inserts `Delay` instructions based on `ALAPScheduleAnalysis` or `ASAPScheduleAnalysis`. [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:916-1023]()

## Optimization Levels

The transpiler supports four optimization levels (0-3). For details on trade-offs, see [Preset Pass Managers and Optimization Levels](#4.2).

| Level | Goal | Key Characteristics |
| :--- | :--- | :--- |
| **0** | Minimal | Maps circuit to hardware with no optimization. [qiskit/transpiler/preset_passmanagers/level0.py:26-30]() |
| **1** | Light | Basic gate collapsing and `SabreSwap` with 5 trials. [qiskit/transpiler/preset_passmanagers/level1.py:27-36]() |
| **2** | Heavy | Noise-adaptive layout selection and `CommutativeCancellation`. [qiskit/transpiler/preset_passmanagers/level2.py:28-39]() |
| **3** | Heavier | Unitary synthesis of two-qubit blocks and `SabreSwap` with 20 trials. [qiskit/transpiler/preset_passmanagers/level3.py:28-40]() |

**Sources:**
- [qiskit/transpiler/preset_passmanagers/level1.py:27-36]()
- [qiskit/transpiler/preset_passmanagers/level3.py:28-40]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:88-165]()

## Plugin System

The transpiler uses a plugin architecture based on `setuptools` entry points, allowing external packages to provide custom stage implementations. For details, see [Plugin System](#4.6).

**Key Interfaces:**
- `PassManagerStagePlugin`: Base class for defining a custom stage. [qiskit/transpiler/preset_passmanagers/plugin.py:141]()
- `PassManagerStagePluginManager`: Manages discovery and loading of plugins. [qiskit/transpiler/preset_passmanagers/plugin.py:174]()
- `HighLevelSynthesisPlugin`: Interface for custom synthesis methods. [qiskit/transpiler/passes/synthesis/high_level_synthesis.py:19]()

**Sources:**
- [qiskit/transpiler/preset_passmanagers/plugin.py:141-200]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:85-110]()

## Clifford+T Specialization

For fault-tolerant research, `transpile()` invokes a specialized pipeline when the target basis consists of Clifford+T gates. This flow uses `generate_preset_clifford_t_pass_manager` and includes passes like `OptimizeCliffordT` and `SubstitutePi4Rotations`. [qiskit/transpiler/__init__.py:81-88]()

**Key Passes:**
- `OptimizeCliffordT`: Minimizes T-gate count. [qiskit/transpiler/passes/__init__.py:91]()
- `SubstitutePi4Rotations`: Converts rotation gates to Clifford+T sequences. [qiskit/transpiler/passes/__init__.py:100]()

**Sources:**
- [qiskit/transpiler/__init__.py:81-108]()
- [qiskit/transpiler/preset_passmanagers/builtin_plugins.py:40-41]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 6 Parameters, Sweeps, and Results · fetched 2026-11-19 -->

# Parameters, Sweeps, and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/contrib/acquaintance/gates.py](cirq-core/cirq/contrib/acquaintance/gates.py)
- [cirq-core/cirq/contrib/quantikz/circuit_to_latex_quantikz.py](cirq-core/cirq/contrib/quantikz/circuit_to_latex_quantikz.py)
- [cirq-core/cirq/contrib/quantikz/circuit_to_latex_render.py](cirq-core/cirq/contrib/quantikz/circuit_to_latex_render.py)
- [cirq-core/cirq/interop/quirk/cells/control_cells.py](cirq-core/cirq/interop/quirk/cells/control_cells.py)
- [cirq-core/cirq/interop/quirk/cells/parse.py](cirq-core/cirq/interop/quirk/cells/parse.py)
- [cirq-core/cirq/ops/boolean_hamiltonian.py](cirq-core/cirq/ops/boolean_hamiltonian.py)
- [cirq-core/cirq/ops/boolean_hamiltonian_test.py](cirq-core/cirq/ops/boolean_hamiltonian_test.py)
- [cirq-core/cirq/protocols/json_test_data/Concat.json](cirq-core/cirq/protocols/json_test_data/Concat.json)
- [cirq-core/cirq/protocols/json_test_data/Concat.repr](cirq-core/cirq/protocols/json_test_data/Concat.repr)
- [cirq-core/cirq/protocols/pow_protocol.py](cirq-core/cirq/protocols/pow_protocol.py)
- [cirq-core/cirq/study/__init__.py](cirq-core/cirq/study/__init__.py)
- [cirq-core/cirq/study/flatten_expressions.py](cirq-core/cirq/study/flatten_expressions.py)
- [cirq-core/cirq/study/resolver.py](cirq-core/cirq/study/resolver.py)
- [cirq-core/cirq/study/resolver_test.py](cirq-core/cirq/study/resolver_test.py)
- [cirq-core/cirq/study/result.py](cirq-core/cirq/study/result.py)
- [cirq-core/cirq/study/result_test.py](cirq-core/cirq/study/result_test.py)
- [cirq-core/cirq/study/sweeps.py](cirq-core/cirq/study/sweeps.py)
- [cirq-core/cirq/study/sweeps_test.py](cirq-core/cirq/study/sweeps_test.py)
- [cirq-core/cirq/value/abc_alt.py](cirq-core/cirq/value/abc_alt.py)
- [cirq-core/cirq/value/classical_data.py](cirq-core/cirq/value/classical_data.py)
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
- [cirq-google/cirq_google/api/v1/programs_test.py](cirq-google/cirq_google/api/v1/programs_test.py)
- [cirq-google/cirq_google/engine/validating_sampler.py](cirq-google/cirq_google/engine/validating_sampler.py)
- [cirq-google/cirq_google/engine/validating_sampler_test.py](cirq-google/cirq_google/engine/validating_sampler_test.py)
- [cirq-google/cirq_google/ops/fsim_gate_family.py](cirq-google/cirq_google/ops/fsim_gate_family.py)

</details>



This page details how Cirq manages parameterized quantum circuits, defines parameter sweeps for variational algorithms, and structures measurement outcomes using the `Result` and `ResultDict` classes.

## Parameterization and Resolution

Cirq uses `sympy` symbols to represent parameters within a circuit. A parameter is a placeholder value that is not determined until the circuit is executed or simulated [cirq-core/cirq/study/resolver.py:61-65]().

### ParamResolver
The `ParamResolver` class is the core entity responsible for mapping these symbols to concrete numeric values [cirq-core/cirq/study/resolver.py:60-61](). It maintains a `param_dict` which maps parameter keys (strings or `sympy.Symbol` objects) to assigned values [cirq-core/cirq/study/resolver.py:69-72]().

Key behaviors of `ParamResolver`:
*   **Recursive Evaluation**: It can resolve complex `sympy` expressions by substituting symbols recursively until a numeric value is reached [cirq-core/cirq/study/resolver.py:108-132]().
*   **Performance Optimization**: For high-performance simulation, it is recommended to flatten formulas beforehand to avoid the overhead of `sympy` resolution [cirq-core/cirq/study/resolver.py:122-125]().
*   **Hashability**: `ParamResolver` objects are hashable, provided their internal dictionary is not mutated [cirq-core/cirq/study/resolver.py:67-68]().

### Data Flow: Resolution
The following diagram illustrates how a `Sampler` uses a `ParamResolver` to transform a parameterized `AbstractCircuit` into executable operations.

**Parameter Resolution Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Circuit["cirq.AbstractCircuit"]
        Resolver["cirq.ParamResolver"]
    end

    subgraph "Resolution Logic (cirq.ParamResolver.value_of)"
        SympyExpr["sympy.Expr"]
        ValueLookup{"In param_dict?"}
        NumericVal["Numeric Value"]
    end

    Circuit --> |"contains"| SympyExpr
    Resolver --> |"provides"| ValueLookup
    SympyExpr --> ValueLookup
    ValueLookup -- "Yes" --> NumericVal
    ValueLookup -- "No" --> SympyExpr
    
    NumericVal --> |"used by"| Sampler["cirq.Sampler.run"]
```
Sources: [cirq-core/cirq/study/resolver.py:108-162](), [cirq-core/cirq/work/sampler.py:43-68]()

---

## Parameter Sweeps

A `Sweep` represents an iterator over multiple `ParamResolver` instances. This is essential for variational algorithms (like QAOA or VQE) where the same circuit is run across a grid or sequence of parameters [cirq-core/cirq/study/sweeps.py:46-53]().

### Sweep Types
Cirq provides several built-in sweep types in `cirq.study.sweeps`:

| Class | Description | Implementation |
| :--- | :--- | :--- |
| `Linspace` | Linearly spaced values between a start and end point. | [cirq-core/cirq/study/sweeps.py:441-442]() |
| `Points` | An explicit list of values for a specific symbol. | [cirq-core/cirq/study/sweeps.py:531-532]() |
| `Product` | Cartesian product of two or more sweeps (all combinations). | [cirq-core/cirq/study/sweeps.py:203-210]() |
| `Zip` | Combines sweeps by iterating through them in parallel. | [cirq-core/cirq/study/sweeps.py:314-319]() |
| `ListSweep` | An explicit list of `ParamResolver` objects. | [cirq-core/cirq/study/sweeps.py:660-661]() |

### Sweep Composition
Sweeps support algebraic operators for composition:
*   **Multiplication (`*`)**: Creates a `Product` sweep [cirq-core/cirq/study/sweeps.py:67-79]().
*   **Addition (`+`)**: Creates a `Zip` sweep [cirq-core/cirq/study/sweeps.py:81-93]().

**Code Entity Space: Sweep Hierachy**
```mermaid
classDiagram
    class Sweep {
        <<abstract>>
        +keys: List
        +param_tuples() Iterator
    }
    class Product {
        +factors: List[Sweep]
    }
    class Zip {
        +sweeps: List[Sweep]
    }
    class Linspace {
        +key: TParamKey
        +start: float
        +end: float
        +length: int
    }
    Sweep <|-- Product
    Sweep <|-- Zip
    Sweep <|-- Linspace
    Sweep <|-- Points
    Sweep <|-- ListSweep
```
Sources: [cirq-core/cirq/study/sweeps.py:46-93](), [cirq-core/cirq/study/sweeps.py:203-210](), [cirq-core/cirq/study/sweeps.py:314-319]()

---

## Results and Data Analysis

When a circuit is executed via `Sampler.run` or `Sampler.run_sweep`, the output is returned as a `Result` (for single runs) or a sequence of `Result` objects [cirq-core/cirq/work/sampler.py:43-70]().

### Result and ResultDict
The `Result` class is an abstract interface for measurement outcomes, while `ResultDict` is the standard concrete implementation [cirq-core/cirq/study/result.py:88-128]().

Key properties of a `Result`:
*   **`params`**: The `ParamResolver` used for that specific run [cirq-core/cirq/study/result.py:91-94]().
*   **`measurements`**: A mapping from measurement keys to a 2D NumPy array (shape: `[repetitions, qubits]`) [cirq-core/cirq/study/result.py:98-104]().
*   **`records`**: A mapping to a 3D NumPy array (shape: `[repetitions, instances, qubits]`), supporting circuits where the same key is measured multiple times [cirq-core/cirq/study/result.py:108-115]().
*   **`data`**: A `pandas.DataFrame` representation where rows are repetitions and columns are measurement keys [cirq-core/cirq/study/result.py:119-127]().

### Data Analysis Utilities
`Result` provides methods to aggregate and analyze outcomes:
*   **`histogram(key, fold_func)`**: Counts occurrences of bitstrings for a specific key [cirq-core/cirq/study/result.py:228-245]().
*   **`multi_measurement_histogram(keys)`**: Tensors multiple measurement results together to count combined outcomes [cirq-core/cirq/study/result.py:157-182]().

### Result Data Structure Comparison
| Feature | `measurements` | `records` | `data` |
| :--- | :--- | :--- | :--- |
| **Type** | `Mapping[str, np.ndarray]` | `Mapping[str, np.ndarray]` | `pandas.DataFrame` |
| **Dimensions** | 2D (Reps x Qubits) | 3D (Reps x Instances x Qubits) | 2D (Reps x Keys) |
| **Values** | Raw Bits | Raw Bits | Big-Endian Integers |

Sources: [cirq-core/cirq/study/result.py:88-150](), [cirq-core/cirq/study/result.py:157-182]()

---

## Sampler Interface

The `Sampler` class is the high-level abstraction for anything that can execute a circuit (simulators or hardware) [cirq-core/cirq/work/sampler.py:40-41]().

### Key Methods
*   **`run()`**: Executes a circuit once with a single `ParamResolver` [cirq-core/cirq/work/sampler.py:43-69]().
*   **`run_sweep()`**: Executes a circuit for every `ParamResolver` in a `Sweep` [cirq-core/cirq/work/sampler.py:182-184]().
*   **`sample()`**: A convenience method that returns a single `pandas.DataFrame` containing all sweep parameters and measurement results flattened together [cirq-core/cirq/work/sampler.py:94-118]().
*   **`run_batch()`**: Allows running multiple different circuits with different sweeps in a single call, optimizing communication with hardware backends [cirq-core/cirq/work/sampler.py:195-204]().

Sources: [cirq-core/cirq/work/sampler.py:40-216]()

---


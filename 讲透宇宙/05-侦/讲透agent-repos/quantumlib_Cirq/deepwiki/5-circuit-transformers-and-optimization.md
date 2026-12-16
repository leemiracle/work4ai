<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 5 Circuit Transformers and Optimization · fetched 2026-11-19 -->

# Circuit Transformers and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/transformers/_connected_component.py](cirq-core/cirq/transformers/_connected_component.py)
- [cirq-core/cirq/transformers/_connected_component_test.py](cirq-core/cirq/transformers/_connected_component_test.py)
- [cirq-core/cirq/transformers/align.py](cirq-core/cirq/transformers/align.py)
- [cirq-core/cirq/transformers/align_test.py](cirq-core/cirq/transformers/align_test.py)
- [cirq-core/cirq/transformers/drop_negligible_operations.py](cirq-core/cirq/transformers/drop_negligible_operations.py)
- [cirq-core/cirq/transformers/drop_negligible_operations_test.py](cirq-core/cirq/transformers/drop_negligible_operations_test.py)
- [cirq-core/cirq/transformers/merge_single_qubit_gates.py](cirq-core/cirq/transformers/merge_single_qubit_gates.py)
- [cirq-core/cirq/transformers/merge_single_qubit_gates_test.py](cirq-core/cirq/transformers/merge_single_qubit_gates_test.py)
- [cirq-core/cirq/transformers/optimize_for_target_gateset.py](cirq-core/cirq/transformers/optimize_for_target_gateset.py)
- [cirq-core/cirq/transformers/optimize_for_target_gateset_test.py](cirq-core/cirq/transformers/optimize_for_target_gateset_test.py)
- [cirq-core/cirq/transformers/stratify.py](cirq-core/cirq/transformers/stratify.py)
- [cirq-core/cirq/transformers/stratify_test.py](cirq-core/cirq/transformers/stratify_test.py)
- [cirq-core/cirq/transformers/synchronize_terminal_measurements.py](cirq-core/cirq/transformers/synchronize_terminal_measurements.py)
- [cirq-core/cirq/transformers/synchronize_terminal_measurements_test.py](cirq-core/cirq/transformers/synchronize_terminal_measurements_test.py)
- [cirq-core/cirq/transformers/tag_transformers.py](cirq-core/cirq/transformers/tag_transformers.py)
- [cirq-core/cirq/transformers/tag_transformers_test.py](cirq-core/cirq/transformers/tag_transformers_test.py)
- [cirq-core/cirq/transformers/target_gatesets/__init__.py](cirq-core/cirq/transformers/target_gatesets/__init__.py)
- [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py](cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py)
- [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset_test.py](cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset_test.py)
- [cirq-core/cirq/transformers/transformer_api.py](cirq-core/cirq/transformers/transformer_api.py)
- [cirq-core/cirq/transformers/transformer_api_test.py](cirq-core/cirq/transformers/transformer_api_test.py)
- [cirq-core/cirq/transformers/transformer_primitives.py](cirq-core/cirq/transformers/transformer_primitives.py)
- [cirq-core/cirq/transformers/transformer_primitives_test.py](cirq-core/cirq/transformers/transformer_primitives_test.py)

</details>



Cirq provides a robust system for manipulating quantum circuits through a unified transformer API. This system allows for high-level circuit optimizations, mapping to hardware-specific gate sets, and topological rearrangements while maintaining a consistent interface for logging and recursive sub-circuit processing.

### Transformer Infrastructure

The core of Cirq's transformation system is built around the `cirq.TRANSFORMER` protocol and the `TransformerContext` [cirq-core/cirq/transformers/transformer_api.py:15-100](). Transformers are functions decorated with `@transformer_api.transformer` that take an `AbstractCircuit` and return a modified `Circuit` [cirq-core/cirq/transformers/transformer_api.py:41-45]().

#### Key Components:
- **TransformerContext**: Stores configuration for transformations, such as `tags_to_ignore` (to prevent modification of specific operations) and the `deep` flag (to determine if transformations should recurse into `CircuitOperation` sub-circuits) [cirq-core/cirq/transformers/transformer_api.py:29-100]().
- **TransformerLogger**: Provides a standardized way to record the state of a circuit before and after each transformation stage, supporting nested logs for hierarchical optimizations [cirq-core/cirq/transformers/transformer_api.py:80-151]().
- **Transformer Primitives**: Low-level utilities like `map_moments`, `map_operations`, and `merge_moments` that handle the boilerplate of iterating through circuits and rebuilding them while preserving structure [cirq-core/cirq/transformers/transformer_primitives.py:89-175]().

#### Transformation Flow
The following diagram illustrates how a circuit moves through the transformer API infrastructure:

**Circuit Transformation Pipeline**
```mermaid
graph TD
    Input["cirq.AbstractCircuit"] --> Context["cirq.TransformerContext"]
    Context --> Decorator["@transformer_api.transformer"]
    subgraph "Transformer Logic"
        Decorator --> Logger["cirq.TransformerLogger"]
        Logger --> Primitive["transformer_primitives.map_operations"]
        Primitive --> Logic["Custom Rewrite Logic"]
    end
    Logic --> Output["cirq.Circuit"]
    
    style Input stroke-dasharray: 5 5
    style Output stroke-width: 2px
```
Sources: [cirq-core/cirq/transformers/transformer_api.py:15-151](), [cirq-core/cirq/transformers/transformer_primitives.py:89-175]()

---

### Common Optimization Passes

Cirq includes several built-in transformers for standard circuit cleanup and optimization:

| Transformer | Purpose | File Reference |
| :--- | :--- | :--- |
| `merge_single_qubit_gates_to_phxz` | Consolidates adjacent single-qubit rotations into a single `PhasedXZGate`. | [cirq-core/cirq/transformers/merge_single_qubit_gates.py:78-111]() |
| `drop_negligible_operations` | Removes gates with a `trace_distance_bound` below a specified tolerance (`atol`). | [cirq-core/cirq/transformers/drop_negligible_operations.py:29-63]() |
| `align_left` / `align_right` | Shifts operations as far as possible to the start or end of the circuit to minimize depth or manage idle time. | [cirq-core/cirq/transformers/align.py:30-84]() |
| `stratified_circuit` | Rearranges operations so that only specific categories of gates (e.g., all `CZ` gates) appear in the same moments. | [cirq-core/cirq/transformers/stratify.py:42-96]() |

**Entity Association: Optimization Classes**
```mermaid
graph LR
    subgraph "Code Entities"
        MSQG["merge_single_qubit_gates.py"]
        DNO["drop_negligible_operations.py"]
        STRAT["stratify.py"]
        ALIGN["align.py"]
    end

    subgraph "Optimization Categories"
        GateMerging["Gate Merging"] --- MSQG
        Cleanup["Circuit Cleanup"] --- DNO
        MomentStructure["Moment Stratification"] --- STRAT
        Timing["Gate Alignment"] --- ALIGN
    end
```
Sources: [cirq-core/cirq/transformers/merge_single_qubit_gates.py:15-111](), [cirq-core/cirq/transformers/stratify.py:15-45](), [cirq-core/cirq/transformers/align.py:15-30]()

---

### Target Gateset Compilation

The `CompilationTargetGateset` class defines the interface for compiling arbitrary circuits into hardware-native gate sets [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:78-112](). 

A gateset implementation must provide:
1. **num_qubits**: The maximum width of supported gates [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:117-120]().
2. **decompose_to_target_gateset**: Logic to rewrite a non-native operation into native gates [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:122-132]().
3. **preprocess_transformers**: A list of optimizations (like `merge_k_qubit_unitaries`) to run before decomposition [cirq-core/cirq/transformers/target_gatesets/compilation_target_gateset.py:159-165]().

For details on the specific mathematical techniques used during compilation, see [Analytical Decompositions](#5.1).

---

### Routing and Placement

When targeting physical hardware with limited connectivity, Cirq uses routing transformers to insert `SWAP` gates or use bridge operations. This process involves:
- **Qubit Placement**: Mapping logical qubits to physical `GridQubit` locations.
- **Routing**: Using algorithms like `RouteCQC` to ensure all two-qubit operations satisfy the device topology.

For details, see [Circuit Routing and Qubit Placement](#5.2).

---

### Child Pages
* [Analytical Decompositions](#5.1) — Exact mathematical gate synthesis and Shannon decompositions.
* [Circuit Routing and Qubit Placement](#5.2) — Mapping logical circuits to physical hardware topologies.

---


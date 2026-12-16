<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 4 Decomposition Rules and Compiler Setups · fetched 2026-11-22 -->

# Decomposition Rules and Compiler Setups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/ops/_shortcuts.py](projectq/ops/_shortcuts.py)
- [projectq/setups/__init__.py](projectq/setups/__init__.py)
- [projectq/setups/decompositions/cnot2cz.py](projectq/setups/decompositions/cnot2cz.py)
- [projectq/setups/decompositions/cnot2cz_test.py](projectq/setups/decompositions/cnot2cz_test.py)
- [projectq/setups/grid.py](projectq/setups/grid.py)
- [projectq/setups/grid_test.py](projectq/setups/grid_test.py)
- [projectq/setups/linear.py](projectq/setups/linear.py)
- [projectq/setups/linear_test.py](projectq/setups/linear_test.py)
- [projectq/setups/restrictedgateset.py](projectq/setups/restrictedgateset.py)
- [projectq/setups/restrictedgateset_test.py](projectq/setups/restrictedgateset_test.py)

</details>



The `projectq.setups` package provides a collection of pre-configured compiler setups, hardware architecture configurations, and a comprehensive library of gate decomposition rules [projectq/setups/__init__.py:15](). These modules enable the `MainEngine` and `AutoReplacer` compiler engines to translate high-level quantum algorithms and arbitrary gate operations into physically realizable gate sets and connectivity constraints.

This is a parent page providing a high-level overview of the setup and decomposition framework. For detailed technical implementations and specific rule mechanics, refer to the child pages:
- [Setup Modules (default, linear, grid, restrictedgateset, hardware setups)](#4.1)
- [Single-Qubit and Rotation Decompositions](#4.2)
- [Multi-Qubit and Algorithmic Decompositions](#4.3)

---

## 4.1. Setup Modules and Architecture Constraints

Setup modules define standard compiler pipelines (`engine_list`) tailored for specific simulation targets or physical quantum hardware topologies. They configure components such as `AutoReplacer`, `InstructionFilter`, and hardware-specific mappers like `LinearMapper` and `GridMapper`.

For example, `projectq.setups.restrictedgateset` constructs an engine list restricting allowed one-qubit and two-qubit gates, utilizing decomposition rules to rewrite unsupported instructions [projectq/setups/restrictedgateset.py:14-20](). Similarly, `projectq.setups.linear` and `projectq.setups.grid` append topology-aware mapping engines to route qubits via `Swap` operations [projectq/setups/linear.py:14-21](), [projectq/setups/grid.py:14-21]().

Diagram: Setup Engine Pipeline Architecture
```mermaid
graph TD
    MainEngine["MainEngine"] --> AutoReplacer["AutoReplacer"]
    AutoReplacer --> InstructionFilter["InstructionFilter"]
    InstructionFilter --> Mapper["LinearMapper / GridMapper"]
    Mapper --> Backend["Hardware / Simulator Backend"]
    
    sub-topic-4.1["For details, see Setup Modules (4.1)"]
```
Sources: [projectq/setups/restrictedgateset.py:17-33](), [projectq/setups/grid.py:17-25](), [projectq/setups/linear.py:17-24]()

For details, see [Setup Modules (default, linear, grid, restrictedgateset, hardware setups)](#4.1).

---

## 4.2. Single-Qubit and Rotation Decompositions

Single-qubit operations and arbitrary rotations often need to be broken down into native hardware gate sets, such as $R_z$ and $R_y$ or $R_x$ rotations. ProjectQ provides specialized decomposition rules that convert arbitrary single-qubit unitaries and parameterised gates into sequences of elementary rotations.

These rules interact with the `DecompositionRuleSet` to match commands based on gate type and parameter thresholds, replacing them with hardware-supported equivalents during compilation passes.

Diagram: Single-Qubit Decomposition Workflow
```mermaid
graph LR
    InputOp["Arb1QubitGate"] --> RuleMatch["DecompositionRuleSet"]
    RuleMatch --> RzRy["Rz / Ry Decompositions"]
    RzRy --> NativeOps["Native Hardware Gates"]

    sub-topic-4.2["For details, see Single-Qubit and Rotation Decompositions (4.2)"]
```
Sources: [projectq/setups/restrictedgateset.py:100-100]()

For details, see [Single-Qubit and Rotation Decompositions](#4.2).

---

## 4.3. Multi-Qubit and Algorithmic Decompositions

Complex multi-qubit gates, quantum arithmetic blocks, and algorithmic primitives (such as the Quantum Fourier Transform or time evolution operators) require extensive decomposition into two-qubit entangling gates like `CNOT` or `CZ`, combined with single-qubit rotations.

The decomposition library supplies rules for translating higher-level constructs—including `Toffoli`, `Swap`, `QFT`, and time evolution—into primitive instruction sets compatible with restricted backends.

Diagram: Multi-Qubit and Algorithmic Expansion
```mermaid
graph TD
    ComplexGate["QFT / TimeEvolution / Toffoli"] --> RuleLookup["AutoReplacer & RuleSet"]
    RuleLookup --> ElementaryGates["CNOT / CZ / Rz / H"]
    ElementaryGates --> BackendExecution["Target Backend"]

    sub-topic-4.3["For details, see Multi-Qubit and Algorithmic Decompositions (4.3)"]
```
Sources: [projectq/setups/restrictedgateset.py:100-100](), [projectq/setups/decompositions/cnot2cz.py:15-37]()

For details, see [Multi-Qubit and Algorithmic Decompositions](#4.3).

---


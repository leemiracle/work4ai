<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 3 Compiler Engine Pipeline · fetched 2026-11-22 -->

# Compiler Engine Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/cengines/__init__.py](projectq/cengines/__init__.py)
- [projectq/cengines/_main.py](projectq/cengines/_main.py)
- [projectq/cengines/_main_test.py](projectq/cengines/_main_test.py)
- [projectq/cengines/_withflushing_test.py](projectq/cengines/_withflushing_test.py)
- [projectq/meta/_util.py](projectq/meta/_util.py)
- [projectq/meta/_util_test.py](projectq/meta/_util_test.py)

</details>



The compiler engine pipeline in ProjectQ is responsible for transforming quantum circuits from high-level eDSL expressions into optimized, hardware-compatible instruction sets. Quantum operations flow as `Command` objects through a singly-linked list of compiler engines, starting from the `MainEngine` and terminating at a target backend (such as a simulator or hardware interface) [projectq/cengines/_main.py:53-69](), [projectq/meta/_util.py:18-37](). 

This parent page provides a high-level architectural overview of the pipeline components. For in-depth technical details, refer to the individual child pages linked below.

```mermaid
graph TD
  MainEngine["MainEngine"] --> EngineList["BasicEngine Linked List"]
  EngineList --> AutoReplacer["AutoReplacer"]
  AutoReplacer --> LocalOptimizer["LocalOptimizer"]
  LocalOptimizer --> Backend["Simulator / Backend"]
  
  subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [projectq/cengines/_main.py:53-69](), [projectq/meta/_util.py:18-37]()*

---

## 3.1. MainEngine and BasicEngine

The entry point of the compilation pipeline is `MainEngine`, which inherits from `BasicEngine` and manages qubit allocation, measurement result caching, global engine settings, and pipeline flushing [projectq/cengines/_main.py:53-70](). Compiler engines are organized as a singly-linked list where each engine references the next via its `next_engine` attribute [projectq/meta/_util.py:18-37](). 

`MainEngine` tracks active qubits using weak references and provides facilities for inserting or dropping engines dynamically at runtime using utility functions like `insert_engine` and `drop_engine_after` [projectq/cengines/_main.py:60-68](), [projectq/meta/_util.py:18-55]().

For detailed mechanics on engine linked lists, qubit allocation, measurement tracking, flushing, error handling, and dynamic insertion, see [MainEngine and BasicEngine](#3.1).

*Sources: [projectq/cengines/_main.py:53-169](), [projectq/meta/_util.py:18-55]()*

---

## 3.2. Optimization and Command Rewriting Engines

Optimization and rewriting engines inspect streams of `Command` objects to eliminate redundancies, commute gates, or adjust instruction modifiers. Key components include `LocalOptimizer` (which caches and optimizes gates locally within a sliding window), `CommandModifier` (which modifies gate controls or tags), `SwapAndCNOTFlipper` (which optimizes CNOT orientations and swap sequences), and `TagRemover` [projectq/cengines/__init__.py:19-38]().

```mermaid
graph TD
  IncomingCmd["Command Stream"] --> LocalOptimizer["LocalOptimizer (projectq.cengines.LocalOptimizer)"]
  LocalOptimizer --> CommandModifier["CommandModifier (projectq.cengines.CommandModifier)"]
  CommandModifier --> SwapAndCNOTFlipper["SwapAndCNOTFlipper (projectq.cengines.SwapAndCNOTFlipper)"]
  SwapAndCNOTFlipper --> OutgoingCmd["Optimized Command Stream"]
```
*Sources: [projectq/cengines/__init__.py:19-38]()*, [projectq/cengines/_main_test.py:107-109]()

For details on local optimization caching strategies, command rewriting rules, and test engines, see [Optimization and Command Rewriting Engines](#3.2).

*Sources: [projectq/cengines/__init__.py:19-38](), [projectq/cengines/_main_test.py:107-109]()*

---

## 3.3. Decomposition Replacer Engine

The decomposition replacer subsystem translates high-level gates into native hardware instruction sets using rule-based replacement. `AutoReplacer` matches incoming gates against a `DecompositionRuleSet` containing individual `DecompositionRule` objects [projectq/cengines/__init__.py:30-35](). It coordinates with `InstructionFilter` instances to decide whether a given gate should be decomposed or passed through unmodified.

For details on `AutoReplacer`, decomposition rule matching, rule sets, and instruction filtering mechanics, see [Decomposition Replacer Engine](#3.3).

*Sources: [projectq/cengines/__init__.py:30-35]()*

---

## 3.4. Qubit Mappers

Qubit mappers bridge logical qubit indices to physical hardware layout constraints. Engines such as `LinearMapper`, `GridMapper` (`_twodmapper`), `ManualMapper`, and hardware-specific mappers like `IBM5QubitMapper` insert `SWAP` networks to satisfy physical connectivity graphs [projectq/cengines/__init__.py:21-28](). The base class `BasicMapperEngine` defines the shared interface for tracking `current_mapping` and route calculation [projectq/cengines/__init__.py:21]().

For details on mapping algorithms, swap insertion strategies, and hardware topology constraints, see [Qubit Mappers](#3.4).

*Sources: [projectq/cengines/__init__.py:21-28]()*

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/images/braket_notation.svg](docs/images/braket_notation.svg)
- [docs/index.rst](docs/index.rst)
- [docs/package_description.py](docs/package_description.py)
- [docs/projectq.rst](docs/projectq.rst)
- [examples/README.rst](examples/README.rst)
- [examples/compiler_tutorial.ipynb](examples/compiler_tutorial.ipynb)
- [examples/mapper_tutorial.ipynb](examples/mapper_tutorial.ipynb)
- [examples/teleport_circuit.py](examples/teleport_circuit.py)
- [projectq/__init__.py](projectq/__init__.py)
- [projectq/ops/_command.py](projectq/ops/_command.py)

</details>



ProjectQ is an open-source software framework for quantum computing designed to facilitate inventing, implementing, testing, debugging, and running quantum algorithms `[README.rst:23-28]`, `[docs/index.rst:6-8]`. It combines an intuitive embedded domain-specific language (eDSL) in Python with a modular, highly extensible compilation framework and high-performance simulation and hardware execution backends `[README.rst:23-38]`, `[docs/index.rst:10-15]`.

For detailed instructions on installation, requirements, and running your first program, see [Getting Started & Installation](#1.1). For a comprehensive tour of provided code examples, Jupyter notebooks, and tutorials, see [Examples and Tutorials](#1.2).

## High-Level Architecture

ProjectQ's architecture is structured around three primary components: an eDSL that translates Python statements into quantum operations (`projectq.ops`), a compiler engine pipeline that transforms and optimizes these operations (`projectq.cengines`), and terminal backends that simulate, count resources, or execute the circuits on physical hardware (`projectq.backends`) `[README.rst:25-38]`, `[docs/projectq.rst:11-22]`.

```mermaid
graph TD
  UserCode["User Python Script / eDSL"] --> CommandClass["projectq.ops.Command"]
  CommandClass --> Engine["projectq.MainEngine"]
  Engine --> CompilerPipeline["projectq.cengines (AutoReplacer, LocalOptimizer, Mappers)"]
  CompilerPipeline --> BackendTarget["projectq.backends (Simulator, ResourceCounter, IBMBackend)"]
```
*Sources: [README.rst:23-38]*, `[docs/projectq.rst:11-22]*

### Embedded Domain-Specific Language (eDSL)
The eDSL allows users to write quantum programs using standard Python syntax that closely mirrors mathematical notation `[README.rst:62-76]`. The `|` operator (Python's `__or__` magic method) binds gate operations on the left-hand side to target qubits or quantum registers on the right-hand side, producing a `Command` object that is automatically routed into the compilation engine chain `[projectq/ops/_command.py:20-37]`.

### Compiler Engine Pipeline
When quantum operations are invoked, they pass through a linear linked list of compiler engines derived from `BasicEngine` and managed by `MainEngine` `[examples/compiler_tutorial.ipynb:158-160]`. Each engine in the pipeline can inspect, modify, filter, decompose, or reroute `Command` objects before forwarding them to the next engine or final backend `[examples/mapper_tutorial.ipynb:14-18]`.

```mermaid
graph LR
  Cmd["projectq.ops.Command"] --> Apply["projectq.ops.apply_command"]
  Apply --> MainEng["projectq.MainEngine"]
  MainEng --> EngineList["projectq.cengines.BasicEngine Pipeline"]
  EngineList --> Backend["projectq.backends._sim._simulator.Simulator"]
```
*Sources: [projectq/ops/_command.py:58-69]*, `[examples/compiler_tutorial.ipynb:158-160]*, `[examples/README.rst:12-16]*

### Backends
At the terminal end of the compiler pipeline lies a backend, which processes the fully compiled command stream. ProjectQ supports multiple backend categories:
* **Simulators**: High-performance Python/C++ state-vector simulators, classical reversible simulators, and unitary matrix accumulators `[README.rst:32]`, `[examples/README.rst:12-16]`.
* **Resource Counters**: Analyzers that count gate types and circuit widths under specific hardware connectivity restrictions `[README.rst:37]`, `[examples/compiler_tutorial.ipynb:30]`.
* **Cloud Hardware Interfaces**: Native connectors for IBM Quantum Experience, AQT ion trap devices, AWS Braket, and Azure Quantum `[README.rst:30]`.

Sources: `[README.rst:23-38]`, `[docs/index.rst:6-16]`, `[projectq/ops/_command.py:20-69]`, `[examples/README.rst:12-16]`, `[examples/compiler_tutorial.ipynb:158-160]`

---

## Child Pages

- [Getting Started & Installation](#1.1) — Details on installing via pip, compiling the C++ extension versus pure-Python builds, handling optional requirements, and executing your first quantum program.
- [Examples and Tutorials](#1.2) — Walkthroughs of notebooks and scripts covering teleportation, Shor's algorithm, Grover search, VQE, compiler setups, mapper tutorials, and hardware execution.

---


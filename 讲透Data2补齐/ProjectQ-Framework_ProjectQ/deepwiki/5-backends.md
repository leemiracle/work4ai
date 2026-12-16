<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 5 Backends · fetched 2026-11-22 -->

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unitary_simulator.py](examples/unitary_simulator.py)
- [projectq/backends/__init__.py](projectq/backends/__init__.py)
- [projectq/backends/_unitary.py](projectq/backends/_unitary.py)
- [projectq/backends/_unitary_test.py](projectq/backends/_unitary_test.py)

</details>



The purpose of this page is to provide a high-level overview of the backend infrastructure in ProjectQ. Backends represent the termination point of the compiler engine pipeline [projectq/backends/__init__.py:14-30](). They receive fully optimized and decomposed quantum commands from the compiler engine chain and execute them, which may involve local state-vector simulation, resource estimation, circuit visualization, or translation and submission to external cloud-hosted quantum hardware.

For detailed technical descriptions, implementation internals, and advanced usage of specific backend categories, refer to the child pages:
- [Simulator Backends](#5.1) — Overview of state-vector, classical, and unitary simulators.
- [Analysis and Visualization Backends](#5.2) — ResourceCounter, CommandPrinter, LaTeX/Matplotlib circuit drawers, and histogram library.
- [Cloud Hardware Backends](#5.3) — Overview of hardware backends and shared utilities for job submission.

Sources: `projectq/backends/__init__.py:14-30`

---

```mermaid
graph TD
    MainEngine["MainEngine"] --> Pipeline["Compiler Engine Chain"]
    Pipeline --> Backends["projectq.backends"]
    
    Backends --> Simulators["Simulator Backends"]
    Backends --> Analysis["Analysis and Visualization"]
    Backends --> Hardware["Cloud Hardware Backends"]
    
    Simulators --> Simulator["Simulator / ClassicalSimulator / UnitarySimulator"]
    Analysis --> ResourceCounter["ResourceCounter / CommandPrinter / CircuitDrawer"]
    Hardware --> Cloud["IBMBackend / IonQBackend / AQTBackend / AWSBraketBackend / AzureQuantumBackend"]
```
*Figure 1: Architectural relationship between the main compilation pipeline and the `projectq.backends` modules.*

Sources: `projectq/backends/__init__.py:31-41`

---

## 5.1. Simulator Backends

Simulator backends execute quantum circuits locally within Python or via high-performance C++ extensions. ProjectQ provides state-vector simulation, classical reversibility simulation, and unitary matrix accumulation. 

For detailed information on the simulator engine API, fallback mechanisms, C++ SIMD kernels, and unitary simulation algorithms, see [Simulator Backends](#5.1).

Sources: `projectq/backends/_sim.py:1-50`, `projectq/backends/_unitary.py:64-101`

---

## 5.2. Analysis and Visualization Backends

Analysis and visualization backends inspect, count, print, or draw quantum circuits without executing them on physical hardware. These engines allow developers to audit circuit structure, gate counts, and circuit width at any point during compilation.

For detailed documentation on resource counting, command printing, text-based and Matplotlib/LaTeX circuit drawers, and result histograms, see [Analysis and Visualization Backends](#5.2).

Sources: `projectq/backends/_printer.py:1-40`, `projectq/backends/_resource.py:1-50`, `projectq/backends/_circuits.py:1-50`

---

## 5.3. Cloud Hardware Backends

Cloud hardware backends translate ProjectQ intermediate representations into vendor-specific job payloads (such as OpenQASM or JSON schemas), handle authentication, submit jobs to remote quantum hardware or simulators, poll for completion, and return measurement statistics.

For detailed information regarding IBM Quantum, IonQ, AQT, AWS Braket, and Azure Quantum integrations, client sessions, and exception handling, see [Cloud Hardware Backends](#5.3).

Sources: `projectq/backends/_ibm.py:1-50`, `projectq/backends/_ionq.py:1-50`, `projectq/backends/_awsbraket.py:1-50`, `projectq/backends/_azure.py:1-50`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 6 Libraries (projectq.libs) · fetched 2026-11-22 -->

# Libraries (projectq.libs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/libs/__init__.py](projectq/libs/__init__.py)

</details>



The `projectq.libs` package provides add-on libraries that extend the core capabilities of the ProjectQ framework [projectq/libs/__init__.py:15](). These libraries offer higher-level functionality such as quantum arithmetic circuits, logic synthesis integrations via RevKit, and utilities for data visualization and histogram plotting. 

As a parent page, this section outlines the architecture of these extension libraries at a high level. For detailed technical specifications, gate definitions, and algorithm implementations, refer to the designated child pages.

```mermaid
graph TD
    A["MainEngine"] --> B["projectq.libs"]
    B --> C["Quantum Math Library (#6.1)"]
    B --> D["RevKit Integration (#6.2)"]
    B --> E["Histogram Plotting Utilities"]
    
    C --> C1["AddConstant"]
    C --> C2["MultiplyByConstantModN"]
    
    D --> D1["ControlFunctionOracle"]
    D --> D2["PhaseOracle"]
    D --> D3["PermutationOracle"]
```
*Sources: [projectq/libs/__init__.py:1-15]()*

---

## Quantum Math Library

The quantum math library offers a suite of high-level arithmetic gates and circuits designed to operate directly on quantum registers (`Qureg`). These components enable complex arithmetic logic—such as modular multiplication, additions, and subtractions—to be embedded natively into quantum circuits through standard decomposition rules and meta-instructions.

Rather than implementing low-level gate networks manually, users can leverage arithmetic gates that automatically decompose into primitive operations compatible with target compiler engines and backends. For comprehensive documentation on specific math gates, arithmetic circuits, and their default decomposition rules, see [Quantum Math Library](#6.1).

Sources: [projectq/libs/__init__.py:15]()

---

## RevKit Integration

The RevKit integration library bridges ProjectQ with RevKit, a widely used toolkit for reversible logic synthesis. This module provides specialized oracle classes—including `ControlFunctionOracle`, `PhaseOracle`, and `PermutationOracle`—which allow complex Boolean functions and permutations to be synthesized and injected into quantum circuits as unitary operations or phase oracles.

These utilities facilitate the automatic generation of optimized quantum circuits for custom truth tables and logic functions. For details on oracle construction, mapping strategies, and RevKit-specific utilities, see [RevKit Integration](#6.2).

Sources: [projectq/libs/__init__.py:15]()

---

## Histogram Plotting and Visualization

In addition to arithmetic and synthesis tools, `projectq.libs` supports data visualization workflows. By interfacing with execution results (such as measurement counts and probability distributions from simulators or hardware backends), these utilities assist in generating histograms and graphical representations of quantum states.

These plotting helpers work alongside analysis backends to parse simulation outcomes and render execution statistics, providing quick feedback loops during algorithm development and debugging.

Sources: [projectq/libs/__init__.py:15]()

---


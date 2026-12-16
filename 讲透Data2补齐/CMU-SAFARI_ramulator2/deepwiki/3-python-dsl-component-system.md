<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 3 Python DSL & Component System · fetched 2026-11-22 -->

# Python DSL & Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/codegen.py](python/ramulator/codegen.py)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)
- [python/ramulator/export.py](python/ramulator/export.py)
- [python/ramulator/param.py](python/ramulator/param.py)

</details>



## Purpose and Scope

Ramulator 2.1 introduces a Python-first architecture where the entire simulation hierarchy and DRAM protocol specifications are defined in Python. This Domain Specific Language (DSL) replaces static C++ configurations with a dynamic, programmable environment for building memory systems. 

This page provides a high-level overview of how Python components map to C++ implementations and how DRAM standards are transpiled into optimized C++ code. For detailed coverage of individual topics, see:
- [Component & Param System](#3.1) — Details on the `Component` base class and parameter serialization.
- [DRAM DSL & Code Generation](#3.2) — Mechanics of the `DRAMStandard` DSL and `codegen.py`.
- [Config Export & CLI](#3.3) — Usage of the `ramulator` command-line interface and configuration capture.
- [C++ Interface & Factory Pattern](#3.4) — The C++ side of the component lifecycle and registration.

---

## Architecture Overview: Python-to-C++ Pipeline

Ramulator 2.1 utilizes a dual-layer approach. The **Configuration Layer** (Python) defines the structure and parameters of the simulation, while the **Execution Layer** (C++) handles the cycle-accurate simulation logic.

### Diagram: Python DSL to C++ Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSpec["User Simulation Script"]
        DRAMDef["DRAM Protocol Spec"]
    end

    subgraph "Python Entity Space (DSL)"
        Comp["class Component"]
        DRAMStd["class DRAMStandard"]
        CodeGen["codegen.py"]
    end

    subgraph "C++ Entity Space (Execution)"
        ConfigNode["class ConfigNode"]
        DRAMSpec["class DRAMSpec"]
        Factory["class Factory"]
        Impl["class Implementation"]
    end

    UserSpec -->|"instantiates"| Comp
    DRAMDef -->|"subclasses"| DRAMStd
    DRAMStd -->|"processed by"| CodeGen
    CodeGen -->|"generates"| DRAMSpec
    Comp -->|"to_config()"| ConfigNode
    ConfigNode -->|"passed to"| Factory
    Factory -->|"instantiates"| Impl
```

**Analysis:** Users write Python scripts to instantiate `Component` objects [python/ramulator/components.py:16-16](). These components are serialized via `to_config()` [python/ramulator/components.py:53-53]() into a dictionary format that the C++ `ConfigNode` consumes. Simultaneously, `DRAMStandard` definitions [python/ramulator/dram/spec.py:62-62]() are transpiled by `codegen.py` [python/ramulator/codegen.py:41-41]() into C++ `DRAMSpec` subclasses to ensure protocol-level performance.

**Sources:** [python/ramulator/components.py:16-80](), [python/ramulator/dram/spec.py:62-100](), [python/ramulator/codegen.py:1-13]()

---

## Component & Param System

The foundation of the Python DSL is the `Component` class. It uses Python descriptors to define a schema that mirrors the C++ implementation requirements.

### Diagram: Component Schema Mapping

```mermaid
classDiagram
    class Component {
        +str impl
        +to_config() dict
    }
    class Param {
        +type type
        +bool required
        +any default
    }
    class Child {
        +str config_key
    }
    class ChildList {
        +str config_key_plural
    }

    Component o-- Param : "defines schema"
    Component o-- Child : "nests"
    Component o-- ChildList : "nests many"
```

**Key Mechanisms:**
- **Typed Parameters:** The `Param` class [python/ramulator/param.py:4-4]() defines expected types (e.g., `int`, `str`) and default values.
- **Hierarchy:** `Child` [python/ramulator/param.py:28-28]() and `ChildList` [python/ramulator/param.py:41-41]() allow components to be nested, forming a tree that represents the memory system (e.g., a `MemorySystem` containing multiple `Controller` children).
- **Serialization:** The `to_config()` method [python/ramulator/components.py:53-80]() recursively traverses the component tree to produce a JSON-compatible dictionary for the C++ backend.

**Sources:** [python/ramulator/components.py:1-81](), [python/ramulator/param.py:1-51]()

For more details, see [Component & Param System](#3.1).

---

## DRAM DSL & Code Generation

Unlike generic components, DRAM standards (like DDR4 or HBM3) are defined using a specialized DSL in `DRAMStandard` [python/ramulator/dram/spec.py:62-62](). This allows researchers to define new protocols using high-level Python structures.

| DSL Entity | Purpose | Code Reference |
| :--- | :--- | :--- |
| `levels` | Defines the hierarchy (Channel, Rank, Bank, etc.) | [python/ramulator/dram/spec.py:71-71]() |
| `commands` | Lists protocol commands (ACT, RD, PRE) | [python/ramulator/dram/spec.py:72-72]() |
| `TimingConstraint` | Defines timing logic (e.g., `nRP`, `nRAS`) | [python/ramulator/dram/spec.py:29-35]() |
| `org_presets` | Standard density and geometry configurations | [python/ramulator/dram/spec.py:86-86]() |

The `codegen.py` script [python/ramulator/codegen.py:1-13]() reads these Python classes and generates C++ headers containing static enums and optimized command handlers [python/ramulator/codegen.py:41-212]().

**Sources:** [python/ramulator/dram/spec.py:1-150](), [python/ramulator/codegen.py:41-212]()

For more details, see [DRAM DSL & Code Generation](#3.2).

---

## Config Export & CLI

Ramulator 2.1 provides a unified command-line interface via `python -m ramulator`. This tool handles three primary workflows:
1. **Run:** Executes a Python simulation script directly.
2. **Codegen:** Transpiles Python DRAM specs into C++ [python/ramulator/codegen.py:10-11]().
3. **Export:** Captures a Python component tree and serializes it to YAML or JSON [python/ramulator/export.py:7-12]().

The `capture_config` mechanism [python/ramulator/export.py:7-49]() is particularly powerful: it monkey-patches the simulation entry point to extract the configuration dictionary without actually running the heavy C++ simulation, allowing users to generate static config files for use in pure C++ environments or clusters.

**Sources:** [python/ramulator/export.py:1-136](), [python/ramulator/codegen.py:1-13]()

For more details, see [Config Export & CLI](#3.3).

---

## C++ Interface & Factory Pattern

On the C++ side, the simulator uses a Factory pattern to turn the Python-generated configurations into live objects. Every C++ implementation (e.g., a specific Scheduler or Refresh Manager) registers itself with the `Factory` using a string name that matches the `impl` field in the Python `Component` [python/ramulator/components.py:30-30]().

The C++ lifecycle consists of:
1. **Constructor:** Receives a `ConfigNode` containing the parameters from Python.
2. **`init()`:** Basic internal initialization.
3. **`setup()`:** Establishing links between components (e.g., a Controller linking to its DRAM device).

**Sources:** [python/ramulator/components.py:30-30](), [python/ramulator/codegen.py:207-209]()

For more details, see [C++ Interface & Factory Pattern](#3.4).

---


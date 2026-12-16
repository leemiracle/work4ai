<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 8 Web Visualization · fetched 2026-11-19 -->

# Web Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cirq-core/cirq/_import_test.py](cirq-core/cirq/_import_test.py)
- [cirq-core/cirq/circuits/qasm_output.py](cirq-core/cirq/circuits/qasm_output.py)
- [cirq-core/cirq/circuits/qasm_output_test.py](cirq-core/cirq/circuits/qasm_output_test.py)
- [cirq-core/cirq/contrib/qasm_import/_lexer.py](cirq-core/cirq/contrib/qasm_import/_lexer.py)
- [cirq-core/cirq/contrib/qasm_import/_lexer_test.py](cirq-core/cirq/contrib/qasm_import/_lexer_test.py)
- [cirq-core/cirq/contrib/qasm_import/_parser.py](cirq-core/cirq/contrib/qasm_import/_parser.py)
- [cirq-core/cirq/contrib/qasm_import/_parser_test.py](cirq-core/cirq/contrib/qasm_import/_parser_test.py)
- [cirq-core/cirq/contrib/svg/svg.py](cirq-core/cirq/contrib/svg/svg.py)
- [cirq-core/cirq/contrib/svg/svg_test.py](cirq-core/cirq/contrib/svg/svg_test.py)
- [cirq-core/cirq/interop/quirk/cells/parse_test.py](cirq-core/cirq/interop/quirk/cells/parse_test.py)
- [cirq-core/cirq/interop/quirk/url_to_circuit.py](cirq-core/cirq/interop/quirk/url_to_circuit.py)
- [cirq-core/cirq/protocols/json_test_data/QasmUGate.json](cirq-core/cirq/protocols/json_test_data/QasmUGate.json)
- [cirq-core/cirq/protocols/json_test_data/QasmUGate.repr](cirq-core/cirq/protocols/json_test_data/QasmUGate.repr)
- [cirq-core/cirq/testing/consistent_qasm.py](cirq-core/cirq/testing/consistent_qasm.py)
- [cirq-core/cirq/testing/equals_tester_test.py](cirq-core/cirq/testing/equals_tester_test.py)
- [cirq-core/cirq/value/random_state_test.py](cirq-core/cirq/value/random_state_test.py)
- [cirq-core/cirq/value/timestamp.py](cirq-core/cirq/value/timestamp.py)
- [cirq-core/cirq/vis/__init__.py](cirq-core/cirq/vis/__init__.py)
- [cirq-core/cirq/vis/density_matrix.py](cirq-core/cirq/vis/density_matrix.py)
- [cirq-core/cirq/vis/density_matrix_test.py](cirq-core/cirq/vis/density_matrix_test.py)
- [cirq-core/cirq/work/collector.py](cirq-core/cirq/work/collector.py)
- [cirq-core/cirq/work/collector_test.py](cirq-core/cirq/work/collector_test.py)
- [cirq-core/cirq/work/pauli_sum_collector.py](cirq-core/cirq/work/pauli_sum_collector.py)
- [cirq-core/cirq/work/pauli_sum_collector_test.py](cirq-core/cirq/work/pauli_sum_collector_test.py)
- [cirq-web/cirq_web/circuits/circuit.py](cirq-web/cirq_web/circuits/circuit.py)
- [cirq-web/cirq_web/circuits/circuit_test.py](cirq-web/cirq_web/circuits/circuit_test.py)
- [cirq-web/cirq_web/dist/bloch_sphere.bundle.js](cirq-web/cirq_web/dist/bloch_sphere.bundle.js)
- [cirq-web/cirq_web/dist/circuit.bundle.js](cirq-web/cirq_web/dist/circuit.bundle.js)
- [cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts](cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts)
- [cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts](cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts)
- [cirq-web/cirq_web/eslint.config.cjs](cirq-web/cirq_web/eslint.config.cjs)
- [cirq-web/cirq_web/package-lock.json](cirq-web/cirq_web/package-lock.json)
- [cirq-web/cirq_web/package.json](cirq-web/cirq_web/package.json)
- [cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts](cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts)
- [cirq-web/cirq_web/src/bloch_sphere/components/text.ts](cirq-web/cirq_web/src/bloch_sphere/components/text.ts)
- [cirq-web/cirq_web/tsconfig.json](cirq-web/cirq_web/tsconfig.json)
- [cirq-web/cirq_web/vite.config.ts](cirq-web/cirq_web/vite.config.ts)
- [dev_tools/profiling/benchmark_serializers.py](dev_tools/profiling/benchmark_serializers.py)
- [dev_tools/profiling/benchmark_serializers_test.py](dev_tools/profiling/benchmark_serializers_test.py)
- [dev_tools/profiling/benchmark_simulators.py](dev_tools/profiling/benchmark_simulators.py)
- [dev_tools/profiling/benchmark_simulators_test.py](dev_tools/profiling/benchmark_simulators_test.py)
- [examples/bb84.py](examples/bb84.py)

</details>



The Cirq Web Visualization system provides interactive, browser-based visualizations for quantum circuits and quantum states. This module allows users to render quantum circuits and Bloch spheres directly in Jupyter notebooks or export them as standalone web elements using a TypeScript/Three.js frontend and a Python-based bridge.

## Overview

Cirq-web consists of TypeScript components compiled to JavaScript that provide interactive visualizations for quantum computing concepts. The package is organized under `cirq-web` and utilizes a modern web stack for high-performance rendering.

### System Architecture

The visualization pipeline bridges the gap between Python-defined quantum objects and browser-based rendering engines.

```mermaid
graph TD
    subgraph "Cirq Core (Python)"
        Circuit["cirq.Circuit"]
        State["cirq.StateVector"]
    end
    
    subgraph "cirq-web (Python Bridge)"
        CircuitPy["cirq_web.circuits.circuit.Circuit"]
        BlochPy["cirq_web.bloch_sphere.BlochSphere"]
    end
    
    subgraph "Web Frontend (TypeScript/Vite)"
        Vite["Vite Bundler"]
        ThreeJS["Three.js Engine"]
        CircuitBundle["circuit.bundle.js"]
        BlochBundle["bloch_sphere.bundle.js"]
    end
    
    Circuit --> CircuitPy
    State --> BlochPy
    CircuitPy -- "JSON/Data Flow" --> CircuitBundle
    BlochPy -- "JSON/Data Flow" --> BlochBundle
    CircuitBundle --> ThreeJS
    BlochBundle --> ThreeJS
```

Sources: `cirq-web/cirq_web/package.json:34-35` (), `cirq-web/cirq_web/circuits/circuit.py:1-50` (), `cirq-web/cirq_web/dist/circuit.bundle.js:1-100` ()

## Components

The system is split into two primary bundles targeting different quantum primitives.

### Circuit Visualization
The `circuit` bundle provides a 3D or 2D interactive rendering of `cirq.Circuit` objects. It translates the internal `Moment` and `Operation` structures into visual nodes.
- **Implementation**: Managed by Vite with a specific `circuit` mode [cirq-web/cirq_web/package.json:35]().
- **Output**: A standalone bundle at `cirq-web/cirq_web/dist/circuit.bundle.js` [cirq-web/cirq_web/dist/circuit.bundle.js:1-5]().

### Bloch Sphere Visualization
The `bloch_sphere` bundle uses Three.js to render state vectors on a unit sphere.
- **Implementation**: Built using Vite in `bloch_sphere` mode [cirq-web/cirq_web/package.json:35]().
- **Features**: Includes components for meridians [cirq-web/cirq_web/src/bloch_sphere/components/meridians.ts:1-20](), text labels [cirq-web/cirq_web/src/bloch_sphere/components/text.ts:1-20](), and vector rendering.

## Technical Implementation

### Frontend Stack
The frontend is written in TypeScript and uses `Vite` for modern, fast bundling.

| Component | Code Entity / Dependency |
|-----------|--------------------------|
| **Language** | TypeScript [cirq-web/cirq_web/package.json:11]() |
| **3D Engine** | `three` [cirq-web/cirq_web/package.json:28]() |
| **Bundler** | `vite` [cirq-web/cirq_web/package.json:31]() |
| **Testing** | `vitest` [cirq-web/cirq_web/package.json:35]() |
| **E2E Driver**| `puppeteer` [cirq-web/cirq_web/package.json:25]() |

Sources: `cirq-web/cirq_web/package.json:8-33` ()

### Data Flow and Interaction
The following diagram illustrates how a Python `Circuit` is transformed into a web-ready visualization.

```mermaid
sequenceDiagram
    participant Py as cirq_web.circuits.circuit.Circuit
    participant Vite as Vite (Build Mode: circuit)
    participant Bundle as circuit.bundle.js
    participant Three as Three.js Renderer

    Py->>Py: Convert cirq.Circuit to JSON
    Vite->>Bundle: Compile TS to optimized JS
    Bundle->>Three: Initialize Scene
    Py->>Bundle: Inject Circuit JSON
    Three->>Three: Render Gates/Wires
```

Sources: `cirq-web/cirq_web/package.json:34-35` (), `cirq-web/cirq_web/dist/circuit.bundle.js:1-20` ()

## Integration with QASM
Cirq provides utilities to interoperate with OpenQASM, which is often used as an intermediate representation for web-based tools (like Quirk).
- **QasmParser**: Parses QASM 2.0 strings into `cirq.Circuit` [cirq-core/cirq/contrib/qasm_import/_parser.py:182-191]().
- **QasmUGate**: A universal single-qubit gate used for standardizing QASM output [cirq-core/cirq/circuits/qasm_output.py:34-45]().
- **QasmOutput**: Generates QASM text from Cirq circuits [cirq-core/cirq/circuits/qasm_output.py:188-209]().

Sources: `cirq-core/cirq/contrib/qasm_import/_parser.py:182-191` (), `cirq-core/cirq/circuits/qasm_output.py:34-45` ()

## Testing and Quality Assurance

The `cirq-web` package maintains high reliability through a multi-tiered testing strategy:

1.  **Unit Tests**: Uses `vitest` for TypeScript logic [cirq-web/cirq_web/package.json:36]().
2.  **End-to-End (E2E) Tests**: Uses `puppeteer` to verify rendering in a headless browser [cirq-web/cirq_web/package.json:38]().
    - Circuit E2E: `cirq-web/cirq_web/e2e/circuit/circuit_e2e_test.ts`
    - Bloch Sphere E2E: `cirq-web/cirq_web/e2e/bloch_sphere/bloch_sphere_e2e_test.ts`
3.  **Linting**: Enforced via `gts` (Google TypeScript Style) [cirq-web/cirq_web/package.json:39]().

Sources: `cirq-web/cirq_web/package.json:34-44` (), `cirq-web/cirq_web/package-lock.json:12-35` ()

## SVG Fallback Visualization
For non-interactive environments, Cirq provides an SVG-based renderer in `cirq.contrib.svg`.
- **tdd_to_svg**: Converts a `TextDiagramDrawer` (Cirq's internal layout engine) into an SVG string [cirq-core/cirq/contrib/svg/svg.py:169-181]().
- **Horizontal/Vertical Fitting**: Logic to calculate gate spacing and wire positions [cirq-core/cirq/contrib/svg/svg.py:64-91](), [cirq-core/cirq/contrib/svg/svg.py:94-145]().

Sources: `cirq-core/cirq/contrib/svg/svg.py:169-181` (), `cirq-core/cirq/contrib/svg/svg.py:64-145` ()

---


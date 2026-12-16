<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 7 Visualization · fetched 2026-11-19 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/visualization/__init__.py](qiskit/visualization/__init__.py)
- [qiskit/visualization/array.py](qiskit/visualization/array.py)
- [qiskit/visualization/bloch.py](qiskit/visualization/bloch.py)
- [qiskit/visualization/circuit/_utils.py](qiskit/visualization/circuit/_utils.py)
- [qiskit/visualization/circuit/circuit_visualization.py](qiskit/visualization/circuit/circuit_visualization.py)
- [qiskit/visualization/circuit/latex.py](qiskit/visualization/circuit/latex.py)
- [qiskit/visualization/circuit/matplotlib.py](qiskit/visualization/circuit/matplotlib.py)
- [qiskit/visualization/circuit/text.py](qiskit/visualization/circuit/text.py)
- [qiskit/visualization/circuit_visualization.py](qiskit/visualization/circuit_visualization.py)
- [qiskit/visualization/counts_visualization.py](qiskit/visualization/counts_visualization.py)
- [qiskit/visualization/gate_map.py](qiskit/visualization/gate_map.py)
- [qiskit/visualization/state_visualization.py](qiskit/visualization/state_visualization.py)
- [qiskit/visualization/transition_visualization.py](qiskit/visualization/transition_visualization.py)
- [qiskit/visualization/utils.py](qiskit/visualization/utils.py)
- [test/python/visualization/references/test_latex_barrier_label_truncation.tex](test/python/visualization/references/test_latex_barrier_label_truncation.tex)
- [test/python/visualization/test_circuit_drawer.py](test/python/visualization/test_circuit_drawer.py)
- [test/python/visualization/test_circuit_latex.py](test/python/visualization/test_circuit_latex.py)
- [test/python/visualization/test_circuit_text_drawer.py](test/python/visualization/test_circuit_text_drawer.py)
- [test/python/visualization/test_plot_histogram.py](test/python/visualization/test_plot_histogram.py)
- [test/python/visualization/test_utils.py](test/python/visualization/test_utils.py)
- [test/visual/mpl/circuit/references/barrier_label_truncation.png](test/visual/mpl/circuit/references/barrier_label_truncation.png)
- [test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py](test/visual/mpl/circuit/test_circuit_matplotlib_drawer.py)
- [tools/verify_headers.py](tools/verify_headers.py)

</details>



The Qiskit visualization module provides tools for rendering and displaying quantum circuits and other quantum objects in various formats. This page focuses on the circuit visualization capabilities, which allow quantum circuits to be drawn as ASCII text, matplotlib figures, or LaTeX-rendered images. For information about visualizing quantum states and operators, see [Quantum Information](#6).

## Overview

The visualization system enables quantum circuit diagrams to be rendered in multiple output formats based on user preferences. Each visualization backend provides different features and trade-offs:

- **Text**: Simple ASCII art representation that works in any terminal or console.
- **Matplotlib**: Interactive, customizable graphics rendered purely in Python using the matplotlib library.
- **LaTeX**: High-quality typeset circuit diagrams using the Qcircuit LaTeX package.

The primary interface to these drawing capabilities is through the `circuit_drawer()` function, which serves as a unified entry point for all rendering backends.

```mermaid
flowchart LR
    subgraph "Circuit Representation"
        QuantumCircuit["QuantumCircuit"]
    end

    subgraph "Visualization Interface"
        CircuitDrawer["circuit_drawer()"]
    end

subgraph "Output Formats"
        TextDrawer["Text ASCII Art"]
        MplDrawer["Matplotlib Graphics"]
        LatexDrawer["LaTeX Rendering"]
    end

    QuantumCircuit --> CircuitDrawer
    CircuitDrawer --> TextDrawer
    CircuitDrawer --> MplDrawer
    CircuitDrawer --> LatexDrawer
```
Sources: [qiskit/visualization/circuit/circuit_visualization.py:17-25](), [qiskit/visualization/circuit/circuit_visualization.py:56-79]()

## Circuit Drawing Architecture

The circuit drawer system is designed with a layered architecture that processes a quantum circuit through several stages:

1.  **Circuit analysis**: Breaks down the circuit into layers of operations.
2.  **Layout determination**: Maps qubits and classical bits to positions in the drawing.
3.  **Backend-specific rendering**: Renders the circuit representation in the chosen format.

```mermaid
flowchart TD
    Circuit["QuantumCircuit"] --> Analysis["Circuit Analysis"]
    Analysis --> LayerInstr["_get_layered_instructions()"]
    LayerInstr --> MapWires["get_wire_map()"]
    MapWires --> DrawerSelect{"Select Drawer"}
    DrawerSelect -->|"output='text'"| TextRender["_text_circuit_drawer()"]
    DrawerSelect -->|"output='mpl'"| MplRender["MatplotlibDrawer"]
    DrawerSelect -->|"output='latex'"| LatexRender["_latex_circuit_drawer()"]
    TextRender --> TextOutput["TextDrawing"]
    MplRender --> FigureOutput["matplotlib.figure.Figure"]
    LatexRender --> ImgOutput["LaTeX Image/Source"]
    
    Config["User Configuration\n- style\n- scale\n- fold"] --> DrawerSelect
```
Sources: [qiskit/visualization/circuit/circuit_visualization.py:371-375](), [qiskit/visualization/circuit/_utils.py:410-444](), [qiskit/visualization/circuit/matplotlib.py:91-114]()

### Circuit Drawer Function

The `circuit_drawer()` function is the primary entry point for visualizing circuits:

```python
def circuit_drawer(
    circuit: QuantumCircuit,
    scale: float | None = None,
    filename: str | None = None,
    style: dict | str | None = None,
    output: str | None = None,
    interactive: bool = False,
    plot_barriers: bool = True,
    reverse_bits: bool | None = None,
    # ... additional parameters
):
```

This function examines the requested `output` format (or uses a default from `user_config`), processes the circuit, and dispatches to the appropriate backend renderer. For details on backend implementations, see [Circuit Drawing](#7.1).

Sources: [qiskit/visualization/circuit/circuit_visualization.py:56-179](), [qiskit/visualization/__init__.py:223-224]()

## Output Formats

### Text Drawer
The text-based drawer creates ASCII art representations using extended ASCII (code page 437). It is the default output if no other backend is configured. It supports features like `cregbundle` for grouping classical bits and `fold` for wrapping long circuits.

Sources: [qiskit/visualization/circuit/text.py:14-15](), [test/python/visualization/test_circuit_text_drawer.py:83-86](), [test/python/visualization/test_circuit_text_drawer.py:128-130]()

### Matplotlib Drawer
The `MatplotlibDrawer` class produces graphical output. It uses a `MPLStyleDict` to manage visual properties like colors and fonts. It is capable of rendering complex control flow operations like `IfElseOp`, `WhileLoopOp`, and `ForLoopOp`.

Sources: [qiskit/visualization/circuit/matplotlib.py:91-96](), [qiskit/visualization/circuit/matplotlib.py:152-154](), [qiskit/visualization/circuit/matplotlib.py:32-35]()

### LaTeX Drawer
The LaTeX backend generates high-quality typeset diagrams. It can return either the raw `latex_source` or a compiled image. It requires external tools like `pdflatex` for full image rendering.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:88-98](), [test/python/visualization/test_circuit_drawer.py:35-45]()

## Additional Visualizations

Beyond circuits, the module provides tools for:
- **Counts and Distributions**: `plot_histogram` and `plot_distribution` for measurement results.
- **State Visualizations**: `plot_bloch_multivector`, `plot_state_hinton`, and `plot_state_city` for quantum states.
- **Device Visualizations**: `plot_gate_map` and `plot_error_map` for hardware topologies.

Sources: [qiskit/visualization/counts_visualization.py:59-60](), [qiskit/visualization/state_visualization.py:38-40](), [qiskit/visualization/gate_map.py:28-30]()

## Customization

### Style Customization
Visualizations can be customized via the `style` parameter. Qiskit provides built-in styles such as `"iqp"`, `"clifford"`, and `"textbook"`. Users can also provide a JSON file or a dictionary to override specific elements like `subfontsize` or `gate_colors`.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:112-128](), [qiskit/visualization/circuit/matplotlib.py:57-58]()

### User Configuration
Default behaviors (like the default drawer or bit reversal) can be set in the Qiskit user configuration file (`~/.qiskit/settings.conf`). The `circuit_drawer()` function checks `user_config.get_config()` to determine these defaults when parameters are not explicitly provided.

Sources: [qiskit/visualization/circuit/circuit_visualization.py:204-210](), [test/python/visualization/test_circuit_drawer.py:49-54]()

For more detailed information on specific drawing backends and their options, see [Circuit Drawing](#7.1).

---


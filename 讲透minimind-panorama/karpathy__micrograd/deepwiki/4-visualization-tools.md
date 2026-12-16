<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 4 Visualization Tools · fetched 2026-11-26 -->

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gout.svg](gout.svg)
- [trace_graph.ipynb](trace_graph.ipynb)

</details>



## Purpose and Scope

The Visualization Tools in micrograd provide functionality to visually represent computational graphs generated during forward and backward passes through the automatic differentiation engine. These tools help users understand how values and gradients propagate through operations in the computational graph, making it easier to debug and comprehend the mechanics of automatic differentiation.

For detailed information about the autograd engine that generates these computational graphs, see [Autograd Engine](#2). For neural network components built on this foundation, see [Neural Network Library](#3).

Sources: [trace_graph.ipynb:1-124]()

## Installation Requirements

Before using the visualization tools, you need to install the required dependencies:

1. GraphViz system package (for rendering the graphs)
2. GraphViz Python package (for interfacing with the system package)

```
# System package installation (for macOS)
brew install graphviz

# Python package installation
pip install graphviz
```

Sources: [trace_graph.ipynb:8-11]()

## Core Visualization Functions

The visualization functionality is built around two key functions: `trace()` and `draw_dot()`.

```mermaid
flowchart TD
    subgraph "Visualization Process"
        V["Value object<br>(root of computation)"] --> T["trace(root)"]
        T --> |"generates"| NG["nodes, edges sets"]
        NG --> D["draw_dot(root)"]
        D --> |"generates"| DOT["Graphviz Digraph object"]
        DOT --> |"renders as"| SVG["SVG/PNG visualization"]
    end
```

Title: Visualization Process Flow

Sources: [trace_graph.ipynb:29-58]()

### Tracing the Computational Graph

The `trace()` function is responsible for traversing the computational graph starting from a root `Value` object and collecting all nodes and edges.

```python
def trace(root):
    nodes, edges = set(), set()
    def build(v):
        if v not in nodes:
            nodes.add(v)
            for child in v._prev:
                edges.add((child, v))
                build(child)
    build(root)
    return nodes, edges
```

The function:
1. Initializes empty sets for nodes and edges
2. Defines a recursive `build()` helper function that:
   - Adds the current node to the nodes set if not already present
   - For each predecessor node (`_prev` attribute of `Value`), adds an edge and recursively processes the predecessor
3. Returns the collected nodes and edges

Sources: [trace_graph.ipynb:29-38]()

### Drawing the Graph with GraphViz

The `draw_dot()` function takes the collected nodes and edges from `trace()` and creates a visual representation using GraphViz.

```python
def draw_dot(root, format='svg', rankdir='LR'):
    """
    format: png | svg | ...
    rankdir: TB (top to bottom graph) | LR (left to right)
    """
    # Implementation details
    # ...
```

The function:
1. Takes a root `Value` object, output format (default: 'svg'), and graph direction (default: 'LR' for left-to-right)
2. Calls `trace()` to get all nodes and edges
3. Creates a GraphViz Digraph object
4. For each node:
   - Creates a record-shaped node showing data and gradient values
   - If the node has an operation (`_op`), creates an operation node and connects it
5. For each edge, creates a connection in the graph
6. Returns the GraphViz Digraph object, which can be rendered or displayed

```mermaid
flowchart LR
    subgraph "Value Node Structure in Visualization"
        VN["Value Node"]
        OP["Operation Node<br>(+, *, ReLU, etc.)"]
        D["Data: value.data"]
        G["Grad: value.grad"]
        
        OP -->|"creates"| VN
        VN -->|"contains"| D
        VN -->|"contains"| G
    end
```

Title: Value Node Representation in the Visualization

Sources: [trace_graph.ipynb:40-58]()

## Visualization Example Usage

The visualization tools can be used with any computational graph built using the `Value` class. Here are typical usage patterns:

### Simple Computation Example

```python
x = Value(1.0)
y = (x * 2 + 1).relu()
y.backward()
draw_dot(y)
```

This example:
1. Creates a Value object
2. Performs operations (multiplication, addition, ReLU)
3. Runs backpropagation
4. Visualizes the resulting computational graph

### Neural Network Example

```python
import random
from micrograd import nn

random.seed(1337)
n = nn.Neuron(2)  # 2D neuron
x = [Value(1.0), Value(-2.0)]  # Input values
y = n(x)  # Forward pass
y.backward()  # Backward pass

dot = draw_dot(y)  # Create visualization
dot.render('gout')  # Save visualization to file
```

This more complex example:
1. Creates a neuron from the neural network module
2. Performs a forward pass with input values
3. Runs backpropagation
4. Visualizes and saves the computational graph

Sources: [trace_graph.ipynb:67-100]()

## Understanding the Visualization Output

The visualization output is a directed graph representing the computational graph of operations.

```mermaid
graph LR
    subgraph "Computation Graph Components"
        I1["Input Value<br>{ data value | grad value }"]
        I2["Input Value<br>{ data value | grad value }"]
        OP1["Operation<br>(e.g., *)"]
        V1["Intermediate Value<br>{ data value | grad value }"]
        OP2["Operation<br>(e.g., +)"]
        V2["Intermediate Value<br>{ data value | grad value }"]
        OP3["Operation<br>(e.g., ReLU)"]
        O["Output Value<br>{ data value | grad value }"]
        
        I1 --> OP1
        I2 --> OP1
        OP1 --> V1
        V1 --> OP2
        OP2 --> V2
        V2 --> OP3
        OP3 --> O
    end
```

Title: Structure of the Visualized Computation Graph

Key elements in the visualization:
1. **Nodes with rectangular shape**: Represent `Value` objects, displaying:
   - **Data**: The scalar value of the node
   - **Grad**: The gradient value (after running backward())
2. **Nodes with elliptical shape**: Represent operations (e.g., +, *, ReLU)
3. **Edges**: Show data flow direction in the computational graph

The visualization flows from left to right (or top to bottom, depending on the `rankdir` parameter):
- Left side (inputs) → operations → right side (outputs)
- The backward pass computes gradients from right to left (following the edges in reverse)

By examining the graph, you can:
- Trace how values flow through the network
- Understand how operations combine values
- See how gradients propagate backward during backpropagation
- Debug issues in neural network behavior

Sources: [trace_graph.ipynb:29-58](), [gout.svg:1-208]()

## Relationship to Automatic Differentiation

The visualization tools directly expose the internal structure that enables micrograd's automatic differentiation.

```mermaid
flowchart TD
    subgraph "Relationship to Autograd Engine"
        V1["Value Objects<br>(from engine.py)"]
        OPS["Operations<br>(+, *, relu, etc.)"]
        DAG["Computation DAG<br>(Directed Acyclic Graph)"]
        BP["Backpropagation<br>(backward method)"]
        VIZ["Visualization<br>(trace, draw_dot)"]
        
        V1 -->|"combine via"| OPS
        OPS -->|"build"| DAG
        DAG -->|"enables"| BP
        DAG -->|"visualized by"| VIZ
    end
```

Title: Visualization Tools in Relation to Autograd Engine

Understanding these visualization tools helps in comprehending:
1. How the automatic differentiation engine represents computations
2. The relationships between operations and values
3. The structure that enables efficient gradient computation

Sources: [trace_graph.ipynb:1-124]()

---


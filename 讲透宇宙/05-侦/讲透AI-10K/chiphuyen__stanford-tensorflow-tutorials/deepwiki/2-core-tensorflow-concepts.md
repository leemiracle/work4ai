<!-- source: DeepWiki mcp.deepwiki.com · repo chiphuyen/stanford-tensorflow-tutorials · page 2 Core TensorFlow Concepts · fetched 2026-11-19 -->

# Core TensorFlow Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/02_lazy_loading.py](examples/02_lazy_loading.py)
- [examples/02_simple_tf.py](examples/02_simple_tf.py)
- [examples/02_variables.py](examples/02_variables.py)

</details>



This page provides an introduction to the fundamental TensorFlow concepts that serve as building blocks for more complex machine learning models. We'll cover the computational graph paradigm, tensors, variables, sessions, and other core concepts that form the foundation of TensorFlow programming.

For more detailed explanations on specific topics, see:
- [Variables and Sessions](#2.1)
- [TensorFlow Operations](#2.2)
- [Data Input Pipeline](#2.3)

## TensorFlow Computational Model

TensorFlow operates on a computational graph paradigm, which is a directed graph where the nodes represent operations (ops) and the edges represent tensors (multidimensional arrays) that flow between these operations. This approach separates the definition of computations from their execution, allowing for optimizations and distributed execution.

```mermaid
graph LR
    A["tf.constant"] --> |"Tensor"| C["tf.add"]
    B["tf.Variable"] --> |"Tensor"| C
    C --> |"Tensor"| D["tf.Session.run()"]
    D --> |"NumPy Array"| E["Result"]
```

**Diagram: TensorFlow's Computational Model**

In this model:
1. You define a graph with operations and tensors
2. You initialize the graph and variables in a session
3. You execute the graph to perform computations

Sources: [examples/02_simple_tf.py:12-20](), [examples/02_variables.py:13-27]()

## Tensors

Tensors are the fundamental data structures in TensorFlow - multi-dimensional arrays that flow through the computational graph. They have a data type and shape, similar to NumPy arrays.

| Tensor Type | Description | Example |
|-------------|-------------|---------|
| Constants | Immutable tensors | `tf.constant([1, 2, 3])` |
| Variables | Mutable tensors | `tf.Variable([1, 2, 3])` |
| Placeholders (TF1.x) | Inputs to the graph | `tf.placeholder(tf.float32, [None, 784])` |
| Operations | Compute results from inputs | `tf.add(a, b)` |

TensorFlow supports various tensor operations, from basic mathematical operations to more complex operations like matrix multiplication and neural network layers.

Sources: [examples/02_simple_tf.py:22-42](), [examples/02_simple_tf.py:43-58]()

## Variables

Variables in TensorFlow are special tensors that persist across multiple executions of a graph. They are essential for maintaining and updating model parameters during training.

```mermaid
graph TD
    A["Create Variable"] --> B["Initialize Variable"]
    B --> C["Use Variable in Operations"]
    C --> D["Update Variable Value"]
    D --> C
    
    subgraph "Variable Creation Methods"
        E["tf.Variable()"] --> G["Variable Object"]
        F["tf.get_variable()"] --> G
    end
```

**Diagram: TensorFlow Variable Lifecycle**

There are multiple ways to create variables in TensorFlow:

```python
# Direct creation with tf.Variable
W = tf.Variable(tf.zeros([784,10]), name='weights')

# Creation with tf.get_variable
W = tf.get_variable('weights', shape=(784, 10), 
                    initializer=tf.zeros_initializer())
```

Variables must be initialized before they can be used, typically with `tf.global_variables_initializer()` or individual initializers.

Sources: [examples/02_variables.py:13-27](), [examples/02_variables.py:28-67]()

## Sessions

A TensorFlow session is the environment in which operations are executed and tensors are evaluated. It allocates resources (like memory) and holds the values of intermediate results and variables.

```mermaid
flowchart TD
    A["Graph Definition"] --> B["Create Session"]
    B --> C["Initialize Variables"]
    C --> D["Run Operations"]
    D --> E["Close Session"]
    
    D --> |"Updated Values"| D
```

**Diagram: TensorFlow Session Execution Flow**

Here's a typical session usage pattern:

```python
# Create operations
x = tf.Variable(10, name='x')
y = tf.Variable(20, name='y')
z = tf.add(x, y)

# Execute in a session
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    result = sess.run(z)
    print(result)  # Outputs 30
```

Each TensorFlow session maintains its own copy of variables, allowing for parallel execution of different computations.

Sources: [examples/02_variables.py:56-67](), [examples/02_simple_tf.py:12-20]()

## Lazy Loading vs. Normal Loading

TensorFlow supports two approaches to building and executing computational graphs:

```mermaid
graph TD
    subgraph "Normal Loading"
        A1["Define Full Graph"] --> B1["Initialize Session"]
        B1 --> C1["Run Graph Multiple Times"]
    end
    
    subgraph "Lazy Loading"
        A2["Partial Graph Definition"] --> B2["Initialize Session"]
        B2 --> C2["Define & Run Operations"]
        C2 --> D2["Define & Run More Operations"]
        D2 --> E2["..."]
    end
```

**Diagram: Normal vs. Lazy Loading in TensorFlow**

Normal loading defines the complete graph before execution, while lazy loading defines operations on-the-fly during execution. Lazy loading can lead to multiple versions of similar operations in the graph.

```python
# Normal loading
x = tf.Variable(10, name='x')
y = tf.Variable(20, name='y')
z = tf.add(x, y)  # Define operation once

with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    for _ in range(10):
        sess.run(z)  # Reuse the same operation
```

```python
# Lazy loading
x = tf.Variable(10, name='x')
y = tf.Variable(20, name='y')

with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    for _ in range(10):
        sess.run(tf.add(x, y))  # Create a new add operation each time
```

Lazy loading can lead to larger graphs and potential inefficiencies but offers more flexibility.

Sources: [examples/02_lazy_loading.py:12-27](), [examples/02_lazy_loading.py:29-43]()

## Graph Visualization with TensorBoard

TensorFlow provides TensorBoard for visualizing the computational graph structure and monitoring training progress.

```mermaid
graph LR
    A["TensorFlow Graph"] --> B["FileWriter"]
    B --> |"Write Events"| C["Log Files"]
    C --> D["TensorBoard"]
    D --> E["Visualization"]
```

**Diagram: TensorBoard Visualization Flow**

To visualize a graph:

```python
# Create operations
a = tf.constant(2, name='a')
b = tf.constant(3, name='b')
c = tf.add(a, b, name='add')

# Create a writer to log data
writer = tf.summary.FileWriter('./graphs/simple', tf.get_default_graph())

# Run the graph
with tf.Session() as sess:
    print(sess.run(c))

# Close the writer
writer.close()
```

The graph can then be visualized by running TensorBoard and pointing it to the log directory.

Sources: [examples/02_simple_tf.py:12-20](), [examples/02_lazy_loading.py:16-27](), [examples/02_lazy_loading.py:37-43]()

## Variable Scope and Sharing

TensorFlow provides mechanisms for variable sharing and reuse, which is essential for creating modular and reusable components in deep learning models.

```mermaid
graph TD
    subgraph "Variable Scope Mechanisms"
        A["tf.variable_scope()"] --> C["Hierarchical Namespaces"]
        B["tf.get_variable()"] --> D["Variable Reuse"]
        C --> E["Organized Graph"]
        D --> E
    end
```

**Diagram: Variable Scope and Sharing in TensorFlow**

Variable scopes:
1. Create hierarchical names for variables
2. Enable variable sharing across different parts of the model
3. Help organize complex model architectures

This is particularly important for large models where multiple components may need to share the same weights.

Sources: [examples/02_variables.py:19-22]()

## TensorFlow Data Types and Shapes

TensorFlow operations rely on properly defined data types and shapes for tensors.

| TensorFlow Type | Python/NumPy Equivalent | Description |
|-----------------|------------------------|-------------|
| `tf.float32` | `np.float32` | 32-bit floating point |
| `tf.int32` | `np.int32` | 32-bit integer |
| `tf.bool` | `np.bool` | Boolean |
| `tf.string` | `str` | String |

Shapes in TensorFlow define the dimensions of a tensor. For example:
- `[]`: A scalar (0-D tensor)
- `[3]`: A vector with 3 elements (1-D tensor)
- `[2, 3]`: A 2×3 matrix (2-D tensor)
- `[None, 784]`: A matrix with unknown number of rows and 784 columns

Sources: [examples/02_simple_tf.py:43-58]()

## Summary

Core TensorFlow concepts form the foundation for building machine learning models in the framework. Understanding the computational graph paradigm, tensors, variables, and sessions is essential for effective TensorFlow programming.

The examples in the Stanford TensorFlow Tutorials repository demonstrate these concepts in action, providing practical guidance for implementing machine learning models using TensorFlow's computational framework.

For more detailed information on specific aspects, refer to the specialized pages on [Variables and Sessions](#2.1), [TensorFlow Operations](#2.2), and the [Data Input Pipeline](#2.3).

---


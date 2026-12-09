<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 7 Advanced: Pyll Expression System · fetched 2026-11-28 -->

# Advanced: Pyll Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/pyll/base.py](hyperopt/pyll/base.py)
- [hyperopt/pyll/stochastic.py](hyperopt/pyll/stochastic.py)
- [hyperopt/pyll/tests/test_base.py](hyperopt/pyll/tests/test_base.py)
- [hyperopt/pyll/tests/test_stochastic.py](hyperopt/pyll/tests/test_stochastic.py)

</details>



## Purpose and Scope

This document provides a technical deep dive into the Pyll (Python Lambda Lisp) expression system that powers Hyperopt. Pyll is a domain-specific language for defining complex, hierarchical hyperparameter search spaces and the computational graphs used by Hyperopt's optimization algorithms. 

If you're looking for information about defining search spaces for practical use, see [Search Space Definition](#2.1). This document focuses on the internal implementation and advanced usage of the Pyll system.

## What is Pyll?

Pyll is a domain-specific expression graph system designed to:

1. Represent hyperparameter search spaces as computational graphs
2. Enable lazy evaluation of expressions
3. Support stochastic (random) expressions for sampling from probability distributions
4. Allow manipulation of expression graphs for optimization purposes

The name "Pyll" stands for "Python Lambda Lisp" and reflects its Lisp-like approach to building expression trees.

Sources: [hyperopt/pyll/base.py:1-5]()

## Core Components

```mermaid
classDiagram
    class "Apply" {
        +name: string
        +pos_args: list
        +named_args: list
        +o_len: int
        +pure: bool
        +define_params: dict
        +eval()
        +inputs()
        +clone_from_inputs()
    }
    
    class "Literal" {
        +_obj: any
        +eval()
    }
    
    class "Lambda" {
        +name: string
        +params: list
        +expr: Apply
        +__call__()
    }
    
    class "SymbolTable" {
        +_impls: dict
        +define()
        +define_pure()
        +inject()
    }
    
    Literal --|> Apply
    Apply --o Apply: inputs
    Lambda --o Apply: expr
    SymbolTable --* "SymbolTableEntry": creates
```

**Diagram: Core Pyll Classes and Relationships**

Sources: [hyperopt/pyll/base.py:32-187](), [hyperopt/pyll/base.py:219-601]()

### Apply Nodes

The core building block of Pyll expressions is the `Apply` class, representing an application of a function to arguments. Each `Apply` node:

- Has a name (function to apply)
- Contains positional and named arguments (which are also `Apply` nodes)
- May have metadata about output length (`o_len`) and purity (`pure`)
- Forms part of a directed acyclic graph (DAG) of computations

Sources: [hyperopt/pyll/base.py:219-518]()

### Literals

A `Literal` is a special type of `Apply` node that simply wraps a Python value. It acts as a leaf node in the expression graph.

```python
# Example of a literal in the system
a = Literal(5)  # Represents the constant value 5
```

Sources: [hyperopt/pyll/base.py:528-577]()

### Lambdas

The `Lambda` class represents anonymous functions, similar to Python's lambdas but designed to work within the Pyll expression system.

```python
# Example of Lambda definition in Pyll
factorial = Lambda(
    "Fact",  # name
    [("x", p0)],  # parameters
    expr=scope.switch(p0 > 1, p0 * scope.apply("Fact", p0 - 1), 1)  # recursive definition
)
```

Sources: [hyperopt/pyll/base.py:580-601](), [hyperopt/pyll/tests/test_base.py:232-242]()

### Symbol Table

The `SymbolTable` serves as a registry for functions and operations that can be used in Pyll expressions. The global `scope` object is an instance of `SymbolTable` and provides the primary interface for building Pyll expressions.

Sources: [hyperopt/pyll/base.py:32-173](), [hyperopt/pyll/base.py:190]()

## Expression Graph System

```mermaid
graph TD
    subgraph "Pyll Expression Graph"
        A["Apply Node (Function)"] --> B["Apply Node (Argument 1)"]
        A --> C["Apply Node (Argument 2)"]
        B --> D["Literal (Value)"]
        C --> E["Apply Node (Nested)"]
        E --> F["Literal (Value)"]
    end
    
    subgraph "Graph Operations"
        G["as_apply()"] --> H["Convert Python objects to Apply nodes"]
        I["dfs()"] --> J["Depth-first search of graph"]
        K["toposort()"] --> L["Topological ordering of nodes"]
        M["clone()"] --> N["Copy expression graphs"]
        O["rec_eval()"] --> P["Evaluate expression graphs"]
    end
```

**Diagram: Pyll Expression Graph Structure and Operations**

Sources: [hyperopt/pyll/base.py:193-216](), [hyperopt/pyll/base.py:670-702](), [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/base.py:764-924]()

### Creating Expressions

Expressions are created through:

1. Direct instantiation of `Apply` or `Literal` objects
2. Using the `as_apply` function to convert Python objects
3. Using predefined functions in the `scope` object

```python
# Three ways to create the expression "a + b":
node1 = scope.add(scope.literal(3), scope.literal(4))  # Using scope
node2 = Apply("add", [Literal(3), Literal(4)], [])     # Direct instantiation
node3 = as_apply(3) + as_apply(4)                      # Operator overloading
```

Sources: [hyperopt/pyll/base.py:193-216](), [hyperopt/pyll/base.py:521-525]()

### Graph Traversal

Pyll provides functions for traversing and analyzing expression graphs:

- `dfs`: Performs depth-first search and returns nodes in post-order
- `toposort`: Returns nodes in topological order (dependencies first)

Sources: [hyperopt/pyll/base.py:670-702]()

### Expression Evaluation

The `rec_eval` function recursively evaluates an expression graph by:

1. Traversing the graph in dependency order
2. Evaluating each node using the appropriate function from the symbol table
3. Storing intermediate results in a memo dictionary to avoid redundant computation

This evaluation strategy allows for lazy, efficient execution of complex expressions.

Sources: [hyperopt/pyll/base.py:764-924]()

## Stochastic Functions

```mermaid
graph TB
    subgraph "Stochastic Functions"
        direction TB
        A["hp.uniform(low, high)"] --> B["scope.uniform"]
        C["hp.normal(mu, sigma)"] --> D["scope.normal"]
        E["hp.choice(options)"] --> F["scope.categorical/one_of"]
        G["hp.randint(upper)"] --> H["scope.randint"]
    end
    
    subgraph "Implementation"
        direction TB
        B --> I["@implicit_stochastic decorator"]
        D --> I
        F --> I
        H --> I
        I --> J["recursive_set_rng_kwarg()"]
        J --> K["sample()"]
    end
    
    subgraph "Evaluation"
        direction TB
        K --> L["Clone expression"]
        L --> M["Inject RNG"]
        M --> N["rec_eval()"]
    end
```

**Diagram: Stochastic Function System in Pyll**

Sources: [hyperopt/pyll/stochastic.py:20-190](), [hyperopt/pyll/stochastic.py:193-208]()

### Random Variables

Pyll includes a system for defining stochastic nodes that represent random variables:

- `uniform`, `normal`, `categorical`, etc. are functions that create stochastic nodes
- These nodes are marked with the `@implicit_stochastic` decorator
- When evaluated, they generate random values based on their parameters

Sources: [hyperopt/pyll/stochastic.py:30-156]()

### Random Number Generator Injection

The stochastic system works by:

1. Creating expression graphs with stochastic nodes
2. Prior to evaluation, injecting a random number generator (RNG) into all stochastic nodes
3. Evaluating the graph, which results in random values being generated

This approach allows deterministic reproducibility when the same RNG seed is used.

Sources: [hyperopt/pyll/stochastic.py:173-190](), [hyperopt/pyll/stochastic.py:193-208]()

### Sampling from Expressions

The `sample` function provides a convenient way to draw random samples from a stochastic Pyll expression:

```python
expr = scope.uniform(0, 1) + scope.normal(0, 1)
value = sample(expr, rng=np.random.default_rng(42))  # Reproducible random sample
```

Sources: [hyperopt/pyll/stochastic.py:193-208](), [hyperopt/pyll/tests/test_stochastic.py:43-69]()

## Expression Graph Manipulation

```mermaid
flowchart TB
    subgraph "Source Expression"
        A1["Add Node"] --> B1["Literal(3)"]
        A1 --> C1["Mul Node"]
        C1 --> D1["Literal(4)"]
        C1 --> E1["Literal(5)"]
    end
    
    subgraph "Graph Operations"
        F["clone()"] --> G["Create exact copy"]
        H["clone_merge()"] --> I["Copy with optimization"]
    end
    
    subgraph "Modified Expression"
        A2["Add Node"] --> B2["Literal(3)"]
        A2 --> C2["Mul Node"]
        C2 --> D2["Literal(4)"]
        C2 --> E2["Literal(5)"]
    end
    
    Source Expression --> Graph Operations
    Graph Operations --> Modified Expression
```

**Diagram: Expression Graph Manipulation**

Sources: [hyperopt/pyll/base.py:705-753]()

### Cloning Expressions

Pyll provides functions to create copies of expression graphs:

- `clone`: Creates an exact copy of an expression graph
- `clone_merge`: Creates an optimized copy, potentially merging identical subexpressions

These functions are essential for manipulating expressions safely without modifying the originals.

Sources: [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/tests/test_base.py:278-296]()

### Operator Overloading

Pyll's `Apply` class overloads Python operators to enable natural syntax for building expressions:

```python
a = as_apply(3)
b = as_apply(4)
expr = a + b * (a - b)  # Creates an expression tree
```

This makes building complex expressions more intuitive.

Sources: [hyperopt/pyll/base.py:447-515]()

## Integration with Hyperopt

```mermaid
graph TD
    subgraph "Hyperopt Core"
        A["fmin()"] --> B["Domain"]
        B --> C["Search Space"]
        C --> D["Pyll Expression System"]
    end
    
    subgraph "Search Algorithms"
        E["TPE"] --> F["Search Space Model"]
        F --> G["Sample New Points"]
        G --> D
    end
    
    subgraph "Pyll Applications"
        D --> H["Represent Search Spaces"]
        D --> I["Evaluate Objective Functions"]
        D --> J["Model Probability Distributions"]
    end
```

**Diagram: Pyll's Role in Hyperopt**

The Pyll expression system serves several critical roles in Hyperopt:

1. **Search Space Definition**: Hyperopt's `hp.*` functions create Pyll expressions that define the structure of the search space
2. **Stochastic Sampling**: Search algorithms use Pyll to sample from probability distributions
3. **Conditional Parameters**: Pyll's `switch` function enables conditional parameters in the search space
4. **Objective Function Transformation**: Pyll can be used to transform objective functions

Sources: [hyperopt/pyll/stochastic.py:30-156]()

## Performance Considerations

### Graph Optimization

Pyll includes mechanisms for optimizing expression graphs:

- `clone_merge`: Can combine identical subexpressions to reduce graph size
- Memoization during evaluation to avoid redundant computation
- Optional garbage collection during evaluation to free memory

Sources: [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/base.py:764-924]()

### Limitations

- Cyclic dependencies are not supported (`toposort` will raise an exception)
- Extremely large expression graphs may impact performance
- Default maximum program length is 100,000 nodes to prevent infinite loops

Sources: [hyperopt/pyll/base.py:21](), [hyperopt/pyll/base.py:788-794]()

## Advanced Usage Examples

### Defining Custom Functions

```python
# Register a new function in the symbol table
@scope.define_pure
def custom_function(a, b):
    return a * a + b * b

# Use it in expressions
expr = scope.custom_function(scope.uniform(0, 1), scope.normal(0, 1))
```

Sources: [hyperopt/pyll/base.py:113-145]()

### Recursive Functions

Pyll supports recursive function definitions, enabling complex algorithms:

```python
# Define factorial recursively
scope.define(
    Lambda(
        "Fact",
        [("x", p0)],
        expr=scope.switch(p0 > 1, p0 * scope.apply("Fact", p0 - 1), 1)
    )
)

# Use it
factorial_5 = scope.Fact(5)  # Expression that evaluates to 120
```

Sources: [hyperopt/pyll/tests/test_base.py:232-242]()

## Conclusion

The Pyll expression system is a powerful and flexible foundation for Hyperopt, enabling the representation of complex search spaces and supporting the stochastic operations needed for hyperparameter optimization. While most users will interact with Pyll indirectly through the more user-friendly `hp.*` functions, understanding the underlying expression system can be valuable for advanced usage scenarios and extending Hyperopt's capabilities.

---


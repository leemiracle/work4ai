<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · extra page Layer Combinators · fetched 2026-11-17 -->

# Layer Combinators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/attention.py](trax/layers/attention.py)
- [trax/layers/base.py](trax/layers/base.py)
- [trax/layers/base_test.py](trax/layers/base_test.py)
- [trax/layers/combinators.py](trax/layers/combinators.py)
- [trax/layers/combinators_test.py](trax/layers/combinators_test.py)
- [trax/layers/core.py](trax/layers/core.py)
- [trax/layers/core_test.py](trax/layers/core_test.py)
- [trax/layers/reversible.py](trax/layers/reversible.py)

</details>



Layer combinators are fundamental building blocks in Trax that allow the composition of neural network layers into complex architectures. They enable developers to construct sophisticated models using a clear, functional approach by assembling simpler components. This page explains the various layer combinators available in Trax and how they can be used to create efficient neural network architectures.

For information about basic layers that can be combined using these combinators, see [Core Architecture](#2) and [Layer System](#2.1).

## Overview of Layer Combinators

Layer combinators in Trax serve as the "glue" that connects individual layers into cohesive neural networks. They follow a functional programming paradigm and manage the flow of data between layers, allowing models to be composed in a modular, readable way.

```mermaid
graph TD
    subgraph "Layer System"
        LC["Layer Combinators"] --> L["Layers"]
        LC --> M["Models"]
        
        subgraph "Combinators"
            S["Serial"] 
            P["Parallel"]
            B["Branch"]
            R["Residual"]
            SC["Scan"]
            CD["Cond"]
            SM["Stack Manipulators<br/>Select/Dup/Swap/etc."]
        end
        
        LC --> S
        LC --> P
        LC --> B
        LC --> R
        LC --> SC
        LC --> CD
        LC --> SM
    end
```

Sources: [trax/layers/combinators.py:1-28](trax/layers/combinators.py:1-28)

## Core Stack-Based Computation Model

Trax layers operate with a stack-based computation model. Each layer takes a certain number of inputs from the top of the stack and pushes a certain number of outputs back onto the stack. This stack-based approach is particularly important to understand when working with combinators.

```mermaid
graph TD
    subgraph "Stack-Based Computation"
        I1["Input 1"] --> |"Push"| S["Stack"]
        I2["Input 2"] --> |"Push"| S
        I3["Input 3"] --> |"Push"| S
        
        S --> |"Pop"| L["Layer"]
        L --> |"Push Result"| S
        
        S --> |"Pop"| O["Output"]
    end
```

Sources: [trax/layers/base.py:47-95](trax/layers/base.py:47-95)

## Serial Combinator

The `Serial` combinator is the most commonly used combinator in Trax. It applies layers sequentially, connecting the outputs of one layer to the inputs of the next layer. It uses a stack semantics model to manage data flowing between layers.

```mermaid
flowchart LR
    subgraph "Serial Combinator"
        direction LR
        input["Input Data"] --> layer1["Layer 1"]
        layer1 --> layer2["Layer 2"]
        layer2 --> layerN["Layer N"]
        layerN --> output["Output Data"]
    end
```

### Serial Stack Operations

Each sublayer in a `Serial` combinator:
1. Takes `n_in` elements from the top of the stack
2. Processes these inputs and produces `n_out` results
3. Pushes the results back onto the stack

### Example of Serial Combinator

```mermaid
graph LR
    subgraph "MLP Example"
        Input --> Dense128["Dense(128)"]
        Dense128 --> Relu["Relu()"]
        Relu --> Dense10["Dense(10)"]
        Dense10 --> Output
    end
```

### Serial Code Usage

```python
mlp = tl.Serial(
  tl.Dense(128),
  tl.Relu(),
  tl.Dense(10),
)
```

Sources: [trax/layers/combinators.py:27-136](trax/layers/combinators.py:27-136)

## Parallel Combinator

The `Parallel` combinator applies multiple layers to different subsets of inputs, then concatenates the results. It divides inputs among its sublayers based on how many inputs each sublayer requires.

```mermaid
flowchart LR
    subgraph "Parallel Combinator"
        direction TB
        input["Inputs: a,b,c,d,e,f"] --> split["Split inputs"]
        split --> layerF["Layer F<br/>(takes 1 input)"]
        split --> layerG["Layer G<br/>(takes 3 inputs)"]
        split --> layerH["Layer H<br/>(takes 2 inputs)"]
        layerF --> output["Outputs: F(a), G(b,c,d), H(e,f)"]
        layerG --> output
        layerH --> output
    end
```

### Parallel Input Distribution

If you have sublayers with input requirements [1, 3, 2]:
- First input goes to first sublayer
- Next three inputs go to second sublayer
- Next two inputs go to third sublayer

Sources: [trax/layers/combinators.py:138-273](trax/layers/combinators.py:138-273)

## Branch Combinator

The `Branch` combinator applies multiple layers to copies of the same input(s), then concatenates their outputs. This is useful for creating multi-headed architectures or implementing multiple transformations on the same data.

```mermaid
flowchart LR
    subgraph "Branch Combinator"
        input["Input: a,b,c"] --> copy1["Copy"]
        input --> copy2["Copy"]
        input --> copy3["Copy"]
        
        copy1 --> layerF["Layer F"]
        copy2 --> layerG["Layer G"]
        copy3 --> layerH["Layer H"]
        
        layerF --> output["Outputs: F(a,b,c), G(a,b,c), H(a,b,c)"]
        layerG --> output
        layerH --> output
    end
```

### Branch vs Parallel

- `Parallel`: Different sublayers process different inputs
- `Branch`: All sublayers process copies of the same inputs

Sources: [trax/layers/combinators.py:665-697](trax/layers/combinators.py:665-697)

## Residual Connections

The `Residual` combinator implements skip connections (or residual connections) between layers, which are crucial for training very deep networks. It wraps layers with a residual connection that adds the input to the output of the layers.

```mermaid
flowchart LR
    subgraph "Residual Connection"
        input["Input x"] --> layer["Layer(s)"]
        input --> add
        layer --> add["Add"]
        add --> output["Output"]
    end
```

### Residual Implementation

```python
def Residual(*layers, shortcut=None):
  """Wraps a series of layers with a residual connection."""
  layer = layers[0] if len(layers) == 1 else Serial(layers)
  return Serial(
      Branch(shortcut, layer),
      Add(),
  )
```

Sources: [trax/layers/combinators.py:700-720](trax/layers/combinators.py:700-720)

## Stack Manipulation Combinators

These combinators help manipulate the stack to control data flow between layers.

### Select

The `Select` combinator copies, reorders, or deletes stack elements according to indices. It's useful for rearranging inputs to match the expectations of subsequent layers.

```mermaid
flowchart LR
    subgraph "Select Combinator Example: Select([1, 0])"
        input["Input: a, b"] --> select["Select([1, 0])"]
        select --> output["Output: b, a"]
    end
```

Sources: [trax/layers/combinators.py:723-753](trax/layers/combinators.py:723-753)

### Other Stack Manipulators

- **Drop**: Removes the top element from the stack
- **Dup**: Duplicates the top element on the stack
- **Swap**: Exchanges the top two elements on the stack
- **Concatenate**: Joins tensors along a specified axis
- **Split**: Divides a tensor into multiple parts along a specified axis

Sources: 
- [trax/layers/combinators.py:756-767](trax/layers/combinators.py:756-767)
- [trax/layers/combinators.py:276-313](trax/layers/combinators.py:276-313)

## Advanced Combinators

### Scan

The `Scan` combinator applies a layer repeatedly over a sequence, similar to a `fold` or `reduce` operation in functional programming. It's particularly useful for recurrent neural networks and processing sequential data.

```mermaid
flowchart LR
    subgraph "Scan Example: Cumulative Sum"
        direction TB
        input["[1, 2, 3]"] --> scan["Scan(add)"]
        scan --> output["[1, 3, 6]"]
        carry["Initial Carry Value: 0"] --> scan
    end
```

### Cond

The `Cond` combinator applies layers conditionally based on the output of a condition layer. It's similar to an if-then-else statement in programming.

```mermaid
flowchart TD
    subgraph "Conditional Processing"
        input["Input"] --> cond{"Condition Layer"}
        cond -- "True" --> trueLayer["True Layer"]
        cond -- "False" --> falseLayer["False Layer"]
        trueLayer --> output["Output"]
        falseLayer --> output
    end
```

### SerialWithSideOutputs

The `SerialWithSideOutputs` combinator makes it easier to manage the stack when layers have side outputs. It collects side outputs from each layer and returns them alongside the main output.

Sources:
- [trax/layers/combinators.py:357-473](trax/layers/combinators.py:357-473)
- [trax/layers/combinators.py:474-629](trax/layers/combinators.py:474-629)
- [trax/layers/combinators.py:771-834](trax/layers/combinators.py:771-834)

## Putting It All Together

Layer combinators can be nested to create complex model architectures. Here's an example of how different combinators can work together to create a sophisticated neural network:

```mermaid
graph TD
    subgraph "Complex Neural Network Using Combinators"
        input["Input"] --> serial["Serial"]
        
        subgraph "Serial Main Path"
            embedding["Embedding Layer"] --> parallel["Parallel"]
            
            subgraph "Parallel Branches"
                cnn["CNN Branch"] --> cnnOut["CNN Features"]
                rnn["RNN Branch"] --> rnnOut["RNN Features"]
            end
            
            parallel --> concat["Concatenate"]
            concat --> residual["Residual Block"]
            residual --> output["Output Layer"]
        end
    end
```

### Code Example

```python
model = tl.Serial(
    tl.Embedding(vocab_size, d_model),
    tl.Parallel(
        tl.Serial(  # CNN branch
            tl.Conv(filters=32, kernel_size=3),
            tl.MaxPool(pool_size=2),
            tl.Flatten()
        ),
        tl.Serial(  # RNN branch
            tl.LSTM(n_units=64),
            tl.Select([0])  # Select the output, drop the state
        )
    ),
    tl.Concatenate(),
    tl.Residual(
        tl.Dense(d_model),
        tl.Dropout(rate=0.1)
    ),
    tl.Dense(n_classes)
)
```

Sources: 
- [trax/layers/combinators.py:27-136](trax/layers/combinators.py:27-136)
- [trax/layers/combinators.py:138-273](trax/layers/combinators.py:138-273)
- [trax/layers/combinators.py:665-697](trax/layers/combinators.py:665-697)
- [trax/layers/combinators.py:700-720](trax/layers/combinators.py:700-720)

## Debugging and Visualization

When building complex models with many combinators, debugging can be challenging. Trax provides several utilities for this purpose:

- **PrintShape**: Prints the shape of tensors passing through
- **Chunk**: Executes a layer using batch chunks to save memory
- **FlattenList**: Flattens nested lists of tensors

```mermaid
flowchart TD
    subgraph "Debugging Flow"
        input["Input"] --> print1["PrintShape()"]
        print1 --> layers["Model Layers"]
        layers --> print2["PrintShape()"]
        print2 --> output["Output"]
    end
```

Sources: [trax/layers/core.py:310-323](trax/layers/core.py:310-323)

## Relationship with Reversible Layers

Layer combinators can be used with reversible layers to create memory-efficient models. The `ReversibleSerial` combinator, for example, enables training very deep networks with constant memory requirements.

```mermaid
flowchart LR
    subgraph "Reversible Architecture"
        direction LR
        input["Input"] --> revSerial["ReversibleSerial"]
        
        subgraph "ReversibleSerial"
            rev1["ReversibleLayer 1"] --> rev2["ReversibleLayer 2"]
            rev2 --> revN["ReversibleLayer N"]
        end
        
        revSerial --> output["Output"]
        
        note["Note: Can reconstruct<br/>activations during backward<br/>pass, saving memory"]
    end
```

Sources: [trax/layers/reversible.py:200-249](trax/layers/reversible.py:200-249)

## Summary

Layer combinators in Trax provide a powerful, flexible way to build neural networks by composing layers. The stack-based computation model, combined with combinators like `Serial`, `Parallel`, and `Branch`, enables the creation of complex architectures with clean, readable code.

Key benefits of using layer combinators:
- **Modularity**: Build complex models from simple components
- **Readability**: Express network architecture in a clear, functional style
- **Flexibility**: Combine layers in countless ways to implement creative architectures
- **Testability**: Test individual components independently
- **Efficiency**: Create memory-efficient models with reversible combinators

Understanding how to effectively use layer combinators is essential for building sophisticated models in Trax.

Sources: 
- [trax/layers/combinators.py:16-26](trax/layers/combinators.py:16-26)
- [trax/layers/base.py:45-95](trax/layers/base.py:45-95)

---


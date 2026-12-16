<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 4 Neural Network Architecture · fetched 2026-11-13 -->

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/networks/__init__.py](tensorforce/core/networks/__init__.py)
- [tensorforce/core/networks/auto.py](tensorforce/core/networks/auto.py)
- [tensorforce/core/networks/network.py](tensorforce/core/networks/network.py)

</details>



This page documents the neural network architecture system within Tensorforce. It explains how neural networks are structured, configured, and used to represent policies and value functions in reinforcement learning agents.

## Purpose and Role

Neural networks in Tensorforce serve as function approximators that map states to actions (policy networks) or estimate value functions. They are a key component in the agent architecture, sitting between state inputs and action outputs or value estimations.

For information about how these networks are used within specific agent implementations, see [Agent Implementations](#3).

Sources: [tensorforce/core/networks/network.py:28-111]()

## Network Class Hierarchy

Tensorforce implements a flexible neural network architecture system through a hierarchy of classes:

```mermaid
classDiagram
    class Network {
        <<abstract>>
        +output_spec()
        +internals_spec
        +apply(x, horizons, internals, deterministic, independent)
    }
    class LayerbasedNetwork {
        +registered_tensors_spec
        +invalid_layer_types()
        +submodule()
    }
    class LayeredNetwork {
        +layers
        +_parse_layers_spec()
        +_recursive_apply()
    }
    class AutoNetwork {
        +size
        +depth
        +final_size
        +final_depth
    }
    Network <|-- LayerbasedNetwork
    LayerbasedNetwork <|-- LayeredNetwork
    LayeredNetwork <|-- AutoNetwork
```

### Network Base Class

The `Network` abstract base class defines the core interface that all networks must implement:

- `output_spec()`: Returns the output tensor specification
- `internals_spec`: Property that returns specifications for internal states
- `apply()`: Processes inputs through the network and returns outputs

This base class ensures that all network implementations share a common interface for use by agents.

Sources: [tensorforce/core/networks/network.py:28-111]()

### LayerbasedNetwork

`LayerbasedNetwork` extends the base `Network` class to provide common functionality for networks built from individual layers:

- Manages registered tensors for inter-layer communication
- Handles layer submodules and their specifications
- Processes inputs through layers with proper tensor registration

This class serves as a foundation for constructing networks from Tensorforce layers.

Sources: [tensorforce/core/networks/network.py:113-268]()

### LayeredNetwork

`LayeredNetwork` provides a concrete implementation of `LayerbasedNetwork` that allows networks to be specified as a list of layer configurations:

- Parses layer specifications into a structured representation
- Implements the `apply()` method to process inputs through the layer structure
- Supports complex architectures with nested layer stacks

This is the default network type in Tensorforce, allowing for flexible network architectures through configuration.

Sources: [tensorforce/core/networks/network.py:271-437]()

### AutoNetwork

`AutoNetwork` extends `LayeredNetwork` to automatically configure network architectures based on input types and shapes:

- Determines appropriate layer types based on input ranks
- Handles embedding of boolean and integer inputs
- Automatically configures layer sizes and depths
- Supports optional RNN layers for sequential data

This network type simplifies configuration by inferring appropriate architectures for given inputs.

Sources: [tensorforce/core/networks/auto.py:22-177]()

## Network Configuration

### Network Configuration Flow

The following diagram illustrates how networks are configured and built in Tensorforce:

```mermaid
flowchart TD
    A["Agent Configuration"] --> B["Network Specification"]
    B --> C{"Network Type"}
    C -->|"auto"| D["AutoNetwork"]
    C -->|"layered/custom"| E["LayeredNetwork"]
    C -->|"keras"| F["KerasNetwork"]
    D --> G["Automatic Layer Creation"]
    E --> H["Parse Layer Specifications"]
    F --> I["Use Keras Model"]
    G --> J["Assembled Network"]
    H --> J
    I --> J
    J --> K["Register with Agent"]
```

Sources: [tensorforce/core/networks/__init__.py:24-27](), [tensorforce/core/networks/network.py:296-305](), [tensorforce/core/networks/auto.py:49-177]()

### LayeredNetwork Configuration

The `LayeredNetwork` can be configured using a list of layer specifications or a nested list for more complex architectures:

```
layers = [
    {"type": "dense", "size": 64},
    {"type": "relu"},
    {"type": "dense", "size": 64},
    {"type": "relu"}
]
```

Each layer specification is converted into a layer submodule during network initialization.

Sources: [tensorforce/core/networks/network.py:271-352]()

### AutoNetwork Configuration

`AutoNetwork` simplifies configuration by requiring only high-level parameters:

- `size`: The size of layers for processing individual state components
- `depth`: Number of layers per state component
- `final_size`: Layer size after concatenation of multiple state components
- `final_depth`: Number of layers after concatenation
- `rnn`: Whether to add an LSTM cell as the last layer

```
network = "auto"  # Use AutoNetwork
network_kwargs = {
    "size": 64,
    "depth": 2,
    "rnn": 10  # LSTM with horizon of 10
}
```

The network then automatically determines appropriate layer types based on input specifications.

Sources: [tensorforce/core/networks/auto.py:49-177]()

## Network Layer Processing

### Layer Processing Flow

This diagram shows how inputs flow through a layered network:

```mermaid
flowchart TD
    A["Input States"] --> B["Registered Tensors"]
    B --> C["Layer Processing"]
    C --> D{"Layer Type"}
    D -->|"MultiInputLayer"| E["Process Multiple Inputs"]
    D -->|"TemporalLayer"| F["Process with State History"]
    D -->|"NondeterministicLayer"| G["Apply with Deterministic Flag"]
    D -->|"Register"| H["Store Output in Registered Tensors"]
    D -->|"Standard Layer"| I["Standard Forward Pass"]
    E --> J["Combined Processing"]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K["Network Output"]
```

Sources: [tensorforce/core/networks/network.py:354-437]()

### Layer Types and Processing

The network architecture supports various layer types with specialized processing:

- **MultiInputLayer**: Processes tensors from multiple inputs
- **TemporalLayer**: Processes temporal data with internal state (e.g., RNN, LSTM)
- **NondeterministicLayer**: Applies processing based on a deterministic flag
- **Register**: Stores outputs in registered tensors for later use
- **Standard Layers**: Standard neural network layers like Dense, Conv2D, etc.

The `_recursive_apply` method in `LayeredNetwork` handles the flow of data through these different layer types.

Sources: [tensorforce/core/networks/network.py:374-437]()

## AutoNetwork Architecture Construction

### AutoNetwork Input Processing

```mermaid
flowchart TD
    A["Input Specification"] --> B{"Input Type"}
    B -->|"Boolean/Integer"| C["Add Embedding Layer"]
    B -->|"Continuous"| D["Skip Embedding"]
    C --> E{"Input Rank"}
    D --> E
    E -->|"0"| F["Flatten + Dense Layers"]
    E -->|"1"| G["Dense Layers"]
    E -->|"2"| H["Conv1D Layers"]
    E -->|"3"| I["Conv2D Layers"]
    F --> J["Pooling if Rank > 1"]
    G --> J
    H --> J
    I --> J
    J --> K["Register State Embedding"]
    
    L["Multiple States"] --> M["Retrieve State Embeddings"]
    M --> N["Concatenate"]
    N --> O["Final Dense Layers"]
    O --> P["Optional LSTM Layer"]
```

Sources: [tensorforce/core/networks/auto.py:84-173]()

The `AutoNetwork` constructs its architecture based on input specifications:

1. For each input state:
   - Retrieves the state tensor
   - Adds embedding layers for boolean and integer inputs
   - Selects appropriate layer types based on input rank:
     - Rank 0: Flatten followed by Dense
     - Rank 1: Dense layers
     - Rank 2: Conv1D layers
     - Rank 3: Conv2D layers
   - Applies pooling for inputs with rank > 1
   - Registers the state-specific embedding

2. For multiple input states:
   - Retrieves and concatenates all state embeddings
   - Applies final dense layers
   - Optionally adds an LSTM layer for temporal processing

This automatic construction simplifies network configuration for complex input spaces.

Sources: [tensorforce/core/networks/auto.py:84-173]()

## Integration with Agents

Neural networks in Tensorforce are used by agents primarily in two contexts:

1. **Policy Networks**: Map states to actions or action distributions
2. **Value Networks**: Estimate value functions (state values, action values, etc.)

```mermaid
flowchart TD
    A["Agent"] --> B["Model"]
    B --> C["Policy"]
    B --> D["Value Function"]
    C --> E["Policy Network"]
    D --> F["Value Network"]
    E --> G["Distribution"]
    G --> H["Actions"]
    F --> I["Value Estimates"]
```

The neural network architecture serves as a flexible foundation for implementing various reinforcement learning algorithms, allowing agents to adapt their behavior and value estimates through interaction with the environment.

The integration between networks and other components is handled within the agent's model, which coordinates the flow of information between networks, distributions, optimizers, and memory systems.

Sources: [tensorforce/core/networks/network.py:28-42]()

## Custom Networks

To create custom network architectures, users can:

1. Use the `LayeredNetwork` with custom layer configurations
2. Extend the `Network` or `LayerbasedNetwork` classes
3. Implement the required methods:
   - `output_spec()`
   - `apply()`

Custom networks allow for specialized architectures that may not be easily expressed through the standard configuration options.

Sources: [tensorforce/core/networks/network.py:28-111](), [tensorforce/core/networks/network.py:113-268]()

## Summary

The neural network architecture system in Tensorforce provides a flexible foundation for implementing various reinforcement learning algorithms:

- The base `Network` class defines a common interface
- `LayerbasedNetwork` and `LayeredNetwork` provide layered network capabilities
- `AutoNetwork` automatically configures network architecture based on inputs
- Multiple layer types support different processing needs
- Networks integrate with agents to implement policies and value functions

This modular design allows for a wide range of network architectures to be used within reinforcement learning agents, supporting both standard configurations and custom implementations.

---


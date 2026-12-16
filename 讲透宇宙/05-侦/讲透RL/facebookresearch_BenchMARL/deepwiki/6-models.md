<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 6 Models · fetched 2026-11-13 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/conf/model/layers/gnn.yaml](benchmarl/conf/model/layers/gnn.yaml)
- [benchmarl/conf/model/layers/mlp.yaml](benchmarl/conf/model/layers/mlp.yaml)
- [benchmarl/models/cnn.py](benchmarl/models/cnn.py)
- [benchmarl/models/common.py](benchmarl/models/common.py)
- [benchmarl/models/gnn.py](benchmarl/models/gnn.py)
- [benchmarl/models/mlp.py](benchmarl/models/mlp.py)
- [test/test_models.py](test/test_models.py)

</details>



Models in BenchMARL provide neural network architectures for multi-agent reinforcement learning algorithms. The model system handles the complexities of multi-agent scenarios including parameter sharing, centralized vs decentralized execution, and various input/output configurations. Models are configurable components that can be composed into sequences and support both policy networks and critic networks.

For information about how models integrate with algorithms, see [Algorithms](#4). For environment-specific model requirements, see [Environments](#5).

## Model System Architecture

BenchMARL's model system is built around a core abstraction that separates model configuration from model instantiation, enabling flexible composition and parameter sharing strategies.

```mermaid
graph TB
    subgraph "Core Abstractions"
        Model["Model<br/>(Abstract Base)"]
        ModelConfig["ModelConfig<br/>(Abstract Base)"]
        SequenceModel["SequenceModel<br/>(Composite)"]
        SequenceModelConfig["SequenceModelConfig<br/>(Composite)"]
    end
    
    subgraph "Concrete Models"
        Mlp["Mlp<br/>(benchmarl.models.mlp)"]
        Cnn["Cnn<br/>(benchmarl.models.cnn)"]
        Gnn["Gnn<br/>(benchmarl.models.gnn)"]
        Rnn["Rnn/Lstm/Gru<br/>(benchmarl.models.rnn)"]
        DeepSets["DeepSets<br/>(benchmarl.models.deepsets)"]
    end
    
    subgraph "Configuration Layer"
        MlpConfig["MlpConfig"]
        CnnConfig["CnnConfig"]
        GnnConfig["GnnConfig"]
        RnnConfig["RnnConfig/LstmConfig/GruConfig"]
        DeepSetsConfig["DeepSetsConfig"]
    end
    
    subgraph "Registry System"
        model_config_registry["model_config_registry<br/>(Global Registry)"]
        YAML["YAML Config Files<br/>(/conf/model/layers/)"]
    end
    
    ModelConfig --> Model
    SequenceModelConfig --> SequenceModel
    
    MlpConfig --> Mlp
    CnnConfig --> Cnn
    GnnConfig --> Gnn
    RnnConfig --> Rnn
    DeepSetsConfig --> DeepSets
    
    MlpConfig --> ModelConfig
    CnnConfig --> ModelConfig
    GnnConfig --> ModelConfig
    RnnConfig --> ModelConfig
    DeepSetsConfig --> ModelConfig
    
    model_config_registry --> MlpConfig
    model_config_registry --> CnnConfig
    model_config_registry --> GnnConfig
    model_config_registry --> RnnConfig
    model_config_registry --> DeepSetsConfig
    
    YAML --> model_config_registry
    
    SequenceModel --> Model
    SequenceModel --> Model
    SequenceModel --> Model
```

The `Model` class serves as the foundation for all neural network architectures in BenchMARL. Each model is instantiated per agent group and processes inputs for all agents in that group simultaneously.

**Key Model Properties:**
- `input_spec`: Defines the expected input tensor specifications
- `output_spec`: Defines the expected output tensor specifications  
- `agent_group`: The name of the agent group this model serves
- `n_agents`: Number of agents in the group
- `input_has_agent_dim`: Whether input tensors include an agent dimension
- `centralised`: Whether the model has full observability
- `share_params`: Whether to use shared parameters across agents

Sources: [benchmarl/models/common.py:50-205](), [test/test_models.py:22-81]()

## Multi-Agent Model Execution Patterns

BenchMARL models support different execution patterns based on centralization and parameter sharing strategies:

```mermaid
graph TD
    subgraph "Input Processing Patterns"
        AgentDim["input_has_agent_dim=True<br/>Shape: (batch, n_agents, features)"]
        GlobalDim["input_has_agent_dim=False<br/>Shape: (batch, features)"]
    end
    
    subgraph "Execution Strategies"
        Centralized["centralised=True<br/>Global Processing"]
        Decentralized["centralised=False<br/>Per-Agent Processing"]
    end
    
    subgraph "Parameter Strategies"
        Shared["share_params=True<br/>Single Parameter Set"]
        Independent["share_params=False<br/>Per-Agent Parameters"]
    end
    
    subgraph "Output Patterns"
        AgentOutput["output_has_agent_dim=True<br/>Shape: (batch, n_agents, out_features)"]
        GlobalOutput["output_has_agent_dim=False<br/>Shape: (batch, out_features)"]
    end
    
    AgentDim --> Centralized
    AgentDim --> Decentralized
    GlobalDim --> Centralized
    
    Centralized --> Shared
    Centralized --> Independent
    Decentralized --> Shared
    Decentralized --> Independent
    
    Shared --> AgentOutput
    Shared --> GlobalOutput
    Independent --> AgentOutput
    
    GlobalDim -.-> GlobalOutput
```

The `output_has_agent_dim` property is dynamically computed based on centralization and parameter sharing:

```python
def output_has_agent_dim(share_params: bool, centralised: bool) -> bool:
    if share_params and centralised:
        return False
    else:
        return True
```

Sources: [benchmarl/models/common.py:36-48](), [benchmarl/models/common.py:117-125]()

## Model Types and Composition

### Core Model Types

**Multi-Layer Perceptron (MLP)**
- Feedforward neural networks for vector inputs
- Supports both centralized and decentralized configurations
- Configurable layer sizes, activation functions, and normalization

**Convolutional Neural Network (CNN)**
- Processes image inputs of shape `(*batch, X, Y, C)`
- Combines convolutional layers with MLP layers
- Supports mixed input types (images + arrays)

**Graph Neural Network (GNN)**
- Processes multi-agent data as graphs
- Supports dynamic topology construction based on agent positions
- Configurable message passing architectures (GraphConv, GATv2Conv, etc.)

**Recurrent Neural Networks (RNN)**
- LSTM, GRU, and vanilla RNN variants
- Maintains hidden states across time steps
- Supports both stateful and stateless execution

Sources: [benchmarl/models/mlp.py:20-158](), [benchmarl/models/cnn.py:53-342](), [benchmarl/models/gnn.py:51-484]()

### Sequence Model Composition

The `SequenceModel` enables layered composition of different model types:

```mermaid
graph LR
    subgraph "SequenceModel Example"
        Input["Input<br/>TensorDict"] --> Layer1["CNN<br/>Image Processing"]
        Layer1 --> Intermediate1["Intermediate<br/>Features"]
        Intermediate1 --> Layer2["GNN<br/>Graph Processing"] 
        Layer2 --> Intermediate2["Intermediate<br/>Features"]
        Intermediate2 --> Layer3["MLP<br/>Final Processing"]
        Layer3 --> Output["Output<br/>TensorDict"]
    end
    
    subgraph "Configuration"
        SeqConfig["SequenceModelConfig"]
        ModelConfigs["model_configs: [CnnConfig, GnnConfig, MlpConfig]"]
        IntermediateSizes["intermediate_sizes: [feature_size1, feature_size2]"]
    end
    
    SeqConfig --> ModelConfigs
    SeqConfig --> IntermediateSizes
```

**Key Constraints:**
- GNN models must be first in sequence when using position/velocity keys
- Intermediate tensor specifications are automatically computed
- All models in sequence inherit centralization and parameter sharing settings

Sources: [benchmarl/models/common.py:207-237](), [benchmarl/models/common.py:388-533](), [test/test_models.py:100-121]()

## Model Configuration System

### YAML Configuration

Models are configured through YAML files in the `/conf/model/layers/` directory:

```yaml
# mlp.yaml
name: mlp
num_cells: [256, 256]
layer_class: torch.nn.Linear
activation_class: torch.nn.Tanh
activation_kwargs: null
norm_class: null
norm_kwargs: null
```

```yaml
# gnn.yaml  
name: gnn
topology: full
self_loops: False
gnn_class: torch_geometric.nn.conv.GraphConv
gnn_kwargs:
  aggr: "add"
position_key: null
pos_features: 0
velocity_key: null
vel_features: 0
exclude_pos_from_node_features: False
edge_radius: null
```

### Model Registry and Loading

```mermaid
graph TB
    subgraph "Configuration Flow"
        YAML_Files["YAML Config Files<br/>(/conf/model/layers/)"]
        Hydra["Hydra Framework"]
        Registry["model_config_registry"]
        ModelConfig_Instance["ModelConfig Instance"]
        Model_Instance["Model Instance"]
    end
    
    subgraph "Runtime Creation"
        get_from_yaml["ModelConfig.get_from_yaml()"]
        get_model["config.get_model()"]
        associated_class["config.associated_class()"]
    end
    
    YAML_Files --> Hydra
    Hydra --> Registry
    Registry --> get_from_yaml
    get_from_yaml --> ModelConfig_Instance
    ModelConfig_Instance --> get_model
    get_model --> associated_class
    associated_class --> Model_Instance
```

The model registry enables dynamic model loading and composition:

```python
# Example model creation
config = model_config_registry["mlp"].get_from_yaml()
model = config.get_model(
    input_spec=input_spec,
    output_spec=output_spec,
    agent_group="agents",
    n_agents=3,
    centralised=False,
    share_params=True,
    device="cpu"
)
```

Sources: [benchmarl/models/__init__.py](), [benchmarl/conf/model/layers/mlp.yaml:1-12](), [benchmarl/conf/model/layers/gnn.yaml:1-17](), [test/test_models.py:84-96]()

## Specialized Model Features

### Graph Neural Network Capabilities

GNN models provide advanced multi-agent interaction modeling:

**Topology Options:**
- `"full"`: Fully connected agent graph
- `"empty"`: No connections (self-loops only)  
- `"from_pos"`: Dynamic topology based on agent positions

**Edge Features:**
- Relative positions: `pos_node_1 - pos_node_2`
- Euclidean distances: computed automatically
- Relative velocities: `vel_node_1 - vel_node_2`

**Position-Based Graph Construction:**
```python
# Dynamic graph based on agent proximity
gnn_config = GnnConfig(
    topology="from_pos",
    position_key="pos", 
    edge_radius=2.0,
    pos_features=2
)
```

Sources: [benchmarl/models/gnn.py:48-484](), [test/test_models.py:289-388]()

### CNN Multi-Input Processing

CNN models handle heterogeneous input types:

**Input Categories:**
- **Images**: Tensors of shape `(*batch, X, Y, C)`
- **Arrays**: Tensors of shape `(*batch, F)`

**Processing Pipeline:**
1. Concatenate all image inputs along channel dimension
2. Process images through ConvNet layers
3. Concatenate all array inputs
4. Combine processed images and arrays
5. Feed combined features to MLP layers

Sources: [benchmarl/models/cnn.py:53-315]()

## Model Integration Patterns

### Algorithm Integration

Models are instantiated by algorithms based on their network requirements:

```mermaid
graph TB
    subgraph "Algorithm Model Usage"
        Algorithm["Algorithm<br/>(MAPPO, QMIX, etc.)"]
        PolicyModel["Policy Model<br/>Actor Network"]
        CriticModel["Critic Model<br/>Value Network"]
    end
    
    subgraph "Model Specifications"
        PolicySpec["Policy Spec<br/>action_spec output"]
        CriticSpec["Critic Spec<br/>value output"] 
        InputSpec["Input Spec<br/>observation_spec"]
    end
    
    subgraph "Configuration"
        ModelConfig["model_config"]
        CriticModelConfig["critic_model_config"]
    end
    
    Algorithm --> PolicyModel
    Algorithm --> CriticModel
    
    ModelConfig --> PolicyModel
    CriticModelConfig --> CriticModel
    
    InputSpec --> PolicyModel
    InputSpec --> CriticModel
    PolicySpec --> PolicyModel
    CriticSpec --> CriticModel
```

### Parameter Sharing

Models support parameter sharing through the `share_params_with()` method:

```python
# Create two identical models
model1 = config.get_model(...)
model2 = config.get_model(...)

# Share parameters
model1.share_params_with(model2)

# Now model2 uses model1's parameters
```

Sources: [benchmarl/models/common.py:165-187](), [test/test_models.py:225-287]()

## Testing and Validation

The model system includes comprehensive testing for various configurations:

**Test Coverage:**
- Forward pass shape validation for all model types
- Parameter sharing between identical models
- Multi-agent dimension handling
- Sequence model composition
- GNN edge attribute processing
- CNN multi-input processing

**Test Parameters:**
- `input_has_agent_dim`: [True, False]
- `centralised`: [True, False] 
- `share_params`: [True, False]
- `batch_size`: [(), (2,), (3, 2)]
- All registered model types and compositions

Sources: [test/test_models.py:1-452]()

---


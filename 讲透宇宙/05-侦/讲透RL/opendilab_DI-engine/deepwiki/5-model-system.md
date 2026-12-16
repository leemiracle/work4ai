<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 5 Model System · fetched 2026-11-13 -->

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/model/common/__init__.py](ding/model/common/__init__.py)
- [ding/model/common/encoder.py](ding/model/common/encoder.py)
- [ding/model/common/head.py](ding/model/common/head.py)
- [ding/model/common/utils.py](ding/model/common/utils.py)
- [ding/model/template/acer.py](ding/model/template/acer.py)
- [ding/model/template/maqac.py](ding/model/template/maqac.py)
- [ding/model/template/tests/test_maqac.py](ding/model/template/tests/test_maqac.py)
- [ding/model/template/vae.py](ding/model/template/vae.py)
- [ding/model/wrapper/model_wrappers.py](ding/model/wrapper/model_wrappers.py)
- [ding/model/wrapper/test_model_wrappers.py](ding/model/wrapper/test_model_wrappers.py)
- [ding/policy/r2d2_gtrxl.py](ding/policy/r2d2_gtrxl.py)
- [ding/torch_utils/network/__init__.py](ding/torch_utils/network/__init__.py)
- [ding/torch_utils/network/gtrxl.py](ding/torch_utils/network/gtrxl.py)
- [ding/torch_utils/network/tests/test_gtrxl.py](ding/torch_utils/network/tests/test_gtrxl.py)
- [ding/torch_utils/network/tests/test_merge.py](ding/torch_utils/network/tests/test_merge.py)
- [dizoo/classic_control/cartpole/config/cartpole_ngu_config.py](dizoo/classic_control/cartpole/config/cartpole_ngu_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)
- [dizoo/tabmwp/envs/tabmwp_env.py](dizoo/tabmwp/envs/tabmwp_env.py)
- [dizoo/tabmwp/envs/utils.py](dizoo/tabmwp/envs/utils.py)

</details>



The Model System in DI-engine provides the neural network architecture components and utilities for building, configuring, and extending reinforcement learning models. It serves as the foundation for defining the neural network structures used by policies to implement various reinforcement learning algorithms.

This page covers the core components of the Model System, how they are structured, and how they can be combined to create models for different reinforcement learning tasks. For information about how to use these models in reinforcement learning algorithms, see the [Policy System](#4).

## Core Architecture

The Model System consists of four main components:

```mermaid
graph TD
    subgraph "Model System Core Components"
        MT["Model Templates"] --- EN["Encoders"]
        MT --- HD["Heads"]
        MT --- MW["Model Wrappers"]
        
        EN --- HD
        HD --- MW
    end
    
    MT --- UT["Utility Functions"]
    
    subgraph "DI-engine Framework"
        PS["Policy System"] --- MT
    end
    
    style MT fill:none
    style EN fill:none
    style HD fill:none
    style MW fill:none
    style UT fill:none
    style PS fill:none
```

- **Encoders**: Process raw observations (like images or state vectors) into meaningful embeddings
- **Heads**: Transform embeddings into appropriate outputs (like Q-values or action probabilities)
- **Model Wrappers**: Add functionality to models without modifying their core implementation
- **Model Templates**: Pre-configured combinations of encoders and heads for common RL algorithms

The typical flow for model construction and usage is:

```mermaid
graph LR
    subgraph "Model Construction and Usage Flow"
        CONFIG["Configuration"] -->|defines| TEMPLATE["Model Template"]
        TEMPLATE -->|combines| ENCODER["Encoder"]
        TEMPLATE -->|combines| HEAD["Head"]
        ENCODER --- HEAD
        HEAD -->|wrapped by| WRAPPER["Model Wrapper(s)"]
        WRAPPER -->|used by| POLICY["Policy"]
    end
    
    style CONFIG fill:none
    style TEMPLATE fill:none
    style ENCODER fill:none
    style HEAD fill:none
    style WRAPPER fill:none
    style POLICY fill:none
```

Sources:
- [ding/model/common/__init__.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/__init__.py)
- [ding/model/wrapper/model_wrappers.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/wrapper/model_wrappers.py)
- [ding/model/common/utils.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/utils.py)

## Encoders

Encoders transform raw observations (like states or images) into embedding vectors that can be further processed by other network components. The encoder type is chosen based on the observation structure.

### Encoder Types and Structure

```mermaid
classDiagram
    class Encoder {
        <<interface>>
        +forward(observation) embedding
    }
    
    class ConvEncoder {
        +obs_shape: Sequence
        +hidden_size_list: Sequence
        +activation: nn.Module
        +kernel_size: Sequence
        +stride: Sequence
        +padding: Sequence
        +layer_norm: bool
        +norm_type: str
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    class FCEncoder {
        +obs_shape: int
        +hidden_size_list: Sequence
        +res_block: bool
        +activation: nn.Module
        +norm_type: str
        +dropout: float
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    class IMPALAConvEncoder {
        +obs_shape: Sequence
        +channels: Sequence
        +outsize: int
        +scale_ob: float
        +nblock: int
        +final_relu: bool
        +forward(x: torch.Tensor) torch.Tensor
    }
    
    Encoder <|-- ConvEncoder
    Encoder <|-- FCEncoder
    Encoder <|-- IMPALAConvEncoder
```

1. **ConvEncoder**: Processes 2D image observations using convolutional neural networks
   - Used for: Image-based environments (like Atari games)
   - Key parameters: Observation shape, channel sizes, kernel sizes, strides

2. **FCEncoder**: Processes 1D vector observations using fully-connected networks
   - Used for: Low-dimensional state spaces (like classic control problems)
   - Key parameters: Observation shape, hidden sizes, whether to use residual blocks

3. **IMPALAConvEncoder**: A specialized CNN encoder used in the IMPALA algorithm
   - Used for: Complex visual environments requiring scalable distributed training
   - Key parameters: Observation shape, channels, number of residual blocks

Sources:
- [ding/model/common/encoder.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/encoder.py)

### Example Usage

When creating a model configuration, you specify the encoder type and parameters based on your observation space:

```python
# For an image-based environment (ConvEncoder)
model_config = {
    'obs_shape': (4, 84, 84),  # (channel, height, width)
    'hidden_size_list': [32, 64, 64, 128],
    'activation': 'ReLU',
    'kernel_size': [8, 4, 3],
    'stride': [4, 2, 1]
}

# For a vector-based environment (FCEncoder)
model_config = {
    'obs_shape': 4,  # 4-dimensional state vector
    'hidden_size_list': [64, 64, 128],
    'activation': 'ReLU'
}
```

## Heads

Heads transform the embeddings from encoders into outputs appropriate for the RL algorithm, such as Q-values, policy logits, or value estimates. Different heads are optimized for different types of algorithms and action spaces.

### Head Types and Structure

```mermaid
classDiagram
    class Head {
        <<interface>>
        +forward(embedding) output
    }
    
    class DiscreteHead {
        +hidden_size: int
        +output_size: int
        +layer_num: int
        +activation: nn.Module
        +norm_type: str
        +forward(x: torch.Tensor) Dict
    }
    
    class DistributionHead {
        +hidden_size: int
        +output_size: int
        +n_atom: int
        +v_min: float
        +v_max: float
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class RainbowHead {
        +hidden_size: int
        +output_size: int
        +n_atom: int
        +v_min: float
        +v_max: float
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class QRDQNHead {
        +hidden_size: int
        +output_size: int
        +num_quantiles: int
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    class BranchingHead {
        +hidden_size: int
        +num_branches: int
        +action_bins_per_branch: int
        +activation: nn.Module
        +forward(x: torch.Tensor) Dict
    }
    
    Head <|-- DiscreteHead
    Head <|-- DistributionHead
    Head <|-- RainbowHead
    Head <|-- QRDQNHead
    Head <|-- BranchingHead
```

1. **DiscreteHead**: Generates Q-values or action logits for discrete action spaces
   - Used for: DQN, PPO with discrete actions
   - Output: Action logits

2. **DistributionHead**: Generates a distribution over Q-values for distributional RL
   - Used for: C51 algorithm
   - Output: Value distribution represented by atoms

3. **RainbowHead**: Combines advantages of dueling architecture and distributional RL
   - Used for: Rainbow DQN
   - Output: Value distribution with dueling architecture

4. **QRDQNHead**: Implementation for Quantile Regression DQN
   - Used for: QR-DQN algorithm
   - Output: Quantile values representing the value distribution

5. **BranchingHead**: For high-dimensional discrete action spaces with independent dimensions
   - Used for: Branching DQN
   - Output: Value function for each action dimension

Sources:
- [ding/model/common/head.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/head.py)

### Head Selection

The choice of head depends on:
1. The action space (discrete vs. continuous)
2. The reinforcement learning algorithm
3. Whether you need distributional properties

## Model Wrappers

Model wrappers extend model functionality without modifying the core implementation. They "wrap" an existing model and intercept method calls, adding behavior before or after the model's methods execute.

### Wrapper Types and Hierarchy

```mermaid
classDiagram
    class IModelWrapper {
        <<interface>>
        +__init__(model)
        +forward(*args, **kwargs)
        +reset(data_id)
    }
    
    class BaseModelWrapper {
        No additional functionality
    }
    
    class HiddenStateWrapper {
        +state_num: int
        +save_prev_state: bool
        +init_fn: Callable
        +_state: Dict
        +forward(data, data_id) Dict
        +reset(state, state_id) None
    }
    
    class ActionSamplingWrappers {
        <<group>>
        MultinomialSampleWrapper
        ArgmaxSampleWrapper
        EpsGreedySampleWrapper
        ReparamSampleWrapper
    }
    
    class TransformerWrappers {
        <<group>>
        TransformerInputWrapper
        TransformerSegmentWrapper
        TransformerMemoryWrapper
    }
    
    class ActionNoiseWrapper {
        +noise_type: str
        +noise_kwargs: Dict
        +noise_range: Dict
        +action_range: Dict
        +forward(*args, **kwargs) Dict
    }
    
    IModelWrapper <|-- BaseModelWrapper
    IModelWrapper <|-- HiddenStateWrapper
    IModelWrapper <|-- ActionSamplingWrappers
    IModelWrapper <|-- TransformerWrappers
    IModelWrapper <|-- ActionNoiseWrapper
```

1. **HiddenStateWrapper**: Maintains hidden state for RNN-based models
   - Used for: Recurrent policies (e.g., R2D2, DRQN)
   - Key feature: Manages hidden states across time steps

2. **Action Sampling Wrappers**: Implement different strategies for selecting actions
   - **ArgmaxSampleWrapper**: Selects the highest probability action (greedy)
   - **MultinomialSampleWrapper**: Samples actions based on their probabilities
   - **EpsGreedySampleWrapper**: Implements epsilon-greedy exploration
   - **ReparamSampleWrapper**: For continuous action spaces with reparameterization trick

3. **Transformer Wrappers**: Special wrappers for transformer architectures
   - **TransformerInputWrapper**: Manages input sequences for transformers
   - **TransformerSegmentWrapper**: Handles segmentation of long sequences
   - **TransformerMemoryWrapper**: Manages memory for transformer models

4. **ActionNoiseWrapper**: Adds noise to actions for exploration in continuous spaces
   - Used for: Algorithms like DDPG and TD3
   - Key feature: Supports different noise types (Gaussian, OU noise)

Sources:
- [ding/model/wrapper/model_wrappers.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/wrapper/model_wrappers.py)

### Common Wrapper Stacks

Different policies require different wrapper stacks:

```mermaid
graph LR
    subgraph "DQN Wrapper Stack"
        DQNBase["DQN Base Model"] --> ArgmaxEval["ArgmaxSampleWrapper<br>(Evaluation)"]
        DQNBase --> EpsCollect["EpsGreedySampleWrapper<br>(Collection)"]
    end
    
    subgraph "Recurrent Policy Wrapper Stack"
        RNNBase["R2D2 Base Model"] --> HiddenState["HiddenStateWrapper"]
        HiddenState --> ArgmaxEvalRNN["ArgmaxSampleWrapper<br>(Evaluation)"]
        HiddenState --> EpsCollectRNN["EpsGreedySampleWrapper<br>(Collection)"]
    end
    
    subgraph "Transformer Policy Wrapper Stack"
        TransBase["GTrXL Base Model"] --> TransInput["TransformerInputWrapper"]
        TransInput --> TransSegment["TransformerSegmentWrapper"]
        TransSegment --> TransMemory["TransformerMemoryWrapper"]
        TransMemory --> ArgmaxEvalTrans["ArgmaxSampleWrapper<br>(Evaluation)"]
    end
    
    style DQNBase fill:none
    style ArgmaxEval fill:none
    style EpsCollect fill:none
    style RNNBase fill:none
    style HiddenState fill:none
    style ArgmaxEvalRNN fill:none
    style EpsCollectRNN fill:none
    style TransBase fill:none
    style TransInput fill:none
    style TransSegment fill:none
    style TransMemory fill:none
    style ArgmaxEvalTrans fill:none
```

Wrappers are applied using the `model_wrap` function:

```python
from ding.model import model_wrap

# Create evaluation model (greedy action selection)
eval_model = model_wrap(
    model,
    wrapper_name='argmax_sample'
)

# Create collection model (epsilon-greedy exploration)
collect_model = model_wrap(
    model,
    wrapper_name='eps_greedy_sample'
)

# For recurrent models, add hidden state management
rnn_model = model_wrap(
    model,
    wrapper_name='hidden_state',
    state_num=env_num,
    save_prev_state=True
)
```

Sources:
- [ding/policy/r2d2_gtrxl.py:127-174](https://github.com/opendilab/DI-engine/blob/main/ding/policy/r2d2_gtrxl.py#L127-L174)

## Model Templates

Model templates provide pre-configured combinations of encoders and heads for common RL algorithms. They abstract away the details of constructing neural networks for specific algorithms.

### Standard Model Structure

```mermaid
graph TD
    subgraph "Standard Model Structure"
        Input["Observations"] --> Encoder["Encoder Component"]
        Encoder --> Embedding["Embedding Vector"]
        Embedding --> Head["Head Component"]
        Head --> Output["Output<br>(Q-values, Actions, etc.)"]
    end
    
    style Input fill:none
    style Encoder fill:none
    style Embedding fill:none
    style Head fill:none
    style Output fill:none
```

### Example Templates

1. **DQN Template**:
   - Encoder: ConvEncoder or FCEncoder based on observation shape
   - Head: DiscreteHead for Q-values

2. **Rainbow Template**:
   - Encoder: ConvEncoder or FCEncoder
   - Head: RainbowHead for distributional Q-values

3. **GTrXL Template** (for transformers):
   - Encoder: GTrXL network
   - Head: DiscreteHead for Q-values

4. **MAQAC Template** (Multi-Agent Q-Value Actor-Critic):
   - Encoder: Custom encoders for agent and global states
   - Heads: Separate heads for actor (DiscreteHead) and critic (DiscreteHead)

Sources:
- [ding/model/template/maqac.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/maqac.py)
- [ding/model/template/vae.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/vae.py)

## Creating and Using Models

The model system provides a flexible framework for creating and using models in reinforcement learning algorithms.

### Model Creation Process

```mermaid
graph LR
    subgraph "Model Creation Process"
        Config["Configuration Dict"] --> CreateModel["create_model Function"]
        CreateModel --> ImportModule["Import Model Module"]
        ImportModule --> BuildModel["Build Model<br>Using MODEL_REGISTRY"]
        BuildModel --> Model["Neural Network Model"]
    end
    
    style Config fill:none
    style CreateModel fill:none
    style ImportModule fill:none
    style BuildModel fill:none
    style Model fill:none
```

The `create_model` function in `ding/model/common/utils.py` is the primary entry point for creating models:

```python
from ding.model.common.utils import create_model
from easydict import EasyDict

# Define a model configuration
model_config = EasyDict({
    'import_names': ['ding.model.template.q_learning'],
    'type': 'dqn',
    'obs_shape': 4,
    'action_shape': 2,
})

# Create the model
model = create_model(model_config)
```

The model can then be wrapped for different purposes (evaluation, collection) and used in a policy.

### Integration with Policy System

The Model System integrates with the Policy System, providing the neural network components needed by policies to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Policy-Model Integration"
        Config["Policy Configuration"] --> Policy["Policy Instance"]
        
        Policy --> LModel["Learn Model"]
        Policy --> CModel["Collect Model"]
        Policy --> EModel["Eval Model"]
        
        LModel --> Wrapped1["Wrapped with<br>Learning Wrappers"]
        CModel --> Wrapped2["Wrapped with<br>Collection Wrappers"]
        EModel --> Wrapped3["Wrapped with<br>Evaluation Wrappers"]
    end
    
    style Config fill:none
    style Policy fill:none
    style LModel fill:none
    style CModel fill:none
    style EModel fill:none
    style Wrapped1 fill:none
    style Wrapped2 fill:none
    style Wrapped3 fill:none
```

Source:
- [ding/model/common/utils.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/common/utils.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](https://github.com/opendilab/DI-engine/blob/main/dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)

## Advanced Models

The Model System also supports advanced neural network architectures for specialized reinforcement learning algorithms.

### Transformer-Based Models (GTrXL)

For problems requiring long-term dependencies, DI-engine implements the Gated Transformer-XL (GTrXL) architecture:

```mermaid
graph TD
    subgraph "GTrXL Architecture"
        Input["Input Sequence"] --> PosEmbed["Positional Embedding"]
        
        PosEmbed --> GTrXLLayer1["GTrXL Layer 1"]
        GTrXLLayer1 --> GTrXLLayer2["GTrXL Layer 2"]
        GTrXLLayer2 --> GTrXLLayer3["GTrXL Layer 3"]
        
        GTrXLLayer1 -- "Memory" --> Mem1["Layer 1 Memory"]
        GTrXLLayer2 -- "Memory" --> Mem2["Layer 2 Memory"]
        GTrXLLayer3 -- "Memory" --> Mem3["Layer 3 Memory"]
        
        GTrXLLayer3 --> Output["Output Embedding"]
    end
    
    subgraph "Layer Structure"
        In["Layer Input"] --> LN1["LayerNorm"]
        LN1 --> Attention["Multi-Head Attention"]
        Attention --> GRU1["GRU Gating Unit"]
        GRU1 --> LN2["LayerNorm"]
        LN2 --> MLP["MLP"]
        MLP --> GRU2["GRU Gating Unit"]
        GRU2 --> Out["Layer Output"]
    end
    
    style Input fill:none
    style PosEmbed fill:none
    style GTrXLLayer1 fill:none
    style GTrXLLayer2 fill:none
    style GTrXLLayer3 fill:none
    style Mem1 fill:none
    style Mem2 fill:none
    style Mem3 fill:none
    style Output fill:none
    style In fill:none
    style LN1 fill:none
    style Attention fill:none
    style GRU1 fill:none
    style LN2 fill:none
    style MLP fill:none
    style GRU2 fill:none
    style Out fill:none
```

GTrXL models are used with special wrappers and configurations to effectively handle memory and sequence data.

Sources:
- [ding/torch_utils/network/gtrxl.py](https://github.com/opendilab/DI-engine/blob/main/ding/torch_utils/network/gtrxl.py)
- [dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py](https://github.com/opendilab/DI-engine/blob/main/dizoo/classic_control/cartpole/config/cartpole_r2d2_gtrxl_config.py)

### Multi-Agent Models

For multi-agent reinforcement learning, DI-engine provides specialized model templates like MAQAC (Multi-Agent Q-Value Actor-Critic):

```mermaid
graph TD
    subgraph "MAQAC Model Architecture"
        AgentObs["Agent Observations"] --> AgentEncoder["Agent Encoder"]
        GlobalObs["Global Observations"] --> GlobalEncoder["Global Encoder"]
        
        AgentEncoder --> ActorHead["Actor Head<br>(DiscreteHead/RegressionHead)"]
        GlobalEncoder --> CriticHead["Critic Head<br>(DiscreteHead/RegressionHead)"]
        
        ActorHead --> Actions["Actions"]
        CriticHead --> QValues["Q-Values"]
    end
    
    style AgentObs fill:none
    style GlobalObs fill:none
    style AgentEncoder fill:none
    style GlobalEncoder fill:none
    style ActorHead fill:none
    style CriticHead fill:none
    style Actions fill:none
    style QValues fill:none
```

Sources:
- [ding/model/template/maqac.py](https://github.com/opendilab/DI-engine/blob/main/ding/model/template/maqac.py)

## Conclusion

The Model System in DI-engine provides a flexible and modular framework for creating neural network models for reinforcement learning. By combining encoders, heads, and model wrappers, users can easily configure and customize models for a wide range of reinforcement learning algorithms and environments.

Key benefits of the Model System include:
- Modular design that promotes code reuse and customization
- Pre-configured templates for common RL algorithms
- Support for advanced architectures like transformers
- Integration with the Policy System for implementing RL algorithms

For more information on how to use these models in reinforcement learning algorithms, see the [Policy System](#4) documentation.

---


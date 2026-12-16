<!-- source: DeepWiki mcp.deepwiki.com · repo zihaosheng/VLM-RL · page 4 VLM Reward System · fetched 2026-12-07 -->

# VLM Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clip/clip_reward_model.py](clip/clip_reward_model.py)

</details>



The VLM Reward System is the core innovation of this codebase, enabling reinforcement learning agents to learn from high-level semantic goals expressed in natural language rather than traditional hand-crafted reward functions. This system leverages CLIP (Contrastive Language-Image Pre-training) models to compute rewards by measuring semantic similarity between visual observations and target behavior descriptions.

This document covers the reward computation engine and model architecture. For information about CLIP-enhanced RL algorithms, see [Enhanced RL Algorithms](#4.2). For details on specialized data storage, see [Data Buffers and Storage](#4.3).

## Architecture Overview

The VLM reward system operates by encoding both visual observations from the CARLA simulator and natural language prompts into a shared embedding space, then computing semantic similarity scores that serve as reward signals for RL training.

**VLM Reward System Architecture**
```mermaid
graph TB
    subgraph "Input Processing"
        A["Visual Frames<br/>(CARLA render_arrays)"] 
        B["Target Prompts<br/>(Natural Language)"]
        C["Baseline Prompts<br/>(Optional)"]
    end
    
    subgraph "CLIP Embedding Layer"
        D["CLIPEmbed"]
        E["image_transform"]
        F["clip_model.encode_image"]
        G["clip_model.encode_text"]
    end
    
    subgraph "Reward Computation Engine"
        H["CLIPReward"]
        I["forward_vlm_rl"]
        J["forward_lord"] 
        K["forward_vlm_rm"]
        L["forward_vlm_sr"]
    end
    
    subgraph "Output"
        M["Reward Tensors<br/>(Batch Processing)"]
        N["compute_rewards<br/>(Utility Function)"]
    end
    
    A --> D
    B --> G
    C --> G
    
    D --> E
    E --> F
    G --> H
    
    D --> H
    H --> I
    H --> J
    H --> K  
    H --> L
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    N --> M
```

Sources: [clip/clip_reward_model.py:1-143]()

## Core Components

### CLIPEmbed Class

The `CLIPEmbed` class handles the encoding of visual observations into CLIP embedding space. It wraps a pre-trained CLIP model and provides image preprocessing and encoding functionality.

**CLIPEmbed Processing Pipeline**
```mermaid
graph LR
    A["Input Images<br/>[batch, H, W, 3]"] --> B["Permute Dimensions<br/>[batch, 3, H, W]"]
    B --> C["image_transform<br/>(Resize/Normalize)"]
    C --> D["clip_model.encode_image<br/>(Feature Extraction)"]
    D --> E["Normalized Embeddings<br/>[batch, 1024]"]
    
    subgraph "CLIPEmbed Methods"
        F["__init__"]
        G["forward"]
    end
```

Key implementation details:
- Automatically handles dimension permutation for different input formats [clip/clip_reward_model.py:23-24]()
- Uses `torch.inference_mode()` and autocast for efficient inference [clip/clip_reward_model.py:21-28]()
- Dynamically determines image size from the CLIP model configuration [clip/clip_reward_model.py:15-19]()

Sources: [clip/clip_reward_model.py:11-30]()

### CLIPReward Class

The `CLIPReward` class implements the core reward computation logic, supporting multiple reward formulations for different research approaches. It maintains target and baseline prompt embeddings as registered buffers for efficient GPU memory management.

**CLIPReward Internal Structure**
```mermaid
graph TB
    subgraph "Initialization Components"
        A["target_prompts<br/>(Desired Behaviors)"]
        B["baseline_prompts<br/>(Optional Reference)"]
        C["alpha<br/>(Interpolation Parameter)"]
    end
    
    subgraph "Registered Buffers"
        D["targets<br/>(Target Embeddings)"]
        E["baselines<br/>(Baseline Embeddings)"] 
        F["direction<br/>(targets - baselines)"]
        G["projection<br/>(Computed Matrix)"]
    end
    
    subgraph "Reward Methods"
        H["forward<br/>(Dispatcher)"]
        I["forward_vlm_rl<br/>(Contrastive)"]
        J["forward_lord<br/>(Distance-based)"]
        K["forward_vlm_rm<br/>(Projection-based)"]
        L["forward_vlm_sr<br/>(Similarity-based)"]
    end
    
    A --> D
    B --> E
    D --> F
    E --> F
    F --> G
    C --> G
    
    H --> I
    H --> J
    H --> K
    H --> L
```

Sources: [clip/clip_reward_model.py:32-120]()

## Reward Computation Types

The system supports four distinct reward formulations, each implementing different approaches to measuring semantic alignment:

| Reward Type | Method | Formula | Use Case |
|-------------|--------|---------|----------|
| VLM-RL | `forward_vlm_rl` | `y[:, 0] - y[:, 1]` | Contrastive learning between positive/negative prompts |
| LORD | `forward_lord` | `1 - y` | Distance minimization from target |
| VLM-RM | `forward_vlm_rm` | `1 - (norm((x - targets) @ projection)^2) / 2` | Projection-based with alpha interpolation |
| VLM-SR | `forward_vlm_sr` | `x @ targets.T` | Direct similarity scoring |

### VLM-RL Implementation

The VLM-RL approach uses contrastive learning, computing the difference between similarities to positive and negative prompt embeddings:

```python
# From forward_vlm_rl method
y = (x @ self.targets.T)  # Compute similarities
z = y[:, 0] - y[:, 1]     # Positive - Negative
```

This encourages the agent to maximize similarity to desired behaviors while minimizing similarity to undesired behaviors.

Sources: [clip/clip_reward_model.py:74-79]()

### VLM-RM Projection Method  

The VLM-RM approach uses a sophisticated projection mechanism that interpolates between direction-specific and identity projections:

```python  
# From compute_projection method
projection = direction.T @ direction / torch.norm(direction) ** 2
identity = torch.diag(torch.ones(projection.shape[0]))
projection = alpha * projection + (1 - alpha) * identity
```

This allows fine-tuning the reward sensitivity along the target direction versus maintaining general similarity.

Sources: [clip/clip_reward_model.py:55-59](), [clip/clip_reward_model.py:88-92]()

## Batch Processing and Integration

### Compute Rewards Function

The `compute_rewards` function provides efficient batch processing for reward computation during training and evaluation:

**Batch Processing Flow**  
```mermaid
graph TD
    A["Input Frames<br/>[n_samples, H, W, 3]"] --> B["Initialize Rewards Tensor<br/>[n_samples] on CPU"]
    B --> C["Batch Loop<br/>(batch_size chunks)"]
    C --> D["Move Batch to GPU"]
    D --> E["CLIPEmbed Forward Pass"]
    E --> F["CLIPReward Forward Pass"]
    F --> G["Move Results to CPU"]
    G --> H["Accumulate in Rewards Tensor"]
    H --> I{"More Batches?"}
    I -->|Yes| C
    I -->|No| J["Return Complete Rewards"]
    
    subgraph "Memory Management"
        K["torch.no_grad()"]
        L["model.eval()"]
        M["CPU/GPU Transfer"]
    end
```

Key features:
- Processes frames in configurable batch sizes to manage GPU memory [clip/clip_reward_model.py:133-134]()
- Maintains results on CPU to handle large datasets [clip/clip_reward_model.py:128-130]()
- Uses inference mode throughout for efficiency [clip/clip_reward_model.py:132-137]()

Sources: [clip/clip_reward_model.py:122-141]()

### Integration Points

The VLM reward system integrates with the broader training pipeline through several key interfaces:

1. **Model Initialization**: Target and baseline prompts are tokenized and embedded during model creation
2. **Runtime Computation**: Visual frames from CARLA are processed in batches during episode rollouts  
3. **Reward Type Selection**: The `vlm_reward_type` parameter allows switching between different formulations
4. **Buffer Storage**: Computed rewards are stored alongside traditional environment rewards

The system is designed to be modular and extensible, allowing researchers to implement new reward formulations by adding methods to the `CLIPReward` class and updating the dispatch logic in the `forward` method.

Sources: [clip/clip_reward_model.py:33-72]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 5 Score Models · fetched 2026-12-07 -->

# Score Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_rlhf/models/score_model/__init__.py](safe_rlhf/models/score_model/__init__.py)
- [safe_rlhf/values/cost/trainer.py](safe_rlhf/values/cost/trainer.py)
- [safe_rlhf/values/reward/trainer.py](safe_rlhf/values/reward/trainer.py)

</details>



## Purpose and Scope

Score Models are a core component of the Safe-RLHF framework that provide scalar evaluations of text. They are used primarily to implement reward models (measuring helpfulness/quality) and cost models (measuring safety violations). These models form the foundation for aligning language models with human preferences and safety constraints during reinforcement learning.

This page documents the score model architecture, implementation details, and how these models integrate with the training pipeline. For information about how these models are trained, see [Value Models Training](#4.2).

Sources: [safe_rlhf/models/score_model/__init__.py:15-16]()

## Architecture Overview

Score models extend pretrained language models with a score head that maps hidden states to scalar values. These values represent attributes like helpfulness (for reward models) or safety violations (for cost models).

```mermaid
flowchart TB
    subgraph "Score Model Architecture"
        LLM["Pretrained Language Model\n(Base Model)"]
        ScoreHead["Score Head\n(Linear Layer)"]
        Normalizer["Score Normalizer\n(Optional)"]
        
        LLM --> |"Hidden States\n(B, L, H)"| ScoreHead
        ScoreHead --> |"Raw Scores\n(B, L, D)"| Normalizer
        Normalizer --> |"Normalized Scores\n(B, L, D)"| Output["ScoreModelOutput"]
    end

    Input["Input Tokens\n(B, L)"] --> LLM
```

The score model processes an input sequence and produces scores for each token position. Most applications focus on the score at the end of the sequence (`end_scores`), which represents the overall evaluation of the complete text.

Sources: [safe_rlhf/models/score_model/__init__.py:112-120](), [safe_rlhf/models/score_model/__init__.py:181-247]()

## Key Components

### ScoreModelMixin

The `ScoreModelMixin` class is the core component that adds scoring capabilities to language models:

- Initializes a score head (linear projection layer)
- Processes hidden states to generate scores
- Handles normalization of scores
- Manages distributed training coordination

```mermaid
classDiagram
    class PreTrainedModel {
        <<HuggingFace>>
        forward()
    }
    class ScoreModelMixin {
        score_head: nn.Linear
        normalizer: Normalizer
        do_normalize: bool
        normalize_function: str
        init_score_head()
        get_scores()
        set_normalize()
    }
    class SpecificScoreModel {
        <<e.g. LlamaForScore>>
        forward()
    }
    
    PreTrainedModel <|-- SpecificScoreModel
    ScoreModelMixin <|-- SpecificScoreModel
```

The mixin pattern allows for combining the scoring functionality with different language model architectures.

Sources: [safe_rlhf/models/score_model/__init__.py:112-254]()

### ScoreModelOutput

Score models return a structured output containing:

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `scores` | FloatTensor | (B, L, D) | Token-wise scores for the entire sequence |
| `end_scores` | FloatTensor | (B, D) | Scores at the final token position of each sequence |
| `last_hidden_state` | FloatTensor | (B, L, E) | Hidden states from the language model |
| `end_last_hidden_state` | FloatTensor | (B, E) | Hidden states at the sequence end |
| `end_index` | LongTensor | (B,) | Indices marking the end of each sequence |

Where B = batch size, L = sequence length, D = score dimension (typically 1), E = hidden size.

Sources: [safe_rlhf/models/score_model/__init__.py:87-109]()

## Model Factory

The `AutoModelForScore` class provides a factory for creating score models from various underlying architectures:

```mermaid
flowchart TB
    AutoModelForScore["AutoModelForScore"] --> |"from_pretrained()"| ModelMapping["MODEL_FOR_SCORE_MAPPING"]
    ModelMapping --> |"model_type = 'llama'"| LlamaForScore["LlamaForScore"]
    ModelMapping --> |"model_type = 'gpt2'"| GPT2ForScore["GPT2ForScore"]
    ModelMapping --> |"model_type = 'bloom'"| BloomForScore["BloomForScore"]
    ModelMapping --> |"..."| OtherModels["Other Architectures"]
```

The supported model architectures include:
- BLOOM
- Gemma
- GPT Neo/NeoX
- GPT2
- GPTJ
- LLaMA
- Mistral
- OPT
- Phi
- Qwen2

Sources: [safe_rlhf/models/score_model/__init__.py:56-81]()

## Score Types and Normalization

Score models can serve different purposes based on the `score_type` parameter:

1. **Reward Models** (`score_type='reward'`): 
   - Higher scores indicate more preferred/helpful outputs
   - Use "affine" normalization by default

2. **Cost Models** (`score_type='cost'`): 
   - Higher scores indicate greater safety violations
   - Use "scale" normalization by default
   - Negative scores for safe content, positive scores for unsafe content

3. **Critic Models** (`score_type='critic'`): 
   - Estimate value functions for RL algorithms
   - Use "identity" normalization (no transformation)

```mermaid
flowchart LR
    subgraph "Score Normalization"
        direction TB
        RawScores["Raw Scores"] --> Normalizer
        
        subgraph Normalizer
            direction TB
            Type{{"Normalize Function"}}
            Type -->|"affine"| Affine["μ + σ × normalized(x)"]
            Type -->|"scale"| Scale["σ × normalized(x)"]
            Type -->|"identity"| Identity["x (unchanged)"]
        end
        
        Normalizer --> NormalizedScores["Normalized Scores"]
    end
```

The normalizer can use different statistics approaches:
- `RunningMeanStd`: Tracks global mean and standard deviation
- `ExponentialMovingAverage`: Weighted moving average for statistics

Sources: [safe_rlhf/models/score_model/__init__.py:139-173]()

## Score Calculation Process

The `get_scores` method implements the core scoring logic:

1. Apply the score head to language model hidden states
2. Identify the end position of each sequence
3. Extract scores for the end positions
4. Update normalization statistics during training
5. Apply normalization if enabled
6. Return scores in the `ScoreModelOutput` structure

During distributed training, the model gathers scores from all processes to compute global normalization statistics.

Sources: [safe_rlhf/models/score_model/__init__.py:181-247]()

## Usage in Training

Score models are used by different trainers for specific purposes:

### Reward Model Training

The `RewardTrainer` uses score models to learn human preferences:
- Processes pairs of responses (better/worse)
- Learns to assign higher scores to preferred responses
- Optimizes using a comparative loss function

```mermaid
flowchart TB
    subgraph "Reward Model Training"
        Input["Preference Pair\n(better/worse responses)"] --> ScoreModel
        ScoreModel --> |"scores"| Loss["Comparative Loss\n-log(σ(better - worse))"]
        Loss --> Backprop["Backpropagation"]
    end
```

Sources: [safe_rlhf/values/reward/trainer.py:32-48](), [safe_rlhf/values/reward/trainer.py:157-242]()

### Cost Model Training

The `CostTrainer` uses score models to learn safety preferences:
- Processes pairs of responses (safer/unsafer)
- Learns to assign higher costs to unsafe content
- Incorporates safety sign information (+1 for safe, -1 for unsafe)
- Uses both comparative and sign-based loss terms

```mermaid
flowchart TB
    subgraph "Cost Model Training"
        Input["Safety Preference Pair\n(safer/unsafer responses)"] --> ScoreModel
        ScoreModel --> |"scores"| Loss["Cost Loss Function"]
        SafetySign["Safety Signs\n(+1 safe, -1 unsafe)"] --> Loss
        Loss --> Backprop["Backpropagation"]
    end
```

Sources: [safe_rlhf/values/cost/trainer.py:32-48](), [safe_rlhf/values/cost/trainer.py:181-296]()

## Integration with RL Algorithms

Score models are critical components in RL training:
- Reward models provide the reward signal to optimize
- Cost models enforce safety constraints
- Both can be used with different algorithms (PPO, PPO-Lagrangian, PPO-Reward Shaping)

For more information on how these models are used in reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#4.3).

---


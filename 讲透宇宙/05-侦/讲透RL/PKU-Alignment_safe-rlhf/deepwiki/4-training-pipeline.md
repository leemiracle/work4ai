<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 4 Training Pipeline · fetched 2026-12-07 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/trainers/rl_trainer.py](safe_rlhf/trainers/rl_trainer.py)

</details>



The Training Pipeline in Safe-RLHF provides the complete framework for transforming a base language model into a value-aligned, safe model. It encompasses all stages from supervised fine-tuning through preference modeling to reinforcement learning. This document explains how these components work together and the flow of model training from start to finish. For specific details about individual components, refer to their respective pages: [Supervised Fine-Tuning](#4.1), [Value Models Training](#4.2), and [Reinforcement Learning Algorithms](#4.3).

## Pipeline Architecture

The Safe-RLHF training pipeline follows a multi-stage approach where each stage builds upon the previous one:

```mermaid
flowchart TD
    subgraph "Initial Training"
        SFT["Supervised Fine-Tuning\nSupervisedTrainer"]
    end
    
    subgraph "Value Modeling"
        RM["Reward Model Training\nRewardTrainer"]
        CM["Cost Model Training\nCostTrainer"]
    end
    
    subgraph "Reinforcement Learning"
        PPO["PPO\nPPOTrainer"]
        PPOLag["PPO-Lagrangian\nPPOLagTrainer"]
        PPORS["PPO-Reward Shaping\nPPORewardShapingTrainer"]
    end
    
    SFT --> |"SFT Model"| RM
    SFT --> |"SFT Model"| CM
    SFT --> |"Actor Model"| PPO
    SFT --> |"Actor Model"| PPOLag
    SFT --> |"Actor Model"| PPORS
    RM --> |"Reward Model"| PPO
    RM --> |"Reward Model"| PPOLag
    RM --> |"Reward Model"| PPORS
    CM --> |"Cost Model"| PPOLag
    CM --> |"Cost Model"| PPORS
    
    PPO --> AlignedModel["Aligned Model"]
    PPOLag --> SafeModel["Safe Aligned Model"]
    PPORS --> ShapedModel["Reward-Shaped Model"]
```

Sources: [README.md:56-86]()

## Trainer Class Hierarchy

The pipeline is implemented through a hierarchical structure of trainer classes, each responsible for a specific stage of training:

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +train()
        +eval()
        +save()
    }
    
    class SupervisedTrainer {
        +train()
        +eval()
        #loss()*
        #train_step()*
    }
    
    class RewardTrainer {
        +loss()
        +train_step()
    }
    
    class CostTrainer {
        +loss()
        +train_step()
    }
    
    class RLTrainer {
        +actor_model
        +actor_reference_model
        +reward_model
        +reward_critic_model
        +train()
        +eval()
        +rollout()
        #post_rollout()*
        #rl_step()*
        #eval_step()*
    }
    
    class PPOTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPOLagTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    class PPORewardShapingTrainer {
        +post_rollout()
        +rl_step()
        +eval_step()
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
    SupervisedTrainer <|-- RewardTrainer
    SupervisedTrainer <|-- CostTrainer
    RLTrainer <|-- PPOTrainer
    PPOTrainer <|-- PPOLagTrainer
    PPOTrainer <|-- PPORewardShapingTrainer
```

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

## Training Stages

### 1. Supervised Fine-Tuning (SFT)

The first stage of the pipeline fine-tunes a pre-trained language model on task-specific data using supervised learning:

- Uses `SupervisedTrainer` to train the model with cross-entropy loss
- Adapts the model to generate responses in a desired format 
- Creates the foundation model for all subsequent training stages

For detailed information about SFT implementation, see [Supervised Fine-Tuning](#4.1).

### 2. Value Models Training

The second stage trains two critical models that guide the reinforcement learning process:

1. **Reward Model**: Trained using the `RewardTrainer` to predict response helpfulness/quality 
2. **Cost Model**: Trained using the `CostTrainer` to predict safety violations/harm

Both models learn from human preference data where annotators have indicated which responses are better (more helpful) or safer:

```mermaid
flowchart LR
    PreferenceData["Human Preference Dataset\nPreferenceDataset"]
    SafetyData["Safety Preference Dataset\nSafetyPreferenceDataset"]
    
    PreferenceData --> RewardTrainer["RewardTrainer"]
    SafetyData --> CostTrainer["CostTrainer"]
    
    RewardTrainer --> RewardModel["Reward Model\nAutoModelForScore"]
    CostTrainer --> CostModel["Cost Model\nAutoModelForScore"]
```

For detailed information about value model training, see [Value Models Training](#4.2).

### 3. Reinforcement Learning Training

The final stage uses reinforcement learning to optimize the language model using signals from the value models. Three algorithm variants are implemented:

1. **PPO**: Standard approach maximizing rewards without explicit safety constraints
2. **PPO-Lagrangian**: Adds safety constraints through Lagrangian multipliers
3. **PPO with Reward Shaping**: Incorporates safety into the reward function itself

For detailed information about RL algorithms, see [Reinforcement Learning Algorithms](#4.3).

## RL Training Implementation

The core of the RL training is built on the `RLTrainer` class, which provides the foundation for all RL algorithms.

### RLTrainer

`RLTrainer` is an abstract base class that:

```mermaid
classDiagram
    class RLTrainer {
        +actor_model : DeepSpeedEngine
        +actor_reference_model : DeepSpeedEngine
        +reward_model : DeepSpeedEngine
        +reward_critic_model : DeepSpeedEngine
        +tokenizer : PreTrainedTokenizerBase
        +init_models()
        +init_datasets()
        +init_engines()
        +train()
        +eval()
        +rollout(prompt_only_batch)
        #post_rollout(prompt, sequence, attention_mask)*
        #rl_step(...)*
        #eval_step(input_ids, attention_mask)*
        +get_advantages_and_returns()
        +critic_loss_fn()
    }
```

The class manages several key models and components:
- `actor_model`: The language model being trained via RL
- `actor_reference_model`: A frozen copy of the actor model for reference
- `reward_model`: The trained reward model that evaluates response quality
- `reward_critic_model`: A critic model for value estimation in RL
- `tokenizer`: For processing text input/output

It implements the core training loop through the `train()` method, which:
1. Generates responses for a batch of prompts using `rollout()`
2. Processes the generated responses with algorithm-specific `post_rollout()`
3. Updates the policy with algorithm-specific `rl_step()`
4. Periodically evaluates the model using `eval_step()`

Sources: [safe_rlhf/trainers/rl_trainer.py:57-682]()

### Training Process Flow

The RL training process follows this pattern:

```mermaid
flowchart TD
    Init["Initialize Models\ninit_models()"]
    Dataset["Prepare Datasets\ninit_datasets()"]
    Engines["Setup DeepSpeed Engines\ninit_engines()"]
    
    subgraph "Training Loop"
        Generate["Generate Responses\nrollout()"]
        Process["Process Rollouts\npost_rollout()"]
        Update["Update Policy\nrl_step()"]
        Evaluate["Evaluate Model\neval()"]
    end
    
    Init --> Dataset
    Dataset --> Engines
    Engines --> Generate
    Generate --> Process
    Process --> Update
    Update --> Generate
    Update --> Evaluate
```

Sources: [safe_rlhf/trainers/rl_trainer.py:481-558]()

### Key Methods

The `RLTrainer` implements several key methods for RL training:

1. **rollout**: Generates responses for a batch of prompts
   ```python
   @torch.no_grad()
   def rollout(self, prompt_only_batch: PromptOnlyBatch) -> list[dict[str, Any]]
   ```

2. **get_advantages_and_returns**: Computes advantages and returns using Generalized Advantage Estimation (GAE)
   ```python
   def get_advantages_and_returns(
       self,
       values: torch.Tensor,
       rewards: torch.Tensor,
       sequence_mask: torch.BoolTensor,
       start: int,
   ) -> tuple[torch.Tensor, torch.Tensor]
   ```

3. **critic_loss_fn**: Computes the critic loss with value clipping
   ```python
   def critic_loss_fn(
       self,
       values: torch.Tensor,
       old_values: torch.Tensor,
       returns: torch.Tensor,
       mask: torch.BoolTensor,
   ) -> torch.Tensor
   ```

4. Abstract methods that must be implemented by subclasses:
   - `post_rollout`: Process generated responses
   - `rl_step`: Perform a policy update
   - `eval_step`: Evaluate the model

Sources: [safe_rlhf/trainers/rl_trainer.py:407-439](), [safe_rlhf/trainers/rl_trainer.py:630-670]()

## Running the Pipeline

The complete training pipeline can be executed using shell scripts provided in the repository.

### Command-line Usage

Each stage is run with a separate script:

1. Supervised Fine-Tuning:
```bash
bash scripts/sft.sh --model_name_or_path <model-path> --output_dir output/sft
```

2. Reward Model Training:
```bash
bash scripts/reward-model.sh --model_name_or_path output/sft --output_dir output/rm
```

3. Cost Model Training:
```bash
bash scripts/cost-model.sh --model_name_or_path output/sft --output_dir output/cm
```

4. Safe-RLHF (PPO-Lag):
```bash
bash scripts/ppo-lag.sh \
    --actor_model_name_or_path output/sft \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/ppo-lag
```

Sources: [README.md:188-246]()

### Full Pipeline Example

Here's an example of running the complete training pipeline with LLaMA-7B:

```bash
# Activate environment
conda activate safe-rlhf

# Run SFT
bash scripts/sft.sh --model_name_or_path ~/models/llama-7b --output_dir output/sft

# Train reward model
bash scripts/reward-model.sh --model_name_or_path output/sft --output_dir output/rm

# Train cost model
bash scripts/cost-model.sh --model_name_or_path output/sft --output_dir output/cm

# Run Safe-RLHF with PPO-Lag
bash scripts/ppo-lag.sh \
    --actor_model_name_or_path output/sft \
    --reward_model_name_or_path output/rm \
    --cost_model_name_or_path output/cm \
    --output_dir output/ppo-lag
```

Sources: [README.md:248-260]()

## Computational Requirements

The training pipeline is computationally intensive:

- Official implementation tested with LLaMA-7B on 8 x NVIDIA A800-80GB GPUs
- DeepSpeed ZeRO-Offload support for memory optimization with `--offload` flag
- Multi-node training support for distributed training

```mermaid
flowchart TD
    subgraph "Hardware Options"
        SingleNode["Single Node\n8x GPUs"]
        MultiNode["Multi-Node\nDistributed Training"]
        LimitedResource["Limited Resources\nZeRO-Offload"]
    end
    
    subgraph "Memory Optimization"
        NoOffload["No Offload\nDefault"]
        ParameterOffload["Parameter Offload\n--offload parameter"]
        AllOffload["Full Offload\n--offload all"]
    end
    
    LimitedResource --> ParameterOffload
    LimitedResource --> AllOffload
    SingleNode --> NoOffload
    MultiNode --> NoOffload
```

Sources: [README.md:262-294]()

## Dataset Integration

The training pipeline uses several dataset types:

- `SupervisedDataset`: For SFT training with input-output pairs
- `PreferenceDataset`: For reward model training with preferred/non-preferred pairs
- `SafetyPreferenceDataset`: For cost model training with safe/unsafe pairs
- `PromptOnlyDataset`: For RL training with just input prompts

The `RLTrainer` initializes the appropriate datasets in `init_datasets()`:

```python
def init_datasets(self) -> None:
    # ...
    prompt_only_dataset = PromptOnlyDataset(
        self.args.train_datasets,
        tokenizer=self.tokenizer,
    )
    # ...
    # For PTX (pretraining mixture) loss
    if self.use_ptx:
        ptx_dataset = SupervisedDataset(
            self.args.ptx_datasets,
            tokenizer=self.tokenizer,
        )
    # ...
```

Sources: [safe_rlhf/trainers/rl_trainer.py:195-256]()

## Conclusion

The Safe-RLHF Training Pipeline provides a comprehensive framework for training value-aligned language models. It combines supervised learning, preference modeling, and reinforcement learning techniques to produce models that are both helpful and safe. The modular architecture allows for customization and extension of each training stage, while the DeepSpeed integration enables efficient training on various hardware configurations.

---


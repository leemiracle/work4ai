<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 3 Training Pipelines · fetched 2026-12-07 -->

# Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_ppo.py](train_ppo.py)
- [train_rm.py](train_rm.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive overview of the training pipelines implemented in MOSS-RLHF. These pipelines form the core of the system's ability to align large language models with human preferences through reinforcement learning from human feedback (RLHF).

For information about the specific model architectures used within these pipelines, see [Core Models](#2).

## Pipeline Overview

MOSS-RLHF implements two main training pipelines that form stages 2 and 3 of the complete RLHF methodology:

1. **Reward Model Training Pipeline**: Trains a model to predict human preferences between different responses to the same prompt
2. **PPO (Proximal Policy Optimization) Training Pipeline**: Uses the reward model to optimize a policy model that generates responses aligned with human preferences

The following diagram illustrates how these pipelines fit into the overall RLHF workflow:

```mermaid
graph TD
    A["Pre-trained LLM<br>Llama-7B/OpenChineseLlama-7B"] --> B["SFT Model"]
    B -->|"Generate Responses"| C["Human Preference Data"]
    C --> D["Reward Model Training"]
    B --> E["Policy Model Training<br>with PPO"]
    D -->|"Provides Reward Signal"| E
    E --> F["Final Policy Model<br>Aligned with Human Preferences"]
    
    subgraph "Stage 1: Supervised Fine-Tuning"
        B
    end
    subgraph "Stage 2: Reward Modeling"
        C
        D
    end
    subgraph "Stage 3: Reinforcement Learning"
        E
        F
    end
```

Sources:
- [README.md:60-77]()
- [train_rm.py:1-104]()
- [train_ppo.py:1-190]()

## Reward Model Training Pipeline

The reward model training pipeline creates a model that can predict human preferences by assigning scalar reward values to generated text.

### Reward Model Architecture and Training Flow

```mermaid
graph TD
    subgraph "Reward Model Architecture"
        Input["Input Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> LlamaBackbone["Llama Backbone"]
        LlamaBackbone --> LastHidden["Last Hidden State"]
        LastHidden --> RewardHead["Reward Head<br>(Linear Layer)"]
        RewardHead --> Score["Scalar Reward Score"]
    end
    
    subgraph "Training Process"
        HHData["Human Preference Dataset<br>hh-rlhf-strength-cleaned"] --> RMDataset["RMDialogDataset"]
        RMDataset --> DataLoader["DataLoader"]
        
        PreLLM["Pre-trained LLM"] --> RModel["LlamaRewardModel"]
        
        DataLoader --> Trainer["RewardTrainer"]
        RModel --> Trainer
        
        Trainer --> TrainingLoop["Training Loop"]
        TrainingLoop --> Loss["Comparative Loss<br>(preferred > non-preferred)"]
        Loss --> Update["Parameter Update"]
        Update --> Checkpoint["Model Checkpointing"]
    end
```

The reward model is implemented as a class that extends `LlamaForCausalLM` with an additional reward head that outputs a scalar value:

```python
class LlamaRewardModel(LlamaForCausalLM):
    def __init__(self, config, opt, tokenizer):
        super().__init__(config)
        self.reward_head = torch.nn.Linear(config.hidden_size, 1, bias=False)
        
    def forward(self, decoder_input, rank_all=False):
        # Process input through the model
        output = self.model.forward(input_ids=decoder_input, 
                                     attention_mask=attention_mask, 
                                     return_dict=True)
        
        # Extract hidden states and compute reward
        if not rank_all:
            # Only get reward for the last token
            logits = self.reward_head(output.last_hidden_state[:, -1, :]).squeeze(-1)
        else:
            # Get reward for all tokens
            logits = self.reward_head(output.last_hidden_state).squeeze(-1)
            
        return (logits,)
```

The training process involves:
1. Loading paired examples where humans preferred one response over another
2. Training the model to assign higher scores to preferred responses
3. Using a comparative loss function to optimize the model parameters

Sources:
- [train_rm.py:13-43]()
- [README.md:168-175]()

## PPO Training Pipeline

The PPO training pipeline optimizes a policy model to generate responses that maximize rewards according to the reward model, while maintaining reasonable similarity to a reference model.

### PPO Training Components and Workflow

```mermaid
graph TD
    subgraph "Model Components"
        Policy["Policy Model<br>(LlamaForCausalLM)"]
        Ref["Reference Model<br>(Frozen SFT Model)"]
        RModel["Reward Model<br>(LlamaRewardModel)"]
        Critic["Critic Model<br>(Value Estimator)"]
    end
    
    subgraph "Data Flow"
        Prompts["Training Prompts"] --> OnlyPrompt["OnlyPromptDataset"]
        OnlyPrompt --> PPOTrainer["PPOTrainer"]
        PPOTrainer --> Experience["ExperienceDataset"]
        Experience --> PPOTrainer
    end
    
    subgraph "Training Loop"
        Generate["Generate Responses"] --> Evaluate["Evaluate Rewards"]
        Evaluate --> Advantage["Calculate Advantages"]
        Advantage --> KL["Apply KL Penalty"]
        KL --> Loss["Compute PPO Loss"]
        Loss --> Update["Update Policy"]
    end
    
    Policy --> PPOTrainer
    Ref --> PPOTrainer
    RModel --> PPOTrainer
    Critic --> PPOTrainer
    
    PPOTrainer --> Generate
    Evaluate --> RModel
    KL --> Ref
    Update --> Policy
```

The PPO generation and optimization process:

```mermaid
graph LR
    Prompt["Prompt"] --> PolicyModel["Policy Model"]
    PolicyModel --> Response["Generated Response"]
    
    Response --> RewardModel["Reward Model"]
    RewardModel --> RewardScore["Reward Score"]
    
    Response --> RefModel["Reference Model"]
    Response --> PolicyEval["Policy Evaluation"]
    
    RefModel --> RefProbs["Reference Log Probs"]
    PolicyEval --> PolicyProbs["Policy Log Probs"]
    
    RefProbs --> KLDiv["KL Divergence"]
    PolicyProbs --> KLDiv
    
    RewardScore --> PPOLoss["PPO Loss Calculation"]
    KLDiv --> PPOLoss
    
    PPOLoss --> PolicyUpdate["Policy Parameter Update"]
    PolicyUpdate --> PolicyModel
```

The PPO pipeline uses several model classes:

1. `Llama` class for policy and reference models (extends `LlamaForCausalLM`):
   - Handles text generation with parameters like temperature and repetition penalty
   - Implements nucleus sampling for response generation

2. `LlamaRewardModel` class for reward and critic models:
   - Evaluates the quality of generated responses
   - Provides reward signals for optimization

Sources:
- [train_ppo.py:15-135]()
- [README.md:114-165]()

## Implementation Details

### Reward Model Training Implementation

The reward model training process is implemented in `train_rm.py`. Key components include:

1. **Initialization**:
   ```python
   # Load initial model
   model = LlamaRewardModel.from_pretrained(
       opt.hf_model_name_or_path, opt, get_tokenizer(opt)
   )
   
   # Create trainer
   trainer = RewardTrainer(opt, model, accelerator)
   ```

2. **Training Process**:
   - Load human preference data (hh-rlhf-strength-cleaned dataset)
   - Process data through the model to get reward scores
   - Compute comparative loss between preferred and non-preferred responses
   - Update model parameters to maximize this objective

3. **Execution**:
   ```bash
   # Train reward model
   bash train_rm.sh
   ```

Sources:
- [train_rm.py:45-103]()
- [README.md:168-175]()

### PPO Training Implementation

The PPO training process is implemented in `train_ppo.py`. Key components include:

1. **Model Initialization**:
   ```python
   # Load policy model
   policy_model = Llama.from_pretrained(opt.policy_model_path, opt, tokenizer)
   
   # Load critic model
   critic_model = LlamaRewardModel.from_pretrained(opt.critic_model_path, opt, tokenizer)
   
   # Load reference model
   ref_model = Llama.from_pretrained(opt.policy_model_path, opt, tokenizer)
   
   # Load reward model
   reward_model = LlamaRewardModel.from_pretrained(opt.critic_model_path, opt, tokenizer)
   ```

2. **PPO Training Process**:
   - Generate responses using the policy model
   - Evaluate responses with the reward model
   - Calculate KL divergence between policy and reference models
   - Compute PPO loss and update policy model parameters
   - Repeat this process for multiple iterations

3. **Execution**:
   ```bash
   # For English models
   bash train_ppo_en.sh
   
   # For Chinese models
   bash train_ppo_zh.sh
   ```

Sources:
- [train_ppo.py:137-190]()
- [README.md:156-165]()

## Technical Components

### Model Interaction

The training pipelines involve complex interactions between different models:

| Model | Role | Implementation |
|-------|------|---------------|
| Policy Model | Generates responses to prompts; being optimized | Llama class in train_ppo.py |
| Reference Model | Provides baseline for KL divergence calculation | Frozen copy of SFT model |
| Reward Model | Evaluates quality of generated responses | LlamaRewardModel in train_rm.py |
| Critic Model | Estimates value function for PPO | Shares architecture with reward model |

### Distributed Training Support

Both pipelines support distributed training through the Accelerate library:

```python
# Setup accelerator for distributed training
accelerator = setup_accelerator()

# Configure deepspeed
deepspeed_states = AcceleratorState().deepspeed_plugin
deepspeed_states.deepspeed_config["train_micro_batch_size_per_gpu"] = opt.batch_size
```

This enables efficient training across multiple GPUs and nodes, with support for:
- Gradient checkpointing
- Mixed precision training
- Distributed data parallelism

Sources:
- [train_ppo.py:138-151]()
- [train_rm.py:46-69]()
- [utils.py:9-18]()

### Utility Functions

The training pipelines leverage various utility functions from `utils.py`:

1. **Distributed Training Utilities**:
   - `setup_accelerator()`: Initializes the Accelerator for distributed training
   - `synchronize_if_distributed()`: Synchronizes processes in distributed setting

2. **Training Utilities**:
   - `whiten()`: Normalizes reward values
   - `RunningMoments`: Tracks statistics of data streams
   - `top_p_logits()`: Implements nucleus sampling for text generation

3. **Logging and Monitoring**:
   - `print_rank_0()`: Prints information from the main process only

Sources:
- [utils.py:1-187]()

## Multilingual Support

MOSS-RLHF supports training in both English and Chinese:

- **English Pipeline**: Uses Llama-7B as base model
  - SFT model: moss-rlhf-sft-model-7B-en
  - Reward model: moss-rlhf-reward-model-7B-en
  - Policy model: moss-rlhf-policy-model-7B-en

- **Chinese Pipeline**: Uses OpenChineseLlama-7B as base model
  - Reward model: moss-rlhf-reward-model-7B-zh

Each language has dedicated training scripts (e.g., `train_ppo_en.sh` vs `train_ppo_zh.sh`) and weight management utilities (e.g., `merge_weight_en.py` vs `merge_weight_zh.py`).

Sources:
- [README.md:28-39]()
- [README.md:124-145]()

## Training Pipeline Integration

The following diagram illustrates how the reward model and PPO training pipelines integrate with each other:

```mermaid
graph TD
    subgraph "Reward Model Training"
        HH["Human Preference Dataset"] --> RMTrain["RewardTrainer"]
        PreLLM["Pre-trained LLM"] --> RM["LlamaRewardModel"]
        RMTrain --> RM
    end
    
    subgraph "PPO Training"
        Prompts["Training Prompts"] --> PPOTrain["PPOTrainer"]
        SFT["SFT Model"] --> Policy["Policy Model"]
        SFT --> RefModel["Reference Model"]
        RM --> PPOTrain
        Policy --> PPOTrain
        RefModel --> PPOTrain
        PPOTrain --> Policy
    end
    
    RM -->|"Provides Reward Signal"| PPOTrain
```

This integration forms a complete RLHF system where:
1. The reward model is trained on human preference data
2. The trained reward model guides the optimization of the policy model
3. The final policy model produces responses aligned with human preferences

Sources:
- [README.md:60-77]()
- [train_ppo.py:182-183]()

---


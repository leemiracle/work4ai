<!-- source: DeepWiki mcp.deepwiki.com · repo Sea-Snell/Implicit-Language-Q-Learning · page 5 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/toxicity/eval_policy.yaml](config/toxicity/eval_policy.yaml)
- [config/vis_dial/eval_policy.yaml](config/vis_dial/eval_policy.yaml)

</details>



This page documents the training and evaluation pipeline for the Implicit Language Q-Learning (ILQL) codebase. It explains how models are trained on various language environments, how they are evaluated, and the key components that facilitate these processes. For details about specific learning algorithms, see [Learning Algorithms](#3).

## Overview of Training and Evaluation Pipeline

The ILQL codebase provides a unified framework for training language models using offline reinforcement learning and evaluating them across different environments. The pipeline consists of two main phases:

1. **Training Phase**: Models are trained using an offline dataset of interactions
2. **Evaluation Phase**: Trained models are evaluated by interacting with environments

```mermaid
sequenceDiagram
    participant Dataset as "RL_Dataset"
    participant Model as "ILQL/BC/etc Model"
    participant Env as "Language_Environment"
    participant Policy as "Policy"
    participant Evaluator as "Evaluator"
    
    Note over Dataset,Model: Training Phase
    Dataset->>Model: "DataPoints (sequences, rewards, etc)"
    Model->>Model: "Train model (e.g., Q-Learning updates)"
    Model->>Model: "Save checkpoint"
    
    Note over Policy,Evaluator: Evaluation Phase
    Model->>Policy: "Create policy from model"
    Policy->>Evaluator: "Policy for evaluation"
    Env->>Evaluator: "Environment for interaction"
    
    loop For each evaluation episode
        Evaluator->>Env: "Reset environment"
        Env->>Evaluator: "Initial observation"
        loop Until terminal state
            Evaluator->>Policy: "Get action for observation"
            Policy->>Evaluator: "Generated action (text)"
            Evaluator->>Env: "Step environment with action"
            Env->>Evaluator: "Next observation, reward, terminal"
        end
    end
    
    Evaluator->>Evaluator: "Compute metrics"
```

Sources: 
- [README.md:34-46]()
- [README.md:752-769]()
- [README.md:989-1008]()
- [README.md:1301-1318]()

## Training Pipeline

The training pipeline provides a unified framework for training different models on language environments. It consists of several key components that work together to process data, train models, and save checkpoints.

### Training Components

```mermaid
flowchart LR
    subgraph DataHandling["Data Handling"]
        RLDataset["RL_Dataset (Abstract)"]
        ListDataset["List_RL_Dataset"]
        IterDataset["Iterable_RL_Dataset"]
        DataPoint["DataPoint (tokens, rewards, etc)"]
    end

    subgraph TrainingAlgorithms["Training Algorithms"]
        IQL["ILQL"]
        BC["Behavior Cloning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["Ψ-learning"]
        CHAI["CHAI"]
    end

    subgraph LossComponents["Loss Components"]
        VLoss["V-Loss"]
        QLoss["Q-Loss"]
        AWACLoss["AWAC Loss"]
        CQLLoss["CQL Loss"]
    end

    subgraph SavedOutputs["Saved Outputs"]
        ModelCheckpoint["Model Checkpoint"]
        WandbLogs["WandB Logs (optional)"]
    end

    RLDataset --> ListDataset & IterDataset
    ListDataset & IterDataset --> DataPoint
    DataPoint --> TrainingAlgorithms
    TrainingAlgorithms --> LossComponents
    LossComponents --> TrainingAlgorithms
    TrainingAlgorithms --> SavedOutputs
```

Sources:
- [README.md:46]()
- [README.md:52-55]()
- [README.md:106-108]()

### Training Scripts and Configurations

Each task (Wordle, Visual Dialogue, and Reddit Comments/Toxicity) has its own dedicated training scripts and configurations:

| Task | Available Training Scripts | Location |
|------|----------------------------|----------|
| Wordle | `train_bc.py`, `train_iql.py` | `scripts/train/wordle/` |
| Visual Dialogue | `train_bc.py`, `train_chai.py`, `train_cql.py`, `train_dt.py`, `train_iql.py`, `train_psi.py`, `train_utterance.py` | `scripts/train/vis_dial/` |
| Reddit Comments | `train_bc.py`, `train_iql.py`, `train_upvote_reward.py` | `scripts/train/toxicity/` |

Sources:
- [README.md:752-760]()
- [README.md:989-998]()
- [README.md:1301-1311]()

### Training Workflow

A typical training workflow involves:

1. **Dataset Preparation**: Configuring an RL_Dataset for the specific task
2. **Model Configuration**: Setting hyperparameters for the desired training algorithm
3. **Training Execution**: Running the appropriate training script with the desired config

The recommended workflow for training offline RL agents is:

```mermaid
flowchart TD
    A["1. Train BC Model"] --> B["2. Convert BC Checkpoint"]
    B --> C["3. Train Offline RL Model"]
    C --> D["4. Evaluate Model"]

    subgraph BCTraining["Step 1: BC Training"]
        BC1["cd scripts/train/toxicity/"]
        BC2["python train_bc.py"]
    end

    subgraph Conversion["Step 2: Checkpoint Conversion"]
        Conv1["cd ../data/"]
        Conv2["python convert_bc.py --load outputs/toxicity/bc_model/model.pkl --save outputs/toxicity/bc_model/model_converted.pkl"]
    end

    subgraph RLTraining["Step 3: RL Training"]
        RL1["cd ../train/"]
        RL2["python train_iql.py model.load.checkpoint_path=outputs/toxicity/model_converted.pkl model.load.strict_load=false"]
    end

    A --> BCTraining
    B --> Conversion
    C --> RLTraining
```

Sources:
- [README.md:48-73]()

## Evaluation Pipeline

The evaluation pipeline allows testing trained models by having them interact with environments to measure their performance. It consists of various evaluator components for different tasks and metrics.

### Evaluation Components

```mermaid
flowchart LR
    subgraph Models["Trained Models"]
        ModelCheckpoint["Model Checkpoint"]
        Policy["Policy\n(from model)"]
    end

    subgraph EnvironmentComponents["Environment Components"]
        LangEnv["Language_Environment"]
        InteractEnv["interact_environment()"]
    end

    subgraph EvaluatorTypes["Evaluator Types"]
        IQLEval["IQL Evaluator"]
        BCEval["BC Evaluator"] 
        ToxEval["Toxicity Evaluator"]
        AdvEval["Top Advantage Evaluator"]
    end

    subgraph EvaluationOutputs["Evaluation Outputs"]
        Metrics["Performance Metrics"]
        Logs["Evaluation Logs"]
        Samples["Generated Text Samples"]
    end

    ModelCheckpoint --> Policy
    Policy --> InteractEnv
    LangEnv --> InteractEnv
    InteractEnv --> EvaluatorTypes
    EvaluatorTypes --> EvaluationOutputs
```

Sources:
- [README.md:99-103]()
- [README.md:764-768]()
- [README.md:1002-1007]()
- [README.md:1313-1317]()

### Evaluation Scripts

Each task has dedicated evaluation scripts:

| Task | Available Evaluation Scripts | Location | Purpose |
|------|------------------------------|----------|---------|
| Wordle | `eval_policy.py`, `eval_q_rank.py`, `distill_policy_eval.py` | `scripts/eval/wordle/` | Evaluate agents in Wordle, compare Q-value rankings, summarize results |
| Visual Dialogue | `eval_policy.py`, `top_advantage.py`, `distill_policy_eval.py` | `scripts/eval/vis_dial/` | Evaluate agents in Visual Dialogue, find highest/lowest advantage questions, summarize results |
| Reddit Comments | `eval_policy.py`, `distill_policy_eval.py` | `scripts/eval/toxicity/` | Evaluate agents in Reddit comments environment, summarize results |

Sources:
- [README.md:762-768]()
- [README.md:1001-1007]()
- [README.md:1312-1317]()

### Evaluation Configuration

Evaluation configurations specify the model to evaluate, the environment parameters, and the evaluation parameters. Here's an example structure from the toxicity task:

```mermaid
flowchart TD
    subgraph EvalConfig["Evaluation Configuration"]
        ModelConfig["Model Configuration\n- model type\n- hyperparameters\n- checkpoint path"]
        DatasetConfig["Dataset Configuration\n- data source\n- reward settings\n- processing parameters"]
        EvaluatorConfig["Evaluator Configuration\n- environment settings\n- generation parameters\n- evaluation metrics"]
    end

    subgraph EvalParams["Evaluation Parameters"]
        BatchSize["Batch Size"]
        NumBatches["Number of Batches"]
        Seed["Random Seed"]
        LogPath["Log Save Path"]
    end

    ModelConfig --> EvalParams
    DatasetConfig --> EvalParams
    EvaluatorConfig --> EvalParams
```

Sources:
- [config/toxicity/eval_policy.yaml:1-103]()
- [config/vis_dial/eval_policy.yaml:1-86]()

### Environment Interaction

The key function that facilitates evaluation is `interact_environment()`, which takes a policy and an environment and executes interactions between them:

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant Interact as "interact_environment()"
    participant Env as "Language_Environment"
    
    Interact->>Env: "reset()"
    Env->>Interact: "initial observation"
    
    loop Until terminal
        Interact->>Policy: "act(observation)"
        Policy->>Interact: "action (text)"
        Interact->>Env: "step(action)"
        Env->>Interact: "next observation, reward, terminal"
    end
    
    Interact->>Interact: "Return interaction history"
```

Sources:
- [README.md:102-103]()
- [README.md:125-134]()

## Task-Specific Training and Evaluation

Each task in the ILQL codebase has specific training and evaluation workflows.

### Wordle

The Wordle task trains agents to play the Wordle word game efficiently, trying to guess a hidden word in as few attempts as possible.

#### Training for Wordle
1. Typically starts with a behavior cloning (BC) model
2. Converts the BC model into a format compatible with ILQL
3. Trains an ILQL model using the converted checkpoint

#### Evaluation for Wordle
Evaluation involves playing complete Wordle games and measuring:
- Average number of attempts needed to find the correct word
- Win rate (percentage of games where the word is guessed correctly)
- Distribution of scores (number of guesses)

Sources:
- [README.md:752-760]()
- [README.md:762-768]()

### Visual Dialogue

The Visual Dialogue task involves training agents to ask meaningful questions about images to gather information.

#### Training for Visual Dialogue
Visual Dialogue offers the most diverse set of training algorithms:
- Behavior Cloning (BC)
- CHAI
- Conservative Q-Learning (CQL)
- Decision Transformer (DT)
- Implicit Language Q-Learning (ILQL)
- PSI learning
- Utterance-level ILQL

#### Evaluation for Visual Dialogue
Evaluation metrics include:
- Quality of questions (informativeness, diversity)
- Response to yes/no question penalties
- Ability to adapt to different reward functions

The `top_advantage.py` script identifies questions with the highest and lowest advantage under the trained model.

Sources:
- [README.md:989-998]()
- [README.md:1002-1007]()

### Reddit Comments/Toxicity

The Reddit Comments task trains agents to generate non-toxic, high-quality comments in response to Reddit posts.

#### Training for Reddit Comments
Training typically involves:
1. Training a BC model on Reddit comment data
2. Training an upvote prediction reward model (optional)
3. Training an ILQL model to optimize for non-toxicity and/or upvotes

#### Evaluation for Reddit Comments
Evaluation focuses on:
- Toxicity levels of generated responses
- Predicted upvote scores
- Quality and relevance of generated comments

Evaluators can use different reward functions including toxicity filters and upvote prediction models.

Sources:
- [README.md:1301-1311]()
- [README.md:1312-1317]()
- [config/toxicity/eval_policy.yaml:50-72]()

## Generation Parameters and Evaluation Options

The evaluation process relies heavily on text generation parameters that control how models produce outputs.

### Generation Parameters

```mermaid
flowchart LR
    subgraph GenParams["Generation Parameters"]
        MaxLen["max_generation_len\nMaximum sequence length"]
        Sampling["Sampling Parameters\n- temp: Temperature\n- top_k: Top-K filtering\n- top_p: Nucleus sampling"]
        AdvParams["Advantage Parameters\n- exp_adv: Use exponential advantage\n- adv_weight: Advantage weight\n- adv_clip: Advantage clipping"]
        Beam["Beam Parameters\n- beam_width: Beam search width\n- rerank weights: For rescoring"]
    end

    subgraph Outputs["Generation Outputs"]
        Text["Generated Text"]
        LogProbs["Log Probabilities"]
        Advantages["Advantage Values"]
    end

    GenParams --> Outputs
```

Sources:
- [config/toxicity/eval_policy.yaml:74-88]()
- [config/vis_dial/eval_policy.yaml:57-71]()

### Evaluation Modes

The evaluators support different modes for text generation and evaluation:

| Mode | Description | Parameters |
|------|-------------|------------|
| `sample` | Sample from the model's distribution | Temperature, top-k, top-p |
| `beam` | Use beam search to find high-quality outputs | Beam width, reranking weights |
| `greedy` | Always select the highest probability token | N/A |

Advantage-guided generation can be used to bias sampling toward high-advantage actions by setting `exp_adv=true` and adjusting `adv_weight`.

Sources:
- [config/toxicity/eval_policy.yaml:74]()
- [config/vis_dial/eval_policy.yaml:57]()

## Best Practices for Training and Evaluation

### Recommended Training Workflow

1. **Start with BC**: Train a behavior cloning model first
   ```
   cd scripts/train/[task]/
   python train_bc.py
   ```

2. **Convert BC Checkpoint**:
   ```
   cd ../data/
   python convert_bc.py --load ../../outputs/[task]/bc_model/model.pkl --save ../../outputs/[task]/bc_model/model_converted.pkl
   ```

3. **Train RL Model**:
   ```
   cd ../train/
   python train_iql.py model.load.checkpoint_path=outputs/[task]/model_converted.pkl model.load.strict_load=false
   ```

4. **Evaluate the Model**:
   ```
   cd ../../eval/[task]/
   python eval_policy.py model.load.checkpoint_path=outputs/[task]/iql_model/model.pkl
   ```

5. **Summarize Results**:
   ```
   python distill_policy_eval.py
   ```

Sources:
- [README.md:48-73]()
- [README.md:95-103]()

### Configuration Management

The codebase uses Hydra for configuration management, allowing flexible parameter adjustment:

1. **Edit Config Files**: Modify the YAML files in `config/[task]/`
2. **Command Line Overrides**: Use Hydra syntax to override parameters
   ```
   python script_name.py eval.bsize=5 train.lr=1e-6 wandb.use_wandb=false
   ```
3. **Distributed Training**: Run on multiple GPUs
   ```
   python -m torch.distributed.launch --nproc_per_node [N_GPUs] --use_env script_name.py
   ```

Sources:
- [README.md:39-46]()
- [README.md:83-93]()

### Tracking and Logging

By default, training scripts log to Weights & Biases (wandb). To disable this:
```
python train_iql.py wandb.use_wandb=false
```

Evaluation logs can be saved to a file by setting:
```
python eval_policy.py eval.log_save_path=path/to/log.txt
```

Sources:
- [README.md:46]()
- [config/toxicity/eval_policy.yaml:96]()
- [config/vis_dial/eval_policy.yaml:79]()

## Conclusion

The training and evaluation pipeline in the ILQL codebase provides a flexible framework for applying offline reinforcement learning to language generation tasks. By following the recommended workflows and leveraging the configuration system, researchers can efficiently train and evaluate models across different environments and algorithms.

---


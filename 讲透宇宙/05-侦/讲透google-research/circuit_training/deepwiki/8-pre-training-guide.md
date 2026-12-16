<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 8 Pre-training Guide · fetched 2026-11-24 -->

# Pre-training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)

</details>



## Purpose and Scope

This guide explains how to pre-train a model in the Circuit Training framework. Pre-training is the process of training a generalized placement model on multiple circuit netlists before fine-tuning it on a specific target netlist. This approach significantly improves placement quality, convergence speed, and reliability compared to training from scratch.

For information about fine-tuning a pre-trained model on a single target netlist, see [Training Pipeline](#4). For specifics on the neural network architecture, see [Neural Network Models](#4.2).

## What is Pre-training?

Pre-training is a learning-based approach where the reinforcement learning agent becomes better and faster as it sees and solves more instances of the chip placement problem. Unlike traditional approaches that solve each placement problem from scratch, pre-training allows the model to build a generalizable understanding of circuit placement across different designs.

```mermaid
graph TD
    subgraph "Pre-training Phase"
        N1["Netlist 1"]
        N2["Netlist 2"]
        N3["Netlist 3"]
        PT["Pre-training Model"]
        N1 --> PT
        N2 --> PT
        N3 --> PT
    end
    
    subgraph "Fine-tuning Phase"
        PTM["Pre-trained Model"]
        TN["Target Netlist"]
        FM["Fine-tuned Model"]
        PTM --> FM
        TN --> FM
    end
    
    PT --> PTM
    
    FM --> OP["Optimized Placement"]
```

Pre-training allows the model to learn general patterns about good chip placements that transfer across designs, resulting in better initial placements and faster convergence during fine-tuning.

Sources: [docs/PRETRAINING.md:1-10](), [README.md:379-399]()

## Benefits of Pre-training

Pre-training provides several advantages:

1. **Improved Quality**: Pre-trained models generally produce better placements with lower wirelength, congestion, and density.
2. **Faster Convergence**: Fine-tuning a pre-trained model requires fewer iterations to reach good solutions.
3. **Better Reliability**: Pre-trained models show less variance in solution quality across different runs.
4. **Generalization**: Models learn placement strategies that work well across different circuit designs.

A study at ISPD 2022 (referenced in the README) confirmed these benefits, showing that pre-trained models significantly outperform models trained from scratch.

Sources: [README.md:379-387]()

## Pre-training System Architecture

Pre-training uses the same distributed training infrastructure as single-netlist training but runs multiple collect jobs across different netlists simultaneously.

```mermaid
graph TD
    subgraph "Distributed Pre-training Infrastructure"
        RB["Reverb Server\n(Replay Buffer)"]
        VC["Variable Container\n(Policy Distribution)"]
        
        subgraph "Training Process"
            Train["train_ppo\n(Policy Optimization)"]
            PPOAgent["CircuitPPOAgent"]
            Learner["CircuittrainingPPOLearner"]
        end
        
        subgraph "Data Collection - Netlist 1"
            Collect1_1["ppo_collect\n(netlist_index=0)"]
            Collect1_2["ppo_collect\n(netlist_index=0)"]
        end
        
        subgraph "Data Collection - Netlist 2"
            Collect2_1["ppo_collect\n(netlist_index=1)"]
            Collect2_2["ppo_collect\n(netlist_index=1)"]
        end
        
        subgraph "Data Collection - Netlist 3"
            Collect3_1["ppo_collect\n(netlist_index=2)"]
            Collect3_2["ppo_collect\n(netlist_index=2)"]
        end
        
        subgraph "Evaluation"
            Eval1["eval\n(Eval Netlist 1)"]
            Eval2["eval\n(Eval Netlist 2)"]
        end
    end
    
    Collect1_1 --> RB
    Collect1_2 --> RB
    Collect2_1 --> RB
    Collect2_2 --> RB
    Collect3_1 --> RB
    Collect3_2 --> RB
    
    RB --> Learner
    Learner --> VC
    Train --> Learner
    Train --> PPOAgent
    
    VC --> Collect1_1
    VC --> Collect1_2
    VC --> Collect2_1
    VC --> Collect2_2
    VC --> Collect3_1
    VC --> Collect3_2
    VC --> Eval1
    VC --> Eval2
    
    PPOAgent --> PolicyModel["GCN Policy Network"]
    PPOAgent --> ValueModel["GCN Value Network"]
```

Key components:

- **Reverb Server**: Central replay buffer storing experiences from all netlists
- **Variable Container**: Distributes updated policy to all collectors and evaluators
- **Train Job**: Processes experiences and updates policy/value networks
- **Collect Jobs**: Generate experiences for specific netlists (one or more jobs per netlist)
- **Eval Jobs**: Evaluate policy performance on evaluation netlists

Sources: [docs/PRETRAINING.md:16-95](), [README.md:38-37]()

## Pre-training Setup

### Netlist Requirements

To perform pre-training, you need:

1. Multiple training netlists with their initial placements
2. One or more evaluation netlists with initial placements
3. Sufficient computing resources to run multiple collect jobs in parallel

For best results, select training netlists that represent the design space you're targeting. More diverse netlists lead to better generalization, while netlists similar to your target design improve specific performance.

Sources: [docs/PRETRAINING.md:1-17]()

## Running Pre-training

Pre-training requires setting up the following jobs:

1. A single train job that processes experiences from all training netlists
2. A single reverb server for the replay buffer
3. Multiple collect jobs for each training netlist
4. One or more eval jobs for evaluation netlists

### Train Job Configuration

The train job needs to be configured with all training netlists. The order of netlists must match the `netlist_index` values provided to collect jobs.

```shell
python -m circuit_training.learning.train_ppo \
  --netlist_file=netlist_0 \
  --init_placement=init_placement_0 \
  --netlist_file=netlist_1 \
  --init_placement=init_placement_1 \
  --netlist_file=netlist_2 \
  --init_placement=init_placement_2 \
  --sequence_length=max_sequence_length \
  --gin_bindings="CircuittrainingPPOLearner.allow_variable_length_episodes=True"
```

Important parameters:
- `sequence_length`: Set to the maximum number of macros across all netlists
- `allow_variable_length_episodes`: Must be set to `True` for variable-length netlists

Sources: [docs/PRETRAINING.md:39-49]()

### Reverb Server Configuration

The reverb server needs to know how many netlists are being trained:

```shell
python -m circuit_training.learning.ppo_reverb_server \
  --num_netlists=3
```

Sources: [docs/PRETRAINING.md:53-56]()

### Collect Jobs Configuration

You need to run collect jobs for each training netlist, specifying the appropriate `netlist_index`:

```shell
# Collect jobs for netlist_0
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_0 \
  --init_placement=init_placement_0 \
  --netlist_index=0

# Collect jobs for netlist_1
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_1 \
  --init_placement=init_placement_1 \
  --netlist_index=1

# Collect jobs for netlist_2
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_2 \
  --init_placement=init_placement_2 \
  --netlist_index=2
```

For each netlist, you can run multiple collect jobs to accelerate data collection. All jobs for the same netlist should use the same `netlist_index`.

Sources: [docs/PRETRAINING.md:59-87]()

### Eval Jobs Configuration

Eval jobs are used to evaluate the policy on separate evaluation netlists:

```shell
python -m circuit_training.learning.eval \
  --netlist_file=netlist_3 \
  --init_placement=init_placement_3
```

You can run multiple eval jobs to evaluate performance on different netlists.

Sources: [docs/PRETRAINING.md:89-95]()

## Code Entity Mapping

The following diagram shows how the pre-training concepts map to specific code entities in the Circuit Training framework:

```mermaid
graph LR
    subgraph "Circuit Training Pre-training Code Entities"
        TrainPPO["train_ppo.py\nMain training loop"]
        PPOLearner["CircuittrainingPPOLearner\nlearner.py"]
        PPOCollect["ppo_collect.py\nExperience collection"]
        ReverbServer["ppo_reverb_server.py\nReplay buffer"]
        EvalModule["eval.py\nPolicy evaluation"]
        PPOAgent["CircuitPPOAgent\nagent.py"]
        ModelLib["model_lib.py\nNeural network definitions"]
    end
    
    TrainPPO --> PPOLearner
    TrainPPO --> PPOAgent
    PPOLearner --> ReverbServer
    PPOCollect --> ReverbServer
    PPOCollect --> TrainPPO
    EvalModule --> TrainPPO
    PPOAgent --> ModelLib
    
    NetlistInput["Netlist Protocol Buffers"] --> PPOCollect
    NetlistInput --> EvalModule
    
    PPOLearner --> CheckpointOutput["Policy Checkpoints"]
    EvalModule --> Metrics["Evaluation Metrics"]
```

Key files involved in pre-training:
- `circuit_training/learning/train_ppo.py`: Main training script
- `circuit_training/learning/ppo_reverb_server.py`: Replay buffer server
- `circuit_training/learning/ppo_collect.py`: Experience collection
- `circuit_training/learning/eval.py`: Policy evaluation
- `circuit_training/learning/learner.py`: PPO learning algorithm
- `circuit_training/learning/agent.py`: PPO agent definition
- `circuit_training/model/model_lib.py`: Neural network models

Sources: [docs/PRETRAINING.md:39-95]()

## Using Pre-trained Checkpoints

The Circuit Training repository provides a pre-trained checkpoint that was trained on 20 TPU blocks. You can use this checkpoint as a starting point for fine-tuning on your target netlists.

### Downloading and Using the Checkpoint

To use the pre-trained checkpoint:

1. Download and extract the checkpoint:
```shell
sudo curl https://storage.googleapis.com/rl-infra-public/circuit-training/tpu_checkpoint_20240815.tar.gz -o $PWD/tpu_checkpoint_20240815.tar.gz
tar -xvf tpu_checkpoint_20240815.tar.gz
CHECKPOINT_DIR=$PWD/tpu_checkpoint_20240815/
```

2. Use the checkpoint with the train job:
```shell
python -m circuit_training.learning.train_ppo \
  ... \
  --policy_checkpoint_dir=${CHECKPOINT_DIR} \
  --policy_saved_model_dir=${CHECKPOINT_DIR}
```

Sources: [README.md:390-422]()

## Best Practices

For optimal pre-training results:

1. **Diverse Training Data**: Include a variety of netlists with different characteristics
2. **In-Distribution Pre-training**: For best results, pre-train on netlists similar to your target designs
3. **Resource Allocation**: Assign more collect jobs to larger or more complex netlists
4. **Checkpoint Frequency**: Save checkpoints regularly to resume training if interrupted
5. **Evaluation Strategy**: Use evaluation netlists that represent your target application

The official recommendation is to pre-train on your own chip blocks when possible, as these will provide the most relevant placement experience for the RL agent.

Sources: [README.md:387-399]()

## Expected Results

Pre-training significantly improves placement quality compared to training from scratch. The README mentions that a properly pre-trained model can generate macro placements in hours that would typically take human chip designers weeks or months to perform.

The benefits of pre-training were quantified in the ISPD 2022 follow-up study, showing improvements in both solution quality and convergence speed.

Sources: [README.md:427-454]()

This guide provided an overview of the pre-training process in Circuit Training. For more specific information about the overall system architecture or training pipeline, please refer to the respective wiki pages.

---


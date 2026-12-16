<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 2 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.lua](train.lua)
- [util/CharSplitLMMinibatchLoader.lua](util/CharSplitLMMinibatchLoader.lua)

</details>



This document explains the training pipeline in char-rnn, which is implemented in the `train.lua` file. The training pipeline handles data loading, model initialization, optimization, and checkpointing for character-level language models. For information about the text generation process, see [Text Generation](#3).

## Overview

The training pipeline loads a text corpus, processes it into batches of character sequences, initializes a recurrent neural network model (LSTM, GRU, or basic RNN), trains it using backpropagation through time (BPTT), and periodically evaluates and saves model checkpoints.

```mermaid
flowchart TD
    subgraph "char-rnn Training Pipeline"
        Input["input.txt"] --> DataLoader["CharSplitLMMinibatchLoader"]
        DataLoader --> |"x_batches,<br/>y_batches"| Training["Training Loop"]
        
        ModelInit["Model Initialization"] --> |"protos.rnn"| Training
        ModelInit --> |"init_state"| Training
        
        Training --> |"periodic<br/>evaluation"| Validation["Validation"]
        Validation --> |"val_loss"| Checkpoint["Save Checkpoint"]
        
        OptimConfig["Optimization Config<br/>rmsprop"]-->Training
    end
```

Sources: [train.lua:1-376]()

## Data Processing

The training pipeline uses `CharSplitLMMinibatchLoader` to process the input text file. This loader performs several key functions:

1. Reads the input text file and creates a character vocabulary
2. Converts the text into a tensor of character indices
3. Reshapes the data into batches for efficient training
4. Splits the data into training, validation, and test sets

```mermaid
flowchart TD
    subgraph "CharSplitLMMinibatchLoader"
        Input["input.txt"] --> CheckFiles{"Check if preprocessed<br/>files exist"}
        
        CheckFiles -->|"No/Stale"| TextToTensor["text_to_tensor()"]
        CheckFiles -->|"Yes/Current"| LoadTensor["Load data.t7"]
        
        TextToTensor --> CreateVocab["Create vocabulary mapping"]
        CreateVocab --> ConvertData["Convert characters to tensor"]
        ConvertData --> SaveFiles["Save vocab.t7 and data.t7"]
        SaveFiles --> LoadTensor
        
        LoadTensor --> Reshape["Reshape data into batches"]
        Reshape --> SplitData["Split into train/val/test sets"]
        
        SplitData --> Loader["Loader object with<br/>x_batches, y_batches"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:1-180](), [train.lua:110-114]()

## Model Initialization

Before training begins, the pipeline initializes the RNN model based on the selected architecture:

1. Creates a model prototype according to the specified architecture (LSTM, GRU, or RNN)
2. Initializes model parameters randomly or loads them from a checkpoint
3. For LSTM models, sets forget gate biases to 1.0 to encourage remembering
4. Creates clones of the model for each timestep in the sequence
5. Initializes the hidden/cell states to zeros

```mermaid
flowchart TD
    subgraph "Model Initialization"
        ModelSelect{"Model Selection<br/>opt.model"} -->|"lstm"| LSTM["LSTM.lstm()"]
        ModelSelect -->|"gru"| GRU["GRU.gru()"]
        ModelSelect -->|"rnn"| RNN["RNN.rnn()"]
        
        LSTM & GRU & RNN --> Proto["protos.rnn"]
        
        InitParams{"Initialization Mode"} -->|"random"| RandomInit["Uniform(-0.08, 0.08)"]
        InitParams -->|"checkpoint"| LoadParams["Load from checkpoint"]
        
        RandomInit & LoadParams --> Params["params"]
        
        Proto --> CloneModels["Clone Models<br/>model_utils.clone_many_times()"]
        CloneModels --> ModelClones["clones.rnn[1..seq_length]"]
        
        InitState["Initialize State<br/>torch.zeros()"] --> StateList["init_state"]
    end
```

Sources: [train.lua:118-203]()

## Training Loop

The core of the training pipeline is the training loop, which:

1. Iterates for a specified number of epochs
2. Fetches minibatches of sequence data
3. Performs forward and backward passes through the RNN
4. Updates model parameters using RMSProp
5. Periodically evaluates on validation data and saves checkpoints
6. Applies learning rate decay schedule

```mermaid
flowchart TD
    subgraph "Training Loop"
        Iterations["iterations = opt.max_epochs * loader.ntrain"] --> LoopStart["for i = 1, iterations"]
        
        LoopStart --> GetBatch["loader:next_batch(1)<br/>prepro(x,y)"]
        GetBatch --> Forward["Forward Pass<br/>clones.rnn[t]:forward()"]
        Forward --> ComputeLoss["Loss Calculation<br/>clones.criterion[t]:forward()"]
        ComputeLoss --> Backward["Backward Pass<br/>clones.criterion[t]:backward()<br/>clones.rnn[t]:backward()"]
        Backward --> GradClip["Gradient Clipping<br/>grad_params:clamp()"]
        GradClip --> OptimUpdate["RMSProp Update<br/>optim.rmsprop()"]
        
        OptimUpdate --> CheckEval{"i % opt.eval_val_every == 0"}
        CheckEval -->|"Yes"| Evaluate["eval_split(2)<br/>(Validation)"]
        Evaluate --> SaveCheckpoint["Save Checkpoint<br/>torch.save()"]
        
        CheckEval -->|"No"| CheckEpoch{"End of epoch?"}
        CheckEpoch -->|"Yes"| LRDecay["Apply Learning Rate Decay"]
        CheckEpoch -->|"No"| LoopStart
        LRDecay --> LoopStart
        
        SaveCheckpoint --> LoopStart
    end
```

Sources: [train.lua:253-373]()

## Evaluation Process

The training pipeline includes an evaluation function `eval_split()` that:

1. Resets the batch pointer for the specified split (training, validation, or test)
2. Forward passes through the network without updating parameters
3. Calculates loss over the entire split or a specified number of batches
4. Returns the average loss

```mermaid
flowchart TD
    subgraph "eval_split Function"
        FnStart["eval_split(split_index, max_batches)"] --> ResetPointer["loader:reset_batch_pointer()"]
        ResetPointer --> InitState["Initialize rnn_state"]
        
        InitState --> BatchLoop["for i = 1, n (batches)"]
        BatchLoop --> GetBatch["loader:next_batch(split_index)"]
        GetBatch --> PrepBatch["prepro(x, y)"]
        
        PrepBatch --> SeqLoop["for t = 1, opt.seq_length"]
        SeqLoop --> Evaluate["clones.rnn[t]:evaluate()"]
        Evaluate --> Forward["Forward Pass"]
        Forward --> CalcLoss["Calculate Loss"]
        
        CalcLoss --> UpdateState["Update rnn_state"]
        UpdateState --> SeqLoop
        
        SeqLoop --> |"end seq loop"| CarryState["Carry over rnn_state"]
        CarryState --> BatchLoop
        
        BatchLoop --> |"end batch loop"| NormalizeLoss["Normalize Loss"]
        NormalizeLoss --> ReturnLoss["Return loss"]
    end
```

Sources: [train.lua:222-251]()

## Optimization and Backpropagation

The training pipeline uses the `feval` function to compute loss and gradients for optimization:

1. Fetches a minibatch from the training data
2. Performs a forward pass through the sequence
3. Accumulates loss for each timestep
4. Performs a backward pass to compute gradients
5. Applies gradient clipping to prevent exploding gradients
6. Returns the loss and gradient parameters for the optimizer

```mermaid
flowchart TD
    subgraph "feval Function (Optimization)"
        FnStart["feval(x)"] --> ZeroGrad["grad_params:zero()"]
        ZeroGrad --> GetBatch["loader:next_batch(1)<br/>prepro(x,y)"]
        GetBatch --> InitState["Initialize rnn_state"]
        
        InitState --> ForwardLoop["for t = 1, opt.seq_length"]
        ForwardLoop --> Training["clones.rnn[t]:training()"]
        Training --> Forward["Forward Pass"]
        Forward --> SaveState["Save State"]
        SaveState --> AccumLoss["Accumulate Loss"]
        AccumLoss --> ForwardLoop
        
        ForwardLoop --> |"end forward"| NormLoss["Normalize Loss"]
        NormLoss --> BackwardInit["Initialize drnn_state"]
        
        BackwardInit --> BackwardLoop["for t = opt.seq_length, 1, -1"]
        BackwardLoop --> BackCriterion["clones.criterion[t]:backward()"]
        BackCriterion --> BackModel["clones.rnn[t]:backward()"]
        BackModel --> PropGradient["Propagate Gradients"]
        PropGradient --> BackwardLoop
        
        BackwardLoop --> |"end backward"| TransferState["Transfer Final State to Initial"]
        TransferState --> ClipGrad["Clip Gradients"]
        ClipGrad --> Return["Return loss, grad_params"]
    end
```

Sources: [train.lua:253-301]()

## Checkpoint Management

The training pipeline periodically saves checkpoints containing:

1. Model prototypes (`protos`)
2. Training options (`opt`)
3. Training and validation loss history
4. Current iteration and epoch
5. Character vocabulary mapping

Checkpoints are saved in the specified checkpoint directory with filenames that include the model type, epoch, and validation loss.

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        Eval["Evaluate Validation"] --> ValLoss["val_loss"]
        ValLoss --> FormatPath["Format Checkpoint Path<br/>lm_{savefile}_epoch{epoch}_{val_loss}.t7"]
        
        FormatPath --> CreateCheckpoint["Create Checkpoint Table"]
        
        CreateCheckpoint --> AddProtos["Add protos"]
        AddProtos --> AddOpt["Add opt"]
        AddOpt --> AddLosses["Add loss history"]
        AddLosses --> AddState["Add iteration/epoch"]
        AddState --> AddVocab["Add vocab_mapping"]
        
        AddVocab --> SaveFile["torch.save(savefile, checkpoint)"]
    end
```

Sources: [train.lua:337-354]()

## Learning Rate Scheduling

The training pipeline implements learning rate decay:

1. Starts with the initial learning rate specified by `opt.learning_rate`
2. After `opt.learning_rate_decay_after` epochs, begins decaying the learning rate
3. Multiplies the learning rate by `opt.learning_rate_decay` at the end of each epoch
4. Updates the learning rate in the optimizer state

```mermaid
flowchart TD
    subgraph "Learning Rate Decay"
        CheckEpoch{"i % loader.ntrain == 0"} -->|"Yes"| CheckDecay{"opt.learning_rate_decay < 1"}
        CheckDecay -->|"Yes"| CheckAfter{"epoch >= opt.learning_rate_decay_after"}
        
        CheckAfter -->|"Yes"| GetFactor["decay_factor = opt.learning_rate_decay"]
        GetFactor --> ApplyDecay["optim_state.learningRate = <br/>optim_state.learningRate * decay_factor"]
        
        CheckAfter -->|"No"| Skip["Skip Decay"]
        CheckDecay -->|"No"| Skip
        CheckEpoch -->|"No"| Skip
    end
```

Sources: [train.lua:328-335]()

## Full Training Pipeline Integration

This diagram shows how all components of the training pipeline interact to form the complete training system:

```mermaid
flowchart TD
    subgraph "Complete Training Pipeline"
        Input["input.txt"] --> DataLoader["CharSplitLMMinibatchLoader.create()"]
        DataLoader --> |"x_batches,y_batches"| TrainLoop["Training Loop"]
        
        ConfigSetup["Command-line Options<br/>cmd:parse()"] --> |"opt"| ModelConfig["Model Configuration"]
        ConfigSetup --> |"opt"| DataLoader
        ConfigSetup --> |"opt"| OptimConfig["Optimization Config"]
        
        ModelConfig --> ModelType{"opt.model"}
        
        ModelType -->|"lstm"| LSTMInit["LSTM.lstm()"]
        ModelType -->|"gru"| GRUInit["GRU.gru()"]
        ModelType -->|"rnn"| RNNInit["RNN.rnn()"]
        
        LSTMInit & GRUInit & RNNInit --> ModelProto["protos.rnn"]
        ModelProto --> ModelClone["model_utils.clone_many_times()"]
        ModelClone --> ClonedModels["clones.rnn[]"]
        
        ClonedModels --> TrainLoop
        OptimConfig --> |"optim_state"| TrainLoop
        
        TrainLoop --> |"feval"| OptimStep["optim.rmsprop()"]
        OptimStep --> |"updated params"| TrainLoop
        
        TrainLoop --> |"periodic"| Evaluation["eval_split()"]
        Evaluation --> |"val_loss"| SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> |"checkpoint"| TrainLoop
        
        TrainLoop --> |"epoch complete"| LRDecay["Learning Rate Decay"]
        LRDecay --> |"updated optim_state"| TrainLoop
    end
```

Sources: [train.lua:1-376](), [util/CharSplitLMMinibatchLoader.lua:1-180]()

## Command-Line Interface

The training pipeline is configured through command-line options that control all aspects of training:

| Category | Option | Default | Description |
|----------|--------|---------|-------------|
| **Data** | `-data_dir` | `data/tinyshakespeare` | Directory containing input.txt file |
| **Model** | `-rnn_size` | 128 | Size of RNN internal state |
| | `-num_layers` | 2 | Number of layers in the RNN |
| | `-model` | `lstm` | Model type: lstm, gru, or rnn |
| **Optimization** | `-learning_rate` | 2e-3 | Initial learning rate |
| | `-learning_rate_decay` | 0.97 | Learning rate decay factor |
| | `-learning_rate_decay_after` | 10 | Epoch after which to start decaying learning rate |
| | `-decay_rate` | 0.95 | Decay rate for RMSProp |
| | `-dropout` | 0 | Dropout probability (0 = no dropout) |
| | `-seq_length` | 50 | Number of timesteps to unroll for |
| | `-batch_size` | 50 | Number of sequences to train in parallel |
| | `-max_epochs` | 50 | Number of full passes through the training data |
| | `-grad_clip` | 5 | Clip gradients at this value |
| **Data Splits** | `-train_frac` | 0.95 | Fraction of data for training |
| | `-val_frac` | 0.05 | Fraction of data for validation |
| **Checkpointing** | `-eval_val_every` | 1000 | Iterations between validation evaluations |
| | `-checkpoint_dir` | `cv` | Directory for saving checkpoints |
| | `-savefile` | `lstm` | Base filename for checkpoints |
| **Hardware** | `-gpuid` | 0 | Which GPU to use (-1 = CPU) |
| | `-opencl` | 0 | Use OpenCL instead of CUDA |

Sources: [train.lua:30-65]()

---


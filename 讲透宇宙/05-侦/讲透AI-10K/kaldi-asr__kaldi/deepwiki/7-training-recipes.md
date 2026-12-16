<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 7 Training Recipes · fetched 2026-11-19 -->

# Training Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/ami/s5/cmd.sh](egs/ami/s5/cmd.sh)
- [egs/ami/s5b/README.txt](egs/ami/s5b/README.txt)
- [egs/ami/s5b/cmd.sh](egs/ami/s5b/cmd.sh)
- [egs/ami/s5b/conf/ami_beamformit.cfg](egs/ami/s5b/conf/ami_beamformit.cfg)
- [egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh](egs/ami/s5b/local/chain/tuning/run_tdnn_1d.sh)
- [egs/ami/s5b/run.sh](egs/ami/s5b/run.sh)
- [egs/ami/s5c/run.sh](egs/ami/s5c/run.sh)
- [egs/an4/s5/cmd.sh](egs/an4/s5/cmd.sh)
- [egs/rm/s5/cmd.sh](egs/rm/s5/cmd.sh)
- [egs/swbd/s5c/RESULTS](egs/swbd/s5c/RESULTS)
- [egs/swbd/s5c/cmd.sh](egs/swbd/s5c/cmd.sh)
- [egs/swbd/s5c/local/nnet3/compare_wer_general.sh](egs/swbd/s5c/local/nnet3/compare_wer_general.sh)
- [egs/swbd/s5c/local/nnet3/run_lstm.sh](egs/swbd/s5c/local/nnet3/run_lstm.sh)
- [egs/swbd/s5c/local/nnet3/run_tdnn.sh](egs/swbd/s5c/local/nnet3/run_tdnn.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_c.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_d_disc.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_e.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1a.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1b.sh)
- [egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh](egs/swbd/s5c/local/nnet3/tuning/run_tdnn_lfr1c.sh)
- [egs/tedlium/s5_r2/cmd.sh](egs/tedlium/s5_r2/cmd.sh)
- [egs/tedlium/s5_r2_wsj/cmd.sh](egs/tedlium/s5_r2_wsj/cmd.sh)
- [egs/timit/s5/cmd.sh](egs/timit/s5/cmd.sh)
- [egs/wsj/s5/RESULTS](egs/wsj/s5/RESULTS)
- [egs/wsj/s5/cmd.sh](egs/wsj/s5/cmd.sh)
- [egs/wsj/s5/run.sh](egs/wsj/s5/run.sh)
- [egs/wsj/s5/steps/libs/common.py](egs/wsj/s5/steps/libs/common.py)
- [egs/wsj/s5/steps/libs/nnet3/report/log_parse.py](egs/wsj/s5/steps/libs/nnet3/report/log_parse.py)
- [egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/chain_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/common.py](egs/wsj/s5/steps/libs/nnet3/train/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/acoustic_model.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/common.py)
- [egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py](egs/wsj/s5/steps/libs/nnet3/train/frame_level_objf/raw_model.py)
- [egs/wsj/s5/steps/nnet3/chain/train.py](egs/wsj/s5/steps/nnet3/chain/train.py)
- [egs/wsj/s5/steps/nnet3/components.py](egs/wsj/s5/steps/nnet3/components.py)
- [egs/wsj/s5/steps/nnet3/lstm/make_configs.py](egs/wsj/s5/steps/nnet3/lstm/make_configs.py)
- [egs/wsj/s5/steps/nnet3/lstm/train.sh](egs/wsj/s5/steps/nnet3/lstm/train.sh)
- [egs/wsj/s5/steps/nnet3/report/generate_plots.py](egs/wsj/s5/steps/nnet3/report/generate_plots.py)
- [egs/wsj/s5/steps/nnet3/tdnn/make_configs.py](egs/wsj/s5/steps/nnet3/tdnn/make_configs.py)
- [egs/wsj/s5/steps/nnet3/train_dnn.py](egs/wsj/s5/steps/nnet3/train_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_dnn.py](egs/wsj/s5/steps/nnet3/train_raw_dnn.py)
- [egs/wsj/s5/steps/nnet3/train_raw_rnn.py](egs/wsj/s5/steps/nnet3/train_raw_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_rnn.py](egs/wsj/s5/steps/nnet3/train_rnn.py)
- [egs/wsj/s5/steps/nnet3/train_tdnn.sh](egs/wsj/s5/steps/nnet3/train_tdnn.sh)
- [egs/wsj/s5/utils/shuffle_list.pl](egs/wsj/s5/utils/shuffle_list.pl)

</details>



This page provides an overview of the training recipes in Kaldi, which are scripts that orchestrate the entire process of building speech recognition models. Training recipes handle tasks from data preparation through feature extraction, model initialization, training iterations, and finally model evaluation. For information about specific neural network architectures like TDNN or RNN, see the [Neural Network Framework](#3).

## Overview of Training Recipes

Kaldi training recipes are organized as shell scripts that implement complete workflows for building speech recognition systems. These recipes are typically found in the `egs/` (examples) directory, with subdirectories for different datasets such as Wall Street Journal (WSJ), Switchboard (SWBD), and others.

The main entry point for most recipes is the `run.sh` script in the dataset's directory (e.g., `egs/wsj/s5/run.sh`). This script calls more specialized scripts in the `steps/` directory to perform specific tasks in the training pipeline.

Sources: [egs/wsj/s5/run.sh:1-42](), [egs/wsj/s5/steps/nnet3/chain/train.py:1-20](), [egs/wsj/s5/steps/nnet3/train_rnn.py:1-20]()

## Recipe Structure and Execution Flow

Kaldi recipes are designed to be run in stages, allowing users to restart from specific points without redoing previous steps. This is controlled by the `stage` variable in most scripts.

### Typical Training Recipe Flow

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Feature Extraction"]
    B --> C["Initial GMM Training"]
    C --> D["Alignments Generation"]
    D --> E["Neural Network Training"]
    E --> F["Decoding & Evaluation"]
    
    subgraph "Preprocessing"
        A
        B
    end
    
    subgraph "GMM Steps"
        C
        D
    end
    
    subgraph "Neural Network Steps"
        E
        F
    end

    %% Control flow options
    G["Stage Controls"] -.-> A
    G -.-> B
    G -.-> C
    G -.-> D
    G -.-> E
    G -.-> F
```

The following is a simplified view of the main stages in a typical Kaldi recipe:

1. **Data Preparation**: Convert and organize raw data, prepare transcriptions
2. **Feature Extraction**: Extract MFCC, FBANK, or other features
3. **Initial GMM Training**: Train monophone and triphone GMM-HMM models
4. **Alignments Generation**: Generate frame-level alignments for neural network training
5. **Neural Network Training**: Train neural network models (TDNN, LSTM, etc.)
6. **Decoding & Evaluation**: Decode test data and evaluate model performance

Sources: [egs/wsj/s5/run.sh:30-86](), [egs/wsj/s5/run.sh:89-107](), [egs/wsj/s5/run.sh:109-149](), [egs/wsj/s5/run.sh:151-195](), [egs/wsj/s5/run.sh:197-248]()

### Example from WSJ Recipe

Here's an excerpt of stages from the WSJ recipe:

1. **Stage 0**: Data preparation and feature extraction
2. **Stage 1**: Monophone training
3. **Stage 2**: First triphone training (tri1)
4. **Stage 3**: LDA+MLLT training (tri2b)
5. **Stage 4**: SAT training (tri3b)
6. **Stage 5**: Pronunciation and silence probabilities estimation
7. **Stage 6**: SAT training with pronunciation probabilities (tri4b)
8. **Stage 7**: Chain model training

Sources: [egs/wsj/s5/run.sh:30-326]()

## Neural Network Training Process

Kaldi supports training various neural network architectures through specialized Python scripts and shell wrappers. The training process involves several important components:

### Training Process Components

```mermaid
flowchart TD
    A["Training Data\n(egs dir)"] --> B["Model Initialization"]
    B --> C["Training Iterations"]
    C --> D["Model Combination"]
    D --> E["Final Model"]
    
    subgraph "Training Iteration"
        F["Forward/Backward Pass"] --> G["Parameter Update"]
        G --> H["Diagnostics"]
        H --> I["Learning Rate Update"]
    end
    
    C -.-> F
    I -.-> C
    
    J["Training Options"] --> B
    J --> C
    K["Parallel Processing"] --> C
    L["GPU Acceleration"] --> C
```

The key components in neural network training are:

1. **Example (egs) Preparation**: Creating training examples with appropriate context
2. **Model Initialization**: Setting up the initial model structure
3. **Training Iterations**: Running multiple epochs of training with parameter updates
4. **Model Combination**: Combining models from different iterations for improved performance
5. **Diagnostics**: Computing validation set performance and other diagnostics

Sources: [steps/nnet3/train_dnn.py:168-366](), [steps/nnet3/train_rnn.py:223-296](), [steps/libs/nnet3/train/frame_level_objf/common.py:174-316]()

## Supported Neural Network Types

Kaldi training recipes support several types of neural networks, each with specialized training scripts:

### Neural Network Architectures in Kaldi

```mermaid
classDiagram
    class NeuralNetwork {
        <<interface>>
        +Propagate()
        +Backpropagate()
    }
    
    class TDNN {
        +SpliceIndexes
        +NonlinearType
    }
    
    class LSTM {
        +CellDim
        +RecurrentProjectionDim
        +NonRecurrentProjectionDim
        +ClippingThreshold
    }
    
    class RNN {
        +ChunkWidth
        +RecurrentConnections
    }
    
    class DNN {
        +FramesPerEg
        +NonlinearType
    }
    
    class ChainModel {
        +FrameSubsamplingFactor
        +XentRegularize
        +LeakyHMMCoefficient
    }
    
    NeuralNetwork <|-- TDNN
    NeuralNetwork <|-- LSTM
    NeuralNetwork <|-- RNN
    NeuralNetwork <|-- DNN
    NeuralNetwork <|-- ChainModel
```

1. **TDNN (Time Delay Neural Network)**
   - Trained using: `steps/nnet3/tdnn/train.sh` or `steps/nnet3/train_dnn.py`
   - Configuration: `steps/nnet3/tdnn/make_configs.py`
   - Features: Uses spliced input with different context at each layer

2. **LSTM (Long Short-Term Memory)**
   - Trained using: `steps/nnet3/lstm/train.sh` or `steps/nnet3/train_rnn.py`
   - Configuration: `steps/nnet3/lstm/make_configs.py`
   - Features: Support for recurrent and non-recurrent projections, clipping

3. **Chain Models**
   - Trained using: `steps/nnet3/chain/train.py`
   - Features: Frame subsampling, LF-MMI objective function, cross-entropy regularization

4. **Basic DNN**
   - Trained using: `steps/nnet3/train_dnn.py`
   - Features: Simple feedforward architecture with frame-level objectives

5. **RNN**
   - Trained using: `steps/nnet3/train_rnn.py`
   - Features: General RNN training with chunk-based processing

Sources: [steps/nnet3/tdnn/make_configs.py:1-50](), [steps/nnet3/lstm/train.sh:1-70](), [steps/nnet3/chain/train.py:38-111](), [steps/nnet3/train_dnn.py:38-97](), [steps/nnet3/train_rnn.py:38-133]()

## Training Scripts and Arguments

The neural network training scripts accept numerous arguments to control the training process. Common argument categories include:

### Main Training Script Arguments

| Category | Examples | Description |
|----------|----------|-------------|
| **Data Options** | `--feat-dir`, `--ali-dir`, `--lat-dir` | Directories for features, alignments, and lattices |
| **Neural Network Options** | `--splice-indexes`, `--xent-regularize`, `--relu-dim` | Parameters that define network architecture |
| **Training Options** | `--num-epochs`, `--initial-effective-lrate`, `--final-effective-lrate` | Control the training schedule |
| **Optimization Options** | `--momentum`, `--max-param-change`, `--proportional-shrink` | Control the optimization process |
| **Hardware Options** | `--use-gpu`, `--num-jobs-initial`, `--num-jobs-final` | Control hardware usage |
| **Diagnostic Options** | `--compute-per-dim-accuracy`, `--stage` | Control diagnostics and resuming |

Sources: [steps/nnet3/chain/train.py:38-111](), [steps/nnet3/train_rnn.py:38-63](), [steps/nnet3/train_dnn.py:55-97](), [steps/nnet3/lstm/train.sh:16-105]()

## Example Extraction and Training Iterations

The training process involves creating examples and running multiple iterations of training:

### Example Generation and Training

```mermaid
flowchart TD
    A["Raw Features"] --> B["Add Context/Splice Features"]
    B --> C["Create Chunks for RNNs"]
    C --> D["Create Example Archives"]
    D --> E["Training Iteration Loop"]
    
    subgraph "Example Generation"
        A
        B
        C
        D
    end
    
    subgraph "Training Loop"
        E --> F["Shuffle Examples"]
        F --> G["Create Minibatches"]
        G --> H["Forward/Backward Pass"]
        H --> I["Update Model Parameters"]
        I --> J["Next Iteration"]
        J --> E
    end
    
    K["iVector Features"] -.-> B
    L["Alignments/Lattices"] -.-> D
```

1. **Example Generation**:
   - Extract features with context for each frame
   - For RNNs, create chunks of frames
   - Store examples in archives for efficient access during training

2. **Training Iterations**:
   - Shuffle examples for each iteration
   - Create minibatches
   - Perform forward and backward passes
   - Update model parameters
   - Adjust learning rate according to schedule

Sources: [steps/nnet3/train_dnn.py:237-253](), [steps/nnet3/train_rnn.py:299-319](), [steps/libs/nnet3/train/frame_level_objf/common.py:174-222]()

## Chain Model Training

Chain models are a special type of neural network in Kaldi that use the lattice-free MMI (LF-MMI) objective function. They have some unique aspects in their training recipe:

### Chain Model Training Process

```mermaid
flowchart TD
    A["Feature Extraction"] --> B["Tree Building"]
    B --> C["Phone Language Model"]
    C --> D["Denominator FST"]
    D --> E["Example Generation"]
    E --> F["Neural Network Training"]
    
    subgraph "Chain-Specific Components"
        C
        D
    end
    
    G["Numerator Lattices"] --> E
    H["Frame Subsampling"] --> E
    I["Leaky HMM"] --> F
    J["Cross-Entropy Regularization"] --> F
```

Unique aspects of chain model training:

1. **Phone Language Model**:
   - Created using the `create_phone_lm` function
   - Used to build the denominator graph for LF-MMI training

2. **Denominator FST**:
   - Created using the `create_denominator_fst` function
   - Represents all possible phone sequences for the LF-MMI objective

3. **Frame Subsampling**:
   - Chain models typically use frame subsampling (e.g., factor of 3)
   - Reduces computational requirements and allows modeling longer contexts

4. **Example Generation**:
   - Uses the `generate_chain_egs` function
   - Creates examples with both numerator and denominator information

Sources: [steps/nnet3/chain/train.py:25-45](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:25-63](), [steps/libs/nnet3/train/chain_objf/acoustic_model.py:65-118]()

## Parallel Training and Hardware Usage

Kaldi training recipes support parallel training across multiple jobs and GPU acceleration:

### Parallel Processing Configuration

```mermaid
flowchart TD
    A["run.sh Script"] --> B["cmd.sh Configuration"]
    B --> C["Cluster/Queue Settings"]
    
    A --> D["Training Script"]
    D --> E["num_jobs_initial/num_jobs_final"]
    E --> F["Job Scheduling"]
    
    A --> G["Feature Extraction"]
    G --> H["Data Splitting"]
    H --> I["Parallel Feature Jobs"]
    
    D --> J["use_gpu Setting"]
    J --> K["GPU Jobs"]
    
    subgraph "Queue Options"
        B
        C
    end
    
    subgraph "Job Control"
        E
        F
        J
        K
    end
```

Key aspects of parallel processing:

1. **Job Control**:
   - `num_jobs_initial` and `num_jobs_final` control the number of parallel jobs
   - Jobs typically increase throughout training to speed up later iterations

2. **Queue Configuration**:
   - `cmd.sh` defines queue submission commands (e.g., `queue.pl`, `slurm.pl`)
   - Can be adjusted based on the compute environment

3. **GPU Usage**:
   - Controlled by the `use_gpu` parameter
   - Training scripts detect CUDA availability and configure accordingly

Sources: [egs/wsj/s5/cmd.sh:1-10](), [steps/nnet3/train_dnn.py:129-164](), [steps/nnet3/train_rnn.py:184-218](), [egs/rm/s5/cmd.sh:1-5](), [egs/swbd/s5c/cmd.sh:1-1]()

## Results and Evaluation

Training recipes include methods for evaluating and visualizing model performance:

### Evaluation and Reporting

```mermaid
flowchart TD
    A["Train Neural Network"] --> B["Compute Objective Function"]
    B --> C["Generate Progress Reports"]
    C --> D["Plot Learning Curves"]
    
    A --> E["Decode Test Sets"]
    E --> F["Score Outputs"]
    F --> G["Calculate WER"]
    
    H["Log Parser"] --> C
    H --> D
    
    subgraph "Training Diagnostics"
        B
        C
        D
    end
    
    subgraph "Performance Evaluation"
        E
        F
        G
    end
```

Key aspects of evaluation:

1. **Training Diagnostics**:
   - Training and validation set objective function values
   - Learning curves and saturation measurements
   - Parameter update statistics

2. **Decoding and Scoring**:
   - Word error rate (WER) on test sets
   - Different language models and rescoring methods
   - Results typically stored in RESULTS files

3. **Visualization**:
   - The `steps/nnet3/report/generate_plots.py` script creates visualizations
   - Plots show learning curves, model convergence, and performance

Sources: [steps/nnet3/report/generate_plots.py:1-40](), [egs/wsj/s5/RESULTS:1-14](), [egs/swbd/s5c/RESULTS:1-42]()

## Common Training Recipe Patterns

Several patterns are common across different training recipes in Kaldi:

1. **Stage-Based Execution**: All recipes use a stage variable to allow resuming from specific points

2. **Progressive Model Complexity**: Recipes start with simple models (monophone) and progress to more complex ones (triphone, neural networks)

3. **Parameter Averaging**: Models are often averaged across iterations for improved performance

4. **Learning Rate Scheduling**: Learning rates are typically scheduled to decrease over the course of training

5. **Data Subsets**: Initial training stages often use subsets of data before expanding to the full dataset

Sources: [egs/wsj/s5/run.sh:30-86](), [steps/libs/nnet3/train/common.py:276-307](), [steps/nnet3/train_dnn.py:320-341]()

## Customizing Training Recipes

To customize a training recipe for your own data:

1. **Copy an Example Recipe**: Start with a recipe for a similar dataset/task

2. **Modify Data Paths**: Update data directories and paths

3. **Adjust Model Parameters**: Modify neural network architecture, learning rates, etc.

4. **Tune Training Options**: Adjust number of epochs, batch sizes, etc.

5. **Adapt Compute Resources**: Modify number of jobs and GPU usage for your environment

6. **Run in Stages**: Execute the script in stages, checking results at each stage

Sources: [egs/wsj/s5/run.sh:1-30](), [egs/swbd/s5c/local/nnet3/run_lstm.sh:1-63](), [egs/swbd/s5c/local/nnet3/run_tdnn.sh:1-12]()

## Conclusion

Kaldi training recipes provide a comprehensive framework for building speech recognition systems from data preparation through model training and evaluation. The modular design allows users to customize recipes for different datasets and experiment with various neural network architectures. Understanding the structure and components of these recipes is essential for effective use of the Kaldi toolkit.

---


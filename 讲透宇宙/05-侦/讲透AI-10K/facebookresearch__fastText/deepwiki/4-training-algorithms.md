<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 4 Training Algorithms · fetched 2026-11-19 -->

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/autotune.md](docs/autotune.md)
- [docs/supervised-tutorial.md](docs/supervised-tutorial.md)
- [src/fasttext.cc](src/fasttext.cc)
- [website/siteConfig.js](website/siteConfig.js)
- [website/static/tabber.js](website/static/tabber.js)

</details>



This page describes the different training algorithms implemented in the fastText library. These algorithms are at the core of fastText's capabilities for text classification and word vector representation learning. For details about model architecture, see [Model Architecture](#2.3), and for evaluation metrics, see [Evaluation Metrics](#4.3).

## Overview

FastText provides three main training algorithms:

1. **Supervised learning** - Used for text classification tasks
2. **CBOW (Continuous Bag of Words)** - Used for learning word embeddings 
3. **Skipgram** - Used for learning word embeddings

Each algorithm utilizes the same underlying model architecture but differs in how inputs are processed and how the model is updated during training.

```mermaid
flowchart TB
    subgraph "FastText Library"
        Train["train()"]
        Train --> |"model_name::sup"| Supervised["supervised()"]
        Train --> |"model_name::cbow"| CBOW["cbow()"]
        Train --> |"model_name::sg"| Skipgram["skipgram()"]

        Supervised --> ModelUpdate["Model::update()"]
        CBOW --> ModelUpdate
        Skipgram --> ModelUpdate

        ModelUpdate --> Loss["Loss Functions"]
        Loss --> HS["Hierarchical Softmax"]
        Loss --> NS["Negative Sampling"]
        Loss --> SM["Softmax"]
        Loss --> OVA["One-vs-All"]
    end
```

Sources: [src/fasttext.cc:632-678](), [src/fasttext.cc:743-769]()

## Training Process Flow

The training process in fastText follows these steps:

```mermaid
flowchart TD
    Start([Start Training]) --> Init["Initialize Dictionary & Data"]
    Init --> CreateMatrices["Create Input/Output Matrices"]
    CreateMatrices --> BuildModel["Build Model & Loss Function"]
    BuildModel --> StartThreads["Start Training Threads"]
    StartThreads --> Process["Process Input Data"]
    Process --> Update["Update Model Parameters"]
    Update --> CheckConvergence{"Check for\nconvergence"}
    CheckConvergence --> |"Not converged"| Process
    CheckConvergence --> |"Converged"| End([Training Complete])
```

The training flow for all algorithms is managed by the `train()` method, which:

1. Initializes a dictionary from the input data
2. Creates input and output matrices (either randomly or from pre-trained vectors)
3. Builds the model with the appropriate loss function
4. Starts multiple training threads to process the data in parallel

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:779-816]()

## Training Algorithms Details

### Supervised Learning

Supervised learning in fastText is used for text classification tasks. Given a text, the model predicts one or more labels.

```mermaid
flowchart LR
    subgraph "Supervised Learning"
        Input["Input Text"] --> Tokens["Tokenized Text"]
        Tokens --> Features["Word & n-gram Features"]
        Features --> HiddenLayer["Hidden Layer\n(Average of Features)"]
        HiddenLayer --> Output["Output Layer\n(Label Probabilities)"]
        Output --> PredictedLabels["Predicted Labels"]
    end
```

The supervised algorithm:

1. Takes a line of text and its associated labels
2. If using one-vs-all loss, updates for all labels simultaneously
3. Otherwise, randomly selects one label and updates the model
4. Uses subword information (n-grams) to handle out-of-vocabulary words

Sources: [src/fasttext.cc:370-385]()

### CBOW (Continuous Bag of Words)

CBOW predicts a target word based on its context (surrounding words). It learns word embeddings by training the model to predict the middle word given its surrounding context.

```mermaid
flowchart LR
    subgraph "CBOW Algorithm"
        Context["Context Words"] --> Embedding["Context Embeddings"]
        Embedding --> Average["Average Embedding"]
        Average --> Projection["Projection Layer"]
        Projection --> Prediction["Predicted Target Word"]
    end
```

The CBOW algorithm:

1. For each word in the text:
   - Selects a random window size (1 to `ws`)
   - Collects all words and their n-grams within this window
   - Updates the model to predict the center word from its context

Sources: [src/fasttext.cc:387-404]()

### Skipgram

Skipgram is the opposite of CBOW. It predicts context words based on a target word, learning word embeddings by training the model to predict surrounding words given the center word.

```mermaid
flowchart LR
    subgraph "Skipgram Algorithm"
        TargetWord["Target Word"] --> Embedding["Word Embedding"]
        Embedding --> Projection["Projection Layer"]
        Projection --> PredictedContext["Predicted Context Words"]
    end
```

The skipgram algorithm:

1. For each word in the text:
   - Selects a random window size (1 to `ws`)
   - For each position in the window:
     - Updates the model to predict the context word using the target word's n-grams

Sources: [src/fasttext.cc:406-420]()

## Loss Functions

FastText supports four different loss functions for training:

| Loss Function | Flag | Purpose | Characteristics |
|---------------|------|---------|----------------|
| Hierarchical Softmax | `hs` | Efficient training with large output space | Uses a binary tree to reduce computation |
| Negative Sampling | `ns` | Efficient training with large output space | Samples negative examples for faster training |
| Softmax | `softmax` | Standard classification | Full probability distribution over all outputs |
| One-vs-All | `ova` | Multi-label classification | Treats each label independently |

The loss function is selected when creating the model and affects both training speed and model accuracy.

Sources: [src/fasttext.cc:32-48]()

## Training Thread Management

FastText uses multi-threading to speed up the training process. Each thread processes a portion of the input data.

```mermaid
flowchart TB
    subgraph "Thread Management"
        MainThread["Main Thread"] --> StartTraining["startThreads()"]
        StartTraining --> |"Create threads"| T1["Thread 1"]
        StartTraining --> |"Create threads"| T2["Thread 2"]
        StartTraining --> |"Create threads"| T3["Thread 3"] 
        StartTraining --> |"Create threads"| T4["Thread n"]
        
        T1 --> TrainThread["trainThread()"]
        T2 --> TrainThread
        T3 --> TrainThread
        T4 --> TrainThread
        
        TrainThread --> |"Process data"| ModelUpdates["Model Updates"]
        TrainThread --> |"Report"| ProgressTracking["Progress Tracking"]
    end
```

The thread management process:

1. `startThreads()` initializes training variables and creates worker threads
2. Each thread processes a different segment of the input file
3. Threads update a shared token counter and loss value
4. The main thread periodically reports progress
5. Training continues until all threads complete or an exception occurs

Sources: [src/fasttext.cc:632-678](), [src/fasttext.cc:779-816]()

## Key Training Parameters

The following parameters significantly impact training behavior:

| Parameter | Purpose | Default | Typical Range |
|-----------|---------|---------|---------------|
| `-epoch` | Number of training epochs | 5 | 5-50 |
| `-lr` | Learning rate | 0.05 | 0.1-1.0 |
| `-ws` | Window size (context window) | 5 | 2-10 |
| `-dim` | Embedding dimension | 100 | 50-300 |
| `-wordNgrams` | Max length of word n-grams | 1 | 1-5 |
| `-loss` | Loss function | `ns` | `ns`, `hs`, `softmax`, `ova` |
| `-thread` | Number of threads | 12 | 1-# of cores |
| `-bucket` | Number of buckets for hashing | 2,000,000 | Depends on data size |

Sources: [docs/supervised-tutorial.md:394-403](), [docs/supervised-tutorial.md:485-498]()

## Training Progress Monitoring

During training, fastText provides real-time progress information:

```
Progress: 100.0% words/sec/thread: 75366 lr: 0.000000 loss: 3.226064 eta: 0h0m
```

This information includes:
- Training progress as percentage
- Processing speed (words per second per thread)
- Current learning rate (decreases linearly during training)
- Current loss value
- Estimated time remaining

Sources: [src/fasttext.cc:274-303]()

## Automatic Hyperparameter Optimization

FastText includes an automatic hyperparameter tuning feature that can find optimal training parameters:

```mermaid
flowchart TD
    Start([Start Autotuning]) --> Validation["Specify Validation File"]
    Validation --> TuningLoop["Try Parameter Combinations"]
    TuningLoop --> Evaluate["Evaluate on Validation Set"]
    Evaluate --> |"Not best yet"| TuningLoop
    Evaluate --> |"Best so far"| SaveBest["Save Best Parameters"]
    SaveBest --> TimeCheck{"Time limit\nreached?"}
    TimeCheck --> |"No"| TuningLoop
    TimeCheck --> |"Yes"| Retrain["Retrain with Best Parameters"]
    Retrain --> End([Return Optimized Model])
```

Autotuning:
1. Tests different combinations of hyperparameters
2. Evaluates each combination on a validation set
3. Returns the model with the best performance
4. Can optimize for specific metrics (f1-score, precision, recall)
5. Can target a specific model size with quantization

Sources: [docs/autotune.md:15-67]()

## Quantization and Training

Quantization is a compression technique that can be applied after or during training:

1. **Post-training quantization**:
   - Compress a trained model without retraining
   - Minimal impact on accuracy with significant size reduction

2. **Quantization with retraining**:
   - Train a smaller model from scratch
   - Can maintain accuracy while reducing size
   - Uses parameters like `-cutoff`, `-retrain`, `-qnorm`, `-qout`, and `-dsub`

Autotuning can optimize quantization parameters to achieve a specific model size while maximizing accuracy.

Sources: [docs/autotune.md:70-104](), [src/fasttext.cc:323-368]()

## Conclusion

FastText's training algorithms are designed for efficiency and flexibility, supporting both text classification and word embedding tasks. The supervised algorithm is optimized for classification tasks, while CBOW and skipgram focus on learning high-quality word representations. 

The choice of algorithm, loss function, and hyperparameters should be guided by the specific task and dataset characteristics. For optimal results, consider using the automatic hyperparameter tuning feature to find the best configuration for your specific application.

---


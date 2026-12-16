<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 3 Feature Guides · fetched 2026-11-19 -->

# Feature Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/nni_arch_overview.png](docs/img/nni_arch_overview.png)
- [setup.py](setup.py)

</details>



This page provides an introduction to the main features of Neural Network Intelligence (NNI), a toolkit designed to automate various aspects of machine learning experimentation. NNI offers three primary capabilities that cater to different stages of the machine learning workflow:

1. Hyperparameter Optimization (HPO)
2. Neural Architecture Search (NAS)
3. Model Compression

For detailed implementation examples and advanced usage, see the specific guides for each capability: [Hyperparameter Optimization](#3.1), [Neural Architecture Search](#3.2), and [Model Compression](#3.3).

## Overview of NNI Features

The following diagram illustrates the main features of NNI and their related components:

```mermaid
graph TD
    subgraph "NNI Feature Ecosystem"
        NNI["NNI Toolkit"] --> HPO["Hyperparameter Optimization"]
        NNI --> NAS["Neural Architecture Search"]
        NNI --> MC["Model Compression"]
        
        HPO --> HPO_Algos["Tuning Algorithms"]
        HPO_Algos --> GridSearch["GridSearchTuner"]
        HPO_Algos --> Random["RandomTuner"]
        HPO_Algos --> TPE["TPETuner"]
        HPO_Algos --> Evolution["EvolutionTuner"]
        HPO_Algos --> MoreTuners["...more tuners"]
        
        NAS --> NAS_Approaches["Search Approaches"]
        NAS_Approaches --> MultiTrial["Multi-trial"]
        NAS_Approaches --> OneShot["One-shot"]
        
        MC --> MC_Techniques["Compression Techniques"]
        MC_Techniques --> Pruning["Pruning"]
        MC_Techniques --> Quantization["Quantization"]
    end
```

Sources: [README.md:42-204]()

## Hyperparameter Optimization

Hyperparameter optimization is the process of finding the optimal hyperparameters for a machine learning model. NNI provides various tuning algorithms to search through hyperparameter spaces efficiently.

### HPO Architecture

The following diagram shows the workflow and key components of the hyperparameter optimization process in NNI:

```mermaid
sequenceDiagram
    participant User
    participant NNIManager as "NNI Manager"
    participant Tuner
    participant TrialDispatcher as "Trial Dispatcher"
    participant Trial

    User->>NNIManager: Define search space
    User->>NNIManager: Configure tuner
    User->>NNIManager: Start experiment
    
    loop Tuning Process
        NNIManager->>Tuner: Request hyperparameters
        Tuner->>NNIManager: Suggest hyperparameters
        NNIManager->>TrialDispatcher: Create trial with parameters
        TrialDispatcher->>Trial: Run trial with parameters
        Trial->>NNIManager: Report metrics
        NNIManager->>Tuner: Update with metrics
    end
    
    NNIManager->>User: Return best hyperparameters
```

Sources: [README.md:42-90]()

### Supported Tuning Algorithms

NNI includes a rich collection of tuning algorithms categorized into the following groups:

| Category | Algorithms |
|----------|------------|
| **Exhaustive Search** | Grid Search, Random |
| **Heuristic Search** | Anneal, Evolution, Hyperband, PBT |
| **Bayesian Optimization** | BOHB, DNGO, GP, Metis, SMAC, TPE |

Sources: [README.md:67-90]()

## Neural Architecture Search

Neural Architecture Search (NAS) automates the design of neural network architectures. NNI supports both multi-trial methods (training each architecture separately) and one-shot methods (sharing parameters across architectures).

### NAS Architecture

```mermaid
graph TD
    subgraph "NAS Implementation Flow"
        User["User"] --> |"1. Define"| SearchSpace["Search Space (ModelSpace)"]
        User --> |"2. Select"| Strategy["Search Strategy"]
        
        SearchSpace --> NASFramework["NAS Framework"]
        Strategy --> NASFramework
        
        NASFramework --> |"For Multi-trial"| MultiTrial["Multi-trial Strategy"]
        NASFramework --> |"For One-shot"| OneShot["One-shot Strategy"]
        
        MultiTrial --> |"Generates & Evaluates"| CandidateArch["Candidate Architectures"]
        CandidateArch --> |"Metrics"| NASFramework
        
        OneShot --> |"Optimizes"| SuperNet["Supernet/Weight-sharing Network"]
        SuperNet --> |"Metrics"| NASFramework
        
        NASFramework --> |"Returns"| BestArch["Best Architecture"]
    end
```

Sources: [README.md:91-110]()

### NAS Strategies

NNI implements various NAS strategies:

| Approach | Strategies |
|----------|------------|
| **Multi-trial** | Grid Search, Random, Policy Based RL, Regularized Evolution, TPE |
| **One-shot** | DARTS, ENAS, FBNet, ProxylessNAS, SPOS |

Sources: [README.md:91-110]()

## Model Compression

Model compression techniques reduce model size and computational requirements, making deep neural networks more efficient for deployment on resource-constrained devices.

### Compression Architecture

```mermaid
graph TD
    subgraph "Model Compression Flow"
        User["User"] --> |"Provides"| Model["Original Model"]
        User --> |"Configures"| CompressionConfig["Compression Configuration"]
        
        Model --> Compressor["Model Compressor"]
        CompressionConfig --> Compressor
        
        Compressor --> |"Pruning"| Pruner["Pruner"]
        Compressor --> |"Quantization"| Quantizer["Quantizer"]
        
        Pruner --> SparseModel["Sparse Model"]
        Quantizer --> QuantModel["Quantized Model"]
        
        SparseModel --> |"Optional"| Speedup["Model Speedup"]
        QuantModel --> |"Optional"| Speedup
        
        SparseModel --> Evaluation["Performance Evaluation"]
        QuantModel --> Evaluation
        Speedup --> Evaluation
        
        Evaluation --> Results["Size/Speed/Accuracy Metrics"]
    end
```

Sources: [README.md:111-134]()

### Compression Techniques

NNI implements various model compression techniques:

#### Pruning Methods
- **Level Pruner**: Prunes weights at each layer based on absolute values
- **L1 Norm Pruner**: Prunes weights based on L1 norm
- **Taylor FO Weight Pruner**: Uses Taylor expansion to approximate weight importance
- **Movement Pruner**: Prunes weights based on their movement during training
- **AGP (Automated Gradual Pruner)**: Gradually increases sparsity during training
- **Auto Compress Pruner**: Automatically determines pruning ratios for different layers

#### Quantization Methods
- **Naive Quantizer**: Simple linear quantization
- **QAT (Quantization-Aware Training)**: Performs quantization during training
- **LSQ (Learned Step Size Quantization)**: Learns quantization step size during training
- **Observer Quantizer**: Determines parameters by observing tensor distributions
- **DoReFa Quantizer**: Applies different bit-widths to weights, activations, and gradients
- **BNN (Binary Neural Networks)**: Quantizes to binary values

Sources: [README.md:113-134]()

## Framework Integration and Supported Platforms

NNI works with many popular machine learning frameworks and can run on various platforms:

| Supported Frameworks | Training Platforms |
|---------------------|-------------------|
| PyTorch | Local machine |
| TensorFlow | Remote SSH servers |
| Scikit-learn | Azure Machine Learning |
| XGBoost | OpenPAI |
| LightGBM | Kubeflow |
| MXNet | FrameworkController |
| Caffe2 | AdaptDL |
| | PAI DLC |

Sources: [README.md:154-180]()

## Using NNI Features

To use any of the above features, follow these general steps:

1. **Install NNI**:
   ```
   pip install nni
   ```

2. **Define your experiment**: Configure a YAML file with your experiment settings, including:
   - The feature you want to use (HPO, NAS, or compression)
   - Algorithm-specific configurations
   - Trial code path
   - Resource requirements

3. **Prepare your model code**: Modify your model code to integrate with NNI's APIs.

4. **Start your experiment**:
   ```
   nnictl create --config your_config.yml
   ```

5. **Monitor and analyze results**: Use the NNI Web UI to track experiment progress and analyze results.

Detailed feature-specific examples and tutorials can be found in:
- [Hyperparameter Optimization Guide](#3.1)
- [Neural Architecture Search Guide](#3.2)
- [Model Compression Guide](#3.3)

Sources: [README.md:30-41](), [README.md:183-202]()

## Feature Comparison and Selection

The following table provides guidance on when to use each of NNI's main features:

| Feature | Use When You Need To |
|---------|----------------------|
| **Hyperparameter Optimization** | Find optimal hyperparameters for an existing model architecture |
| **Neural Architecture Search** | Discover novel neural network architectures or optimize existing ones |
| **Model Compression** | Reduce model size and inference time while maintaining acceptable accuracy |

For most machine learning workflows, you might start with HPO to optimize an existing model, then use NAS if you need better architectures, and finally apply model compression techniques to prepare for deployment.

Sources: [README.md:42-204]()

---


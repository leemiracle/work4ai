# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the AASIST repository, a comprehensive framework for audio anti-spoofing that implements the models and techniques described in the paper "AASIST: Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks." The framework is designed to detect synthetic or manipulated speech (spoofed audio) through advanced deep learning techniques. 

This overview covers the high-level architecture, key components, and fundamental concepts of the AASIST system. For detailed information about specific components, please refer to the corresponding pages in this wiki:
- For system architecture details, see [System Architecture](#2)
- For model architecture specifics, see [Model Architectures](#3)
- For getting started instructions, see [Getting Started](#4)

Sources: [README.md:1-4]()

## What is Audio Anti-Spoofing?

Audio anti-spoofing refers to the task of detecting and preventing attacks on automatic speaker verification (ASV) systems. These attacks typically involve synthetic, converted, or replayed speech that attempts to impersonate legitimate users. The AASIST framework specifically targets the detection of logical access (LA) spoofing attacks in the ASVspoof 2019 dataset, which includes various speech synthesis and voice conversion techniques.

The system works by analyzing raw audio input and classifying it as either bonafide (genuine human speech) or spoofed (artificially generated or manipulated speech).

Sources: [README.md:17-21]()

## System Overview

AASIST introduces several novel model architectures that leverage graph attention networks to capture both spectral and temporal characteristics of audio signals for improved spoofing detection.

```mermaid
graph TD
    subgraph "AASIST Framework"
        Input["Raw Audio Input"] --> Processing["Data Processing"]
        Processing --> ModelSelection["Model Selection"]
        
        subgraph "Model Architectures"
            AASIST["AASIST Model"]
            AASISTL["AASIST-L Model"]
            RawNet2["RawNet2 Model"]
            RawGAT["RawGAT-ST Model"]
        end
        
        ModelSelection --> AASIST
        ModelSelection --> AASISTL
        ModelSelection --> RawNet2
        ModelSelection --> RawGAT
        
        AASIST --> Evaluation["Evaluation Module"]
        AASISTL --> Evaluation
        RawNet2 --> Evaluation
        RawGAT --> Evaluation
        
        Evaluation --> Metrics["Performance Metrics<br>(EER, t-DCF)"]
    end
```

The framework provides a complete pipeline from data preparation to evaluation, with the following key components:

1. **Data Processing**: Utilities for downloading, loading, and preprocessing the ASVspoof 2019 dataset
2. **Model Architectures**: Multiple model implementations including AASIST, AASIST-L, RawNet2, and RawGAT-ST
3. **Training Pipeline**: End-to-end training procedure with validation
4. **Evaluation Framework**: Tools to assess model performance using industry-standard metrics

Sources: [README.md:30-51](), [README.md:56-66]()

## Core Components and Their Relationships

The system consists of several interconnected components that form a complete pipeline for audio anti-spoofing:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        download["download_dataset.py"] --> data_utils["data_utils.py"]
    end
    
    subgraph "Configuration"
        conf_files["Configuration Files<br>(.conf)"]
    end
    
    subgraph "Models"
        aasist["AASIST.py"]
        rawnet2["RawNet2Spoof.py"]
        rawgat["RawNetGatSpoofST.py"]
    end
    
    subgraph "Training & Evaluation"
        main["main.py"]
        eval["evaluation.py"]
    end
    
    data_utils --> main
    conf_files --> main
    main --> Models
    Models --> eval
    main --> eval
```

The workflow begins with data preparation, followed by model configuration, training, and evaluation:

1. **Data Preparation**:
   - `download_dataset.py`: Downloads the ASVspoof 2019 dataset
   - `data_utils.py`: Processes and prepares the data for training/evaluation

2. **Configuration**:
   - Configuration files (`.conf`) specify model architecture, hyperparameters, and other settings

3. **Models**:
   - `AASIST.py`: The primary model implementing the integrated spectro-temporal graph attention network
   - `RawNet2Spoof.py`: Baseline model based on RawNet2
   - `RawNetGatSpoofST.py`: Alternative model implementing graph attention networks

4. **Training & Evaluation**:
   - `main.py`: Orchestrates the training, validation, and evaluation processes
   - `evaluation.py`: Implements the evaluation metrics (EER and t-DCF)

Sources: [README.md:27-29](), [README.md:69-80]()

## Key Technologies

AASIST leverages several advanced technologies to achieve state-of-the-art performance in audio anti-spoofing:

1. **Graph Attention Networks (GAT)**: Used to model complex relationships between spectral and temporal features in audio signals

2. **Integrated Spectro-Temporal Processing**: Simultaneously analyzes both spectral and temporal characteristics of audio signals

3. **Raw Audio Processing**: Directly processes raw waveforms without extracting hand-crafted features

4. **Sinc Convolution**: Specialized convolutional layers designed for efficient processing of raw audio

These technologies are combined in novel ways across the different model architectures, with AASIST being the primary contribution that integrates spectral and temporal graph attention networks.

Sources: [README.md:3]()

## Performance and Benchmarks

The framework includes pre-trained models with the following performance metrics on the ASVspoof 2019 LA evaluation set:

| Model     | EER (%)  | min t-DCF | Parameters |
|-----------|----------|-----------|------------|
| AASIST    | 0.83     | 0.0275    | -          |
| AASIST-L  | 0.99     | 0.0309    | 85,306     |

These metrics demonstrate the effectiveness of the AASIST approach for audio anti-spoofing.

Sources: [README.md:56-66]()

## Usage Overview

The AASIST framework is designed to be user-friendly, with simple commands for training and evaluation:

1. **Data Preparation**:
   ```
   python ./download_dataset.py
   ```

2. **Training**:
   ```
   python main.py --config ./config/AASIST.conf
   ```

3. **Evaluation**:
   ```
   python main.py --eval --config ./config/AASIST.conf
   ```

The system also supports custom model development by simply defining a new model architecture and corresponding configuration file.

Sources: [README.md:17-21](), [README.md:27-51](), [README.md:69-80]()

## License and Acknowledgements

AASIST is released under the MIT License and builds upon several open-source projects:

1. ASVspoof 2021 baseline repository
2. min t-DCF implementation
3. The ASVspoof 2019 dataset

For detailed information on licensing and acknowledgements, please refer to the LICENSE and NOTICE files in the repository.

Sources: [LICENSE:1-19](), [NOTICE:1-101](), [README.md:82-158]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides a comprehensive overview of the AASIST system architecture, focusing on the core components, their interactions, and the overall design. AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) is a framework for training and evaluating audio anti-spoofing systems designed to detect synthetic or manipulated speech.

For detailed information about specific model architectures, see [Model Architectures](#3). For information about data processing pipelines, see [Data Processing Pipeline](#2.1).

## High-Level Architecture

The AASIST system consists of several interconnected components that work together to provide a complete framework for training, validating, and evaluating audio anti-spoofing models.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["Configuration Files (.conf)"]
        ModelConfig["Model Configuration"]
        OptimConfig["Optimization Configuration"]
        Config --> ModelConfig
        Config --> OptimConfig
    end
    
    subgraph "Data Pipeline"
        DataDownload["download_dataset.py"]
        Dataset["ASVspoof 2019 Dataset"]
        DataUtils["data_utils.py"]
        DataLoaders["DataLoaders"]
        
        Dataset --> DataDownload
        DataDownload --> DataUtils
        DataUtils --> DataLoaders
    end
    
    subgraph "Model System"
        ModelArchitecture["models/*.py"]
        ModelInstance["Model Instance"]
        
        ModelArchitecture --> ModelInstance
        ModelConfig --> ModelInstance
    end
    
    subgraph "Training System"
        Optimizer["Optimizer"]
        Scheduler["Scheduler"]
        TrainingLoop["Training Loop"]
        
        OptimConfig --> Optimizer
        OptimConfig --> Scheduler
        ModelInstance --> TrainingLoop
        DataLoaders --> TrainingLoop
        Optimizer --> TrainingLoop
        Scheduler --> TrainingLoop
    end
    
    subgraph "Evaluation System"
        EvalUtil["evaluation.py"]
        Metrics["Performance Metrics"]
        
        ModelInstance --> EvalUtil
        DataLoaders --> EvalUtil
        EvalUtil --> Metrics
    end
    
    Main["main.py"] --> ModelConfig
    Main --> OptimConfig
    Main --> DataLoaders
    Main --> ModelInstance
    Main --> TrainingLoop
    Main --> EvalUtil
```

Title: High-Level Architecture of AASIST System

Sources: [main.py:33-208](), [README.md:1-66]()

## Core Components

### Configuration System

The AASIST framework is heavily configuration-driven, allowing for flexibility in model architecture, training parameters, and evaluation protocols without modifying the code.

```mermaid
graph TD
    subgraph "Configuration Files"
        AASIST_conf["AASIST.conf"]
        AASISTL_conf["AASIST-L.conf"]
        RawNet2_conf["RawNet2_baseline.conf"]
        RawGAT_conf["RawGATST_baseline.conf"]
        CustomConfig["Custom Configs"]
    end
    
    ConfigParser["Configuration Parser\n(main.py:load_config)"] --> ModelConfig["Model Configuration"]
    ConfigParser --> OptimConfig["Optimization Config"]
    ConfigParser --> TrackConfig["Track Config (LA/PA/DF)"]
    
    AASIST_conf --> ConfigParser
    AASISTL_conf --> ConfigParser
    RawNet2_conf --> ConfigParser
    RawGAT_conf --> ConfigParser
    CustomConfig --> ConfigParser
    
    ModelConfig --> Architecture["Model Architecture Path"]
    ModelConfig --> ModelParams["Model Parameters"]
    
    OptimConfig --> OptimizerType["Optimizer Type"]
    OptimConfig --> LearningRate["Learning Rate"]
    OptimConfig --> SchedulerType["Scheduler Type"]
    OptimConfig --> Epochs["Number of Epochs"]
    
    TrackConfig --> DatabasePaths["Database Paths"]
    TrackConfig --> ProtocolPaths["Protocol Paths"]
```

Title: Configuration System Structure

Sources: [main.py:38-49]()

The configuration system loads parameters from JSON-based configuration files. Key configuration aspects include:

1. **Model Configuration**: Defines the model architecture and its parameters
2. **Optimization Configuration**: Defines training parameters like optimizer type, learning rate, and scheduler
3. **Track Configuration**: Specifies which ASVspoof track to use (LA, PA, or DF)
4. **Database Paths**: Locations for the dataset and protocol files

Model configurations are loaded in `main.py` and passed to the appropriate model initialization function:

```python
# Configuration loading
with open(args.config, "r") as f_json:
    config = json.loads(f_json.read())
model_config = config["model_config"]
optim_config = config["optim_config"]
```

Sources: [main.py:38-43]()

### Model Loading and Initialization

AASIST uses dynamic model loading based on the architecture specified in the configuration file. This allows for easy extension with custom models.

```mermaid
graph LR
    modelConfig["model_config"] --> getModel["get_model()"]
    
    subgraph "Dynamic Model Loading"
        importModule["import_module(architecture)"]
        getattr["getattr(module, 'Model')"]
        modelClass["Model Class"]
        modelInstance["Model Instance"]
        
        importModule --> getattr
        getattr --> modelClass
        modelClass --> modelInstance
    end
    
    getModel --> importModule
    modelInstance --> Device["Device (CPU/GPU)"]
    
    subgraph "Available Models"
        AASIST["AASIST.py"]
        AASISTL["AASIST-L"]
        RawNet2["RawNet2Spoof.py"]
        RawGAT["RawNetGatSpoofST.py"]
    end
    
    importModule -.-> AASIST
    importModule -.-> AASISTL
    importModule -.-> RawNet2
    importModule -.-> RawGAT
```

Title: Model Loading and Initialization Process

Sources: [main.py:212-220]()

The model loading system dynamically imports the specified model architecture from the `models` directory. The key steps are:

1. Import the module based on the architecture name specified in the configuration
2. Get the `Model` class from the imported module
3. Instantiate the model with the provided configuration
4. Move the model to the appropriate device (CPU/GPU)

```python
def get_model(model_config: Dict, device: torch.device):
    """Define DNN model architecture"""
    module = import_module("models.{}".format(model_config["architecture"]))
    _model = getattr(module, "Model")
    model = _model(model_config).to(device)
    nb_params = sum([param.view(-1).size()[0] for param in model.parameters()])
    print("no. model params:{}".format(nb_params))
    return model
```

Sources: [main.py:212-220]()

### Data Pipeline

The data pipeline handles dataset loading, preprocessing, and batching for model training and evaluation.

```mermaid
graph TD
    subgraph "Dataset Files"
        TrainMeta["ASVspoof2019.cm.train.trn.txt"]
        DevMeta["ASVspoof2019.cm.dev.trl.txt"]
        EvalMeta["ASVspoof2019.cm.eval.trl.txt"]
        
        TrainData["ASVspoof2019_LA_train/*.flac"]
        DevData["ASVspoof2019_LA_dev/*.flac"]
        EvalData["ASVspoof2019_LA_eval/*.flac"]
    end
    
    genSpoofList["genSpoof_list()"] --> TrainIDsLabels["Training IDs & Labels"]
    genSpoofList --> DevIDs["Development IDs"]
    genSpoofList --> EvalIDs["Evaluation IDs"]
    
    TrainMeta --> genSpoofList
    DevMeta --> genSpoofList
    EvalMeta --> genSpoofList
    
    TrainIDsLabels --> TrainDataset["Dataset_ASVspoof2019_train"]
    DevIDs --> DevDataset["Dataset_ASVspoof2019_devNeval"]
    EvalIDs --> EvalDataset["Dataset_ASVspoof2019_devNeval"]
    
    TrainData --> TrainDataset
    DevData --> DevDataset
    EvalData --> EvalDataset
    
    TrainDataset --> TrainLoader["Training DataLoader"]
    DevDataset --> DevLoader["Development DataLoader"]
    EvalDataset --> EvalLoader["Evaluation DataLoader"]
    
    subgraph "Data Loader Configuration"
        BatchSize["Batch Size"]
        Shuffling["Shuffling"]
        Seed["Random Seed"]
        
        BatchSize --> TrainLoader
        BatchSize --> DevLoader
        BatchSize --> EvalLoader
        
        Shuffling --> TrainLoader
        Seed --> TrainLoader
    end
```

Title: Data Pipeline Structure

Sources: [main.py:223-288]()

The data pipeline involves:

1. **Protocol Parsing**: Reading protocol files to determine which audio files to use
2. **Dataset Creation**: Creating PyTorch dataset classes for training, development, and evaluation
3. **DataLoader Creation**: Setting up DataLoaders with appropriate batch sizes and shuffling

The `get_loader` function handles the creation of all DataLoaders:

```python
def get_loader(database_path: str, seed: int, config: dict):
    """Make PyTorch DataLoaders for train / developement / evaluation"""
    # Set up file paths
    # Generate file lists using genSpoof_list
    # Create dataset instances
    # Set up DataLoaders with appropriate configurations
    return trn_loader, dev_loader, eval_loader
```

Sources: [main.py:223-288]()

### Training Pipeline

The training pipeline manages the model training process, including optimization, validation, and checkpointing.

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Loader as DataLoader
    participant Model as Model
    participant Optimizer as Optimizer
    participant Evaluator as Evaluation
    
    Main->>Main: Initialize training environment
    Main->>Optimizer: Create optimizer & scheduler
    
    loop For each epoch
        Main->>Main: Start epoch
        
        loop For each batch
            Main->>Loader: Get batch
            Loader->>Main: Return audio & labels
            Main->>Model: Forward pass
            Model->>Main: Return predictions
            Main->>Main: Calculate loss
            Main->>Model: Backward pass
            Main->>Optimizer: Update parameters
            Main->>Optimizer: Step scheduler (if needed)
        end
        
        Main->>Evaluator: Validate on dev set
        Evaluator->>Main: Return dev EER & t-DCF
        
        alt If best model
            Main->>Main: Save model checkpoint
            Main->>Optimizer: Update SWA
            
            alt If eval_all_best is True
                Main->>Evaluator: Evaluate on eval set
                Evaluator->>Main: Return eval EER & t-DCF
            end
        end
    end
    
    Main->>Optimizer: Swap SWA weights
    Main->>Evaluator: Final evaluation
    Main->>Main: Save final model
```

Title: Training Pipeline Flow

Sources: [main.py:130-209](), [main.py:321-358]()

The training pipeline consists of:

1. **Epoch Loop**: Iterates through training epochs
2. **Batch Processing**: Forward and backward passes through the model
3. **Validation**: Regular validation on the development set
4. **Model Saving**: Saving the best models based on validation performance
5. **Stochastic Weight Averaging (SWA)**: Implementing SWA for better generalization

The `train_epoch` function handles the training process for a single epoch:

```python
def train_epoch(trn_loader, model, optim, device, scheduler, config):
    """Train the model for one epoch"""
    # Initialize metrics
    # Set model to training mode
    # Set up loss function
    # Process each batch
    # Return average loss
```

Sources: [main.py:321-358]()

### Evaluation Pipeline

The evaluation pipeline handles model assessment on validation and test datasets, producing performance metrics.

```mermaid
graph TD
    subgraph "Evaluation Process"
        Model["Trained Model"] --> Eval["produce_evaluation_file()"]
        DataLoader["Evaluation DataLoader"] --> Eval
        TrialFile["Trial Protocol File"] --> Eval
        
        Eval --> ScoreFile["Score File"]
        
        ScoreFile --> TDCF_EER["calculate_tDCF_EER()"]
        ASVScores["ASV Score File"] --> TDCF_EER
        
        TDCF_EER --> EER["Equal Error Rate (EER)"]
        TDCF_EER --> tDCF["min t-DCF"]
        
        EER --> Results["Performance Results"]
        tDCF --> Results
    end
```

Title: Evaluation Pipeline Structure

Sources: [main.py:291-318]()

The evaluation process involves:

1. **Score Generation**: Running audio through the model to generate scores
2. **Score File Creation**: Creating a file with utterance IDs and corresponding scores
3. **Metric Calculation**: Computing EER and t-DCF metrics from the scores

The `produce_evaluation_file` function generates scores for evaluation:

```python
def produce_evaluation_file(data_loader, model, device, save_path, trial_path):
    """Perform evaluation and save the score to a file"""
    # Set model to evaluation mode
    # Process each batch
    # Save scores to file
```

Sources: [main.py:291-318]()

## System Workflow

The following diagram illustrates the end-to-end workflow of the AASIST system, from data preparation to evaluation.

```mermaid
flowchart TD
    Start["Start"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> LoadConfig["Load Configuration"]
    
    LoadConfig --> SetupPaths["Setup Paths"]
    SetupPaths --> InitModel["Initialize Model"]
    InitModel --> CreateDataLoaders["Create DataLoaders"]
    
    CreateDataLoaders --> IsEval{"Eval Mode?"}
    
    IsEval -->|Yes| LoadModel["Load Pretrained Model"]
    LoadModel --> EvaluateModel["Evaluate Model"]
    EvaluateModel --> End["End"]
    
    IsEval -->|No| InitOptimizer["Initialize Optimizer"]
    InitOptimizer --> TrainingLoop["Training Loop"]
    
    subgraph "Training Loop"
        direction TB
        ForEpoch["For Each Epoch"] --> TrainEpoch["Train One Epoch"]
        TrainEpoch --> ValidateModel["Validate Model"]
        ValidateModel --> IsBest{"Best Model?"}
        IsBest -->|Yes| SaveModel["Save Model"]
        SaveModel --> UpdateSWA["Update SWA"]
        IsBest -->|No| NextEpoch["Next Epoch"]
        UpdateSWA --> EvalBest{"Eval Best?"}
        EvalBest -->|Yes| EvalNow["Evaluate on Eval Set"]
        EvalBest -->|No| NextEpoch
        EvalNow --> NextEpoch
        NextEpoch --> ForEpoch
    end
    
    TrainingLoop --> SwapSWA["Swap SWA Weights"]
    SwapSWA --> FinalEval["Final Evaluation"]
    FinalEval --> SaveFinal["Save Final Model"]
    SaveFinal --> End
```

Title: End-to-End System Workflow

Sources: [main.py:33-209]()

## System Integration

The AASIST system integrates all components through the main execution flow in `main.py`. The integration follows these key steps:

1. **Command-line Argument Parsing**: Process user inputs to determine execution mode and configuration file
2. **Configuration Loading**: Load and parse the configuration file
3. **Environment Setup**: Set up paths, random seeds, and TensorBoard logging
4. **Model Instantiation**: Create the model based on the specified architecture
5. **Data Preparation**: Set up data loaders for training, development, and evaluation
6. **Execution Mode Selection**: Either train a new model or evaluate an existing one
7. **Training/Evaluation**: Execute the appropriate processes
8. **Result Reporting**: Save performance metrics and model weights

```mermaid
graph TD
    subgraph "Entry Point"
        ArgParser["ArgumentParser"]
        Args["Command-line Arguments"]
        ArgParser --> Args
    end
    
    subgraph "System Integration"
        Main["main()"]
        
        Args --> Main
        
        Main --> LoadConfig["Load Configuration"]
        LoadConfig --> SetupEnv["Setup Environment"]
        
        SetupEnv --> GetModel["Get Model Architecture"]
        GetModel --> GetLoaders["Get Data Loaders"]
        
        GetLoaders --> IsEval{"Evaluation Mode?"}
        
        IsEval -->|Yes| LoadWeights["Load Model Weights"]
        LoadWeights --> Evaluation["Run Evaluation"]
        
        IsEval -->|No| Training["Run Training Loop"]
        Training --> FinalEval["Final Evaluation"]
    end
    
    subgraph "Output"
        Evaluation --> Metrics["Performance Metrics"]
        FinalEval --> Metrics
        Training --> SavedModels["Saved Model Weights"]
        Training --> TensorBoard["TensorBoard Logs"]
    end
```

Title: AASIST System Integration Flow

Sources: [main.py:33-209](), [main.py:361-391]()

## Architectural Design Decisions

The AASIST system incorporates several key architectural design decisions:

1. **Modularity**: Clear separation between model architectures, data processing, and training/evaluation logic
2. **Configuration-Driven**: Extensive use of configuration files to control behavior without code changes
3. **Dynamic Model Loading**: Ability to specify and load different model architectures at runtime
4. **Reproducibility**: Mechanisms for ensuring reproducible results through seed control
5. **Progressive Evaluation**: Regular evaluation during training to track performance evolution
6. **Advanced Training Techniques**: Implementation of Stochastic Weight Averaging (SWA) for better generalization

```mermaid
graph TD
    subgraph "Design Principles"
        Modularity["Modularity"]
        ConfigDriven["Configuration-Driven"]
        DynamicLoading["Dynamic Model Loading"]
        Reproducibility["Reproducibility"]
        ProgressiveEval["Progressive Evaluation"]
        AdvancedTraining["Advanced Training Techniques"]
    end
    
    subgraph "Implementation"
        SeparateModels["Separate Model Files"]
        ConfigFiles["Configuration Files"]
        DynamicImport["Dynamic Module Import"]
        SeedControl["Seed Control"]
        RegularValidation["Regular Validation"]
        SWA["Stochastic Weight Averaging"]
        
        Modularity --> SeparateModels
        ConfigDriven --> ConfigFiles
        DynamicLoading --> DynamicImport
        Reproducibility --> SeedControl
        ProgressiveEval --> RegularValidation
        AdvancedTraining --> SWA
    end
    
    subgraph "Benefits"
        Extensibility["Easy Extensibility"]
        Flexibility["Experimental Flexibility"]
        Consistency["Result Consistency"]
        Visibility["Performance Visibility"]
        Robustness["Model Robustness"]
        
        SeparateModels --> Extensibility
        ConfigFiles --> Flexibility
        DynamicImport --> Extensibility
        SeedControl --> Consistency
        RegularValidation --> Visibility
        SWA --> Robustness
    end
```

Title: Architectural Design Decisions and Their Benefits

Sources: [main.py:38-49](), [main.py:212-220](), [main.py:52-53](), [main.py:185-187]()

## Summary

The AASIST system architecture provides a flexible, modular framework for training and evaluating audio anti-spoofing models. Key components include:

1. **Configuration System**: JSON-based configuration for controlling model architecture and training parameters
2. **Model Loading System**: Dynamic loading of model architectures from separate module files
3. **Data Pipeline**: Processing of ASVspoof dataset files through PyTorch DataLoaders
4. **Training Pipeline**: Epoch-based training with regular validation and model checkpointing
5. **Evaluation Pipeline**: Performance assessment using EER and t-DCF metrics
6. **System Integration**: Comprehensive workflow orchestrated through the main execution flow

The architecture is designed to be easily extensible, allowing researchers to implement and experiment with new model architectures while maintaining a consistent training and evaluation framework.

Sources: [main.py](), [README.md]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_utils.py](data_utils.py)
- [download_dataset.py](download_dataset.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline in the AASIST system, which handles downloading, loading, and preprocessing the ASVspoof 2019 dataset for training, development, and evaluation of audio anti-spoofing models. The pipeline transforms raw audio files into properly formatted tensors that can be fed into the neural network models. For information about the training process itself, see [Training and Evaluation Pipeline](#2.2).

## Dataset Overview

The AASIST framework primarily works with the ASVspoof 2019 dataset, which contains both bonafide (genuine) and spoofed speech recordings. The system supports different tracks of the dataset:

- **LA (Logical Access)**: Contains speech synthesized using text-to-speech and voice conversion systems
- **PA (Physical Access)**: Contains replayed speech recordings
- **DF (DeepFake)**: Contains deepfake audio

```mermaid
flowchart TD
    subgraph "ASVspoof 2019 Dataset"
        Raw["Raw Audio Files (.flac)"]
        Protocols["Protocol Files (.txt)"]
        
        subgraph "Dataset Splits"
            Train["Training Set"]
            Dev["Development Set"]
            Eval["Evaluation Set"]
        end
        
        Raw --> Train
        Raw --> Dev
        Raw --> Eval
        Protocols --> Train
        Protocols --> Dev
        Protocols --> Eval
    end
```

Sources: [download_dataset.py:1-13](), [main.py:224-246]()

## Downloading the Dataset

The repository provides a simple script to download the LA track of the ASVspoof 2019 dataset:

```mermaid
flowchart LR
    Start["Start download_dataset.py"] --> Download["Download LA.zip from datashare.ed.ac.uk"]
    Download --> Extract["Extract LA.zip"]
    Extract --> End["Dataset Ready"]
```

Sources: [download_dataset.py:9-13]()

To download the dataset, execute:

```
python download_dataset.py
```

This script downloads the LA track by default. For other tracks, you need to manually download them from the ASVspoof 2019 website.

Sources: [download_dataset.py:1-13]()

## Data Organization

The ASVspoof 2019 dataset is organized into separate directories for training, development, and evaluation sets. Each directory contains audio files in FLAC format and accompanying protocol files that specify metadata about each recording.

```mermaid
flowchart TD
    Dataset["ASVspoof2019 Dataset"] --> LA["LA Track"]
    Dataset --> PA["PA Track"]
    Dataset --> DF["DF Track"]
    
    LA --> LA_Train["ASVspoof2019_LA_train/
    flac/"]
    LA --> LA_Dev["ASVspoof2019_LA_dev/
    flac/"]
    LA --> LA_Eval["ASVspoof2019_LA_eval/
    flac/"]
    LA --> LA_Protocols["ASVspoof2019_LA_cm_protocols/"]
    
    LA_Protocols --> Train_Protocol["ASVspoof2019.LA.cm.train.trn.txt"]
    LA_Protocols --> Dev_Protocol["ASVspoof2019.LA.cm.dev.trl.txt"]
    LA_Protocols --> Eval_Protocol["ASVspoof2019.LA.cm.eval.trl.txt"]
```

Sources: [main.py:224-246]()

## Protocol Files Structure

Protocol files contain metadata about each audio file, including labels that identify whether a recording is bonafide or spoofed. These files are critical for organizing training and evaluation data.

Format of protocol files:
- **Train/Dev**: `SPEAKER_ID UTTERANCE_ID SYSTEM_ID DUMMY_ID LABEL`
- **Eval**: `SPEAKER_ID UTTERANCE_ID SYSTEM_ID DUMMY_ID LABEL`

Where:
- `LABEL` is either "bonafide" or "spoof"

Sources: [data_utils.py:11-36]()

## Data Loading Process

The data loading process in AASIST consists of several steps:

1. Parse protocol files to generate lists of file IDs and their corresponding labels
2. Create dataset objects for training, development, and evaluation sets
3. Initialize dataloaders with appropriate configurations
4. Load and preprocess audio files during training/evaluation

```mermaid
flowchart TD
    Config["Configuration File"] --> Main["main.py"]
    Main --> GetLoader["get_loader()"]
    
    GetLoader --> Parse["Parse Protocol Files
    genSpoof_list()"]
    
    Parse --> TrainSet["Create Training Dataset
    Dataset_ASVspoof2019_train()"]
    Parse --> DevSet["Create Development Dataset
    Dataset_ASVspoof2019_devNeval()"]
    Parse --> EvalSet["Create Evaluation Dataset
    Dataset_ASVspoof2019_devNeval()"]
    
    TrainSet --> TrainLoader["Initialize Training DataLoader"]
    DevSet --> DevLoader["Initialize Development DataLoader"]
    EvalSet --> EvalLoader["Initialize Evaluation DataLoader"]
    
    TrainLoader --> Training["Training Loop"]
    DevLoader --> Validation["Validation"]
    EvalLoader --> Evaluation["Evaluation"]
```

Sources: [main.py:223-288](), [data_utils.py:11-36]()

## Dataset Classes

The AASIST system defines two dataset classes for handling different data splits:

### 1. Dataset_ASVspoof2019_train

This class is used for the training set:
- Takes file IDs, labels, and base directory as input
- Implements random padding for data augmentation
- Returns audio tensor and label for each item

### 2. Dataset_ASVspoof2019_devNeval

This class is used for development and evaluation sets:
- Takes file IDs and base directory as input
- Implements regular padding (non-random)
- Returns audio tensor and file ID for each item

Both classes read audio files using the SoundFile library and pad them to a fixed length of 64,600 samples (approximately 4 seconds at 16kHz).

```mermaid
classDiagram
    class Dataset_ASVspoof2019_train {
        +list_IDs: List
        +labels: Dict
        +base_dir: Path
        +cut: int
        +__len__()
        +__getitem__(index)
    }
    
    class Dataset_ASVspoof2019_devNeval {
        +list_IDs: List
        +base_dir: Path
        +cut: int
        +__len__()
        +__getitem__(index)
    }
    
    Dataset_ASVspoof2019_train --> pad_random: uses
    Dataset_ASVspoof2019_devNeval --> pad: uses
```

Sources: [data_utils.py:62-99]()

## Audio Processing

Audio files are processed in several steps:

1. **Reading**: Files are read using the SoundFile library (`sf.read()`)
2. **Padding**: Audio is padded to a fixed length of 64,600 samples
3. **Conversion**: Audio is converted to PyTorch tensors

Two padding methods are implemented:

### Regular Padding (for dev/eval)

- If audio is longer than the target length, it is truncated
- If audio is shorter, it is repeated (tiled) to reach the target length

### Random Padding (for training)

- If audio is longer, a random segment of the target length is selected
- If audio is shorter, it is repeated to reach the target length

This random padding serves as a form of data augmentation during training.

```mermaid
flowchart TD
    Audio["Raw Audio File"] --> Read["Read Audio
    sf.read()"]
    
    Read --> CheckLength{"Is length >= 
    target length?"}
    
    CheckLength -->|Yes, Training| RandomCut["Select Random Segment
    pad_random()"]
    CheckLength -->|No, Training| RandomTile["Tile Audio Randomly
    pad_random()"]
    
    CheckLength -->|Yes, Dev/Eval| Cut["Truncate Audio
    pad()"]
    CheckLength -->|No, Dev/Eval| Tile["Tile Audio
    pad()"]
    
    RandomCut --> Tensor["Convert to Tensor"]
    RandomTile --> Tensor
    Cut --> Tensor
    Tile --> Tensor
    
    Tensor --> Model["To Model"]
```

Sources: [data_utils.py:39-59]()

## DataLoader Configuration

The dataloaders are configured differently for training, development, and evaluation:

| Parameter | Training | Development | Evaluation |
|-----------|----------|-------------|------------|
| Batch Size | From config | From config | From config |
| Shuffle | True | False | False |
| Drop Last | True | False | False |
| Pin Memory | True | True | True |
| Worker Init Fn | seed_worker | None | None |
| Generator | Random seed | None | None |

These configurations ensure reproducibility during training and consistent evaluation results.

Sources: [main.py:246-286]()

## Complete Data Pipeline Flow

The following diagram illustrates the entire data processing pipeline from downloading the dataset to feeding data into the model:

```mermaid
flowchart TD
    subgraph "1. Data Acquisition"
        Download["download_dataset.py"] --> Dataset[(ASVspoof 2019 Dataset)]
    end
    
    subgraph "2. Data Preparation"
        Dataset --> Protocol["Protocol Files"]
        Dataset --> AudioFiles["Audio Files (.flac)"]
        
        Protocol --> GenList["genSpoof_list()"]
        GenList --> FileIDs["File IDs"]
        GenList --> Labels["Labels"]
    end
    
    subgraph "3. Dataset Creation"
        FileIDs --> TrainDS["Dataset_ASVspoof2019_train"]
        Labels --> TrainDS
        AudioFiles --> TrainDS
        
        FileIDs --> DevEvalDS["Dataset_ASVspoof2019_devNeval"]
        AudioFiles --> DevEvalDS
    end
    
    subgraph "4. DataLoader Configuration"
        TrainDS --> TrainLoader["Training DataLoader
        shuffle=True, drop_last=True"]
        
        DevEvalDS --> DevLoader["Development DataLoader
        shuffle=False, drop_last=False"]
        
        DevEvalDS --> EvalLoader["Evaluation DataLoader
        shuffle=False, drop_last=False"]
    end
    
    subgraph "5. Audio Processing (During Iteration)"
        TrainLoader --> ReadAudio["Read Audio
        sf.read()"]
        DevLoader --> ReadAudio
        EvalLoader --> ReadAudio
        
        ReadAudio --> Padding["Padding
        pad() or pad_random()"]
        
        Padding --> ToTensor["Convert to Tensor"]
    end
    
    ToTensor --> Model["Neural Network Model"]
```

Sources: [main.py:33-129](), [main.py:223-288](), [data_utils.py:11-99](), [download_dataset.py:1-13]()

The data processing pipeline is designed to efficiently handle the ASVspoof 2019 dataset and prepare it for model training and evaluation. It ensures consistent processing across different dataset splits while applying appropriate transformations for each use case.

---

# Page: Training and Evaluation Pipeline

# Training and Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation.py](evaluation.py)
- [main.py](main.py)

</details>



This document provides a detailed explanation of how models in the AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) system are trained and evaluated. It covers the entire process from loading configurations to producing final performance metrics. For information about data preprocessing before training, see [Data Processing Pipeline](#2.1).

## Overview

The AASIST training and evaluation pipeline is implemented primarily in `main.py`, with evaluation metrics calculated in `evaluation.py`. The pipeline enables training various anti-spoofing models, validating their performance on a development set, and evaluating them on a test set using industry-standard metrics.

```mermaid
flowchart TD
    config["Configuration Loading"] --> model["Model Initialization"]
    model --> data["Data Preparation"]
    data --> training["Training Loop"]
    training --> validation["Validation"]
    validation --> bestModel["Model Selection"]
    bestModel --> evaluation["Final Evaluation"]
    evaluation --> metrics["Performance Metrics"]
    
    subgraph keyComponents["Key Components"]
        direction LR
        mpy["main.py"]
        evpy["evaluation.py"]
        swa["SWA Optimization"]
        tdcf["t-DCF & EER Metrics"]
    end
```

Sources: [main.py:33-208]()

## Configuration and Initialization

The pipeline begins by loading a configuration file that specifies all training parameters, model architecture, and evaluation settings.

### Key Configuration Parameters

| Parameter Type | Description | Examples |
|----------------|-------------|----------|
| Model Config | Defines model architecture and parameters | Architecture type, layers, dimensions |
| Optimization Config | Training hyperparameters | Learning rate, scheduler, epochs |
| Database Config | Data paths and protocols | ASVspoof 2019 paths, trial lists |
| Evaluation Config | Evaluation settings | Output paths, ASV score path |

The configuration is loaded from a JSON file specified via command-line arguments:

```mermaid
flowchart TD
    cmdArgs["Command Arguments\n--config, --output_dir, etc."] --> loadConfig["Load JSON Config\nmain.py:39-44"]
    loadConfig --> splitConfig["Split into Model/Optim Config"]
    splitConfig --> setupPaths["Setup File Paths\nmain.py:54-76"]
    setupPaths --> deviceSetup["Set Device (CUDA/CPU)\nmain.py:81-84"]
    deviceSetup --> modelInit["Initialize Model\nget_model() in main.py:212-220"]
    modelInit --> loadData["Load Dataloaders\nget_loader() in main.py:223-288"]
    loadData --> optimSetup["Setup Optimizer & Scheduler\nmain.py:114"]
```

Sources: [main.py:33-114]()

## Training Process

The training process iterates through epochs, with each epoch consisting of:

1. Training on the training set
2. Validation on the development set
3. Model selection and saving
4. Optional evaluation on the evaluation set

### Training Loop

```mermaid
sequenceDiagram
    participant Main as Main Loop
    participant Train as train_epoch
    participant Model as Model
    participant Eval as produce_evaluation_file
    participant Metrics as calculate_tDCF_EER
    
    loop For each epoch
        Main->>Train: Call train_epoch
        Train->>Model: Forward pass with batches
        Model-->>Train: Return predictions
        Train->>Model: Update weights
        Train-->>Main: Return running loss
        
        Main->>Eval: Validate on dev set
        Eval->>Model: Forward pass (no grad)
        Model-->>Eval: Return scores
        Eval-->>Main: Save score file
        
        Main->>Metrics: Calculate dev EER & t-DCF
        Metrics-->>Main: Return metrics
        
        alt If best dev EER so far
            Main->>Main: Save model checkpoint
            Main->>Main: Update SWA model
            
            alt If eval_all_best is True
                Main->>Eval: Evaluate on eval set
                Eval->>Model: Forward pass (no grad)
                Model-->>Eval: Return scores
                Eval-->>Main: Save score file
                
                Main->>Metrics: Calculate eval EER & t-DCF
                Metrics-->>Main: Return metrics
                
                alt If best eval metrics
                    Main->>Main: Save as best.pth
                end
            end
        end
    end
    
    Main->>Main: Finalize SWA model
    Main->>Eval: Final evaluation
    Main->>Metrics: Calculate final metrics
    Main->>Main: Save final results
```

Sources: [main.py:130-209](), [main.py:321-358]()

### Single Epoch Training

The `train_epoch` function handles training for a single epoch:

```mermaid
flowchart TD
    initFunc["Initialize train_epoch()"] --> setTrain["Set model.train()"]
    setTrain --> initLoss["Setup weighted CrossEntropyLoss\nweight=[0.1, 0.9]"]
    initLoss --> batchLoop["Start batch iteration"]
    
    subgraph perBatch["For Each Batch"]
        direction TB
        loadBatch["Load batch"] --> deviceMove["Move to device"]
        deviceMove --> forward["Forward pass\nmodel(batch_x)"]
        forward --> calcLoss["Calculate loss\ncriterion(batch_out, batch_y)"]
        calcLoss --> zeroGrad["Zero gradients\noptim.zero_grad()"]
        zeroGrad --> backward["Backward pass\nbatch_loss.backward()"]
        backward --> optimStep["Optimizer step\noptim.step()"]
        optimStep --> schedulerStep["Scheduler step (if enabled)"]
    end
    
    batchLoop --> perBatch
    perBatch --> moreBatches{"More batches?"}
    moreBatches -->|"Yes"| perBatch
    moreBatches -->|"No"| returnLoss["Return running loss"]
```

Sources: [main.py:321-358]()

## Validation and Evaluation

The validation and evaluation processes use the same function (`produce_evaluation_file`) but with different datasets. This function:

1. Sets the model to evaluation mode
2. Runs inference on the dataset without gradient calculation
3. Saves the scores to a file for metric calculation

```mermaid
flowchart TD
    initFunc["produce_evaluation_file()"] --> setEval["Set model.eval()"]
    setEval --> loadTrials["Load trial information"]
    loadTrials --> initLists["Initialize file and score lists"]
    
    subgraph inference["Model Inference"]
        direction TB
        loadBatch["Load batch"] --> deviceMove["Move to device"]
        deviceMove --> noGrad["with torch.no_grad()"]
        noGrad --> forward["Forward pass\nmodel(batch_x)"]
        forward --> getScores["Extract scores\nbatch_out[:, 1]"]
        getScores --> saveBatch["Save utterance IDs and scores"]
    end
    
    initLists --> inference
    inference --> moreBatches{"More batches?"}
    moreBatches -->|"Yes"| inference
    moreBatches -->|"No"| writeScores["Write scores to file"]
```

Sources: [main.py:291-318]()

## Performance Metrics Calculation

After generating score files, the system calculates two primary metrics:

1. **Equal Error Rate (EER)**: The point where false acceptance rate equals false rejection rate
2. **Minimum tandem Detection Cost Function (min t-DCF)**: A cost function that considers both ASV and CM systems

```mermaid
flowchart TD
    initFunc["calculate_tDCF_EER()"] --> loadScores["Load CM and ASV score files"]
    loadScores --> extractScores["Extract target/nontarget/spoof scores"]
    
    subgraph eerCalc["EER Calculation"]
        direction TB
        computeEER["compute_eer()"] --> detCurve["Compute detection curve"]
        detCurve --> findEqual["Find point where FAR = FRR"]
    end
    
    subgraph tdcfCalc["t-DCF Calculation"]
        direction TB
        asvErrors["Calculate ASV error rates"] --> computeTDCF["compute_tDCF()"]
        computeTDCF --> findMin["Find minimum t-DCF"]
    end
    
    extractScores --> eerCalc
    extractScores --> tdcfCalc
    eerCalc --> outputResults["Output metrics to file"]
    tdcfCalc --> outputResults
    outputResults --> returnMetrics["Return EER & min t-DCF"]
```

Sources: [evaluation.py:7-108]()

## Model Selection and Stochastic Weight Averaging

The AASIST pipeline uses a model selection strategy based on development set performance, combined with Stochastic Weight Averaging (SWA) to improve generalization:

```mermaid
flowchart TD
    trainLoop["Training Loop"] --> calcDevEER["Calculate Dev EER"]
    calcDevEER --> checkBest{"Is Best EER?\nbest_dev_eer >= dev_eer"}
    
    checkBest -->|"Yes"| saveModel["Save checkpoint\nepoch_X_Y.pth"]
    saveModel --> updateSWA["Update SWA model\noptimizer_swa.update_swa()"]
    updateSWA --> evalBest{"eval_all_best?"}
    
    evalBest -->|"Yes"| evalEval["Evaluate on eval set"]
    evalEval --> checkEvalBest{"Best eval metrics?"}
    checkEvalBest -->|"Yes"| saveBest["Save as best.pth"]
    checkEvalBest -->|"No"| moreEpochs
    saveBest --> moreEpochs
    
    evalBest -->|"No"| moreEpochs
    checkBest -->|"No"| moreEpochs["More epochs?"]
    
    moreEpochs -->|"Yes"| trainLoop
    moreEpochs -->|"No"| finalizeSWA["Finalize SWA model\nswap_swa_sgd()"]
    finalizeSWA --> bnUpdate["Update batch norm\nbn_update()"]
    bnUpdate --> finalEval["Final evaluation"]
```

Sources: [main.py:130-208]()

## Command-Line Interface

The training and evaluation pipeline can be executed through a command-line interface:

| Argument | Description | Default |
|----------|-------------|---------|
| `--config` | Path to configuration file | Required |
| `--output_dir` | Directory for saving results | `./exp_result` |
| `--seed` | Random seed for reproducibility | `1234` |
| `--eval` | Run only evaluation on pretrained model | `False` |
| `--comment` | Comment to append to saved model name | `None` |

Example command to start training:
```
python main.py --config configs/AASIST.conf --output_dir ./results --seed 1234
```

Example command to evaluate a pretrained model:
```
python main.py --config configs/AASIST.conf --eval
```

Sources: [main.py:361-391]()

## Summary

The AASIST training and evaluation pipeline provides a comprehensive framework for:

1. Training anti-spoofing models with various architectures
2. Validating models on a development set
3. Selecting the best performing model
4. Applying Stochastic Weight Averaging for better generalization
5. Evaluating models using industry-standard metrics (EER and t-DCF)
6. Saving detailed results and metrics for analysis

The pipeline is designed to be flexible, supporting different model architectures and optimization strategies through configuration files.

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/AASIST.py](models/AASIST.py)
- [models/RawNet2Spoof.py](models/RawNet2Spoof.py)
- [models/RawNetGatSpoofST.py](models/RawNetGatSpoofST.py)

</details>



## Purpose and Scope

This document provides an overview of the different model architectures available in the AASIST system for audio anti-spoofing. The page describes the structure, components, and data flow of each architecture, highlighting their key features and design principles. For information about data processing and pipeline, see [Data Processing Pipeline](#2.1). For details on training and evaluation, see [Training and Evaluation Pipeline](#2.2).

## Overview of Available Architectures

The AASIST framework provides three main model architectures, each with its unique approach to audio anti-spoofing:

1. **AASIST** - Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks
2. **RawNet2Spoof** - End-to-End anti-spoofing with RawNet2
3. **RawNetGatSpoofST** - End-to-end spectro-temporal graph attention networks for anti-spoofing

### Architecture Comparison Overview

```mermaid
flowchart LR
    subgraph "Common Components"
        SincConv["Sinc Convolution"]
        ResidualBlocks["Residual Blocks"]
    end
    
    subgraph "Model-Specific Components"
        GAT["Graph Attention Networks"]
        HeterGAT["Heterogeneous GAT"]
        GRU["GRU Layers"]
        AttnMech["Attention Mechanisms"]
    end
    
    SincConv --> AASIST
    SincConv --> RawNet2
    SincConv --> RawGAT
    
    ResidualBlocks --> AASIST
    ResidualBlocks --> RawNet2
    ResidualBlocks --> RawGAT
    
    GAT --> AASIST
    GAT --> RawGAT
    
    HeterGAT --> AASIST
    
    GRU --> RawNet2
    
    AttnMech --> RawNet2
    
    AASIST --> Output["Classification Output"]
    RawNet2 --> Output
    RawGAT --> Output
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class AASIST,RawNet2,RawGAT model;
```

Sources: [models/AASIST.py](), [models/RawNet2Spoof.py](), [models/RawNetGatSpoofST.py]()

## AASIST Model Architecture

AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) is the primary model introduced in this repository. It employs graph attention networks to model both spectral and temporal relationships in the input audio.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
    }
    
    class GraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x)
        -_derive_att_map(x)
        -_project(x, att_map)
    }
    
    class HtrgGraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x1, x2, master)
        -_update_master(x, master)
        -_derive_att_map(x, num_type1, num_type2)
    }
    
    class GraphPool {
        +__init__(k, in_dim, p)
        +forward(h)
        -top_k_graph(scores, h, k)
    }
    
    class CONV {
        +__init__(out_channels, kernel_size, sample_rate, etc)
        +forward(x, mask)
        +to_mel(hz)
        +to_hz(mel)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> CONV : "uses"
    Model --> Residual_block : "uses"
    Model --> GraphAttentionLayer : "uses"
    Model --> HtrgGraphAttentionLayer : "uses"
    Model --> GraphPool : "uses"
```

Sources: [models/AASIST.py:469-607]()

### AASIST Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nCONV class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> Encoder["Residual Encoder\n6 Residual Blocks"]
    
    Encoder --> SpectralPath["Spectral Path\nMax along time dimension"]
    Encoder --> TemporalPath["Temporal Path\nMax along frequency dimension"]
    
    SpectralPath --> GATS["Spectral Graph Attention\nGAT_layer_S"]
    TemporalPath --> GATT["Temporal Graph Attention\nGAT_layer_T"]
    
    GATS --> PoolS["Graph Pooling\npool_S"]
    GATT --> PoolT["Graph Pooling\npool_T"]
    
    PoolS --> HtrgGAT1["Heterogeneous GAT\nHtrgGAT_layer_ST11/12"]
    PoolT --> HtrgGAT1
    
    PoolS --> HtrgGAT2["Heterogeneous GAT\nHtrgGAT_layer_ST21/22"]
    PoolT --> HtrgGAT2
    
    HtrgGAT1 --> MaxPool["Max Pooling\nCombine paths"]
    HtrgGAT2 --> MaxPool
    
    MaxPool --> Features["Feature Extraction\nMax/Avg of S/T paths"]
    Features --> FullyConnected["Fully Connected\nout_layer"]
    FullyConnected --> Output["Output\nBonafide or Spoof"]
```

Sources: [models/AASIST.py:469-607](), [models/AASIST.py:528-607]()

### AASIST Distinctive Features

1. **Integrated Spectro-Temporal Approach**: AASIST processes both spectral and temporal features of audio using separate attention pathways, then integrates them using heterogeneous graph attention networks.

2. **Graph Attention Networks**: Three types of GAT layers are utilized:
   - Regular GAT for spectral and temporal paths separately
   - Heterogeneous GAT for integrating spectral and temporal information
   - Master node concept for global information aggregation

3. **Dual Inference Paths**: The model employs two parallel heterogeneous GAT pathways and combines them through max pooling, providing robustness.

Sources: [models/AASIST.py:500-516](), [models/AASIST.py:560-582]()

## RawNet2Spoof Model Architecture

RawNet2Spoof is an end-to-end anti-spoofing model adapted from the RawNet2 architecture. It primarily uses residual blocks and GRU-based sequence modeling.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
        -_make_attention_fc(in_features, l_out_features)
        -_make_layer(nb_blocks, nb_filts, first)
    }
    
    class SincConv {
        +__init__(out_channels, kernel_size, etc)
        +forward(x)
        +to_mel(hz)
        +to_hz(mel)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> SincConv : "uses"
    Model --> Residual_block : "uses"
```

Sources: [models/RawNet2Spoof.py:168-327]()

### RawNet2Spoof Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nSincConv class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> SELU["SELU Activation"]
    
    SELU --> ResBlock0["Residual Block 0\nblock0"]
    ResBlock0 --> Attention0["Attention Block\nfc_attention0"]
    
    Attention0 --> ResBlock1["Residual Block 1\nblock1"]
    ResBlock1 --> Attention1["Attention Block\nfc_attention1"]
    
    Attention1 --> ResBlock2["Residual Block 2\nblock2"]
    ResBlock2 --> Attention2["Attention Block\nfc_attention2"]
    
    Attention2 --> ResBlock3["Residual Block 3\nblock3"]
    ResBlock3 --> Attention3["Attention Block\nfc_attention3"]
    
    Attention3 --> ResBlock4["Residual Block 4\nblock4"]
    ResBlock4 --> Attention4["Attention Block\nfc_attention4"]
    
    Attention4 --> ResBlock5["Residual Block 5\nblock5"]
    ResBlock5 --> Attention5["Attention Block\nfc_attention5"]
    
    Attention5 --> BatchNorm2["Batch Normalization\nbn_before_gru"]
    BatchNorm2 --> SELU2["SELU Activation"]
    
    SELU2 --> GRU["GRU Layers\ngru"]
    GRU --> FC1["Fully Connected\nfc1_gru"]
    FC1 --> FC2["Fully Connected\nfc2_gru"]
    FC2 --> LogSoftmax["LogSoftmax\nOutput"]
```

Sources: [models/RawNet2Spoof.py:238-306]()

### RawNet2Spoof Distinctive Features

1. **Attention Mechanism**: Uses multiple attention blocks after each residual block to focus on important features.

2. **Recurrent Neural Network**: Incorporates GRU layers for temporal sequence modeling.

3. **Multi-level Feature Extraction**: Employs a deep stack of residual blocks with progressive feature refinement.

Sources: [models/RawNet2Spoof.py:198-215](), [models/RawNet2Spoof.py:219-224]()

## RawNetGatSpoofST Model Architecture

RawNetGatSpoofST combines elements from both AASIST and RawNet2, using graph attention networks for both spectral and temporal processing in a different configuration.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
    }
    
    class GraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x)
        -_derive_att_map(x)
        -_project(x, att_map)
    }
    
    class GraphPool {
        +__init__(k, in_dim, p)
        +forward(h)
        -top_k_graph(scores, h, k)
    }
    
    class CONV {
        +__init__(out_channels, kernel_size, sample_rate, etc)
        +forward(x, mask)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> CONV : "uses"
    Model --> Residual_block : "uses"
    Model --> GraphAttentionLayer : "uses"
    Model --> GraphPool : "uses"
```

Sources: [models/RawNetGatSpoofST.py:281-356]()

### RawNetGatSpoofST Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nCONV class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> SELU["SELU Activation"]
    
    SELU --> EncoderT["Temporal Encoder\nencoder_T\n6 Residual Blocks"]
    SELU --> EncoderS["Spectral Encoder\nencoder_S\n6 Residual Blocks"]
    
    EncoderT --> MaxPoolT["Max along time dimension"]
    EncoderS --> MaxPoolS["Max along frequency dimension"]
    
    MaxPoolT --> GATT["Temporal Graph Attention\nGAT_layer_T"]
    MaxPoolS --> GATS["Spectral Graph Attention\nGAT_layer_S"]
    
    GATT --> PoolT["Graph Pooling\npool_T"]
    GATS --> PoolS["Graph Pooling\npool_S"]
    
    PoolT --> ProjT["Projection\nproj_T"]
    PoolS --> ProjS["Projection\nproj_S"]
    
    ProjT --> Multiplication["Element-wise Multiplication\ngat_ST"]
    ProjS --> Multiplication
    
    Multiplication --> GATST["Graph Attention\nGAT_layer_ST"]
    GATST --> PoolST["Graph Pooling\npool_ST"]
    PoolST --> ProjST["Projection\nproj_ST"]
    ProjST --> FC["Fully Connected\nout_layer"]
    FC --> Output["Output\nBonafide or Spoof"]
```

Sources: [models/RawNetGatSpoofST.py:324-355]()

### RawNetGatSpoofST Distinctive Features

1. **Parallel Encoders**: Uses separate residual encoder stacks for spectral and temporal processing.

2. **Feature Fusion**: Employs element-wise multiplication to combine spectral and temporal features before final GAT processing.

3. **Compact Architecture**: Compared to AASIST, it has a simpler architecture without the heterogeneous GAT or multiple inference paths.

Sources: [models/RawNetGatSpoofST.py:295-301](), [models/RawNetGatSpoofST.py:349-353]()

## Comparison of Model Architectures

### Feature Comparison

| Feature | AASIST | RawNet2Spoof | RawNetGatSpoofST |
|---------|--------|--------------|-----------------|
| Primary Architecture | Graph-based with heterogeneous GAT | Residual with GRU | Graph-based with separate encoders |
| Initial Layer | Sinc Convolution | Sinc Convolution | Sinc Convolution |
| Feature Extraction | Residual blocks | Residual blocks with attention | Parallel residual blocks |
| Temporal Modeling | Graph attention | GRU | Graph attention |
| Spectral Modeling | Graph attention | Implicit in residual | Graph attention |
| Feature Integration | Heterogeneous GAT | Sequential | Element-wise multiplication |
| Model Complexity | High (multiple GAT types) | Medium | Medium |

Sources: [models/AASIST.py](), [models/RawNet2Spoof.py](), [models/RawNetGatSpoofST.py]()

### Common Building Blocks

All three architectures share several common building blocks:

1. **Sinc Convolution**: All models use sinc convolutions as the first layer to process raw audio waveforms. This is implemented as `CONV` in AASIST and RawNetGatSpoofST, and as `SincConv` in RawNet2Spoof.

2. **Residual Blocks**: All architectures employ residual blocks, though with different configurations. AASIST and RawNetGatSpoofST use 2D convolutions in their residual blocks, while RawNet2Spoof uses 1D convolutions.

3. **Feature Pooling**: All models apply various forms of pooling to extract and condense relevant features.

Sources: [models/AASIST.py:325-411](), [models/RawNet2Spoof.py:15-103](), [models/RawNetGatSpoofST.py:137-222]()

## Using These Models

The framework allows for easy selection between these model architectures through the configuration system. Each model is implemented as a class named `Model` in its respective file, making them easily interchangeable in the main training and evaluation pipeline.

For example, to use AASIST:
```
python main.py --config ./config/AASIST.conf
```

Or to use RawNet2Spoof:
```
python main.py --config ./config/RawNet2_baseline.conf
```

Sources: [README.md:30-37](), [README.md:43-51]()

For more detailed information about individual model architectures, see:
- [AASIST Model](#3.1)
- [RawNet2Spoof Model](#3.2)
- [RawNetGatSpoofST Model](#3.3)

For information about model configuration, see [Configuration Files](#5.2).

---

# Page: AASIST Model

# AASIST Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/AASIST-L.conf](config/AASIST-L.conf)
- [config/AASIST.conf](config/AASIST.conf)
- [models/AASIST.py](models/AASIST.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) model architecture. AASIST is the primary contribution of this codebase, designed specifically for detecting synthetic or spoofed audio. This page covers the model's architecture, components, data flow, and variants. For information about the overall system architecture, see [System Architecture](#2). For details on other model architectures like RawNet2Spoof or RawNetGatSpoofST, see [RawNet2Spoof Model](#3.2) and [RawNetGatSpoofST Model](#3.3) respectively.

## Architecture Overview

AASIST introduces a novel approach to audio spoofing detection by leveraging graph attention networks to model both spectral and temporal relationships in audio signals. The model processes raw audio waveforms through sinc convolution, followed by residual blocks for feature extraction, and then applies specialized graph attention mechanisms to capture the complex relationships between spectral and temporal features.

```mermaid
flowchart TD
    subgraph "AASIST Model Architecture"
        Raw["Raw Audio Input"] --> SincConv["Sinc Convolution (CONV)"]
        SincConv --> ResEncoder["Residual Encoder\n(6 Residual Blocks)"]
        ResEncoder --> SpectralBranch["Spectral Features\n(Max over time)"]
        ResEncoder --> TemporalBranch["Temporal Features\n(Max over frequency)"]
        SpectralBranch --> GATS["Spectral GAT\n(GraphAttentionLayer)"]
        TemporalBranch --> GATT["Temporal GAT\n(GraphAttentionLayer)"]
        GATS --> PoolS["Graph Pooling\n(GraphPool)"]
        GATT --> PoolT["Graph Pooling\n(GraphPool)"]
        PoolS --> HtrgGAT["Heterogeneous GAT\n(HtrgGraphAttentionLayer)"]
        PoolT --> HtrgGAT
        HtrgGAT --> OutputFeats["Output Features"]
        OutputFeats --> OutputLayer["Classification Layer"]
    end
```

Sources: [models/AASIST.py:469-607](), [models/AASIST.py:17-110](), [models/AASIST.py:113-282](), [models/AASIST.py:285-323]()

## Core Components

### 1. Sinc Convolution Layer

The AASIST model begins processing with a sinc convolution layer, which is a specialized 1D convolution that uses parameterized sinc functions as filters. This approach is more efficient and interpretable than standard convolution for audio processing.

```mermaid
flowchart LR
    Audio["Raw Audio"] --> SincConv["CONV Layer"]
    SincConv --> FilterBank["Bandpass Filters"]
    FilterBank --> Convolution["Time-Domain Convolution"]
    Convolution --> Output["Filtered Output"]
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SincConv,FilterBank,Convolution codeEntity;
```

Sources: [models/AASIST.py:325-410]()

The `CONV` class implements this sinc convolution with the following key features:
- Converts between mel and hz frequency scales
- Creates band-pass filters with specific frequency ranges
- Applies frequency masking during training for augmentation
- Processes audio with parameterized filters

### 2. Residual Encoder

The encoder consists of 6 residual blocks that progressively extract and refine features from the filtered audio.

```mermaid
flowchart TD
    Input["Input Features"] --> ResBlock1["Residual_block 1\n[1, 32]"]
    ResBlock1 --> ResBlock2["Residual_block 2\n[32, 32]"]
    ResBlock2 --> ResBlock3["Residual_block 3\n[32, 64]"]
    ResBlock3 --> ResBlock4["Residual_block 4\n[64, 64]"]
    ResBlock4 --> ResBlock5["Residual_block 5\n[64, 64]"]
    ResBlock5 --> ResBlock6["Residual_block 6\n[64, 64]"]
    ResBlock6 --> Output["Encoded Features"]
    
    subgraph "Residual_block Structure"
        RIn["Input"] --> BN1["BatchNorm2d"]
        BN1 --> SELU1["SELU"]
        SELU1 --> Conv1["Conv2d (2,3)"]
        Conv1 --> BN2["BatchNorm2d"]
        BN2 --> SELU2["SELU"]
        SELU2 --> Conv2["Conv2d (2,3)"]
        RIn --> Skip["Identity or Conv Downsample"]
        Conv2 --> Add(("+"))
        Skip --> Add
        Add --> MaxPool["MaxPool2d"]
    end
```

Sources: [models/AASIST.py:413-466](), [models/AASIST.py:488-494]()

Each `Residual_block` contains:
- Two convolutional layers with batch normalization and SELU activation
- A skip connection that may include a downsample convolution if dimensions change
- A max pooling layer at the end

### 3. Graph Attention Networks

The AASIST model uses three types of graph attention networks to process audio features:

#### 3.1 Spectral Graph Attention (GAT-S)

```mermaid
flowchart LR
    EncFeatures["Encoded Features"] --> MaxTime["Max Pooling (Time)"]
    MaxTime --> PosEmbed["+ Positional Embedding"]
    PosEmbed --> GATS["GraphAttentionLayer\n(Spectral)"]
    GATS --> PoolS["GraphPool"]
```

Sources: [models/AASIST.py:500-502](), [models/AASIST.py:542-546]()

#### 3.2 Temporal Graph Attention (GAT-T)

```mermaid
flowchart LR
    EncFeatures["Encoded Features"] --> MaxFreq["Max Pooling (Frequency)"]
    MaxFreq --> GATT["GraphAttentionLayer\n(Temporal)"]
    GATT --> PoolT["GraphPool"]
```

Sources: [models/AASIST.py:503-505](), [models/AASIST.py:548-553]()

#### 3.3 Heterogeneous Graph Attention

```mermaid
flowchart TD
    PoolS["Pooled Spectral Features"] --> HtrgGAT1["HtrgGraphAttentionLayer 1"]
    PoolT["Pooled Temporal Features"] --> HtrgGAT1
    Master1["Master Node 1"] --> HtrgGAT1
    
    HtrgGAT1 --> PoolS1["Pooled S1"]
    HtrgGAT1 --> PoolT1["Pooled T1"]
    HtrgGAT1 --> Master1Out["Updated Master1"]
    
    PoolS1 --> HtrgGAT2["HtrgGraphAttentionLayer 2"]
    PoolT1 --> HtrgGAT2
    Master1Out --> HtrgGAT2
    
    PoolS --> HtrgGAT3["HtrgGraphAttentionLayer 3"]
    PoolT --> HtrgGAT3
    Master2["Master Node 2"] --> HtrgGAT3
    
    HtrgGAT3 --> PoolS2["Pooled S2"]
    HtrgGAT3 --> PoolT2["Pooled T2"]
    HtrgGAT3 --> Master2Out["Updated Master2"]
    
    PoolS2 --> HtrgGAT4["HtrgGraphAttentionLayer 4"]
    PoolT2 --> HtrgGAT4
    Master2Out --> HtrgGAT4
```

Sources: [models/AASIST.py:507-516](), [models/AASIST.py:556-593]()

### 4. Graph Pooling

The `GraphPool` layer reduces the number of nodes in the graph while preserving the most important features:

```mermaid
flowchart LR
    Input["Input Graph"] --> Proj["Linear Projection"]
    Proj --> Sigmoid["Sigmoid Activation"]
    Sigmoid --> Scores["Node Scores"]
    Scores --> TopK["Top-k Selection"]
    Input --> Scale["Score-based Scaling"]
    Scale --> Gather["Gather Top-k Nodes"]
    TopK --> Gather
    Gather --> Output["Pooled Graph"]
```

Sources: [models/AASIST.py:285-323]()

## Forward Pass Data Flow

The following diagram illustrates the complete data flow during the forward pass of the AASIST model:

```mermaid
sequenceDiagram
    participant Input as Raw Audio
    participant Conv as Sinc Convolution
    participant Encoder as Residual Encoder
    participant S as Spectral Branch
    participant T as Temporal Branch
    participant GATS as Spectral GAT
    participant GATT as Temporal GAT
    participant Htrg as Heterogeneous GAT
    participant Output as Classification
    
    Input->>Conv: x.unsqueeze(1)
    Conv->>Conv: Apply Sinc Filters
    Conv->>Encoder: Filtered Signal
    Encoder->>S: Max over time dimension
    Encoder->>T: Max over frequency dimension
    S->>GATS: Add positional encoding
    GATS->>GATS: Process with GraphAttentionLayer
    GATS->>Htrg: Pooled spectral features
    T->>GATT: Process with GraphAttentionLayer
    GATT->>Htrg: Pooled temporal features
    Htrg->>Htrg: Dual inference paths with master nodes
    Htrg->>Output: Aggregate features (max, mean)
    Output->>Output: Final classification
```

Sources: [models/AASIST.py:528-607]()

## Implementation Details

### GraphAttentionLayer

The `GraphAttentionLayer` is a core component that implements graph attention mechanisms for processing either spectral or temporal features:

1. It computes pairwise interactions between nodes
2. Derives an attention map
3. Applies the attention to project features
4. Uses batch normalization and activation

Key parameters:
- `in_dim`: Input feature dimension
- `out_dim`: Output feature dimension
- `temperature`: Temperature for softmax attention

Sources: [models/AASIST.py:17-110]()

### HtrgGraphAttentionLayer

The `HtrgGraphAttentionLayer` extends graph attention to handle heterogeneous graphs (combining spectral and temporal features):

1. Projects input features for each type
2. Computes attention maps between different node types
3. Updates a "master" node that aggregates information
4. Applies batch normalization and activation

Key parameters:
- `in_dim`: Input feature dimension
- `out_dim`: Output feature dimension
- `temperature`: Temperature for softmax attention

Sources: [models/AASIST.py:113-282]()

## Model Variants

AASIST comes in two variants with different parameter settings:

| Parameter | AASIST (Standard) | AASIST-L (Large) |
|-----------|------------------|------------------|
| `first_conv` | 128 | 128 |
| `filts` | [70, [1, 32], [32, 32], [32, 64], [64, 64]] | [70, [1, 32], [32, 32], [32, 24], [24, 24]] |
| `gat_dims` | [64, 32] | [24, 32] |
| `pool_ratios` | [0.5, 0.7, 0.5, 0.5] | [0.4, 0.5, 0.7, 0.5] |
| `temperatures` | [2.0, 2.0, 100.0, 100.0] | [2.0, 2.0, 100.0, 100.0] |

Sources: [config/AASIST.conf:13-21](), [config/AASIST-L.conf:13-21]()

The key differences are:
- AASIST has larger filter dimensions (64 vs 24)
- AASIST-L uses different pooling ratios
- AASIST-L has a smaller GAT dimension for spectral/temporal processing (24 vs 64)

## Code Structure

```mermaid
classDiagram
    class Model {
        +d_args: dict
        +conv_time: CONV
        +encoder: Sequential
        +GAT_layer_S: GraphAttentionLayer
        +GAT_layer_T: GraphAttentionLayer
        +HtrgGAT_layer_ST11: HtrgGraphAttentionLayer
        +HtrgGAT_layer_ST12: HtrgGraphAttentionLayer
        +HtrgGAT_layer_ST21: HtrgGraphAttentionLayer
        +HtrgGAT_layer_ST22: HtrgGraphAttentionLayer
        +pool_S: GraphPool
        +pool_T: GraphPool
        +forward(x, Freq_aug): Tuple
    }
    
    class CONV {
        +out_channels: int
        +kernel_size: int
        +sample_rate: int
        +band_pass: Tensor
        +forward(x, mask): Tensor
    }
    
    class Residual_block {
        +first: bool
        +bn1: BatchNorm2d
        +conv1: Conv2d
        +bn2: BatchNorm2d
        +conv2: Conv2d
        +downsample: bool
        +forward(x): Tensor
    }
    
    class GraphAttentionLayer {
        +att_proj: Linear
        +att_weight: Parameter
        +proj_with_att: Linear
        +proj_without_att: Linear
        +temp: float
        +forward(x): Tensor
    }
    
    class HtrgGraphAttentionLayer {
        +proj_type1: Linear
        +proj_type2: Linear
        +att_proj: Linear
        +att_projM: Linear
        +temp: float
        +forward(x1, x2, master): Tuple
    }
    
    class GraphPool {
        +k: float
        +proj: Linear
        +forward(h): Tensor
    }
    
    Model --> CONV
    Model --> Residual_block
    Model --> GraphAttentionLayer
    Model --> HtrgGraphAttentionLayer
    Model --> GraphPool
```

Sources: [models/AASIST.py:469-607]()

## Initialization and Configuration

The AASIST model is initialized with a configuration dictionary containing the following parameters:

- `filts`: Filter configurations for each layer
- `gat_dims`: Dimensions for GAT layers
- `pool_ratios`: Ratios for graph pooling
- `temperatures`: Temperature parameters for attention mechanisms
- `first_conv`: Size of the first convolutional layer

These parameters are specified in the configuration files:

Sources: [config/AASIST.conf:13-21](), [config/AASIST-L.conf:13-21]()

## Summary

The AASIST model represents a novel approach to audio spoofing detection that leverages graph attention networks to process both spectral and temporal features of audio signals. Its key innovations include:

1. Use of graph-based representation for audio features
2. Integration of spectral and temporal information through heterogeneous graph attention
3. Dual inference paths with master nodes for global feature aggregation
4. Learnable pooling mechanisms to focus on the most discriminative features

These innovations enable AASIST to effectively capture the complex patterns that distinguish genuine from spoofed audio, leading to improved performance on audio anti-spoofing tasks.

---

# Page: RawNet2Spoof Model

# RawNet2Spoof Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/RawNet2_baseline.conf](config/RawNet2_baseline.conf)
- [models/RawNet2Spoof.py](models/RawNet2Spoof.py)

</details>



## Purpose and Scope

This document describes the RawNet2Spoof model, a neural network architecture designed for audio anti-spoofing tasks within the AASIST framework. RawNet2Spoof serves as one of the baseline models in the system, processing raw audio waveforms directly to detect synthetic or manipulated speech. This model is a distinct alternative to the main AASIST model (for information about the AASIST model, see [AASIST Model](#3.1)) and the RawNetGatSpoofST model (see [RawNetGatSpoofST Model](#3.3)).

Sources: [models/RawNet2Spoof.py:168-307]()

## Architectural Overview

RawNet2Spoof is an end-to-end model that processes raw audio waveforms without requiring pre-extracted features. The architecture combines specialized convolutional layers, residual blocks with attention mechanisms, and recurrent neural network components for sequence modeling.

```mermaid
graph TD
    subgraph "RawNet2Spoof Architecture"
        Input["Raw Audio Input"] --> SincConv["SincConv Layer"]
        SincConv --> MaxPool1["Max Pooling"]
        MaxPool1 --> FirstBN["First BatchNorm"]
        FirstBN --> SELU1["SELU Activation"]
        
        SELU1 --> ResBlock0["Residual Block 0"]
        ResBlock0 --> Attention0["Attention Module 0"]
        
        Attention0 --> ResBlock1["Residual Block 1"]
        ResBlock1 --> Attention1["Attention Module 1"]
        
        Attention1 --> ResBlock2["Residual Block 2"]
        ResBlock2 --> Attention2["Attention Module 2"]
        
        Attention2 --> ResBlock3["Residual Block 3"]
        ResBlock3 --> Attention3["Attention Module 3"]
        
        Attention3 --> ResBlock4["Residual Block 4"]
        ResBlock4 --> Attention4["Attention Module 4"]
        
        Attention4 --> ResBlock5["Residual Block 5"]
        ResBlock5 --> Attention5["Attention Module 5"]
        
        Attention5 --> BN_pre_GRU["BatchNorm before GRU"]
        BN_pre_GRU --> SELU2["SELU Activation"]
        SELU2 --> PermuteDims["Permute Dimensions"]
        PermuteDims --> GRU["GRU Layers"]
        GRU --> LastHidden["Extract Last Hidden State"]
        LastHidden --> FC1["FC1 Layer (1024 nodes)"]
        FC1 --> FC2["FC2 Layer (2 classes)"]
        FC2 --> LogSoftmax["LogSoftmax Output"]
    end
```

Sources: [models/RawNet2Spoof.py:168-307]()

## Key Components

### SincConv Layer

The SincConv layer implements parameterized sinc-function-based convolutions that act as learnable bandpass filters. This approach is more efficient than standard convolution as it reduces the number of trainable parameters by leveraging domain knowledge about speech processing.

```mermaid
graph LR
    subgraph "SincConv Implementation"
        RawAudio["Raw Audio"] --> MelFilterbanks["Initialize Mel-scale Filterbanks"]
        MelFilterbanks --> BandPassFilters["Create Bandpass Filters<br>Based on Sinc Functions"]
        BandPassFilters --> ApplyHamming["Apply Hamming Window"]
        ApplyHamming --> Convolution["1D Convolution<br>with Sinc Filters"]
        Convolution --> FilteredOutput["Filtered Features"]
    end
```

Key features of the SincConv implementation:
- Filters initialized based on the Mel frequency scale
- Supports only single-channel input (mono audio)
- Filter bands distributed according to human auditory perception
- Uses Hamming window to smooth the filters

Sources: [models/RawNet2Spoof.py:15-103]()

### Residual Block

The model uses six sequential residual blocks to extract hierarchical features. Each residual block contains convolutional layers with skip connections to facilitate training of deep networks.

```mermaid
graph TD
    subgraph "Residual_block Class"
        Input["Block Input"] --> FirstCheck{"First block?"}
        FirstCheck -- "Yes" --> Conv1_direct["Conv1D Layer"]
        FirstCheck -- "No" --> BN1["BatchNorm1D"]
        BN1 --> LeakyReLU1["LeakyReLU(0.3)"]
        LeakyReLU1 --> Conv1["Conv1D Layer<br>(3×3 kernel, padding=1)"]
        
        Conv1_direct --> BN2["BatchNorm1D"]
        Conv1 --> BN2
        BN2 --> LeakyReLU2["LeakyReLU(0.3)"]
        LeakyReLU2 --> Conv2["Conv1D Layer<br>(3×3 kernel, padding=1)"]
        
        Input --> DimensionCheck{"nb_filts[0] != nb_filts[1]?"}
        DimensionCheck -- "Yes" --> ConvDownsample["1×1 Conv Downsample"]
        DimensionCheck -- "No" --> SkipIdentity["Identity Skip"]
        
        ConvDownsample --> Addition(("+"))
        SkipIdentity --> Addition
        Conv2 --> Addition
        
        Addition --> MaxPool["MaxPool1D (kernel=3)"]
        MaxPool --> Output["Block Output"]
    end
```

Each residual block contains:
- Conditional batch normalization (omitted for the first block's first layer)
- LeakyReLU activation with negative slope 0.3
- Two convolutional layers with 3×3 kernels
- Skip connection with optional 1×1 convolution for dimension matching
- Max pooling with kernel size 3

Sources: [models/RawNet2Spoof.py:106-165]()

### Attention Mechanism

After each residual block, an attention mechanism is applied to focus on the most relevant parts of the feature map for spoofing detection.

```mermaid
graph LR
    subgraph "Attention Module"
        BlockOutput["Residual Block Output<br>(batch, filter, time)"] --> AvgPool["Adaptive AvgPool1D<br>(to length 1)"]
        AvgPool --> FCAttention["FC Layer<br>fc_attention{i}"]
        FCAttention --> Sigmoid["Sigmoid Activation"]
        Sigmoid --> Reshape["Reshape to<br>(batch, filter, 1)"]
        
        BlockOutput --> Multiply["Multiply (*)"]
        Reshape --> Multiply
        
        Multiply --> Add(("+"))
        Reshape --> Add
        
        Add --> EnhancedFeatures["Enhanced Features"]
    end
```

The attention process:
1. Adaptive average pooling across the time dimension
2. Passing through a dedicated fully connected layer
3. Applying sigmoid activation to generate attention weights
4. Element-wise multiplication with the original features
5. Adding the original features to create an enhanced representation

Sources: [models/RawNet2Spoof.py:198-215](), [models/RawNet2Spoof.py:250-295]()

### GRU and Classification Layers

The model processes the enhanced features through a GRU layer to capture temporal dependencies, followed by fully connected layers for final classification.

```mermaid
graph TD
    subgraph "Sequence Modeling and Classification"
        Features["Enhanced Features<br>(batch, filter, time)"] --> BN["BatchNorm1D"]
        BN --> SELU["SELU Activation"]
        SELU --> Permute["Permute Dimensions<br>(batch, filter, time) → (batch, time, filter)"]
        Permute --> GRU["GRU Layers<br>(nb_gru_layer=3, hidden_size=1024)"]
        GRU --> LastHidden["Extract Last Hidden State"]
        LastHidden --> FC1["FC Layer (1024 nodes)<br>fc1_gru"]
        FC1 --> FC2["FC Layer (2 classes)<br>fc2_gru"]
        FC2 --> LogSoftmax["LogSoftmax<br>(dim=1)"]
        LogSoftmax --> Output["Classification Output"]
    end
```

Key sequence processing steps:
1. Batch normalization and SELU activation before the GRU
2. Dimension permutation to match GRU's expected input format
3. Multi-layer GRU processing (3 layers by default)
4. Extraction of the last hidden state
5. Two fully connected layers for classification
6. LogSoftmax activation for final binary classification output

Sources: [models/RawNet2Spoof.py:217-236](), [models/RawNet2Spoof.py:297-307]()

## Model Configuration

RawNet2Spoof is configured through the `RawNet2_baseline.conf` file, which defines the model architecture and training parameters.

```mermaid
graph LR
    subgraph "RawNet2_baseline.conf Configuration"
        Config["RawNet2_baseline.conf"] --> ModelConfig["model_config"]
        
        ModelConfig --> Architecture["architecture: RawNet2Spoof"]
        ModelConfig --> SampleCount["nb_samp: 64600"]
        ModelConfig --> FirstConvSize["first_conv: 1024"]
        ModelConfig --> InChannels["in_channels: 1"]
        ModelConfig --> FilterConfig["filts: [20, [20, 20], [20, 128], [128, 128]]"]
        ModelConfig --> BlockConfig["blocks: [2, 4]"]
        ModelConfig --> FCNodes["nb_fc_node: 1024"]
        ModelConfig --> GRUNodes["gru_node: 1024"]
        ModelConfig --> GRULayers["nb_gru_layer: 3"]
        ModelConfig --> Classes["nb_classes: 2"]
        
        Config --> LR["lr: 0.0001"]
        Config --> BatchSize["batch_size: 32"]
        Config --> LossFunc["loss: CCE"]
        Config --> Epochs["num_epochs: 100"]
    end
```

The key configuration parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `architecture` | `"RawNet2Spoof"` | Identifies the model architecture |
| `nb_samp` | 64600 | Number of samples in the input audio |
| `first_conv` | 1024 | Kernel size for the SincConv layer |
| `in_channels` | 1 | Input channels (mono audio) |
| `filts` | [20, [20, 20], [20, 128], [128, 128]] | Filter configurations for different blocks |
| `nb_fc_node` | 1024 | Number of nodes in fully connected layer |
| `gru_node` | 1024 | Number of nodes in GRU hidden state |
| `nb_gru_layer` | 3 | Number of GRU layers |
| `nb_classes` | 2 | Number of output classes (bonafide/spoof) |

Sources: [config/RawNet2_baseline.conf:14-25]()

## Forward Pass Operation

The forward pass of RawNet2Spoof follows these steps:

1. Reshape the input to add channel dimension: `[batch_size, sequence_length]` → `[batch_size, 1, sequence_length]`
2. Process through SincConv layer
3. Apply max pooling and initial normalization
4. Pass through six residual blocks with attention mechanisms
5. Apply final batch normalization and activation
6. Permute dimensions for GRU processing
7. Process through GRU layers and extract the last hidden state
8. Pass through fully connected layers for classification
9. Return both the last hidden representation and final classification output

The model outputs both:
- The final hidden layer representation (useful for feature extraction)
- The classification probabilities (used for spoofing detection)

Sources: [models/RawNet2Spoof.py:238-307]()

## Integration with Training Pipeline

RawNet2Spoof integrates with the main training pipeline by:

1. Being instantiated through the configuration system
2. Receiving raw audio input from the data loader
3. Processing input through its forward pass
4. Outputting predictions that are evaluated using Cross-Entropy Loss (CCE)
5. Producing scores during evaluation that are used to calculate EER and t-DCF metrics

For information about the training and evaluation pipeline, see [Training and Evaluation Pipeline](#2.2).

Sources: [config/RawNet2_baseline.conf:9](), [models/RawNet2Spoof.py:238-307]()

---

# Page: RawNetGatSpoofST Model

# RawNetGatSpoofST Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/RawGATST_baseline.conf](config/RawGATST_baseline.conf)
- [models/RawNetGatSpoofST.py](models/RawNetGatSpoofST.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the RawNetGatSpoofST model architecture, a specialized neural network for audio anti-spoofing detection. The model leverages Graph Attention Networks (GAT) to process both spectral and temporal features of raw audio signals for effective synthetic speech detection. For information about other model architectures in the system, see [AASIST Model](#3.1) and [RawNet2Spoof Model](#3.2).

## Model Overview

RawNetGatSpoofST is an advanced architecture that extends the capabilities of RawNet by incorporating graph attention mechanisms to separately process and then fuse spectral and temporal features. This dual-processing approach allows the model to better capture the complex relationships between time and frequency domains in audio signals, which is particularly important for spoofing detection.

Sources: [models/RawNetGatSpoofST.py:281-356]()

## Architecture Diagram

```mermaid
flowchart TD
    subgraph "RawNetGatSpoofST Model"
        Input["Raw Audio Input"] --> SincConv["SincConv Layer\n(CONV)"]
        SincConv --> FirstBN["First BatchNorm2d"]
        FirstBN --> SELU["SELU Activation"]
        
        SELU --> TempEncoder["Temporal Encoder\n(encoder_T)"]
        SELU --> SpecEncoder["Spectral Encoder\n(encoder_S)"]
        
        TempEncoder --> TempMax["Temporal Max Pooling"]
        TempMax --> TempGAT["Temporal GAT\n(GAT_layer_T)"]
        TempGAT --> TempPool["Temporal Graph Pool\n(pool_T)"]
        TempPool --> TempProj["Temporal Projection\n(proj_T)"]
        
        SpecEncoder --> SpecMax["Spectral Max Pooling"]
        SpecMax --> SpecGAT["Spectral GAT\n(GAT_layer_S)"]
        SpecGAT --> SpecPool["Spectral Graph Pool\n(pool_S)"]
        SpecPool --> SpecProj["Spectral Projection\n(proj_S)"]
        
        TempProj --> Fusion["Feature Fusion\n(torch.mul)"]
        SpecProj --> Fusion
        
        Fusion --> StGAT["Spectro-Temporal GAT\n(GAT_layer_ST)"]
        StGAT --> StPool["ST Graph Pool\n(pool_ST)"]
        StPool --> StProj["ST Projection\n(proj_ST)"]
        StProj --> Output["Output Layer\n(out_layer)"]
    end
```

Sources: [models/RawNetGatSpoofST.py:281-356]()

## Key Components

### 1. Sinc Convolution Layer

The model begins processing with a Sinc convolution layer implemented in the `CONV` class. This specialized convolution uses sinc functions to create band-pass filters that are applied to the raw audio input.

```mermaid
flowchart LR
    subgraph "SincConv Layer (CONV class)"
        Input["Raw Audio"] --> BandPass["Band-pass Filters\nHamming Window × Sinc Functions"]
        BandPass --> Conv["Conv1d Operation"]
        Conv --> Output["Filtered Output"]
    end
```

Key characteristics:
- Converts between Hz and mel scales for filter computation
- Applies Hamming window to the ideal bandpass filter
- Supports frequency masking augmentation during training
- Configurable kernel size and output channels

Sources: [models/RawNetGatSpoofST.py:137-222]()

### 2. Residual Blocks

Both the temporal and spectral encoders are composed of multiple residual blocks that progressively extract higher-level features.

```mermaid
flowchart TD
    subgraph "Residual_block"
        Input["Input"] --> First{"First Block?"}
        First -->|No| BN1["BatchNorm2d\n(bn1)"]
        First -->|Yes| Skip1["Skip BN1"]
        BN1 --> SELU1["SELU"]
        Skip1 --> Conv1["Conv2d\n(conv1)"]
        SELU1 --> Conv1
        
        Conv1 --> BN2["BatchNorm2d\n(bn2)"]
        BN2 --> SELU2["SELU"]
        SELU2 --> Conv2["Conv2d\n(conv2)"]
        
        Input --> Downsample{"Need Downsample?"}
        Downsample -->|Yes| ConvDown["Conv Downsample"]
        Downsample -->|No| SkipConn["Identity"]
        
        ConvDown --> Addition
        SkipConn --> Addition
        Conv2 --> Addition["+ (Addition)"]
        
        Addition --> MaxPool["MaxPool2d\n(mp)"]
        MaxPool --> Output["Output"]
    end
```

Key features:
- Implements residual connections to help with gradient flow
- Uses SELU activation functions for self-normalization
- Includes optional downsampling via convolution
- Applies 2D convolutions with specific kernel sizes and padding
- Ends with max pooling for feature reduction

Sources: [models/RawNetGatSpoofST.py:225-278]()

### 3. Graph Attention Layer

The `GraphAttentionLayer` class implements the graph attention mechanism used to capture relationships between features.

```mermaid
flowchart TD
    subgraph "GraphAttentionLayer"
        Input["Input Features\n(#bs, #node, #dim)"] --> InputDrop["Input Dropout"]
        InputDrop --> AttMap["Derive Attention Map\n(_derive_att_map)"]
        AttMap --> Project["Project Features\n(_project)"]
        Project --> BatchNorm["Apply Batch Norm\n(_apply_BN)"]
        BatchNorm --> Activate["SELU Activation"]
        Activate --> Output["Output Features"]
    end
```

The attention map calculation:
1. Computes pairwise multiplication between nodes
2. Projects through a linear layer
3. Applies tanh activation
4. Multiplies by learned attention weights
5. Applies softmax for normalization

Sources: [models/RawNetGatSpoofST.py:10-94]()

### 4. Graph Pooling

The `GraphPool` class implements a pooling mechanism that selects the most important nodes based on learned importance scores.

```mermaid
flowchart LR
    subgraph "GraphPool"
        Input["Input Graph\n(#bs, #node, #dim)"] --> Dropout["Dropout"]
        Dropout --> Proj["Linear Projection"]
        Proj --> Sigmoid["Sigmoid Activation"]
        Sigmoid --> TopK["Top-k Selection\n(top_k_graph)"]
        TopK --> Output["Pooled Graph\n(#bs, #node', #dim)"]
    end
```

Key operations:
- Projects node features to scalar importance scores
- Applies sigmoid to normalize scores
- Selects top-k nodes based on importance scores
- Scales node features by their importance scores

Sources: [models/RawNetGatSpoofST.py:97-134]()

## Dual-Path Processing

The RawNetGatSpoofST model processes audio features through two parallel paths:

### Temporal Path
Focuses on capturing patterns across time:
1. Processes features through temporal encoder (`encoder_T`)
2. Applies max pooling along the frequency axis
3. Processes through temporal GAT (`GAT_layer_T`)
4. Applies graph pooling to reduce node count
5. Projects to a fixed dimension

### Spectral Path
Focuses on capturing patterns across frequency:
1. Processes features through spectral encoder (`encoder_S`)
2. Applies max pooling along the time axis
3. Processes through spectral GAT (`GAT_layer_S`)
4. Applies graph pooling to reduce node count
5. Projects to a fixed dimension

```mermaid
flowchart LR
    subgraph "Dual-Path Processing"
        Features["Audio Features"] --> TemporalPath["Temporal Path"]
        Features --> SpectralPath["Spectral Path"]
        
        TemporalPath --> TemporalFeatures["Temporal Features"]
        SpectralPath --> SpectralFeatures["Spectral Features"]
        
        TemporalFeatures --> Fusion["Feature Fusion\n(Multiplication)"]
        SpectralFeatures --> Fusion
        
        Fusion --> FusedFeatures["Fused Spectro-Temporal Features"]
        FusedFeatures --> STGraph["ST Graph Attention"]
        STGraph --> Final["Final Prediction"]
    end
```

Sources: [models/RawNetGatSpoofST.py:324-356]()

## Forward Pass

The forward pass of the RawNetGatSpoofST model can be summarized as follows:

1. **Initial Processing**:
   - Reshape input to (batch_size, 1, sequence_length)
   - Apply sinc convolution (`conv_time`)
   - Apply max pooling, batch normalization, and SELU activation

2. **Temporal and Spectral Processing**:
   - Process through temporal encoder and apply max pooling along time
   - Apply temporal GAT, graph pooling, and projection
   - Process through spectral encoder and apply max pooling along frequency
   - Apply spectral GAT, graph pooling, and projection

3. **Feature Fusion**:
   - Multiply temporal and spectral features element-wise

4. **Final Classification**:
   - Process fused features through spectro-temporal GAT
   - Apply graph pooling and projection
   - Output final classification scores

Sources: [models/RawNetGatSpoofST.py:324-356]()

## Model Configuration

The model is configured through a JSON configuration file. The key parameters include:

| Parameter | Description |
|-----------|-------------|
| `architecture` | Specifies "RawNetGatSpoofST" as the model architecture |
| `nb_samp` | Number of audio samples to process (64600) |
| `first_conv` | Kernel size for the first convolution layer (128) |
| `filts` | Filter configurations for various layers |

Example configuration snippet:

```
"model_config": {
    "architecture": "RawNetGatSpoofST",
    "nb_samp": 64600,
    "first_conv": 128,
    "filts": [70, [1, 32], [32, 32], [32, 64], [64, 64]]
}
```

Sources: [config/RawGATST_baseline.conf:12-17]()

## Initialization Parameters

When initializing the `Model` class, the following parameters are set:

- Graph Attention Layers:
  - `GAT_layer_T`: Input dimension 64, output dimension 32
  - `GAT_layer_S`: Input dimension 64, output dimension 32
  - `GAT_layer_ST`: Input dimension 32, output dimension 16

- Graph Pooling Layers:
  - `pool_T`: Keep ratio 0.64, input dimension 32, dropout 0.3
  - `pool_S`: Keep ratio 0.81, input dimension 32, dropout 0.3
  - `pool_ST`: Keep ratio 0.64, input dimension 16, dropout 0.3

- Projection Layers:
  - `proj_T`: Projects from 14 to 12 dimensions
  - `proj_S`: Projects from 23 to 12 dimensions
  - `proj_ST`: Projects from 16 to 1 dimension
  - `out_layer`: Final classification layer (7 to 2 dimensions)

Sources: [models/RawNetGatSpoofST.py:281-323]()

## Training and Optimization

The model is typically trained with the following optimization configuration:

| Parameter | Value |
|-----------|-------|
| Optimizer | Adam |
| Base learning rate | 0.0001 |
| Minimum learning rate | 0.000005 |
| Beta values | [0.9, 0.999] |
| Weight decay | 0.0001 |
| Scheduler | Cosine |
| Batch size | 24 |
| Loss function | Categorical Cross-Entropy (CCE) |

Sources: [config/RawGATST_baseline.conf:18-26](), [config/RawGATST_baseline.conf:6-7]()

## Relationship to Other Models

The RawNetGatSpoofST model builds upon concepts from RawNet2Spoof (see [RawNet2Spoof Model](#3.2)) but incorporates graph attention networks for both temporal and spectral processing. While the AASIST model (see [AASIST Model](#3.1)) also uses graph attention, RawNetGatSpoofST employs a different architecture for processing and combining the spectral and temporal features.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [download_dataset.py](download_dataset.py)

</details>



This page provides comprehensive instructions for setting up and using the AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) system. It covers installation, data preparation, and basic usage for training and evaluating models. For detailed information about the model architectures, see [Model Architectures](#3), and for advanced usage options, refer to [Advanced Usage](#5).

## Prerequisites and System Requirements

Before starting with AASIST, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (recommended) |
| GPU | NVIDIA GPU with CUDA support (16GB+ VRAM recommended for AASIST) |
| GPU Driver | NVIDIA driver (418.67 or newer) |
| Python | 3.6 or newer |

The developers used the following environment for their experiments:
- Docker image: `pytorch:1.6.0-cuda10.1-cudnn7-runtime`
- GPU: NVIDIA Tesla V100 (16GB required for AASIST with batch size 24)

Sources: [README.md:11-16]()

## Installation Process

The following diagram illustrates the installation and setup process:

```mermaid
flowchart TB
    Start["Start Setup"] --> Clone["Clone Repository\ngit clone https://github.com/clovaai/aasist"]
    Clone --> InstallDeps["Install Dependencies\npip install -r requirements.txt"]
    InstallDeps --> DataPrep["Prepare Dataset"]
    DataPrep --> Ready["Ready to Use"]

    subgraph "Dataset Preparation"
        AutoDownload["Automatic Download\npython download_dataset.py"] --> Unzip["Unzip LA.zip"]
        ManualDownload["Manual Download\nfrom datashare.ed.ac.uk"] --> UnzipManual["Unzip LA.zip"]
        ConfigPath["Set Dataset Path\nin Configuration File"]
    end

    DataPrep --> AutoDownload
    DataPrep --> ManualDownload
    Unzip --> ConfigPath
    UnzipManual --> ConfigPath
```

To install AASIST:

1. Clone the repository:
   ```
   git clone https://github.com/clovaai/aasist
   cd aasist
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

Sources: [README.md:6-10]()

## Data Preparation

AASIST uses the ASVspoof 2019 logical access dataset for training, validation, and evaluation. You can prepare the dataset in two ways:

### Automatic Download

Run the provided download script:
```
python ./download_dataset.py
```

This script downloads the dataset using curl and automatically unzips it.

Sources: [README.md:17-21](), [download_dataset.py:9-13]()

### Manual Download

1. Download the `LA.zip` file from the official ASVspoof 2019 dataset page: https://datashare.ed.ac.uk/handle/10283/3336
2. Unzip the file in your preferred location
3. Update the dataset path in your configuration file

Sources: [README.md:22-25]()

## Dataset Structure

After downloading and extracting, your dataset directory should have the following structure:

```mermaid
graph TD
    LA["LA (root folder)"] --> ASVspoof2019_LA_dev["ASVspoof2019_LA_dev"]
    LA --> ASVspoof2019_LA_eval["ASVspoof2019_LA_eval"]
    LA --> ASVspoof2019_LA_train["ASVspoof2019_LA_train"]
    LA --> ASVspoof2019_LA_asv_protocols["ASVspoof2019_LA_asv_protocols"]
    LA --> ASVspoof2019_LA_cm_protocols["ASVspoof2019_LA_cm_protocols"]
    
    ASVspoof2019_LA_dev --> DevFlac["flac files"]
    ASVspoof2019_LA_eval --> EvalFlac["flac files"]
    ASVspoof2019_LA_train --> TrainFlac["flac files"]
    
    ASVspoof2019_LA_cm_protocols --> DevProtocol["ASVspoof2019.LA.cm.dev.trl.txt"]
    ASVspoof2019_LA_cm_protocols --> EvalProtocol["ASVspoof2019.LA.cm.eval.trl.txt"]
    ASVspoof2019_LA_cm_protocols --> TrainProtocol["ASVspoof2019.LA.cm.train.trn.txt"]
```

## Basic Usage

### Configuration System

All parameters for training and evaluation are managed through configuration files located in the `config` directory. The configuration files specify model architecture, hyperparameters, dataset paths, and other settings.

### Training Models

The following diagram illustrates the training process:

```mermaid
sequenceDiagram
    participant User
    participant main.py as "main.py"
    participant config as "Configuration File"
    participant data as "data_utils.py"
    participant model as "Model Class"
    
    User->>main.py: python main.py --config path/to/config
    main.py->>config: Load configuration
    main.py->>data: Initialize dataset
    data->>main.py: Return DataLoaders
    main.py->>model: Initialize model architecture
    
    loop Training Loop
        main.py->>model: Forward pass
        model->>main.py: Return outputs
        main.py->>main.py: Calculate loss
        main.py->>model: Backward pass
        main.py->>main.py: Log metrics
        main.py->>main.py: Validate on dev set
        main.py->>main.py: Save checkpoint
    end
    
    main.py->>main.py: Save final model
    main.py->>User: Display final metrics
```

#### Training AASIST

To train the AASIST model:

```
python main.py --config ./config/AASIST.conf
```

For the lighter AASIST-L version:

```
python main.py --config ./config/AASIST-L.conf
```

Sources: [README.md:27-37]()

#### Training Baseline Models

The repository also supports training baseline models:

1. RawNet2:
   ```
   python main.py --config ./config/RawNet2_baseline.conf
   ```

2. RawGAT-ST:
   ```
   python main.py --config ./config/RawGATST_baseline.conf
   ```

Sources: [README.md:39-51]()

### Evaluating Pre-trained Models

The repository provides pre-trained versions of AASIST and AASIST-L models. To evaluate them:

For AASIST (expected performance: EER 0.83%, min t-DCF 0.0275):
```
python main.py --eval --config ./config/AASIST.conf
```

For AASIST-L (expected performance: EER 0.99%, min t-DCF 0.0309, with 85,306 parameters):
```
python main.py --eval --config ./config/AASIST-L.conf
```

Sources: [README.md:53-66]()

### Training and Evaluation Workflow

```mermaid
graph TD
    subgraph "Code Components"
        main["main.py"] -- "Loads" --> config["config/*.conf"]
        main -- "Uses" --> dataUtils["data_utils.py"]
        main -- "Initializes" --> model["Model Class"]
        main -- "Uses" --> eval["evaluation.py"]
    end
    
    subgraph "Data Flow"
        Dataset[(ASVspoof 2019\nDataset)] -- "Loaded by" --> dataUtils
        dataUtils -- "Returns\nDataLoaders" --> main
        main -- "Trains" --> model
        model -- "Generates\nScores" --> eval
        eval -- "Calculates\nMetrics" --> Results["Performance\nMetrics"]
    end
    
    subgraph "Command Flow"
        StartCmd["python main.py\n--config path/to/config"] --> main
        EvalCmd["python main.py\n--eval --config path/to/config"] --> main
    end
    
    StartCmd -- "Triggers" --> Training["Training Mode"]
    EvalCmd -- "Triggers" --> Evaluation["Evaluation Mode"]
    Training -- "Produces" --> SavedModel["Saved Model\n.pth file"]
    SavedModel -- "Used in" --> Evaluation
    Evaluation -- "Produces" --> Results
```

Sources: [README.md:27-66]()

## Creating Custom Models

You can develop and train custom models within the AASIST framework by following these steps:

1. Define your model in a new Python file:
   - The model should be a class named `Model`
   - Place the file in the root directory

2. Create a configuration file by modifying an existing one:
   - Set `architecture` parameter to the filename of your model (without the .py extension)
   - Define any needed hyperparameters in the `model_config` section

3. Train your model:
   ```
   python main.py --config path/to/your/config
   ```

Here's the relationship between config files and model components:

```mermaid
graph TD
    subgraph "Config Files"
        AASIST_conf["AASIST.conf"]
        AASISTL_conf["AASIST-L.conf"]
        RawNet2_conf["RawNet2_baseline.conf"]
        RawGAT_conf["RawGATST_baseline.conf"]
        Custom_conf["YourModel.conf"]
    end
    
    subgraph "Model Files"
        AASIST["AASIST.py"]
        RawNet2["RawNet2Spoof.py"]
        RawGAT["RawNetGatSpoofST.py"]
        Custom["YourModel.py"]
    end
    
    AASIST_conf -- "architecture: AASIST" --> AASIST
    AASISTL_conf -- "architecture: AASIST" --> AASIST
    RawNet2_conf -- "architecture: RawNet2Spoof" --> RawNet2
    RawGAT_conf -- "architecture: RawNetGatSpoofST" --> RawGAT
    Custom_conf -- "architecture: YourModel" --> Custom
    
    CustomModel["Your Custom Model"] -- "1. Define" --> Custom
    CustomConfig["Your Custom Config"] -- "2. Define" --> Custom_conf
    RunCommand["3. Run python main.py\n--config YourModel.conf"] --> main.py
    
    main.py -- "Loads" --> Custom_conf
    main.py -- "Initializes" --> Custom
```

Sources: [README.md:69-80]()

## Troubleshooting and Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Not enough GPU memory | Reduce batch size in configuration file |
| Dataset not found | Verify dataset path in configuration file |
| Training fails to converge | Check learning rate and optimizer settings |
| CUDA out of memory | Use AASIST-L which has fewer parameters |

For further information about model architectures and how they work, see [Model Architectures](#3). For advanced customization options and detailed parameter explanations, see [Advanced Usage](#5) and [Configuration Files](#5.2).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [download_dataset.py](download_dataset.py)

</details>



This page provides a comprehensive guide for installing and setting up the AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) system. It covers environment requirements, dependency installation, dataset preparation, and system configuration. For information on how to use the system after installation, refer to [Basic Usage](#4.2).

## System Requirements

### Hardware Requirements

Based on the recommended environment for training the AASIST model:

- GPU: 1 NVIDIA Tesla V100 or equivalent
- GPU Memory: At least 16GB for training AASIST using a batch size of 24
- GPU Driver: 418.67 or compatible

### Software Requirements

- Python 3.x
- CUDA 10.1 and cuDNN 7 for GPU acceleration
- Docker (optional, for containerized setup)

Sources: [README.md:12-16]()

## Installation Process

### Environment Setup Workflow

The following diagram illustrates the overall installation workflow for the AASIST system:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Dataset"]
    C --> D["Configure System"]
    D --> E["Verify Installation"]
    
    subgraph "Commands"
        B2["pip install -r requirements.txt"]
        C2["python ./download_dataset.py"]
        D2["Edit configuration files"]
        E2["python main.py --eval --config ./config/AASIST.conf"]
    end
    
    B --> B2
    C --> C2
    D --> D2
    E --> E2
```

Sources: [README.md:5-16]()

### Clone the Repository

First, clone the AASIST repository from GitHub:

```bash
git clone https://github.com/clovaai/aasist.git
cd aasist
```

### Install Dependencies

Install the required dependencies using pip and the provided requirements.txt file:

```bash
pip install -r requirements.txt
```

Sources: [README.md:8-10]()

### Docker Setup (Optional)

If you prefer to use Docker, you can use the PyTorch image as specified in the documentation:

```bash
docker pull pytorch/pytorch:1.6.0-cuda10.1-cudnn7-runtime
docker run -it --gpus all pytorch/pytorch:1.6.0-cuda10.1-cudnn7-runtime
```

Inside the container, you can clone the repository and install dependencies as described above.

Sources: [README.md:12-13]()

## Dataset Preparation

The AASIST system uses the ASVspoof 2019 logical access dataset for training, validation, and evaluation. There are two methods to prepare this dataset:

### Data Processing Pipeline

The following diagram illustrates how the dataset is downloaded, extracted, and prepared for use:

```mermaid
flowchart LR
    A["download_dataset.py"] --> B["curl -o ./LA.zip"]
    B --> C["unzip LA.zip"]
    C --> D["LA Directory Structure"]
    D --> E["Update dataset_path in configuration"]
    E --> F["Dataset ready for use"]
    
    subgraph "LA Directory Structure"
        D1["LA/"]
        D1 --- D2["ASVspoof2019_LA_train/"]
        D1 --- D3["ASVspoof2019_LA_dev/"]
        D1 --- D4["ASVspoof2019_LA_eval/"]
        D1 --- D5["ASVspoof2019_LA_cm_protocols/"]
    end
```

Sources: [download_dataset.py:9-13](), [README.md:17-25]()

### Automated Download

Use the provided script to download and extract the dataset:

```bash
python ./download_dataset.py
```

This script uses curl to download the LA.zip file and then unzips it in the current directory.

Sources: [README.md:19-21](), [download_dataset.py:9-13]()

### Manual Download

Alternatively, you can manually download and prepare the dataset:

1. Download `LA.zip` from the ASVspoof 2019 dataset page: https://datashare.ed.ac.uk/handle/10283/3336
2. Extract the ZIP file to create the `LA` directory
3. Set your dataset directory in the configuration file

Sources: [README.md:22-25]()

## Configuration Setup

The AASIST system uses configuration files to specify model architectures, training parameters, and evaluation settings. 

### System Components and Configuration

The following diagram shows the main components involved in the configuration setup:

```mermaid
graph TD
    subgraph "Repository Structure"
        main["main.py"] --> models["Models"]
        main --> configs["Configuration Files"]
        main --> data["data_utils.py"]
        
        subgraph "models"
            aasist["AASIST.py"]
            rawnet["RawNet2Spoof.py"]
            rawgat["RawNetGatSpoofST.py"]
        end
        
        subgraph "configs"
            conf1["AASIST.conf"]
            conf2["AASIST-L.conf"]
            conf3["RawNet2_baseline.conf"]
            conf4["RawGATST_baseline.conf"]
        end
    end
    
    conf1 --> aasist
    conf2 --> aasist
    conf3 --> rawnet
    conf4 --> rawgat
    
    dataset["ASVspoof 2019 Dataset (LA/)"] --> data
    
    configs -.-> dataset["Update dataset_path parameter"]
```

Sources: [README.md:26-51]()

### Available Configurations

The following configuration files are provided:

| Configuration File | Description | Model |
|--------------------|-------------|-------|
| `AASIST.conf` | Configuration for the standard AASIST model | AASIST |
| `AASIST-L.conf` | Configuration for the lightweight AASIST model (85,306 parameters) | AASIST (lightweight) |
| `RawNet2_baseline.conf` | Configuration for the RawNet2 baseline model | RawNet2Spoof |
| `RawGATST_baseline.conf` | Configuration for the RawGAT-ST baseline model | RawNetGatSpoofST |

Make sure to update the dataset path in your chosen configuration file to point to the location where you extracted the ASVspoof 2019 dataset.

Sources: [README.md:30-51]()

## Verifying Installation

To verify that your installation and setup were successful, you can run an evaluation using the pre-trained AASIST model:

```bash
python main.py --eval --config ./config/AASIST.conf
```

If the setup is correct, you should see evaluation results including:
- Equal Error Rate (EER): 0.83%
- minimum t-DCF: 0.0275

For AASIST-L, you can run:

```bash
python main.py --eval --config ./config/AASIST-L.conf
```

Expected results:
- EER: 0.99%
- min t-DCF: 0.0309

Sources: [README.md:53-66]()

## Troubleshooting

### Common Issues

#### Dataset Download Fails

If the automated dataset download fails:
- Check your internet connection
- Try the manual download approach
- Ensure you have sufficient disk space (the LA.zip file is approximately 4GB)

#### CUDA/GPU Issues

If you encounter GPU-related errors, verify that:
- Your GPU driver is compatible (version 418.67 or higher recommended)
- CUDA 10.1 and cuDNN 7 are properly installed
- Your GPU has sufficient memory (at least 16GB for AASIST with batch size 24)

#### Configuration File Errors

If you encounter errors related to configuration files, ensure that:
- All paths in the configuration file are correctly set
- The dataset path points to the extracted LA directory
- The configuration file format is valid

Sources: [README.md:12-16](), [README.md:22-25]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides a comprehensive guide to the basic usage of the AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) system. It covers essential operations including training models, evaluating performance, and working with different model architectures. For installation and environment setup, see [Installation and Setup](#4.1).

## Command-Line Interface

The AASIST system is primarily controlled through the `main.py` script, which handles training, validation, and evaluation. All operations are configured using command-line arguments and configuration files.

### Main Script Parameters

| Parameter | Description | Required | Default |
|-----------|-------------|----------|---------|
| `--config` | Path to configuration file | Yes | N/A |
| `--output_dir` | Directory for saving results | No | `./exp_result` |
| `--seed` | Random seed for reproducibility | No | 1234 |
| `--eval` | Flag to run evaluation only | No | False |
| `--comment` | Comment to describe the saved model | No | None |
| `--eval_model_weights` | Path to model weights for evaluation | No | None |

Sources: [main.py:361-391]()

### Command-Line Usage Diagram

```mermaid
flowchart LR
    User(("User")) --> Command["Command Line"]
    
    Command --> TrainMode["Training Mode\npython main.py --config CONFIG_PATH"]
    Command --> EvalMode["Evaluation Mode\npython main.py --eval --config CONFIG_PATH"]

    subgraph Outputs
        TrainMode --> ModelWeights["Model Weights\n./exp_result/{MODEL_TAG}/weights/"]
        TrainMode --> TrainLogs["Training Logs\n./exp_result/{MODEL_TAG}/metric_log.txt"]
        TrainMode --> TensorboardLogs["Tensorboard Logs\n./exp_result/{MODEL_TAG}/"]
        
        EvalMode --> EERScore["EER Score\n./exp_result/{MODEL_TAG}/t-DCF_EER.txt"]
        EvalMode --> CMScores["CM Scores\n./exp_result/{MODEL_TAG}/cm_score.txt"]
    end
```

Sources: [main.py:34-83](), [README.md:28-66]()

## Training Models

AASIST provides several model architectures and configurations for training anti-spoofing systems.

### Basic Training Commands

To train a model, use `main.py` with the appropriate configuration file:

```bash
# Train AASIST model
python main.py --config ./config/AASIST.conf

# Train AASIST-L (lighter version)
python main.py --config ./config/AASIST-L.conf

# Train RawNet2 baseline
python main.py --config ./config/RawNet2_baseline.conf

# Train RawGAT-ST baseline
python main.py --config ./config/RawGATST_baseline.conf
```

Sources: [README.md:28-51]()

### Training Workflow

The training process follows this sequence:

1. The configuration file is loaded and parsed
2. Model architecture is initialized
3. Dataloaders are created for training, development, and evaluation sets
4. The model is trained for a specified number of epochs
5. After each epoch, performance is evaluated on the development set
6. When improvement is detected, the model is saved and optionally evaluated on the evaluation set
7. Upon completion, the best model is saved and final evaluation is performed

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant DataUtils as "data_utils.py"
    participant Model as "Model Architecture"
    participant Evaluation as "evaluation.py"
    
    User->>Main: python main.py --config FILE.conf
    Main->>Main: Parse configuration
    Main->>DataUtils: Load dataset
    DataUtils->>Main: Return dataloaders
    Main->>Model: Initialize model
    
    loop For each epoch
        Main->>Model: Train one epoch
        Model->>Main: Return training loss
        Main->>Main: Validate on dev set
        
        alt If dev performance improves
            Main->>Main: Save model weights
            opt If eval_all_best=True
                Main->>Main: Evaluate on eval set
                Main->>Evaluation: Calculate metrics
                Evaluation->>Main: Return EER and t-DCF
                Main->>Main: Log best performance
            end
        end
    end
    
    Main->>Main: Final evaluation
    Main->>Evaluation: Calculate final metrics
    Evaluation->>Main: Return EER and t-DCF
    Main->>User: Display final results
```

Sources: [main.py:130-209]()

### Understanding Training Outputs

During and after training, the system generates several output files:

1. **Checkpoints**: Saved model weights (.pth files) in the `weights` subdirectory
2. **Metric logs**: Text file tracking performance metrics
3. **Tensorboard logs**: Real-time visualizations of training progress
4. **Evaluation scores**: Performance metrics for the final model

The model tag (directory name) follows this pattern:
```
{TRACK}_{CONFIG_NAME}_ep{NUM_EPOCHS}_bs{BATCH_SIZE}_{COMMENT}
```

Sources: [main.py:67-79](), [main.py:193-208]()

## Evaluating Models

AASIST provides pre-trained models and tools for evaluating model performance.

### Evaluation Command

To evaluate a model:

```bash
# Evaluate AASIST
python main.py --eval --config ./config/AASIST.conf

# Evaluate AASIST-L
python main.py --eval --config ./config/AASIST-L.conf
```

Sources: [README.md:53-66]()

### Evaluation Workflow

```mermaid
flowchart TD
    Start["Start Evaluation"] --> LoadConfig["Load Configuration"]
    LoadConfig --> LoadModel["Load Pre-trained Model"]
    LoadModel --> LoadData["Load Evaluation Data"]
    LoadData --> GenerateScores["Generate CM Scores"]
    GenerateScores --> CalculateMetrics["Calculate EER and t-DCF"]
    CalculateMetrics --> SaveResults["Save Results"]
    
    subgraph OutputFiles["Output Files"]
        CMScores["CM Scores\n(eval_output)"]
        MetricsFile["t-DCF_EER.txt"]
    end
    
    SaveResults --> OutputFiles
```

Sources: [main.py:93-110](), [main.py:291-318]()

### Understanding Evaluation Metrics

AASIST uses two primary metrics for performance evaluation:

1. **Equal Error Rate (EER)**: The point where false acceptance rate equals false rejection rate
2. **tandem Detection Cost Function (t-DCF)**: A metric that considers both countermeasure performance and automatic speaker verification (ASV) performance

Lower values for both metrics indicate better performance. The AASIST paper reports:
- AASIST: EER = 0.83%, min t-DCF = 0.0275
- AASIST-L: EER = 0.99%, min t-DCF = 0.0309

Sources: [README.md:56-66]()

## Working with Different Model Architectures

AASIST provides several model architectures with different characteristics. The choice of architecture depends on your specific requirements for performance and computational efficiency.

### Model Comparison

| Model | Description | Parameters | Reported EER | min t-DCF |
|-------|-------------|------------|--------------|-----------|
| AASIST | Main architecture with integrated spectro-temporal GAT | ~394K | 0.83% | 0.0275 |
| AASIST-L | Lightweight version | ~85K | 0.99% | 0.0309 |
| RawNet2 | Baseline using residual blocks and GRU | ~26M | 1.06% | 0.0350 |
| RawGAT-ST | Baseline using separate spectral and temporal GAT | ~297K | 0.96% | 0.0320 |

Sources: [README.md:30-51](), [README.md:56-66]()

### Model Selection Diagram

```mermaid
flowchart TD
    Start["Select Model Architecture"] --> Criteria{{"Selection Criteria"}}
    
    Criteria -->|"High Performance\nMore Parameters"| AASIST["AASIST\n./config/AASIST.conf"]
    Criteria -->|"Resource Constrained\nFewer Parameters"| AASISTL["AASIST-L\n./config/AASIST-L.conf"]
    Criteria -->|"Baseline Comparison\nNo Graph Attention"| RawNet2["RawNet2\n./config/RawNet2_baseline.conf"]
    Criteria -->|"Baseline Comparison\nWith Graph Attention"| RawGAT["RawGAT-ST\n./config/RawGATST_baseline.conf"]
    
    AASIST --> TrainCommand1["python main.py --config ./config/AASIST.conf"]
    AASISTL --> TrainCommand2["python main.py --config ./config/AASIST-L.conf"]
    RawNet2 --> TrainCommand3["python main.py --config ./config/RawNet2_baseline.conf"]
    RawGAT --> TrainCommand4["python main.py --config ./config/RawGATST_baseline.conf"]
```

Sources: [README.md:30-51](), [main.py:212-220]()

## Configuration System

The AASIST system uses JSON configuration files to control model architecture, training parameters, and evaluation settings.

### Configuration File Structure

Each configuration file contains three main sections:

1. `model_config`: Model architecture parameters
2. `optim_config`: Optimization and training parameters
3. Other top-level parameters: Dataset paths, output names, etc.

### Key Configuration Parameters

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| **Top-level** | `database_path` | Path to ASVspoof 2019 dataset |
| | `track` | Dataset track (LA, PA, DF) |
| | `num_epochs` | Number of training epochs |
| | `batch_size` | Batch size for training |
| | `model_path` | Path to pre-trained model (for evaluation) |
| | `eval_output` | Name of evaluation score file |
| | `asv_score_path` | Path to ASV scores for t-DCF calculation |
| | `eval_all_best` | Whether to evaluate all best models |
| **model_config** | `architecture` | Model architecture file name |
| | (model-specific parameters) | Parameters specific to each model architecture |
| **optim_config** | `optimizer` | Optimizer type (adam, sgd) |
| | `scheduler` | Learning rate scheduler |
| | `lr` | Learning rate |
| | `weight_decay` | Weight decay parameter |

```mermaid
flowchart LR
    Config["Configuration File\n(JSON format)"] --> TopLevel["Top-level Parameters"]
    Config --> ModelConfig["model_config"]
    Config --> OptimConfig["optim_config"]
    
    TopLevel --> DataPaths["Dataset Paths\nand Basic Settings"]
    ModelConfig --> ArchParams["Architecture\nParameters"]
    OptimConfig --> TrainingParams["Training\nParameters"]
    
    ArchParams --> ModelArch["Model Architecture\nImplementation"]
    TrainingParams --> Optimizer["Optimizer and\nScheduler"]
    
    ModelArch --> Model["Instantiated\nModel"]
    Optimizer --> TrainingLoop["Training\nLoop"]
    DataPaths --> DataLoader["Data\nLoaders"]
    
    Model --> TrainingLoop
    DataLoader --> TrainingLoop
```

Sources: [main.py:39-49](), [main.py:112-114]()

## Developing Custom Models

AASIST allows you to develop and train custom models by following these steps:

1. Define your custom model class in a Python file within the `models/` directory
   - The class must be named `Model`
   - It should accept a model_config parameter

2. Create a configuration file for your model
   - Define architecture as the filename of your model (without .py extension)
   - Add any custom parameters needed by your model

3. Train your model using the standard command:
   ```bash
   python main.py --config ./config/YOUR_CUSTOM_CONFIG.conf
   ```

Sources: [README.md:69-80](), [main.py:214-216]()

## Advanced Use Cases

For more advanced usage and customization options, please refer to [Advanced Usage](#5) and [Customizing Models](#5.1).

Sources: [README.md:69-80]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide covers advanced techniques and customization options for the AASIST audio anti-spoofing system. It provides detailed instructions on creating custom models, working with configuration files, and leveraging advanced training and evaluation features. For basic usage information, see [Basic Usage](#4.2).

## 1. Custom Model Creation

The AASIST framework supports the development of custom model architectures while leveraging the existing training and evaluation pipeline.

### Custom Model Development Process

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Step1["Create Model Class"] --> Step2["Define Architecture"]
        Step2 --> Step3["Create Config File"]
        Step3 --> Step4["Set 'architecture' Parameter"]
        Step4 --> Step5["Run Training"]
    end
    
    subgraph "Code Integration"
        ModelFile["models/your_model.py"] --- Step1
        ConfigFile["config/your_model.conf"] --- Step3
        MainFunc["get_model() function"] --- Step5
    end
```

### Creating a Custom Model

To implement a custom model:

1. Create a new Python file in the `models/` directory
2. Define a class named `Model` that takes a model configuration dictionary as input
3. Implement the required methods:
   - `__init__`: Initialize model components
   - `forward`: Define the forward pass (must return intermediate representation and final output)

Your model must follow this structure:

```
class Model(nn.Module):
    def __init__(self, model_config):
        super(Model, self).__init__()
        # Initialize model components based on model_config
        
    def forward(self, x, Freq_aug=False):
        # Process input x
        # Return intermediate representation and final output
        return hidden_representation, output
```

The model is loaded dynamically at runtime through the `get_model()` function in `main.py`. This function imports the module specified in the `architecture` parameter of your configuration file.

Sources: [main.py:212-220](), [README.md:69-80]()

## 2. Configuration System

AASIST uses JSON configuration files to control model architecture, training parameters, and evaluation settings.

### Configuration File Structure

```mermaid
flowchart TD
    subgraph "Configuration Components"
        ConfigFile["Configuration File (.conf)"] --> ModelConfig["model_config"]
        ConfigFile --> OptimConfig["optim_config"]
        ConfigFile --> GenConfig["General Parameters"]
        
        ModelConfig --> Architecture["architecture: model filename"]
        ModelConfig --> ModelParams["Model-specific parameters"]
        
        OptimConfig --> Optimizer["optimizer: adam/sgd"]
        OptimConfig --> LR["lr: learning rate"]
        OptimConfig --> Scheduler["scheduler: type"]
        
        GenConfig --> Track["track: LA/PA/DF"]
        GenConfig --> BatchSize["batch_size: int"]
        GenConfig --> Epochs["num_epochs: int"]
        GenConfig --> FreqAug["freq_aug: True/False"]
    end
    
    ConfigProcessing["main.py: config loading"] --- ConfigFile
```

### Available Configuration Parameters

#### General Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `track` | ASVspoof track (LA, PA, DF) | `"LA"` |
| `batch_size` | Training batch size | `32` |
| `num_epochs` | Number of training epochs | `100` |
| `freq_aug` | Enable frequency augmentation | `"True"` |
| `eval_all_best` | Evaluate on eval set when best dev model is found | `"True"` |
| `database_path` | Path to ASVspoof dataset | `"./data"` |
| `asv_score_path` | Path to ASV scores for t-DCF calculation | `"ASVspoof2019_LA_asv_scores/ASVspoof2019.LA.asv.eval.gi.trl.scores.txt"` |
| `eval_output` | Output file for evaluation scores | `"cm_score.txt"` |
| `model_path` | Path to pre-trained model (for evaluation) | `"./models/weights/best.pth"` |

#### Model Configuration

Parameters in `model_config` are architecture-specific. The only required parameter is `architecture`, which specifies the model file name (without the .py extension).

#### Optimizer Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `optimizer` | Optimizer type | `"adam"` |
| `lr` | Learning rate | `0.0001` |
| `scheduler` | Learning rate scheduler | `"cosine"` |
| `weight_decay` | Weight decay for regularization | `0.0001` |
| `amsgrad` | Use AMSGrad variant (for Adam) | `false` |

Sources: [main.py:39-49]()

## 3. Advanced Training Techniques

### Frequency Augmentation

AASIST supports frequency augmentation during training by setting `freq_aug` to `"True"` in the configuration file. This is passed to the model's forward function.

Example config setting:
```json
{
  "freq_aug": "True"
}
```

### Stochastic Weight Averaging (SWA)

The system implements Stochastic Weight Averaging to improve generalization performance. When a new best model is found during training, it is saved for SWA:

```mermaid
flowchart LR
    Training["Training Loop"] --> ValidateModel["Validate Model"]
    ValidateModel --> CheckBest["Check if Best Model"]
    CheckBest -->|"Yes"| SaveModel["Save Model Checkpoint"]
    SaveModel --> UpdateSWA["Add to SWA: optimizer_swa.update_swa()"]
    
    subgraph "Final Model"
        EndTraining["End of Training"] --> ApplySWA["Apply SWA: optimizer_swa.swap_swa_sgd()"]
        ApplySWA --> UpdateBN["Update BatchNorm: optimizer_swa.bn_update()"]
        UpdateBN --> FinalEval["Final Evaluation"]
    end
```

### Custom Loss Function

AASIST uses a weighted cross-entropy loss function with weights `[0.1, 0.9]` to handle the class imbalance between bonafide and spoofed samples:

```python
weight = torch.FloatTensor([0.1, 0.9]).to(device)
criterion = nn.CrossEntropyLoss(weight=weight)
```

Sources: [main.py:173-179](), [main.py:185-187](), [main.py:335-336]()

## 4. Advanced Evaluation Options

### Evaluation Only Mode

To evaluate a pre-trained model without training:

```bash
python main.py --eval --config ./config/your_model.conf
```

The model path is specified in the configuration file under the `model_path` parameter.

### Custom Evaluation Output

You can customize the evaluation output file by modifying the `eval_output` parameter in your configuration file.

### Performance Metrics

The system calculates two key metrics:
- Equal Error Rate (EER): The rate at which false acceptance equals false rejection
- Tandem Detection Cost Function (t-DCF): A metric that considers both ASV and spoofing countermeasure performance

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        ModelOutput["Model Output Scores"] --> ScoreFile["Score File (.txt)"]
        ASVScores["ASV Scores"] --> Calculator["calculate_tDCF_EER()"]
        ScoreFile --> Calculator
        Calculator --> Metrics["EER & min t-DCF"]
    end
```

Sources: [main.py:94-110](), [main.py:291-318]()

## 5. Multi-Model Experimentation

AASIST supports experimentation with multiple model architectures:

| Model | Description | Config File |
|-------|-------------|-------------|
| AASIST | Integrated Spectro-Temporal Graph Attention Network | `AASIST.conf` |
| AASIST-L | Lightweight version of AASIST | `AASIST-L.conf` |
| RawNet2 | End-to-end anti-spoofing model | `RawNet2_baseline.conf` |
| RawGAT-ST | Graph attention-based model | `RawGATST_baseline.conf` |

To organize multiple experiments, you can use the `--comment` argument to add descriptive tags to your experiment folders:

```bash
python main.py --config ./config/AASIST.conf --comment experiment1
```

This creates an output directory with the format: `{track}_{config}_{epochs}_{batch_size}_{comment}`

Sources: [README.md:30-51](), [main.py:67-73]()

## 6. Extending the System

### Custom Datasets

To use custom datasets, you can modify the `get_loader()` function in `main.py` or create your own dataset class by extending the existing dataset classes:

- `Dataset_ASVspoof2019_train` for training data
- `Dataset_ASVspoof2019_devNeval` for development and evaluation data

### Custom Evaluation Metrics

For custom evaluation metrics, you can modify the `calculate_tDCF_EER()` function in `evaluation.py` or add your own evaluation function.

### Experiment Reproducibility

To ensure reproducible experiments, use the `--seed` argument:

```bash
python main.py --config ./config/AASIST.conf --seed 1234
```

This sets the random seed for Python, NumPy, and PyTorch to ensure consistent results.

Sources: [main.py:223-288](), [main.py:375-378]()

## 7. Tensorboard Integration

The system automatically logs metrics to Tensorboard for visualization:

```mermaid
flowchart LR
    subgraph "Logging Process"
        Training["Training Loop"] --> LogLoss["Log Loss"]
        Validation["Validation"] --> LogEER["Log EER"]
        Validation --> LogTDCF["Log t-DCF"]
    end
    
    subgraph "Visualization"
        LogLoss --> Tensorboard["Tensorboard Writer"]
        LogEER --> Tensorboard
        LogTDCF --> Tensorboard
    end
```

To view the logs:
```bash
tensorboard --logdir=./exp_result
```

Sources: [main.py:76](), [main.py:143-145](), [main.py:180-181]()

---

# Page: Customizing Models

# Customizing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [models/AASIST.py](models/AASIST.py)

</details>



This document provides a detailed explanation of how to create and integrate custom model architectures in the AASIST audio anti-spoofing system. It covers the model interface requirements, configuration setup, and integration process. For information about configuring existing models, see [Configuration Files](#5.2).

## Model Interface Requirements

All custom models in the AASIST framework must follow a standardized interface to ensure compatibility with the training and evaluation pipeline. The framework dynamically loads model architectures at runtime based on configuration settings.

### Key Requirements

1. Models must be implemented as a Python class named `Model` within a Python file in the `models/` directory
2. The model class must implement:
   - An `__init__` method that accepts a configuration dictionary
   - A `forward` method that returns both feature representations and classification outputs
3. The forward method must handle an optional `Freq_aug` parameter for frequency augmentation

```mermaid
classDiagram
    class Model {
        +__init__(d_args: dict)
        +forward(x: Tensor, Freq_aug: bool) Tuple[Tensor, Tensor]
    }
    
    class CustomModel {
        +__init__(d_args: dict)
        +forward(x: Tensor, Freq_aug: bool) Tuple[Tensor, Tensor]
    }
    
    Model <|-- CustomModel
```

Sources: [main.py:212-220](), [models/AASIST.py:469-607]()

## Model Loading Mechanism

The AASIST framework uses a dynamic model loading mechanism to instantiate models based on the configuration file. Understanding this mechanism is essential for creating custom models.

```mermaid
flowchart TD
    A["Configuration File"] --> B["model_config"]
    B --> C["architecture parameter"]
    C --> D["get_model() function"]
    D --> E["import_module('models.{architecture}')" ]
    E --> F["getattr(module, 'Model')"]
    F --> G["_model(model_config)"]
    G --> H["model.to(device)"]
```

Sources: [main.py:212-220](), [main.py:39-41]()

The framework uses Python's `import_module` to dynamically import the module specified in the configuration file's `architecture` parameter. It then gets the `Model` class from that module and instantiates it with the provided configuration.

## Creating a Custom Model

To create a custom model, follow these steps:

1. Create a new Python file in the `models/` directory
2. Implement a class named `Model` with the required interface
3. Create a configuration file for your model
4. Run the training/evaluation process with your configuration

### Model Class Requirements

Your model must implement the following interface:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Config as Configuration File
    participant ModelLoader as get_model()
    participant CustomModel as Your Custom Model
    
    Main->>Config: Load configuration
    Main->>ModelLoader: Pass model_config
    ModelLoader->>CustomModel: Instantiate Model class
    CustomModel->>CustomModel: __init__(model_config)
    Main->>CustomModel: forward(x, Freq_aug=False)
    CustomModel->>Main: Return (last_hidden, output)
```

Sources: [main.py:86-87](), [main.py:212-220](), [models/AASIST.py:528-607]()

### Implementation Template

Your custom model should follow this basic structure:

1. Constructor that initializes model components based on configuration
2. Forward method that processes input and returns both features and classification output

The model input is raw audio waveforms, and the output should be a tuple of:
- `last_hidden`: Feature representation (used for analysis)
- `output`: Classification scores (typically a tensor of shape [batch_size, 2])

## Configuration Setup

Each custom model requires a configuration file that specifies its architecture and hyperparameters.

### Configuration File Structure

The configuration file should be a JSON file with the following structure:

| Section | Purpose | Required Parameters |
|---------|---------|---------------------|
| `track` | Dataset track | "LA", "PA", or "DF" |
| `database_path` | Path to dataset | Valid filesystem path |
| `asv_score_path` | Path to ASV scores | Relative path |
| `model_path` | Path to pretrained model (optional) | Valid filesystem path |
| `batch_size` | Training batch size | Integer |
| `num_epochs` | Number of training epochs | Integer |
| `eval_output` | Output file for evaluation | Filename |
| `model_config` | Model-specific configuration | At minimum, "architecture" |
| `optim_config` | Optimization parameters | Optimizer type, learning rate, etc. |

Sources: [main.py:39-46](), [README.md:69-80]()

### Model Configuration

The `model_config` section must include:

- `architecture`: Filename of your model (without `.py` extension)
- Any model-specific hyperparameters your model requires

```mermaid
graph TD
    subgraph "Configuration File"
        A["track: LA"]
        B["database_path: /path/to/data"]
        C["batch_size: 32"]
        D["num_epochs: 100"]
        
        subgraph "model_config"
            E["architecture: YourModelName"]
            F["custom_param1: value1"]
            G["custom_param2: value2"]
        end
        
        subgraph "optim_config"
            H["optimizer: adam"]
            I["lr: 0.0001"]
            J["scheduler: cosine"]
        end
    end
```

Sources: [README.md:74-78](), [main.py:39-45]()

## Example Implementation

Let's walk through a simplified example of creating a custom model.

### Directory Structure

```
/
├── models/
│   ├── AASIST.py         # Existing model
│   ├── RawNet2Spoof.py   # Existing model
│   └── MyCustomModel.py  # Your custom model
├── config/
│   ├── AASIST.conf
│   └── MyCustomModel.conf  # Your configuration
└── main.py
```

### Custom Model Class Structure

Your custom model should follow a similar structure to the existing models, but with your own architecture design:

1. Define necessary layers in the constructor
2. Implement the forward pass
3. Return both feature representation and classification output

### Model Integration Process

To train and evaluate your custom model:

```mermaid
flowchart LR
    A["Create model file\nmodels/MyCustomModel.py"] --> B["Create config file\nconfig/MyCustomModel.conf"]
    B --> C["Run training\npython main.py --config ./config/MyCustomModel.conf"]
    C --> D["Evaluate model\npython main.py --eval --config ./config/MyCustomModel.conf"]
```

Sources: [README.md:69-80](), [main.py:93-109]()

## Best Practices

When creating custom models, consider the following best practices:

1. **Maintain the interface**: Ensure your model returns both the feature representation and the classification output
2. **Parameter efficiency**: Monitor the number of parameters (printed during initialization)
3. **Use existing components**: Consider reusing components from existing models
4. **Handle frequency augmentation**: Implement proper handling of the `Freq_aug` parameter
5. **Configuration flexibility**: Design your model to be configurable through the `model_config` dictionary

## Debugging Custom Models

Common issues when implementing custom models include:

1. Class naming issues (must be named `Model`)
2. Interface mismatch in the forward method
3. Missing required configuration parameters
4. Incorrect tensor shapes or types

You can verify your model works by checking:
- Parameter count is printed during initialization
- Training loss decreases over time
- Evaluation metrics (EER, t-DCF) are reasonable

Sources: [main.py:212-220](), [main.py:93-109]()

## Relationship to Other Components

Custom models interact with several other components in the AASIST framework:

```mermaid
graph TD
    subgraph "Training Pipeline"
        A["DataLoader"] --> B["Model"]
        B --> C["Loss Calculation"]
        C --> D["Optimizer"]
        D --> B
    end
    
    subgraph "Evaluation Pipeline"
        E["DataLoader"] --> F["Model"]
        F --> G["Score Generation"]
        G --> H["EER/t-DCF Calculation"]
    end
    
    subgraph "Components"
        I["Custom Model File"]
        J["Configuration File"]
        K["main.py"]
        L["evaluation.py"]
    end
    
    I --> B
    I --> F
    J --> K
    K --> L
```

Sources: [main.py:130-175](), [main.py:290-317]()

## Conclusion

Creating custom models in the AASIST framework involves implementing a Python class with a specific interface and creating a corresponding configuration file. By following the steps outlined in this document, you can develop and test your own model architectures while leveraging the existing training and evaluation pipeline.

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/AASIST-L.conf](config/AASIST-L.conf)
- [config/AASIST.conf](config/AASIST.conf)
- [config/RawGATST_baseline.conf](config/RawGATST_baseline.conf)
- [config/RawNet2_baseline.conf](config/RawNet2_baseline.conf)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the configuration files used in the AASIST system. Configuration files allow users to specify model architecture parameters, training settings, and evaluation options without modifying the source code. These files are central to the AASIST system's flexibility, enabling experimentation with different model architectures and hyperparameters while maintaining a consistent workflow.

For information about customizing model architectures beyond configuration files, see [Customizing Models](#5.1).

## Configuration File Overview

Configuration files in the AASIST system are structured JSON documents that define all parameters needed for model training and evaluation. Each model architecture has its own dedicated configuration file that specifies its unique parameters along with common training and evaluation settings.

```mermaid
graph TD
    subgraph "Configuration Files"
        AASIST_conf["AASIST.conf"]
        AASISTL_conf["AASIST-L.conf"]
        RawNet2_conf["RawNet2_baseline.conf"]
        RawGAT_conf["RawGATST_baseline.conf"]
    end
    
    subgraph "Configuration Sections"
        gen["General Settings"]
        train["Training Settings"]
        model["Model Configuration"]
        optim["Optimization Configuration"]
    end
    
    AASIST_conf --> gen
    AASIST_conf --> train
    AASIST_conf --> model
    AASIST_conf --> optim
    
    AASISTL_conf --> gen
    AASISTL_conf --> train
    AASISTL_conf --> model
    AASISTL_conf --> optim
    
    RawNet2_conf --> gen
    RawNet2_conf --> train
    RawNet2_conf --> model
    RawNet2_conf --> optim
    
    RawGAT_conf --> gen
    RawGAT_conf --> train
    RawGAT_conf --> model
    RawGAT_conf --> optim
```

**Diagram: Configuration File Structure**

Sources: [config/AASIST.conf:1-31](), [config/AASIST-L.conf:1-31](), [config/RawGATST_baseline.conf:1-27](), [config/RawNet2_baseline.conf:1-35]()

## Configuration Usage Flow

The following diagram illustrates how configuration files are used within the AASIST system workflow:

```mermaid
sequenceDiagram
    participant User
    participant main as "main.py"
    participant Config as "Configuration File"
    participant Model as "Model Architecture"
    participant Training as "Training Process"
    participant Evaluation as "Evaluation Process"

    User->>main: Specify config file
    main->>Config: Load configuration
    Config->>main: Return parameters
    
    main->>Model: Initialize with model_config
    Model->>main: Return initialized model
    
    main->>Training: Configure with batch_size, num_epochs, etc.
    Training->>main: Execute training
    
    main->>Evaluation: Configure with eval_output, etc.
    Evaluation->>main: Execute evaluation
    main->>User: Return results
```

**Diagram: Configuration Usage Flow**

Sources: [config/AASIST.conf:5-12](), [config/AASIST-L.conf:5-12](), [config/RawGATST_baseline.conf:5-11](), [config/RawNet2_baseline.conf:5-13]()

## Configuration Parameters

### General Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `database_path` | Path to the ASVspoof database | `"./LA/"` |
| `asv_score_path` | Path to ASV score file used in evaluation | `"ASVspoof2019_LA_asv_scores/ASVspoof2019.LA.asv.eval.gi.trl.scores.txt"` |
| `model_path` | Path where model weights will be saved | `"./models/weights/AASIST.pth"` |
| `track` | Specifies which track of ASVspoof to use (LA or PA) | `"LA"` |
| `eval_output` | Filename for evaluation results | `"eval_scores_using_best_dev_model.txt"` |

Sources: [config/AASIST.conf:2-4,8-10](), [config/AASIST-L.conf:2-4,8-10](), [config/RawGATST_baseline.conf:2-4,8-9](), [config/RawNet2_baseline.conf:2-4,10-11]()

### Training Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `batch_size` | Number of samples per batch | `24` or `32` |
| `num_epochs` | Total number of training epochs | `100` |
| `loss` | Loss function to use | `"CCE"` (Categorical Cross-Entropy) |
| `eval_all_best` | Whether to evaluate using the best model | `"True"` |
| `cudnn_deterministic_toggle` | Enable deterministic behavior | `"True"` |
| `cudnn_benchmark_toggle` | Enable benchmark mode | `"False"` |

Sources: [config/AASIST.conf:5-7,9-12](), [config/AASIST-L.conf:5-7,9-12](), [config/RawGATST_baseline.conf:5-7,9-11](), [config/RawNet2_baseline.conf:5-9,11-13]()

### Model Configuration

The `model_config` section defines architecture-specific parameters. Common parameters across models include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `architecture` | Model architecture to use | `"AASIST"`, `"RawNet2Spoof"`, or `"RawNetGatSpoofST"` |
| `nb_samp` | Number of samples in the input audio | `64600` |
| `first_conv` | Number of filters in the first convolutional layer | `128` or `1024` |
| `filts` | Filter configurations for convolutional layers | `[70, [1, 32], [32, 32], [32, 64], [64, 64]]` |

Sources: [config/AASIST.conf:13-21](), [config/AASIST-L.conf:13-21](), [config/RawGATST_baseline.conf:12-16](), [config/RawNet2_baseline.conf:14-24]()

#### Architecture-Specific Parameters

##### AASIST and AASIST-L Models

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `gat_dims` | Graph attention network dimensions | `[64, 32]` |
| `pool_ratios` | Pooling ratios for graph layers | `[0.5, 0.7, 0.5, 0.5]` |
| `temperatures` | Temperature parameters for attention mechanisms | `[2.0, 2.0, 100.0, 100.0]` |

Sources: [config/AASIST.conf:18-20](), [config/AASIST-L.conf:18-20]()

##### RawNet2Spoof Model

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `in_channels` | Number of input channels | `1` |
| `blocks` | Number of blocks in each layer | `[2, 4]` |
| `nb_fc_node` | Number of nodes in fully connected layer | `1024` |
| `gru_node` | Number of GRU units | `1024` |
| `nb_gru_layer` | Number of GRU layers | `3` |
| `nb_classes` | Number of output classes | `2` |

Sources: [config/RawNet2_baseline.conf:18-24]()

### Optimization Configuration

The `optim_config` section defines parameters for the optimization process:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `optimizer` | Optimization algorithm | `"adam"` |
| `amsgrad` | Whether to use AMSGrad variant | `"False"` |
| `base_lr` | Initial learning rate | `0.0001` |
| `lr_min` | Minimum learning rate | `0.000005` |
| `betas` | Beta parameters for Adam | `[0.9, 0.999]` |
| `weight_decay` | Weight decay (L2 penalty) | `0.0001` |
| `scheduler` | Learning rate scheduler type | `"cosine"` |

Sources: [config/AASIST.conf:22-30](), [config/AASIST-L.conf:22-30](), [config/RawGATST_baseline.conf:18-26](), [config/RawNet2_baseline.conf:26-34]()

## Configuration and Model Relationship

The following diagram illustrates how configuration parameters map to different components of the model architectures:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        architecture["architecture"]
        nb_samp["nb_samp"]
        first_conv["first_conv"]
        filts["filts"]
        gat_dims["gat_dims"]
        pool_ratios["pool_ratios"]
        temps["temperatures"]
        blocks["blocks"]
        gru_params["gru_node, nb_gru_layer"]
    end
    
    subgraph "Model Components"
        input["Input Audio Processing"]
        sinc["Sinc Convolution Layer"]
        conv_layers["Convolutional Layers"]
        gat["Graph Attention Networks"]
        pooling["Pooling Layers"]
        attention["Attention Mechanisms"]
        gru["GRU Layers"]
        output["Output Layer"]
    end
    
    architecture --> input
    nb_samp --> input
    first_conv --> sinc
    filts --> conv_layers
    gat_dims --> gat
    pool_ratios --> pooling
    temps --> attention
    blocks --> conv_layers
    gru_params --> gru
    
    input --> sinc
    sinc --> conv_layers
    conv_layers --> gat
    gat --> pooling
    pooling --> attention
    attention --> gru
    gru --> output
```

**Diagram: Configuration to Model Component Mapping**

Sources: [config/AASIST.conf:13-21](), [config/AASIST-L.conf:13-21](), [config/RawGATST_baseline.conf:12-16](), [config/RawNet2_baseline.conf:14-24]()

## Model-Specific Configuration Files

### AASIST Configuration

The AASIST configuration defines a graph attention-based model that processes both spectral and temporal features:

```mermaid
graph TD
    subgraph "AASIST Configuration"
        architecture["architecture: AASIST"]
        nb_samp["nb_samp: 64600"]
        first_conv["first_conv: 128"]
        filts["filts: [70, [1, 32], [32, 32], [32, 64], [64, 64]]"]
        gat_dims["gat_dims: [64, 32]"]
        pool_ratios["pool_ratios: [0.5, 0.7, 0.5, 0.5]"]
        temps["temperatures: [2.0, 2.0, 100.0, 100.0]"]
    end
    
    subgraph "AASIST Model"
        input["Raw Audio Input"]
        sinc["Sinc Convolution"]
        encoder["Feature Encoder"]
        spec["Spectral Features"]
        temp["Temporal Features"]
        gat_s["Spectral GAT"]
        gat_t["Temporal GAT"]
        hetero["Heterogeneous GAT"]
        output["Classification Output"]
    end
    
    architecture --> input
    nb_samp --> input
    first_conv --> sinc
    filts --> encoder
    gat_dims --> gat_s
    gat_dims --> gat_t
    gat_dims --> hetero
    pool_ratios --> gat_s
    pool_ratios --> gat_t
    temps --> gat_s
    temps --> gat_t
    
    input --> sinc
    sinc --> encoder
    encoder --> spec
    encoder --> temp
    spec --> gat_s
    temp --> gat_t
    gat_s --> hetero
    gat_t --> hetero
    hetero --> output
```

**Diagram: AASIST Configuration to Model Mapping**

Sources: [config/AASIST.conf:13-21]()

### RawNet2Spoof Configuration

The RawNet2Spoof configuration defines a model with residual blocks and GRU layers:

```mermaid
graph TD
    subgraph "RawNet2Spoof Configuration"
        architecture["architecture: RawNet2Spoof"]
        nb_samp["nb_samp: 64600"]
        first_conv["first_conv: 1024"]
        in_channels["in_channels: 1"]
        filts["filts: [20, [20, 20], [20, 128], [128, 128]]"]
        blocks["blocks: [2, 4]"]
        nb_fc_node["nb_fc_node: 1024"]
        gru_node["gru_node: 1024"]
        nb_gru_layer["nb_gru_layer: 3"]
        nb_classes["nb_classes: 2"]
    end
    
    subgraph "RawNet2Spoof Model"
        input["Raw Audio Input"]
        sinc["Sinc Convolution"]
        res_blocks["Residual Blocks"]
        attention["Attention Layer"]
        gru["GRU Layers"]
        fc["Fully Connected Layer"]
        output["Classification Output"]
    end
    
    architecture --> input
    nb_samp --> input
    first_conv --> sinc
    in_channels --> input
    filts --> res_blocks
    blocks --> res_blocks
    gru_node --> gru
    nb_gru_layer --> gru
    nb_fc_node --> fc
    nb_classes --> output
    
    input --> sinc
    sinc --> res_blocks
    res_blocks --> attention
    attention --> gru
    gru --> fc
    fc --> output
```

**Diagram: RawNet2Spoof Configuration to Model Mapping**

Sources: [config/RawNet2_baseline.conf:14-24]()

## Customizing Configurations

When customizing configuration files for your own experiments, consider the following guidelines:

1. **General Settings**: Adjust `database_path` and `model_path` to point to your own data and output locations.

2. **Training Settings**: Modify `batch_size` and `num_epochs` based on your available computing resources and desired training duration.

3. **Model Configuration**: 
   - When modifying architecture-specific parameters, ensure compatibility with the selected architecture.
   - The `nb_samp` parameter should match the expected audio sample length in your dataset.
   - For AASIST models, the `filts` and `gat_dims` parameters need to be consistent in dimensions.

4. **Optimization Configuration**: 
   - Adjust `base_lr` if you encounter training instability.
   - Consider using `weight_decay` to prevent overfitting.

## Configuration File Templates

All configuration files follow this general structure:

```json
{
    "database_path": "./path/to/database/",
    "asv_score_path": "path/to/asv/scores.txt",
    "model_path": "./path/to/save/model.pth",
    "batch_size": 24,
    "num_epochs": 100,
    "loss": "CCE",
    "track": "LA",
    "eval_all_best": "True",
    "eval_output": "output_file.txt",
    "cudnn_deterministic_toggle": "True",
    "cudnn_benchmark_toggle": "False",
    "model_config": {
        "architecture": "ModelArchitecture",
        // Architecture-specific parameters
    },
    "optim_config": {
        "optimizer": "adam",
        "base_lr": 0.0001,
        // Other optimization parameters
    }
}
```

Sources: [config/AASIST.conf:1-31](), [config/AASIST-L.conf:1-31](), [config/RawGATST_baseline.conf:1-27](), [config/RawNet2_baseline.conf:1-35]()

---

# Page: Evaluation Methodology

# Evaluation Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation.py](evaluation.py)

</details>



## Purpose and Scope

This document describes the methodology used to evaluate audio anti-spoofing models in the AASIST framework. It covers the evaluation metrics, datasets, procedures, and interpretation of results. The evaluation methodology follows standards established in the ASVspoof 2019 challenge for detecting spoofed speech.

For detailed benchmark results of the provided model architectures, see [Benchmark Results](#6.2).

## Evaluation Dataset

AASIST models are evaluated using the ASVspoof 2019 Logical Access (LA) dataset, which contains:
- Bona fide (genuine human) speech recordings
- Spoofed speech generated using various Text-to-Speech (TTS) and Voice Conversion (VC) techniques
- Attack types labeled from A07 to A19, representing different spoofing algorithms

The evaluation partition of the dataset is used for final performance assessment after model training and development are complete.

Sources: [README.md:17-21]()

## Evaluation Metrics

The AASIST framework employs two primary metrics for evaluating anti-spoofing performance:

### Equal Error Rate (EER)

Equal Error Rate represents the operating point where the false acceptance rate (FAR) equals the false rejection rate (FRR). In the context of anti-spoofing:
- False acceptance: System incorrectly accepts a spoofed audio as genuine
- False rejection: System incorrectly rejects a genuine audio as spoofed

Lower EER values indicate better discrimination between genuine and spoofed audio. The EER is typically reported as a percentage.

### Tandem Detection Cost Function (t-DCF)

The t-DCF is a more comprehensive metric designed specifically for evaluating spoofing countermeasures in the context of speaker verification systems. It evaluates the performance of a cascaded system where the countermeasure (CM) acts as a gate before automatic speaker verification (ASV):

```
Speech waveform → [CM] → [ASV] → decision
```

The minimum t-DCF (min t-DCF) represents the optimal operating point of the system and is the primary metric for comparing different models. Lower min t-DCF values indicate better performance.

## Evaluation Process

The evaluation flow in AASIST follows a structured process:

### Evaluation Process Flow

```mermaid
graph TD
    AudioSample["Raw Audio Sample"] --> Model["Anti-spoofing Model"]
    Model --> CMScores["CM Scores"]
    CMScores --> calculate_tDCF_EER["calculate_tDCF_EER Function"]
    ASVScores["ASV System Scores"] --> calculate_tDCF_EER
    calculate_tDCF_EER --> EER["Equal Error Rate"]
    calculate_tDCF_EER --> mintDCF["min t-DCF"]
    EER --> Results["Performance Metrics"]
    mintDCF --> Results
```

Sources: [evaluation.py:7-108]()

## EER Calculation

The EER calculation in AASIST is implemented in the `compute_eer` function, which:

1. Takes bona fide and spoof scores as input
2. Computes the detection error tradeoff curve using `compute_det_curve`
3. Finds the threshold where FAR≈FRR
4. Returns the error rate at this threshold

```mermaid
graph LR
    BonafideScores["Bona fide Scores"] --> compute_det_curve["compute_det_curve Function"]
    SpoofScores["Spoof Scores"] --> compute_det_curve
    compute_det_curve --> FRR["False Rejection Rates"]
    compute_det_curve --> FAR["False Acceptance Rates"]
    compute_det_curve --> Thresholds["Score Thresholds"]
    FRR --> compute_eer["compute_eer Function"]
    FAR --> compute_eer
    Thresholds --> compute_eer
    compute_eer --> EER["Equal Error Rate"]
    compute_eer --> EERThreshold["EER Threshold"]
```

Sources: [evaluation.py:154-160](), [evaluation.py:126-151]()

## t-DCF Calculation

The t-DCF calculation is implemented in the `compute_tDCF` function and requires multiple parameters:

```mermaid
graph TD
    BonafideScores["Bona fide CM Scores"] --> compute_tDCF["compute_tDCF Function"]
    SpoofScores["Spoof CM Scores"] --> compute_tDCF
    Pfa_asv["ASV False Accept Rate"] --> compute_tDCF
    Pmiss_asv["ASV Miss Rate"] --> compute_tDCF
    Pmiss_spoof_asv["ASV Spoof Miss Rate"] --> compute_tDCF
    CostModel["Cost Model Parameters"] --> compute_tDCF
    compute_tDCF --> tDCF_curve["t-DCF Curve"]
    compute_tDCF --> CM_thresholds["CM Thresholds"]
    tDCF_curve --> FindMinimum["Find Minimum t-DCF"]
    FindMinimum --> min_tDCF["min t-DCF"]
```

The cost model parameters used in the t-DCF calculation include:
- Prior probabilities: target (0.9405), non-target (0.0095), and spoof (0.05)
- Cost parameters for different error types in both CM and ASV systems

Sources: [evaluation.py:163-335](), [evaluation.py:20-31]()

## Attack-specific Evaluation

The AASIST evaluation provides a breakdown of performance against each attack type (A07-A19). This is implemented in the `calculate_tDCF_EER` function:

```mermaid
graph TD
    CMData["CM Scores & Keys"] --> SeparateScores["Separate Bona fide & Spoof Scores"]
    SeparateScores --> BonaCM["Bona fide CM Scores"]
    SeparateScores --> SpoofCM["Spoof CM Scores"]
    CMSources["CM Sources"] --> FilterByAttack["Filter Scores by Attack Type"]
    SpoofCM --> FilterByAttack
    FilterByAttack --> A07["A07 Scores"]
    FilterByAttack --> A08["A08 Scores"]
    FilterByAttack --> Dots["..."]
    FilterByAttack --> A19["A19 Scores"]
    BonaCM --> compute_eer1["compute_eer for A07"]
    A07 --> compute_eer1
    BonaCM --> compute_eer2["compute_eer for A08"]
    A08 --> compute_eer2
    BonaCM --> compute_eerDots["..."]
    Dots --> compute_eerDots
    BonaCM --> compute_eer13["compute_eer for A19"]
    A19 --> compute_eer13
    compute_eer1 --> eer_cm_breakdown["EER Breakdown by Attack Type"]
    compute_eer2 --> eer_cm_breakdown
    compute_eerDots --> eer_cm_breakdown
    compute_eer13 --> eer_cm_breakdown
```

This breakdown helps identify which types of spoofing attacks are more challenging for the system to detect.

Sources: [evaluation.py:60-71](), [evaluation.py:100-105]()

## Running Evaluation

To evaluate a model, use the main script with the `--eval` flag:

```
python main.py --eval --config ./config/AASIST.conf
```

The evaluation process:
1. Loads the pre-trained model specified in the configuration file
2. Processes the evaluation dataset to generate CM scores
3. Calculates EER and min t-DCF using `calculate_tDCF_EER`
4. Outputs the results to console and a text file

Sources: [README.md:56-66]()

## Output Format

The evaluation outputs the following metrics to a text file:

1. CM system EER (percentage)
2. Minimum t-DCF value
3. Attack-specific EER breakdown for each attack type (A07-A19)

Example output format:

```
CM SYSTEM
    EER             = 0.830000000 % (Equal error rate for countermeasure)

TANDEM
    min-tDCF        = 0.027500000

BREAKDOWN CM SYSTEM
    EER A07         = 0.000000000 % (Equal error rate for A07
    EER A08         = 0.380000000 % (Equal error rate for A08
    ...
    EER A19         = 1.240000000 % (Equal error rate for A19
```

The function that generates this output is `calculate_tDCF_EER`, which writes the results to a file and displays them.

Sources: [evaluation.py:91-106]()

## Cost Model Parameters

The t-DCF calculation uses a fixed cost model with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Pspoof | 0.05 | Prior probability of a spoofing attack |
| Ptar | 0.9405 | Prior probability of target speaker |
| Pnon | 0.0095 | Prior probability of nontarget speaker |
| Cmiss | 1 | Cost of falsely rejecting target speaker |
| Cfa | 10 | Cost of falsely accepting nontarget/spoof |

These parameters define the operating context for the anti-spoofing system and influence the t-DCF calculation.

Sources: [evaluation.py:19-31]()

## Benchmark Results

Performance of the provided pre-trained models:

| Model | EER (%) | min t-DCF | Parameters |
|-------|---------|-----------|------------|
| AASIST | 0.83 | 0.0275 | Not specified |
| AASIST-L | 0.99 | 0.0309 | 85,306 |

These results represent state-of-the-art performance on the ASVspoof 2019 LA evaluation set.

Sources: [README.md:57-66]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation.py](evaluation.py)

</details>



## Purpose and Scope

This document explains the performance metrics used to evaluate the audio anti-spoofing capabilities of the AASIST system. It details the primary evaluation metrics—Equal Error Rate (EER) and tandem Detection Cost Function (t-DCF)—including their calculation, interpretation, and implementation in the codebase. These metrics are essential for benchmarking the system's effectiveness in distinguishing between bonafide and spoofed audio signals.

For the benchmark results achieved by the different model architectures, see [Benchmark Results](#6.2).

## Performance Metric Overview

The AASIST system uses two primary metrics to evaluate countermeasure (CM) performance:

1. **Equal Error Rate (EER)**: Measures the detection performance where false acceptance and false rejection rates are equal
2. **tandem Detection Cost Function (t-DCF)**: Evaluates the practical performance of the countermeasure when used as a gate to an Automatic Speaker Verification (ASV) system

```mermaid
flowchart TD
    subgraph "Performance Evaluation Pipeline"
        CMModel["Countermeasure Model"]
        ASVSystem["ASV System Scores"]
        
        CMModel -->|"Forward Pass"| CMScores["CM Scores"]
        CMScores --> calculate_tDCF_EER
        ASVSystem --> calculate_tDCF_EER["calculate_tDCF_EER()"]
        
        calculate_tDCF_EER -->|"compute_eer()"| EER["Equal Error Rate (EER)"]
        calculate_tDCF_EER -->|"compute_tDCF()"| tDCF["min t-DCF"]
        calculate_tDCF_EER --> AttackBreakdown["Attack-specific EERs"]
    end
```

Sources: [evaluation.py:7-108]()

## Equal Error Rate (EER)

### Definition and Calculation

Equal Error Rate (EER) is the point where the false acceptance rate (FAR) and false rejection rate (FRR) are equal. A lower EER indicates better discrimination ability between bonafide and spoofed audio.

```mermaid
flowchart TD
    subgraph "EER Calculation Process"
        BonafideScores["Bonafide CM Scores"] --> compute_det_curve["compute_det_curve()"]
        SpoofScores["Spoof CM Scores"] --> compute_det_curve
        
        compute_det_curve --> FRR["False Rejection Rates (FRR)"]
        compute_det_curve --> FAR["False Acceptance Rates (FAR)"]
        compute_det_curve --> Thresholds["Score Thresholds"]
        
        FRR --> compute_eer["compute_eer()"]
        FAR --> compute_eer
        Thresholds --> compute_eer
        
        compute_eer --> EERValue["EER Value"]
        compute_eer --> EERThreshold["Corresponding Threshold"]
    end
```

EER is calculated by:
1. Computing detection error trade-off curves (DET curves)
2. Finding the point where false rejection rate equals false acceptance rate
3. Returning both the EER value and the corresponding threshold

The implementation uses `compute_det_curve()` to generate the error rates across thresholds, then identifies the threshold where FAR ≈ FRR.

Sources: [evaluation.py:126-160]()

## tandem Detection Cost Function (t-DCF)

### Definition and Purpose

The tandem Detection Cost Function (t-DCF) evaluates the practical utility of a countermeasure when used in tandem with an Automatic Speaker Verification (ASV) system in a cascaded manner:

```mermaid
flowchart LR
    Audio["Speech Waveform"] --> CM["Countermeasure (CM)"]
    CM -->|"Pass"| ASV["ASV System"]
    CM -->|"Reject"| Block["Blocked"]
    ASV --> Decision["Final Decision"]
```

t-DCF accounts for:
- Prior probabilities of different user types (target, non-target, spoof)
- Costs associated with different error types
- Performance characteristics of both CM and ASV systems

### Cost Model Parameters

The t-DCF calculation uses a cost model with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Pspoof | Prior probability of a spoofing attack | 0.05 |
| Ptar | Prior probability of target speaker | 0.95 × 0.99 |
| Pnon | Prior probability of non-target speaker | 0.95 × 0.01 |
| Cmiss_asv | Cost of ASV falsely rejecting target | 1 |
| Cfa_asv | Cost of ASV falsely accepting non-target | 10 |
| Cmiss_cm | Cost of CM falsely rejecting target | 1 |
| Cfa_cm | Cost of CM falsely accepting spoof | 10 |

Sources: [evaluation.py:18-31]()

### Calculation Process

```mermaid
flowchart TD
    subgraph "t-DCF Calculation"
        BonafideScores["Bonafide CM Scores"] --> DetCurve["compute_det_curve()"]
        SpoofScores["Spoof CM Scores"] --> DetCurve
        
        DetCurve --> Pmiss_cm["Miss Rate of CM (Pmiss_cm)"]
        DetCurve --> Pfa_cm["False Alarm Rate of CM (Pfa_cm)"]
        
        ASVParams["ASV Parameters (Pfa_asv, Pmiss_asv, Pmiss_spoof_asv)"] --> CostWeights["Calculate Cost Weights"]
        CostModel["Cost Model Parameters"] --> CostWeights
        
        CostWeights --> C1["C1 = Cost Weight 1"]
        CostWeights --> C2["C2 = Cost Weight 2"]
        
        C1 --> tDCF_calc["tDCF = C1 × Pmiss_cm + C2 × Pfa_cm"]
        C2 --> tDCF_calc
        Pmiss_cm --> tDCF_calc
        Pfa_cm --> tDCF_calc
        
        tDCF_calc --> tDCF_norm["tDCF_norm = tDCF / min(C1,C2)"]
        tDCF_norm --> min_tDCF["Minimum t-DCF"]
    end
```

The calculation steps are:

1. Compute CM error rates (miss rate, false alarm rate) for various thresholds
2. Calculate cost weights C1 and C2 based on ASV performance and cost model parameters
3. Compute t-DCF for each threshold: `tDCF = C1 × Pmiss_cm + C2 × Pfa_cm`
4. Normalize t-DCF by dividing by min(C1, C2)
5. Find the minimum normalized t-DCF value

Sources: [evaluation.py:163-335]()

### Interpretation

- **Normalized t-DCF > 1**: The countermeasure is ineffective (system would perform better without it)
- **Normalized t-DCF = 1**: The countermeasure provides no benefit
- **Normalized t-DCF < 1**: The countermeasure improves overall system performance
- **Minimum t-DCF**: The optimal operating point for the countermeasure

Lower values indicate better performance, with 0 being the theoretical optimum.

## Evaluation Process

The system's evaluation process, implemented in `calculate_tDCF_EER()`, combines the calculation of both metrics:

```mermaid
flowchart TD
    subgraph "Evaluation Implementation"
        CMScoresFile["CM Scores File"] --> LoadCM["Load CM Scores"]
        ASVScoresFile["ASV Scores File"] --> LoadASV["Load ASV Scores"]
        
        LoadCM --> ExtractCMScores["Extract Bonafide/Spoof CM Scores"]
        LoadASV --> ExtractASVScores["Extract Target/Nontarget/Spoof ASV Scores"]
        
        ExtractCMScores --> ComputeEER["compute_eer()"]
        ComputeEER --> EER["EER Value"]
        
        ExtractASVScores --> ComputeASVErrors["obtain_asv_error_rates()"]
        ComputeASVErrors --> ASVErrorRates["ASV Error Rates"]
        
        ExtractCMScores --> ComputeTDCF["compute_tDCF()"]
        ASVErrorRates --> ComputeTDCF
        CostModelParams["Cost Model Parameters"] --> ComputeTDCF
        
        ComputeTDCF --> tDCFCurve["t-DCF Curve"]
        tDCFCurve --> FindMinTDCF["Find Minimum t-DCF"]
        FindMinTDCF --> MinTDCF["Minimum t-DCF Value"]
        
        ExtractCMScores --> AttackTypeBreakdown["Attack Type Breakdown Analysis"]
        AttackTypeBreakdown --> AttackSpecificEER["EER per Attack Type"]
    end
```

### Attack-Specific Analysis

The system can break down performance by attack type (A07-A19 in the ASVspoof 2019 dataset), calculating separate EER values for each attack category.

Sources: [evaluation.py:60-72]()

## Running Evaluation

To evaluate a model using these metrics:

```
python main.py --eval --config ./config/AASIST.conf
```

Output example:
```
CM SYSTEM
    EER          = 0.830000000 % (Equal error rate for countermeasure)

TANDEM
    min-tDCF     = 0.027500000
```

Sources: [README.md:56-66]()

## Implementation Details

The performance metrics implementation is contained in the `evaluation.py` file, with these key functions:

| Function | Purpose | 
|----------|---------|
| `calculate_tDCF_EER()` | Main evaluation function that calculates both EER and min t-DCF |
| `compute_eer()` | Calculates Equal Error Rate and corresponding threshold |
| `compute_det_curve()` | Computes detection error trade-off curve (false rejection and acceptance rates) |
| `compute_tDCF()` | Computes the tandem Detection Cost Function |
| `obtain_asv_error_rates()` | Calculates false alarm and miss rates for the ASV system |

Sources: [evaluation.py:7-335]()

---

# Page: Benchmark Results

# Benchmark Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation.py](evaluation.py)

</details>



This document provides a comprehensive summary of performance benchmarks for the audio anti-spoofing models implemented in the AASIST repository. It details evaluation results across different model architectures, enabling direct performance comparisons. For information about how the evaluation metrics are calculated, see [Performance Metrics](#6.1).

## Evaluation Methodology Overview

All models in the AASIST repository are evaluated using the ASVspoof 2019 Logical Access (LA) dataset, which contains various spoofing attacks created with different voice conversion and speech synthesis techniques. The evaluation process follows the standard ASVspoof challenge protocol and is implemented through the evaluation pipeline in the codebase.

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        EvalData["ASVspoof 2019\nEval Dataset"] --> Model["Model\n(AASIST/RawNet2/etc.)"]
        Model --> CMScores["CM Scores"]
        ASVScores["ASV Scores\n(Challenge Provided)"] --> Evaluation
        CMScores --> Evaluation["evaluation.py\ncalculate_tDCF_EER()"]
        Evaluation --> EER["EER (%)"]
        Evaluation --> tDCF["min t-DCF"]
    end
```

Sources: [evaluation.py:7-108](), [README.md:17-21]()

## Performance Results

The table below summarizes the benchmark results for all model architectures available in the repository when evaluated on the ASVspoof 2019 LA evaluation set:

| Model | EER (%) | min t-DCF | Parameters | Notes |
|-------|---------|-----------|------------|-------|
| AASIST | 0.83% | 0.0275 | ~450K | Primary model with integrated spectro-temporal graph attention |
| AASIST-L | 0.99% | 0.0309 | 85,306 | Lightweight version with significantly fewer parameters |
| RawNet2 | N/A* | N/A* | ~26M | End-to-end anti-spoofing baseline model |
| RawGAT-ST | N/A* | N/A* | ~9M | Baseline with graph attention for spectro-temporal processing |

*Note: Exact benchmark values for RawNet2 and RawGAT-ST baselines are not explicitly provided in the repository, but implementations are available for comparison.

Sources: [README.md:53-66]()

### Attack Type Breakdown

The evaluation script provides a detailed breakdown of performance across different spoofing attack types (A07-A19) in the ASVspoof 2019 dataset. This breakdown helps identify which specific spoofing techniques are most challenging for each model architecture.

```mermaid
flowchart TD
    subgraph "Performance Analysis"
        Score["CM Scores from Model"] --> Breakdown["Attack Type Breakdown\nevaluation.py"]
        Breakdown --> A07["A07 EER"]
        Breakdown --> A08["A08 EER"]
        Breakdown --> A09["A09 EER"]
        Breakdown --> More["..."]
        Breakdown --> A19["A19 EER"]
    end
```

The breakdown analysis is performed in the evaluation script at [evaluation.py:60-71](), which parses CM scores by attack type and computes individual EER values for each attack category.

Sources: [evaluation.py:60-71]()

## Model Comparison and Analysis

The benchmark results reveal important performance characteristics and trade-offs among the different model architectures:

```mermaid
graph TD
    subgraph "Performance vs. Complexity"
        AASIST["AASIST\nEER: 0.83%\nParams: ~450K"]
        AASISTL["AASIST-L\nEER: 0.99%\nParams: 85K"]
        RawNet2["RawNet2\nParams: ~26M"]
        RawGAT["RawGAT-ST\nParams: ~9M"]
        
        AASIST --- AASISTL
        AASISTL --- RawGAT
        RawGAT --- RawNet2
        
        BestPerf["Best Performance"] --> AASIST
        SmallestSize["Smallest Model"] --> AASISTL
        LargestSize["Largest Model"] --> RawNet2
    end
```

Key observations:

1. **AASIST Performance**: The primary AASIST model achieves the best performance with an EER of 0.83% and min t-DCF of 0.0275.

2. **Parameter Efficiency**: AASIST achieves superior results with significantly fewer parameters (~450K) compared to traditional baseline models like RawNet2 (~26M).

3. **Lightweight Alternative**: AASIST-L offers a compelling alternative for resource-constrained environments with only 85,306 parameters while still maintaining competitive performance (EER of 0.99%).

4. **Graph Attention Impact**: The integration of spectro-temporal graph attention networks appears to contribute to AASIST's improved performance over baseline approaches.

Sources: [README.md:53-66]()

## Reproducing the Benchmarks

The repository provides pre-trained models and configuration files necessary to reproduce the reported benchmark results.

### Using Pre-trained Models

To evaluate the pre-trained AASIST model:
```
python main.py --eval --config ./config/AASIST.conf
```
Expected result: EER = 0.83%, min t-DCF = 0.0275

To evaluate the pre-trained AASIST-L model:
```
python main.py --eval --config ./config/AASIST-L.conf
```
Expected result: EER = 0.99%, min t-DCF = 0.0309

Sources: [README.md:56-66]()

### Training and Evaluating Models

```mermaid
flowchart TD
    Dataset["ASVspoof 2019 Dataset"] --> DataPrep["download_dataset.py"]
    DataPrep --> Training["Training Process\nmain.py --config CONFIG_FILE"]
    Training --> Evaluation["Evaluation\nmain.py --eval --config CONFIG_FILE"]
    Evaluation --> Results["Benchmark Results\nEER & min t-DCF"]
    
    subgraph "Configuration Files"
        AASIST["AASIST.conf"]
        AASISTL["AASIST-L.conf"]
        RawNet2["RawNet2_baseline.conf"]
        RawGAT["RawGATST_baseline.conf"]
    end
    
    AASIST --> Training
    AASISTL --> Training
    RawNet2 --> Training
    RawGAT --> Training
```

To train and evaluate other model architectures:

**RawNet2:**
```
python main.py --config ./config/RawNet2_baseline.conf
```

**RawGAT-ST:**
```
python main.py --config ./config/RawGATST_baseline.conf
```

The evaluation process uses the same methodology and metrics across all models, ensuring fair comparison of results.

Sources: [README.md:27-51](), [evaluation.py:7-108]()

## Hardware Requirements

The benchmark results were obtained using the following hardware environment:
- GPU: 1 NVIDIA Tesla V100 (with 16GB memory required for training AASIST with batch size 24)
- Base environment: Docker image `pytorch:1.6.0-cuda10.1-cudnn7-runtime`
- GPU driver: 418.67

Different hardware configurations may result in minor variations in performance metrics.

Sources: [README.md:11-15]()
<!-- source: DeepWiki mcp.deepwiki.com · repo clovaai/aasist · page 2 System Architecture · fetched 2026-12-09 -->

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


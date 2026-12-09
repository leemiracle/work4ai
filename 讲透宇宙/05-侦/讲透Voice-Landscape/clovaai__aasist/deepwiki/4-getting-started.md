<!-- source: DeepWiki mcp.deepwiki.com · repo clovaai/aasist · page 4 Getting Started · fetched 2026-12-09 -->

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


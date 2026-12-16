<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 5 Data Pipeline · fetched 2026-11-22 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README.md](dataset/README.md)
- [dataset/README_ja.md](dataset/README_ja.md)
- [dataset/README_zh.md](dataset/README_zh.md)

</details>



## Purpose and Scope

This document provides an overview of the data pipeline in the ProactiveAgent system, covering data collection, annotation, generation, and processing for training both the reward model and the proactive agent. It explains the flow of data from raw event collection to the creation of structured training datasets.

For information about using the trained models, see [Training and Evaluation](#4). For details on specific data collection components, see [Data Collection and Annotation](#5.1).

## Overview of the Data Pipeline

The ProactiveAgent data pipeline consists of three main components: data collection, data annotation, and dataset construction for model training. The pipeline transforms raw user activity data into structured datasets that can be used to train both the reward model (which evaluates the quality of suggested actions) and the proactive agent itself (which generates proactive suggestions based on user context).

```mermaid
flowchart TD
    subgraph "Data Collection"
        RC["Raw Collection"] --> RD["Raw Data (Event Traces)"]
    end
    
    subgraph "Data Annotation"
        RD --> AP["Annotation Platform"]
        AP --> AD["Annotated Data"]
    end
    
    subgraph "Dataset Construction"
        AD --> RM["Reward Model Dataset"]
        AD --> BS["Build Scenes"]
        BS --> GYM["Environment Gym"]
        GYM --> ED["Event Data"]
        ED --> PA["Proactive Agent Dataset"]
    end
    
    RM --> RMT["Reward Model Training"]
    PA --> PAT["Proactive Agent Training"]
```

Sources: [dataset/README.md:5-11](), [dataset/README.md:35-60](), [dataset/README.md:62-106]()

## Data Types

The ProactiveAgent system uses three main types of data:

| Data Type | Description | Purpose |
|-----------|-------------|---------|
| Test Data | Contains both generated and manually collected events for testing. Personal information is removed. | Used for the ProactiveBench evaluation framework |
| Reward Data | Consists of test data, training data, and LLaMA-Factory compatible data | Used to train and evaluate the reward model |
| Agent Data | Generated from simulated environments and scenarios | Used to train custom models for the Proactive Agent |

Sources: [dataset/README.md:5-11]()

## Data Annotation Process

The annotation process allows human annotators to review event traces and agent responses, selecting the responses they prefer or rejecting all if none are suitable.

```mermaid
sequenceDiagram
    participant TD as "Test Data"
    participant AP as "Annotation Platform"
    participant AN as "Annotator"
    participant AD as "Annotated Data"
    
    TD->>AP: Load event traces
    AP->>AN: Display event trace & agent responses
    AN->>AP: Select preferred responses or reject all
    AP->>AD: Save annotation with UUID
    AP->>AN: Load next unannotated trace
```

The annotation platform is a web-based tool running on localhost:7860 that assigns each annotator a UUID for identification. Annotators review event traces and corresponding agent responses, then check tasks they prefer or choose "Reject all" if no tasks are suitable.

To run the annotation process:

1. Copy test data to `./dataset/annotation/data`
2. Run the annotation script:
   ```bash
   python dataset/annotation/main.py
   ```
3. Access the platform at `http://localhost:7860`
4. Annotated results are saved to `./dataset/annotation/result`

Sources: [dataset/README.md:13-33]()

## Building the Reward Model Dataset

After annotation, the data is processed to create training and testing datasets for the reward model.

```mermaid
flowchart TD
    subgraph "Reward Model Dataset Construction"
        AD["Annotated Data"] --> CE["convert_annotations.py"]
        CE --> TD["test_data.jsonl"]
        CE --> TRD["train_data.jsonl"]
        TD --> BRT["build_reward_trainset.py"]
        TRD --> BRT
        BRT --> LF["LLaMA-Factory Compatible\nReward Model Training Data"]
    end
```

The process involves:

1. Extracting and filtering annotated data:
   ```bash
   cd dataset/annotation
   python convert_annotations.py
   ```
   This creates `test_data.jsonl` and `train_data.jsonl` in the `./dataset/reward_data` folder.

2. Building the trainset for the reward model:
   ```bash
   python build_reward_trainset.py
   ```
   This script requires configuration with your own LLM client settings:
   ```python
   client = openai.AsyncOpenAI(api_key="sk-xx", base_url="http://localhost:8000/v1/")
   model = "your_model_name"
   ```

3. The resulting dataset can be used with [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) to train the reward model.

Sources: [dataset/README.md:35-60]()

## Building the Proactive Agent Dataset

Creating the training dataset for the Proactive Agent involves scene generation, event simulation, and final dataset construction.

```mermaid
flowchart TD
    subgraph "Scene Generation"
        ST["seedtask.yaml"] --> BS["build_scenes.py"]
        BS --> NS["new_scenes.yaml"]
    end
    
    subgraph "Event Generation"
        NS --> RD["run_datagen.py"]
        RD --> ED["Generated Events (.jsonl)"]
    end
    
    subgraph "Dataset Construction"
        ED --> BA["build_agent_trainset.py"]
        BA --> AT["agent_trainset.jsonl"]
    end
```

### Scene Generation

Scenes define the simulated environments in which the Proactive Agent will operate. To build scenes:

```bash
python dataset/build_scenes.py --seedfile ./dataset/seedtask.yaml --savefile ./dataset/new_scenes.yaml
```

This generates a new scene file `new_scenes.yaml` and copies all scenes to the `dataset/agent_data` folder.

### Event Generation

Using the generated scenes, events are simulated through the Environment Gym:

```bash
python dataset/run_datagen.py --scene_file ./dataset/new_scenes.yaml
```

This produces event data in `.jsonl` format in the `./dataset/agent_data` folder.

### Training Data Construction

The final step creates the actual training dataset for the Proactive Agent:

```bash
python build_agent_trainset.py
```

This creates `agent_trainset.jsonl` in the `./dataset/agent_data` folder, which can be used to train custom models for the Proactive Agent.

Sources: [dataset/README.md:62-106]()

## Data Flow in Context

The following diagram shows how the data pipeline fits into the broader ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection and Annotation"
        RC["Raw Collection"] --> AP["Annotation Platform"]
        AP --> AD["Annotated Data"]
    end
    
    subgraph "Training Datasets"
        AD --> RM["Reward Model Dataset"]
        AD --> GYM["Environment Gym\nScene Generation"]
        GYM --> PA["Proactive Agent Dataset"]
    end
    
    subgraph "Model Training"
        RM --> RMT["Reward Model Training"]
        PA --> PAT["Proactive Agent Training"]
    end
    
    subgraph "Deployment"
        RMT --> RMD["Deployed Reward Model"]
        PAT --> PAD["Deployed Proactive Agent"]
        RMD --> ESV["Environment Sensing\nand Evaluation"]
        PAD --> ESV
        ESV --> UI["User Interaction"]
    end
```

This data pipeline enables the continuous improvement of the ProactiveAgent system by creating high-quality training data that reflects real-world usage scenarios and user preferences.

Sources: [dataset/README.md:5-106]()

## File Structure

The data pipeline utilizes the following key directories and files:

```
dataset/
├── annotation/
│   ├── data/         # Raw test data for annotation
│   ├── result/       # Annotated data results
│   ├── main.py       # Annotation platform server
│   └── convert_annotations.py  # Processes annotations
├── reward_data/
│   ├── test_data.jsonl         # Test data for reward model
│   ├── train_data.jsonl        # Training data for reward model
│   └── trainset_reward_llama.json  # LLaMA-Factory compatible data
├── agent_data/
│   ├── new_scenes.yaml          # Scene definitions
│   ├── [generated events].jsonl # Generated event data
│   └── agent_trainset.jsonl     # Final agent training dataset
├── build_scenes.py              # Script to build scenes
├── run_datagen.py               # Script to generate events
├── build_agent_trainset.py      # Script to build agent trainset
└── seedtask.yaml                # Seed tasks for scene generation
```

Sources: [dataset/README.md:13-106]()

---


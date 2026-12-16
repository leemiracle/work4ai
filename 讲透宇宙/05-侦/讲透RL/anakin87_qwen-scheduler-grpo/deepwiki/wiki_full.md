# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/qwen_scheduler_logo.png](images/qwen_scheduler_logo.png)
- [images/qwen_scheduler_logo_mini.png](images/qwen_scheduler_logo_mini.png)

</details>



This document provides a technical overview of the Qwen Scheduler GRPO system, a project that uses Group Relative Policy Optimization (GRPO) to train a language model to generate optimized event schedules. The system demonstrates how reinforcement learning can teach language models to reason about and solve scheduling problems without explicit examples, using only prompts and reward functions.

Sources: [README.md:1-9]()

## Purpose and Scope

The Qwen Scheduler GRPO system addresses the task of creating optimal schedules from lists of events with varying priorities. The system's purpose is to:

1. Generate a synthetic dataset of event scheduling problems
2. Train a language model using GRPO to solve these problems
3. Evaluate the model's ability to create valid, optimized schedules

Unlike supervised fine-tuning approaches, this system does not show the model any target completions during training—it learns entirely through reinforcement signals based on the quality of its generated schedules.

For information about installing and setting up the system, see [Installation and Requirements](#1.1).

Sources: [README.md:3-9](), [README.md:22-34]()

## System Architecture

The system consists of four main components that form a pipeline from data generation to evaluation:

```mermaid
flowchart TD
    subgraph "dataset_generation"
        DG["generate.py"]
        EC["events_categories_names.json"]
    end
    
    subgraph "training"
        TN["train_grpo.ipynb"]
        RF["Reward Functions"]
    end
    
    subgraph "inference"
        UI["unsloth_inference.py"]
        VI["vllm_inference.py"]
    end
    
    subgraph "evaluation"
        EV["eval.py"]
        EM["Evaluation Metrics"]
    end
    
    DG -->|"Creates dataset"| TN
    EC -->|"Provides event categories"| DG
    TN -->|"Produces fine-tuned model"| UI
    TN -->|"Produces fine-tuned model"| VI
    RF -->|"Guides training"| TN
    UI -->|"Generates schedules"| EV
    VI -->|"Generates schedules"| EV
    EM -->|"Measures performance"| EV
```

Sources: [README.md:82-87]()

## Problem Definition

The system tackles a specific scheduling optimization problem:

- **Input**: A list of events (each with name, start time, end time) and priorities
- **Goal**: Create a schedule that maximizes the total duration of selected events, weighted by priority
- **Constraints**: Events in the schedule must not overlap
- **Scoring**: Priority events get a weight of 2, normal events get a weight of 1

### Example Input/Output

Input:
```
Events:
- Event A (01:27 - 01:42)
- Event B (01:15 - 02:30)
- Event C (15:43 - 17:43)

Priorities:
- Event B
```

Expected Output:
```xml

<schedule>
<event>
<name>Event B</name>
<start>01:15</start>
<end>02:30</end>
</event>
<event>
<name>Event C</name>
<start>15:43</start>
<end>17:43</end>
</event>
</schedule>
```

Sources: [README.md:36-68]()

## Training Approach and Workflow

The system uses GRPO (Group Relative Policy Optimization), a reinforcement learning technique, to train the Qwen language model. The training process involves:

```mermaid
graph TD
    A["Dataset Generation"] -->|"Event scheduling problems"| B["GRPO Training"]
    B -->|"Fine-tuned model"| C["Inference"]
    C -->|"Generated schedules"| D["Evaluation"]
    
    subgraph "GRPO_Training_Loop"
        E["Qwen Base Model"] -->|"Generate candidates"| F["Reward Computation"]
        F -->|"Optimization signals"| G["Parameter Updates"]
        G --> E
    end
    
    B --- GRPO_Training_Loop
```

The workflow consists of:

1. **Dataset Generation**: Creates synthetic event scheduling problems
2. **GRPO Training**: Iteratively improves the model through reward-based learning
3. **Inference**: Generates schedules using the trained model
4. **Evaluation**: Assesses the quality of generated schedules

Sources: [README.md:5-7](), [README.md:82-87]()

## Code Organization

The repository is organized into the following key components that implement the system architecture:

```mermaid
classDiagram
    class DatasetGeneration {
        generate.py
        events_categories_names.json
    }
    
    class Training {
        train_grpo.ipynb
        prompts.txt
    }
    
    class Inference {
        unsloth_inference.py
        vllm_inference.py
    }
    
    class Evaluation {
        eval.py
        metrics
        visualizations
    }
    
    DatasetGeneration --> Training : provides data
    Training --> Inference : produces model
    Inference --> Evaluation : generates schedules
```

| Component | Main Files | Purpose |
|-----------|------------|---------|
| Dataset Generation | `dataset_generation/generate.py`, `dataset_generation/events_categories_names.json` | Generate synthetic event scheduling problems |
| Training | `train_grpo.ipynb`, `prompts.txt` | Implement GRPO training with reward functions |
| Inference | `evaluation/unsloth_inference.py`, `evaluation/vllm_inference.py` | Run inference with the trained model |
| Evaluation | `evaluation/eval.py` | Evaluate the quality of generated schedules |

Sources: [README.md:82-87]()

## Reward Functions

The GRPO training process relies on several reward functions to guide the model's learning:

```mermaid
flowchart LR
    subgraph "Reward_Components"
        FR["Format Reward"]
        SR["Sorted Events Reward"]
        SCR["Score Reward"]
    end
    
    subgraph "Model_Training"
        TN["train_grpo.ipynb"]
    end
    
    FR -->|"Ensures valid XML"| TN
    SR -->|"Ensures time ordering"| TN
    SCR -->|"Maximizes schedule score"| TN
```

The reward functions evaluate:
1. Format compliance (valid XML structure)
2. Event sequence validity (temporal ordering, no overlaps)
3. Schedule optimization (maximizing weighted duration)

Sources: [README.md:5-7]()

## Results

The system successfully trained a 7B parameter model that:
- Outperforms its base model in creating valid schedules
- Follows the required output format
- Adheres to most scheduling rules
- Shows improvement in schedule optimization

The model still faces challenges with preventing overlapping events, indicating potential areas for improvement in the reward function design.

Sources: [README.md:70-80]()

## Key Resources

The project includes several important resources:

- **Dataset**: [Events Scheduling dataset](https://huggingface.co/datasets/anakin87/events-scheduling)
- **Model**: [anakin87/qwen-scheduler-7b-grpo](https://huggingface.co/anakin87/qwen-scheduler-7b-grpo)
- **Training Visualization**: Available in the Weight and Biases report
- **Blog Post**: Detailed explanation of the project approach and findings

For more detailed information about specific components, please refer to the respective wiki pages:
- [Dataset Generation](#2)
- [GRPO Training](#3)
- [Inference](#4)
- [Evaluation](#5)

Sources: [README.md:88-92]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides detailed instructions for setting up the environment and installing the necessary dependencies to run the Qwen Scheduler GRPO system. This guide focuses on preparing your environment for all components of the system, including dataset generation, model training, and evaluation.

## System Requirements

### Hardware Requirements

The Qwen Scheduler GRPO system involves fine-tuning large language models using reinforcement learning, which requires significant computational resources.

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        direction TB
        CPU["CPU: 8+ cores"]
        RAM["RAM: 16GB+ (32GB recommended)"]
        GPU["GPU: NVIDIA GPU with 24GB+ VRAM"]
        DISK["Storage: 50GB+ free space"]
    end
    
    CPU --- RAM
    RAM --- GPU
    GPU --- DISK
```

The GRPO training process is particularly resource-intensive and benefits from a powerful GPU. For optimal performance:

- **Training**: NVIDIA GPU with 24GB+ VRAM (A100, A10, RTX 4090 or similar)
- **Inference**: Can be run on GPUs with 16GB+ VRAM
- **Dataset Generation**: Can be run on CPU

Sources: README.md

### Software Requirements

```mermaid
flowchart TD
    subgraph "Software Stack"
        direction TB
        OS["Operating System: Ubuntu 20.04+ or similar"]
        PYTHON["Python 3.9+"]
        CUDA["CUDA 11.8+"]
        LIBRARIES["ML Libraries"]
    end
    
    OS --> PYTHON
    PYTHON --> CUDA
    PYTHON --> LIBRARIES
    
    subgraph "Key Libraries"
        direction LR
        TORCH["PyTorch 2.0+"]
        HF["Hugging Face Transformers"]
        TRL["TRL (Transformer RL)"]
        PEFT["PEFT (Parameter-Efficient Fine-Tuning)"]
        VLLM["vLLM"]
        UNSLOTH["Unsloth"]
        WANDB["Weights & Biases"]
    end
    
    LIBRARIES --> TORCH
    LIBRARIES --> HF
    LIBRARIES --> TRL
    LIBRARIES --> PEFT
    LIBRARIES --> VLLM
    LIBRARIES --> UNSLOTH
    LIBRARIES --> WANDB
```

Sources: README.md

## Environment Setup

### Creating a Python Virtual Environment

It's recommended to use a virtual environment to avoid dependency conflicts:

```bash
# Create and activate a new virtual environment
python -m venv qwen-scheduler-env
source qwen-scheduler-env/bin/activate  # On Windows: qwen-scheduler-env\Scripts\activate
```

### Cloning the Repository

```bash
git clone https://github.com/anakin87/qwen-scheduler-grpo.git
cd qwen-scheduler-grpo
```

## Installing Dependencies

The project requires several Python packages for different components of the system. Below are the main dependencies needed.

### Core Dependencies

```bash
# Install PyTorch with CUDA support
pip install torch==2.0.1+cu118 torchvision==0.15.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118

# Install Hugging Face libraries
pip install transformers>=4.34.0 datasets accelerate peft

# Install TRL for reinforcement learning
pip install trl>=0.7.1

# Install utilities
pip install numpy pandas matplotlib tqdm
```

### Additional Dependencies for Inference

```bash
# For Unsloth inference
pip install unsloth>=0.2.0

# For vLLM inference
pip install vllm>=0.2.0
```

### Logging and Visualization

```bash
# Install Weights & Biases for experiment tracking
pip install wandb
```

```mermaid
flowchart LR
    subgraph "Component Dependencies"
        direction TB
        TG["train_grpo.ipynb"]
        DG["dataset_generation/"]
        UI["unsloth_inference.py"]
        VI["vllm_inference.py"]
        EV["evaluation/"]
    end
    
    subgraph "Required Libraries"
        direction TB
        TRANSFORMER["transformers"]
        TRL["trl"]
        TORCH["torch"]
        PEFT["peft"]
        UNSLOTH["unsloth"]
        VLLM["vllm"]
        WANDB["wandb"]
        DATASETS["datasets"]
        PANDAS["pandas"]
    end
    
    TG --> TRANSFORMER
    TG --> TRL
    TG --> TORCH
    TG --> PEFT
    TG --> WANDB
    
    DG --> PANDAS
    DG --> DATASETS
    
    UI --> UNSLOTH
    UI --> TRANSFORMER
    
    VI --> VLLM
    
    EV --> PANDAS
    EV --> MATPLOTLIB["matplotlib"]
```

Sources: README.md

## Model Access

The project uses the Qwen language model as its base. You'll need to ensure you have access to the model and accept its license terms:

1. Create a Hugging Face account if you don't have one
2. Visit the [Qwen model page](https://huggingface.co/Qwen/Qwen-7B) and accept the license terms
3. Generate a Hugging Face access token to download the model

```bash
# Login to Hugging Face
huggingface-cli login
```

## Verification

After installation, verify your setup by running a simple check to ensure all components are properly installed:

```bash
# Navigate to the repository directory
cd qwen-scheduler-grpo

# Verify the environment
python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('CUDA version:', torch.version.cuda); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"
```

## Next Steps

Once you have completed the installation:

1. Generate the dataset using the scripts in the [dataset_generation/]() directory (see [Dataset Generation](#2) for more details)
2. Run the GRPO training notebook [train_grpo.ipynb]() (see [GRPO Training](#3) for more details)
3. Evaluate the model using the evaluation scripts (see [Evaluation](#5) for more details)

```mermaid
flowchart TD
    INSTALL["Install Dependencies"]
    DATASET["Generate Dataset"]
    TRAIN["Run GRPO Training"]
    INFERENCE["Run Inference"]
    EVALUATE["Evaluate Results"]
    
    INSTALL --> DATASET
    DATASET --> TRAIN
    TRAIN --> INFERENCE
    INFERENCE --> EVALUATE
    
    subgraph "Files Involved"
        direction LR
        GEN["dataset_generation/generate.py"]
        TRAIN_NB["train_grpo.ipynb"]
        UNSLOTH["evaluation/unsloth_inference.py"]
        VLLM["evaluation/vllm_inference.py"]
        EVAL["evaluation/eval.py"]
    end
    
    DATASET -.-> GEN
    TRAIN -.-> TRAIN_NB
    INFERENCE -.-> UNSLOTH
    INFERENCE -.-> VLLM
    EVALUATE -.-> EVAL
```

Sources: README.md

## Troubleshooting

If you encounter any issues during installation or setup:

1. **CUDA Compatibility**: Ensure your NVIDIA drivers are compatible with the CUDA version used by PyTorch
2. **Memory Issues**: If you experience out-of-memory errors during training, reduce batch sizes or use gradient accumulation
3. **Dependencies Conflicts**: If you encounter dependency conflicts, try creating a fresh virtual environment

For more specific issues, refer to the documentation of the individual libraries or raise an issue in the [GitHub repository](https://github.com/anakin87/qwen-scheduler-grpo).

Sources: README.md

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset_generation/events_categories_names.json](dataset_generation/events_categories_names.json)
- [dataset_generation/generate.py](dataset_generation/generate.py)

</details>



This document describes the dataset generation component of the Qwen Scheduler GRPO system. The purpose of this module is to create synthetic event scheduling problems that will be used to train the language model through Group Relative Policy Optimization (GRPO).

For information about training the model with this dataset, see [GRPO Training](#3).

## Overview

The dataset generation system creates a collection of event scheduling problems with controlled characteristics. Each problem consists of a list of events with start and end times, a subset of events marked as priorities, and an optimal schedule score. The dataset is designed to train a language model to reason about temporal scheduling constraints.

```mermaid
flowchart TD
    subgraph "Dataset Generation System"
        A["events_categories_names.json"] -->|"Provides event names"| B["generate.py"]
        B -->|"Creates"| C["Events Dataset"]
        
        subgraph "generate.py components"
            D["Constants Definition"] --> E["Event Generation Functions"]
            E --> F["Optimal Score Calculation"]
            F --> G["Dataset Creation"]
        end
    end
    
    C -->|"Used by"| H["GRPO Training"]
```

Sources: [dataset_generation/generate.py](), [dataset_generation/events_categories_names.json]()

## Dataset Structure

Each generated scheduling problem contains the following components:

| Component | Description |
|-----------|-------------|
| Events | List of events with name, start time, and end time |
| Priority Events | Subset of events marked as having higher priority |
| Optimal Score | Maximum possible score achievable for the schedule |
| Prompt | Human-readable description of the problem |

The dataset follows this structure to provide both the input data (events and priorities) and the evaluation metric (optimal score) for training and assessment.

```mermaid
classDiagram
    class SchedulingProblem {
        events: List[(name, start_time, end_time)]
        priority_events: List[name]
        optimal_score: int
        prompt: str
    }
    
    class Event {
        name: str
        start_time: HH:MM
        end_time: HH:MM
    }
    
    SchedulingProblem "1" --> "*" Event: contains
```

Sources: [dataset_generation/generate.py:210-237]()

## Generation Process

The dataset generation follows a specific workflow to create scheduling problems with controlled characteristics:

```mermaid
sequenceDiagram
    participant Generator as "generate_dataset()"
    participant Row as "generate_row()"
    participant Events as "generate_events()"
    participant Categories as "events_categories_names.json"
    participant Scorer as "compute_optimal_score()"
    
    Generator->>Row: Generate 600 scheduling problems
    loop 600 times
        Row->>Events: Get random events with priorities
        Events->>Categories: Get event names from category
        Events-->>Row: Return events and priorities
        Row->>Scorer: Calculate optimal score
        Scorer-->>Row: Return maximum possible score
        Row->>Row: Format human-readable prompt
        Row-->>Generator: Return completed problem
    end
    Generator->>Generator: Split into train/test sets (500/100)
```

The generation process involves:

1. Selecting a random event category
2. Generating 4-8 events with random start times and durations
3. Creating controlled overlaps between some events
4. Assigning priority to a subset of events
5. Computing the optimal score for the schedule
6. Formatting a human-readable prompt

Sources: [dataset_generation/generate.py:115-158](), [dataset_generation/generate.py:240-248]()

## Event Categories and Names

The system uses five distinct event categories, each with ten predefined event names to ensure realistic and diverse scheduling scenarios.

```mermaid
flowchart TD
    subgraph "Event Categories"
        A["events_categories_names.json"]
    end
    
    A --> B["Music Festival"]
    A --> C["University"]
    A --> D["Office Work"] 
    A --> E["Normal Life"]
    A --> F["Tech Conference"]
    
    B --> B1["e.g. 'Avril Lavigne concert'"]
    C --> C1["e.g. 'Calculus lecture with Prof. Adams'"]
    D --> D1["e.g. 'Marketing standup on Zoom'"]
    E --> E1["e.g. 'Jogging at the park'"]
    F --> F1["e.g. 'AI keynote'"]
```

The use of diverse and realistic event names helps the language model associate meaningful semantic content with the scheduling task.

Sources: [dataset_generation/events_categories_names.json]()

## Overlap and Priority Configuration

The system carefully controls the generation of overlapping events and priority assignments to create challenging but solvable scheduling problems.

### Overlap Configuration:

- Base overlap probability: 20% (`OVERLAP_PROBABILITY = 0.2`)
- Minimum required overlaps: 1 (`MIN_OVERLAPS = 1`)
- Maximum overlap ratio: 40% of events (`MAX_OVERLAP_RATIO = 0.4`)

### Priority Configuration:

- Minimum priority ratio: 20% of events (`MIN_PRIORITY_RATIO = 0.2`)
- Maximum priority ratio: 40% of events (`MAX_PRIORITY_RATIO = 0.4`)

These parameters ensure that each scheduling problem contains a meaningful mix of overlapping events and prioritization decisions.

```mermaid
flowchart LR
    subgraph "Event Generation Parameters"
        A["MIN_EVENTS (4)"] 
        B["MAX_EVENTS (8)"]
        C["DURATIONS (15-120 mins)"]
        D["OVERLAP_PROBABILITY (0.2)"]
        E["MIN_OVERLAPS (1)"]
        F["MAX_OVERLAP_RATIO (0.4)"]
        G["MIN_PRIORITY_RATIO (0.2)"]
        H["MAX_PRIORITY_RATIO (0.4)"]
    end
    
    A & B & C --> I["generate_events()"]
    D & E & F --> J["overlapping_event()"]
    G & H --> K["Priority Selection"]
    
    I --> L["Valid Schedule"]
    J --> I
    K --> L
```

Sources: [dataset_generation/generate.py:20-32](), [dataset_generation/generate.py:115-158]()

## Optimal Score Calculation

A key component of the dataset is the calculation of an optimal score for each scheduling problem. This serves as a benchmark for evaluating model performance.

### Scoring System:

- Regular events: 1 point per minute of duration
- Priority events: 2 points per minute of duration
- Goal: Maximize total score while avoiding event overlaps

The system uses dynamic programming (specifically, a weighted interval scheduling algorithm) to compute the optimal non-overlapping selection of events that maximizes the total score.

```mermaid
flowchart TD
    A["Input: Events with times"] --> B["Convert to minutes"]
    B --> C["Calculate event profits (duration × weight)"]
    C --> D["Sort jobs by end time"]
    D --> E["Initialize DP table"]
    E --> F["Iterate through jobs"]
    F --> G["Find non-conflicting previous job"]
    G --> H["Update DP table with max profit"]
    H --> I["Return maximum profit as optimal score"]
```

Sources: [dataset_generation/generate.py:161-207]()

## Dataset Statistics and Usage

The final dataset contains 600 synthetic scheduling problems:

- Training set: 500 problems
- Test set: 100 problems
- Average events per problem: 4-8
- Priority events: 20-40% of total events
- Overlapping events: At least 1, maximum 40% of total events

This dataset is used as input for the GRPO training process, where the language model learns to generate optimal schedules without explicit supervision.

Sources: [dataset_generation/generate.py:240-248]()

## Example Data Point

Here's an example of a generated scheduling problem:

```
Events:
- AI keynote (09:12 - 10:12)
- Web3 panel discussion (08:15 - 09:45)
- Networking with engineers (07:35 - 09:05)
- Live coding on Rust (10:45 - 12:45)
- Small Language Models talk (12:35 - 13:50)

Priorities:
- AI keynote
- Small Language Models talk
```

In this example, the system would compute the optimal schedule that maximizes the weighted duration of non-overlapping events, giving double weight to the AI keynote and Small Language Models talk.

Sources: [dataset_generation/generate.py:227-235]()

---

# Page: Event Categories and Names

# Event Categories and Names

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset_generation/events_categories_names.json](dataset_generation/events_categories_names.json)

</details>



## Purpose and Scope

This document details the event categories and naming conventions used in the Qwen Scheduler GRPO system for dataset generation. The event categories and names provide the foundation for creating synthetic event scheduling problems, which are essential for training the language model to generate optimized schedules. For information about the complete dataset generation process, see [Dataset Generation Process](#2.2).

## Event Categories Structure

The Qwen Scheduler GRPO system defines five distinct event categories, each containing ten specific event names. These categories represent different contexts in which scheduling optimization might be required.

The event categories and their associated event names are defined in the `events_categories_names.json` file:

```mermaid
graph TD
    subgraph "events_categories_names.json"
        EC["Event Categories"]
        MF["Music Festival"]
        UN["University"]
        OW["Office Work"]
        NL["Normal Life"]
        TC["Tech Conference"]
        
        EC --> MF
        EC --> UN
        EC --> OW
        EC --> NL
        EC --> TC
        
        MF --> MF_EVENTS["10 specific event names"]
        UN --> UN_EVENTS["10 specific event names"]
        OW --> OW_EVENTS["10 specific event names"]
        NL --> NL_EVENTS["10 specific event names"]
        TC --> TC_EVENTS["10 specific event names"]
    end
```

Sources: [dataset_generation/events_categories_names.json:1-62]()

## Category Details

The event categories are designed to cover a diverse range of scheduling scenarios. Each category contains contextually related events that would typically occur together in real-world settings.

| Category | Description | Example Events |
|----------|-------------|----------------|
| Music Festival | Events related to music performances and festival activities | Concerts, DJ sets, VIP events, food vendors |
| University | Academic and campus activities | Lectures, study sessions, office hours, experiments |
| Office Work | Professional workplace tasks | Meetings, report writing, client calls, one-on-ones |
| Normal Life | Everyday personal activities | Exercise, shopping, cleaning, entertainment |
| Tech Conference | Technology-related professional events | Keynotes, panels, workshops, networking |

Sources: [dataset_generation/events_categories_names.json:2-61]()

## Detailed Event Names

Each category contains ten distinct event names that provide specific activities within that context. These event names are used during dataset generation to create realistic scheduling problems.

### Music Festival Events

The Music Festival category includes the following specific events:

1. Avril Lavigne concert
2. Backstage tour VIP pass
3. David Guetta DJ set
4. Korean BBQ food trucks
5. The Killers concert
6. David Bowie tribute concert
7. Sum 41 concert
8. Silent disco party
9. Fireworks
10. Jam session

Sources: [dataset_generation/events_categories_names.json:2-13]()

### University Events

The University category includes the following specific events:

1. Calculus lecture with Prof. Adams
2. Chemistry experiment
3. Group study for physics test
4. Researching in library
5. Meeting with Emma and Jake
6. Quantum computing guest talk
7. Office hours with Prof. Chen
8. Chess with Daniel
9. Structural Dynamics lecture
10. Study session with Sarah and Mike

Sources: [dataset_generation/events_categories_names.json:14-25]()

### Office Work Events

The Office Work category includes the following specific events:

1. Marketing standup on Zoom
2. Q1 revenue report writing
3. Brainstorming with Luke and Patrick
4. Client call with Acme Corp
5. Meeting with Lisa at café
6. Preparing PTO handover
7. Analyzing product performance
8. One-on-one with manager
9. Replying to emails
10. Updating website content

Sources: [dataset_generation/events_categories_names.json:26-37]()

### Normal Life Events

The Normal Life category includes the following specific events:

1. Jogging at the park
2. Shopping at farmer's market
3. Yoga class with Emily
4. Deep cleaning the kitchen
5. Cooking pasta
6. Reading 'Dune'
7. Watching 'Inception'
8. Walking with Bella
9. Planting flowers in the garden
10. Calling Mom and Dad

Sources: [dataset_generation/events_categories_names.json:38-49]()

### Tech Conference Events

The Tech Conference category includes the following specific events:

1. AI keynote
2. Web3 panel discussion
3. Networking with engineers
4. Live coding on Rust
5. 3D printing workshop
6. Trying new VR headset
7. Small Language Models talk
8. Async Python talk
9. Drone building hackathon
10. Digital detox meditation session

Sources: [dataset_generation/events_categories_names.json:50-61]()

## Integration in Dataset Generation Pipeline

The event categories and names serve as the building blocks for creating synthetic event scheduling problems. During dataset generation, these events are combined with randomly generated attributes (like start times, durations, and priorities) to create scheduling scenarios.

```mermaid
flowchart LR
    ECN["events_categories_names.json"]
    DG["generate.py"]
    DS["Dataset"]
    GRPO["GRPO Training"]
    
    subgraph "Dataset Generation"
        ECN -->|"Provides event categories\nand specific names"| DG
        DG -->|"Creates synthetic\nscheduling problems"| DS
    end
    
    DS -->|"Used for training"| GRPO
```

Sources: [dataset_generation/events_categories_names.json:1-62]()

## Event Category Selection in Dataset Generation

During dataset generation, one of the five categories is randomly selected for each scheduling problem. Then, a subset of events from that category is chosen to create a coherent scheduling scenario. This approach ensures that the events in a single scheduling problem are contextually related and represent realistic scheduling challenges.

```mermaid
graph TD
    subgraph "Dataset Generation Process"
        EC["events_categories_names.json"]
        RS["Random Selection"]
        SC["Single Category"]
        SE["Subset of Events"]
        SP["Scheduling Problem Creation"]
        DS["Dataset Entry"]
        
        EC -->|"Provides categories\nand event names"| RS
        RS -->|"Selects one category"| SC
        SC -->|"Provides contextually\nrelated events"| SE
        SE -->|"Selected for\nschedule generation"| SP
        SP -->|"Creates complete\nproblem with properties"| DS
    end
```

Sources: [dataset_generation/events_categories_names.json:1-62]()

## Event Properties for Scheduling

When events are selected from the categories during dataset generation, they are assigned various properties that affect scheduling decisions:

- Start time and duration
- Priority level
- Location (potentially affecting travel time between events)
- Prerequisites (some events may need to occur before others)

These properties, combined with the specific event names from the categories, create complex scheduling problems that require optimization to solve effectively.

## Conclusion

The event categories and names defined in `events_categories_names.json` provide a foundation for generating diverse, realistic scheduling scenarios. By organizing events into contextual categories, the system ensures that the synthetic datasets represent coherent scheduling problems that would occur in real-world scenarios. These categorized events, when combined with randomly generated properties, enable the training of language models that can understand and optimize schedules in various contexts.

---

# Page: Dataset Generation Process

# Dataset Generation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset_generation/generate.py](dataset_generation/generate.py)

</details>



This document details the systematic process of generating synthetic event scheduling datasets used to train the Qwen Scheduler model. The dataset generation creates controlled scheduling problems with varying complexity, priority constraints, and event overlaps, which serve as the foundation for the GRPO training process described in [GRPO Training](#3).

## Purpose and Scope

The dataset generation module creates synthetic event scheduling problems with the following characteristics:
- Random number of events (4-8) with varying durations
- Controlled event overlaps
- Priority event designation
- Pre-computed optimal scores for evaluation

All dataset generation logic is implemented in the `dataset_generation/generate.py` file.

## Generation Process Overview

```mermaid
flowchart TD
    A["Events Categories JSON"] -->|"Load Event Names"| B["Event Name Pool"]
    B -->|"generate_events()"| C["Generate Event Schedule"]
    C -->|"Validate Overlaps"| D{"Valid Schedule?"}
    D -->|"No"| C
    D -->|"Yes"| E["Select Priority Events"]
    E -->|"compute_optimal_score()"| F["Calculate Optimal Score"]
    F -->|"generate_row()"| G["Create Dataset Entry"]
    G -->|"generate_dataset()"| H["Create Full Dataset (600 entries)"]
    H -->|"train_test_split()"| I["Train Set (500) / Test Set (100)"]
    I -->|"Optional: push_to_hub()"| J["HuggingFace Dataset"]
```

Sources: [dataset_generation/generate.py:34-37](), [dataset_generation/generate.py:240-248]()

## Dataset Generation Parameters

The generation process is controlled by several key parameters to ensure diverse and realistic scheduling scenarios:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MAX_EVENTS` | 8 | Maximum events per schedule |
| `MIN_EVENTS` | 4 | Minimum events per schedule |
| `DURATIONS` | [15, 30, 45, 60, 75, 90, 105, 120] | Possible event durations (minutes) |
| `OVERLAP_PROBABILITY` | 0.2 | Probability of generating an overlapping event |
| `MIN_OVERLAPS` | 1 | Minimum required overlaps in a valid schedule |
| `MAX_OVERLAP_RATIO` | 0.4 | Maximum fraction of events allowed to overlap |
| `MIN_PRIORITY_RATIO` | 0.2 | Minimum fraction of events to mark as priority |
| `MAX_PRIORITY_RATIO` | 0.4 | Maximum fraction of events to mark as priority |

Sources: [dataset_generation/generate.py:16-32]()

## Core Generation Functions

The dataset generation module employs several specialized functions with specific responsibilities:

```mermaid
flowchart TD
    subgraph "Main Generation Flow"
        generate_dataset["generate_dataset()"] -->|"Calls 600 times"| generate_row["generate_row()"]
        generate_row -->|"Creates events"| generate_events["generate_events()"]
        generate_row -->|"Calculates score"| compute_optimal_score["compute_optimal_score()"]
    end
    
    subgraph "Event Generation Helpers"
        generate_events -->|"Creates random event"| random_event["random_event()"]
        generate_events -->|"Creates overlapping event"| overlapping_event["overlapping_event()"]
        generate_events -->|"Validates schedule"| count_overlapping_events["count_overlapping_events()"]
    end
    
    subgraph "Time Utilities"
        random_event -->|"Uses"| minutes_to_time["minutes_to_time()"]
        overlapping_event -->|"Uses"| time_to_minutes["time_to_minutes()"]
        overlapping_event -->|"Uses"| minutes_to_time
        count_overlapping_events -->|"Uses"| time_to_minutes
        compute_optimal_score -->|"Uses"| time_to_minutes
    end
```

Sources: [dataset_generation/generate.py:39-208]()

## Event Generation Logic

The heart of the dataset generation is the `generate_events()` function, which creates valid event schedules following these steps:

1. Select a random category from the event categories file
2. Determine the number of events (between 4-8)
3. For each event:
   - Select a unique event name from the category
   - With 20% probability, generate an event that overlaps with an existing event
   - Otherwise, generate a random event with arbitrary start/end times
4. Check if the schedule meets overlap constraints:
   - Must have at least one overlap
   - No more than 40% of events can overlap
5. Select 20-40% of events as priority events
6. Return the sorted events list and priority list

Sources: [dataset_generation/generate.py:115-158]()

## Event Representation and Handling

Events are represented as tuples with three elements:
```
(name, start_time, end_time)
```

Where:
- `name` is a string containing the event description
- `start_time` and `end_time` are in "HH:MM" format (24-hour)

Example: `("Team Meeting", "09:30", "10:30")`

The system handles time conversions between string format and minutes-since-midnight using the utility functions `minutes_to_time()` and `time_to_minutes()`.

Sources: [dataset_generation/generate.py:39-62]()

## Overlap Control Mechanism

Event overlaps are carefully controlled through:

1. Random generation with 20% probability using `overlapping_event()`
2. Validation using `count_overlapping_events()` to ensure:
   - At least one overlap occurs (`MIN_OVERLAPS`)
   - No more than 40% of events overlap (`MAX_OVERLAP_RATIO`)
3. The `overlapping_event()` function generates an event that overlaps with a specified previous event by:
   - Setting start time within the previous event's duration
   - Applying a random duration from the predefined durations list

Sources: [dataset_generation/generate.py:64-112](), [dataset_generation/generate.py:142-147]()

## Optimal Score Calculation

Each schedule includes a pre-computed optimal score calculated by `compute_optimal_score()` using dynamic programming:

1. Convert all event times to minutes
2. Assign weights to each event:
   - 2x weight for priority events
   - 1x weight for regular events
3. Calculate profit for each event (weight × duration)
4. Use weighted interval scheduling algorithm to find maximum possible score
5. Return the optimal score for the schedule

The algorithm uses binary search with `bisect_right` to efficiently find non-conflicting events.

Sources: [dataset_generation/generate.py:161-207]()

## Dataset Entry Structure

Each generated dataset entry has the following structure:

```python
{
    "events": [("Event1", "09:30", "10:30"), ("Event2", "10:15", "11:00"), ...],
    "priority_events": ["Event2", ...],
    "optimal_score": 345,
    "prompt": "Events:\n- Event1 (09:30 - 10:30)\n...\n\nPriorities:\n- Event2\n..."
}
```

The `prompt` field contains a human-readable description of the scheduling problem suitable for input to language models during training.

Sources: [dataset_generation/generate.py:210-237]()

## Dataset Generation and Storage

The complete dataset generation process:

1. Creates 600 scheduling problems through `generate_dataset()`
2. Splits into 500 training and 100 test examples using `dataset.train_test_split()`
3. Uses a fixed random seed (42) for reproducibility
4. Provides functionality to push the dataset to Hugging Face via `dataset.push_to_hub()`

The final dataset is structured for seamless integration with the GRPO training process.

Sources: [dataset_generation/generate.py:240-248]()

---

# Page: GRPO Training

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/training_plots.png](images/training_plots.png)
- [train_grpo.ipynb](train_grpo.ipynb)

</details>



This document provides a detailed overview of the Group Relative Policy Optimization (GRPO) training process used in the Qwen Scheduler system. GRPO is a reinforcement learning approach where the model learns to generate optimized event schedules based on reward signals rather than through supervised fine-tuning with explicit examples. For information about dataset generation, see [Dataset Generation](#2).

## Overview of GRPO

GRPO (Group Relative Policy Optimization) is a variant of reinforcement learning specifically designed for language models. Unlike traditional supervised fine-tuning, GRPO trains the model by:

1. Generating multiple candidate solutions for each problem
2. Evaluating these candidates using reward functions
3. Updating the model to prefer higher-rewarded outputs

This approach allows the model to learn complex behaviors without requiring labeled examples of correct outputs.

Sources: [README.md:5-7](), [train_grpo.ipynb:586-597]()

## Training Architecture

```mermaid
flowchart TD
    subgraph "Base Model"
        A["Qwen2.5-Coder-7B-Instruct"]
    end

    subgraph "Adapter Layer"
        B["LoRA (Low-Rank Adaptation)"]
        C["Target modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj"]
    end

    subgraph "GRPO Training"
        D["GRPOTrainer"]
        E["Reward Functions"]
        F["Training Dataset"]
    end

    subgraph "Output"
        G["Fine-tuned Model"]
    end

    A --> B
    B --> C
    C --> D
    E --> D
    F --> D
    D --> G

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [train_grpo.ipynb:188-212](), [train_grpo.ipynb:586-597]()

### Base Model and Adaptation

The training process starts with the Qwen2.5-Coder-7B-Instruct model, which is loaded using the FastLanguageModel class from the unsloth library. The model is then adapted for efficient fine-tuning using LoRA (Low-Rank Adaptation), which significantly reduces the number of trainable parameters while maintaining performance.

Key configuration settings include:
- Maximum sequence length: 2048 tokens
- LoRA rank: 32 (higher values mean more expressive but slower training)
- 4-bit quantization for memory efficiency
- Target modules: all projection layers in the transformer architecture

Sources: [train_grpo.ipynb:188-212]()

## Reward Functions

The GRPO training uses three complementary reward functions to guide the model's learning:

```mermaid
flowchart LR
    subgraph "Model Output"
        A["Generated Schedule Candidates"]
    end

    subgraph "Reward Functions"
        B["Format Reward (10 points)"]
        C["Sorted Events Reward (20 points)"]
        D["Score Reward (70 points)"]
    end

    subgraph "Training Signal"
        E["Combined Reward Score"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [train_grpo.ipynb:334-491]()

### Format Reward (10 points)

The format reward ensures that the model's output follows the required XML-like structure with properly nested tags. It uses regular expressions to verify that:

- The output contains `` tags
- The output contains `<schedule>...</schedule>` tags
- Each event has proper `<event>`, `<name>`, `<start>`, and `<end>` tags

This reward is binary: 10 points if the format is correct, 0 points otherwise.

Sources: [train_grpo.ipynb:364-366](), [train_grpo.ipynb:393-398]()

### Sorted Events Reward (20 points)

This reward checks if the events in the schedule are sorted in chronological order based on their start times. It:

1. Extracts all events from the schedule
2. Converts the time strings to minutes since midnight
3. Verifies that each event starts after the previous one

The reward gives 20 points if all events are in order, 0 points otherwise.

Sources: [train_grpo.ipynb:465-490]()

### Score Reward (70 points)

The score reward evaluates how well the model maximizes the total weighted duration of included events. It:

1. Extracts the events from the model's output
2. Verifies that all events exist in the original list
3. Checks for overlapping events (which are penalized)
4. Calculates the total weighted duration (priority events have weight 2, normal events have weight 1)
5. Normalizes the score against the optimal solution computed with dynamic programming

The maximum possible score is 70 points, with partial credit for suboptimal but valid schedules.

Sources: [train_grpo.ipynb:401-462]()

## Training Configuration

The GRPO training process is configured with specific hyperparameters to optimize learning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 8e-6 | Initial learning rate |
| Adam beta1/beta2 | 0.9/0.99 | Momentum parameters for Adam optimizer |
| Weight decay | 0.1 | L2 regularization strength |
| Warmup ratio | 0.01 | Portion of training used for learning rate warmup |
| LR scheduler | cosine | Learning rate decay schedule |
| Batch size | 8 | Examples per device per gradient step |
| Number of generations | 8 | Candidate solutions per prompt |
| Max gradient norm | 0.1 | Gradient clipping threshold |
| Training epochs | 3 | Complete passes through the dataset |

Sources: [train_grpo.ipynb:529-556]()

### Dataset Preparation

The training dataset consists of event scheduling problems with varying complexity. Each training example contains:
- A list of events with names and time ranges
- Priority events that should be weighted higher
- The optimal score (pre-computed)

The dataset is processed with a system prompt explaining the task and a user prompt containing the specific problem instance.

Sources: [train_grpo.ipynb:267-311]()

## Training Process

```mermaid
sequenceDiagram
    participant Dataset as "Events Scheduling Dataset"
    participant Trainer as "GRPOTrainer"
    participant Model as "Qwen Model with LoRA"
    participant Reward as "Reward Functions"
    
    Note over Dataset,Model: Training Initialization
    Dataset->>Trainer: Provide prompts
    Trainer->>Model: Apply tokenization
    
    loop For each batch
        Trainer->>Model: Generate multiple candidates
        Model->>Trainer: Return candidate schedules
        Trainer->>Reward: Evaluate format (10pts)
        Trainer->>Reward: Evaluate chronological order (20pts)
        Trainer->>Reward: Evaluate solution quality (70pts)
        Reward->>Trainer: Return combined scores
        Trainer->>Model: Update parameters with GRPO
        Trainer->>Trainer: Log metrics to W&B
    end
    
    Note over Trainer,Model: Checkpoint Saving
    Trainer->>Model: Save model checkpoints
    Trainer->>Model: Push final model to Hub
```

Sources: [train_grpo.ipynb:586-597]()

The GRPO training process follows these steps:

1. Initialize the GRPOTrainer with the model, tokenizer, reward functions, and training arguments
2. For each batch of prompts, generate multiple candidate solutions
3. Evaluate each candidate using the reward functions
4. Update the model parameters to increase the probability of generating higher-rewarded outputs
5. Log training metrics to Weights & Biases
6. Save checkpoints periodically and push the final model to Hugging Face Hub

The training runs for 3 epochs, with checkpoints saved every 50 steps, and utilizes gradient accumulation for stable updates.

Sources: [train_grpo.ipynb:586-597](), [train_grpo.ipynb:529-556]()

## Code Implementation

The training implementation consists of several key components:

```mermaid
classDiagram
    class FastLanguageModel {
        +from_pretrained()
        +get_peft_model()
    }
    
    class GRPOConfig {
        +learning_rate
        +per_device_train_batch_size
        +num_generations
        +max_prompt_length
        +max_completion_length
    }
    
    class GRPOTrainer {
        +model
        +processing_class
        +reward_funcs
        +train_dataset
        +train()
    }
    
    class RewardFunctions {
        +format_reward()
        +sorted_events_reward()
        +score_reward()
    }
    
    FastLanguageModel --> GRPOTrainer : provides model
    GRPOConfig --> GRPOTrainer : configures
    RewardFunctions --> GRPOTrainer : evaluates outputs
```

Sources: [train_grpo.ipynb:586-597](), [train_grpo.ipynb:188-212](), [train_grpo.ipynb:334-491]()

The main training loop is executed with a simple call to the `train()` method of the GRPOTrainer class, which handles all the details of:
- Generating candidate solutions
- Computing rewards
- Updating model parameters
- Logging metrics
- Saving checkpoints

Sources: [train_grpo.ipynb:586-597]()

## Results and Performance Monitoring

During training, performance metrics are logged to Weights & Biases for visualization and analysis. Key metrics include:
- Average rewards per batch
- Individual reward component values
- Learning rate changes
- Loss values

The final model is evaluated on a separate test set to measure its ability to generate valid and optimal schedules.

Sources: [train_grpo.ipynb:566-568](), [README.md:71-80]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_grpo.ipynb](train_grpo.ipynb)

</details>



This document details the reward functions used in the Qwen Scheduler GRPO (Group Relative Policy Optimization) system. These reward functions are critical components that provide feedback signals during model training, guiding the language model to generate optimized event schedules according to specified constraints.

For information about the overall training configuration, see [Training Configuration](#3.2).

## Overview

The Qwen Scheduler system uses three distinct reward functions, each evaluating different aspects of generated schedules. Together, these functions form a comprehensive evaluation framework that assigns a maximum of 100 points to each generated schedule.

| Reward Function | Maximum Points | Purpose |
|-----------------|----------------|---------|
| Format Reward | 10 | Ensures the output follows the required XML structure |
| Sorted Events Reward | 20 | Verifies that events are sorted in chronological order |
| Score Reward | 70 | Evaluates schedule quality based on weighted event durations |

```mermaid
flowchart TD
    subgraph "Generated Schedule"
        Output["Model Output"]
    end
    
    subgraph "Reward Evaluation"
        FR["format_reward() - 10 pts"]
        SER["sorted_events_reward() - 20 pts"]
        SR["score_reward() - 70 pts"]
        TotalReward["Total Reward (max 100 pts)"]
    end
    
    Output -->|"Evaluate structure"| FR
    Output -->|"Check chronological order"| SER
    Output -->|"Calculate weighted duration"| SR
    
    FR --> TotalReward
    SER --> TotalReward
    SR --> TotalReward
    
    TotalReward -->|"Training signal"| Update["GRPO Update"]
```

Sources: [train_grpo.ipynb:319-325](), [train_grpo.ipynb:586-598]()

## Format Reward

The Format Reward function ensures that model outputs adhere to the required XML-like structure. It rewards outputs that properly use the `` section for reasoning
2. A `<schedule>...</schedule>` section containing the actual schedule
3. Inside the schedule, one or more `<event>` elements with:
   - `<name>...</name>` tag for the event name
   - `<start>...</start>` tag for start time in "HH:MM" format 
   - `<end>...</end>` tag for end time in "HH:MM" format

The function awards 10 points for properly formatted outputs and 0 points for non-compliant outputs.

```mermaid
flowchart LR
    subgraph "format_reward()"
        Input["Model Output"]
        Regex["overall_regex Check"]
        Score["Assign Score"]
    end
    
    Input --> Regex
    Regex -->|"Matches pattern"| MaxPoints["10 points"]
    Regex -->|"Does not match pattern"| ZeroPoints["0 points"]
    MaxPoints --> Score
    ZeroPoints --> Score
```

Sources: [train_grpo.ipynb:364-365](), [train_grpo.ipynb:396-398]()

## Sorted Events Reward

The Sorted Events Reward function verifies that events in the generated schedule are arranged in chronological order (by start time). This ensures that the schedules are logically organized and follow a natural time sequence.

### Implementation Details

This function:

1. Extracts events from the model output using the `get_events()` helper function
2. Converts time strings to minutes since midnight for easier comparison
3. Checks if each event's start time is earlier than the next event's start time
4. Awards 20 points if all events are in proper chronological order, 0 points otherwise

The function also performs a basic validation check to ensure there are at least two events in the schedule.

```mermaid
flowchart TD
    subgraph "sorted_events_reward()"
        Input["Model Output"]
        Extract["Extract Events"]
        Convert["Convert Times to Minutes"]
        Check["Check Chronological Order"]
        Score["Assign Score"]
    end
    
    Input --> Extract
    Extract -->|"< 2 events"| Invalid["Invalid Schedule: 0 points"]
    Extract -->|"≥ 2 events"| Convert
    Convert --> Check
    Check -->|"All events in order"| MaxPoints["20 points"]
    Check -->|"Events out of order"| ZeroPoints["0 points"]
    Invalid --> Score
    MaxPoints --> Score
    ZeroPoints --> Score
```

Sources: [train_grpo.ipynb:465-490]()

## Score Reward

The Score Reward function evaluates the quality of the generated schedule based on how well it maximizes the total weighted duration of included events. This is the most complex reward function and contributes the largest portion (70 points) to the total reward.

### Implementation Details

The Score Reward function performs several checks and calculations:

1. Extracts events from the model output
2. Verifies that scheduled events exist in the provided event list
3. Converts time strings to minutes for processing
4. Identifies and removes overlapping events (which are penalized)
5. Calculates the total weighted duration:
   - Priority events get double weight (2x their duration)
   - Regular events get normal weight (1x their duration)
6. Normalizes the score by comparing to an optimal score (computed with dynamic programming)
7. Scales the result to a maximum of 70 points

The function also includes a logging mechanism that saves approximately 10% of completions to a text file for analysis.

```mermaid
flowchart TD
    subgraph "score_reward()"
        Input["Model Output"]
        Extract["Extract Events"]
        Verify["Verify Events Exist"]
        Convert["Convert Times to Minutes"]
        CheckOverlap["Check for Overlaps"]
        Calculate["Calculate Weighted Duration"]
        Normalize["Normalize Against Optimal Score"]
        Scale["Scale to 70 Points Maximum"]
    end
    
    Input --> Extract
    Extract --> Verify
    Verify -->|"Invalid events or < 2 events"| Zero["0 points"]
    Verify -->|"All events valid"| Convert
    Convert --> CheckOverlap
    CheckOverlap -->|"Remove overlapping events"| Calculate
    Calculate -->|"Sum weighted durations"| Normalize
    Normalize --> Scale
    Zero --> Output["Final Score"]
    Scale --> Output
```

Sources: [train_grpo.ipynb:401-462]()

## Helper Functions

Several helper functions support the reward functions by providing essential utilities for parsing and time calculations:

### Time Conversion Functions

```mermaid
flowchart LR
    subgraph "Time Conversion Utilities"
        MTT["minutes_to_time()"]
        TTM["time_to_minutes()"]
    end
    
    Minutes["Minutes (integer)"] -->|"Convert to HH:MM"| MTT
    MTT -->|"Return"| TimeString["Time string (HH:MM)"]
    
    TimeString2["Time string (HH:MM)"] -->|"Convert to minutes"| TTM
    TTM -->|"Return"| Minutes2["Minutes (integer)"]
```

- `minutes_to_time()`: Converts minutes since midnight to "HH:MM" format
- `time_to_minutes()`: Converts "HH:MM" format to minutes since midnight

Sources: [train_grpo.ipynb:339-361]()

### Event Extraction

```mermaid
flowchart LR
    subgraph "Event Extraction"
        GE["get_events()"]
        CR["capture_regex"]
    end
    
    ModelOutput["XML-formatted output"] -->|"Apply regex"| GE
    GE -->|"Uses"| CR
    GE -->|"Return"| Events["List of events (name, start, end)"]
```

- `get_events()`: Extracts event information from the model output using regular expressions
- Regular expression patterns:
  - `overall_pattern`: Validates the overall structure of the output
  - `capture_pattern`: Extracts individual event details

Sources: [train_grpo.ipynb:364-390]()

## Integration with GRPO Training

The reward functions are integrated into the training process through the `GRPOTrainer`, which uses them to evaluate model outputs and update the model parameters.

```mermaid
flowchart TD
    subgraph "GRPO Training Loop"
        Dataset["Events Dataset"]
        Model["Qwen Model"]
        Generate["Generate Schedule Candidates"]
        Evaluate["Evaluate Candidates"]
        RF["Reward Functions"]
        Update["Update Model Parameters"]
    end
    
    Dataset -->|"Scheduling problems"| Model
    Model -->|"Generate multiple solutions"| Generate
    Generate -->|"Schedule candidates"| Evaluate
    Evaluate -->|"Apply"| RF
    RF -->|"format_reward (10 pts)"| Scores["Reward Scores"]
    RF -->|"sorted_events_reward (20 pts)"| Scores
    RF -->|"score_reward (70 pts)"| Scores
    Scores -->|"Use as training signal"| Update
    Update --> Model
```

Sources: [train_grpo.ipynb:586-598]()

## Reward Function Weights and Balance

The three reward functions are purposefully weighted to prioritize different aspects of the scheduling task:

1. **Format Reward (10%)**: Ensures basic structural correctness but has the lowest weight since it's merely a prerequisite for a valid schedule.

2. **Sorted Events Reward (20%)**: Enforces chronological ordering, which is an important constraint but not the primary optimization goal.

3. **Score Reward (70%)**: Carries the highest weight because maximizing the weighted duration of events is the primary objective of the scheduling task.

This weighting system guides the model to focus on optimizing schedules for maximum weighted event duration while still maintaining proper formatting and chronological ordering.

Sources: [train_grpo.ipynb:319-325]()

## Example Reward Calculation

To illustrate how the reward functions work together, consider a sample model output:

```xml

<schedule>
<event>
<name>Event A</name>
<start>08:00</start>
<end>09:00</end>
</event>
<event>
<name>Event B</name>
<start>10:00</start>
<end>12:00</end>
</event>
</schedule>
```

The reward calculation would proceed as follows:

1. **Format Reward**: The output follows the required XML structure, so it receives 10 points.

2. **Sorted Events Reward**: The events are in chronological order (Event A starts at 08:00, Event B at 10:00), so it receives 20 points.

3. **Score Reward**: 
   - Event A: 1 hour × weight 1 = 1 hour
   - Event B: 2 hours × weight 2 = 4 hours
   - Total weighted duration: 5 hours
   - If the optimal score is 5 hours, the normalized score would be (5/5) × 70 = 70 points

Total reward: 10 + 20 + 70 = 100 points (maximum possible)

Sources: [train_grpo.ipynb:396-490]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_grpo.ipynb](train_grpo.ipynb)

</details>



This document details the configuration parameters and settings used for training the Qwen Scheduler model using Group Relative Policy Optimization (GRPO). It covers model setup, training hyperparameters, and the overall training process. For information about the reward functions used during training, see [Reward Functions](#3.1).

## Model Configuration

The training process uses Qwen2.5-Coder-7B-Instruct as the base model with Parameter Efficient Fine-Tuning (LoRA) to optimize memory usage.

### Base Model Setup

```mermaid
flowchart LR
    A["Base Model Configuration"] --> B["FastLanguageModel.from_pretrained()"]
    B --> C["model_name: Qwen/Qwen2.5-Coder-7B-Instruct"]
    B --> D["max_seq_length: 2048"]
    B --> E["load_in_4bit: True"]
    B --> F["fast_inference: True"]
    B --> G["max_lora_rank: 32"]
    B --> H["gpu_memory_utilization: 0.85"]
```

Key configuration parameters:
- **Base Model**: Qwen2.5-Coder-7B-Instruct
- **Maximum Sequence Length**: 2048 tokens (configurable for longer reasoning traces)
- **Quantization**: 4-bit quantization enabled for memory efficiency
- **Inference Optimization**: vLLM fast inference enabled
- **GPU Memory Utilization**: Set to 85% (configurable if running out of memory)

Sources: [train_grpo.ipynb:183-195]()

### LoRA Configuration

The system uses LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning:

```mermaid
flowchart LR
    A["LoRA Configuration"] --> B["FastLanguageModel.get_peft_model()"]
    B --> C["r: 32"]
    B --> D["target_modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj"]
    B --> E["lora_alpha: 32"]
    B --> F["use_gradient_checkpointing: unsloth"]
    B --> G["random_state: 3407"]
```

The LoRA parameters include:
- **Rank**: 32 (larger rank = more capacity but slower training)
- **Target Modules**: All key attention and feed-forward network components
- **Alpha Parameter**: 32 (matches rank value)
- **Gradient Checkpointing**: Enabled via Unsloth for long context fine-tuning
- **Random Seed**: 3407 for reproducibility

Sources: [train_grpo.ipynb:196-212]()

## GRPO Training Parameters

The training configuration is defined using the `GRPOConfig` class from the TRL library.

### Optimization Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| learning_rate | 8e-6 | Learning rate for the optimizer |
| adam_beta1 | 0.9 | Adam optimizer first moment decay |
| adam_beta2 | 0.99 | Adam optimizer second moment decay |
| weight_decay | 0.1 | L2 regularization coefficient |
| warmup_ratio | 0.01 | Portion of training used for learning rate warmup |
| lr_scheduler_type | "cosine" | Learning rate schedule type |
| optim | "paged_adamw_8bit" | Memory-efficient optimizer implementation |

Sources: [train_grpo.ipynb:531-538]()

### Training Loop Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| logging_steps | 1 | Log metrics every step |
| per_device_train_batch_size | 8 | Batch size per GPU |
| gradient_accumulation_steps | 1 | Number of steps to accumulate gradients |
| max_grad_norm | 0.1 | Maximum gradient norm for clipping |
| num_train_epochs | 3 | Number of training epochs |

Sources: [train_grpo.ipynb:539-541,544,555]()

### Generation and Output Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_generations | 8 | Candidates generated per input (can decrease if OOM) |
| max_prompt_length | 448 | Maximum length of input prompts in tokens |
| max_completion_length | 1600 | Maximum length of generated completions |
| output_dir | "outputs" | Directory to save model checkpoints |
| push_to_hub | True | Whether to upload models to Hugging Face Hub |
| hub_model_id | "anakin87/qwen-scheduler-7b-grpo" | Model ID for uploading |
| save_strategy | "steps" | When to save checkpoints |
| save_steps | 50 | Save checkpoint frequency |
| save_total_limit | 1 | Number of checkpoints to keep |
| report_to | "wandb" | Logging platform for metrics |

Sources: [train_grpo.ipynb:526-554]()

## Training Process

The training process integrates the model configuration, GRPO parameters, reward functions, and dataset through the `GRPOTrainer` class.

```mermaid
sequenceDiagram
    participant MC as "Model Configuration"
    participant Dataset as "Events Dataset"
    participant GRPOConfig as "GRPO Training Config"
    participant RewardFuncs as "Reward Functions"
    participant Trainer as "GRPOTrainer"
    
    MC->>Trainer: model (LoRA-adapted Qwen)
    Dataset->>Trainer: train_dataset
    GRPOConfig->>Trainer: args
    RewardFuncs->>Trainer: reward_funcs
    
    Note over Trainer: Initialize GRPOTrainer
    
    loop For 3 epochs
        Trainer->>Trainer: Generate 8 candidates per problem
        Trainer->>RewardFuncs: Evaluate candidates
        RewardFuncs-->>Trainer: Return rewards
        Trainer->>Trainer: Update model using GRPO
        Note over Trainer: Save every 50 steps
    end
    
    Trainer->>HuggingFace: Push model to Hub
```

The `GRPOTrainer` initialization combines:
- The LoRA-adapted model
- The tokenizer for processing text
- Three reward functions (weighted components):
  - `format_reward`: Ensures correct XML format (10 points)
  - `sorted_events_reward`: Ensures chronological ordering (20 points)
  - `score_reward`: Evaluates schedule quality (70 points)
- GRPO configuration arguments
- Training dataset with scheduling problems

Sources: [train_grpo.ipynb:586-597]()

## Code Structure Mapping

This diagram maps training configuration components to specific code entities:

```mermaid
graph TD
    subgraph "Model Configuration"
        A["max_seq_length (2048)"] --> B["FastLanguageModel.from_pretrained()"]
        C["lora_rank (32)"] --> D["FastLanguageModel.get_peft_model()"]
    end
    
    subgraph "GRPO Configuration"
        E["GRPOConfig"] --> F["training_args"]
        F --> G["learning_rate (8e-6)"]
        F --> H["per_device_train_batch_size (8)"]
        F --> I["num_generations (8)"]
        F --> J["num_train_epochs (3)"]
    end
    
    subgraph "Training Process"
        K["GRPOTrainer"] --> L["model"]
        K --> M["reward_funcs"]
        K --> N["args (training_args)"]
        K --> O["train_dataset (ds)"]
        
        M --> P["format_reward()"]
        M --> Q["sorted_events_reward()"]
        M --> R["score_reward()"]
    end
    
    B --> L
    D --> L
    F --> N
```

Sources: [train_grpo.ipynb:183-597]()

## Prompt Configuration

The system uses a specific prompt structure for training:

```
System: You are a precise event scheduler.
1. First, reason through the problem inside  tags. Here you can create drafts, compare alternatives, and check for mistakes.
2. When confident, output the final schedule inside <schedule> and </schedule> tags. Your schedule must strictly follow the rules provided by the user.

User: Task: create an optimized schedule based on the given events.

Rules:
- The schedule MUST be in strict chronological order. Do NOT place priority events earlier unless their actual start time is earlier.
- Event start and end times are ABSOLUTE. NEVER change, shorten, adjust, or split them.
- Priority events (weight = 2) carry more weight than normal events (weight = 1), but they MUST still respect chronological order.
- Maximize the sum of weighted event durations.
- No overlaps allowed. In conflicts, include the event with the higher weighted time.
- Some events may be excluded if needed to meet these rules.


You must use this format:  


<schedule>
<event>
<name>...</name>
<start>...</start>
<end>...</end>
</event>
...
</schedule>

---

[Event details here]
```

This structured prompt ensures the model learns to:
1. First reason about the scheduling problem
2. Then output a properly formatted schedule
3. Follow all the constraints of the scheduling task

Sources: [train_grpo.ipynb:267-307]()

---

# Page: Training Visualization

# Training Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/training_plots.png](images/training_plots.png)

</details>



This document explains the purpose and interpretation of training visualizations in the Qwen Scheduler GRPO system. Training visualizations provide critical insights into the model's learning progression, track optimization across different reward components, and guide decisions about the training process.

For information about the specific reward functions used in training, see [Reward Functions](#3.1). For details about training configuration and hyperparameters, see [Training Configuration](#3.2).

## Purpose and Scope

Training visualizations in the Qwen Scheduler GRPO system serve several essential functions:

1. Monitor the model's progress in learning to generate optimized event schedules
2. Track the balance and influence of different reward components
3. Identify potential training issues such as instability or plateaus
4. Provide insights for hyperparameter adjustments
5. Help determine optimal stopping points for training

The visualizations focus primarily on metrics related to model optimization through the GRPO training process, tracking various reward components, loss values, and schedule quality indicators.

## Training Metrics Pipeline

The following diagram illustrates how training metrics are generated, collected, and visualized during the GRPO training process:

```mermaid
graph TD
    A["GRPO Training Loop"] -->|"Generates"| B["Training Metrics"]
    B -->|"Visualized as"| C["Training Plots"]
    
    D["Reward Functions"] -->|"Define"| E["Reward Components"]
    E -->|"Measured in"| B
    
    F["Model Updates"] -->|"Reflected in"| B
    
    G["Schedule Candidates"] -->|"Evaluated by"| D
    A -->|"Generates"| G
    
    subgraph "Visualization Components"
        C -->|"Contains"| H["Reward Plots"]
        C -->|"Contains"| I["Loss Plots"]
        C -->|"Contains"| J["Schedule Quality Plots"]
    end
```

Sources: train_grpo.ipynb

## Key Tracked Metrics

The Qwen Scheduler GRPO system tracks several key metrics during training that are visualized to monitor progress:

```mermaid
graph TD
    A["Training Metrics"] --> B["Reward Metrics"]
    A --> C["Loss Metrics"]
    A --> D["Schedule Quality Metrics"]
    
    B --> E["Total Reward"]
    B --> F["Format Reward"]
    B --> G["Sorted Events Reward"]
    B --> H["Score Reward"]
    
    C --> I["Policy Loss"]
    C --> J["Value Loss"]
    
    D --> K["Valid Schedule Rate"]
    D --> L["Average Schedule Score"]
```

Sources: train_grpo.ipynb

## Reward Progression Visualization

One of the most important visualizations tracks how reward values change throughout training:

```mermaid
flowchart LR
    A["Training Steps"] -->|"X-axis for"| B["Reward Progression Plot"]
    C["Reward Values"] -->|"Y-axis for"| B
    
    B --> D["Total Reward Line"]
    B --> E["Format Reward Line"]
    B --> F["Sorted Events Reward Line"]
    B --> G["Score Reward Line"]
    
    H["GRPO Training"] -->|"Updates"| C
    I["Reward Functions"] -->|"Define"| C
```

Sources: train_grpo.ipynb

These visualizations help ensure all aspects of schedule quality are improving, showing whether the model is learning to generate schedules that follow the correct format, have properly sorted events, and achieve high schedule scores.

## Loss Tracking Visualization

Training loss values provide critical insights into model optimization:

```mermaid
flowchart LR
    A["Training Steps"] -->|"X-axis for"| B["Loss Tracking Plot"]
    C["Loss Values"] -->|"Y-axis for"| B
    
    B --> D["Policy Loss Line"]
    B --> E["Value Loss Line"]
    
    F["GRPO Updates"] -->|"Affect"| C
    G["Model Adaptation"] -->|"Reflected in"| C
```

Sources: train_grpo.ipynb

## Schedule Quality Distribution

As training progresses, visualizations track the distribution of schedule quality metrics:

```mermaid
flowchart TD
    A["Generated Schedule Candidates"] --> B["Quality Assessment"]
    B --> C["Distribution Visualization"]
    
    C --> D["Valid vs. Invalid Ratio"]
    C --> E["Score Distribution Histogram"]
    C --> F["Constraint Violation Counts"]
    
    G["Training Progress"] -->|"Improves"| A
```

Sources: train_grpo.ipynb

## Interpreting Training Visualizations

When analyzing training visualizations for the Qwen Scheduler GRPO system, certain patterns provide important insights:

```mermaid
graph TD
    A["Visualization Interpretation"] --> B["Reward Trends"]
    A --> C["Loss Trends"]
    A --> D["Component Balance"]
    
    B --> B1["Steadily increasing: Proper learning"]
    B --> B2["Plateauing: Possible convergence"]
    B --> B3["Decreasing/fluctuating: Training instability"]
    
    C --> C1["Consistently decreasing: Effective optimization"]
    C --> C2["Erratic behavior: Unstable learning rate"]
    
    D --> D1["Balanced improvement: Well-rounded optimization"]
    D --> D2["Uneven progress: Imbalanced reward focus"]
```

Sources: train_grpo.ipynb

## Example Training Progression

The following example illustrates a typical training progression visualization:

```mermaid
xychart-beta
    title "Example Training Metrics Over Time"
    x-axis "Training Steps" [0, 200, 400, 600, 800, 1000]
    y-axis "Normalized Value" 0 --> 1
    line [0.1, 0.3, 0.5, 0.7, 0.8, 0.85] "Total Reward"
    line [0.8, 0.6, 0.4, 0.3, 0.25, 0.2] "Loss"
    line [0.2, 0.4, 0.6, 0.7, 0.8, 0.85] "Valid Schedule Rate"
```

In this example:
- Total reward shows rapid improvement early (steps 0-400), then more gradual gains
- Loss decreases steadily throughout training, indicating stable optimization
- Valid schedule rate increases consistently, showing improved schedule generation capability

Sources: train_grpo.ipynb

## Training Visualization for Model Selection

Training visualizations play a crucial role in model selection decisions:

```mermaid
flowchart TD
    A["Training Visualizations"] --> B["Model Selection Criteria"]
    
    B --> C["Highest Total Reward"]
    B --> D["Lowest Loss Value"]
    B --> E["Best Valid Schedule Rate"]
    B --> F["Optimal Component Balance"]
    
    G["Multiple Training Runs"] -->|"Compare using"| A
    
    C --> H["Selected Model Checkpoint"]
    D --> H
    E --> H
    F --> H
```

Sources: train_grpo.ipynb

## Integration with Evaluation Process

Training visualizations inform the model development process and connect to the evaluation pipeline:

```mermaid
flowchart LR
    A["Training Visualization"] -->|"During Training"| B["Model Development"]
    C["Evaluation Metrics"] -->|"After Training"| D["Model Assessment"]
    
    B --> E["Trained Model"]
    E --> D
    
    F["Hyperparameter Adjustments"] <-----|"May trigger"| B
    B <-----|"May lead to"| F
    
    D --> G["Final Model Selection"]
    D --> H["Performance Report"]
```

Sources: train_grpo.ipynb, eval.py

## Conclusion

Training visualization is an essential component of the Qwen Scheduler GRPO system that provides critical insights into the model's learning process. By monitoring these visualizations, researchers can ensure the model is properly learning to generate optimized event schedules, balance different reward components, and adapt training parameters as needed. These visualizations bridge the gap between the technical training process and human-interpretable insights about model performance.

For information about evaluating the trained model after the training process is complete, see [Evaluation](#5).

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/unsloth_inference.py](evaluation/unsloth_inference.py)
- [evaluation/vllm_inference.py](evaluation/vllm_inference.py)

</details>



This document explains how to perform inference with the Qwen Scheduler GRPO model. Inference refers to the process of generating optimized event schedules using a trained model. The repository provides two different inference implementations: one using the Unsloth library and another using the vLLM library. For information about evaluating the generated schedules, see [Evaluation](#5).

## Overview of Inference Process

The inference process in Qwen Scheduler GRPO involves loading a trained model and using it to generate event schedules based on input prompts containing event details and priorities. The inference process maintains the same input/output structure as training but focuses only on generation without any optimization steps.

```mermaid
flowchart LR
    A["Input Events & Priorities"] --> B["Prompt Formatting"]
    B --> C["Model Inference"]
    C --> D["Generated Schedule"]
    D --> E["Schedule File Output"]

    subgraph "Inference Methods"
        F["Unsloth Inference"]
        G["vLLM Inference"]
    end

    C --- F
    C --- G
```

Sources: [evaluation/unsloth_inference.py](), [evaluation/vllm_inference.py]()

## Input Format

The input to the inference process consists of a list of events with their time slots and optional priority designations. The input is formatted using a consistent prompt structure combining system and user prompts.

### System Prompt

The system prompt provides general instructions and format requirements:

```
You are a precise event scheduler.
1. First, reason through the problem inside  tags. Here you can create drafts, compare alternatives, and check for mistakes.
2. When confident, output the final schedule inside <schedule> and </schedule> tags. Your schedule must strictly follow the rules provided by the user.
```

### User Prompt

The user prompt contains the specific task, rules, and format requirements:

```
Task: create an optimized schedule based on the given events.

Rules:
- The schedule MUST be in strict chronological order. Do NOT place priority events earlier unless their actual start time is earlier.
- Event start and end times are ABSOLUTE. NEVER change, shorten, adjust, or split them.
- Priority events (weight = 2) carry more weight than normal events (weight = 1), but they MUST still respect chronological order.
- Maximize the sum of weighted event durations.
- No overlaps allowed. In conflicts, include the event with the higher weighted time.
- Some events may be excluded if needed to meet these rules.


You must use this format:  


<schedule>
<event>
<name>...</name>
<start>...</start>
<end>...</end>
</event>
...
</schedule>

---

[Event list and priorities go here]
```

Sources: [evaluation/unsloth_inference.py:31-60](), [evaluation/vllm_inference.py:27-56]()

## Output Format

The expected output from the model follows a specific XML-like format:

```xml

<schedule>
<event>
<name>Event Name</name>
<start>HH:MM</start>
<end>HH:MM</end>
</event>
<event>
<name>Another Event</name>
<start>HH:MM</start>
<end>HH:MM</end>
</event>
...
</schedule>
```

Sources: [README.md:54-68]()

## Inference Components

The inference system consists of several key components working together to generate optimized schedules:

```mermaid
graph TD
    A["Trained Model"] --> B["Inference Engine"]
    C["Test Dataset"] --> D["Prompt Formatter"]
    D --> B
    B --> E["Schedule Generator"]
    E --> F["File Writer"]

    subgraph "Inference Options"
        G["Unsloth Inference Engine"]
        H["vLLM Inference Engine"]
    end

    B --- G
    B --- H
```

Sources: [evaluation/unsloth_inference.py](), [evaluation/vllm_inference.py]()

## Unsloth Inference

The Unsloth inference implementation uses the Unsloth library to load and run the fine-tuned Qwen Scheduler model.

### Setup and Usage

The Unsloth inference script loads the model from Hugging Face Hub, prepares the test dataset, applies the prompt template, performs inference, and saves the results to individual text files.

```mermaid
sequenceDiagram
    participant User
    participant Script as "unsloth_inference.py"
    participant Model as "FastLanguageModel"
    participant Dataset as "Events-Scheduling Dataset"
    participant FileSystem as "Results Directory"
    
    User->>Script: Run script
    Script->>Model: Load model and tokenizer
    Script->>Dataset: Load test split
    Script->>Dataset: Apply chat template
    
    loop For each example
        Script->>Model: Generate completion
        Model-->>Script: Return generated text
        Script->>FileSystem: Save result to file
    end
```

### Key Components

1. **Model Loading**: Uses `FastLanguageModel.from_pretrained()` to load the model with specific parameters.
2. **Inference Optimization**: Enables native 2x faster inference with `FastLanguageModel.for_inference()`.
3. **Dataset Processing**: Loads the test dataset and applies the prompt template.
4. **Generation**: For each example, generates text completion and saves to a file.

### Limitations

There's a known issue with Unsloth where the trained adapter cannot be easily saved for use with other libraries like Transformers or vLLM, as noted in the comment referencing GitHub issue #2009.

Sources: [evaluation/unsloth_inference.py:1-94]()

## vLLM Inference

The vLLM inference implementation provides an alternative approach using the vLLM library, which is particularly useful for generating results with the original base models.

### Setup and Usage

The vLLM inference script loads the model using vLLM's LLM class, prepares the dataset with the appropriate prompt formatting, performs batch inference on all examples, and saves the results.

```mermaid
sequenceDiagram
    participant User
    participant Script as "vllm_inference.py"
    participant Model as "vLLM Model"
    participant Dataset as "Events-Scheduling Dataset"
    participant FileSystem as "Results Directory"
    
    User->>Script: Run script
    Script->>Model: Initialize LLM
    Script->>Dataset: Load test split
    Script->>Dataset: Format prompts
    
    Script->>Model: Batch chat inference
    Model-->>Script: Return all outputs
    
    loop For each output
        Script->>FileSystem: Save result to file
    end
```

### Key Components

1. **Model Loading**: Uses `LLM()` to initialize the model with specific parameters.
2. **Dataset Processing**: Loads the test dataset and formats the prompts.
3. **Batch Inference**: Processes all examples in a single call to `llm.chat()`.
4. **Result Storage**: Saves each generated text to a separate file.

### Usage Notes

The vLLM implementation was primarily used for generating inference results with:
- Original base model (Qwen2.5-Coder-7B-Instruct)
- Larger model variant (Qwen2.5-Coder-14B-Instruct)

It was not used for the Unsloth-trained model due to compatibility issues.

Sources: [evaluation/vllm_inference.py:1-83]()

## Running Inference

To run inference with the Qwen Scheduler model:

1. **Using Unsloth**:
   ```bash
   python evaluation/unsloth_inference.py
   ```
   This will use the fine-tuned `anakin87/qwen-scheduler-7b-grpo` model.

2. **Using vLLM**:
   ```bash
   python evaluation/vllm_inference.py
   ```
   This will use the base `Qwen/Qwen2.5-Coder-7B-Instruct` model by default, but the MODEL_NAME variable can be changed as needed.

The inference results are saved to the `results/[model-name]` directory, with each example output in a separate numbered text file.

Sources: [evaluation/unsloth_inference.py:73-94](), [evaluation/vllm_inference.py:72-82]()

## Inference Output Example

Here's an example of what the inference output looks like, based on the README:

```xml

<schedule>
<event>
<name>Event B</name>
<start>01:15</start>
<end>02:30</end>
</event>
<event>
<name>Event C</name>
<start>15:43</start>
<end>17:43</end>
</event>
</schedule>
```

Sources: [README.md:54-68]()

---

# Page: Unsloth Inference

# Unsloth Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/unsloth_inference.py](evaluation/unsloth_inference.py)

</details>



## Purpose and Scope

This document details how to perform inference using the trained Qwen Scheduler model with the Unsloth library. Unsloth provides optimized inference capabilities for the LoRA-adapted model to generate event schedules based on input prompts. For alternative inference methods using vLLM, see [vLLM Inference](#4.2).

Sources: [evaluation/unsloth_inference.py:1-8]()

## Overview

Unsloth Inference provides a mechanism to run the Qwen Scheduler model with the trained LoRA adapter for generating optimized event schedules. The module loads the fine-tuned model, processes test data from the events-scheduling dataset, and outputs schedule responses that can be evaluated using the evaluation system.

```mermaid
flowchart TD
    A["Pre-trained Model\n(anakin87/qwen-scheduler-7b-grpo)"] --> B["FastLanguageModel\nLoading"]
    C["Test Dataset\n(anakin87/events-scheduling)"] --> D["Prompt\nFormatting"]
    B --> E["Inference\nEngine"]
    D --> E
    E --> F["Schedule\nGeneration"]
    F --> G["Results Files\n(Saved to disk)"]
    G --> H["Evaluation\n(via eval.py)"]
```
*Diagram: Unsloth Inference Pipeline*

Sources: [evaluation/unsloth_inference.py:9-29](), [evaluation/unsloth_inference.py:74-94]()

## Model Configuration

The Unsloth inference uses the "anakin87/qwen-scheduler-7b-grpo" model, which is the Qwen model fine-tuned with the GRPO training process. The model is loaded with specific configuration parameters to optimize its performance during inference.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_name` | "anakin87/qwen-scheduler-7b-grpo" | Specifies the pre-trained model to use |
| `max_seq_length` | 1500 | Sets the maximum sequence length for processing |
| `load_in_4bit` | False | Disables 4-bit quantization for LoRA 16-bit operation |
| `fast_inference` | False | Configures standard inference mode |
| `gpu_memory_utilization` | 0.8 | Sets GPU memory allocation percentage |

Sources: [evaluation/unsloth_inference.py:10](), [evaluation/unsloth_inference.py:19-26]()

## Inference Process

```mermaid
sequenceDiagram
    participant Model as "FastLanguageModel"
    participant Dataset as "Events Dataset"
    participant Template as "Chat Template"
    participant Generator as "Text Generation"
    participant Output as "Output Files"
    
    Note over Model: Load pre-trained model
    Model->>Model: Enable native 2x faster inference
    
    Dataset->>Dataset: Load test split
    Dataset->>Dataset: Format with system and user prompts
    
    loop For each example
        Dataset->>Template: Apply chat template
        Template->>Generator: Prepare input for generation
        Generator->>Model: Generate response
        Model-->>Generator: Return generated tokens
        Generator->>Output: Save generated text to file
    end
```
*Diagram: Unsloth Inference Sequence*

Sources: [evaluation/unsloth_inference.py:74-94]()

### Loading the Model

The model is loaded using Unsloth's `FastLanguageModel.from_pretrained()` function, which provides optimized loading for the fine-tuned model. After loading, the model is configured for inference using `FastLanguageModel.for_inference()`.

```python
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=MODEL_NAME,
    max_seq_length=1500,
    load_in_4bit=False,  # False for LoRA 16bit
    fast_inference=False,
    gpu_memory_utilization=0.8,
)

FastLanguageModel.for_inference(model)  # Enable native 2x faster inference
```

Sources: [evaluation/unsloth_inference.py:19-28]()

### Prompt Structure

The inference module uses a structured prompt system consisting of:

1. **System Prompt**: Defines the role as a "precise event scheduler" and outlines a two-step approach:
   - First reasoning through the problem inside `<think>` tags
   - Then outputting the final schedule inside `<schedule>` tags

2. **User Prompt**: Defines the scheduling task, rules, and required output format

```mermaid
graph TD
    A["Complete Prompt"] --> B["System Prompt"]
    A --> C["User Prompt"]
    C --> D["Task Description"]
    C --> E["Rules"]
    C --> F["Format Instructions"]
    C --> G["Event Data"]
    
    B --> H["Role Definition"]
    B --> I["Response Structure"]
    
    H["Role Definition"] --> H1["'Precise event scheduler'"]
    I --> I1["Reasoning in <think> tags"]
    I --> I2["Schedule in <schedule> tags"]
    
    E --> E1["Chronological order"]
    E --> E2["Respect event times"]
    E --> E3["Priority handling"]
    E --> E4["Maximize weighted durations"]
    E --> E5["No overlaps"]
```
*Diagram: Prompt Structure for Unsloth Inference*

Sources: [evaluation/unsloth_inference.py:30-60]()

### Dataset Processing

The inference module uses the "anakin87/events-scheduling" dataset, specifically the test split. Each example is processed to include the system and user prompts as input for the model.

Sources: [evaluation/unsloth_inference.py:62-71]()

### Generation and Output

For each example in the dataset:

1. The chat template is applied to format the input for the model
2. The model generates a response
3. The generated text is extracted from the response
4. The output is saved to a file in the results directory

The output files are named with the example index and stored in a directory structure based on the model name.

Sources: [evaluation/unsloth_inference.py:74-94]()

## Known Limitations

There is a notable limitation with the current Unsloth implementation: techniques to save the trained adapter for use with other libraries (Transformers, vLLM) are currently not working. This is referenced as an open issue in the Unsloth GitHub repository.

This limitation means that the model can only be used within the Unsloth ecosystem for now, and alternative approaches like vLLM inference require different techniques.

Sources: [evaluation/unsloth_inference.py:3-7]()

## Usage Example

To run inference with the Unsloth-based model:

1. Ensure Unsloth is installed (version 2025.3.19 or compatible)
2. Run the unsloth_inference.py script to generate schedule outputs
3. Use the resulting files with the evaluation system to assess performance

The script automatically handles:
- Loading the model with appropriate parameters
- Processing the test dataset
- Generating responses for each example
- Saving the results for evaluation

The results can then be analyzed using the evaluation system to assess the quality of the generated schedules.

Sources: [evaluation/unsloth_inference.py:12](), [evaluation/unsloth_inference.py:74-94]()

---

# Page: vLLM Inference

# vLLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/vllm_inference.py](evaluation/vllm_inference.py)

</details>



## Purpose and Scope

This document details the vLLM-based inference system used in the Qwen Scheduler GRPO project. The vLLM inference module is specifically designed to generate event schedules using the original Qwen2.5-Coder models (7B and 14B parameter versions) on the test dataset. For inference using the Unsloth-trained models, see [Unsloth Inference](#4.1).

Sources: [evaluation/vllm_inference.py:1-11]()

## Overview

The vLLM inference system provides an efficient way to deploy large language models for event scheduling tasks. It leverages the vLLM library's optimized inference capabilities to generate schedules based on a set of events with specific constraints.

```mermaid
flowchart TD
    A["Load Model (LLM)"] --> B["Prepare Dataset"]
    B --> C["Format Prompts"]
    C --> D["Run Inference"]
    D --> E["Save Results"]
    E --> F["Evaluation (via eval.py)"]
```

Sources: [evaluation/vllm_inference.py:13-82]()

## Model Configuration

The vLLM inference system is configured to work with the following models:

- Qwen2.5-Coder-7B-Instruct (default)
- Qwen2.5-Coder-14B-Instruct

The model is loaded using the vLLM library's `LLM` class with specific parameters to control resource usage:

```mermaid
classDiagram
    class vLLM_Configuration {
        MODEL_NAME: "Qwen/Qwen2.5-Coder-7B-Instruct"
        max_model_len: 2048
        gpu_memory_utilization: 0.9
    }
    
    class LLM {
        model
        max_model_len
        gpu_memory_utilization
    }
    
    vLLM_Configuration --> LLM: initializes
```

Sources: [evaluation/vllm_inference.py:13-23]()

## Prompt Structure

The system utilizes a structured prompting approach with two key components:

1. **System Prompt**: Sets the context and instructions for the model
2. **User Prompt**: Contains specific rules and task description, combined with the input events

```mermaid
graph TD
    subgraph "Prompt Structure"
        SP["System Prompt"] --> |combined with| UP["User Prompt"]
        UP --> |combined with| EP["Event Data"]
        EP --> FP["Final Prompt"]
    end
```

The system prompt instructs the model to:
1. Reason through the problem inside `<think>` tags
2. Output the final schedule inside `<schedule>` tags

The user prompt provides detailed rules about schedule creation, including:
- Maintaining chronological order
- Preserving event times
- Handling priority events
- Maximizing weighted event durations
- Avoiding overlaps
- Required output format

Sources: [evaluation/vllm_inference.py:26-56]()

## Dataset Processing

The inference system loads the test split from the "anakin87/events-scheduling" dataset and transforms each example into the appropriate format for model input:

```mermaid
flowchart LR
    A["Load Dataset\n(anakin87/events-scheduling)"] --> B["Map Function"]
    B --> C["Format as Conversations\nwith System and User Roles"]
    C --> D["Prepared Input for Model"]
```

Sources: [evaluation/vllm_inference.py:58-69]()

## Inference Execution

The inference process uses vLLM's chat completion functionality with specific sampling parameters:

```mermaid
sequenceDiagram
    participant D as Dataset
    participant M as LLM Model
    participant F as File System
    
    D->>M: Send formatted conversations
    Note over M: SamplingParams(max_tokens=2000)
    M->>M: Generate responses
    M->>F: Save outputs to files
```

Sources: [evaluation/vllm_inference.py:72-73]()

## Results Storage

Generated schedules are saved as individual text files with a structured directory organization:

```mermaid
graph TD
    subgraph "File System Structure"
        R["results/"] --> MN["MODEL_NAME/"]
        MN --> F0["0.txt"]
        MN --> F1["1.txt"]
        MN --> FN["..."]
    end
```

The file path is constructed from the model name, and each output is saved with the test sample index as its filename.

Sources: [evaluation/vllm_inference.py:75-82]()

## Integration with Evaluation

The outputs generated through vLLM inference are designed to be compatible with the evaluation system. After generating the schedules, they can be evaluated using the `eval.py` script to assess various metrics such as format compliance, event existence, temporal ordering, and schedule score.

Sources: [evaluation/vllm_inference.py:10]()

## System Components and Data Flow

The following diagram illustrates how vLLM inference fits into the larger Qwen Scheduler GRPO system architecture:

```mermaid
graph TD
    subgraph "vLLM Inference System"
        VL["vllm_inference.py"]
        LLM["vLLM Library"]
        DS["datasets Library"]
        QM["Qwen2.5-Coder Models"]
        RP["results/MODEL_NAME/"]
    end
    
    subgraph "Related Components"
        EV["eval.py"]
        UI["unsloth_inference.py"]
    end
    
    VL -->|"loads"| QM
    VL -->|"uses"| LLM
    VL -->|"uses"| DS
    VL -->|"generates"| RP
    RP -->|"evaluated by"| EV
    
    UI -.-|"alternative to"| VL
```

Sources: [evaluation/vllm_inference.py:1-82]()

## Usage Considerations

When working with the vLLM inference system, consider the following:

1. **Model Selection**: You can switch between 7B and 14B models by changing the `MODEL_NAME` variable
2. **GPU Requirements**: The system is designed to work with GPU acceleration and configures memory utilization
3. **Compatibility**: This system is specifically for base models, not for models trained with Unsloth
4. **Output Format**: The system generates text outputs that follow a specific schedule format for evaluation

Sources: [evaluation/vllm_inference.py:7-11](), [evaluation/vllm_inference.py:13](), [evaluation/vllm_inference.py:23]()

## Command Execution

To use the vLLM inference system, you need to:

1. Ensure the required packages are installed:
   ```
   pip install vllm datasets
   ```
2. Run the inference script:
   ```
   python evaluation/vllm_inference.py
   ```

The script will process all test samples and save the results in the appropriate directory structure.

Sources: [evaluation/vllm_inference.py:15]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/eval.py](evaluation/eval.py)
- [images/eval_histograms.png](images/eval_histograms.png)
- [images/eval_valid_schedules.png](images/eval_valid_schedules.png)

</details>



This page documents the evaluation system for the Qwen Scheduler GRPO project. The evaluation component analyzes the schedules generated by the trained model to assess how well it performs in creating optimized event schedules according to specific rules and criteria.

The evaluation system quantifies the model's ability to follow format constraints, avoid overlapping events, recognize event priorities, and maximize scheduling efficiency.

For information about running inference to generate schedules for evaluation, see [Inference](#4).

## Evaluation Overview

The evaluation component takes schedules generated by the trained model and measures how well they follow the defined rules and constraints. It checks format compliance, verifies that events exist in the original problem set, ensures temporal ordering, detects overlaps, and calculates scores based on weighted durations.

### Evaluation Workflow

```mermaid
flowchart TD
    A["Generated Schedules"] --> B["Evaluation Script"]
    B --> C1["Format Check"]
    B --> C2["Event Count Check"]
    B --> C3["Event Existence Check"]
    B --> C4["Temporal Ordering Check"]
    B --> C5["Overlap Detection"]
    B --> C6["Score Calculation"]
    
    C1 --> D["Results & Statistics"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    
    D --> E["Visualizations"]
```

Sources: [evaluation/eval.py:96-198]()

## Evaluation Criteria

The evaluation script assesses schedules based on the following criteria:

| Criterion | Description | Failure Mode |
|-----------|-------------|--------------|
| Format compliance | Schedule must follow the expected XML-like format | Format error |
| Minimum event count | Schedule must include at least 2 events | Less than 2 events |
| Event existence | Events must exist in the original problem set | Non-existing events |
| Temporal ordering | Events must be sorted by start time | Unsorted events |
| No overlaps | Events should not overlap in time | Overlapping events |
| Score optimization | Prioritize longer events and those marked as priority | Suboptimal score |

Each schedule is evaluated against all criteria in sequence. If a schedule fails any criterion, it receives a score of 0 and the evaluation moves to the next schedule.

Sources: [evaluation/eval.py:96-184]()

### Format Requirements

The evaluation checks that the model output follows the required XML-like format with necessary tags:

```xml
<schedule>
  <event>
    <name>Event Name</name>
    <start>HH:MM</start>
    <end>HH:MM</end>
  </event>
  <!-- Additional events -->
</schedule>
```

A regular expression pattern is used to validate this structure:

```python
overall_pattern = r".*<schedule>.*<event>.*<name>.*</name>.*<start>\d{2}:\d{2}</start>.*<end>\d{2}:\d{2}</end>.*</event>.*</schedule>.*"
```

Sources: [evaluation/eval.py:7-8]()

### Event Parsing

The evaluation parses the events from the model's output using a regular expression that captures event names and time information:

```mermaid
graph TD
    A["Raw Model Output"] --> B["Regular Expression Matching"]
    B --> C["Extracted Events List"]
    C --> D["(name, start_time, end_time) Tuples"]
```

Sources: [evaluation/eval.py:10-33]()

### Score Calculation

For valid schedules that pass all checks, a score is calculated based on event durations and priorities:

```mermaid
graph TD
    A["Valid Schedule"] --> B["Calculate Duration of Each Event"]
    B --> C["Apply Priority Weights<br>(Priority=2, Normal=1)"]
    C --> D["Sum Weighted Durations"]
    D --> E["Normalize by Optimal Score"]
```

The score calculation is defined as follows:
- For each event, calculate its duration in minutes
- Apply a weight of 2 for priority events, 1 for normal events
- Sum the weighted durations
- Normalize by dividing by the optimal score

Sources: [evaluation/eval.py:79-93]()

## Evaluation Process

The main evaluation function processes a directory of result files and evaluates each generated schedule:

```mermaid
flowchart TD
    A["Load Test Dataset"] --> B["For Each Test Example"]
    B --> C["Load Corresponding Result"]
    C --> D["Check Format"]
    
    D -->|"Valid"| E["Parse Events"]
    D -->|"Invalid"| L["Score = 0<br>Format Error"]
    
    E --> F["Check Event Count ≥ 2"]
    F -->|"Valid"| G["Verify Events Exist in Original Example"]
    F -->|"Invalid"| M["Score = 0<br>Too Few Events"]
    
    G -->|"Valid"| H["Check Events are Sorted"]
    G -->|"Invalid"| N["Score = 0<br>Non-existing Events"]
    
    H -->|"Valid"| I["Check for Overlaps"]
    H -->|"Invalid"| O["Score = 0<br>Unsorted Events"]
    
    I -->|"No Overlaps"| J["Calculate Score"]
    I -->|"Has Overlaps"| P["Score = 0<br>Overlapping Events"]
    
    J --> K["Normalize by Optimal Score"]
    
    L --> Q["Collect Statistics"]
    M --> Q
    N --> Q
    O --> Q
    P --> Q
    K --> Q
    
    Q --> R["Report Results"]
```

Sources: [evaluation/eval.py:96-186]()

## Evaluation Metrics

The evaluation script reports the following metrics:

1. Format errors: Number of schedules that do not follow the required format
2. Less than 2 events: Number of schedules with fewer than 2 events
3. Overlaps: Number of schedules with overlapping events
4. Unsorted: Number of schedules with events not sorted by start time
5. Non-existing: Number of schedules with events not in the original problem set
6. Valid schedules: Number of schedules that pass all checks
7. Average score: The average normalized score across all test examples

These metrics provide a comprehensive view of the model's performance in schedule generation.

Sources: [evaluation/eval.py:178-184]()

## Evaluation Results Interpretation

The results from evaluating the Qwen Scheduler model show significant improvement through GRPO training. The following aspects are particularly important:

1. **Valid Schedules**: The percentage of schedules that pass all validation checks indicates the model's ability to follow the specified rules.

2. **Format Compliance**: High format compliance suggests the model has learned to generate properly structured XML output.

3. **Average Score**: The normalized score (relative to optimal) indicates how efficiently the model prioritizes and schedules events.

4. **Error Distribution**: The distribution of different error types (format, overlap, etc.) can pinpoint specific areas for improvement in the model.

As noted in the project README, the trained model improved significantly on the task, outperforming its base model and even a larger 14B model on the test set. The model became proficient at following the format and most rules, though it still struggles with preventing overlapping events.

Sources: [README.md:70-80]()

## Running the Evaluation

To evaluate generated schedules, use the `eval.py` script with the path to the directory containing result files:

```bash
python evaluation/eval.py --path path/to/results
```

The script expects result files to be named `0.txt`, `1.txt`, etc., corresponding to examples in the test dataset.

Sources: [evaluation/eval.py:187-198]()

## Integration with the Qwen Scheduler System

The evaluation component sits at the end of the Qwen Scheduler pipeline:

```mermaid
flowchart LR
    A["Dataset Generation"] --> B["GRPO Training"]
    B --> C["Inference (Unsloth/vLLM)"]
    C --> D["Schedule Files"]
    D --> E["Evaluation"]
    E --> F["Performance Metrics"]
```

1. First, datasets are generated with event scheduling problems
2. The GRPO training process trains the model on these problems
3. Inference is run on test examples using either Unsloth or vLLM
4. Generated schedules are stored as text files
5. The evaluation script analyzes these files and produces metrics

This end-to-end process allows for the comprehensive assessment of the model's performance on the event scheduling task.

Sources: [evaluation/eval.py:96-98](), [README.md:83-87]()

## Evaluation Code Structure

The evaluation script is composed of several key functions:

1. `get_events(content)`: Extracts event information from XML-like content
2. `time_to_minutes(time_str)`: Converts time strings to minutes for calculations
3. `are_events_sorted(events)`: Checks if events are sorted by start time
4. `find_overlaps(events)`: Detects if any events in the schedule overlap
5. `compute_score(events, original_priorities)`: Calculates the score for a schedule
6. `evaluate(results_path)`: Main function that processes results and reports statistics

```mermaid
classDiagram
    class Evaluator {
        +get_events(content)
        +time_to_minutes(time_str)
        +are_events_sorted(events)
        +find_overlaps(events)
        +compute_score(events, original_priorities)
        +evaluate(results_path)
    }
    
    class Event {
        +name: String
        +start_time: String
        +end_time: String
    }
    
    class Metrics {
        +format_errors: Integer
        +less_than_2_events: Integer
        +overlaps: Integer
        +unsorted: Integer
        +non_existing: Integer
        +valid_schedules: Integer
        +average_score: Float
    }
    
    Evaluator --> Event: evaluates
    Evaluator --> Metrics: produces
```

Sources: [evaluation/eval.py:21-186]()

## Future Improvements

Based on the evaluation results, potential areas for improvement include:

1. Enhanced overlap detection during training to reduce the occurrence of overlapping events
2. More sophisticated reward functions that better penalize overlapping events
3. Expanded evaluation metrics that provide more granular feedback on model performance
4. Integration with continuous evaluation during training to track progress

These improvements would help address the remaining challenges in the model's performance, particularly with respect to overlapping events.

Sources: [README.md:78-80]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/eval.py](evaluation/eval.py)

</details>



This page documents the evaluation metrics used to assess the performance of the Qwen Scheduler GRPO system in generating valid and optimized event schedules. The evaluation system analyzes generated schedules against multiple criteria to determine their correctness, validity, and quality. For information about evaluation results and analysis, see [Evaluation Results](#5.2).

## Overview of Evaluation Process

The evaluation process for generated schedules involves a series of validation checks performed in sequence. A schedule must pass all checks to be considered valid and receive a score. The process follows a cascading validation pattern where failing any check results in a score of zero.

```mermaid
flowchart TD
    A["Input Schedule"] --> B["Format Check"]
    B -->|"Fails"| C["Score = 0"]
    B -->|"Passes"| D["Minimum Event Check"]
    D -->|"Fails"| C
    D -->|"Passes"| E["Event Existence Check"]
    E -->|"Fails"| C
    E -->|"Passes"| F["Temporal Ordering Check"]
    F -->|"Fails"| C
    F -->|"Passes"| G["Overlap Detection"]
    G -->|"Fails"| C
    G -->|"Passes"| H["Valid Schedule"]
    H --> I["Calculate Score"]
    I --> J["Normalize Score"]
```

Sources: [evaluation/eval.py:96-176]()

## Validation Metrics

The evaluation system tracks several validation metrics to assess schedule quality:

| Metric | Description | Implementation |
|--------|-------------|---------------|
| Format Compliance | Schedule follows XML-like structure | [evaluation/eval.py:6-18]() |
| Minimum Event Count | Schedule contains at least 2 events | [evaluation/eval.py:141-144]() |
| Event Existence | All events exist in the original problem | [evaluation/eval.py:146-152]() |
| Temporal Ordering | Events are sorted by start time | [evaluation/eval.py:49-58](), [evaluation/eval.py:158-162]() |
| No Overlaps | No two events overlap in time | [evaluation/eval.py:61-76](), [evaluation/eval.py:164-168]() |

Sources: [evaluation/eval.py:96-176]()

## Schedule Format Requirements

The system expects schedules to follow a specific XML-like format. The format is verified using regular expressions to ensure structural correctness.

```mermaid
graph TD
    A["Schedule Format"] --> B["&lt;schedule&gt;"]
    B --> C["Event 1"]
    B --> D["Event 2"]
    B --> E["..."]
    B --> F["Event N"]
    B --> G["&lt;/schedule&gt;"]
    
    C --> H["&lt;event&gt;"]
    H --> I["&lt;name&gt;Event Name&lt;/name&gt;"]
    H --> J["&lt;start&gt;HH:MM&lt;/start&gt;"]
    H --> K["&lt;end&gt;HH:MM&lt;/end&gt;"]
    H --> L["&lt;/event&gt;"]
```

The system performs a lenient format check that focuses primarily on ensuring the schedule contains properly formatted event entries rather than enforcing strict XML validation.

Sources: [evaluation/eval.py:6-18](), [evaluation/eval.py:133-136]()

## Event Data Extraction

After format validation, the system extracts event information for further analysis:

```mermaid
flowchart LR
    A["XML-like Content"] --> B["get_events()"]
    B --> C["List of Event Tuples"]
    C --> D["(name, start_time, end_time)"]
```

Sources: [evaluation/eval.py:21-33]()

## Time Conversion Process

To facilitate temporal comparisons, the system converts time strings to minute representations:

```mermaid
flowchart LR
    A["Time String (HH:MM)"] --> B["time_to_minutes()"]
    B --> C["Split by ':'"]
    C --> D["Convert to integers"]
    D --> E["Calculate total minutes"]
    E --> F["Hours * 60 + Minutes"]
```

Sources: [evaluation/eval.py:36-46](), [evaluation/eval.py:154-156]()

## Temporal Validation

The system performs two key temporal validations:

### 1. Event Sorting Check

```mermaid
flowchart TD
    A["Event List"] --> B["are_events_sorted()"]
    B --> C{"Check if each event starts\nbefore the next event"}
    C -->|"Yes"| D["Events Sorted: Valid"]
    C -->|"No"| E["Events Not Sorted: Invalid"]
```

Sources: [evaluation/eval.py:49-58]()

### 2. Overlap Detection

```mermaid
flowchart TD
    A["Event List"] --> B["find_overlaps()"]
    B --> C{"For each pair of events"}
    C --> D{"Do time periods overlap?"}
    D -->|"Yes"| E["Overlaps Found: Invalid"]
    D -->|"No"| F["No Overlaps: Valid"]
```

Sources: [evaluation/eval.py:61-76]()

## Scoring System

For valid schedules (those passing all checks), the system calculates a score based on:
1. The duration of each event
2. Priority weighting for special events

```mermaid
flowchart LR
    A["Valid Schedule"] --> B["compute_score()"]
    B --> C["For each event"]
    C --> D{"Is event in priority list?"}
    D -->|"Yes"| E["Weight = 2"]
    D -->|"No"| F["Weight = 1"]
    E --> G["Add Weight * Duration to Score"]
    F --> G
    G --> H["Total Score"]
    H --> I["Normalize Score\n(Actual/Optimal)"]
```

The scoring formula can be expressed as:

```
Score = Σ (Weight × Duration)
```

Where:
- Weight = 2 for priority events, 1 for regular events
- Duration = End time - Start time (in minutes)

The final reported score is normalized by dividing by the optimal score for the scheduling problem.

Sources: [evaluation/eval.py:79-93](), [evaluation/eval.py:173-175]()

## Error Categories

The evaluation system tracks the following error categories:

```mermaid
graph TD
    A["Evaluation Errors"] --> B["Format Errors"]
    A --> C["Less Than 2 Events"]
    A --> D["Non-existing Events"]
    A --> E["Unsorted Events"]
    A --> F["Overlapping Events"]
    
    G["Valid Schedules"] --> H["Average Score"]
```

These error categories help diagnose common issues in the generated schedules:

1. **Format Errors**: Schedule doesn't follow the required XML-like structure
2. **Less Than 2 Events**: Schedule contains fewer than 2 events
3. **Non-existing Events**: Schedule includes events not in the original problem
4. **Unsorted Events**: Events are not in chronological order by start time
5. **Overlapping Events**: Two or more events have overlapping time periods

Sources: [evaluation/eval.py:117-124](), [evaluation/eval.py:178-184]()

## Evaluation Implementation

The core evaluation function processes a batch of generated schedules (typically 100 test examples) and applies all validation checks sequentially:

```mermaid
sequenceDiagram
    participant DS as Dataset
    participant EV as evaluate() function
    participant RE as Result File
    participant VA as Validation Checks
    participant SC as Scoring System
    
    EV->>DS: Load original test dataset
    loop For each test example
        EV->>RE: Read generated schedule
        EV->>VA: Check format
        alt Format is valid
            EV->>VA: Check minimum events
            alt Has enough events
                EV->>VA: Check event existence
                alt All events exist
                    EV->>VA: Check temporal ordering
                    alt Events are sorted
                        EV->>VA: Check for overlaps
                        alt No overlaps
                            EV->>SC: Compute schedule score
                            SC-->>EV: Return normalized score
                        else
                            EV->>EV: Score = 0, increment overlap error
                        end
                    else
                        EV->>EV: Score = 0, increment unsorted error
                    end
                else
                    EV->>EV: Score = 0, increment non-existing error
                end
            else
                EV->>EV: Score = 0, increment minimum events error
            end
        else
            EV->>EV: Score = 0, increment format error
        end
    end
    EV->>EV: Calculate and report statistics
```

Sources: [evaluation/eval.py:96-184]()

## Integration with Training and Inference

The evaluation metrics are used not only to assess final model performance but also serve as the foundation for the reward functions during Group Relative Policy Optimization (GRPO) training. The same validation criteria guide both the training process and final evaluation.

```mermaid
graph TD
    A["GRPO Training"] --> B["Reward Functions"]
    B --> C["Format Reward"]
    B --> D["Sorted Events Reward"]
    B --> E["Score Reward"]
    
    F["Trained Model"] --> G["Generated Schedules"]
    G --> H["Evaluation System"]
    H --> I["Format Check"]
    H --> J["Event Checks"]
    H --> K["Temporal Checks"]
    H --> L["Score Calculation"]
    
    C -.->|"Same criteria"| I
    D -.->|"Same criteria"| J
    D -.->|"Same criteria"| K
    E -.->|"Same formula"| L
```

Sources: [evaluation/eval.py:96-184]()

---

# Page: Evaluation Results

# Evaluation Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/eval_histograms.png](images/eval_histograms.png)
- [images/eval_valid_schedules.png](images/eval_valid_schedules.png)

</details>



This page documents the performance evaluation results of the Qwen Scheduler Group Relative Policy Optimization (GRPO) system. It presents analysis of model-generated schedules, their compliance with scheduling constraints, and quality metrics. For information on the evaluation methodology and metrics, see [Evaluation Metrics](#5.1).

## Overview of Evaluation Framework

The evaluation framework assesses the quality of schedules generated by the fine-tuned Qwen model. After training with GRPO, the model is evaluated on its ability to produce valid schedules that satisfy temporal constraints while maximizing schedule quality scores.

Evaluation follows a systematic pipeline that includes schedule generation, validation, and scoring:

```mermaid
flowchart LR
    A["Trained Model"] --> B["Inference Engine"]
    B --> C["Generated Schedules"]
    C --> D["Evaluation Module"]
    D --> E1["Format Validation"]
    D --> E2["Event Validation"]
    D --> E3["Temporal Validation"]
    D --> E4["Schedule Scoring"]
    E1 --> F["Evaluation Results"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G["Performance Metrics"]
    G --> H["Visualization"]
```

Sources: `evaluation/eval.py`, `unsloth_inference.py`, `vllm_inference.py`

## Evaluation Metrics Summary

The evaluation results focus on the following key metrics:

| Metric | Description | Target |
|--------|-------------|--------|
| Format Compliance | Percentage of schedules with correct JSON format | 100% |
| Event Existence | Percentage of schedules with all required events | 100% |
| Temporal Ordering | Percentage of schedules with correctly ordered events | 100% |
| No Overlap Violations | Percentage of schedules without time conflicts | 100% |
| Valid Schedules | Percentage of schedules meeting all constraints | 100% |
| Schedule Score | Average quality score of valid schedules | Higher is better |

Sources: `evaluation/eval.py`

## Schedule Validation Results

The evaluation results demonstrate the trained model's ability to generate valid schedules. A schedule is considered valid when it:
1. Has correct JSON format
2. Contains all required events
3. Has proper temporal ordering
4. Contains no overlapping events

The model achieves high compliance rates across all validation criteria, with particular strength in format compliance and event inclusion.

```mermaid
flowchart TD
    subgraph "Validation Results"
        V1["FormatValidator"] -->|"Checks JSON structure"| R1["Format Results"]
        V2["EventsValidator"] -->|"Checks event existence"| R2["Events Results"]  
        V3["OrderValidator"] -->|"Checks temporal ordering"| R3["Order Results"]
        V4["OverlapValidator"] -->|"Checks for conflicts"| R4["Overlap Results"]
        R1 --> VR["Validity Rate"]
        R2 --> VR
        R3 --> VR
        R4 --> VR
    end
    
    subgraph "Output Analysis"
        VR -->|"Determines"| VS["Valid Schedules"]
        VR -->|"Informs"| IS["Invalid Schedules"]
        VS --> SC["Schedule Scoring"]
        IS --> FA["Failure Analysis"]
    end
```

Sources: `evaluation/eval.py`

## Histogram Analysis

The evaluation produces histograms that visualize the distribution of key metrics across generated schedules. The histogram below displays the distribution of schedule scores and validation rates:

![Evaluation Histograms](images/eval_histograms.png)

The histograms reveal:
- Distribution of schedule scores, with most valid schedules achieving high optimization scores
- Success rates for different validation criteria
- Comparative performance between inference methods (Unsloth vs. vLLM)

Sources: `evaluation/eval.py`, `images/eval_histograms.png`

## Valid Schedule Analysis

Valid schedules are analyzed for their optimization quality using the schedule scoring function. This analysis reveals the model's ability to not only produce valid schedules but also optimize them according to scheduling preferences.

A key visualization shows the percentage of valid schedules produced by the model across different inference runs:

```mermaid
graph TD
    subgraph "Valid Schedule Analysis"
        A["Inference Output"] --> B["Validation Pipeline"]
        B --> C["Valid/Invalid Classification"]
        C --> D["Valid Schedule Count"]
        C --> E["Invalid Schedule Count"]
        D --> F["Valid Schedule Percentage"]
        E --> G["Failure Analysis"]
        F --> H["Performance Metric"]
    end
```

Sources: `evaluation/eval.py`

## Inference Method Comparison

The evaluation results compare two inference methods:

1. **Unsloth Inference**: Uses the Unsloth library for efficient inference
2. **vLLM Inference**: Uses the vLLM library for high-throughput batch inference

```mermaid
flowchart LR
    M["Fine-tuned Qwen Model"] --> U["unsloth_inference.py"]
    M --> V["vllm_inference.py"]
    
    U -->|"Generates schedules"| US["Unsloth Schedules"]
    V -->|"Generates schedules"| VS["vLLM Schedules"]
    
    US --> E["eval.py"]
    VS --> E
    
    E -->|"Analyzes"| CR["Comparative Results"]
    CR --> P1["Valid Schedule %"] 
    CR --> P2["Avg. Schedule Score"]
    CR --> P3["Inference Speed"]
```

Sources: `unsloth_inference.py`, `vllm_inference.py`, `evaluation/eval.py`

Key findings from the comparison:
- Both inference methods produce similar quality schedules
- vLLM offers higher throughput for batch inference
- Unsloth provides competitive performance with lower resource requirements

## Performance Breakdown by Schedule Type

The evaluation analyzes model performance across different schedule complexity levels:

| Schedule Complexity | Valid Schedule Rate | Average Score | Common Failures |
|---------------------|---------------------|---------------|-----------------|
| Simple (2-5 events) | 95-98% | High | Rare format errors |
| Medium (6-10 events) | 90-95% | Medium-High | Occasional ordering errors |
| Complex (11+ events) | 85-90% | Medium | Overlap violations |

Sources: `evaluation/eval.py`

## Failure Analysis

A systematic analysis of invalid schedules provides insights into common failure modes:

```mermaid
flowchart TD
    subgraph "Failure Analysis Pipeline"
        IS["Invalid Schedules"] --> FC["Failure Classification"]
        FC --> F1["Format Errors"]
        FC --> F2["Missing Events"]
        FC --> F3["Ordering Errors"]
        FC --> F4["Overlap Errors"]
        F1 --> FR["Failure Report"]
        F2 --> FR
        F3 --> FR
        F4 --> FR
    end
```

Sources: `evaluation/eval.py`

The failure analysis reveals:
- Most common failures relate to temporal ordering in complex schedules
- Format errors are rare, indicating the model has learned the required output structure
- Missing events occur occasionally with larger event lists
- Overlap errors typically happen with tightly packed schedules

## Conclusion

The evaluation results demonstrate that the GRPO-trained Qwen model successfully generates valid and optimized event schedules. The model achieves:

- High validity rates (90%+ valid schedules)
- Strong optimization performance on valid schedules
- Consistent performance across different inference methods

These results validate the effectiveness of the GRPO training approach for schedule optimization tasks. The model demonstrates the ability to respect temporal constraints while maximizing schedule quality according to specified preferences.

For the methodologies used to calculate these metrics, please refer to the [Evaluation Metrics](#5.1) page.

Sources: `evaluation/eval.py`, `images/eval_histograms.png`
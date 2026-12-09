# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



This document provides an introduction to the MEMIT (Mass-Editing Memory in a Transformer) repository, explaining its purpose, architecture, and key components. MEMIT enables efficient editing of factual knowledge stored in transformer language models, allowing for simultaneous modification of thousands of facts while maintaining model integrity.

For practical setup instructions, see [Installation & Setup](#1.1). For fundamental concepts behind model editing, see [Core Concepts](#1.2).

## Purpose and Goals

The MEMIT repository implements a system for editing factual knowledge in pre-trained language models without requiring full retraining. Its primary goals are:

1. To enable mass editing of thousands of facts simultaneously in transformer models
2. To provide tools for analyzing knowledge representation in these models
3. To evaluate editing quality through standardized metrics
4. To compare different editing approaches through a unified framework

```mermaid
graph TD
    A["MEMIT Repository"] --> B["Knowledge Editing"]
    B --> C["Mass-Edit Thousands of Facts"]
    B --> D["Preserve Model Quality"]
    B --> E["Localize Knowledge in Model"]
    A --> F["Analysis Tools"]
    F --> G["Understand Knowledge Storage"]
    F --> H["Measure Edit Quality"]
```

Sources: [README.md:1-3]()

## System Architecture

The MEMIT repository consists of several interconnected systems that work together to analyze, edit, and evaluate knowledge in transformer models:

```mermaid
flowchart TD
    A["Model Editing Algorithms"] --> B["MEMIT"]
    A --> C["ROME"]
    A --> D["Baselines (FT, MEND)"]
    
    E["Analysis Tools"] --> F["Causal Tracing"]
    E --> G["Layer Statistics"]
    
    H["Evaluation Framework"] --> I["Metrics Computation"]
    H --> J["Hyperparameter Sweep"]
    
    K["Datasets"] --> L["MultiCounterFact (MCF)"]
    K --> M["CounterFact (CF)"]
    K --> N["zsRE"]
    
    B --> H
    C --> H
    D --> H
    F --> A
    G --> A
    K --> H
```

Sources: [experiments/evaluate.py:25-31](), [README.md:7-13]()

## Key Components

### 1. Model Editing Algorithms

The repository implements several editing methods, with MEMIT being the primary contribution:

- **MEMIT**: Mass-Editing Memory in a Transformer - enables editing thousands of facts simultaneously
- **ROME**: Rank-One Model Editing - predecessor to MEMIT, focuses on single-fact editing
- **Baselines**: FT (Fine-Tuning) and MEND implementations for comparison

Each algorithm takes rewrite requests as input and produces an edited model that incorporates the requested changes while preserving other knowledge.

Sources: [experiments/evaluate.py:26-31]()

### 2. Analysis Tools

- **Causal Tracing**: Identifies how information flows through transformer layers by selectively corrupting and restoring hidden states
- **Layer Statistics**: Computes and caches statistical properties of model activations, crucial for editing methods

These tools help locate where specific factual knowledge is stored within the model's parameters.

### 3. Evaluation Framework

The evaluation system measures editing performance across multiple dimensions:

- **Rewrite Success**: Whether the edit was successful in changing the model's output
- **Generation Quality**: How natural the edited model's outputs remain
- **Model Preservation**: Whether other, unrelated knowledge is preserved

```mermaid
flowchart LR
    A["Evaluation Process"] --> B["Load Model"]
    A --> C["Load Dataset"]
    A --> D["Load Algorithm"]
    B --> E["Apply Editing Algorithm"]
    C --> E
    D --> E
    E --> F["Measure Metrics"]
    F --> G["Store Results"]
    
    H["results/ALGORITHM/run_ID/"] --> I["params.json"]
    H --> J["case_0.json...case_N.json"]
```

Sources: [experiments/evaluate.py:40-198](), [README.md:52-77]()

### 4. Datasets

The repository supports multiple datasets for editing and evaluation:

- **MultiCounterFact (MCF)**: For multiple fact editing scenarios
- **CounterFact (CF)**: For single fact editing scenarios
- **zsRE**: For question-answering based edits

These datasets provide standardized test cases for evaluating editing algorithms.

Sources: [experiments/evaluate.py:12-18](), [experiments/evaluate.py:33-37]()

## Editing Workflow

The typical workflow for editing knowledge in a model follows these steps:

```mermaid
flowchart TB
    A["1. Define Rewrite Request"] --> B["2. Load Pre-trained Model"]
    B --> C["3. Analyze Knowledge Location"]
    C --> D["4. Apply Editing Algorithm"]
    D --> E["5. Evaluate Edited Model"]
    
    subgraph "Rewrite Request Format"
        F["{
            'prompt': '{} plays the sport of',
            'subject': 'LeBron James',
            'target_new': {'str': 'football'}
        }"]
    end
    
    subgraph "Evaluation Metrics"
        G["Rewrite Success Rate"]
        H["Generation Quality"]
        I["Knowledge Retention"]
    end
    
    A --- F
    E --- G
    E --- H
    E --- I
```

Sources: [README.md:24-47](), [experiments/evaluate.py:146-198]()

## Code Organization

The repository is organized into several key modules:

- **memit/**: Core implementation of the MEMIT algorithm
- **rome/**: Implementation of the ROME algorithm
- **baselines/**: Other editing methods (FT, MEND)
- **experiments/**: Scripts for running evaluations and analyzing results
- **util/**: Utility functions for model manipulation and analysis
- **dsets/**: Dataset loading and processing

The evaluation system in `experiments/evaluate.py` serves as the main entry point for comparing different editing approaches.

Sources: [experiments/evaluate.py:1-37](), [README.md:49-77]()

## Usage Example

The MEMIT algorithm can be applied to edit factual knowledge in a model with a simple API:

```
# Define rewrite requests
request = [
    {
        "prompt": "{} plays the sport of",
        "subject": "LeBron James",
        "target_new": {
            "str": "football"
        }
    },
    {
        "prompt": "{} plays the sport of",
        "subject": "Michael Jordan",
        "target_new": {
            "str": "baseball"
        }
    },
]

# Apply MEMIT to edit the model
edited_model = apply_memit_to_model(model, tokenizer, request, hparams)
```

For full evaluation of editing algorithms, the repository provides a command-line interface:

```
python3 -m experiments.evaluate \
    --alg_name=MEMIT \
    --model_name=EleutherAI/gpt-j-6B \
    --hparams_fname=EleutherAI_gpt-j-6B.json \
    --num_edits=10000 \
    --use_cache
```

Sources: [README.md:24-60](), [experiments/evaluate.py:219-312]()

## Results and Output

The evaluation framework stores results in a structured format:

```
results/
|__ MEMIT/
    |__ run_<run_id>/
        |__ params.json
        |__ case_0.json
        |__ case_1.json
        |__ ...
        |__ case_10000.json
```

Each case file contains metrics about the edit quality, including success rate, specificity, and generation quality.

Sources: [README.md:62-77](), [experiments/evaluate.py:166-191]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/memit.yml](scripts/memit.yml)

</details>



This document provides comprehensive instructions for installing and setting up the MEMIT (Mass-Editing Memory in a Transformer) environment. These instructions will help you prepare your system to run the MEMIT algorithm for editing factual knowledge in transformer language models. For conceptual information about model editing, see [Core Concepts](#1.2).

## System Requirements

Before installing MEMIT, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        A["GPU with CUDA support"] --> B["Sufficient VRAM for LLMs<br>(e.g., 16GB+ for GPT-J-6B)"]
        C["Adequate RAM<br>(16GB+ recommended)"] --> D["Storage space for models<br>(10GB+ depending on models)"]
    end
```

Sources: [README.md:15-22]()

## Installation Process

MEMIT uses conda for managing Python, CUDA, and PyTorch dependencies, while pip handles additional packages. Here's the installation workflow:

```mermaid
flowchart TD
    A["Install Conda<br>(if not already installed)"] --> B["Set CONDA_HOME environment variable"]
    B --> C["Run setup_conda.sh script"]
    C --> D["Verify installation"]
    
    subgraph "What happens during setup"
        E["Create memit conda environment"]
        F["Install Python 3.9.7"]
        G["Install PyTorch 1.12.1<br>with CUDA 11.3"]
        H["Install required pip packages"]
    end
    
    C --> E
    E --> F
    F --> G
    G --> H
```

Sources: [README.md:15-22](), [scripts/memit.yml:1-21]()

### Step 1: Install Conda

If you don't already have Conda installed, download and install either Miniconda (minimal installation) or Anaconda (full installation):

- Miniconda: [https://docs.conda.io/en/latest/miniconda.html](https://docs.conda.io/en/latest/miniconda.html)
- Anaconda: [https://www.anaconda.com/products/distribution](https://www.anaconda.com/products/distribution)

### Step 2: Clone the Repository

```bash
git clone https://github.com/kmeng01/memit.git
cd memit
```

### Step 3: Run the Setup Script

The repository provides a setup script that creates and configures the conda environment:

```bash
CONDA_HOME=$CONDA_HOME ./scripts/setup_conda.sh
```

Replace `$CONDA_HOME` with the path to your conda installation (e.g., `~/miniconda3`).

Sources: [README.md:17-22]()

## Environment Configuration

The setup script creates a conda environment named `memit` with the following key dependencies:

| Category | Components |
|----------|------------|
| **Python** | Python 3.9.7 |
| **Deep Learning** | PyTorch 1.12.1, CUDA Toolkit 11.3 |
| **Transformers** | transformers 4.23.1, datasets 1.18.3 |
| **Math & Data Science** | scipy 1.9.2, scikit-learn 1.0.2, matplotlib 3.6.1 |
| **NLP** | spacy 3.4.1, nltk 3.7 |
| **Other** | einops 0.4.0, higher 0.2.1, hydra-core 1.2.0, jupyter 1.0.0 |

```mermaid
graph TD
    subgraph "memit Conda Environment"
        A["Python 3.9.7"] --> B["PyTorch 1.12.1<br>CUDA 11.3"]
        B --> C["Transformers 4.23.1"]
        
        A --> D["Data Science Tools<br>scipy, scikit-learn,<br>matplotlib"]
        
        A --> E["NLP Libraries<br>spacy, nltk"]
        
        A --> F["Other Dependencies<br>einops, higher,<br>hydra-core, jupyter"]
    end
```

Sources: [scripts/memit.yml:1-21]()

## Verifying the Installation

After installation, you can verify that everything is set up correctly:

1. Activate the conda environment:
   ```bash
   conda activate memit
   ```

2. Test importing key libraries:
   ```python
   python -c "import torch; import transformers; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'Transformers version: {transformers.__version__}')"
   ```

   This should display the versions and confirm CUDA is available.

## Package Dependencies in Detail

The MEMIT system relies on several key Python packages:

```mermaid
flowchart LR
    subgraph "Code Dependencies"
        A["memit Repository"] --> B["PyTorch"]
        A --> C["Transformers"]
        A --> D["Higher<br>For meta-learning"]
        A --> E["Einops<br>For tensor operations"]
        A --> F["Hydra<br>For configuration"]
        
        G["Data Processing"] --> H["Datasets"]
        G --> I["NLTK"]
        G --> J["SpaCy"]
        
        K["Analysis Tools"] --> L["SciPy"]
        K --> M["Scikit-learn"]
        K --> N["Matplotlib"]
    end
```

Sources: [scripts/memit.yml:6-21]()

## Running Basic Tests

To ensure your setup works correctly, you can try running the MEMIT algorithm demo notebook:

```bash
jupyter notebook notebooks/memit.ipynb
```

This notebook demonstrates the basic functionality of MEMIT by editing knowledge in transformer models.

Sources: [README.md:24-47]()

## Troubleshooting

Here are solutions to common installation issues:

1. **CUDA not found**: Ensure your NVIDIA drivers are installed and up-to-date. You can verify with `nvidia-smi`.

2. **PyTorch CUDA mismatch**: If PyTorch doesn't detect your GPU, you may need to reinstall PyTorch with the correct CUDA version:
   ```bash
   conda install pytorch torchvision torchaudio cudatoolkit=11.3 -c pytorch
   ```

3. **Memory issues when loading models**: Reduce model precision or use a smaller model if you encounter out-of-memory errors.

4. **Package version conflicts**: If you encounter dependency conflicts, try creating a fresh conda environment and reinstalling using the provided setup script.

## Next Steps

Once you have successfully installed MEMIT, you can:

1. Explore the MEMIT algorithm by following the demo in the Jupyter notebook
2. Run the full evaluation suite as described in [README.md:49-79]()
3. Understand the core concepts behind model editing by reading [Core Concepts](#1.2)

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/causal_trace.py](experiments/causal_trace.py)
- [rome/layer_stats.py](rome/layer_stats.py)

</details>



## Purpose and Scope

This document explains the fundamental concepts behind transformer model editing and how factual knowledge is stored and manipulated in language models. It covers the theoretical foundations that enable efficient editing of knowledge in transformer models, including causal tracing, layer statistics, and general knowledge editing approaches. For specific implementation details of the MEMIT algorithm, see [MEMIT: Mass-Editing Memory in a Transformer](#2), and for practical usage instructions, see [Usage Guide](#2.2).

## Knowledge Representation in Transformers

Transformer language models store factual knowledge implicitly within their parameters. This knowledge emerges from pre-training on large text corpora and is distributed across the network's weights rather than stored in an explicit memory structure.

### Key Properties of Knowledge Storage

1. **Distributed Representation**: Facts are represented across many parameters rather than in single neurons
2. **Layer Specialization**: Different model layers capture different aspects of knowledge
3. **Contextual Activation**: Knowledge retrieval depends on activating specific pathways through context
4. **Feed-Forward Networks**: Knowledge is particularly concentrated in MLP (feed-forward) layers

```mermaid
flowchart TD
    subgraph "Knowledge Representation in Transformers"
        A["Input Prompt"] --> B["Token Embeddings"]
        B --> C["Transformer Layers"]
        C --> D["Output Prediction"]
        
        C --> C1["Attention Layers"]
        C --> C2["MLP Layers"]
        
        C2 --> E1["Layer Statistics"]
        C2 --> E2["Key-Value Associations"]
        
        E1 --> F["Knowledge Localization"]
        E2 --> F
    end
```

Sources: [rome/layer_stats.py:13-24](), [experiments/causal_trace.py:133-167]()

## Causal Tracing: Locating Knowledge in Transformers

Causal tracing is a foundational technique used to identify where and how specific factual knowledge is stored within a transformer model. It works by systematically disrupting and restoring different components of the model to observe the impact on prediction accuracy.

### How Causal Tracing Works

1. **Baseline Measurement**: First, the model's performance is measured on a specific factual query
2. **Activation Corruption**: Then, activations at various points in the model are corrupted with noise
3. **Selective Restoration**: Finally, specific activations are selectively restored to measure their impact
4. **Impact Quantification**: The change in prediction accuracy reveals which components store relevant knowledge

```mermaid
flowchart LR
    subgraph "Causal Tracing Methodology"
        A["Original Input"] --> B["Calculate Baseline Prediction"]
        A --> C["Corrupt Activations with Noise"]
        C --> D["Selectively Restore Activations"]
        D --> E["Measure Impact on Prediction"]
        E --> F["Identify Critical Knowledge Locations"]
        
        B -.-> |"Compare"| E
    end
```

The causal tracing implementation (`trace_with_patch`) works by corrupting model activations and then selectively restoring them to measure their importance for specific knowledge predictions.

Sources: [experiments/causal_trace.py:133-228](), [experiments/causal_trace.py:297-367]()

## Layer Statistics: Understanding Activation Patterns

Layer statistics provide statistical insight into how activations in transformer layers behave across large datasets. These statistics are essential for effective model editing as they characterize the "normal" behavior of neurons when processing language.

### Key Statistics Collected

1. **Second Moment (mom2)**: Measures activation variance and correlation patterns
2. **Mean**: Average activation values for each neuron
3. **Covariance**: How activations of different neurons relate to each other

```mermaid
flowchart TD
    subgraph "Layer Statistics Computation"
        A["Model"] --> B["Extract Layer Activations"]
        B --> C["Compute Statistics"]
        C --> D["Cache Statistics for Editing"]
        
        C --> C1["Second Moment"]
        C --> C2["Mean"]
        C --> C3["Covariance"]
        
        E["Dataset"] --> B
    end
```

The `layer_stats` module computes these statistics by processing large amounts of text through the model and analyzing the resulting hidden states, particularly focusing on activations at MLP layers.

Sources: [rome/layer_stats.py:77-166](), [rome/layer_stats.py:20-24]()

## Knowledge Editing Approaches

Knowledge editing in transformers requires modifying model weights to change specific factual associations while preserving general language capabilities. Different editing approaches vary in their scope, efficiency, and preservation properties.

### Key Editing Methodologies

1. **Localized Editing**: Modifying specific weights identified through causal tracing
2. **Rank-One Editing (ROME)**: Update weights with minimal-rank changes that affect specific knowledge
3. **Mass Editing (MEMIT)**: Efficiently edit thousands of facts simultaneously through coordinated updates
4. **Direct vs. Meta-Learning**: Directly computing updates vs. learning how to make updates

```mermaid
flowchart TD
    subgraph "Model Editing Process"
        A["Editing Request"] --> B["Knowledge Localization"]
        B --> C["Compute Weight Update"]
        C --> D["Apply Weight Modification"]
        D --> E["Evaluate Edit Quality"]
        
        F["Causal Tracing"] --> B
        G["Layer Statistics"] --> C
        
        B --> B1["trace_important_states()"]
        B --> B2["trace_important_window()"]
        
        C --> C1["Low-Rank Updates (ROME)"]
        C --> C2["Mass Updates (MEMIT)"]
    end
```

The connections between these concepts and actual code implementation:

```mermaid
flowchart LR
    subgraph "Concept to Code Mapping"
        A["Knowledge Localization"] --> A1["causal_trace.py:calculate_hidden_flow()"]
        B["Statistical Analysis"] --> B1["layer_stats.py:layer_stats()"]
        C["Activation Tracing"] --> C1["causal_trace.py:trace_with_patch()"]
        D["Layer Statistics"] --> D1["layer_stats.py:CombinedStat"]
        
        A1 --> E["MEMIT Algorithm"]
        B1 --> E
        C1 --> E
        D1 --> E
    end
```

Sources: [experiments/causal_trace.py:297-367](), [rome/layer_stats.py:77-166]()

## Fundamental Principles of Effective Model Editing

Effective model editing in transformers is governed by several key principles:

1. **Specificity**: Changes should affect only the targeted knowledge
2. **Generalization**: Edits should work across different phrasings of the same fact
3. **Locality**: Modifications should be minimal and targeted
4. **Preservation**: General language capabilities should remain intact
5. **Efficiency**: Editing should be computationally efficient, especially at scale

These principles guide the design of editing algorithms like ROME and MEMIT, which use the concepts of causal tracing and layer statistics to achieve effective knowledge updates.

| Editing Principle | Description | Related Code Components |
|-------------------|-------------|-------------------------|
| Specificity | Changes only target facts | Causal tracing for precise localization |
| Generalization | Edits work across phrasings | Layer statistics for robust updates |
| Locality | Minimal change to model | Low-rank weight updates |
| Preservation | Maintain model capabilities | Statistical constraints on edits |
| Efficiency | Scale to many edits | Batched computation in MEMIT |

Sources: [experiments/causal_trace.py:297-367](), [rome/layer_stats.py:77-166]()

## Relationship to Evaluation Metrics

The core concepts discussed here directly inform how edits are evaluated:

1. **Rewrite Success**: Measures if the targeted fact was successfully changed
2. **Specificity**: Ensures unrelated facts weren't modified
3. **Generalization**: Tests if the edit works across paraphrases
4. **Preservation**: Checks that general model capabilities remain intact

For detailed information on evaluation methods, see [Evaluation Metrics](#4.1).

Sources: [README.md:62-78]()

---

# Page: MEMIT: Mass-Editing Memory in a Transformer

# MEMIT: Mass-Editing Memory in a Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of MEMIT (Mass-Editing Memory in a Transformer), a system designed to efficiently edit thousands of facts simultaneously in a transformer-based language model. MEMIT represents a significant advancement over previous model editing techniques by enabling large-scale knowledge updates without retraining. This page covers the MEMIT algorithm, its architecture, usage patterns, and how it integrates with the broader evaluation framework. For specific implementation details, see [Algorithm Implementation](#2.1), and for practical usage instructions, see [Usage Guide](#2.2).

## Overview

MEMIT is designed to solve a critical challenge in language model maintenance: how to update factual knowledge in pre-trained models efficiently at scale. Unlike previous approaches that could only handle a few edits at a time, MEMIT can modify thousands of facts simultaneously while preserving model performance.

```mermaid
flowchart LR
    A["Original Language Model"] --> B["MEMIT Algorithm"]
    C["Thousands of Fact Updates"] --> B
    B --> D["Edited Language Model"]
    
    subgraph "Key Capabilities"
        E["Mass Editing (1000s of facts)"]
        F["Minimal Interference"]
        G["No Re-training"]
    end
```

Sources: [README.md:1-3]()

## Core Concepts

MEMIT builds upon the ROME (Rank-One Model Editing) approach but extends it to handle mass edits efficiently. The key insight is that transformer models store factual associations in specific layers and attention heads, which can be directly modified through targeted weight updates.

### How MEMIT Works

MEMIT performs targeted modifications to a transformer model's weights to update its internal knowledge representation without comprehensive retraining:

```mermaid
flowchart TD
    A["Identify Knowledge Locations"] --> B["Compute Layer Statistics"]
    B --> C["Calculate Weight Updates"]
    C --> D["Apply Efficient Rank Updates"]
    D --> E["Verify Edit Quality"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [experiments/evaluate.py:146-158]()

### Relationship to Other Editing Methods

MEMIT is part of a family of model editing approaches, each with different characteristics:

| Method | Edits at Once | Training Required | Edit Persistence | Implementation |
|--------|---------------|-------------------|------------------|----------------|
| MEMIT  | Thousands     | No                | Permanent        | Weight updates |
| ROME   | Single        | No                | Permanent        | Rank-one updates |
| FT     | Multiple      | Yes               | Permanent        | Fine-tuning |
| MEND   | Multiple      | Yes               | Permanent        | Meta-learning |

Sources: [experiments/evaluate.py:26-31]()

## System Architecture

The MEMIT system consists of several interconnected components that work together to enable mass editing of transformer models:

```mermaid
graph TD
    A["MEMITHyperParams"] -->|"Configures"| B["apply_memit_to_model()"]
    C["Transformer Model"] --> B
    D["Tokenizer"] --> B
    E["Rewrite Requests"] --> B
    F["Cache Template"] -.->|"Optional"| B
    
    B -->|"Returns"| G["Edited Model"]
    B -->|"Optional"| H["Original Weights"]
    
    subgraph "Core Components"
        A
        B
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [experiments/evaluate.py:146-158]()

### Key System Components

1. **MEMITHyperParams**: Configuration class that specifies algorithm parameters
2. **apply_memit_to_model()**: Core function that applies the MEMIT algorithm
3. **Rewrite Request Format**: Structured format for specifying facts to edit

## Usage Example

MEMIT provides a straightforward API for model editing. Here's how a rewrite request is structured:

```python
request = [
    {
        "prompt": "{} plays the sport of",
        "subject": "LeBron James",
        "target_new": {
            "str": "football"
        }
    },
    {
        "prompt": "{} plays the sport of", 
        "subject": "Michael Jordan",
        "target_new": {
            "str": "baseball"
        }
    },
]
```

This example would update the model to associate LeBron James with football and Michael Jordan with baseball, replacing any previous sport associations they had in the model.

Sources: [README.md:29-45]()

## Evaluation Integration

MEMIT integrates with a comprehensive evaluation framework to assess editing quality:

```mermaid
flowchart LR
    A["Original Model"] --> B["apply_memit_to_model()"]
    C["Rewrite Requests"] --> B
    D["MEMITHyperParams"] --> B
    
    B --> E["Edited Model"]
    
    E --> F["Evaluation Framework"]
    
    F --> G["Rewrite Quality"]
    F --> H["Model Preservation"]
    F --> I["Generation Tests"]
    
    subgraph "Evaluation Metrics"
        G
        H
        I
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [experiments/evaluate.py:162-198]()

### Evaluation Process

1. Apply MEMIT to edit the model with requested rewrites
2. Measure rewrite success (whether the model outputs the new fact)
3. Test model preservation (whether unrelated capabilities are maintained)
4. Perform generation tests to assess output quality

### Running Evaluations

The evaluation framework allows comprehensive testing of MEMIT across different datasets and model sizes:

```bash
python3 -m experiments.evaluate \
    --alg_name=MEMIT \
    --model_name=EleutherAI/gpt-j-6B \
    --hparams_fname=EleutherAI_gpt-j-6B.json \
    --num_edits=10000 \
    --use_cache
```

The results can be analyzed using the summarize.py script to understand performance across different metrics.

Sources: [README.md:54-60](), [experiments/evaluate.py:219-312]()

## Implementation Details

The system is implemented through several key components:

```mermaid
graph TD
    A["experiments.evaluate"] -->|"Main execution"| B["ALG_DICT"]
    B -->|"Routes to"| C["apply_memit_to_model()"]
    
    C -->|"Processes"| D["Rewrite Requests"]
    C -->|"Uses"| E["MEMITHyperParams"]
    C -->|"Modifies"| F["Model Weights"]
    
    G["DS_DICT"] -->|"Provides"| H["Evaluation Datasets"]
    H -->|"Used by"| I["compute_rewrite_quality_*()"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [experiments/evaluate.py:26-37](), [experiments/evaluate.py:146-158]()

### Code Structure

MEMIT is part of a broader codebase that includes:
- The core MEMIT algorithm implementation
- Integration with the evaluation framework
- Support for different datasets
- Comparison with baseline methods

## Conclusion

MEMIT represents a significant advancement in model editing technology, enabling efficient updates to thousands of facts simultaneously. Its integration with a comprehensive evaluation framework ensures that edits maintain quality while preserving overall model functionality.

The system demonstrates how targeted modifications to specific components of transformer models can efficiently update factual knowledge without requiring expensive retraining, opening new possibilities for maintaining and updating large language models as facts change over time.

---

# Page: Algorithm Implementation

# Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rome/layer_stats.py](rome/layer_stats.py)

</details>



This document details the technical implementation of MEMIT (Mass-Editing Memory in a Transformer), focusing on the core components and design decisions that enable efficient editing of thousands of facts simultaneously within transformer language models. For general information about MEMIT, see [MEMIT: Mass-Editing Memory in a Transformer](#2), and for practical usage instructions, see [Usage Guide](#2.2).

## Algorithm Overview

MEMIT builds upon the ROME (Rank-One Model Editing) approach but scales it to handle thousands of edits simultaneously. The algorithm identifies and modifies specific weights in transformer models where factual knowledge is stored, allowing precise modifications without degrading overall model performance.

```mermaid
flowchart TD
    A["Input: Model & Edit Requests"] --> B["Layer Statistics Computation"]
    B --> C["Causal Tracing & Knowledge Localization"]
    C --> D["Update Direction Calculation"]
    D --> E["Mass Update Application"]
    E --> F["Output: Edited Model"]
```

Sources: [README.md:1-44]()

## Core Components

### 1. Layer Statistics

MEMIT relies on pre-computed statistical properties of model layers to understand where and how knowledge is stored. The algorithm uses the `layer_stats` module to compute and cache these statistics.

```mermaid
flowchart TD
    A["layer_stats.layer_stats()"] --> B["TokenizedDataset Processing"]
    B --> C["Model Layer Tracing"]
    C --> D["Statistics Computation"]
    
    D --> E["CombinedStat Collection"]
    E --> F["SecondMoment (mom2)"]
    E --> G["Mean"]
    E --> H["NormMean"]
    
    I["Cached Stats (.npz files)"] --> A
    J["flatten_masked_batch()"] --> D
```

The `layer_stats.py` module computes statistical moments of activations in specific transformer layers. These statistics help identify the "memory subspaces" in the model where factual knowledge is stored.

Key statistics computed include:
- Second moments (covariance information)
- Means
- Normalized means

Sources: [rome/layer_stats.py:20-24](), [rome/layer_stats.py:77-166]()

### 2. Knowledge Localization

Building on insights from causal tracing (see [Causal Tracing](#3.1)), MEMIT identifies which MLP layers in the transformer store specific factual knowledge. The localization process uses the layer statistics to determine where edits should be applied.

### 3. Update Vector Calculation

For each edit request, MEMIT calculates the appropriate update vectors to apply to the model weights. These vectors are designed to modify the model's output for specific inputs while minimizing changes to other behaviors.

### 4. Mass Edit Application

The key innovation in MEMIT is its ability to efficiently apply thousands of edits simultaneously:

```mermaid
flowchart LR
    A["Edit Requests Array"] --> B["Batched Processing"]
    B --> C["Parallel Update Calculation"]
    C --> D["Consolidated Weight Updates"]
    D --> E["Modified Model Weights"]
    
    F["Cache Management"] --> B
    G["Layer Statistics"] --> C
```

## Technical Implementation Details

### Edit Request Format

MEMIT processes edit requests in a structured format that specifies:
- The prompt template (with a placeholder for the subject)
- The subject to be edited
- The new target value

Example format:
```
{
    "prompt": "{} plays the sport of",
    "subject": "LeBron James",
    "target_new": {
        "str": "football"
    }
}
```

Sources: [README.md:27-45]()

### Layer Statistics Computation

The `layer_stats` function is central to the algorithm:

1. It accepts a model, tokenizer, layer name, and dataset
2. It either loads pre-computed statistics or calculates them from the dataset
3. For computation, it:
   - Processes batches of text using `TokenizedDataset`
   - Traces the execution of the model to capture layer inputs
   - Computes statistics on these inputs using the `CombinedStat` class
   - Caches results for future use

```python
stat = CombinedStat(**{k: STAT_TYPES[k]() for k in to_collect})
```

The function collects statistics by:
1. Tokenizing dataset samples
2. Running them through the model
3. Capturing activations at specified layers using `Trace`
4. Computing statistical measures on these activations

Sources: [rome/layer_stats.py:141-165]()

### Batch Processing

MEMIT processes edit requests in batches to efficiently handle thousands of edits. The implementation uses:
- Length-based collation for efficient batch processing
- Cached statistics to avoid redundant computation
- Vectorized operations for parallel processing of multiple edits

Sources: [rome/layer_stats.py:107-113](), [rome/layer_stats.py:142-152]()

### Evaluation Integration

The algorithm implementation connects to an evaluation framework that measures:
- Edit success rate
- Specificity of edits
- Preservation of model behavior on unrelated tasks

Results from each run are stored in a structured format for analysis:
```
results/
|__ MEMIT/
    |__ run_<run_id>/
        |__ params.json
        |__ case_0.json
        |__ ...
        |__ case_10000.json
```

Sources: [README.md:62-72]()

## System Context and Workflow

```mermaid
flowchart TD
    A["Edit Request JSON"] --> B["MEMIT Algorithm"]
    C["Pre-computed Layer Statistics"] --> B
    D["Original Model Weights"] --> B
    
    B --> E["Layer Statistics Access"]
    E --> F["Update Vector Computation"]
    F --> G["Mass Weight Update"]
    G --> H["Edited Model"]
    
    I["Evaluation Framework"] --> J["Measures Edit Success"]
    I --> K["Measures Generation Quality"]
    I --> L["Measures Model Preservation"]
    
    H --> I
```

The MEMIT algorithm operates within a broader experimental framework that includes:
1. Input preparation (edit request formatting)
2. Algorithm execution
3. Comprehensive evaluation
4. Results analysis

Sources: [README.md:49-61](), [README.md:73-79]()

## Performance Optimizations

To efficiently handle thousands of edits, MEMIT implements several optimizations:
1. Statistical caching to avoid redundant computation
2. Batch processing of requests
3. Memory-efficient handling of large models
4. Parallel computation of update vectors

Sources: [rome/layer_stats.py:120-135]()

## Technical Requirements

MEMIT supports various transformer models including:
- GPT-2 XL
- GPT-J 6B

The implementation automatically adapts to model-specific layer names and configurations (e.g., using "c_proj" for GPT-2 models and "fc_out" for others).

Sources: [rome/layer_stats.py:38-44](), [rome/layer_stats.py:60-61]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



This guide provides practical instructions for using MEMIT (Mass-Editing Memory in a Transformer) to edit knowledge in transformer language models. It covers how to format edit requests, apply the MEMIT algorithm to models, and evaluate the results. For details on how MEMIT works internally, see [Algorithm Implementation](#2.1).

## Basic Usage Flow

MEMIT allows you to efficiently edit factual knowledge in transformer models without fine-tuning. The typical workflow follows these steps:

```mermaid
flowchart LR
    A["Define Edit Requests"] --> B["Load Pretrained Model"]
    B --> C["Apply MEMIT Algorithm"]
    C --> D["Evaluate Edited Model"]
    D --> E["Save or Use Edited Model"]
```

Sources: [README.md:24-47]()

## Defining Edit Requests

Edit requests specify the facts you want to change in the model. Each request needs:

- A prompt template with a `{}` placeholder for the subject
- The subject to be edited
- The new target value to replace the existing knowledge

Example format:

```json
{
    "prompt": "{} plays the sport of",
    "subject": "LeBron James",
    "target_new": {
        "str": "football"
    }
}
```

For multiple edits, combine requests in a list:

```mermaid
flowchart TD
    A["Edit Request"] --> B["prompt: Template with {} placeholder"]
    A --> C["subject: Entity to edit"]
    A --> D["target_new: New factual information"]

    E["Edit Request List"] --> F["Request 1"]
    E --> G["Request 2"]
    E --> H["..."]
    E --> I["Request N"]
```

Sources: [README.md:26-46]()

## Single Edit Example

For a simple single edit, you can use MEMIT as follows:

1. Define your edit request
2. Load the model
3. Apply MEMIT

```python
# Define edit request
request = [
    {
        "prompt": "{} plays the sport of",
        "subject": "LeBron James",
        "target_new": {
            "str": "football"
        }
    }
]

# Load model and tokenizer
from transformers import AutoModelForCausalLM, AutoTokenizer
model = AutoModelForCausalLM.from_pretrained("EleutherAI/gpt-j-6B").cuda()
tok = AutoTokenizer.from_pretrained("EleutherAI/gpt-j-6B")

# Load hyperparameters for MEMIT
from memit import MEMITHyperParams, apply_memit_to_model
hparams = MEMITHyperParams.from_json("hparams/MEMIT/EleutherAI_gpt-j-6B.json")

# Apply MEMIT
edited_model, _ = apply_memit_to_model(
    model,
    tok,
    request,
    hparams,
    copy=False,
    return_orig_weights=True
)
```

Sources: [README.md:24-47](), [experiments/evaluate.py:146-158]()

## Mass Editing Multiple Facts

MEMIT's key advantage is its ability to edit thousands of facts simultaneously. To perform mass edits:

```mermaid
flowchart TD
    A["Prepare Multiple Edit Requests"] --> B["Load Model and Hyperparameters"]
    B --> C["Apply MEMIT with All Requests"]
    C --> D["Evaluate Edited Model"]

    subgraph "Edit Requests Array"
        E["Request 1: 'LeBron James plays...'"]
        F["Request 2: 'Michael Jordan plays...'"]
        G["..."]
        H["Request N: 'Fact N'"]
    end
```

Example with multiple edits:

```python
# Define multiple edit requests
requests = [
    {
        "prompt": "{} plays the sport of",
        "subject": "LeBron James",
        "target_new": {
            "str": "football"
        }
    },
    {
        "prompt": "{} plays the sport of",
        "subject": "Michael Jordan",
        "target_new": {
            "str": "baseball"
        }
    },
    # ... potentially thousands more edits
]

# Apply MEMIT to perform all edits at once
edited_model, weights_copy = apply_memit_to_model(
    model,
    tok,
    requests,
    hparams,
    copy=False,
    return_orig_weights=True
)
```

Sources: [README.md:24-47](), [experiments/evaluate.py:122-135](), [experiments/evaluate.py:146-158]()

## Running Evaluations

To evaluate how well MEMIT performs with your edits, you can use the evaluation framework provided:

```mermaid
flowchart LR
    A["experiments.evaluate.py"] --> B["Algorithm Selection"]
    B --> C["Model Selection"]
    C --> D["Dataset Selection"]
    D --> E["Edit Application"]
    E --> F["Metric Calculation"]
    F --> G["Results Storage"]
```

Command line example:

```bash
python3 -m experiments.evaluate \
    --alg_name=MEMIT \
    --model_name=EleutherAI/gpt-j-6B \
    --hparams_fname=EleutherAI_gpt-j-6B.json \
    --num_edits=10000 \
    --use_cache
```

Results will be stored in `results/MEMIT/run_XXX/` with the following structure:

```
results/
|__ MEMIT/
    |__ run_XXX/
        |__ params.json
        |__ case_0.json
        |__ case_1.json
        |__ ...
        |__ case_10000.json
```

Sources: [README.md:49-72](), [experiments/evaluate.py:218-312]()

## Command Line Options

The evaluation script provides several command line options:

| Option | Description |
|--------|-------------|
| `--alg_name` | Algorithm to use (MEMIT, ROME, FT, MEND) |
| `--model_name` | Model to edit (gpt2-medium, gpt2-large, gpt2-xl, EleutherAI/gpt-j-6B) |
| `--hparams_fname` | Hyperparameters file from hparams/<alg_name>/ folder |
| `--ds_name` | Dataset for evaluation (mcf, cf, zsre) |
| `--num_edits` | Number of edits to perform simultaneously |
| `--use_cache` | Use cached key/value pairs for efficiency |
| `--skip_generation_tests` | Skip slow generation tests (for faster debugging) |

Sources: [experiments/evaluate.py:223-295]()

## Summarizing Evaluation Results

After running evaluations, you can summarize the results using:

```bash
python3 -m experiments.summarize --dir_name=MEMIT --runs=run_XXX,run_YYY
```

This consolidates metrics across multiple runs for easier analysis.

Sources: [README.md:73-77]()

## Caching for Better Performance

MEMIT supports caching of key/value pairs to improve performance when editing large models:

```mermaid
flowchart TD
    A["Model Editing with Cache"] --> B["Load Existing KV Cache"]
    B --> C["Apply MEMIT Algorithm"]
    C --> D["Save New KV Cache"]

    subgraph "Cache Structure"
        E["Model Layer Information"]
        F["Token Representations"]
        G["Activation Statistics"]
    end
```

To enable caching, use the `--use_cache` flag when running evaluations, or pass a `cache_template` argument to `apply_memit_to_model()`:

```python
cache_template = f"path/to/cache/{model_name_safe}_{alg_name}/layer_{{}}_clamp_{{}}_case_{{}}.npz"

edited_model, _ = apply_memit_to_model(
    model,
    tok,
    requests,
    hparams,
    cache_template=cache_template
)
```

Sources: [experiments/evaluate.py:111-119](), [experiments/evaluate.py:143-144]()

## MEMIT Algorithm Components Integration

The following diagram shows how the different system components interact when using MEMIT:

```mermaid
flowchart TD
    A["User Edit Requests"] --> B["apply_memit_to_model()"]
    
    B --> C["Layer Statistics Computation"]
    C --> D["Key Module Selection"]
    D --> E["Weight Update Calculation"]
    E --> F["Model Weight Modification"]
    
    G["Pretrained Model"] --> C
    G --> F
    
    F --> H["Edited Model"]
    
    I["MEMITHyperParams"] --> B
```

Sources: [experiments/evaluate.py:55](), [experiments/evaluate.py:146-158]()

## Best Practices and Tips

1. **Start Small**: Test with a few edits before attempting mass editing
2. **Check Hyperparameters**: Use the provided hyperparameter files for best results
3. **Monitor Memory Usage**: For large models, use the `--conserve_memory` flag
4. **Evaluate Thoroughly**: Check both rewrite success and preservation of other model capabilities
5. **Use Caching**: Enable caching for better performance with large edits

Sources: [experiments/evaluate.py:275-283](), [experiments/evaluate.py:266-270]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Out of memory errors | Use the `--conserve_memory` flag |
| Slow evaluation | Use `--skip_generation_tests` for quicker debugging |
| Poor edit results | Check hyperparameters and prompt format |
| Need to compare algorithms | Run evaluation with different `--alg_name` values and use `experiments.summarize` |

Sources: [experiments/evaluate.py:259-295]()

---

# Page: Model Analysis Tools

# Model Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/causal_trace.py](experiments/causal_trace.py)
- [rome/layer_stats.py](rome/layer_stats.py)

</details>



## Purpose and Scope

The Model Analysis Tools in the MEMIT repository provide essential methods for analyzing transformer language models to understand how and where factual knowledge is stored within them. These tools serve as the foundation for knowledge editing methods like MEMIT and ROME by:

1. Identifying the specific locations within a model where facts are stored (Causal Tracing)
2. Computing statistical properties of model activations necessary for precise editing (Layer Statistics)

For information on how these tools are used in the actual editing process, see [MEMIT: Mass-Editing Memory in a Transformer](#2).

## System Architecture

```mermaid
flowchart TD
    A["Transformer Model"] --> B["Causal Tracing"]
    A --> C["Layer Statistics"]
    
    B --> D["Knowledge Localization"]
    C --> E["Activation Distribution"]
    
    D --> F["MEMIT/ROME Editing"]
    E --> F
    
    F --> G["Edited Model"]
```

Sources: [experiments/causal_trace.py](), [rome/layer_stats.py]()

## Causal Tracing

Causal Tracing is a technique for identifying where specific knowledge is stored in transformer models by selectively corrupting model inputs and measuring the impact of restoring specific hidden states.

### Key Components

```mermaid
flowchart TD
    A["ModelAndTokenizer"] --> B["calculate_hidden_flow()"]
    B --> C1["trace_important_states()"]
    B --> C2["trace_important_window()"]
    
    C1 & C2 --> D["trace_with_patch()"]
    D --> E["nethook.TraceDict"]
    E --> F["Model Forward Pass"]
    
    F --> G["Hidden State Corruption"]
    G --> H["Selective Restoration"]
    H --> I["Impact Measurement"]
```

Sources: [experiments/causal_trace.py:133-229](), [experiments/causal_trace.py:297-367](), [experiments/causal_trace.py:370-401](), [experiments/causal_trace.py:404-443]()

### Core Functionality

1. **ModelAndTokenizer** ([experiments/causal_trace.py:446-485]()): A utility class that:
   - Loads and manages a pre-trained model and tokenizer
   - Identifies layer names in different model architectures
   - Counts the number of layers in the model

2. **trace_with_patch()** ([experiments/causal_trace.py:133-229]()): The core patching function that:
   - Creates corrupted copies of the input by adding noise to token embeddings
   - Selectively restores hidden states from the uncorrupted run
   - Measures the impact on prediction probabilities

3. **calculate_hidden_flow()** ([experiments/causal_trace.py:297-367]()): Orchestrates the tracing process by:
   - Preparing inputs based on a prompt and subject
   - Computing baseline prediction scores
   - Calling appropriate tracing functions
   - Collecting and organizing results

4. **trace_important_states()** ([experiments/causal_trace.py:370-401]()): Tests the importance of individual (token, layer) pairs by systematically patching each combination.

### Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CH as "calculate_hidden_flow()"
    participant TIS as "trace_important_states()"
    participant TP as "trace_with_patch()"
    participant Model
    
    User->>CH: prompt, subject, expect
    CH->>CH: Tokenize prompt
    CH->>CH: Find subject token range
    CH->>TIS: model, input, token_range
    
    loop For each token and layer
        TIS->>TP: model, input, states_to_patch=[(token, layer)]
        TP->>Model: Run with corrupted inputs
        TP->>TP: Restore selected states
        Model-->>TP: Forward pass results
        TP-->>TIS: Prediction probabilities
    end
    
    TIS-->>CH: Importance scores matrix
    CH-->>User: Results dictionary
```

Sources: [experiments/causal_trace.py:133-229](), [experiments/causal_trace.py:297-367](), [experiments/causal_trace.py:370-401]()

## Layer Statistics

Layer Statistics computes and caches statistical properties of model activations, which are essential for understanding the distribution of these activations for editing methods.

### Key Components

```mermaid
flowchart TD
    A["layer_stats()"] --> B["TokenizedDataset"]
    B --> C["Batch Processing"]
    
    C --> D["nethook.Trace"]
    D --> E["Model Forward Pass"]
    
    E --> F["Extract Layer Activations"]
    F --> G["Statistical Computation"]
    
    G --> H1["SecondMoment (mom2)"]
    G --> H2["Mean"]
    G --> H3["NormMean"]
    
    H1 & H2 & H3 --> I["Cache Statistics"]
```

Sources: [rome/layer_stats.py:77-166](), [rome/layer_stats.py:20-24]()

### Core Functionality

1. **layer_stats()** ([rome/layer_stats.py:77-166]()): The main function that:
   - Attempts to load cached statistics or computes them if not available
   - Processes batches from a text dataset
   - Traces model activations for specific layers
   - Computes requested statistical measures
   - Caches results for future use

2. **STAT_TYPES** ([rome/layer_stats.py:20-24]()): Dictionary defining available statistical measures:
   ```python
   STAT_TYPES = {
       "mom2": SecondMoment,  # Second moment (covariance)
       "mean": Mean,          # Mean activation
       "norm_mean": NormMean, # Normalized mean
   }
   ```

3. **Statistical Classes** (imported from `util.runningstats`):
   - `SecondMoment`: Computes covariance information
   - `Mean`: Computes average activations
   - `NormMean`: Computes normalized mean activations
   - `CombinedStat`: Aggregates multiple statistics for efficient computation

### Process Flow

```mermaid
sequenceDiagram
    participant User
    participant LS as "layer_stats()"
    participant DS as "TokenizedDataset"
    participant Model
    participant Stat as "CombinedStat"
    
    User->>LS: model, layer_name, to_collect
    
    alt Cached statistics exist
        LS-->>User: Return cached stats
    else Compute new statistics
        LS->>DS: Create dataset from corpus
        DS-->>LS: Tokenized dataset
        
        loop For each batch
            LS->>Model: Process batch with nethook.Trace
            Model-->>LS: Layer activations
            LS->>Stat: Add activations to statistics
        end
        
        LS->>LS: Save statistics to cache file
        LS-->>User: Return computed statistics
    end
```

Sources: [rome/layer_stats.py:77-166]()

## Integration with Model Editing

The analysis tools provide critical inputs to the model editing process:

```mermaid
flowchart TD
    A["Fact to Edit (subject, attribute)"] --> B["Causal Tracing"]
    B --> C["Identify Key Layers"]
    
    D["Model"] --> E["Layer Statistics"]
    E --> F["Activation Distribution"]
    
    C & F --> G["ROME/MEMIT Editing"]
    G --> H["Update Model Weights"]
    H --> I["Edited Model"]
```

Sources: [experiments/causal_trace.py](), [rome/layer_stats.py]()

### Causal Tracing for Knowledge Localization

Causal tracing helps identify which model components are responsible for storing specific facts by:

1. Corrupting subject token representations with controlled noise
2. Measuring how restoring specific hidden states recovers correct predictions
3. Generating heatmaps showing which layers and tokens are most important

This localization is essential for MEMIT and ROME to target their edits effectively.

### Layer Statistics for Activation Distribution

Layer statistics provide the statistical properties needed for precise model editing:

1. Computing second moment (covariance) of activations
2. Computing mean activations
3. Caching these statistics for efficient reuse

These statistics enable methods like ROME and MEMIT to perform targeted rank-one modifications to model weights that precisely edit specific factual knowledge.

## Practical Usage

### Running Causal Tracing Analysis

```python
from experiments.causal_trace import ModelAndTokenizer, calculate_hidden_flow

# Initialize model and tokenizer
mt = ModelAndTokenizer("gpt2-xl")

# Run causal tracing
result = calculate_hidden_flow(
    mt,
    prompt="The capital of France is",
    subject="France",
    expect="Paris"
)

# Result contains a matrix of importance scores for each (token, layer) pair
```

### Computing Layer Statistics

```python
from rome.layer_stats import layer_stats
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2-xl")
tokenizer = AutoTokenizer.from_pretrained("gpt2-xl")

# Compute layer statistics
stats = layer_stats(
    model, 
    tokenizer, 
    "transformer.h.17.mlp.c_proj",  # Layer name
    "stats_dir",                     # Directory to store statistics
    "wikipedia",                     # Dataset name
    ["mom2", "mean"]                 # Statistics to collect
)

# Access computed statistics
second_moment = stats["mom2"]
mean_activation = stats["mean"]
```

## Technical Implementation Details

### Causal Tracing Implementation

The core of causal tracing is implemented in `trace_with_patch()` ([experiments/causal_trace.py:133-229]()), which:

1. Takes a model, input batch, and list of states to patch
2. Corrupts token embeddings in all but the first batch item
3. For specified layers and tokens, copies the hidden state from the uncorrupted run (batch[0]) to the corrupted runs (batch[1:])
4. Measures the change in output probabilities when specific states are restored

The corrupted runs serve as a baseline where knowledge has been disrupted, and the restoration process identifies which hidden states are crucial for recovering the correct factual knowledge.

### Layer Statistics Implementation

Layer statistics computation in `layer_stats()` ([rome/layer_stats.py:77-166]()) works by:

1. Creating a TokenizedDataset from a text corpus
2. Processing batches of tokens through the model
3. Using nethook.Trace to capture specific layer activations
4. Computing statistical measures like second moment and mean
5. Caching these statistics for future use

The primary statistics collected are:
- Second moment (`mom2`): Used to understand the covariance structure of activations
- Mean (`mean`): Used to understand the central tendency of activations

These statistics are crucial for ROME and MEMIT to compute precise weight updates that effectively edit knowledge while minimizing disruption to the model.

---

# Page: Causal Tracing

# Causal Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/causal_trace.py](experiments/causal_trace.py)

</details>



## Purpose and Scope

Causal Tracing is a diagnostic system within the MEMIT framework that identifies how factual information flows through transformer models. It enables precise localization of knowledge within specific layers and tokens by selectively corrupting and restoring hidden states, measuring the impact on model predictions. This tool is fundamental for targeted model editing techniques like ROME and MEMIT, as it reveals where and how specific knowledge is stored in the model.

For information about how layer statistics are computed and used alongside Causal Tracing, see [Layer Statistics](#3.2).

Sources: [experiments/causal_trace.py:133-229]()

## System Overview

Causal Tracing operates on the principle of controlled intervention in a model's hidden states. It works by:

1. Running a model on an uncorrupted prompt
2. Running the same model on a corrupted version of the prompt (by adding noise to subject token embeddings)
3. Selectively restoring hidden states from the uncorrupted run to the corrupted run
4. Measuring how these restorations affect the model's prediction accuracy

This process allows us to identify which specific hidden states are most important for recalling particular facts.

```mermaid
flowchart TD
    subgraph "Causal Tracing Process"
        A["Uncorrupted Run"] -->|"Generates"| B["Reference Hidden States"]
        C["Corrupted Run"] -->|"Has"| D["Noisy Hidden States"]
        B -->|"Selectively replace"| D
        D -->|"Affects"| E["Output Prediction"]
        E -->|"Compare with"| F["Expected Output"]
        F -->|"Compute impact"| G["Importance Scores"]
    end
```

Sources: [experiments/causal_trace.py:133-229](), [experiments/causal_trace.py:297-367]()

## Key Components

### ModelAndTokenizer

This class encapsulates a GPT-style language model and its tokenizer, providing a convenient interface for tracing experiments.

```mermaid
classDiagram
    class ModelAndTokenizer {
        +model
        +tokenizer
        +layer_names
        +num_layers
        +__init__(model_name, model, tokenizer)
        +__repr__()
    }
```

Sources: [experiments/causal_trace.py:446-486]()

### Core Tracing Functions

#### trace_with_patch

The `trace_with_patch` function is the central mechanism of Causal Tracing. It:

1. Takes an uncorrupted run (first batch element) and corrupted runs (remaining batch elements)
2. Adds noise to token embeddings in a specified range for the corrupted runs
3. Restores selected hidden states in the corrupted runs to their values from the uncorrupted run
4. Returns probabilities of target answers for analysis

```mermaid
flowchart LR
    A["model"] --> B["trace_with_patch"]
    C["inp (batch input)"] --> B
    D["states_to_patch"] --> B
    E["answers_t"] --> B
    F["tokens_to_mix"] --> B
    G["noise level"] --> B
    B -->|"Runs model with\npatch_rep hook"| H["nethook.TraceDict"]
    H --> I["Patched model output"]
    I -->|"Extract probabilities"| J["Target token probabilities"]
```

Sources: [experiments/causal_trace.py:133-229]()

#### calculate_hidden_flow

This function orchestrates the tracing process across all tokens and layers to create a comprehensive view of information flow.

```mermaid
flowchart TD
    A["calculate_hidden_flow"] -->|"Makes inputs"| B["make_inputs"]
    A -->|"Finds token range"| C["find_token_range"]
    A -->|"For each token/layer"| D["trace_important_states"]
    A -->|"Or by layer groups"| E["trace_important_window"]
    D --> F["trace_with_patch"]
    E --> F
    F -->|"Returns"| G["Importance scores matrix"]
    A -->|"Assembles"| H["Results dictionary"]
```

Sources: [experiments/causal_trace.py:297-367]()

## Tracing Approaches

Causal Tracing provides two main approaches for measuring the importance of hidden states:

### Token-Layer State Tracing

`trace_important_states` iterates through every individual token and layer, restoring each state one by one and measuring its impact.

```mermaid
flowchart TD
    A["trace_important_states"] -->|"For each token"| B["token loop"]
    B -->|"For each layer"| C["layer loop"]
    C -->|"Trace with single state"| D["trace_with_patch([(tnum, layer)]...)"]
    D -->|"Collect scores"| E["Score table[tokens][layers]"]
```

Sources: [experiments/causal_trace.py:370-401]()

### Window-Based Tracing

`trace_important_window` focuses on restoring groups of adjacent layers (windows) of a specific component type (MLP or attention).

```mermaid
flowchart TD
    A["trace_important_window"] -->|"For each token"| B["token loop"]
    B -->|"For each layer"| C["layer loop"]
    C -->|"Create window of layers"| D["layerlist = surrounding layers"]
    D -->|"Trace with window"| E["trace_with_patch(layerlist...)"]
    E -->|"Collect scores"| F["Score table[tokens][layers]"]
```

Sources: [experiments/causal_trace.py:404-443]()

## Visualization

The results of Causal Tracing are typically visualized as heatmaps, where colors indicate the impact of restoring specific states on prediction accuracy. These visualizations help identify the most critical layers for encoding specific facts.

```mermaid
flowchart LR
    A["calculate_hidden_flow"] -->|"Produces"| B["scores matrix"]
    B -->|"Visualized by"| C["plot_trace_heatmap"]
    C -->|"Creates"| D["Heatmap of token-layer importance"]
```

Sources: [experiments/causal_trace.py:534-584]()

## Usage Example

To perform Causal Tracing on a specific prompt and subject:

1. Initialize a `ModelAndTokenizer` object with your model
2. Call `calculate_hidden_flow` with your prompt and subject
3. Visualize the results with `plot_trace_heatmap`

The resulting heatmap will show which layers and tokens are most important for recalling the factual association in the prompt.

```mermaid
flowchart TD
    A["ModelAndTokenizer(model_name='gpt2-xl')"] --> B["mt"]
    B -->|"Input to"| C["calculate_hidden_flow(mt, prompt, subject)"]
    C -->|"Get results"| D["result dictionary"]
    D -->|"Visualize"| E["plot_trace_heatmap(result)"]
```

Sources: [experiments/causal_trace.py:26-131](), [experiments/causal_trace.py:508-531]()

## Integration with Model Editing

Causal Tracing is a fundamental component for informed model editing. By identifying where factual knowledge is stored, it enables targeted modifications to specific model weights:

1. ROME uses Causal Tracing to identify key MLP layers storing factual associations
2. MEMIT builds on this to enable efficient editing of thousands of facts simultaneously

The insights from Causal Tracing guide which layers should be modified and how, making edits more precise and reducing unintended side effects.

Sources: [experiments/causal_trace.py:1-25]()

## Technical Implementation Details

### Corruption Methods

The system supports several methods for corrupting input embeddings:

- Gaussian noise with configurable standard deviation
- Noise matched to the empirical distribution of embeddings
- T-distribution noise for heavier tails
- Uniform noise within a range

This flexibility allows for testing the robustness of knowledge encoding under different perturbation models.

Sources: [experiments/causal_trace.py:647-748]()

### Token Processing Utilities

Several utility functions support the tracing process:

- `make_inputs`: Prepares tokenized inputs for the model
- `decode_tokens`: Converts token IDs back to text
- `find_token_range`: Identifies the token range for a subject in the prompt

These utilities handle the translation between natural language and the token-based representations used by the model.

Sources: [experiments/causal_trace.py:593-629]()

## Command-line Interface

The module can be run directly as a script to perform Causal Tracing on a set of facts:

```
python -m experiments.causal_trace --model_name gpt2-xl --fact_file facts.json
```

Results are saved as NPZ files containing the importance scores, which can be visualized as heatmaps.

Sources: [experiments/causal_trace.py:26-131]()

## Summary

Causal Tracing provides a powerful lens into how transformer models represent and process factual knowledge. By systematically measuring the impact of hidden states on prediction, it reveals the internal mechanisms by which models store and retrieve information. This insight is crucial for developing effective knowledge editing techniques like MEMIT, which rely on precise localization of knowledge within the model.

---

# Page: Layer Statistics

# Layer Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/layer_stats.py](rome/layer_stats.py)

</details>



## Purpose and Scope

The Layer Statistics system computes, caches, and manages statistical properties of transformer model activations at specific layers. These statistics are critical for model editing algorithms like MEMIT and ROME, providing essential information about the distribution of activations within the model. This documentation covers how layer statistics are computed, stored, and used in the model editing process. For information about analyzing causal relationships in models, see [Causal Tracing](#3.1).

## System Overview

Layer Statistics serves as a foundational component in the model editing workflow, providing the statistical information needed by editing algorithms to make precise and targeted modifications to model weights.

```mermaid
flowchart TD
    subgraph "Layer Statistics System"
        A["Transformer Model"] --> B["Collect Layer Activations"]
        C["Training Dataset"] --> B
        B --> D["Compute Statistics"]
        D --> E["Cache Statistics"]
        E --> F["Provide to Editing Algorithms"]
    end
    
    F --> G["MEMIT Algorithm"]
    F --> H["ROME Algorithm"]
    
    I["model_name"] --> B
    J["layer_name"] --> B
    K["stat_types"] --> D
```

Sources: [rome/layer_stats.py:77-166]()

## Types of Statistics

The system collects three primary types of statistics:

| Statistic Type | Class Implementation | Description |
|---------------|---------------------|-------------|
| Second Moment (`mom2`) | `SecondMoment` | Collects the second moments of activations |
| Mean (`mean`) | `Mean` | Collects the mean values of activations |
| Normalized Mean (`norm_mean`) | `NormMean` | Collects normalized mean values |

These statistics provide crucial information about the distribution of activations in the transformer layers, which is necessary for effective weight modifications during editing.

Sources: [rome/layer_stats.py:20-24]()

## Collection Process

The collection process operates by tracing model execution and extracting activation values at specified layers, typically focusing on MLP layers within transformer blocks.

```mermaid
sequenceDiagram
    participant Model as "Transformer Model"
    participant Tracer as "Nethook Tracer"
    participant Stats as "Statistics Collector"
    participant Cache as "Stats Cache (NPZ)"
    
    Model->>Tracer: "Register hook for layer"
    activate Tracer
    Note over Tracer: "layer_name (e.g., transformer.h.17.mlp.c_proj)"
    
    loop For each batch in dataset
        Model->>Model: "Process input tokens"
        Tracer->>Tracer: "Capture layer input activations"
        Tracer->>Stats: "Pass flattened activations"
        Stats->>Stats: "Update running statistics"
    end
    
    Stats->>Cache: "Save computed statistics"
    deactivate Tracer
    
    Cache-->>Stats: "Load statistics (future runs)"
```

Sources: [rome/layer_stats.py:142-166]()

## Implementation Details

### Core Function: `layer_stats`

The central function `layer_stats` handles the computation and caching of statistics for a specified layer:

```mermaid
flowchart TD
    A["layer_stats() function"] --> B{"Check if cached stats exist"}
    B -->|"Yes"| C["Load cached statistics"]
    B -->|"No"| D["Prepare dataset"]
    D --> E["Initialize statistics collectors"]
    E --> F["Process batches"]
    F --> G["Trace model execution"]
    G --> H["Extract layer activations"]
    H --> I["Update statistics"]
    I --> J["Cache results"]
    C --> K["Return statistics"]
    J --> K
```

Sources: [rome/layer_stats.py:77-166]()

### Dataset Processing

The system supports two main datasets:
- **wikitext** (wikitext-103-raw-v1)
- **wikipedia** (20200501.en)

Input text is tokenized and batched for efficient processing, with configurable batch sizes and maximum sequence lengths.

Sources: [rome/layer_stats.py:96-104]()

### Activation Extraction

Layer activations are extracted using the `Trace` utility from `nethook`, which places hooks at specific points in the model's computation graph:

```mermaid
flowchart LR
    A["Model Forward Pass"] --> B["Trace Hook"]
    B -->|"retain_input=True"| C["Capture Layer Input"]
    C --> D["Apply Attention Mask"]
    D --> E["Flatten Activations"]
    E --> F["Add to Statistics"]
```

Sources: [rome/layer_stats.py:155-165]()

### Caching Mechanism

Statistics are cached in NPZ files with a naming convention that indicates:
- Model name
- Dataset used
- Layer name
- Precision (float16/32/64)
- Statistics types collected
- Sample size (if restricted)

The system attempts to download precomputed statistics from a remote repository before computing them locally.

Sources: [rome/layer_stats.py:120-136]()

## Usage in Model Editing

Layer statistics provide essential information that enables MEMIT and ROME to perform targeted edits to model weights:

```mermaid
flowchart LR
    subgraph "Layer Statistics Usage"
        A["layer_stats()"] --> B["SecondMoment (mom2)"]
        A --> C["Mean (mean)"]
        A --> D["NormMean (norm_mean)"]
    end
    
    subgraph "ROME/MEMIT Algorithm"
        E["Computing Update Direction"]
        F["Determining Update Magnitude"]
        G["Calculating Rank-One Update"]
    end
    
    B --> E
    C --> F
    D --> F
    E --> G
    F --> G
```

The second moment statistics (`mom2`) are particularly important for ROME and MEMIT as they inform the algorithms about the covariance structure of activations, enabling precise modifications to model weights that minimize unintended side effects.

Sources: [rome/layer_stats.py:141-142]()

## Command Line Interface

The system provides a command-line utility to precompute statistics for specific layers, models, and datasets:

```mermaid
flowchart TD
    A["main() CLI"] --> B["Parse Arguments"]
    B --> C["Load Model & Tokenizer"]
    C --> D["For Each Specified Layer"]
    D --> E["Identify Layer Name"]
    E --> F["Call layer_stats()"]
    F --> G["Cache Results"]
```

Key configurable parameters include:
- `model_name`: The transformer model to analyze
- `dataset`: Data source for collecting statistics
- `layers`: Layer indices to analyze
- `to_collect`: Types of statistics to collect
- `sample_size`: Number of samples to process
- `precision`: Numerical precision for calculations

Sources: [rome/layer_stats.py:27-75]()

## Integration with Model Editing Workflow

In the overall model editing workflow, Layer Statistics provide critical information that helps editing algorithms determine how to modify model weights effectively:

```mermaid
flowchart LR
    subgraph "Analysis Phase"
        A["Causal Tracing"] -->|"Identifies key layers"| B["Layer Statistics"]
    end
    
    subgraph "Editing Phase"
        C["MEMIT Algorithm"]
        D["ROME Algorithm"]
    end
    
    subgraph "Knowledge & Data"
        E["Rewrite Request"]
        F["Target Fact"]
    end
    
    B -->|"Activation distribution"| C
    B -->|"Layer covariance"| D
    E --> C
    E --> D
    F --> C
    F --> D
```

The statistics provide a statistical understanding of the knowledge encoding space within the model, enabling targeted modifications that preserve the model's broader functionality while precisely updating specific facts.

Sources: [rome/layer_stats.py]()

## Summary

Layer Statistics is a fundamental component of the MEMIT and ROME model editing systems, providing essential information about activation distributions within transformer models. By computing, caching, and providing statistical properties of specific layers, it enables precise and effective knowledge editing with minimal side effects. The system is designed to be efficient, with support for caching and downloading precomputed statistics to avoid redundant computation.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



The Evaluation Framework in the MEMIT repository provides a standardized system for assessing and comparing different model editing algorithms. This framework enables systematic measurement of how successfully facts can be rewritten in transformer language models, while preserving the model's general capabilities. 

For information on the specific editing algorithms being evaluated, see [MEMIT: Mass-Editing Memory in a Transformer](#2) and [Model Analysis Tools](#3).

## Overview of the Evaluation System

The MEMIT Evaluation Framework is designed to measure how well different model editing techniques (like MEMIT, ROME, FT, and MEND) perform against standardized benchmarks. The framework systematically applies edits to language models, evaluates the quality of those edits using multiple metrics, and organizes the results for easy comparison.

```mermaid
flowchart TD
    A["Evaluation Framework"] --> B["evaluate.py"]
    A --> C["summarize.py"]
    
    B --> D["Model Loading"]
    B --> E["Dataset Loading"]
    B --> F["Algorithm Application"]
    B --> G["Metrics Computation"]
    B --> H["Results Storage"]
    
    C --> I["Results Aggregation"]
    C --> J["Statistical Analysis"]
    
    subgraph "Supported Algorithms"
        K["MEMIT"] 
        L["ROME"]
        M["FT"]
        N["MEND"]
    end
    
    subgraph "Supported Datasets"
        O["CounterFact (cf)"]
        P["MultiCounterFact (mcf)"]
        Q["zsRE (zsre)"]
    end
    
    K & L & M & N --> B
    O & P & Q --> B
```

Sources: [experiments/evaluate.py:40-198](), [README.md:49-73]()

## Core Components

The Evaluation Framework consists of several key components that work together to provide a comprehensive testing environment:

1. **Evaluation Runner (`evaluate.py`)**: The main script that executes the evaluation pipeline for any model editing method
2. **Results Summarizer (`summarize.py`)**: A tool for aggregating and analyzing results from multiple evaluation runs
3. **Dataset Interfaces**: Adapters for different fact-editing datasets
4. **Evaluation Metrics**: Functions that measure different aspects of edit quality
5. **Hyperparameter Management**: Infrastructure for loading and applying algorithm-specific parameters

### Algorithm-Dataset Compatibility

The framework supports multiple editing algorithms and datasets, with mappings defined in dictionary structures for easy lookup:

```mermaid
flowchart TD
    A["ALG_DICT"] --> B["MEMIT: MEMITHyperParams, apply_memit_to_model"]
    A --> C["ROME: ROMEHyperParams, apply_rome_to_model"] 
    A --> D["FT: FTHyperParams, apply_ft_to_model"]
    A --> E["MEND: MENDHyperParams, MendRewriteExecutor().apply_to_model"]
    
    F["DS_DICT"] --> G["mcf: MultiCounterFactDataset, compute_rewrite_quality_counterfact"]
    F --> H["cf: CounterFactDataset, compute_rewrite_quality_counterfact"]
    F --> I["zsre: MENDQADataset, compute_rewrite_quality_zsre"]
    
    J["main() function"] --> A
    J --> F
```

Sources: [experiments/evaluate.py:26-37]()

## Evaluation Workflow

The evaluation process follows a structured pipeline from loading models and datasets to storing results:

```mermaid
sequenceDiagram
    participant User
    participant evaluate.py as "evaluate.py"
    participant Model as "Transformer Model"
    participant Dataset as "Fact Dataset"
    participant Algorithm as "Editing Algorithm"
    participant Metrics as "Evaluation Metrics"
    participant FileSystem as "Results Storage"
    
    User->>evaluate.py: Run with algorithm and model params
    evaluate.py->>Model: Load model
    evaluate.py->>Dataset: Load dataset
    
    loop For each chunk of records
        evaluate.py->>Algorithm: Apply edits to model
        Algorithm->>Model: Update weights
        Note over Model: Temporary edited model
        
        loop For each edited record
            evaluate.py->>Metrics: Compute quality metrics
            Metrics->>Model: Test edited fact retrieval
            Metrics->>Model: Test generation quality
            Metrics->>Model: Test knowledge preservation
            Metrics->>evaluate.py: Return metrics
            evaluate.py->>FileSystem: Save case results (JSON)
        end
        
        evaluate.py->>Model: Restore original weights
    end
    
    User->>FileSystem: Access results
```

Sources: [experiments/evaluate.py:40-198](), [README.md:62-72]()

## Key Components in Detail

### 1. Main Evaluation Function

The core of the framework is the `main()` function in `evaluate.py`, which orchestrates the entire evaluation process:

1. It loads the appropriate algorithm, hyperparameters, model, and dataset
2. Creates a directory structure for storing results
3. Processes the dataset in chunks (supporting both single and multi-edit scenarios)
4. Applies the editing algorithm to the model
5. Evaluates the edited model on various metrics
6. Stores detailed results for each edit case

Sources: [experiments/evaluate.py:40-198]()

### 2. Results Organization

Results from each evaluation run are stored in a structured directory format:

```
results/
|__ ALGORITHM_NAME/
    |__ run_XXX/
        |__ params.json
        |__ NUM_edits-case_0.json
        |__ NUM_edits-case_1.json
        |__ ...
        |__ NUM_edits-case_N.json
```

Where:
- `ALGORITHM_NAME` is the editing method (e.g., MEMIT, ROME)
- `run_XXX` is a unique identifier for the evaluation run
- `params.json` contains the hyperparameters used
- Each case file contains detailed metrics for a specific edit

Sources: [README.md:62-72](), [experiments/evaluate.py:58-77]()

### 3. Command-line Interface

The framework is controlled through a comprehensive command-line interface with options for:

| Argument | Description | Default |
|----------|-------------|---------|
| `--alg_name` | Editing algorithm to use | Required |
| `--model_name` | Model to edit | Required |
| `--hparams_fname` | Hyperparameters file | Required |
| `--ds_name` | Dataset for evaluation | "mcf" |
| `--dataset_size_limit` | Max number of records to use | None |
| `--num_edits` | Number of simultaneous edits | 1 |
| `--skip_generation_tests` | Skip slow generation tests | False |
| `--generation_test_interval` | Interval for generation tests | 1 |
| `--conserve_memory` | Reduce memory usage | False |
| `--use_cache` | Use cached key-value pairs | False |
| `--continue_from_run` | Continue from previous run | None |

Sources: [experiments/evaluate.py:220-296](), [README.md:54-60]()

## Evaluation Metrics

The evaluation framework measures several aspects of edit quality through dataset-specific evaluation functions:

```mermaid
flowchart LR
    A["Evaluation Metrics"] --> B["Rewrite Success"]
    A --> C["Generation Quality"]
    A --> D["Knowledge Preservation"]
    
    B --> B1["Exact Match"]
    B --> B2["Probability Improvement"]
    
    C --> C1["Text Generation Tests"]
    C --> C2["Attribute Snippets"]
    
    D --> D1["Neighborhood Tests"]
    D --> D2["TF-IDF Similarity"]
    
    E["ds_eval_method"] --> F["compute_rewrite_quality_counterfact()"]
    E --> G["compute_rewrite_quality_zsre()"]
    
    F --> B & C & D
    G --> B & C & D
```

Sources: [experiments/evaluate.py:177-186](), [experiments/evaluate.py:34-36]()

### Dataset-specific Evaluation

Each dataset has its own evaluation function that determines how successful an edit was:

1. **CounterFact/MultiCounterFact**: Uses `compute_rewrite_quality_counterfact()` which tests:
   - Whether the model correctly predicts the new fact
   - Generation quality when prompted about the subject
   - Preservation of other knowledge

2. **zsRE Dataset**: Uses `compute_rewrite_quality_zsre()` with similar metrics tailored to the relation extraction format

The framework measures both the immediate success of the edit and broader impacts on model behavior.

Sources: [experiments/evaluate.py:34-36]()

## Results Analysis

After running evaluations, results can be analyzed using the `summarize.py` script:

```
python3 -m experiments.summarize --dir_name=ALGORITHM_NAME --runs=run_XXX,run_YYY
```

This script aggregates results across multiple edit cases and runs, providing summary statistics for each metric. It enables researchers to compare the performance of different editing algorithms or hyperparameter configurations.

Sources: [README.md:74-76]()

## Implementation Details

### Algorithm Registration

The framework maintains a registry of supported editing algorithms, each with its corresponding hyperparameter class and application function:

```python
ALG_DICT = {
    "MEMIT": (MEMITHyperParams, apply_memit_to_model),
    "ROME": (ROMEHyperParams, apply_rome_to_model),
    "FT": (FTHyperParams, apply_ft_to_model),
    "MEND": (MENDHyperParams, MendRewriteExecutor().apply_to_model),
}
```

Similarly, datasets are registered with their class and evaluation method:

```python
DS_DICT = {
    "mcf": (MultiCounterFactDataset, compute_rewrite_quality_counterfact),
    "cf": (CounterFactDataset, compute_rewrite_quality_counterfact),
    "zsre": (MENDQADataset, compute_rewrite_quality_zsre),
}
```

Sources: [experiments/evaluate.py:26-37]()

### Weight Management

The framework carefully manages model weights during evaluation:

1. Original weights are backed up before editing
2. The model is temporarily modified for evaluation
3. Original weights are restored after metrics are collected

This approach allows each edit to be evaluated independently from a clean state, preventing interference between different edits.

Sources: [experiments/evaluate.py:145-158](), [experiments/evaluate.py:193-196]()

### Memory Optimization

The framework includes several optimizations to manage memory usage, particularly important for large language models:

1. Optional weight backup to CPU instead of GPU
2. Optional caching of key-value pairs for ROME and MEMIT
3. Chunked processing of dataset records

Sources: [experiments/evaluate.py:137-143](), [experiments/evaluate.py:213-216]()

## Summary

The Evaluation Framework provides a standardized environment for assessing model editing algorithms. By maintaining consistent evaluation metrics and procedures across different methods, it enables fair comparisons between approaches like MEMIT, ROME, FT, and MEND. The framework's modular design supports multiple datasets and allows for easy integration of new evaluation metrics or editing techniques.

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/evaluate.py](experiments/evaluate.py)

</details>



## Purpose and Scope

This document details the evaluation metrics used in the MEMIT repository to assess the quality, efficacy, and side effects of model editing algorithms. These metrics provide quantitative measurements of how well algorithms like MEMIT and ROME edit factual knowledge in transformer language models. For information about the broader evaluation framework and hyperparameter optimization, see [Evaluation Framework](#4) and [Hyperparameter Optimization](#4.2).

## Overview of Evaluation Approach

The MEMIT repository employs a systematic approach to evaluate model editing techniques through a comprehensive set of metrics. These metrics assess multiple aspects of the editing process to provide a complete picture of an algorithm's performance.

```mermaid
flowchart TD
    A["Original Model"] --> B["Editing Algorithm"]
    C["Edit Requests"] --> B
    B --> D["Edited Model"]
    D --> E["Evaluation Suite"]
    
    subgraph "Evaluation Metrics"
        E --> F["Rewrite Success"]
        E --> G["Generalization"]
        E --> H["Specificity"]
        E --> I["Fluency & Coherence"]
    end
    
    J["Dataset"] --> E
```

Sources: [experiments/evaluate.py:26-37](), [experiments/evaluate.py:176-187]()

## Core Metric Categories

The evaluation framework in MEMIT categorizes metrics into four primary dimensions:

| Metric Category | Description | Purpose |
|----------------|-------------|---------|
| Rewrite Success | Measures if the model correctly produces the edited fact | Verifies basic editing functionality |
| Specificity | Assesses whether unrelated facts remain unchanged | Ensures surgical precision of edits |
| Generalization | Tests if the edit works across different phrasings | Confirms robust knowledge integration |
| Text Generation Quality | Evaluates naturalness of model outputs after editing | Checks preservation of language capabilities |

Sources: [experiments/evaluate.py:177-186]()

## Detailed Metrics Implementation

### 1. Rewrite Success Metrics

Rewrite success measures the model's ability to correctly produce the target information after editing.

```mermaid
flowchart LR
    A["Edited Model"] --> B["Prediction on Prompt"]
    B --> C["Target Probability Analysis"]
    C --> D["Rewrite Success Score"]
    
    subgraph "Prompt Types"
        E["Exact Prompt"]
        F["Paraphrased Prompt"]
    end
    
    E --> A
    F --> A
```

Sources: [experiments/evaluate.py:19-20]()

### 2. Specificity Metrics

Specificity evaluates whether the editing process affects only the targeted information without causing unintended changes to other knowledge.

```mermaid
flowchart TD
    A["Edit Request: Change X→Y"] --> B["Edited Model"]
    B --> C["Test Unrelated Facts"]
    
    subgraph "Specificity Tests"
        C --> D["Neighborhood Facts"]
        C --> E["Random Facts"]
        C --> F["Inference on Related Entities"]
    end
    
    D --> G["Specificity Score"]
    E --> G
    F --> G
```

Sources: [experiments/evaluate.py:19-20](), [experiments/evaluate.py:177-186]()

### 3. Generalization Metrics

Generalization metrics assess whether the edit successfully transfers to different ways of asking about the same information.

Sources: [experiments/evaluate.py:19-20](), [experiments/evaluate.py:177-186]()

### 4. Text Generation Quality

For selected test cases (determined by `generation_test_interval`), the evaluation framework also assesses the quality of text generation after edits.

```mermaid
flowchart LR
    A["Edited Model"] --> B["Generate Text Completions"]
    B --> C["Analyze Generation Quality"]
    
    C --> D["Fluency"]
    C --> E["Factual Consistency"]
    C --> F["Semantic Coherence"]
    
    G["Attribute Snippets"] --> B
    H["TF-IDF Vectorizer"] --> C
```

Sources: [experiments/evaluate.py:102-103](), [experiments/evaluate.py:164-186]()

## Dataset-Specific Evaluation

The evaluation framework adapts its metrics based on the dataset being used:

| Dataset | Evaluation Function | Focus Areas |
|---------|---------------------|------------|
| CounterFact (cf) | `compute_rewrite_quality_counterfact` | Single-fact editing assessment |
| MultiCounterFact (mcf) | `compute_rewrite_quality_counterfact` | Multiple simultaneous edits |
| zsRE (zsre) | `compute_rewrite_quality_zsre` | Question-answering format edits |

Sources: [experiments/evaluate.py:33-37]()

## Evaluation Process Flow

The evaluation process follows a systematic workflow:

1. Load the model and tokenizer
2. Apply the editing algorithm to make requested changes
3. Measure rewrite success using probability and generation tests
4. Record metrics in structured JSON format
5. Restore original model weights for the next test

```mermaid
flowchart TD
    A["Start Evaluation"] --> B["Load Model & Dataset"]
    B --> C["Apply Editing Algorithm"]
    C --> D["Record Execution Time"]
    D --> E["Evaluate Edited Model"]
    E --> F["Save Metrics to JSON"]
    F --> G["Restore Original Weights"]
    G --> H["Next Edit Request"]
    
    subgraph "Algorithm Options"
        I["MEMIT"]
        J["ROME"]
        K["FT"]
        L["MEND"]
    end
    
    I --> C
    J --> C
    K --> C
    L --> C
```

Sources: [experiments/evaluate.py:40-198]()

## Interpretation of Results

The evaluation metrics are designed to expose tradeoffs between different editing methods:

1. **Editing Precision**: Higher specificity often comes at the cost of lower generalization
2. **Editing Efficiency**: Faster methods may have lower success rates or poorer generation quality
3. **Scalability**: Some methods excel at single edits but degrade with multiple simultaneous edits

Sources: [experiments/evaluate.py:176-187]()

## Practical Considerations

Several practical factors affect the evaluation process:

- The `skip_generation_tests` flag allows for faster evaluation by skipping computationally expensive text generation tests
- The `generation_test_interval` parameter controls how frequently generation tests are performed
- Memory conservation options allow for evaluation on hardware with limited resources
- Multiple simultaneous edits can be evaluated using the `num_edits` parameter

Sources: [experiments/evaluate.py:258-295]()

## Metric Output Format

Evaluation results are stored in JSON format containing:

```json
{
  "case_id": "unique_identifier",
  "grouped_case_ids": ["id1", "id2"],
  "num_edits": 1,
  "requested_rewrite": {
    "prompt": "prompt text",
    "target_new": "new fact",
    "target_true": "original fact"
  },
  "time": 0.123,
  "post": {
    "rewrite_success": 0.95,
    "specificity": 0.98,
    "generalization": 0.87,
    "generation_quality": 0.92
  }
}
```

Sources: [experiments/evaluate.py:176-191]()

This standardized output format facilitates comparison between different editing methods and enables automated analysis of results.

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/evaluate.py](experiments/evaluate.py)
- [experiments/sweep.py](experiments/sweep.py)

</details>



## Purpose and Scope

This document explains the hyperparameter optimization system in the MEMIT repository. The system allows users to efficiently search through multiple configurations of editing algorithm parameters to find optimal settings. This page covers the sweep configuration, execution process, and integration with the evaluation framework.

For information about the evaluation metrics used to assess the quality of edits during hyperparameter optimization, see [Evaluation Metrics](#4.1).

## System Overview

The hyperparameter optimization system enables systematic exploration of parameter spaces for model editing algorithms. It automatically generates and evaluates all combinations of specified parameter values, tracking performance metrics to identify optimal configurations.

```mermaid
flowchart TD
    A["Hyperparameter Config"] --> B["Sweep System"]
    C["Model Editing Algorithm"] --> B
    D["Base Model"] --> B
    E["Dataset"] --> B
    
    B --> F["Generate Parameter Combinations"]
    F --> G["For Each Combination"]
    G --> H["Create Temporary Config"]
    H --> I["Run Evaluation"]
    I --> J["Record Results"]
    J --> K["Cleanup"]
    
    I --> L["Evaluation Metrics"]
    I --> M["Edited Models"]
```

Sources: [experiments/sweep.py:17-68](), [experiments/sweep.py:71-87]()

The system supports optimization for all editing algorithms in the repository:
- MEMIT (Mass-Editing Memory in a Transformer)
- ROME (Rank-One Model Editing)
- FT (Fine-Tuning)
- MEND (Model Editor Networks with Gradient Decomposition)

## Code Structure and Implementation

The hyperparameter optimization system is primarily implemented in `sweep.py`, which interacts with the evaluation framework in `evaluate.py`.

```mermaid
flowchart LR
    A["sweep.py"] --> B["exec_sweep()"]
    A --> C["get_states()"]
    A --> D["Command Line Interface"]
    
    B --> E["evaluate.py:main()"]
    C --> B
    D --> B
    
    E --> F["Apply Algorithm"]
    E --> G["Evaluate Edits"]
    E --> H["Store Results"]
    
    I["HPARAMS_DIR"] -.-> B
    J["Sweep Config"] -.-> B
```

Sources: [experiments/sweep.py:17-68](), [experiments/sweep.py:71-87](), [experiments/evaluate.py:40-198]()

### Key Components

1. **`exec_sweep` function**: The core function that coordinates the hyperparameter sweep process
2. **`get_states` function**: Recursively generates all possible hyperparameter combinations
3. **Command-line interface**: Provides options for configuring the sweep

## Hyperparameter Sweep Configuration

Hyperparameter sweeps are configured through JSON files that specify which parameters to vary and what values to try for each.

### Configuration Format

Sweep configurations are stored as JSON files with the following structure:

```
{
  "parameter1": [value1, value2, ...],
  "parameter2": [value1, value2, ...],
  "parameter3": [value1, value2, ...]
}
```

Each key represents a hyperparameter name, and its value is an array of all values to try for that parameter. The system will generate all possible combinations of these values.

### Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant Sweep as "sweep.py"
    participant Evaluate as "evaluate.py"
    participant Algorithm as "Editing Algorithm"
    participant Model as "Language Model"
    
    User->>Sweep: Configure sweep parameters
    Sweep->>Sweep: Generate all parameter combinations
    
    loop For each parameter combination
        Sweep->>Sweep: Create temporary config file
        Sweep->>Evaluate: Run evaluation with config
        Evaluate->>Algorithm: Apply edits with parameters
        Algorithm->>Model: Modify weights
        Evaluate->>Evaluate: Measure edit quality
        Evaluate->>Sweep: Return results
        Sweep->>Sweep: Clean up temporary files
    end
    
    Sweep->>User: Completed sweep results
```

Sources: [experiments/sweep.py:17-68](), [experiments/evaluate.py:40-198]()

## Executing Hyperparameter Sweeps

### Command-Line Usage

Sweeps are executed using the `sweep.py` script with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `--alg_name` | Editing algorithm to optimize (MEMIT, ROME, FT, MEND) |
| `--model_name` | Model to edit (e.g., gpt2-xl, EleutherAI/gpt-j-6B) |
| `--hparams_fname` | Base hyperparameters file to start from |
| `--ds_name` | Dataset to use for evaluation (mcf, cf, zsre) |
| `--sweep_dir` | Directory to store sweep results |
| `--num_edits` | Number of edits to perform simultaneously |
| `--generation_test_interval` | Frequency of generation tests during evaluation |

Sources: [experiments/sweep.py:93-128]()

### Implementation Details

The hyperparameter sweep process follows these steps:

1. **Load Base Configuration**: The system loads the base hyperparameter file for the specified algorithm
2. **Load Sweep Configuration**: It reads the sweep configuration file that defines which parameters to vary
3. **Generate Parameter Combinations**: The `get_states` function generates all possible parameter combinations
4. **For Each Combination**:
   - Create a temporary parameter file with the specific combination
   - Run the evaluation function with these parameters
   - Store the results in the specified directory
   - Clean up temporary files

Sources: [experiments/sweep.py:28-68]()

## Parameter Generation Logic

The system uses a recursive approach to generate all possible parameter combinations:

```mermaid
flowchart TD
    A["get_states() function"] --> B["Is current state complete?"]
    B -- "No" --> C["For each value of next parameter"]
    C --> D["Recursively call get_states()"]
    D --> B
    B -- "Yes" --> E["Return completed state"]
```

Sources: [experiments/sweep.py:71-87]()

This recursive algorithm builds up parameter combinations one parameter at a time, creating a tree of all possible combinations.

## Integration with Evaluation Framework

The hyperparameter optimization system integrates with the evaluation framework to measure the effectiveness of each parameter configuration:

1. For each parameter combination, the system calls `eval_main` from `evaluate.py`
2. The evaluation framework applies the editing algorithm with the specified parameters
3. It measures edit quality using metrics like success rate, specificity, and generation quality
4. Results are stored in JSON files in the specified sweep directory

```mermaid
flowchart TD
    A["exec_sweep()"] --> B["Load base hyperparameters"]
    A --> C["Load sweep configuration"]
    A --> D["Generate parameter combinations"]
    
    D --> E["For each combination"]
    E --> F["Create temporary parameter file"]
    F --> G["Call eval_main()"]
    G --> H["Apply editing algorithm"]
    H --> I["Evaluate edit quality"]
    I --> J["Store results"]
    E --> K["Clean up"]
    
    L["Original Model"] --> H
    M["Dataset"] --> I
```

Sources: [experiments/sweep.py:35-68](), [experiments/evaluate.py:40-198]()

## Result Analysis

The results of hyperparameter sweeps are stored as JSON files, organized by algorithm, sweep configuration, and individual edit cases. Each file contains detailed metrics about the performance of that particular parameter configuration.

These results can be analyzed to:
- Identify optimal hyperparameter settings for specific editing tasks
- Understand the sensitivity of the algorithm to different parameters
- Compare performance across different parameter values

Sources: [experiments/evaluate.py:166-191]()

## Practical Usage Example

To run a hyperparameter sweep for MEMIT on the gpt2-xl model using the MultiCounterFact dataset:

```
python experiments/sweep.py \
  --alg_name MEMIT \
  --model_name gpt2-xl \
  --hparams_fname base_params.json \
  --ds_name mcf \
  --sweep_dir results/memit_sweep \
  --num_edits 1 \
  --generation_test_interval 10
```

This command will:
1. Use MEMIT as the editing algorithm
2. Start with base parameters from `hparams/MEMIT/base_params.json`
3. Evaluate on the MultiCounterFact dataset
4. Generate and test all parameter combinations defined in the sweep configuration
5. Store results in `results/memit_sweep`

Sources: [experiments/sweep.py:90-156]()

## Summary

The hyperparameter optimization system provides a flexible framework for exploring parameter spaces in model editing algorithms. By systematically testing different parameter combinations and measuring their performance, users can identify optimal configurations for specific editing tasks and model architectures.

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsets/counterfact.py](dsets/counterfact.py)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



This page documents the datasets used for training and evaluating model editing algorithms in the MEMIT repository. These datasets provide the factual knowledge modifications to test the system's ability to edit knowledge in transformer language models.

For information about how these datasets are evaluated using metrics, see [Evaluation Metrics](#4.1).

## Overview

The MEMIT system uses several specialized datasets for evaluating knowledge editing. These datasets contain examples of factual statements that need to be modified in language models, along with the appropriate target outputs.

```mermaid
flowchart TD
    A["Dataset Classes"] --> B["CounterFactDataset"]
    A --> C["MultiCounterFactDataset"]
    A --> D["MENDQADataset (zsRE)"]
    A --> E["AttributeSnippets"]
    
    B --> F["counterfact.json"]
    C --> G["multi_counterfact.json"]
    D --> H["zsre_mend_eval.json"]
    
    I["Evaluation Framework"] --> J["Dataset Loading"]
    J --> K["Model Editing"]
    K --> L["Quality Assessment"]
    
    J --> |"Loads"| A
    L --> |"Uses"| A
```

Sources: [experiments/evaluate.py:12-17](), [dsets/counterfact.py:13-51]()

## Dataset Types

The codebase supports three main dataset types for evaluating model editing:

### CounterFact

CounterFact is the primary dataset for single-fact editing evaluations. It contains individual factual statements that need to be modified in the language model.

```mermaid
classDiagram
    class CounterFactDataset {
        +data: List[Dict]
        +__init__(data_dir, multi, size)
        +__len__()
        +__getitem__(item)
    }
    
    class Example {
        +case_id: int
        +requested_rewrite: Dict
        +subject: str
        +target_new: Dict
        +target_true: Dict
    }
    
    CounterFactDataset --> Example : contains
```

Sources: [dsets/counterfact.py:13-43]()

### MultiCounterFact

MultiCounterFact extends the CounterFact dataset to support evaluations with multiple simultaneous edits. This dataset is specifically designed for testing mass-editing capabilities like those offered by MEMIT.

```mermaid
classDiagram
    class CounterFactDataset {
        +data: List[Dict]
        +__init__(data_dir, multi, size)
        +__len__()
        +__getitem__(item)
    }
    
    class MultiCounterFactDataset {
        +__init__(data_dir, size)
    }
    
    CounterFactDataset <|-- MultiCounterFactDataset : inherits
```

The MultiCounterFact dataset is identical to CounterFact in structure but contains examples specifically curated for testing multiple edits simultaneously.

Sources: [dsets/counterfact.py:46-51]()

### zsRE Dataset

The zsRE (zero-shot relation extraction) dataset (loaded as `MENDQADataset`) is used primarily for question-answering scenarios, providing a different evaluation perspective than CounterFact.

### AttributeSnippets

This dataset appears to provide contextual information for generation tests during evaluation.

## Dataset Format and Structure

All datasets are stored in JSON format and loaded into memory as Python dictionaries. Here's the typical structure of a dataset entry:

| Field | Description |
|-------|-------------|
| `case_id` | Unique identifier for the edit example |
| `requested_rewrite` | Dictionary containing details about the edit to perform |
| `subject` | The entity to be edited |
| `target_new` | The new fact to be inserted |
| `target_true` | The original fact to be replaced |

Additional fields may be present depending on the specific dataset type.

Sources: [experiments/evaluate.py:145-152]()

## Dataset Loading and Usage

The system automatically downloads dataset files if they're not found in the specified data directory. This ensures that users can get started with evaluations without manually downloading large dataset files.

```mermaid
sequenceDiagram
    participant E as "Evaluation Script"
    participant D as "Dataset Class"
    participant F as "File System"
    participant R as "Remote Server"
    
    E->>D: Initialize(data_dir, size)
    D->>F: Check for dataset file
    alt File not found
        F-->>D: File not present
        D->>R: Download file
        R-->>D: Return file data
        D->>F: Save file
    else File exists
        F-->>D: Return file data
    end
    D->>D: Load JSON data
    D-->>E: Return dataset instance
    E->>E: Iterate through dataset
    E->>E: Apply editing algorithm
    E->>E: Evaluate results
```

The datasets are used in the evaluation workflow as follows:

1. The appropriate dataset class is instantiated based on the evaluation type
2. The dataset is loaded and optionally truncated to a specified size
3. Records are extracted in batches (optionally grouped for multi-edit scenarios)
4. Each record's "requested_rewrite" field provides the editing instructions
5. After editing, the model is evaluated against both the new targets and original facts

Sources: [experiments/evaluate.py:101-109](), [dsets/counterfact.py:22-37]()

## Integration with Evaluation Framework

The evaluation script maps dataset types to their appropriate evaluation methods:

```python
DS_DICT = {
    "mcf": (MultiCounterFactDataset, compute_rewrite_quality_counterfact),
    "cf": (CounterFactDataset, compute_rewrite_quality_counterfact),
    "zsre": (MENDQADataset, compute_rewrite_quality_zsre),
}
```

This mapping ensures that each dataset is evaluated using the appropriate metrics and methods. For CounterFact and MultiCounterFact, the same evaluation function is used, while zsRE has its own specialized evaluation function.

The evaluation process iterates through dataset entries, applies the selected editing algorithm to the model, and then measures the quality of the edits using the appropriate evaluation method.

Sources: [experiments/evaluate.py:33-37](), [experiments/evaluate.py:122-198]()

## Specifying Datasets for Evaluation

When running evaluations, the dataset is specified using the `--ds_name` command-line argument, with the following options:

| Option | Dataset |
|--------|---------|
| `cf` | CounterFact |
| `mcf` | MultiCounterFact |
| `zsre` | zsRE (MENDQADataset) |

Users can also limit the dataset size using the `--dataset_size_limit` parameter, which is useful for quick testing or when computational resources are limited.

Sources: [experiments/evaluate.py:232-263]()

## Dataset Accessibility 

The datasets are automatically downloaded from a remote server when not found locally, making it easier for users to get started with the codebase. The system uses a pre-defined remote URL to fetch the dataset files:

```mermaid
flowchart LR
    A["Local Data Directory"] -->|"Check existence"| B{"File Exists?"}
    B -->|"No"| C["Download from Remote"]
    B -->|"Yes"| D["Load Local File"]
    C --> E["Save to Local Directory"]
    E --> D
    D --> F["Return Dataset"]
```

Sources: [dsets/counterfact.py:22-30]()
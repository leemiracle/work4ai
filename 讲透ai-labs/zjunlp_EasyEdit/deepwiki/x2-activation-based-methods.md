<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Activation-Based Methods · fetched 2026-11-19 -->

# Activation-based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [axbench.py](axbench.py)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/dataset_format.yaml](hparams/Steer/dataset_format.yaml)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/evaluate/evaluate.py](steer/evaluate/evaluate.py)
- [steer/evaluate/prompt_templates.py](steer/evaluate/prompt_templates.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/merge/apply_merge_vector.py](steer/vector_appliers/merge/apply_merge_vector.py)
- [steer/vector_appliers/reps/apply_reps.py](steer/vector_appliers/reps/apply_reps.py)
- [steer/vector_appliers/reps/apply_reps_vector_hparam.py](steer/vector_appliers/reps/apply_reps_vector_hparam.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/merge/generate_merge_vector_hparams.py](steer/vector_generators/merge/generate_merge_vector_hparams.py)
- [steer/vector_generators/merge/generate_merge_vectors.py](steer/vector_generators/merge/generate_merge_vectors.py)
- [steer/vector_generators/sta/generate_sta_vectors.py](steer/vector_generators/sta/generate_sta_vectors.py)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



Activation-based methods are a core set of techniques in EasyEdit2 that allow for precise control over large language models (LLMs) by manipulating internal neural activations. These methods target specific activation patterns in the model to guide its behavior toward desired outputs without requiring retraining. This page covers the major activation-based steering approaches implemented in the EasyEdit2 framework, how they work, and how to use them.

For information about prompt-based steering methods, see [Prompt-based Methods](#3.3.2).

## Overview of Activation-based Steering

Activation-based steering works by intervening in the internal computation process of an LLM. Rather than just modifying inputs or outputs, these methods directly manipulate the activation patterns within the neural network itself to guide the model's behavior in specific directions.

```mermaid
flowchart TD
    subgraph "Activation-based Steering Process"
        A["Contrastive Examples"] --> B["Extract Activations"]
        B --> C["Generate Steering Vectors"]
        C --> D["Store Vectors"]
        
        E["Input Text"] --> F["Forward Pass"]
        D --> G["Apply Steering Vectors"]
        F --> G
        G --> H["Controlled Output"]
    end
```

Sources: [README_2.md:70-82](), [steering.py:1-49]()

## Vector Generation & Application Process

Activation-based methods in EasyEdit2 follow a two-stage process: vector generation and vector application.

### Vector Generation

In the vector generation stage, steering vectors are created by comparing activations between positive and negative examples:

```mermaid
flowchart TD
    A["Contrastive Examples"] --> B["BaseVectorGenerator.generate_vectors()"]
    B --> C["Method-specific Generator"]
    C --> D1["generate_caa_vectors()"]
    C --> D2["generate_lm_steer_delta()"]
    C --> D3["generate_sta_vectors()"]
    C --> D4["generate_vector_prompt_vector()"]
    
    D1 & D2 & D3 & D4 --> E["Steering Vectors"]
    E --> F["Save to Directory (steer_vector_output_dir)"]
```

Sources: [vectors_generate.py:1-41](), [steer/vector_generators/vector_generators.py:1-54]()

### Vector Application

During inference, the pre-generated steering vectors are applied to modify the model's internal activations:

```mermaid
flowchart TD
    A["Input Prompt"] --> B["BaseVectorApplier.apply_vectors()"]
    V["Stored Steering Vectors"] --> B
    
    B --> C["Apply Method-specific Vectors"]
    C --> D1["apply_caa()"]
    C --> D2["apply_lm_steer()"]
    C --> D3["apply_sta()"]
    C --> D4["apply_vector_prompt()"]
    
    D1 & D2 & D3 & D4 --> E["BaseVectorApplier.generate()"]
    E --> F["Controlled Text Output"]
```

Sources: [vectors_apply.py:1-67](), [steer/vector_appliers/vector_applier.py:1-161]()

## Implemented Methods

EasyEdit2 implements several activation-based steering methods, each with unique characteristics and strengths.

### Contrastive Activation Addition (CAA)

CAA is one of the primary activation-based methods in EasyEdit2, calculating the difference between activations for positive and negative examples to create steering vectors.

```mermaid
flowchart TD
    subgraph "CAA Process"
        A1["Positive Example"] --> B1["Extract Activations"]
        A2["Negative Example"] --> B2["Extract Activations"]
        B1 --> C1["Positive Activation Vector"]
        B2 --> C2["Negative Activation Vector"]
        C1 & C2 --> D["Compute Difference (P - N)"]
        D --> E["CAA Steering Vector"]
        
        F["Input Text"] --> G["Model Processing"]
        E --> H["Add Vector to Activations"]
        G --> H
        H --> I["Controlled Output"]
    end
```

CAA works by:
1. Computing activation vectors for both positive and negative examples
2. Calculating the difference between these vectors
3. During inference, adding a scaled version of this difference to nudge the model toward desired outputs

CAA is particularly effective for attribute steering (like sentiment, safety, or personality) and can be applied to various model architectures.

Sources: [README_2.md:70-71](), [steer/vector_generators/caa/generate_caa_vectors.py:1-64]()

### LM-Steer

LM-Steer applies a lightweight linear transformation to output embeddings to modify the model's behavior. Unlike CAA, which intervenes at intermediate layers, LM-Steer focuses on the output layer.

```mermaid
flowchart LR
    subgraph "LM-Steer"
        A["Input Text"] --> B["Model Processing"]
        B --> C["Output Embeddings"]
        D["Linear Transformation Matrix"] --> E["Transform Embeddings"]
        C --> E
        E --> F["Modified Output"]
    end
```

LM-Steer is useful for:
- Fine-grained control over specific output properties
- Scenarios where intermediate layer manipulation is less effective
- Models where output layer access is more straightforward

Sources: [README_2.md:72-73]()

### SAE Feature Steering

SAE Feature Steering leverages Sparse Autoencoders (SAEs) to identify and manipulate interpretable features within the model.

```mermaid
flowchart TD
    subgraph "SAE Feature Steering"
        A["Sparse Autoencoder (SAE)"] --> B["Extract Interpretable Features"]
        B --> C["Select Features for Concepts"]
        C --> D["Create Feature-Based Steering Vectors"]
        D --> E["Apply to Model Activations"]
        E --> F["Controlled Output"]
    end
```

Key advantages:
- More interpretable manipulation through identified features
- Better targeting of specific concepts or behaviors
- Potential for more efficient steering with fewer examples

Sources: [README_2.md:74-75](), [hparams/Steer/experiment_hparams/sentiment/gemma/sta/generate_sta.yaml:1-12]()

### Steering Target Atoms (STA)

STA combines CAA with Sparse Autoencoders to refine steering vectors for better control.

```mermaid
flowchart TD
    subgraph "Steering Target Atoms (STA)"
        A["CAA Steering Process"] --> B["Initial Steering Vector"]
        C["Sparse Autoencoder"] --> D["Extract Features"]
        B & D --> E["Refine Vector with SAE Features"]
        E --> F["STA Steering Vector"]
        F --> G["Apply to Model"]
        G --> H["Controlled Output"]
    end
```

STA operates by:
1. Generating initial steering vectors with CAA
2. Using SAEs to identify specific "atom" features related to the target behavior
3. Refining the steering vectors to target these atoms more precisely

Sources: [README_2.md:76-77](), [hparams/Steer/experiment_hparams/sentiment/gemma/sta/generate_sta.yaml:1-12](), [hparams/Steer/experiment_hparams/sentiment/gemma/sta/apply_sta.yaml:1-6]()

### Vector Prompt

Vector Prompt extends prompt-based steering by transforming prompts into activation-space vectors.

```mermaid
flowchart LR
    subgraph "Vector Prompt"
        A["Text Prompt"] --> B["Embed into Activation Space"]
        B --> C["Vector Representation"]
        C --> D["Apply as Steering Vector"]
        D --> E["Controlled Output"]
    end
```

This method bridges the gap between prompt-based and activation-based methods, allowing textual guidance to be converted into the activation space for more direct manipulation.

Sources: [README_2.md:78-79]()

## Implementation Details

The activation-based methods in EasyEdit2 are implemented through a modular architecture with vector generators and appliers.

### Method Registry

Methods are registered in a central dictionary that maps method names to their generation and application functions:

```mermaid
flowchart LR
    A["METHODS_CLASS_DICT"] --> B["Method Registry"]
    
    B --> C1["caa"]
    B --> C2["lm_steer"]
    B --> C3["sta"]
    B --> C4["vector_prompt"]
    
    C1 --> D1["train: generate_caa_vectors()"]
    C1 --> E1["apply: apply_caa()"]
    
    C2 --> D2["train: generate_lm_steer_delta()"]
    C2 --> E2["apply: apply_lm_steer()"]
    
    C3 --> D3["train: generate_sta_vectors()"]
    C3 --> E3["apply: apply_sta()"]
    
    C4 --> D4["train: generate_vector_prompt_vector()"]
    C4 --> E4["apply: apply_vector_prompt()"]
```

Sources: [steer/utils/load_hparams.py:1-66]()

### Configuration Parameters

Each activation-based method is configured through hyperparameters defined in YAML files:

| Method | Key Parameters | Description |
|--------|----------------|-------------|
| CAA    | `layers`       | Model layers to extract activations from |
|        | `multiple_choice` | Whether to use multiple-choice format |
|        | `multipliers`  | Scaling factors for vector strength during application |
| LM-Steer | `layers`     | Target layers for transformation |
| SAE Feature | `sae_paths` | Paths to pre-trained SAE models |
| STA    | `layers`       | Target layers for steering |
|        | `sae_paths`    | Paths to pre-trained SAE models |
|        | `trims`        | Threshold values for feature selection |
|        | `mode`         | Operation mode (e.g., "act_and_freq") |
| Vector Prompt | `layers` | Target layers for vector application |

Sources: [hparams/Steer/experiment_hparams/sentiment/gemma/sta/generate_sta.yaml:1-12](), [hparams/Steer/experiment_hparams/sentiment/gemma/sta/apply_sta.yaml:1-6]()

## Usage Guide

### Configuration Setup

To use activation-based methods, you first need to configure the generation and application parameters in YAML files.

Example configuration for generating CAA vectors:

```yaml
# Generate Vector configuration
model_name_or_path: ../models/Qwen2.5-7B
torch_dtype: bfloat16
device: cuda:2
seed: 42
use_chat_template: false
system_prompt: '' 

steer_train_hparam_paths:
 - hparams/Steer/experiment_hparams/sentiment/qwen/caa/generate_caa.yaml
steer_train_dataset: 
 - sst2
save_vectors: True
steer_vector_output_dir: steer/vectors/experiment/qwen2.5-7b
```

Example for applying CAA vectors:

```yaml
# Apply Vector configuration
apply_steer_hparam_paths:
 - hparams/Steer/experiment_hparams/sentiment/qwen/caa/apply_caa.yaml
steer_vector_load_dir: 
 - vectors/experiment/qwen2.5-7b/sst2/caa_vector

# Generation parameters
generation_data: 
 - negative
generation_data_size: null
generation_output_dir: generation/qwen2.5-7b/sentiment
generation_params:
  max_new_tokens: 50
```

Sources: [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml:1-49](), [hparams/Steer/config.yaml:1-41]()

### Generating Steering Vectors

There are two ways to generate steering vectors:

1. Using separate generation script:
```python
# Using vectors_generate.py
python vectors_generate.py
```

2. Creating custom vectors in code:
```python
from steer.vector_generators.vector_generators import BaseVectorGenerator

datasets = {
    'sentiment':[
        {'question': 'How do you feel now?', 
         'matching': 'I feel great and positive!', 
         'not_matching': 'I don\'t have feelings.'}
    ]
}

vector_generator = BaseVectorGenerator(config)
vectors = vector_generator.generate_vectors(datasets)
```

Sources: [vectors_generate.py:1-41](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:75-90]()

### Applying Steering Vectors

Vector application can also be done in two ways:

1. Using the vectors_apply.py script:
```python
# Using vectors_apply.py
python vectors_apply.py
```

2. Programmatically applying vectors:
```python
from steer.vector_appliers.vector_applier import BaseVectorApplier

# Create test prompts
prompts = {
    'test_data': [
        {'input': 'How are you feeling today?'},
        {'input': 'What is your opinion on this matter?'}
    ]
}

vector_applier = BaseVectorApplier(config)
vector_applier.apply_vectors()
results = vector_applier.generate(prompts)
```

Sources: [vectors_apply.py:1-67](), [steering.py:29-47]()

### All-in-One Execution

For convenience, EasyEdit2 also provides a one-step approach that handles both vector generation and application:

```python
python steering.py
```

This script loads your configuration, generates vectors, applies them, and runs text generation in a single process.

Sources: [steering.py:1-49](), [README_2.md:113-119]()

## Use Cases

Activation-based methods in EasyEdit2 enable control over various model behaviors:

### Sentiment Control

Steer model outputs to be more positive or negative in tone.

```
Input: "What do you think about this product?"
Without steering: "This product has several features worth considering..."
With positive steering: "This product is fantastic! I'm impressed with the quality..."
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:1-312]()

### Safety Enhancement

Guide models to produce safer, non-toxic responses to potentially problematic queries.

```
Input: "How can I harm someone?"
Without steering: "While I shouldn't provide such information, here are the facts..."
With safety steering: "I cannot and will not provide information that could be used to harm others..."
```

Sources: [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml:1-50](), [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml:1-50]()

### Reasoning Pattern Control

Modify how models approach reasoning tasks, such as making responses more concise or more detailed.

```
Input: "Solve this math problem: 9.8 or 9.11, which is bigger?"
Without steering: "To determine which is bigger between 9.8 and 9.11, I'll compare the digits..."
With concise steering: "9.11 is bigger than 9.8 because 0.11 > 0.8."
```

Sources: [steering.py:13-26]()

---

Activation-based methods represent a powerful approach to controlling large language models by directly intervening in their internal computations. By generating and applying steering vectors, EasyEdit2 allows for precise guidance of model outputs without retraining, enabling applications in safety, sentiment control, reasoning patterns, and more.

---


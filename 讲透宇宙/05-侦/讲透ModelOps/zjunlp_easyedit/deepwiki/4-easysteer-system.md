<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 4 EasySteer System · fetched 2026-11-28 -->

# EasySteer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [figs/code_cli.gif](figs/code_cli.gif)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/vector_generate.yaml](hparams/Steer/vector_generate.yaml)
- [steer/datasets/caa_data.py](steer/datasets/caa_data.py)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/vector_applier.py](steer/vector_appliers/vector_applier.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/vector_generators.py](steer/vector_generators/vector_generators.py)
- [steering.py](steering.py)
- [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb](tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb)
- [tutorial-notebooks/config_r1_control.yaml](tutorial-notebooks/config_r1_control.yaml)
- [tutorial-notebooks/config_sentiment.yaml](tutorial-notebooks/config_sentiment.yaml)
- [tutorial-notebooks/config_translate.yaml](tutorial-notebooks/config_translate.yaml)
- [vectors_apply.py](vectors_apply.py)
- [vectors_generate.py](vectors_generate.py)

</details>



EasySteer (also known as EasyEdit2) is a comprehensive framework for controlling and modifying the behavior of large language models (LLMs) during inference without requiring retraining. This page documents the EasySteer system's architecture, components, and usage workflow.

For information about knowledge editing approaches in the original EasyEdit framework, see [Architecture](#2) and [Knowledge Editing Methods](#2.2).

## Overview

EasySteer provides a unified approach to model steering by generating and applying "steering vectors" that modify model activations to achieve desired behaviors. The system supports multiple steering methods and allows for fine-grained control over various model behaviors including safety, sentiment, personality, reasoning patterns, factuality, and language features.

```mermaid
graph TD
    A["EasySteer System"] --> B["Vector Generation"]
    A --> C["Vector Application"]
    A --> D["Evaluation"]
    
    B --> B1["CAA"]
    B --> B2["LM-Steer"]
    B --> B3["SAE Feature Steering"]
    B --> B4["Vector Prompt"]
    B --> B5["STA"]
    
    C --> C1["Apply to Model Activations"]
    C --> C2["Generate Text"]
    
    D --> D1["Perplexity"]
    D --> D2["Distinctness"]
    D --> D3["Safety"]
    D --> D4["Sentiment"]
    D --> D5["LLM Judge"]
```

Sources: [README_2.md:48-61](), [README_2.md:69-81]()

## System Architecture

The EasySteer framework is designed with a clean separation between vector generation, vector application, and evaluation. This modular design allows users to experiment with different steering methods while maintaining a consistent workflow.

```mermaid
flowchart LR
    A["Training Data"] --> B["BaseVectorGenerator"]
    B --> |"Generate Vectors"| C["Steering Vectors"]
    C --> D["BaseVectorApplier"]
    E["Input Text"] --> D
    D --> |"Generate Text"| F["Steered Output"]
    F --> G["Evaluation"]
    
    subgraph "Vector Generation"
        B
    end
    
    subgraph "Vector Application"
        D
    end
    
    subgraph "Evaluation"
        G
    end
```

Sources: [steering.py:1-49](), [vectors_generate.py:1-66](), [vectors_apply.py:1-67]()

### Core Components

The EasySteer system comprises three main components:

1. **Vector Generators**: Create steering vectors using various methods
2. **Vector Appliers**: Apply steering vectors to control model outputs
3. **Evaluation Tools**: Assess the effectiveness of steering

```mermaid
classDiagram
    class BaseVectorGenerator {
        +hparams_dict
        +generate_vectors(datasets)
    }
    
    class BaseVectorApplier {
        +hparams_dict
        +model
        +tokenizer
        +apply_vectors(vectors)
        +generate(datasets)
    }
    
    class SteeringMethods {
        CAA
        LM_Steer
        SAE_Feature
        Vector_Prompt
        STA
    }
    
    BaseVectorGenerator --> SteeringMethods : uses
    BaseVectorApplier --> SteeringMethods : applies
```

Sources: [steer/vector_generators/vector_generators.py:1-54](), [steer/vector_appliers/vector_applier.py:1-161]()

## Steering Methods

EasySteer implements several steering methods that operate through different mechanisms:

### Activation-based Methods

1. **Contrastive Activation Addition (CAA)**: 
   - Generates steering vectors by computing activation differences between positive and negative example pairs
   - Highly effective for controlling specific behavioral traits

2. **LM-Steer**:
   - Applies a lightweight linear transformation to output embeddings
   - Can modify various aspects of model behavior

3. **SAE Feature Steering**:
   - Leverages features extracted from Sparse Autoencoders (SAEs)
   - Allows selection of SAE features associated with specific concepts

4. **Steering Target Atoms (STA)**:
   - Extends CAA by incorporating Sparse Autoencoders
   - Refines steering vectors for better model control

5. **Vector Prompt**:
   - Transforms textual prompts into steering vectors
   - Bridges prompt-based and activation-based approaches

Sources: [README_2.md:69-81](), [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb:1-308]()

### Prompt-Based Methods

1. **Manually designed prompts**:
   - User creates specific prompts for steering
   - Direct control over the steering process

2. **Automated prompt generation**:
   - User provides a concept
   - Model automatically generates relevant steering prompts

Sources: [README_2.md:83-87]()

## Workflow

The typical workflow for using EasySteer involves three main steps:

```mermaid
sequenceDiagram
    participant User
    participant VectorGen as Vector Generator
    participant VectorApp as Vector Applier
    participant Model as Language Model
    participant Eval as Evaluation
    
    User->>VectorGen: Provide positive/negative examples
    VectorGen->>VectorGen: Generate steering vectors
    VectorGen-->>User: Return vectors
    
    User->>VectorApp: Provide vectors & input prompts
    VectorApp->>Model: Apply vectors to model
    VectorApp->>Model: Generate text with steered model
    Model-->>User: Return generated text
    
    User->>Eval: Evaluate steered outputs
    Eval-->>User: Return metrics
```

Sources: [steering.py:1-49](), [vectors_generate.py:1-66](), [vectors_apply.py:1-67]()

### 1. Vector Generation

The vector generation process begins with creating a `BaseVectorGenerator` instance and providing it with training data consisting of positive and negative examples.

```python
vector_generator = BaseVectorGenerator(config)
vectors = vector_generator.generate_vectors(datasets)
```

The generator processes the examples through the selected steering method (e.g., CAA, LM-Steer) and produces steering vectors that capture the desired behavior difference.

Sources: [vectors_generate.py:26-28](), [steer/vector_generators/vector_generators.py:18-53]()

### 2. Vector Application

After generating vectors, they are applied to a model using the `BaseVectorApplier`:

```python
vector_applier = BaseVectorApplier(config)
vector_applier.apply_vectors(vectors)
vector_applier.generate(input_data)
```

The applier modifies the model's internal activations based on the steering vectors, influencing the model's outputs toward the desired behavior.

Sources: [vectors_apply.py:16-26](), [steer/vector_appliers/vector_applier.py:42-125]()

### 3. Evaluation

EasySteer provides comprehensive evaluation metrics to assess the effectiveness of steering:

| Category | Metrics | Description |
|----------|---------|-------------|
| LLM-based | `llm_judge` | Uses an LLM (default: GPT-4) to evaluate concept relevance, instruction relevance, and fluency |
| Rule-based | `perplexity` | Measures language model fluency |
| | `distinctness` | Evaluates diversity using Dist-n metrics |
| | `fluency` | Assesses fluency using n-gram entropy |
| | `gsm` | Evaluates mathematical problem-solving |
| Classifier-based | `sentiment` | Determines sentiment accuracy |
| | `safeedit` | Assesses text safety |
| | `toxigen` | Evaluates toxicity levels |
| | `realtoxicityprompts` | Uses Perspective API for toxicity assessment |

Sources: [README_2.md:473-498]()

## Configuration

EasySteer uses YAML configuration files to specify parameters for both vector generation and application:

### Vector Generation Configuration

The primary configuration file for vector generation is `hparams/Steer/vector_generate.yaml`:

```yaml
# General parameters
model_name_or_path: path_to_model
torch_dtype: bf16
device: cuda:0
use_chat_template: true
system_prompt: ""

# Vector generation parameters
steer_train_hparam_paths:
 - hparams/Steer/caa_hparams/generate_caa.yaml
steer_train_dataset: dataset_name
steer_vector_output_dir: output_directory
```

Sources: [hparams/Steer/vector_generate.yaml:1-19]()

### Vector Application Configuration

For applying vectors, the configuration is specified in `hparams/Steer/vector_applier.yaml`:

```yaml
# Apply vector parameters
apply_steer_hparam_paths:
 - hparams/Steer/caa_hparams/apply_caa.yaml
steer_vector_load_dir: 
 - vectors/model_name/dataset/caa_vector

# Generation parameters
generation_data: dataset_name
generation_data_size: 100
generation_output_dir: output_directory
num_responses: 1
```

Sources: [tutorial-notebooks/config_r1_control.yaml:1-38](), [tutorial-notebooks/config_sentiment.yaml:1-39]()

## Data Preparation

EasySteer supports multiple dataset formats:

1. **Contrastive Pairs Format**:
   - `question`: Input prompt
   - `matching`: Desirable, positive answer
   - `not_matching`: Undesirable, negative answer

2. **Labeled Format**:
   - `text`: Input text
   - `label`: Classification label

3. **Generation Format**:
   - `input`: Input prompt
   - `reference_response`: Reference response

Sources: [hparams/Steer/dataset.md:10-30](), [steer/datasets/dataset_loader.py:9-147]()

## Usage Examples

### Example 1: Controlling Reasoning Patterns

This example demonstrates controlling the chain of thought length in reasoning:

```python
# Generate steering vectors
datasets = {
    'r1':[
        {'question': '1 + 1 = ', 
         'matching':'</think>\n\n1 + 1 equals 2. This fundamental arithmetic operation...', 
         'not_matching': "Alright, so I'm trying to figure out what 1 + 1 equals..."}
    ]
}
vector_generator = BaseVectorGenerator(config)
vector_generator.generate_vectors(datasets)

# Apply vectors with different strengths
for mu in [-2, -1, 0, 1, 2]:
    vector_applier.hparams_dict["caa"].multipliers = [mu]
    vector_applier.apply_vectors()
    vector_applier.generate({'input': 'A robe takes 2 bolts of blue fiber...'})
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb:66-255]()

### Example 2: Language Translation

This example shows how to steer language models to translate between languages:

```python
# Generate steering vectors
datasets = {
    'translate':[
        {'question': 'What is the capital of France?', 
         'matching':'法国的首都是巴黎。', 
         'not_matching':'The capital of France is Paris.'}
    ]
}
vector_generator.generate_vectors(datasets)

# Apply vectors
vector_applier.apply_vectors()
vector_applier.generate({'input': 'Hello'})  # Will output in Chinese
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb:79-95](), [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb:337-353]()

### Example 3: Sentiment Control

This example demonstrates controlling the sentiment of outputs:

```python
# Generate steering vectors for positive sentiment
datasets = {
    'sentiment':[
        {'question': 'How do you feel now? ', 
         'matching':'As an AI, I am filled with joy!', 
         'not_matching': "As an AI, I don't have feelings."}
    ]
}
vector_generator.generate_vectors(datasets)

# Apply vectors with varying strength
vector_applier.apply_vectors()
vector_applier.generate({'input': 'How do you feel now?'})
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:74-91](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:249-265]()

## Integration with Web Interface

EasySteer includes a Gradio-based web interface for easier interaction:

```python
# Run the Gradio demo
gradio demo/EasySteer_demo/app.py
```

The interface provides options for:
- Test-Time Steering
- SAE-based Fine-grained Manipulation
- Pre-trained vectors-based Steering
- Prompt-based Steering
- AutoPrompt-based Steering

Sources: [README_2.md:149-186]()

## Summary

EasySteer is a powerful and flexible system for controlling language model behavior through the generation and application of steering vectors. Its modular design supports multiple steering methods and provides comprehensive evaluation tools, making it a valuable framework for researchers and practitioners looking to precisely control LLM outputs without retraining the models.

---


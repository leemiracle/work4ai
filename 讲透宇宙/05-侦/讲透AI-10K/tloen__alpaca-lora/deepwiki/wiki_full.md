# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



Alpaca-LoRA is an implementation for efficiently fine-tuning large language models (LLMs) using Low-Rank Adaptation (LoRA) technology. Based on the Stanford Alpaca project, this repository enables parameter-efficient fine-tuning by adapting only a small subset of model parameters rather than the entire model. The result is a system that can produce instruction-following text generation comparable to OpenAI's `text-davinci-003`, but capable of running on consumer hardware, even devices as modest as a Raspberry Pi.

For information about system installation, see [Installation and Setup](#3). For details on the training process, see [Training Pipeline](#4), and for inference capabilities, see [Inference Pipeline](#5).

Sources: [README.md:7-17]()

## System Architecture

Alpaca-LoRA consists of three primary components:

1. **Training Pipeline**: Handles fine-tuning of base models with LoRA adapters
2. **Inference Pipeline**: Provides text generation capabilities with trained models
3. **Export Utilities**: Enables model conversion for various deployment scenarios

### System Components Diagram

```mermaid
graph TD
    subgraph "Main Components"
        finetune["finetune.py"]
        generate["generate.py"]
        export1["export_hf_checkpoint.py"]
        export2["export_state_dict_checkpoint.py"]
    end
    
    subgraph "External Libraries"
        peft["PEFT Library"]
        transformers["Hugging Face Transformers"]
        bitsandbytes["BitsAndBytes"]
        gradio["Gradio"]
    end
    
    subgraph "Data Resources"
        alpaca_data["Alpaca Dataset"]
        templates["Prompt Templates"]
        lora_weights["LoRA Weights"]
    end
    
    subgraph "Utilities"
        prompter["utils/prompter.py"]
        callbacks["utils/callbacks.py"]
    end
    
    finetune -->|"Uses"| peft
    finetune -->|"Uses"| transformers
    finetune -->|"Uses"| bitsandbytes
    finetune -->|"Reads"| alpaca_data
    finetune -->|"Creates"| lora_weights
    
    generate -->|"Uses"| transformers
    generate -->|"Uses"| peft
    generate -->|"Uses"| gradio
    generate -->|"Loads"| lora_weights
    generate -->|"Uses"| prompter
    generate -->|"Uses"| callbacks
    
    export1 -->|"Uses"| transformers
    export1 -->|"Uses"| peft
    export1 -->|"Processes"| lora_weights
    
    export2 -->|"Uses"| transformers
    export2 -->|"Uses"| peft
    export2 -->|"Processes"| lora_weights
    
    prompter -->|"Loads"| templates
```

Sources: [README.md:28-76](), [README.md:94-101]()

## Core Components

### Training System (`finetune.py`)

The `finetune.py` script is the primary entry point for fine-tuning base models with LoRA. It applies PEFT (Parameter-Efficient Fine-Tuning) techniques to the LLaMA model family, provides features for prompt construction, and handles the fine-tuning process.

Key capabilities include:
- Loading base models from Hugging Face
- Configuring LoRA adapters for efficient training
- Processing training data from sources like the Alpaca dataset
- Supporting 8-bit quantization for reduced memory usage
- Applying various hyperparameters to optimize training

#### Training Pipeline Flow

```mermaid
flowchart TD
    A["User/Script"] --> B["Load Base Model"]
    B --> C["Initialize Tokenizer"]
    C --> D["Prepare for 8-bit Training"]
    D --> E["Configure LoRA Adapter"]
    E --> F["Load Training Data"]
    F --> G["Format Prompts"]
    G --> H["Tokenize Inputs"]
    H --> I["Initialize Trainer"]
    I --> J["Fine-tune with LoRA"]
    J --> K["Save LoRA Weights"]
    
    subgraph "Hyperparameters"
        HP1["learning_rate"]
        HP2["batch_size"]
        HP3["micro_batch_size"]
        HP4["num_epochs"]
        HP5["lora_r"]
        HP6["lora_alpha"]
        HP7["lora_target_modules"]
    end
    
    Hyperparameters --> I
```

Sources: [README.md:28-63](), [finetune.py]()

### Inference System (`generate.py`)

The `generate.py` script provides an interface for generating text using fine-tuned models. It loads the base model and applies LoRA weights, creating a complete model capable of generating text based on user inputs through a Gradio web interface.

Key functionalities include:
- Loading base models and LoRA weights
- Supporting 8-bit quantization for inference
- Providing a user-friendly web interface via Gradio
- Configurable generation parameters
- Streaming output capabilities

#### Inference Pipeline Flow

```mermaid
flowchart LR
    A["User"] --> B["Gradio Interface"]
    B --> C["generate.py"]
    
    C --> D["Load Base Model"]
    C --> E["Apply LoRA Weights"]
    
    D --> F["Merged Model"]
    E --> F
    
    F --> G["Generate Text"]
    G --> H["Process Output"]
    H --> B
    B --> A
    
    subgraph "Generation Parameters"
        P1["temperature"]
        P2["top_p"]
        P3["top_k"]
        P4["num_beams"]
        P5["max_tokens"]
        P6["stream_output"]
    end
    
    P1 --> G
    P2 --> G
    P3 --> G
    P4 --> G
    P5 --> G
    P6 --> G
```

Sources: [README.md:65-76](), [generate.py]()

### Export Utilities

Two scripts facilitate model export for deployment:

1. `export_hf_checkpoint.py`: Exports to Hugging Face format
2. `export_state_dict_checkpoint.py`: Exports to PyTorch state dictionary format

These utilities merge LoRA weights back into the base model, enabling integration with projects like llama.cpp or alpaca.cpp for efficient deployment.

#### Export and Deployment Paths

```mermaid
flowchart TD
    A["LoRA Weights"] --> B{"Export Destination"}
    B -->|"Hugging Face Format"| C["export_hf_checkpoint.py"]
    B -->|"State Dict Format"| D["export_state_dict_checkpoint.py"]
    B -->|"Direct Use"| E["generate.py"]
    
    C --> F["HF Model Repository"]
    D --> G["Custom Applications"]
    E --> H["Local Gradio Interface"]
    
    subgraph "Docker Deployment"
        I["Dockerfile"]
        J["docker-compose.yml"]
    end
    
    H --> I
    I --> K["Docker Container"]
    J --> K
```

Sources: [README.md:94-101](), [export_hf_checkpoint.py](), [export_state_dict_checkpoint.py]()

## LoRA Technique

The core innovation in Alpaca-LoRA is the use of Low-Rank Adaptation (LoRA) for efficient fine-tuning. LoRA freezes the pre-trained model weights and adds trainable rank decomposition matrices to specific layers of the model, drastically reducing the number of parameters that need to be updated during training.

### Key advantages of LoRA:
- Reduces memory requirements for fine-tuning
- Enables training on consumer hardware
- Maintains most of the original model's knowledge
- Allows for rapid adaptation to specific tasks
- Provides comparable results to full fine-tuning

### LoRA Adaptation Mechanism

```mermaid
graph TD
    subgraph "Original LLM Architecture"
        A["Input Embeddings"] --> B["Transformer Layers"]
        B --> C["Output Layer"]
        
        subgraph "Attention Mechanism"
            D["Self-Attention"] --> E["Query Projection"]
            D --> F["Key Projection"]
            D --> G["Value Projection"]
            D --> H["Output Projection"]
        end
        
        B --> D
    end
    
    subgraph "LoRA Adaptation"
        I["Low-Rank Matrix A"] --> J["Matrix Multiplication"]
        K["Low-Rank Matrix B"] --> J
        J --> L["Scaled Output: α(AB)"]
    end
    
    E --> M{"+"}
    L --> M
    M --> N["Modified Query Projection"]
    
    G --> O{"+"}
    L --> O
    O --> P["Modified Value Projection"]
```

In the implementation, LoRA adapters are typically applied to the query projection (`q_proj`) and value projection (`v_proj`) matrices in the attention layers. This significantly reduces the number of trainable parameters while maintaining high performance.

Sources: [README.md:7-15](), [README.md:89-90]()

## Dependencies and Requirements

Alpaca-LoRA relies on several key libraries and tools:

| Dependency | Purpose |
|------------|---------|
| PEFT | Implements Low-Rank Adaptation technique |
| Transformers | Provides model architectures and tokenizers |
| bitsandbytes | Enables 8-bit quantization for memory efficiency |
| Gradio | Creates interactive web interface for inference |
| sentencepiece | Handles tokenization for LLaMA models |
| accelerate | Facilitates distributed training |
| datasets | Manages dataset loading and processing |

Sources: [requirements.txt:1-13]()

## Key Features and Capabilities

- **Efficient Training**: Fine-tune models within hours on a single consumer GPU (e.g., RTX 4090)
- **Multiple Model Support**: Compatible with various LLaMA model sizes (7B, 13B, 30B, 65B)
- **Memory Efficiency**: 8-bit quantization reduces memory requirements
- **Interactive Interface**: Gradio web UI for easy testing and demonstration
- **Flexible Export**: Multiple export options for different deployment scenarios
- **Docker Support**: Ready-to-use Docker setup for easy deployment
- **Performance**: Results comparable to OpenAI's `text-davinci-003` model

For detailed information about the training process, see [Training Pipeline](#4).
For guides on using the trained model for inference, see [Inference Pipeline](#5).
For deployment options, see [Model Export and Deployment](#6).

Sources: [README.md:7-17](), [README.md:145-148]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [generate.py](generate.py)

</details>



This document provides a detailed explanation of the Alpaca-LoRA system architecture, focusing on how the various components interact to enable efficient fine-tuning of large language models (LLMs) using Low-Rank Adaptation (LoRA). For specific installation and setup instructions, see [Installation and Setup](#3). For details on how to use the training and inference pipelines, see the [Training Pipeline](#4) and [Inference Pipeline](#5) sections respectively.

## Core System Architecture

Alpaca-LoRA builds upon the Stanford Alpaca project, implementing LoRA as a parameter-efficient fine-tuning technique. This approach allows for effective adaptation of large language models without the need to update all parameters, significantly reducing computational requirements.

```mermaid
graph TD
    subgraph "Core Components"
        baseModel["Base LLM (LlamaForCausalLM)"]
        loraAdapter["LoRA Adapter (PEFT)"]
        fineTunedModel["Fine-tuned Model"]
        
        trainPipeline["Training Pipeline (finetune.py)"]
        inferPipeline["Inference Pipeline (generate.py)"]
        exportUtil1["HF Export (export_hf_checkpoint.py)"]
        exportUtil2["State Dict Export (export_state_dict_checkpoint.py)"]
        
        utilities["Utilities"]
        prompter["Prompter (utils/prompter.py)"]
        callbacks["Callbacks (utils/callbacks.py)"]
    end
    
    baseModel --> loraAdapter
    loraAdapter --> fineTunedModel
    
    trainPipeline --> loraAdapter
    fineTunedModel --> inferPipeline
    fineTunedModel --> exportUtil1
    fineTunedModel --> exportUtil2
    
    utilities --> prompter
    utilities --> callbacks
    
    prompter --> trainPipeline
    prompter --> inferPipeline
    callbacks --> inferPipeline
    
    alpacaData["Alpaca Dataset"] --> trainPipeline
    promptTemplates["Prompt Templates"] --> prompter
```

Sources: [README.md:7-15](), [finetune.py:112-124](), [generate.py:40-73]()

### Core Components Overview

The system consists of several key components that work together:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Base Model | LlamaForCausalLM | Foundation LLM that provides base capabilities |
| LoRA Adapter | PEFT Library | Parameter-efficient fine-tuning mechanism |
| Training Pipeline | finetune.py | Handles fine-tuning the model with LoRA |
| Inference Pipeline | generate.py | Manages text generation with the fine-tuned model |
| Prompter | utils/prompter.py | Formats inputs using templates for training/inference |
| Callbacks | utils/callbacks.py | Supports streaming text generation |
| Export Utilities | export_*_checkpoint.py | Convert fine-tuned models to different formats |

Sources: [README.md:29-102]()

## LoRA Adaptation Mechanism

Low-Rank Adaptation (LoRA) is the core technical innovation that enables efficient fine-tuning of large language models. Instead of updating all parameters in the model, LoRA injects trainable rank decomposition matrices into specific layers while keeping the original weights frozen.

```mermaid
graph TD
    subgraph "Original LLM Architecture"
        input["Input"] --> embedding["Embedding Layer"]
        embedding --> transformerStack["Transformer Layers"]
        transformerStack --> output["Output Layer"]
        
        subgraph "Attention Mechanism"
            selfAttention["Self-Attention"] --> queryProj["Query Projection"]
            selfAttention --> keyProj["Key Projection"]
            selfAttention --> valueProj["Value Projection"]
            
            queryProj --> attnOutput["Attention Output"]
            keyProj --> attnOutput
            valueProj --> attnOutput
        end
    end
    
    subgraph "LoRA Adaptation"
        frozenWeights["Frozen Original Weight Matrix"]
        downProj["Down Projection (A)"]
        upProj["Up Projection (B)"]
        
        inputVector["Input Vector"] --> frozenWeights
        inputVector --> downProj
        downProj --> upProj
        upProj --> scaledOutput["Scaled Output: α(BA)"]
        
        frozenWeights --> originalOutput["Original Output"]
        scaledOutput --> addition["Addition"]
        originalOutput --> addition
        addition --> adaptedOutput["Adapted Output"]
    end
```

Sources: [finetune.py:174-184](), [README.md:7-9]()

In the Alpaca-LoRA implementation, LoRA adaptation is applied to specific attention modules determined by the `lora_target_modules` parameter. By default, it targets the query and value projection matrices (`q_proj`, `v_proj`), but this can be customized.

### LoRA Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 8 | Rank of the decomposition matrices |
| `lora_alpha` | 16 | Scaling factor for the LoRA adaptation |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `lora_target_modules` | `['q_proj', 'v_proj']` | Target modules for LoRA adaptation |

Sources: [finetune.py:41-47](), [finetune.py:176-182]()

The LoRA configuration is defined in the `train` function of `finetune.py`:

```python
config = LoraConfig(
    r=lora_r,
    lora_alpha=lora_alpha,
    target_modules=lora_target_modules,
    lora_dropout=lora_dropout,
    bias="none",
    task_type="CAUSAL_LM",
)
model = get_peft_model(model, config)
```

By adjusting these parameters, users can control the trade-off between model quality and training efficiency.

## Training Pipeline

The training pipeline, implemented in `finetune.py`, handles the process of fine-tuning the base model with LoRA adaptations. This pipeline orchestrates data loading, model preparation, and the training process.

```mermaid
flowchart TD
    A["Load Base Model (LlamaForCausalLM)"] --> B["Initialize Tokenizer (LlamaTokenizer)"]
    B --> C["Prepare for 8-bit Training"]
    C --> D["Configure LoRA Adapter"]
    D --> E["Load Dataset"]
    E --> F["Process Instructions into Prompts"]
    F --> G["Tokenize Prompts"]
    G --> H["Initialize Trainer"]
    H --> I["Execute Training"]
    I --> J["Save LoRA Weights"]
    
    P["Prompter.generate_prompt()"] --> F
    
    subgraph "Training Parameters"
        TP1["batch_size"]
        TP2["learning_rate"]
        TP3["num_epochs"]
        TP4["cutoff_len"]
    end
    
    TP1 --> H
    TP2 --> H
    TP3 --> H
    TP4 --> G
```

Sources: [finetune.py:28-276](), [README.md:29-34]()

### Key Training Components

1. **Base Model Loading**: Loads the pre-trained LLaMA model in 8-bit quantization to reduce memory usage:
   ```python
   model = LlamaForCausalLM.from_pretrained(
       base_model,
       load_in_8bit=True,
       torch_dtype=torch.float16,
       device_map=device_map,
   )
   ```

2. **Data Processing**: Uses the Prompter utility to format instructions into prompts using templates:
   ```python
   def generate_and_tokenize_prompt(data_point):
       full_prompt = prompter.generate_prompt(
           data_point["instruction"],
           data_point["input"],
           data_point["output"],
       )
       tokenized_full_prompt = tokenize(full_prompt)
       # ... additional processing ...
       return tokenized_full_prompt
   ```

3. **Training Configuration**: Configures the training process with hyperparameters:
   ```python
   trainer = transformers.Trainer(
       model=model,
       train_dataset=train_data,
       eval_dataset=val_data,
       args=transformers.TrainingArguments(
           per_device_train_batch_size=micro_batch_size,
           gradient_accumulation_steps=gradient_accumulation_steps,
           warmup_steps=100,
           num_train_epochs=num_epochs,
           learning_rate=learning_rate,
           # ... additional training arguments ...
       ),
       # ... additional configuration ...
   )
   ```

Sources: [finetune.py:112-118](), [finetune.py:148-172](), [finetune.py:232-260]()

## Inference Pipeline

The inference pipeline, implemented in `generate.py`, handles the process of loading the fine-tuned model and generating text based on user inputs. This pipeline connects the model to a Gradio web interface for easy interaction.

```mermaid
flowchart TD
    A["Load Base Model (LlamaForCausalLM)"] --> B["Load LoRA Weights (PeftModel)"]
    B --> C["Merged Model"]
    
    D["User Input"] --> E["Format Prompt (Prompter.generate_prompt)"]
    E --> F["Tokenize Prompt"]
    F --> G["Generate Text"]
    G --> H["Extract Response (Prompter.get_response)"]
    H --> I["Return Output"]
    
    J["Stream Callback (Stream)"] -.-> G
    
    subgraph "Generation Parameters"
        GP1["temperature"]
        GP2["top_p"]
        GP3["top_k"]
        GP4["num_beams"]
        GP5["max_new_tokens"]
    end
    
    GP1 --> G
    GP2 --> G
    GP3 --> G
    GP4 --> G
    GP5 --> G
    
    subgraph "User Interface"
        UI["Gradio Interface"]
    end
    
    D --> UI
    UI --> I
```

Sources: [generate.py:26-195](), [README.md:65-76]()

### Key Inference Components

1. **Model Loading**: Loads the base model and applies the LoRA weights:
   ```python
   model = LlamaForCausalLM.from_pretrained(
       base_model,
       load_in_8bit=load_8bit,
       torch_dtype=torch.float16,
       device_map="auto",
   )
   model = PeftModel.from_pretrained(
       model,
       lora_weights,
       torch_dtype=torch.float16,
   )
   ```

2. **Text Generation**: Configures and executes the text generation process:
   ```python
   def evaluate(
       instruction,
       input=None,
       temperature=0.1,
       top_p=0.75,
       top_k=40,
       num_beams=4,
       max_new_tokens=128,
       stream_output=False,
       **kwargs,
   ):
       prompt = prompter.generate_prompt(instruction, input)
       inputs = tokenizer(prompt, return_tensors="pt")
       input_ids = inputs["input_ids"].to(device)
       generation_config = GenerationConfig(
           temperature=temperature,
           top_p=top_p,
           top_k=top_k,
           num_beams=num_beams,
           **kwargs,
       )
       # ... generation code ...
       yield prompter.get_response(output)
   ```

3. **User Interface**: Provides a Gradio interface for user interaction:
   ```python
   gr.Interface(
       fn=evaluate,
       inputs=[
           gr.components.Textbox(lines=2, label="Instruction"),
           gr.components.Textbox(lines=2, label="Input"),
           # ... other input components ...
       ],
       outputs=[gr.inputs.Textbox(lines=5, label="Output")],
       title="🦙🌲 Alpaca-LoRA",
       # ... additional configuration ...
   ).queue().launch(server_name="0.0.0.0", share=share_gradio)
   ```

Sources: [generate.py:41-73](), [generate.py:87-159](), [generate.py:161-195]()

## Model Export and Deployment

Alpaca-LoRA provides several options for exporting and deploying the fine-tuned model. These options allow for flexibility in how the model is used in different environments.

```mermaid
flowchart TD
    A["Fine-tuned Model"] --> B["Direct Use (generate.py)"]
    A --> C["Hugging Face Export (export_hf_checkpoint.py)"]
    A --> D["PyTorch State Dict Export (export_state_dict_checkpoint.py)"]
    
    B --> E["Gradio Web Interface"]
    C --> F["Hugging Face Model Hub"]
    D --> G["Custom Applications (e.g., llama.cpp)"]
    
    subgraph "Docker Deployment"
        H["Dockerfile"]
        I["docker-compose.yml"]
    end
    
    B --> H
    H --> J["Docker Container"]
    I --> J
```

Sources: [README.md:94-143]()

### Deployment Options

1. **Direct Use**: Running the model with the Gradio interface for local interaction.
   ```bash
   python generate.py \
       --load_8bit \
       --base_model 'decapoda-research/llama-7b-hf' \
       --lora_weights 'tloen/alpaca-lora-7b'
   ```

2. **Docker Deployment**: Containerizing the model for portable deployment.
   ```bash
   docker build -t alpaca-lora .
   docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py \
       --load_8bit \
       --base_model 'decapoda-research/llama-7b-hf' \
       --lora_weights 'tloen/alpaca-lora-7b'
   ```

3. **Exports**: Exporting to different formats for integration with other systems.
   - Hugging Face format via `export_hf_checkpoint.py`
   - PyTorch state dict via `export_state_dict_checkpoint.py`

Sources: [README.md:102-143]()

## Summary

The Alpaca-LoRA architecture provides an efficient approach to fine-tuning large language models using LoRA adaptation. The system consists of:

1. A training pipeline that applies LoRA to specific attention modules while keeping most parameters frozen
2. An inference pipeline that combines the base model with LoRA weights for text generation
3. Export and deployment options for using the fine-tuned model in different environments

This architecture allows for effective fine-tuning of large models with minimal computational resources, making advanced language model adaptation more accessible to researchers and developers with limited hardware.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the Alpaca-LoRA environment, which is necessary for fine-tuning large language models (LLMs) using Low-Rank Adaptation (LoRA). Proper installation is a prerequisite for both the [Training Pipeline](#4) and [Inference Pipeline](#5) operations.

## Installation Options Overview

Alpaca-LoRA offers three main installation methods, each suited for different use cases and environments.

```mermaid
graph TD
    User["User"] --> InstallMethod["Installation Method"]
    InstallMethod -->|"Local Setup"| LocalEnv["Local Environment"]
    InstallMethod -->|"Docker"| DockerContainer["Docker Container"]
    InstallMethod -->|"Docker Compose"| ComposeService["Docker Compose Service"]
    
    LocalEnv --> finetune_py["finetune.py"]
    LocalEnv --> generate_py["generate.py"]
    LocalEnv --> export_hf["export_hf_checkpoint.py"]
    LocalEnv --> export_sd["export_state_dict_checkpoint.py"]
    
    DockerContainer --> finetune_py
    DockerContainer --> generate_py
    
    ComposeService --> generate_py
    
    finetune_py --> TrainingPipeline["Training Pipeline"]
    generate_py --> InferencePipeline["Inference Pipeline"]
    export_hf --> ExportPipeline["Export Pipeline"]
    export_sd --> ExportPipeline
```

Sources: [README.md:19-27](), [README.md:102-117](), [README.md:121-143]()

## System Requirements

### Hardware Requirements

- **For training:** GPU with at least 24GB VRAM (e.g., RTX 3090, RTX 4090, A100)
- **For inference:** GPU with at least 16GB VRAM (8GB when using 8-bit quantization)
- Sufficient disk space for model weights (minimum 20GB)

### Software Requirements

- Python 3.8 or higher
- CUDA 11.6 or higher (for GPU acceleration)
- Git

## Dependencies

Alpaca-LoRA relies on several key Python libraries that provide the foundation for its functionality.

### Dependency Structure

```mermaid
graph TD
    subgraph "Project_Dependencies"
        req_txt["requirements.txt"]
        acc["accelerate"]
        app["appdirs"]
        lora["loralib"]
        bnb["bitsandbytes"]
        blk["black"]
        ds["datasets"]
        fire["fire"]
        peft["PEFT (GitHub)"]
        trans["transformers>=4.28.0"]
        sent["sentencepiece"]
        grad["gradio"]
    end
    
    req_txt --> acc
    req_txt --> app
    req_txt --> lora
    req_txt --> bnb
    req_txt --> blk
    req_txt --> ds
    req_txt --> fire
    req_txt --> peft
    req_txt --> trans
    req_txt --> sent
    req_txt --> grad
    
    subgraph "Installation_Methods"
        pip_install["pip install -r requirements.txt"]
        docker_build["docker build -t alpaca-lora ."]
        compose_up["docker-compose up -d --build"]
    end
    
    pip_install --> req_txt
    docker_build --> req_txt
    compose_up --> docker_build
```

Sources: [requirements.txt:1-12]()

### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| `transformers` | Hugging Face's library for working with pre-trained models |
| `peft` | Parameter-Efficient Fine-Tuning library that implements LoRA |
| `bitsandbytes` | Library for 8-bit quantization to reduce memory usage |
| `gradio` | Web interface library for creating the inference UI |
| `accelerate` | Library for easy distributed training |
| `datasets` | Hugging Face's library for working with datasets |

Sources: [requirements.txt:1-12]()

## Local Setup

The local setup process involves installing Python dependencies directly on your system.

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/tloen/alpaca-lora
   cd alpaca-lora
   ```

2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:19-27]()

### Troubleshooting

If you encounter issues with the `bitsandbytes` library:

1. Install `bitsandbytes` from source:
   ```bash
   git clone https://github.com/TimDettmers/bitsandbytes.git
   cd bitsandbytes
   CUDA_VERSION=117 make cuda11x
   pip install -e .
   ```

2. For Windows users, follow the special instructions mentioned in [README.md:27]().

Sources: [README.md:27]()

## Docker Setup

Docker provides an isolated environment with all dependencies pre-configured.

### Docker Installation Process

```mermaid
flowchart TD
    subgraph "Docker_Setup_Process"
        docker_build["docker build -t alpaca-lora ."]
        docker_run["docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py"]
        access_ui["Access http://localhost:7860"]
        
        docker_build --> docker_run
        docker_run --> access_ui
    end
    
    subgraph "Files_Used"
        dockerfile["Dockerfile"]
        requirements["requirements.txt"]
        generate_py["generate.py"]
    end
    
    docker_build --> dockerfile
    dockerfile --> requirements
    docker_run --> generate_py
```

1. Build the Docker image:
   ```bash
   docker build -t alpaca-lora .
   ```

2. Run the container for inference:
   ```bash
   docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py \
       --load_8bit \
       --base_model 'decapoda-research/llama-7b-hf' \
       --lora_weights 'tloen/alpaca-lora-7b'
   ```

3. Access the Gradio interface at `http://localhost:7860` in your browser.

Sources: [README.md:102-117](), [Dockerfile:1-19]()

## Docker Compose Setup

Docker Compose simplifies the management of Docker containers with a configuration file.

### Docker Compose Installation Process

```mermaid
flowchart TD
    subgraph "Docker_Compose_Setup"
        compose_up["docker-compose up -d --build"]
        access_ui["Access http://localhost:7860"]
        view_logs["docker-compose logs -f"]
        cleanup["docker-compose down --volumes --rmi all"]
        
        compose_up --> access_ui
        compose_up --> view_logs
        compose_up --> cleanup
    end
    
    subgraph "Files_Used"
        compose_yml["docker-compose.yml"]
        dockerfile["Dockerfile"]
        requirements["requirements.txt"]
        generate_py["generate.py"]
    end
    
    compose_up --> compose_yml
    compose_yml --> dockerfile
    dockerfile --> requirements
    compose_yml --> generate_py
```

1. (Optional) Modify the `docker-compose.yml` file to change the model or weights:
   ```yaml
   command: generate.py --load_8bit --base_model $BASE_MODEL --lora_weights 'tloen/alpaca-lora-7b'
   ```

2. Build and run the container:
   ```bash
   docker-compose up -d --build
   ```

3. Access the Gradio interface at `http://localhost:7860` in your browser.

4. View logs:
   ```bash
   docker-compose logs -f
   ```

5. Clean up resources:
   ```bash
   docker-compose down --volumes --rmi all
   ```

Sources: [README.md:121-143](), [docker-compose.yml:1-29]()

## Installation to Usage Flow

The following diagram illustrates how the installation process connects to the core components of the Alpaca-LoRA system:

```mermaid
flowchart TD
    subgraph "Installation_Methods"
        pip["pip install -r requirements.txt"]
        docker["docker build/run"]
        compose["docker-compose up"]
    end
    
    subgraph "Core_Files"
        req["requirements.txt"]
        df["Dockerfile"]
        dc["docker-compose.yml"]
    end
    
    subgraph "Main_Components"
        finetune["finetune.py"]
        generate["generate.py"]
        export_hf["export_hf_checkpoint.py"]
        export_sd["export_state_dict_checkpoint.py"]
    end
    
    subgraph "External_Libraries"
        peft["PEFT"]
        transformers["Transformers"]
        bnb["BitsAndBytes"]
        gradio["Gradio"]
    end
    
    pip --> req
    docker --> df
    compose --> dc
    
    df --> req
    dc --> df
    
    req --> peft
    req --> transformers
    req --> bnb
    req --> gradio
    
    pip --> finetune
    pip --> generate
    pip --> export_hf
    pip --> export_sd
    
    docker --> finetune
    docker --> generate
    
    compose --> generate
    
    peft --> finetune
    peft --> export_hf
    peft --> export_sd
    
    transformers --> finetune
    transformers --> generate
    transformers --> export_hf
    transformers --> export_sd
    
    bnb --> finetune
    bnb --> generate
    
    gradio --> generate
```

Sources: [README.md:7-15](), [requirements.txt:1-12](), [Dockerfile:1-19](), [docker-compose.yml:1-29]()

## Verification

After installation, verify that everything is working by:

1. Running a simple inference:
   ```bash
   python generate.py \
       --load_8bit \
       --base_model 'decapoda-research/llama-7b-hf' \
       --lora_weights 'tloen/alpaca-lora-7b'
   ```

2. Accessing the Gradio interface at `http://localhost:7860` and testing text generation.

Sources: [README.md:65-76]()

## Next Steps

After completing the installation and setup process:

- For fine-tuning a model, proceed to the [Training Pipeline](#4) page
- For generating text with a fine-tuned model, go to the [Inference Pipeline](#5) page
- For exporting and deploying models, see [Model Export and Deployment](#6) page

Sources: [README.md:29-63](), [README.md:65-76](), [README.md:94-101]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



The Alpaca-LoRA training pipeline implements an efficient fine-tuning process for large language models (LLMs) using Low-Rank Adaptation (LoRA). This page provides a technical overview of the training pipeline architecture, components, and workflow. For detailed instructions on executing the training process, see [Training Execution](#4.3), and for data preparation specifics, see [Data Preparation](#4.1).

## Pipeline Overview

The training pipeline is designed to minimize computational requirements by applying parameter-efficient fine-tuning techniques to adapt pre-trained language models for instruction following. The core of this system is the `finetune.py` script, which orchestrates the entire process.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Load Base Model (LlamaForCausalLM)"] --> B["Initialize Tokenizer"]
        B --> C["Prepare for 8-bit Training"]
        C --> D["Configure LoRA Adapter"]
        D --> E["Load Training Data"]
        E --> F["Format Prompts & Tokenize"]
        F --> G["Initialize Trainer"]
        G --> H["Fine-tune with LoRA"]
        H --> I["Save LoRA Weights"]
    end

    subgraph "External Libraries"
        peft["PEFT Library"]
        transformers["HuggingFace Transformers"]
        bitsandbytes["BitsAndBytes"]
    end

    subgraph "Data Resources"
        alpaca_data["Alpaca Dataset"]
        prompt_templates["Prompt Templates"]
    end

    A -.-> transformers
    A -.-> bitsandbytes
    C -.-> bitsandbytes
    D -.-> peft
    E -.-> alpaca_data
    F -.-> prompt_templates
    G -.-> transformers
    H -.-> peft
```

Sources: [finetune.py:112-117](), [finetune.py:119-124](), [finetune.py:174](), [finetune.py:176-184](), [finetune.py:186-225](), [finetune.py:232-260](), [finetune.py:273-275]()

## Key Components and Functions

### 1. Base Model Loading and Configuration

The pipeline begins by loading a pre-trained LLaMA model using 8-bit quantization to reduce memory requirements.

```mermaid
flowchart LR
    A["train()"] --> B["LlamaForCausalLM.from_pretrained()"]
    B --> C["Model loaded in 8-bit"]
    B --> D["Loaded with torch.float16"]
    
    E["LlamaTokenizer.from_pretrained()"] --> F["Configure padding_side='left'"]
    E --> G["Set pad_token_id=0"]
```

Sources: [finetune.py:112-124]()

The 8-bit quantization is a critical optimization that enables fine-tuning of large models on consumer GPUs with limited VRAM.

### 2. LoRA Configuration

LoRA is the key technique that makes efficient fine-tuning possible by adding small trainable matrices to specific layers of the model while keeping most parameters frozen.

```mermaid
flowchart TD
    A["prepare_model_for_int8_training()"] --> B["Model Prepared for 8-bit Training"]
    
    C["LoraConfig"] --> |"Configure"| D["LoRA Parameters"]
    D --> |"r=lora_r"| E["Rank of Update Matrices"]
    D --> |"lora_alpha=lora_alpha"| F["Scaling Factor"]
    D --> |"target_modules=lora_target_modules"| G["Layers to Adapt (q_proj,v_proj)"]
    D --> |"lora_dropout=lora_dropout"| H["Dropout Rate"]
    D --> |"task_type='CAUSAL_LM'"| I["Task Type"]
    
    B --> J["get_peft_model()"]
    C --> J
    J --> K["Model with LoRA Adapters"]
```

Sources: [finetune.py:174-184]()

The LoRA adaptation generally targets the query and value projection matrices in the self-attention layers of the transformer architecture, as seen in the default `lora_target_modules` parameter.

### 3. Data Processing Pipeline

The data processing component loads the training dataset and transforms it into a format suitable for training.

```mermaid
flowchart TD
    A["load_dataset()"] --> B["Raw Dataset"]
    
    B --> C["train_test_split()"]
    C --> D["Training Data"]
    C --> E["Validation Data"]
    
    D --> F["generate_and_tokenize_prompt()"]
    E --> F
    
    F --> G["prompter.generate_prompt()"]
    G --> H["tokenize()"]
    
    H --> I["Tokenized Prompts"]
    I --> |"If train_on_inputs=False"| J["Mask Input Labels with -100"]
    
    I --> K["Ready for Training"]
    J --> K
```

Sources: [finetune.py:148-172](), [finetune.py:186-225]()

The `generate_and_tokenize_prompt` function handles the transformation of raw instruction-input-output triplets into tokenized sequences. The `train_on_inputs` parameter determines whether the model is trained to predict the input text or only the output text.

### 4. Trainer Configuration

The pipeline uses HuggingFace's Trainer API to handle the training loop, gradient accumulation, and checkpointing.

| Parameter | Description | Default Value | Code Reference |
|-----------|-------------|--------------|----------------|
| `micro_batch_size` | Batch size per device | 4 | [finetune.py:35]() |
| `gradient_accumulation_steps` | Steps before weight update | batch_size / micro_batch_size | [finetune.py:89]() |
| `learning_rate` | Learning rate for optimizer | 3e-4 | [finetune.py:37]() |
| `num_epochs` | Number of training epochs | 3 | [finetune.py:36]() |
| `fp16` | Use mixed precision training | True | [finetune.py:242]() |
| `save_steps` | Checkpoint save frequency | 200 | [finetune.py:248]() |
| `eval_steps` | Validation frequency | 200 (if validation enabled) | [finetune.py:247]() |

Sources: [finetune.py:232-260]()

## LoRA Mechanism

Understanding the mechanism behind LoRA is essential for grasping how the training pipeline achieves efficient fine-tuning.

```mermaid
flowchart LR
    subgraph "Original Weight Matrix W"
        W["W (Frozen)"]
    end
    
    subgraph "LoRA Adaptation"
        A["Low-Rank Matrix A"] --> |"Matrix Multiplication"| AB["AB"]
        B["Low-Rank Matrix B"] --> |"Matrix Multiplication"| AB
        AB --> |"Scale by α/r"| scaled["α/r * AB"]
    end
    
    W --> |"Forward Pass"| output["W*x"]
    scaled --> |"Add to output"| final["W*x + α/r*AB*x"]
```

Sources: [finetune.py:176-183]()

LoRA works by decomposing the weight updates into low-rank matrices A and B, where A is a d×r matrix and B is an r×d matrix, with r « d. During training, only these small matrices are updated, which reduces the number of trainable parameters significantly while preserving model quality.

## Data Flow and Processing

The following diagram illustrates how data flows through the training pipeline:

```mermaid
flowchart TD
    A["Alpaca Dataset"] --> |"load_dataset()"| B["Raw Data"]
    B --> |"train_test_split()"| C["Training Split"]
    B --> |"train_test_split()"| D["Validation Split"]
    
    C --> |"map(generate_and_tokenize_prompt)"| E["Tokenized Training Data"]
    D --> |"map(generate_and_tokenize_prompt)"| F["Tokenized Validation Data"]
    
    G["Prompter"] --> |"generate_prompt()"| H["Formatted Prompts"]
    H --> |"tokenize()"| I["Tokenized Sequences"]
    
    E --> J["DataCollatorForSeq2Seq"]
    F --> J
    
    J --> |"Collate into batches"| K["Batched Data"]
    K --> |"Trainer.train()"| L["Training Loop"]
    
    M["Base Model"] --> |"LlamaForCausalLM.from_pretrained()"| N["Loaded Model"]
    N --> |"prepare_model_for_int8_training()"| O["8-bit Model"]
    O --> |"get_peft_model()"| P["Model with LoRA"]
    
    P --> L
    L --> |"model.save_pretrained()"| Q["Saved LoRA Weights"]
```

Sources: [finetune.py:186-225](), [finetune.py:232-260](), [finetune.py:273-275]()

## Hyperparameter Configuration

The training pipeline offers extensive hyperparameter customization. For detailed guidance on selecting optimal values, see [Hyperparameter Configuration](#4.2).

| Category | Parameter | Description | Default Value |
|----------|-----------|-------------|--------------|
| **Training** | `batch_size` | Total batch size | 128 |
|  | `micro_batch_size` | Per-device batch size | 4 |
|  | `num_epochs` | Training epochs | 3 |
|  | `learning_rate` | Optimizer learning rate | 3e-4 |
|  | `cutoff_len` | Maximum sequence length | 256 |
|  | `val_set_size` | Validation set size | 2000 |
| **LoRA** | `lora_r` | Rank of LoRA matrices | 8 |
|  | `lora_alpha` | LoRA scaling factor | 16 |
|  | `lora_dropout` | Dropout probability | 0.05 |
|  | `lora_target_modules` | Layers to apply LoRA | ["q_proj", "v_proj"] |
| **Training Control** | `train_on_inputs` | Train on input text | True |
|  | `group_by_length` | Group similar lengths | False |
|  | `add_eos_token` | Add EOS token | False |

Sources: [finetune.py:28-59]()

## Command Line Interface

The training pipeline is invoked using the command line with the `fire` library, which automatically generates a CLI from the `train()` function signature. Basic usage:

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca'
```

For a complete example with all parameters:

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca' \
    --batch_size 128 \
    --micro_batch_size 4 \
    --num_epochs 3 \
    --learning_rate 1e-4 \
    --cutoff_len 512 \
    --val_set_size 2000 \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --lora_target_modules '[q_proj,v_proj]' \
    --train_on_inputs \
    --group_by_length
```

Sources: [finetune.py:282-283](), [README.md:35-62]()

## Integration with External Systems

The training pipeline integrates with several external libraries and systems:

```mermaid
flowchart TD
    subgraph "Alpaca-LoRA Training Pipeline"
        finetune["finetune.py"]
    end
    
    subgraph "PEFT Library"
        lora["LoraConfig"]
        peft_model["get_peft_model()"]
        prepare["prepare_model_for_int8_training()"]
    end
    
    subgraph "Transformers"
        tokenizer["LlamaTokenizer"]
        model["LlamaForCausalLM"]
        trainer["Trainer"]
        datacollator["DataCollatorForSeq2Seq"]
    end
    
    subgraph "Data Resources"
        hf_datasets["Hugging Face Datasets"]
        alpaca["Alpaca Dataset"]
    end
    
    subgraph "Utilities"
        prompter["Prompter"]
    end
    
    finetune --> model
    finetune --> tokenizer
    finetune --> lora
    finetune --> peft_model
    finetune --> prepare
    finetune --> trainer
    finetune --> datacollator
    finetune --> hf_datasets
    finetune --> prompter
    
    hf_datasets --> alpaca
```

Sources: [finetune.py:5-25](), [finetune.py:112-124](), [finetune.py:176-184](), [finetune.py:232-260]()

## Output and Artifacts

After successful completion, the training pipeline produces:
1. LoRA adapter weights saved in the specified output directory
2. Training logs and metrics if Weights & Biases logging is enabled
3. Checkpoint files saved at regular intervals during training

These artifacts can then be used with the inference pipeline (see [Inference Pipeline](#5)) or exported to different formats (see [Model Export and Deployment](#6)).

Sources: [finetune.py:273-275](), [finetune.py:246-255]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alpaca_data.json](alpaca_data.json)
- [alpaca_data_cleaned_archive.json](alpaca_data_cleaned_archive.json)
- [alpaca_data_gpt4.json](alpaca_data_gpt4.json)
- [lengths.ipynb](lengths.ipynb)

</details>



This document explains how training data is prepared for fine-tuning large language models (LLMs) using the Alpaca-LoRA framework. Data preparation is a critical step in the training pipeline, as the quality and format of the training data directly impact the model's performance. For information about the overall training process, see [Training Pipeline](#4).

## Overview of Data Preparation

Data preparation in Alpaca-LoRA involves processing a dataset of instruction-input-output triplets into a format suitable for fine-tuning language models. The primary dataset used is derived from the Stanford Alpaca project, which contains examples of instructions, optional input context, and expected outputs.

```mermaid
flowchart TD
    A["Raw Data (JSON)"] --> B["Prompt Formatting"]
    B --> C["Tokenization"]
    C --> D["Training Data Ready"]
    
    subgraph "Data Processing Steps"
    B
    C
    end
    
    style A fill:#f6f6f6,stroke:#333,stroke-width:1px
    style D fill:#f6f6f6,stroke:#333,stroke-width:1px
```

Sources: [lengths.ipynb:20-59](), [alpaca_data.json]()

## Data Structure

The Alpaca dataset consists of JSON records with three main fields:

1. **Instruction**: The task or directive given to the model
2. **Input**: Optional additional context or data for the instruction
3. **Output**: The expected response from the model

Here's an example of a data point from the dataset:

```
{
    "instruction": "Classify the following into animals, plants, and minerals",
    "input": "Oak tree, copper ore, elephant",
    "output": "Oak tree: Plant\n Copper ore: Mineral\n Elephant: Animal"
}
```

The variety of instructions in the dataset allows the model to learn to follow different types of directives, from answering questions to generating content to performing analyses.

Sources: [alpaca_data_cleaned_archive.json:67-71](), [alpaca_data.json]()

## Prompt Formatting

Before training, each data point is transformed into a prompt format that the model can learn from. This is done using the `generate_prompt` function, which creates different templates depending on whether the instruction includes input or not.

```mermaid
flowchart TD
    A["Data Point"] --> B{"Has Input?"}
    B -->|"Yes"| C["Format with\nInstruction + Input + Output"]
    B -->|"No"| D["Format with\nInstruction + Output"]
    C --> E["Final Prompt"]
    D --> E
    
    style A fill:#f6f6f6,stroke:#333,stroke-width:1px
    style E fill:#f6f6f6,stroke:#333,stroke-width:1px
```

The prompt templates are designed to clearly separate the instruction, input, and output sections:

**With input:**
```
Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{input}

### Response:
{output}
```

**Without input:**
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response:
{output}
```

These formatted prompts help the model understand the structure of the tasks it's being asked to perform, clearly delineating between the instruction, contextual input, and the expected output.

Sources: [lengths.ipynb:34-54]()

## Tokenization

After formatting the prompts, they need to be converted to tokens that the model can process. Tokenization is performed using the LLaMA tokenizer, which breaks down text into smaller units (tokens) that the model understands.

```mermaid
flowchart LR
    A["Formatted Prompt"] --> B["Tokenizer"]
    B --> C["Token IDs"]
    
    subgraph "Tokenization Process"
        B
    end
    
    style A fill:#f6f6f6,stroke:#333,stroke-width:1px
    style C fill:#f6f6f6,stroke:#333,stroke-width:1px
```

In the Alpaca-LoRA implementation, the tokenizer is configured as follows:

1. The LLaMA tokenizer is initialized with `add_eos_token=True` to add end-of-sequence tokens
2. The pad token is set to be the same as the end-of-sequence token

The tokenized prompts are then ready to be fed into the model for training.

Sources: [lengths.ipynb:24-29](), [lengths.ipynb:57-59]()

## Length Analysis and Considerations

An important aspect of data preparation is analyzing the distribution of prompt lengths. This helps determine appropriate sequence lengths for training and identify potential issues with very long prompts.

```mermaid
flowchart TD
    A["Tokenized Prompts"] --> B["Length Analysis"]
    B --> C["Histogram of\nPrompt Lengths"]
    C --> D["Determine Appropriate\nSequence Length"]
    
    style A fill:#f6f6f6,stroke:#333,stroke-width:1px
    style D fill:#f6f6f6,stroke:#333,stroke-width:1px
```

The notebook `lengths.ipynb` performs this analysis by:

1. Calculating the length of each tokenized prompt
2. Creating a histogram of these lengths
3. Plotting a vertical line at length 256 as a reference point

Understanding the distribution of prompt lengths is crucial for:
- Setting appropriate maximum sequence lengths for training
- Deciding whether to truncate long sequences
- Ensuring efficient batching of data during training

Sources: [lengths.ipynb:89-94]()

## Integration with Training Pipeline

The prepared data is integrated into the training pipeline, where it's used to fine-tune the base model using LoRA.

```mermaid
flowchart TD
    A["Tokenized Data"] --> B["Alpaca Dataset"]
    B --> C["Training DataLoader"]
    C --> D["Fine-tuning with LoRA"]
    
    subgraph "Training Pipeline Integration"
        B
        C
        D
    end
    
    style A fill:#f6f6f6,stroke:#333,stroke-width:1px
    style D fill:#f6f6f6,stroke:#333,stroke-width:1px
```

The key steps in this integration include:
1. Loading the prepared dataset
2. Creating data loaders with appropriate batch sizes and other configurations
3. Feeding the data to the LoRA fine-tuning process

The quality of the prepared data directly influences the quality of the fine-tuned model, making data preparation a critical step in the Alpaca-LoRA workflow.

Sources: [lengths.ipynb:20-59]()

## Data to Model Pathway

This diagram shows the complete path from raw data to model fine-tuning:

```mermaid
flowchart LR
    RawData["Raw Alpaca Data\n(JSON Format)"] --> DataProcessing["generate_prompt()\nFormatting"]
    DataProcessing --> Tokenization["LlamaTokenizer\nTokenization"]
    Tokenization --> TokenizedData["Tokenized\nPrompts"]
    TokenizedData --> DataLoader["Training\nDataLoader"]
    DataLoader --> ModelTraining["LoRA\nFine-tuning"]
    
    subgraph "Natural Language Space"
        RawData
        DataProcessing
    end
    
    subgraph "Code Entity Space"
        Tokenization
        TokenizedData
        DataLoader
        ModelTraining
    end
    
    style RawData fill:#f6f6f6,stroke:#333,stroke-width:1px
    style ModelTraining fill:#f6f6f6,stroke:#333,stroke-width:1px
```

This diagram illustrates how data moves from natural language space (raw text) to the code entity space (tokens and computational objects) that the model can process during fine-tuning.

Sources: [lengths.ipynb:20-59]()

## Data Structure Mapping

The following diagram shows how the data structures are mapped and transformed during preparation:

```mermaid
classDiagram
    class "AlpacaDataPoint" {
        +String instruction
        +String input
        +String output
    }
    
    class "FormattedPrompt" {
        +String text
    }
    
    class "TokenizedPrompt" {
        +Array input_ids
        +Array attention_mask
    }
    
    "AlpacaDataPoint" --> "FormattedPrompt" : generate_prompt()
    "FormattedPrompt" --> "TokenizedPrompt" : tokenizer()
```

This diagram shows how the raw data point structure is transformed into formatted text and then into tokenized inputs that the model can process.

Sources: [lengths.ipynb:24-59](), [alpaca_data.json]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



This page documents the hyperparameters used in Alpaca-LoRA's fine-tuning process and explains how to configure them for optimal results. For information about running the training process itself, see [Training Execution](#4.3).

## Overview

Alpaca-LoRA fine-tuning is controlled through various hyperparameters that determine how the model adapts to new data. These parameters are passed to the `train()` function in `finetune.py` and significantly impact both training efficiency and final model performance.

```mermaid
flowchart TD
    subgraph "Hyperparameter Categories"
        A["train() Function Parameters"] --> B["Model/Data Parameters"]
        A --> C["Training Hyperparameters"]
        A --> D["LoRA-specific Parameters"]
        A --> E["LLM Hyperparameters"]
        A --> F["Experiment Tracking"]
    end
    
    subgraph "System Impact"
        B --> G["Base Model Selection\nand Data Processing"]
        C --> H["Training Process Control"]
        D --> I["LoRA Adapter Configuration"]
        E --> J["Tokenization & Prompt Handling"]
        F --> K["Training Monitoring"]
    end
    
    G --> L["Fine-tuned LoRA Model"]
    H --> L
    I --> L
    J --> H
    K -.-> H
```

Sources: [finetune.py:28-59]()

## Model and Data Parameters

These parameters define the foundational elements of your fine-tuning task.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_model` | "" (required) | The base model to fine-tune (e.g., "decapoda-research/llama-7b-hf") |
| `data_path` | "yahma/alpaca-cleaned" | Dataset path (Hugging Face dataset ID or local JSON/JSONL file) |
| `output_dir` | "./lora-alpaca" | Directory to save the fine-tuned model |

Sources: [finetune.py:30-33](), [README.md:38-42]()

The `base_model` parameter is used to load the pre-trained model via `LlamaForCausalLM.from_pretrained()` while `data_path` determines which dataset is loaded for fine-tuning.

## Training Hyperparameters

These parameters control the core aspects of the training process.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 128 | Total batch size across all devices |
| `micro_batch_size` | 4 | Batch size per device/gradient step |
| `num_epochs` | 3 | Number of training epochs |
| `learning_rate` | 3e-4 | Learning rate for optimization |
| `cutoff_len` | 256 | Maximum sequence length (tokens will be truncated) |
| `val_set_size` | 2000 | Size of validation set (0 to disable validation) |

Sources: [finetune.py:34-39](), [README.md:51-56]()

```mermaid
flowchart TD
    subgraph "Training Parameter Flow"
        batch_size --> gradient_accumulation["gradient_accumulation_steps = batch_size / micro_batch_size"]
        micro_batch_size --> gradient_accumulation
        
        gradient_accumulation --> TrainingArgs["TrainingArguments"]
        num_epochs --> TrainingArgs
        learning_rate --> TrainingArgs
        
        cutoff_len --> tokenize["tokenize() Function"]
        tokenize --> train_data["Tokenized Training Data"]
        
        val_set_size --> data_split["train_test_split()"]
        data_split --> val_data["Validation Dataset"]
        
        TrainingArgs --> Trainer["transformers.Trainer"]
        train_data --> Trainer
        val_data --> Trainer
    end
```

Sources: [finetune.py:89](), [finetune.py:127-146](), [finetune.py:213-225](), [finetune.py:232-260]()

## LoRA-specific Hyperparameters

These parameters configure the Low-Rank Adaptation technique that makes efficient fine-tuning possible.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 8 | Rank of the LoRA update matrices |
| `lora_alpha` | 16 | LoRA scaling factor (alpha/r is the final scale) |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `lora_target_modules` | ["q_proj", "v_proj"] | List of module names to apply LoRA to |

Sources: [finetune.py:41-47](), [README.md:57-60]()

These parameters are used to create a `LoraConfig` object that determines how the LoRA adapter is applied to the base model.

```mermaid
flowchart LR
    subgraph "LoRA Mechanism"
        input["Input"] --> W["Original Weight Matrix\n(frozen)"]
        W --> output1["Original Output"]
        
        input --> A["Matrix A\n(size: d×r)"]
        A --> B["Matrix B\n(size: r×d)"]
        B --> scale["Scale by alpha/r"]
        scale --> output2["LoRA Output"]
        
        output1 --> add(("+"))
        output2 --> add
        add --> final["Final Output"]
    end
    
    subgraph "Parameter Influence"
        lora_r["lora_r\n(rank value)"] -.-> A
        lora_r -.-> B
        lora_alpha["lora_alpha\n(scaling factor)"] -.-> scale
        lora_target_modules["lora_target_modules\n(which matrices to adapt)"] -.-> W
        lora_dropout["lora_dropout\n(regularization)"] -.-> A
    end
```

Sources: [finetune.py:176-183]()

## LLM Hyperparameters

These parameters affect how the language model processes inputs and generates outputs during training.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `train_on_inputs` | True | If False, mask input tokens in loss calculation |
| `add_eos_token` | False | Whether to add EOS token to user prompts |
| `group_by_length` | False | Group similar-length sequences together for efficiency |

Sources: [finetune.py:49-51](), [README.md:61-62]()

The `train_on_inputs` parameter is particularly important as it determines whether the model learns from the prompt tokens or only from the completion. When set to `False`, the loss for prompt tokens is masked out using `-100` values in [finetune.py:155-171]().

## Experiment Tracking Parameters

These parameters configure integration with Weights & Biases for experiment tracking.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `wandb_project` | "" | Weights & Biases project name |
| `wandb_run_name` | "" | Name of the run in W&B |
| `wandb_watch` | "" | W&B watch mode ("false", "gradients", or "all") |
| `wandb_log_model` | "" | Whether to log model to W&B ("false" or "true") |

Sources: [finetune.py:53-56](), [finetune.py:101-110]()

## Additional Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `resume_from_checkpoint` | None | Path to checkpoint to resume training from |
| `prompt_template_name` | "alpaca" | Prompt template to use from templates directory |

Sources: [finetune.py:57-58](), [finetune.py:191-210]()

## Hyperparameter Configuration in Practice

### Command-Line Configuration

Here's an example of running `finetune.py` with custom hyperparameters:

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca' \
    --batch_size 128 \
    --micro_batch_size 4 \
    --num_epochs 3 \
    --learning_rate 1e-4 \
    --cutoff_len 512 \
    --val_set_size 2000 \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --lora_target_modules '[q_proj,v_proj]' \
    --train_on_inputs \
    --group_by_length
```

Sources: [README.md:47-62]()

### Official Model Configuration

The official Alpaca-LoRA adapter available at [`tloen/alpaca-lora-7b`](https://huggingface.co/tloen/alpaca-lora-7b) was trained with these hyperparameters:

```bash
python finetune.py \
    --base_model='decapoda-research/llama-7b-hf' \
    --num_epochs=10 \
    --cutoff_len=512 \
    --group_by_length \
    --output_dir='./lora-alpaca' \
    --lora_target_modules='[q_proj,k_proj,v_proj,o_proj]' \
    --lora_r=16 \
    --micro_batch_size=8
```

Notice that this configuration uses a higher number of epochs (10 instead of 3), targets all attention projection matrices (including `k_proj` and `o_proj`), and uses a higher rank (16 instead of 8).

Sources: [README.md:80-92]()

## Configuration Flow Through System

The following diagram illustrates how hyperparameters flow through the system during training:

```mermaid
flowchart TD
    subgraph "Hyperparameter Processing"
        cmd["Command-line Arguments"] --> fire["Python Fire Library"]
        fire --> train["train() Function"]
        
        train --> model_loading["Model Loading\n(base_model)"]
        train --> data_loading["Data Loading\n(data_path)"]
        train --> lora_config["LoRA Configuration\n(lora_r, lora_alpha, etc.)"]
        train --> trainer_config["Trainer Configuration\n(batch_size, learning_rate, etc.)"]
        
        model_loading --> model["LlamaForCausalLM"]
        model --> prepared_model["prepare_model_for_int8_training()"]
        
        lora_config --> lora["LoraConfig"]
        prepared_model --> peft_model["get_peft_model()"]
        lora --> peft_model
        
        data_loading --> dataset["Training Dataset"]
        dataset --> tokenized_data["Tokenized Data"]
        
        peft_model --> trainer["transformers.Trainer"]
        tokenized_data --> trainer
        trainer_config --> trainer
        
        trainer --> fine_tuned["Fine-tuned LoRA Model"]
        fine_tuned --> save["Save to output_dir"]
    end
```

Sources: [finetune.py:112-184](), [finetune.py:232-275]()

## Hyperparameter Selection Guidelines

### Memory Considerations

| Available GPU Memory | Recommended Settings |
|---------------------|----------------------|
| 8-12 GB | `micro_batch_size=1`, `lora_r=4`, focus on `q_proj` and `v_proj` only |
| 16-24 GB | `micro_batch_size=2-4`, `lora_r=8`, can include more target modules |
| 24+ GB | `micro_batch_size=4-8`, `lora_r=16`, can target all attention modules |

Sources: [finetune.py:112-117]()

### LoRA Target Modules Selection

The `lora_target_modules` parameter determines which parts of the model are fine-tuned. Options include:

- **Minimal adaptation**: `['q_proj']` - Only query projections
- **Default adaptation**: `['q_proj', 'v_proj']` - Query and value projections
- **Comprehensive adaptation**: `['q_proj', 'k_proj', 'v_proj', 'o_proj']` - All attention projections

More comprehensive adaptation typically yields better results but requires more computation.

Sources: [finetune.py:44-47](), [README.md:80-92]()

### Learning Rate Selection

LoRA adaptation typically uses higher learning rates than full fine-tuning:

- **Conservative**: `1e-4`
- **Default**: `3e-4`
- **Aggressive**: `5e-4`

Higher learning rates can lead to faster convergence but may cause instability.

Sources: [finetune.py:37]()

## Conclusion

Proper hyperparameter configuration is essential for effective fine-tuning with Alpaca-LoRA. The most impactful parameters to consider adjusting are:

1. `micro_batch_size` and `batch_size` (based on your hardware)
2. `lora_r` and `lora_target_modules` (balance between adaptation quality and training speed)
3. `learning_rate` and `num_epochs` (balance between convergence speed and stability)

For training execution details, see [Training Execution](#4.3).

Sources: [finetune.py:28-59](), [README.md:47-62](), [README.md:80-92]()

---

# Page: Training Execution

# Training Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



This document provides detailed instructions on how to execute the training process in the Alpaca-LoRA project. It covers how to run the training script, essential parameters, and the underlying execution flow. For information about preparing your data before training, see [Data Preparation](#4.1), and for details on selecting appropriate hyperparameters, refer to [Hyperparameter Configuration](#4.2).

## Command-Line Interface

Training is initiated through the `finetune.py` script, which uses the Python Fire library to create a command-line interface from the `train()` function. The basic command structure is:

```bash
python finetune.py \
    --base_model 'MODEL_NAME' \
    --data_path 'DATA_SOURCE' \
    --output_dir 'OUTPUT_DIRECTORY'
```

Only the `base_model` parameter is required, with others having sensible defaults.

Sources: [finetune.py:282-283](), [README.md:35-42]()

## Training Process Flow

The training execution follows a sequence of steps that prepare the model, data, and training environment before executing the actual training loop:

```mermaid
flowchart TD
    subgraph "Training Execution Flow"
        A["Command Line Arguments"] --> B["train() Function"]
        B --> C["Environment Setup"]
        C --> D["Model Loading"]
        D --> E["Tokenizer Setup"]
        E --> F["Prepare Int8 Training"]
        F --> G["LoRA Configuration"]
        G --> H["Dataset Loading"]
        H --> I["Data Processing"]
        I --> J["Trainer Setup"]
        J --> K["Training Loop"]
        K --> L["Model Saving"]
    end
```

Sources: [finetune.py:28-280]()

### Model Loading and Preparation

The system loads the base language model (LLaMA) with 8-bit quantization to reduce memory usage:

```mermaid
flowchart LR
    subgraph "Model Loading Process"
        A["base_model parameter"] --> B["LlamaForCausalLM.from_pretrained()"]
        B --> C["load_in_8bit=True"]
        B --> D["torch_dtype=torch.float16"]
        B --> E["Model Object"]
        F["prepare_model_for_int8_training()"] --> G["Int8-ready Model"]
        E --> F
    end
```

The tokenizer is also loaded and configured with padding settings:

```
tokenizer = LlamaTokenizer.from_pretrained(base_model)
tokenizer.pad_token_id = 0  # Set to 'unk' token
tokenizer.padding_side = "left"  # For batched inference
```

Sources: [finetune.py:112-124](), [finetune.py:174]()

### LoRA Configuration and Application

Low-Rank Adaptation (LoRA) is configured and applied to the model:

```mermaid
flowchart TD
    subgraph "LoRA Configuration Process"
        A["LoraConfig"] --> |"Parameters:"|B["r, lora_alpha,\ntarget_modules, lora_dropout"]
        B --> C["get_peft_model()"]
        D["Base Model"] --> C
        C --> E["LoRA-adapted Model"]
    end
```

Key LoRA parameters include:
- `lora_r`: Rank of the update matrices
- `lora_alpha`: Scaling factor for the updates
- `lora_target_modules`: Which modules to apply LoRA to (typically `q_proj` and `v_proj`)
- `lora_dropout`: Dropout rate for LoRA layers

Sources: [finetune.py:176-184]()

### Data Loading and Processing

The training data is loaded from the specified source and processed into the format required by the model:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        A["data_path"] --> B["load_dataset()"]
        B --> C["Dataset Object"]
        C --> D["train_test_split()"]
        D --> E["Train Dataset"]
        D --> F["Validation Dataset"]
        E --> G["generate_and_tokenize_prompt()"]
        F --> H["generate_and_tokenize_prompt()"]
        G --> I["Processed Train Data"]
        H --> J["Processed Validation Data"]
    end
```

The `generate_and_tokenize_prompt` function:
1. Uses the `Prompter` class to format instructions, inputs, and outputs into prompts
2. Tokenizes these prompts
3. Optionally masks input prompts in the loss calculation

Sources: [finetune.py:148-172](), [finetune.py:186-225]()

### Trainer Setup and Execution

The Hugging Face `Trainer` class orchestrates the training process:

```mermaid
flowchart TD
    subgraph "Trainer Configuration and Execution"
        A["transformers.Trainer()"] --> |"Components:"|B["model\ndatasets\ndata_collator"]
        A --> |"Training Arguments:"|C["batch_size\nlearning_rate\nnum_epochs\nsave_settings\nevaluation_settings"]
        B --> D["trainer.train()"]
        C --> D
        D --> E["Training Loop"]
        E --> F["model.save_pretrained()"]
    end
```

The Trainer handles:
- Batching and gradient accumulation
- Learning rate scheduling
- Model checkpointing
- Evaluation (if validation data is provided)
- Integration with monitoring tools like Weights & Biases

Sources: [finetune.py:232-274](), [finetune.py:275]()

## Key Parameters and Their Effects

The training script accepts numerous parameters that control different aspects of the training process:

### Model and Data Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_model` | (Required) | Path to the pretrained model |
| `data_path` | "yahma/alpaca-cleaned" | Dataset to use for training |
| `output_dir` | "./lora-alpaca" | Directory to save outputs |
| `prompt_template_name` | "alpaca" | Template for formatting prompts |

Sources: [finetune.py:30-33](), [finetune.py:58]()

### Training Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 128 | Total batch size across all devices |
| `micro_batch_size` | 4 | Batch size per device per step |
| `num_epochs` | 3 | Number of training epochs |
| `learning_rate` | 3e-4 | Learning rate |
| `cutoff_len` | 256 | Maximum token length for inputs |
| `val_set_size` | 2000 | Size of validation set |

Sources: [finetune.py:34-39]()

### LoRA Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 8 | Rank of LoRA update matrices |
| `lora_alpha` | 16 | LoRA scaling factor |
| `lora_dropout` | 0.05 | Dropout rate for LoRA layers |
| `lora_target_modules` | ["q_proj", "v_proj"] | Which modules to apply LoRA to |

Sources: [finetune.py:41-47]()

### Additional Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `train_on_inputs` | True | Whether to train on input prompts or mask them in loss |
| `add_eos_token` | False | Whether to add EOS token to inputs |
| `group_by_length` | False | Group similar-length examples for efficiency |
| `resume_from_checkpoint` | None | Path to checkpoint to resume from |

Sources: [finetune.py:49-58]()

## Example Commands

### Basic Training

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca'
```

### Advanced Training with Custom Settings

```bash
python finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca' \
    --batch_size 128 \
    --micro_batch_size 4 \
    --num_epochs 3 \
    --learning_rate 1e-4 \
    --cutoff_len 512 \
    --val_set_size 2000 \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --lora_target_modules '[q_proj,v_proj]' \
    --train_on_inputs \
    --group_by_length
```

Sources: [README.md:37-62](), [README.md:83-91]()

## Training Process Monitoring

During training, various metrics and information are displayed:

1. Initial parameter settings (displayed at start)
2. Model trainable parameters (percentage of model being trained)
3. Training loss (displayed at logging_steps interval)
4. Evaluation metrics (if validation data provided)
5. Checkpoint saving information

You can also use Weights & Biases for more detailed monitoring by setting the `wandb_project` parameter.

Sources: [finetune.py:60-85](), [finetune.py:211](), [finetune.py:243-255]()

## Distributed Training

The system supports distributed training across multiple GPUs:

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        A["WORLD_SIZE > 1"] --> B["Distributed Data Parallel (DDP)"]
        B --> C["device_map = LOCAL_RANK"]
        C --> D["Adjusted Gradient Accumulation"]
        D --> E["Trainer with ddp_find_unused_parameters=False"]
    end
```

For multi-GPU setups without DDP, the system uses model parallelism:

```python
if not ddp and torch.cuda.device_count() > 1:
    model.is_parallelizable = True
    model.model_parallel = True
```

Sources: [finetune.py:93-98](), [finetune.py:227-230](), [finetune.py:252]()

## Post-Training Operations

After training completes, the LoRA model is saved to the specified output directory:

```python
model.save_pretrained(output_dir)
```

This saves the LoRA adapter weights, which can later be loaded for inference or further fine-tuning. The adapter weights are much smaller than the full model, typically only a few megabytes.

To use the trained model for generation, see the [Inference Pipeline](#5) documentation.

Sources: [finetune.py:275](), [README.md:65-76]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**: Reduce `micro_batch_size` or `cutoff_len`
2. **Slow Training**: Increase `micro_batch_size` (if memory allows) or enable `group_by_length`
3. **Poor Model Quality**: Adjust LoRA parameters like `lora_r` and `lora_alpha`, or increase `num_epochs`
4. **Missing Keys Warning**: This is expected and can be safely ignored
   
Sources: [finetune.py:277-278](), [README.md:26-27]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



This document details the text generation process in the Alpaca-LoRA project, focusing on how the system loads pretrained models, applies LoRA weights, and generates responses to user instructions. For information about training the model, see [Training Pipeline](#4), and for details about exporting the model, see [Model Export and Deployment](#6).

## Overview

The inference pipeline enables users to interact with a fine-tuned language model through a simple web interface or command-line arguments. It transforms user prompts into generated text responses using the LoRA-adapted language model. The primary implementation is in `generate.py`, which handles model loading, text generation, and provides a Gradio-based user interface.

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        A["User Input"] --> B["Prompt Formatting"]
        B --> C["Tokenization"]
        C --> D["Model Inference"]
        D --> E["Output Processing"]
        E --> F["Response"]
    end
    
    subgraph "Model Components"
        G["Base LLaMA Model"] --> J
        H["LoRA Weights"] --> J
        J["Merged Model"]
    end
    
    J --> D
```

Sources: [generate.py:26-86](), [README.md:65-76]()

## Pipeline Components

### Model Initialization

The inference pipeline starts by loading the base LLaMA model and the fine-tuned LoRA weights, then combining them to create a complete model for inference. This process handles various device types (CUDA, MPS, CPU) and supports optimizations like 8-bit quantization to reduce memory usage.

```mermaid
flowchart LR
    subgraph "Model Initialization"
        A["Load Base Model<br>LlamaForCausalLM.from_pretrained()"] --> B["Load Tokenizer<br>LlamaTokenizer.from_pretrained()"]
        B --> C["Apply LoRA Weights<br>PeftModel.from_pretrained()"]
        C --> D["Configure Model Parameters<br>pad_token_id, bos_token_id, eos_token_id"]
        D --> E["Set Model to Eval Mode<br>model.eval()"]
    end
```

Sources: [generate.py:34-86]()

### Text Generation Flow

The core of the inference pipeline is the `evaluate` function, which takes user instructions and optional input, then generates appropriate responses.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["User Instruction<br>& Optional Input"] --> B["Generate Prompt<br>prompter.generate_prompt()"]
        B --> C["Tokenize Prompt<br>tokenizer()"]
        C --> D["Configure Generation Parameters<br>GenerationConfig"]
        
        subgraph "Generation Mode"
            E["Stream Output"] --> F["Streaming Generation<br>with Callbacks"]
            G["Batch Output"] --> H["Standard Generation<br>model.generate()"]
        end
        
        D --> I{"Stream?"}
        I -->|"Yes"| E
        I -->|"No"| G
        
        F --> J["Decode Tokens<br>tokenizer.decode()"]
        H --> K["Decode Sequence<br>tokenizer.decode()"]
        
        J --> L["Extract Response<br>prompter.get_response()"]
        K --> L
        
        L --> M["Final Output"]
    end
```

Sources: [generate.py:87-159]()

## Generation Parameters

The inference pipeline provides several parameters to control text generation behavior. These parameters are exposed through the Gradio interface and can be adjusted by users.

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| Temperature | 0.1 | 0-1 | Controls randomness of output. Lower values make output more deterministic. |
| Top p | 0.75 | 0-1 | Nucleus sampling parameter that determines token selection based on cumulative probability. |
| Top k | 40 | 0-100 | Limits token selection to top k most probable tokens. |
| Beams | 4 | 1-4 | Number of beams for beam search. Higher values consider more alternatives. |
| Max tokens | 128 | 1-2000 | Maximum number of new tokens to generate. |
| Stream output | False | Boolean | Whether to stream output token by token or return complete response. |

These parameters are passed to the Hugging Face `GenerationConfig` object, which controls the generation behavior of the model.

Sources: [generate.py:87-107](), [generate.py:161-185]()

## Streaming Implementation

The Alpaca-LoRA inference pipeline supports streaming generation, where tokens are produced one at a time rather than all at once. This provides a more interactive experience similar to ChatGPT.

```mermaid
flowchart TD
    subgraph "Streaming Generation"
        A["Stream Class<br>from utils/callbacks.py"] --> B["Custom StoppingCriteria<br>Implementation"]
        B --> C["generate_with_callback()<br>Function"]
        C --> D["Iteratorize Class<br>for Iterator Creation"]
        D --> E["Token-by-Token<br>Generation"]
        E --> F["Decode and<br>Yield Each Token"]
    end
```

The streaming implementation uses a clever technique with custom stopping criteria to create an iterator that generates one token at a time. This allows the interface to display generated text progressively.

Sources: [generate.py:117-146](), [utils/callbacks.py]()

## Gradio Interface

The inference pipeline provides a web-based user interface built with Gradio, allowing users to interact with the model through a simple form.

```mermaid
flowchart TD
    subgraph "Gradio Interface Components"
        A["Instruction<br>Textbox"] --> G["evaluate()<br>Function"]
        B["Input<br>Textbox"] --> G
        C["Temperature<br>Slider"] --> G
        D["Top p<br>Slider"] --> G
        E["Top k<br>Slider"] --> G
        F["Beams<br>Slider"] --> G
        H["Max tokens<br>Slider"] --> G
        I["Stream output<br>Checkbox"] --> G
        
        G --> J["Output<br>Textbox"]
    end
```

The Gradio interface provides a simple way for users to:
1. Enter instructions and optional input text
2. Adjust generation parameters via sliders
3. Toggle streaming output
4. View the generated response

Sources: [generate.py:161-195]()

## Command-Line Usage

The inference pipeline can be initiated via command line with various parameters:

```
python generate.py \
    --load_8bit \
    --base_model 'decapoda-research/llama-7b-hf' \
    --lora_weights 'tloen/alpaca-lora-7b'
```

Key parameters include:
- `--load_8bit`: Enable 8-bit quantization for reduced memory usage
- `--base_model`: Specify the base LLaMA model to use
- `--lora_weights`: Specify the LoRA weights to apply
- `--prompt_template`: Custom prompt template (defaults to alpaca)
- `--server_name`: Server hostname (default: 0.0.0.0)
- `--share_gradio`: Whether to create a public Gradio share link

Sources: [generate.py:26-33](), [README.md:65-76]()

## Integration With Other Components

The inference pipeline interacts with several utility components:

1. **Prompter**: Handles prompt formatting based on templates (see [Prompt Templates](#5.1))
2. **Callbacks**: Provides utilities for streaming text generation
3. **PEFT Library**: Manages the loading and application of LoRA weights

```mermaid
flowchart LR
    subgraph "Inference Pipeline Integration"
        A["generate.py"] --> B["utils/prompter.py<br>Prompt Formatting"]
        A --> C["utils/callbacks.py<br>Streaming Generation"]
        A --> D["PEFT Library<br>LoRA Adaptation"]
        A --> E["Transformers Library<br>Model & Tokenizer"]
    end
```

Sources: [generate.py:11-12](), [generate.py:41-73]()

## Technical Implementation Details

### Model Loading and Configuration

The model loading process handles different device types (CUDA, MPS, CPU) and optional optimizations:

1. For CUDA devices:
   - Supports 8-bit quantization with `load_in_8bit=True`
   - Uses float16 precision
   - Automatically maps model to available GPUs

2. For Apple MPS (Metal Performance Shaders):
   - Uses custom device mapping
   - Uses float16 precision

3. For CPU:
   - Uses `low_cpu_mem_usage=True` for more efficient memory usage

After loading, the model's token IDs are configured:
- `pad_token_id = 0` (unknown token)
- `bos_token_id = 1` (beginning of sequence)
- `eos_token_id = 2` (end of sequence)

Sources: [generate.py:34-86]()

### Generation Process

The generation process occurs in two modes:

1. **Streaming mode**:
   - Uses custom `Stream` stopping criteria to create a token iterator
   - Wraps generation in `Iteratorize` to yield tokens one at a time
   - Decodes and yields each token until EOS is reached

2. **Batch mode**:
   - Uses `model.generate()` with specified parameters
   - Returns complete sequences at once
   - Decodes the entire sequence and extracts the response

The `prompter.get_response()` function extracts the model's response from the generated text, removing the instruction and prompt template.

Sources: [generate.py:87-159]()

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/README.md](templates/README.md)
- [templates/alpaca.json](templates/alpaca.json)
- [templates/alpaca_legacy.json](templates/alpaca_legacy.json)
- [templates/alpaca_short.json](templates/alpaca_short.json)
- [templates/vigogne.json](templates/vigogne.json)
- [utils/prompter.py](utils/prompter.py)

</details>



This document describes the prompt template system used in Alpaca-LoRA for structuring inputs to language models during both training and inference. Prompt templates provide a consistent format for instructions and inputs, enabling standardized interaction with the models. For information about controlling text generation parameters, see [Generation Parameters](#5.2).

## Template Format

Prompt templates in Alpaca-LoRA are defined as JSON files with specific required fields.

```mermaid
graph TD
    subgraph "TemplateStructure"
        A["Template JSON File"] --> B["prompt_input"]
        A --> C["prompt_no_input"]
        A --> D["description"]
        A --> E["response_split"]
        
        B --> F["{instruction} and {input} placeholders"]
        C --> G["{instruction} placeholder only"]
        D --> H["Usage description"]
        E --> I["Response extraction marker"]
    end
```

### Required Fields

| Field | Purpose | Example |
|-------|---------|---------|
| `prompt_input` | Template used when both instruction and input are provided | Contains `{instruction}` and `{input}` placeholders |
| `prompt_no_input` | Template used when only an instruction is provided | Contains only `{instruction}` placeholder |
| `description` | Brief description of the template | "Template used by Alpaca-LoRA" |
| `response_split` | Text marker used to separate responses | "### Response:" |

Sources: [templates/README.md:5-14](), [templates/alpaca.json:1-6]()

## Built-in Templates

The repository includes several pre-defined templates in the `templates/` directory:

### Default Template (alpaca.json)

```
Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{input}

### Response:
```

This is the standard template that structures prompts with clear section markers.

Sources: [templates/alpaca.json:2-4]()

### Other Available Templates

| Template | Description | Special Features |
|----------|-------------|-----------------|
| `alpaca_legacy.json` | Original Alpaca format | No newline after response marker |
| `alpaca_short.json` | Minimalist version | Reduced text for token efficiency |
| `vigogne.json` | French adaptation | Translated markers for French models |

Sources: [templates/README.md:30-46](), [templates/alpaca_legacy.json:2-4](), [templates/alpaca_short.json:2-4](), [templates/vigogne.json:2-4]()

## Prompter Class Implementation

The `Prompter` class manages template loading and prompt generation.

```mermaid
classDiagram
    class Prompter {
        +template: dict
        +_verbose: bool
        +__init__(template_name: str, verbose: bool)
        +generate_prompt(instruction: str, input: Union[None, str], label: Union[None, str]) -> str
        +get_response(output: str) -> str
    }
    
    Prompter --> "JSON File" : loads
```

### Main Methods

1. `__init__(template_name: str = "", verbose: bool = False)`: 
   - Loads template from JSON file
   - Falls back to "alpaca" if no template specified

2. `generate_prompt(instruction: str, input: Union[None, str] = None, label: Union[None, str] = None) -> str`:
   - Formats instruction and optional input according to template
   - Appends label if provided

3. `get_response(output: str) -> str`:
   - Extracts actual response from model output using response_split

Sources: [utils/prompter.py:10-51]()

## Template Loading Flow

```mermaid
flowchart TD
    A["Prompter.__init__(template_name)"] --> B{"template_name provided?"}
    B -->|"No"| C["Use default 'alpaca'"]
    B -->|"Yes"| D["Use specified template"]
    
    C --> E["Construct path: templates/alpaca.json"]
    D --> F["Construct path: templates/{template_name}.json"]
    
    E --> G{"File exists?"}
    F --> G
    
    G -->|"No"| H["Raise ValueError"]
    G -->|"Yes"| I["Load JSON data"]
    
    I --> J["Store as self.template"]
```

Sources: [utils/prompter.py:13-26]()

## Prompt Generation Process

```mermaid
flowchart TD
    A["generate_prompt(instruction, input, label)"] --> B{"input provided?"}
    
    B -->|"Yes"| C["Use prompt_input template"]
    B -->|"No"| D["Use prompt_no_input template"]
    
    C --> E["Format with instruction and input"]
    D --> F["Format with instruction only"]
    
    E --> G{"label provided?"}
    F --> G
    
    G -->|"Yes"| H["Append label to prompt"]
    G -->|"No"| I["Return prompt as is"]
    
    H --> J["Return completed prompt"]
    I --> J
```

Sources: [utils/prompter.py:28-48]()

## Response Extraction

```mermaid
flowchart LR
    A["get_response(output)"] --> B["Split output at response_split marker"]
    B --> C["Extract text after split"]
    C --> D["Strip whitespace"]
    D --> E["Return cleaned response"]
```

Sources: [utils/prompter.py:50-51]()

## Using Prompt Templates

### Initialization and Basic Usage

```python
# Initialize with default template
prompter = Prompter()

# Or with a specific template
french_prompter = Prompter("vigogne")

# Generate a prompt with instruction and input
prompt = prompter.generate_prompt(
    instruction="Summarize the following text",
    input="Alpaca-LoRA is a system for fine-tuning LLMs using Low-Rank Adaptation..."
)

# Extract response from model output
model_output = "... ### Response: This is a summary of Alpaca-LoRA."
response = prompter.get_response(model_output)
```

### Template Integration in Training and Inference

```mermaid
graph TD
    subgraph "TrainingPipeline"
        A1["Training Data"] --> B1["Prompter.generate_prompt()"]
        B1 --> C1["Model Training"]
    end
    
    subgraph "InferencePipeline"
        A2["User Input"] --> B2["Prompter.generate_prompt()"]
        B2 --> C2["Model Inference"]
        C2 --> D2["Prompter.get_response()"]
        D2 --> E2["Final Response"]
    end
```

Sources: [utils/prompter.py:28-51]()

## Creating Custom Templates

To create a custom template:

1. Create a new JSON file in the `templates/` directory with the format:
   ```json
   {
       "description": "Description of your template",
       "prompt_input": "Your format with {instruction} and {input} placeholders",
       "prompt_no_input": "Your format with {instruction} placeholder",
       "response_split": "Marker to split responses"
   }
   ```

2. Use the template by name when instantiating the Prompter:
   ```python
   prompter = Prompter("your_template_name")
   ```

Sources: [templates/README.md:5-14](), [utils/prompter.py:13-26]()

## Template Selection in the System

```mermaid
graph TD
    subgraph "CodeEntities"
        A["finetune.py"] --> B["Prompter instance"]
        C["generate.py"] --> B
        
        B --> D{"template_name parameter"}
        D -->|"Specified"| E["Load custom template"]
        D -->|"Empty/None"| F["Load alpaca.json"]
        
        E --> G["templates/{name}.json"]
        F --> H["templates/alpaca.json"]
        
        G --> I["Template object"]
        H --> I
        
        I --> J["generate_prompt()"]
        I --> K["get_response()"]
    end
```

Sources: [utils/prompter.py:10-51]()

## Best Practices

1. **Consistency**: Use the same template for training and inference to ensure consistent behavior
2. **Clarity**: Ensure clear separation between instruction, input, and response sections
3. **Efficiency**: Consider token usage when designing templates (e.g., `alpaca_short.json`)
4. **Localization**: Create language-specific templates when fine-tuning for non-English languages

Sources: [templates/README.md:30-46]()

---

# Page: Generation Parameters

# Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)

</details>



This page details the parameters that control text generation in the Alpaca-LoRA system. These parameters allow users to fine-tune the behavior of the language model during inference, affecting aspects such as creativity, coherence, and output length. For information about preparing prompts for the model, see [Prompt Templates](#5.1).

## Overview of Generation Parameters

The Alpaca-LoRA system provides several key parameters that control how text is generated from the fine-tuned language model. These parameters are exposed in the Gradio interface and can be adjusted to achieve different generation behaviors.

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| Temperature | 0.1 | 0.0 - 1.0 | Controls randomness in output |
| Top-p (nucleus sampling) | 0.75 | 0.0 - 1.0 | Limits token selection to highest probability subset |
| Top-k | 40 | 0 - 100 | Limits selection to k highest probability tokens |
| Num beams | 4 | 1 - 4 | Number of beams in beam search |
| Max tokens | 128 | 1 - 2000 | Maximum number of tokens to generate |
| Stream output | False | True/False | Whether to stream tokens as they're generated |

Sources: [generate.py:87-96]()

## Parameter Details

### Temperature

Temperature controls the randomness of token selection during generation. Lower values (approaching 0) make the model more deterministic, favoring high-probability tokens. Higher values (approaching 1) make the output more random and creative.

- **Low temperature (0.1-0.3)**: More focused, predictable responses; good for factual or instructional generation
- **Medium temperature (0.4-0.7)**: Balanced creativity and coherence
- **High temperature (0.8-1.0)**: More diverse and creative but potentially less coherent

### Top-p (Nucleus Sampling)

Top-p sampling selects from the smallest set of tokens whose cumulative probability exceeds the parameter value. This helps control the diversity and quality of generated text.

- Lower values (e.g., 0.5) restrict the model to high-probability tokens
- Higher values (e.g., 0.9) allow more diversity in token selection
- The default value (0.75) offers a good balance for most use cases

### Top-k

Top-k sampling restricts token selection to the k highest-probability tokens. This parameter works alongside top-p to control the diversity of the output.

- Lower values produce more focused, predictable text
- Higher values allow more diverse word choices
- Typically set between 20-50 for balanced output

### Number of Beams

This parameter controls the number of beams used in beam search decoding. Beam search explores multiple possible sequences at each step and selects the most promising ones.

- Higher beam count generally improves quality but requires more computation
- Single beam (value=1) uses greedy decoding, taking the most probable token at each step
- The default value (4) provides a good trade-off between quality and speed

### Max Tokens

This parameter limits the maximum number of new tokens generated in the response. It helps control response length and prevents excessively long outputs.

- Should be adjusted based on the desired response length
- Higher values allow for more extended, detailed responses
- Lower values force concise answers

### Stream Output

When enabled, this parameter causes the model to return generated tokens immediately as they're produced, rather than waiting for the entire sequence to complete.

- Useful for real-time applications where users benefit from seeing partial results
- Creates a more interactive experience similar to watching someone type
- May increase perceived responsiveness for longer generations

Sources: [generate.py:87-96](), [generate.py:101-107](), [generate.py:117-156]()

## Parameter Implementation Flow

### Text Generation Flow with Parameters

```mermaid
flowchart TD
    A["User Input <br> (Instruction/Input)"] --> B["Prompter.generate_prompt()"]
    B --> C["Tokenizer"]
    C --> D["input_ids"]
    
    P1["Temperature<br>(default: 0.1)"] --> G
    P2["Top-p<br>(default: 0.75)"] --> G
    P3["Top-k<br>(default: 40)"] --> G
    P4["Num Beams<br>(default: 4)"] --> G
    P5["Max Tokens<br>(default: 128)"] --> H
    P6["Stream Output<br>(default: false)"] --> E
    
    D --> E{"Stream Output?"}
    
    E -->|"Yes"| F["Iterative Generation<br>with Callbacks"]
    E -->|"No"| H["model.generate()"]
    
    G["GenerationConfig"] --> F
    G --> H
    
    F --> I["Token-by-Token<br>Streaming Output"]
    H --> J["Complete Output"]
    
    I --> K["Prompter.get_response()"]
    J --> K
    
    K --> L["Final Response"]
```

Sources: [generate.py:87-159]()

### Parameter Integration in Generate Function

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant Eval as "evaluate() function"
    participant Prompter as "Prompter"
    participant Config as "GenerationConfig"
    participant Model as "LLaMA Model"
    participant Tokenizer as "Tokenizer"
    
    UI->>Eval: instruction, input, parameters
    Eval->>Prompter: generate_prompt(instruction, input)
    Prompter->>Eval: formatted prompt
    Eval->>Tokenizer: tokenize prompt
    Tokenizer->>Eval: input_ids
    
    Eval->>Config: create with temperature, top_p, top_k, num_beams
    
    alt stream_output is True
        Eval->>Model: generate with callback streaming
        Model->>Eval: tokens (one at a time)
        loop For each token
            Eval->>Tokenizer: decode tokens
            Tokenizer->>Eval: decoded text
            Eval->>Prompter: get_response(decoded_output)
            Prompter->>Eval: extracted response
            Eval->>UI: yield response
        end
    else stream_output is False
        Eval->>Model: generate with max_new_tokens
        Model->>Eval: complete sequence
        Eval->>Tokenizer: decode sequence
        Tokenizer->>Eval: decoded text
        Eval->>Prompter: get_response(output)
        Prompter->>UI: yield final response
    end
```

Sources: [generate.py:87-159]()

## Technical Implementation Details

The generation parameters are implemented in the `evaluate` function in [generate.py:87-159](), which serves as the backend for the Gradio interface. Here's how they are processed:

1. Parameters are received from the Gradio UI or API call
2. A `GenerationConfig` object is created with the specified parameters
3. Based on the `stream_output` parameter, one of two generation paths is taken:
   - Streaming generation with callback for real-time output
   - Complete generation for maximum efficiency

### Generation Configuration

The parameters are packaged into a `GenerationConfig` object:

```python
generation_config = GenerationConfig(
    temperature=temperature,
    top_p=top_p,
    top_k=top_k,
    num_beams=num_beams,
    **kwargs,
)
```

This configuration is then passed to the model's `generate` method along with the input tokens and maximum token count.

Sources: [generate.py:101-107]()

### Streaming Implementation

When `stream_output` is enabled, the system uses a custom streaming implementation based on the Transformers library's stopping criteria. This approach allows for token-by-token generation:

1. A custom `Stream` stopping criteria is added to the generation process
2. The generation is wrapped in an `Iteratorize` utility
3. As each token is generated, it's decoded and processed
4. The response is extracted using `prompter.get_response()`
5. Each incremental response is yielded back to the UI

This provides a more interactive experience for users, showing the generation process in real-time.

Sources: [generate.py:117-146]()

## Recommended Parameter Settings

The following table provides suggested parameter combinations for different use cases:

| Use Case | Temperature | Top-p | Top-k | Num Beams | Max Tokens |
|----------|-------------|-------|-------|-----------|------------|
| Factual responses | 0.1 | 0.75 | 40 | 4 | 128 |
| Creative writing | 0.7 | 0.9 | 50 | 1 | 500+ |
| Code generation | 0.2 | 0.8 | 30 | 4 | 300+ |
| Step-by-step instructions | 0.1 | 0.6 | 20 | 4 | 200+ |
| Conversational chat | 0.5 | 0.9 | 40 | 1 | 150 |

The default settings in Alpaca-LoRA (temperature=0.1, top_p=0.75, top_k=40, num_beams=4, max_tokens=128) are optimized for generating helpful, focused responses that maintain factual consistency.

Sources: [generate.py:87-96](), [generate.py:170-185]()

## Parameters in the Gradio Interface

The Alpaca-LoRA system exposes all generation parameters through its Gradio interface. Each parameter is represented by an appropriate UI component with preset default values:

| Parameter | UI Component | Default | Range |
|-----------|-------------|---------|-------|
| Temperature | Slider | 0.1 | 0-1 |
| Top-p | Slider | 0.75 | 0-1 |
| Top-k | Slider | 40 | 0-100 |
| Num Beams | Slider | 4 | 1-4 |
| Max Tokens | Slider | 128 | 1-2000 |
| Stream Output | Checkbox | Unchecked | True/False |

This user-friendly interface allows non-technical users to experiment with different generation settings without directly modifying code.

Sources: [generate.py:161-195]()

---

# Page: Gradio Interface

# Gradio Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



This document provides technical documentation for the Gradio web interface component within the Alpaca-LoRA system. The Gradio interface enables users to interact with fine-tuned LLaMA models through a web-based UI, allowing for text generation based on provided instructions. For information about generation parameters, see [Generation Parameters](#5.2).

## Overview

The Gradio interface serves as the user-facing component of the inference pipeline, providing an accessible way to interact with models fine-tuned using LoRA. It's implemented within the `generate.py` script and utilizes the Gradio library to create a web interface that communicates with the underlying language model.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        GI["Gradio Interface"]
    end
    
    subgraph "Application Logic"
        EF["evaluate() function"]
        GM["Generation Management"]
        PS["Prompt Structuring"]
    end
    
    subgraph "Model Layer"
        TM["Tokenizer"]
        LM["LLaMA Model"]
        LA["LoRA Adapter"]
    end
    
    subgraph "Utility Components"
        PR["Prompter"]
        ST["Stream"]
        IT["Iteratorize"]
    end
    
    GI --> EF
    EF --> PS
    PS --> PR
    EF --> GM
    GM --> ST
    GM --> IT
    GM --> TM
    GM --> LM
    LM --> LA
    
    ST -.-> GI
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px
    class GI,EF,LM,LA primary
```

Sources: [generate.py:161-195](), [generate.py:87-159]()

## Interface Components

The Gradio interface consists of several input components for controlling the generation process and an output component for displaying the model's response.

```mermaid
flowchart LR
    subgraph "Input Components"
        direction TB
        IC1["Instruction Textbox"]
        IC2["Input Textbox"]
        IC3["Temperature Slider"]
        IC4["Top p Slider"]
        IC5["Top k Slider"]
        IC6["Beams Slider"]
        IC7["Max tokens Slider"]
        IC8["Stream output Checkbox"]
    end
    
    subgraph "Processing"
        EV["evaluate() function"]
    end
    
    subgraph "Output Components"
        OC["Output Textbox"]
    end
    
    IC1 --> EV
    IC2 --> EV
    IC3 --> EV
    IC4 --> EV
    IC5 --> EV
    IC6 --> EV
    IC7 --> EV
    IC8 --> EV
    
    EV --> OC
```

Sources: [generate.py:161-195]()

### Input Components

The interface provides the following input components:

| Component | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| Instruction | Textbox | The instruction for the model | "Tell me about alpacas." |
| Input | Textbox | Optional additional input | none |
| Temperature | Slider | Controls randomness (0-1) | 0.1 |
| Top p | Slider | Nucleus sampling parameter (0-1) | 0.75 |
| Top k | Slider | Top-k sampling parameter (0-100) | 40 |
| Beams | Slider | Number of beams for beam search (1-4) | 4 |
| Max tokens | Slider | Maximum new tokens to generate (1-2000) | 128 |
| Stream output | Checkbox | Toggle for streaming token generation | false |

Sources: [generate.py:164-185]()

### Output Component

The interface includes a single output textbox that displays the generated text response from the model.

Sources: [generate.py:187-191]()

## Implementation Details

### Interface Creation

The Gradio interface is created in the `main()` function using `gr.Interface()`, which defines the inputs, outputs, function to call, and display properties.

```mermaid
flowchart TD
    subgraph "main() function"
        LoadModel["Load model & tokenizer"]
        CreatePrompter["Create Prompter"]
        DefineEvaluate["Define evaluate()"]
        CreateInterface["Create gr.Interface()"]
        LaunchServer["Launch server"]
    end
    
    LoadModel --> CreatePrompter
    CreatePrompter --> DefineEvaluate
    DefineEvaluate --> CreateInterface
    CreateInterface --> LaunchServer
```

Sources: [generate.py:26-195]()

### Text Generation Process

The `evaluate()` function handles the core text generation logic:

```mermaid
flowchart TD
    subgraph "evaluate() function"
        GP["Generate prompt"]
        TK["Tokenize input"]
        CG["Configure generation parameters"]
        
        subgraph "Generation Process"
            ST["Stream mode?"]
            SM["Stream generation"]
            BM["Batch generation"]
        end
        
        DC["Decode output"]
        RP["Return response"]
    end
    
    GP --> TK
    TK --> CG
    CG --> ST
    
    ST -->|Yes| SM
    ST -->|No| BM
    
    SM --> DC
    BM --> DC
    DC --> RP
```

Sources: [generate.py:87-159]()

The generation process follows these steps:

1. The instruction (and optional input) is formatted into a prompt using the `Prompter` class
2. The prompt is tokenized with the LLaMA tokenizer
3. Generation parameters are configured based on user inputs
4. Text is generated either in streaming mode or batch mode
5. The output is decoded and post-processed to extract the response

### Streaming Implementation

For streaming text generation, the interface uses a clever implementation with callbacks:

```mermaid
flowchart LR
    subgraph "Streaming Components"
        GC["generate_with_callback()"]
        GS["generate_with_streaming()"]
        ST["Stream class"]
        IT["Iteratorize class"]
    end
    
    subgraph "Generation Loop"
        GT["Generator"]
        DT["Decode tokens"]
        YR["Yield response"]
    end
    
    GC --> ST
    GS --> IT
    IT --> GT
    
    GT --> DT
    DT --> YR
    YR --> GT
```

Sources: [generate.py:117-146](), [utils/callbacks.py]()

The streaming implementation uses:
- The `Stream` class as a stopping criterion that captures tokens as they're generated
- The `Iteratorize` class to convert callback-based generation into an iterator
- A generator loop that decodes and yields tokens as they're produced

## Running the Interface

### Command Line Usage

The interface can be launched via command line with various arguments:

```bash
python generate.py \
    --load_8bit \
    --base_model 'decapoda-research/llama-7b-hf' \
    --lora_weights 'tloen/alpaca-lora-7b' \
    --share_gradio
```

Key parameters:
- `load_8bit`: Enable 8-bit quantization for reduced memory usage
- `base_model`: HuggingFace path to the base LLaMA model
- `lora_weights`: HuggingFace path to the LoRA weights
- `prompt_template`: Template to use for prompts (defaults to alpaca)
- `server_name`: Interface for the server to listen on
- `share_gradio`: Whether to create a public URL via gradio.app

Sources: [generate.py:26-38](), [README.md:66-76]()

### Docker Deployment

The interface can also be deployed using Docker or Docker Compose:

```bash
docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py \
    --load_8bit \
    --base_model 'decapoda-research/llama-7b-hf' \
    --lora_weights 'tloen/alpaca-lora-7b'
```

Or using Docker Compose:

```bash
docker-compose up -d --build
```

Sources: [README.md:102-143]()

## Integration with System Components

The Gradio interface integrates with several other components of the Alpaca-LoRA system:

```mermaid
flowchart TD
    subgraph "Gradio Interface System"
        GI["gr.Interface()"]
        EF["evaluate()"]
    end
    
    subgraph "Model Components"
        TKN["LlamaTokenizer"]
        MDL["LlamaForCausalLM"]
        PM["PeftModel"]
        GC["GenerationConfig"]
    end
    
    subgraph "Utility Components"
        PR["Prompter"]
        STR["Stream"]
        ITR["Iteratorize"]
    end
    
    GI --> EF
    EF --> PR
    EF --> TKN
    EF --> MDL
    EF --> GC
    EF --> STR
    EF --> ITR
    
    MDL --> PM
```

Sources: [generate.py:1-10](), [generate.py:26-195]()

### Model Loading

The interface loads models differently based on the available hardware:
- CUDA (GPU): Loads in 8-bit precision if specified
- MPS (Apple Silicon): Loads with specific device mapping
- CPU: Loads with low memory usage options

The LoRA weights are applied to the base model using `PeftModel.from_pretrained()`.

Sources: [generate.py:40-73]()

### Inference Workflow

The complete workflow from user input to displayed output follows these steps:

1. User provides instruction and parameters via the Gradio interface
2. The `evaluate()` function is called with these inputs
3. The prompt is constructed using the `Prompter` class
4. The prompt is tokenized and sent to the model
5. The model generates text based on the specified parameters
6. The output is processed to extract the response portion
7. The response is displayed in the interface

Sources: [generate.py:87-159](), [generate.py:161-195]()

## Example Usage

When accessing the interface, users will see:
- Title "🦙🌲 Alpaca-LoRA"
- Description with links to the project
- Input fields for instruction and parameters
- Output field for viewing responses

The interface can be accessed at `http://localhost:7860` when running locally, or at a public URL if `share_gradio=True` is set.

Sources: [generate.py:193-195](), [README.md:3]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export_hf_checkpoint.py](export_hf_checkpoint.py)
- [export_state_dict_checkpoint.py](export_state_dict_checkpoint.py)

</details>



This document outlines the methods for exporting and deploying Alpaca-LoRA trained models. Once you've fine-tuned a model using the LoRA technique, you'll need to prepare it for deployment. This page explains how to export models into different formats and deploy them using Docker or integrate them with external systems.

For information about the training process itself, see [Training Pipeline](#4). For details on using the model for inference, see [Inference Pipeline](#5).

## Export Overview

Alpaca-LoRA provides two primary methods for exporting fine-tuned models:

1. **Hugging Face Format Export**: Creates a model that can be directly loaded by the Hugging Face Transformers library
2. **PyTorch State Dict Export**: Creates a checkpoint compatible with projects like llama.cpp or alpaca.cpp

These export paths are essential for transitioning from the training phase to deployment.

```mermaid
flowchart TD
    A["LoRA Weights
    (trained adapter)"] --> B{"Export Type"}
    B -->|"HF Format"| C["export_hf_checkpoint.py"]
    B -->|"PyTorch State Dict"| D["export_state_dict_checkpoint.py"]
    
    C --> E["Hugging Face Model
    (.bin + config files)"]
    D --> F["PyTorch Checkpoint
    (consolidated.00.pth)"]
    
    E --> G["HF-compatible Systems"]
    E --> H["Model Sharing
    (Hugging Face Hub)"]
    F --> I["C++ Inference
    (llama.cpp, alpaca.cpp)"]
    F --> J["Custom Python
    Applications"]
    
    A --> K["Direct Use in
    generate.py"]
    K --> L["Local Gradio
    Interface"]
    
    L --> M["Docker Container"]
```

Sources: [README.md:94-100](), [export_hf_checkpoint.py](), [export_state_dict_checkpoint.py]()

## Exporting to Hugging Face Format

The `export_hf_checkpoint.py` script merges the LoRA adapter weights with the base model and saves the result in Hugging Face's format. This is useful when you want to:

- Share your model on the Hugging Face Hub
- Use the model with standard Hugging Face tools and pipelines
- Deploy using Hugging Face's inference API

### Export Process

```mermaid
sequenceDiagram
    participant Base as "Base LLaMA Model"
    participant LoRA as "LoRA Adapter Weights"
    participant Script as "export_hf_checkpoint.py"
    participant HF as "HF Checkpoint"
    
    Script->>Base: Load base model
    Script->>LoRA: Load LoRA weights
    Script->>Script: Merge weights
    Note over Script: lora_model.merge_and_unload()
    Script->>Script: Remove LoRA-specific keys
    Script->>HF: Save as HF checkpoint
    Note over HF: ./hf_ckpt directory
```

### Using the Export Script

To use the script:

1. Set the environment variable for the base model:
   ```bash
   export BASE_MODEL=decapoda-research/llama-7b-hf
   ```

2. Run the export script:
   ```bash
   python export_hf_checkpoint.py
   ```

The script will:
- Load the base model in FP16 precision
- Load the LoRA weights from "tloen/alpaca-lora-7b"
- Merge the weights using PEFT's `merge_and_unload()` method
- Save the merged model to the "./hf_ckpt" directory

The key transformation happens in these lines:

```python
# Merge the LoRA weights with the base model
lora_model = lora_model.merge_and_unload()

# Prepare the state dictionary for export
deloreanized_sd = {
    k.replace("base_model.model.", ""): v
    for k, v in lora_model_sd.items()
    if "lora" not in k
}
```

Sources: [export_hf_checkpoint.py:38-51]()

## Exporting to PyTorch State Dict

The `export_state_dict_checkpoint.py` script exports the model to a PyTorch state dictionary format that's compatible with external inference engines like llama.cpp. This format is useful for:

- Running inference in C++ environments
- Deploying on constrained hardware
- Custom integrations with systems that don't support Hugging Face models directly

### Export Process

```mermaid
sequenceDiagram
    participant Base as "Base LLaMA Model"
    participant LoRA as "LoRA Adapter Weights"
    participant Script as "export_state_dict_checkpoint.py"
    participant State as "State Dict Checkpoint"
    
    Script->>Base: Load base model
    Script->>LoRA: Load LoRA weights
    Script->>Script: Set merge_weights=True
    Note over Script: For q_proj and v_proj layers
    Script->>Script: Translate key names
    Note over Script: HF format → PyTorch format
    Script->>Script: Transform weights
    Note over Script: permute/unpermute operations
    Script->>State: Save state dict and params
    Note over State: ./ckpt directory
```

### Key Transformations

The script performs several transformations:

1. Sets `merge_weights=True` for attention layers
2. Translates Hugging Face key names to the format expected by llama.cpp
3. Applies specific permutations to query and key projection weights
4. Saves model parameters in a JSON file alongside the weights

The weight format translation happens through the `translate_state_dict_key` function that maps Hugging Face model structure to llama.cpp structure:

```python
def translate_state_dict_key(k):
    # Map from HF format to llama.cpp format
    # Example: model.layers.0.self_attn.q_proj.weight
    # becomes: layers.0.attention.wq.weight
```

Sources: [export_state_dict_checkpoint.py:73-108]()

### Using the Export Script

To use the script:

1. Set the environment variable for the base model:
   ```bash
   export BASE_MODEL=decapoda-research/llama-7b-hf
   ```

2. Run the export script:
   ```bash
   python export_state_dict_checkpoint.py
   ```

The script creates:
- A `./ckpt/consolidated.00.pth` file containing the model weights
- A `./ckpt/params.json` file containing the model parameters

Sources: [export_state_dict_checkpoint.py:120-125](), [README.md:97-100]()

## Docker Deployment

Alpaca-LoRA provides Docker support for easy deployment of the inference server. This is useful for:

- Consistent deployment across environments
- Isolating dependencies
- Scaling in production environments

### Docker Setup Options

There are two methods for Docker deployment:

1. **Basic Docker**: Using `docker build` and `docker run`
2. **Docker Compose**: Using `docker-compose` for easier configuration

```mermaid
flowchart TD
    A["Exported or LoRA Model"] --> B{"Deployment Method"}
    
    B -->|"Basic Docker"| C["docker build -t alpaca-lora ."]
    B -->|"Docker Compose"| D["docker-compose up -d --build"]
    
    C --> E["docker run --gpus=all ..."]
    D --> F["Container starts with
    config from docker-compose.yml"]
    
    E --> G["Gradio Interface
    on port 7860"]
    F --> G
    
    G --> H["Web Browser Access"]
```

### Basic Docker Deployment

```bash
# Build the image
docker build -t alpaca-lora .

# Run the container
docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py --load_8bit --base_model 'decapoda-research/llama-7b-hf' --lora_weights 'tloen/alpaca-lora-7b'
```

### Docker Compose Deployment

The repository includes a `docker-compose.yml` file that can be used for simpler deployment:

```bash
# Build and start the container
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop and clean up
docker-compose down --volumes --rmi all
```

Sources: [README.md:102-143]()

## Integration with External Systems

The exported models can be integrated with various external systems for inference.

### Compatible Inference Systems

```mermaid
flowchart LR
    subgraph "Export Formats"
        A["Hugging Face Format"]
        B["PyTorch State Dict"]
    end
    
    subgraph "Integration Options"
        C["Hugging Face Inference API"]
        D["llama.cpp"]
        E["alpaca.cpp"]
        F["Custom Python Applications"]
        G["Alpaca-LoRA-Serve"]
    end
    
    A --> C
    A --> F
    A --> G
    B --> D
    B --> E
    B --> F
```

### Common Integration Paths

1. **llama.cpp**: A C++ implementation for efficient CPU inference
   - Requires the PyTorch state dict format
   - Provides optimized inference on CPU

2. **alpaca.cpp**: A simplified version focused on Alpaca models
   - Uses the same format as llama.cpp
   - Optimized specifically for Alpaca-derived models

3. **Alpaca-LoRA-Serve**: A ChatGPT-style interface
   - Uses Hugging Face format models
   - Provides a familiar chat interface

4. **Hugging Face Hub**: For sharing and collaboration
   - Requires the Hugging Face format
   - Enables easy access and integration with HF ecosystem

Sources: [README.md:154-156]()

## Tuning Deployment Performance

When deploying models, consider these performance optimization options:

### Quantization Options

- **8-bit Quantization**: Use `--load_8bit` flag for memory efficiency
- **4-bit Quantization**: More advanced techniques available in GPTQ or bitsandbytes

### Hardware Considerations

- **GPU Memory**: Match your model size to available GPU memory
- **Multi-GPU**: Use device_map for multi-GPU inference
- **CPU Deployment**: Use the PyTorch state dict export for llama.cpp integration

### Serving Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `--load_8bit` | Load model in 8-bit precision | Reduces memory usage by ~50% with slight quality loss |
| `--base_model` | Path to base model | Determines the foundation model capabilities |
| `--lora_weights` | Path to LoRA weights | Determines the fine-tuning adaptations |
| `--max_tokens` | Maximum generation length | Affects response time and memory usage |
| `--stream_output` | Stream tokens as generated | Improves perceived latency |

Sources: [README.md:72-76](), [README.md:102-117]()

## Deployment Roadmap

As your deployment needs evolve, consider the following progression:

1. **Local Testing**: Use `generate.py` directly for initial validation
2. **Gradio Interface**: Use the built-in Gradio interface for internal users
3. **Docker Deployment**: Containerize for consistent deployment
4. **Optimized Inference**: Export to specialized formats for production efficiency
5. **Scaling**: Add load balancing and multiple instances as demand grows

Sources: [README.md:65-76](), [README.md:102-143]()

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory during export | Use `--device_map=auto` or export in smaller chunks |
| Slow inference | Consider quantization or using llama.cpp |
| Model size too large | Export to 8-bit or 4-bit quantized formats |
| Docker GPU access issues | Ensure nvidia-docker is installed |
| Inference quality degradation | Check quantization settings or try different export formats |

Sources: [README.md:144-149]()

This documentation provides an overview of the export and deployment options for Alpaca-LoRA models. For more specific deployment scenarios, refer to the documentation of the target systems (llama.cpp, Hugging Face, etc.).

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This document explains how to deploy Alpaca-LoRA using Docker containers. For information about exporting trained models for deployment outside Docker environments, see [Hugging Face Export](#6.2) and [PyTorch State Dict Export](#6.3).

## Docker Image Structure

The Alpaca-LoRA Docker image provides the foundation for containerized deployment of both inference and training processes.

```mermaid
flowchart TD
    A["nvidia/cuda:11.8.0-devel-ubuntu22.04"] --> B["Python 3.10"]
    B --> C["PyTorch (CUDA-enabled)"]
    C --> D["requirements.txt dependencies"]
    D --> E["alpaca-lora codebase"]
    E --> F["ENTRYPOINT python3.10"]
```

Sources: [Dockerfile:1-19]()

## Docker Deployment Methods

### Direct Docker Deployment

This method involves manually building and running the Docker container.

```mermaid
flowchart LR
    A["docker build -t alpaca-lora ."] --> B["docker run"]
    B --> C["Container: alpaca-lora"]
    C --> D["generate.py / finetune.py"]
    
    D --> |"generate.py"| E["Gradio interface (port 7860)"]
    
    C -.->|"Volume Mount"| F["Host ~/.cache → /root/.cache"]
```

#### Building the Image

```bash
docker build -t alpaca-lora .
```

#### Running for Inference

```bash
docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py \
    --load_8bit \
    --base_model 'decapoda-research/llama-7b-hf' \
    --lora_weights 'tloen/alpaca-lora-7b'
```

Sources: [README.md:102-117]()

### Docker Compose Deployment

Docker Compose offers a declarative approach for container deployment, defined in docker-compose.yml.

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B["services:"]
    A --> C["volumes:"]
    
    B --> D["alpaca-lora:"]
    C --> E["alpaca-lora:"]
    
    D --> F["build: context & dockerfile"]
    D --> G["image: alpaca-lora"]
    D --> H["shm_size: 64gb"]
    D --> I["command: generate.py --load_8bit..."]
    D --> J["ports: 7860:7860"]
    D --> K["volumes: alpaca-lora:/root/.cache"]
    D --> L["deploy: nvidia gpu resources"]
```

#### Docker Compose Commands

| Command | Purpose |
|---------|---------|
| `docker-compose up -d --build` | Build and start the container in detached mode |
| `docker-compose logs -f` | View container logs in follow mode |
| `docker-compose down --volumes --rmi all` | Stop, remove container, volumes, and images |

Sources: [README.md:121-143](), [docker-compose.yml:1-29]()

## Execution Flow in Docker Environment

The following diagram illustrates the execution flow when running the Alpaca-LoRA container:

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Entrypoint as "ENTRYPOINT python3.10"
    participant GeneratePy as "generate.py"
    participant ModelLoading as "load_model() & load_lora_weights()"
    participant GradioUI as "generate.py: demo = gr.Interface()"
    
    User->>Docker: docker run/docker-compose up
    Docker->>Entrypoint: Start container
    Entrypoint->>GeneratePy: Execute with args
    GeneratePy->>ModelLoading: Load model with args
    ModelLoading-->>Docker: Access volume for cached weights
    GeneratePy->>GradioUI: Initialize Gradio interface
    GradioUI->>User: Serve UI on port 7860
    User->>GradioUI: Input prompts
    GradioUI->>GeneratePy: Process generation request
    GeneratePy->>User: Return generated text
```

Sources: [Dockerfile:18](), [README.md:113-117](), [docker-compose.yml:12]()

## Volume Management

Both deployment methods use volumes to store model weights:

```mermaid
flowchart LR
    A["Direct Docker: Host ~/.cache/"] --> B["Container: /root/.cache/"]
    C["Docker Compose: Named volume 'alpaca-lora'"] --> B
    B --> D["Model weights from HuggingFace"]
```

The volume configuration preserves downloaded model weights between container executions, preventing redundant downloads.

Sources: [README.md:113-116](), [docker-compose.yml:15-16](), [docker-compose.yml:26-28]()

## Customizing Docker Deployment

### Model and Weights Selection

For direct Docker deployment, modify the command-line arguments:

```bash
docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py \
    --load_8bit \
    --base_model 'alternative-model' \
    --lora_weights 'alternative-weights'
```

For Docker Compose, modify the command in docker-compose.yml:

```yaml
command: generate.py --load_8bit --base_model 'alternative-model' --lora_weights 'alternative-weights'
```

You can also use environment variables in your docker-compose.yml:

```yaml
environment:
  - BASE_MODEL=decapoda-research/llama-7b-hf
  - LORA_WEIGHTS=tloen/alpaca-lora-7b
command: generate.py --load_8bit --base_model $BASE_MODEL --lora_weights $LORA_WEIGHTS
```

Sources: [README.md:113-117](), [docker-compose.yml:12]()

## Resource Requirements

The Docker container requires:

1. NVIDIA GPU with sufficient VRAM
2. NVIDIA drivers and NVIDIA Container Toolkit installed on the host
3. Sufficient shared memory (64GB recommended)
4. Port 7860 available for Gradio interface

For large models (13B, 30B, 65B), ensure your GPU has sufficient VRAM or use 8-bit quantization with the `--load_8bit` flag.

Sources: [docker-compose.yml:11-24]()

## Troubleshooting Docker Deployment

### Common Issues

| Issue | Solution |
|-------|----------|
| GPU not detected | Ensure NVIDIA drivers and NVIDIA Container Toolkit are installed on host |
| Out of memory | Increase `--shm-size` parameter or use `--load_8bit` flag |
| Port conflict | Change port mapping (e.g., `-p 8888:7860`) |
| Slow first start | Normal - model downloading to volume |
| Container fails to start | Check docker logs for error messages |

Sources: [README.md:113-117](), [docker-compose.yml:12-23]()

## Running Training in Docker

While the default configuration is for inference with `generate.py`, you can also run training with `finetune.py`:

```bash
docker run --gpus=all --shm-size 64g -v ${HOME}/.cache:/root/.cache --rm alpaca-lora finetune.py \
    --base_model 'decapoda-research/llama-7b-hf' \
    --data_path 'yahma/alpaca-cleaned' \
    --output_dir './lora-alpaca'
```

For Docker Compose, modify the command in docker-compose.yml to use `finetune.py` instead of `generate.py`.

Sources: [README.md:29-63]()

---

# Page: Hugging Face Export

# Hugging Face Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export_hf_checkpoint.py](export_hf_checkpoint.py)

</details>



This document explains how to export a fine-tuned Alpaca-LoRA model to the Hugging Face format. The process merges LoRA weights back into the base model, creating a standard Hugging Face model that can be used without requiring the PEFT library. For exporting to PyTorch state dictionary format instead, see [PyTorch State Dict Export](#6.3).

## Export Process Overview

The `export_hf_checkpoint.py` script merges a base model with LoRA weights, then saves the result as a standard Hugging Face model checkpoint.

### Model Merging Process Diagram

```mermaid
flowchart TD
    A["BaseModel"] --> |"LlamaForCausalLM.from_pretrained()"| C["LoadedBaseModel"]
    B["LoRAWeights"] --> |"PeftModel.from_pretrained()"| D["PeftWrappedModel"]
    C --> D
    D --> |"merge_and_unload()"| E["MergedModel"]
    E --> |"state_dict() transformation"| F["CleanStateDict"]
    F --> |"save_pretrained()"| G["HuggingFaceCheckpoint"]
```

Sources: [export_hf_checkpoint.py:1-55]()

## Implementation Details

### Model Loading Process

```mermaid
graph TD
    A["BASE_MODEL env var"] --> |"Environment variable"| B["ModelPath"]
    B --> |"LlamaTokenizer.from_pretrained()"| C["tokenizer"]
    B --> |"LlamaForCausalLM.from_pretrained()"| D["base_model"]
    D --> |"PeftModel.from_pretrained()"| E["lora_model"]
    F["LoRA path: tloen/alpaca-lora-7b"] --> E
```

Key code entities:
- `BASE_MODEL`: Environment variable defining model path
- `tokenizer`: LlamaTokenizer instance
- `base_model`: LlamaForCausalLM instance
- `lora_model`: PeftModel instance wrapping the base model

The base model is loaded with specific configuration:

```python
base_model = LlamaForCausalLM.from_pretrained(
    BASE_MODEL,
    load_in_8bit=False,
    torch_dtype=torch.float16,
    device_map={"": "cpu"},
)
```

The LoRA model is then loaded on top of the base model:

```python
lora_model = PeftModel.from_pretrained(
    base_model,
    "tloen/alpaca-lora-7b",
    device_map={"": "cpu"},
    torch_dtype=torch.float16,
)
```

Sources: [export_hf_checkpoint.py:8-30]()

### Weight Merging and Verification

```mermaid
graph LR
    A["lora_model"] --> |"first_weight.clone()"| B["first_weight_old"]
    A --> |"merge_and_unload()"| C["merged_model"]
    B --> |"assert not torch.allclose()"| D["verification"]
    C --> D
```

The script performs these key operations:
1. Captures original weights for verification
2. Merges LoRA weights into the base model
3. Verifies weights were actually changed

Code workflow:
```python
first_weight = base_model.model.layers[0].self_attn.q_proj.weight
first_weight_old = first_weight.clone()
lora_model = lora_model.merge_and_unload()
assert not torch.allclose(first_weight_old, first_weight)
```

Sources: [export_hf_checkpoint.py:22-44]()

### State Dictionary Transformation

```mermaid
graph TD
    A["lora_model.state_dict()"] --> B["lora_model_sd"]
    B --> |"Filter & rename keys"| C["deloreanized_sd"]
```

State dictionary processing:
1. Gets state dict from merged model
2. Filters out LoRA-specific keys
3. Removes prefixes from remaining keys

Implementation:
```python
lora_model_sd = lora_model.state_dict()
deloreanized_sd = {
    k.replace("base_model.model.", ""): v
    for k, v in lora_model_sd.items()
    if "lora" not in k
}
```

Sources: [export_hf_checkpoint.py:46-51]()

### Checkpoint Saving

```mermaid
graph LR
    A["deloreanized_sd"] --> |"LlamaForCausalLM.save_pretrained()"| B["./hf_ckpt"]
```

Final saving operation:
```python
LlamaForCausalLM.save_pretrained(
    base_model, "./hf_ckpt", state_dict=deloreanized_sd, max_shard_size="400MB"
)
```

Key parameters:
- Output path: `./hf_ckpt`
- Max shard size: `400MB` (for splitting large models)

Sources: [export_hf_checkpoint.py:53-55]()

## Usage Instructions

### Required Environment Setup

1. Set base model path:
   ```bash
   export BASE_MODEL="decapoda-research/llama-7b-hf"
   ```

2. Run the export script:
   ```bash
   python export_hf_checkpoint.py
   ```

3. Find exported model in `./hf_ckpt/`

Sources: [export_hf_checkpoint.py:8-11](), [README.md:94-100]()

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `AssertionError: Please specify a value for BASE_MODEL environment variable` | Set the environment variable: `export BASE_MODEL=...` |
| Memory errors | Script uses CPU by default via `device_map={"": "cpu"}` |
| Assertion failure `assert not torch.allclose(...)` | Indicates weights weren't properly merged |

Sources: [export_hf_checkpoint.py:8-11](), [export_hf_checkpoint.py:44]()

---

# Page: PyTorch State Dict Export

# PyTorch State Dict Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export_state_dict_checkpoint.py](export_state_dict_checkpoint.py)

</details>



## Purpose and Scope

This document explains the process of exporting fine-tuned Alpaca-LoRA models to PyTorch state dictionary format. The export process merges the Low-Rank Adaptation (LoRA) weights with the base LLaMA model, creating a consolidated checkpoint that can be used by external applications. 

For information about exporting to Hugging Face format, see [Hugging Face Export](#6.2).

The PyTorch state dict export is particularly useful for deploying models in performance-optimized inference engines like [llama.cpp](https://github.com/ggerganov/llama.cpp) or [alpaca.cpp](https://github.com/antimatter15/alpaca.cpp) that may not directly support the PEFT (Parameter-Efficient Fine-Tuning) format used during training.

Sources: [README.md:94-100]()

## Export Process Overview

The export process converts the separately stored LoRA weights and base model into a single consolidated PyTorch state dictionary with a standardized format.

```mermaid
flowchart LR
    subgraph "Input"
        A["Base LLaMA Model"] 
        B["LoRA Weights"]
    end
    
    subgraph "Process"
        C["Load Models"]
        D["Merge Weights"]
        E["Translate Keys"]
        F["Transform Tensors"]
    end
    
    subgraph "Output"
        G["consolidated.00.pth"]
        H["params.json"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

Sources: [export_state_dict_checkpoint.py:1-126]()

## Model Loading and Configuration

The export script starts by loading both the base LLaMA model and the LoRA weights:

1. The base model path is specified via the `BASE_MODEL` environment variable
2. The tokenizer is loaded from the base model
3. The base model is loaded in float16 precision on CPU
4. The LoRA weights are loaded from the PEFT adapter

```mermaid
classDiagram
    class "Environment Configuration" {
        BASE_MODEL environment variable
    }
    
    class "Tokenizer" {
        LlamaTokenizer.from_pretrained()
    }
    
    class "Base Model" {
        LlamaForCausalLM.from_pretrained()
        load_in_8bit=False
        torch_dtype=torch.float16
        device_map=CPU
    }
    
    class "LoRA Model" {
        PeftModel.from_pretrained()
        adapter_name="tloen/alpaca-lora-7b"
        device_map=CPU
    }
    
    "Environment Configuration" --> "Base Model" : provides path
    "Environment Configuration" --> "Tokenizer" : provides path
    "Base Model" --> "LoRA Model" : base for
    "LoRA Model" --> "State Dictionary" : extracts
```

Sources: [export_state_dict_checkpoint.py:9-28]()

## Weight Merging

The script merges the LoRA weights back into the base model by activating the merge functionality in the PEFT adapter:

1. For each layer in the model, the `merge_weights` flag is set to `True` for the attention query and value projection modules
2. The model is switched to evaluation mode
3. The state dictionary is extracted from the merged model

This step is critical as it applies the low-rank adaptations directly to the base model weights, eliminating the need for the PEFT adapter during inference.

Sources: [export_state_dict_checkpoint.py:30-37]()

## Key Translation and Weight Transformation

The export process involves converting between different naming conventions for model parameters:

1. The script defines a custom translation function `translate_state_dict_key` that maps Hugging Face format keys to a format compatible with external libraries
2. Special attention is given to weight matrices that need permutation, particularly those in the attention mechanism (query and key projections)

```mermaid
flowchart TD
    A["Original HF Key:
    model.layers.0.self_attn.q_proj.weight"] -->|"translate_state_dict_key()"| B["Translated Key:
    layers.0.attention.wq.weight"]
    
    C["Original HF Key:
    model.embed_tokens.weight"] -->|"translate_state_dict_key()"| D["Translated Key:
    tok_embeddings.weight"]
    
    E["Weight Tensor"] -->|"For q/k projections"| F["permute()/unpermute()"]
    F --> G["Transformed Weight Tensor"]
    
    B --> H["New State Dictionary"]
    D --> H
    G --> H
```

The weight transformations account for differences in tensor shapes and layouts between the Hugging Face implementation and target formats.

Sources: [export_state_dict_checkpoint.py:57-118]()

## Model Parameters and Output Files

The export process produces two main files:

1. **consolidated.00.pth**: The PyTorch state dictionary containing all model weights
2. **params.json**: A configuration file containing model architecture parameters including:
   - Dimension size (`dim`: 4096)
   - Head count (`n_heads`: 32)
   - Layer count (`n_layers`: 32)
   - Normalization epsilon (`norm_eps`: 1e-06)
   - Vocabulary size (`vocab_size`: -1, determined dynamically)

These parameters are essential for correctly initializing the model architecture when loading the weights for inference.

```mermaid
flowchart LR
    A["Model Parameters"] --> B["./ckpt Directory"]
    C["Consolidated State Dict"] --> B
    
    B --> D["consolidated.00.pth
    (Model Weights)"]
    B --> E["params.json
    (Architecture Config)"]
```

Sources: [export_state_dict_checkpoint.py:39-54](), [export_state_dict_checkpoint.py:120-125]()

## Complete Export Workflow

The following diagram shows the complete workflow of the PyTorch state dict export process:

```mermaid
flowchart TD
    A["Start"] --> B["Set BASE_MODEL Environment Variable"]
    B --> C["Load Tokenizer and Base Model"]
    C --> D["Load LoRA Weights as PeftModel"]
    D --> E["Activate Weight Merging"]
    E --> F["Set Model to Evaluation Mode"]
    F --> G["Extract State Dictionary"]
    G --> H["Define Architecture Parameters"]
    H --> I["Create New Dictionary with Translated Keys"]
    I --> J["Apply Weight Transformations"]
    J --> K["Create Output Directory"]
    K --> L["Save Consolidated Weights and Parameters"]
    L --> M["End"]
```

Sources: [export_state_dict_checkpoint.py:1-126]()

## Usage

To export a fine-tuned model to PyTorch state dict format:

1. Set the `BASE_MODEL` environment variable to point to the base model
2. Run the export script

```bash
# Example usage
export BASE_MODEL=decapoda-research/llama-7b-hf
python export_state_dict_checkpoint.py
```

The exported files will be created in the `./ckpt` directory, with the consolidated weights in `consolidated.00.pth` and the model parameters in `params.json`.

## Technical Details: Key Mapping

The key translation function maps between Hugging Face model parameter names and the format expected by external inference engines. Here's a table of the key mappings:

| Hugging Face Key | Translated Key |
|------------------|----------------|
| model.embed_tokens.weight | tok_embeddings.weight |
| model.norm.weight | norm.weight |
| lm_head.weight | output.weight |
| model.layers.{n}.self_attn.q_proj.weight | layers.{n}.attention.wq.weight |
| model.layers.{n}.self_attn.k_proj.weight | layers.{n}.attention.wk.weight |
| model.layers.{n}.self_attn.v_proj.weight | layers.{n}.attention.wv.weight |
| model.layers.{n}.self_attn.o_proj.weight | layers.{n}.attention.wo.weight |
| model.layers.{n}.mlp.gate_proj.weight | layers.{n}.feed_forward.w1.weight |
| model.layers.{n}.mlp.down_proj.weight | layers.{n}.feed_forward.w2.weight |
| model.layers.{n}.mlp.up_proj.weight | layers.{n}.feed_forward.w3.weight |
| model.layers.{n}.input_layernorm.weight | layers.{n}.attention_norm.weight |
| model.layers.{n}.post_attention_layernorm.weight | layers.{n}.ffn_norm.weight |

LoRA-specific keys and rotary embedding keys are excluded from the final state dictionary.

Sources: [export_state_dict_checkpoint.py:73-108]()

## Integration with External Libraries

The exported state dictionary is designed to be compatible with external inference libraries like llama.cpp. These libraries can load the consolidated weights and parameters to create an optimized inference engine.

```mermaid
flowchart LR
    subgraph "Export Process"
        A["Alpaca-LoRA"] --> B["export_state_dict_checkpoint.py"]
        B --> C["consolidated.00.pth + params.json"]
    end
    
    subgraph "External Applications"
        D["llama.cpp"]
        E["alpaca.cpp"]
        F["Custom PyTorch Applications"]
    end
    
    C --> D
    C --> E
    C --> F
```

The consolidated format eliminates the need for the PEFT library during inference, making it easier to deploy the model in environments with different dependencies or resource constraints.

Sources: [README.md:94-100]()

## Conclusion

The PyTorch state dict export process is a crucial component of the Alpaca-LoRA workflow, enabling the deployment of fine-tuned models in a wider range of applications. By merging the LoRA weights back into the base model and converting to a standard format, the export process creates a self-contained model checkpoint that can be used by optimized inference engines and custom applications.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/README.md](utils/README.md)
- [utils/callbacks.py](utils/callbacks.py)
- [utils/prompter.py](utils/prompter.py)

</details>



The Alpaca-LoRA project includes several utility components that provide essential supporting functionality for the main training and inference pipelines. This page documents these utilities, specifically the `Prompter` class for managing prompt templates and the callback utilities that enable streaming text generation.

For information about training with these utilities, see [Training Pipeline](#4), and for inference details, see [Inference Pipeline](#5).

## Overview

The utilities module consists of two main components:

1. **Prompter** - A template manager that formats instructions and inputs into prompts for the language model
2. **Callbacks** - Helper classes that support streaming generated text output in real-time

```mermaid
graph TD
    subgraph "Utilities"
        prompter["Prompter Class"]
        callbacks["Callbacks Classes"]
    end
    
    subgraph "External Systems"
        generate["generate.py"]
        finetune["finetune.py"]
        templates["Template Files (.json)"]
        inference["Inference System"]
    end
    
    prompter -->|"Loads templates from"| templates
    generate -->|"Uses"| prompter
    finetune -->|"Uses"| prompter
    generate -->|"Uses"| callbacks
    callbacks -->|"Streams output to"| inference
```

Sources: [utils/README.md](), [utils/prompter.py](), [utils/callbacks.py]()

## Prompter

The `Prompter` class manages prompt templates and provides methods to generate properly formatted prompts for the language model.

### Purpose and Functionality

The prompter serves as an intermediary between raw user instructions/inputs and the specific format expected by the fine-tuned language model. It loads template definitions from JSON files and uses them to format prompts consistently.

```mermaid
flowchart LR
    subgraph "Prompter Workflow"
        A["User Input\n(instruction/input)"] --> B["Prompter.generate_prompt()"]
        B -->|"Formats using template"| C["Formatted Prompt"]
        C --> D["Language Model"]
        D --> E["Generated Output"]
        E --> F["Prompter.get_response()"]
        F -->|"Extracts actual response"| G["Clean Response"]
    end
```

Sources: [utils/prompter.py:10-52]()

### Key Methods

- **`__init__(template_name, verbose)`**: Initializes the prompter with a specified template
- **`generate_prompt(instruction, input, label)`**: Creates a formatted prompt from instruction and optional input
- **`get_response(output)`**: Extracts the model's response from the complete output

### Template System

Templates are stored as JSON files in the `templates` directory. Each template defines formats for prompts with and without input, as well as a marker for splitting the response.

```mermaid
graph TD
    subgraph "Template Structure"
        A["Template JSON File"] --> B["prompt_input format"]
        A --> C["prompt_no_input format"]
        A --> D["response_split marker"]
        A --> E["description"]
    end
    
    subgraph "Template Loading"
        F["Prompter.__init__()"] -->|"Loads"| A
        F -->|"Validates"| G["Template exists"]
    end
```

Sources: [utils/prompter.py:13-26]()

### Example Template Interaction

When generating prompts, the Prompter substitutes the user's instruction and input into the appropriate template placeholders:

| Method | Input | Result |
|--------|-------|--------|
| `generate_prompt(instruction, input)` | Instruction + Input | Formatted using `prompt_input` template |
| `generate_prompt(instruction)` | Instruction only | Formatted using `prompt_no_input` template |
| `get_response(output)` | Complete model output | Clean response with template elements removed |

Sources: [utils/prompter.py:28-52]()

## Callbacks

The callbacks utilities provide mechanisms for streaming text generation output in real-time, rather than waiting for the entire generation to complete before showing results.

### Purpose and Components

These utilities enable progressive output display during text generation, enhancing the user experience by showing results as they are generated. The module includes two main classes:

```mermaid
classDiagram
    class Stream {
        +callback_func
        +__call__(input_ids, scores)
    }
    
    class Iteratorize {
        +mfunc
        +c_callback
        +q
        +sentinel
        +kwargs
        +stop_now
        +thread
        +__iter__()
        +__next__()
        +__enter__()
        +__exit__()
    }
    
    Stream --|> transformers.StoppingCriteria
    Iteratorize ..> Stream : may use
```

Sources: [utils/callbacks.py:15-76]()

### Stream Class

The `Stream` class implements the Hugging Face `StoppingCriteria` interface and is used to capture generation tokens as they are produced.

- Initialized with an optional callback function
- Called during generation with new tokens
- Passes tokens to the callback function without stopping generation

Sources: [utils/callbacks.py:15-22]()

### Iteratorize Class

The `Iteratorize` class transforms a callback-based function into a lazy iterator (generator), allowing output to be streamed progressively.

```mermaid
flowchart TD
    subgraph "Iteratorize Workflow"
        A["Initialize Iteratorize"] --> B["Create Queue"]
        B --> C["Start Generation Thread"]
        C -->|"Run"| D["Model Generation Function"]
        D -->|"Produces tokens"| E["Internal Callback"]
        E -->|"Add to queue"| F["Queue"]
        G["__next__() called"] -->|"Get from"| F
        G -->|"Return tokens"| H["Streaming Output"]
        D -->|"Completed"| I["Add sentinel"]
        I -->|"Signal completion"| F
    end
```

Sources: [utils/callbacks.py:25-76]()

### Key Features of Iteratorize

- **Thread-based**: Runs generation in a separate thread while providing tokens through an iterator
- **Queue-based communication**: Uses a queue to transfer tokens from the generation thread to the iterator
- **Context manager support**: Implements `__enter__` and `__exit__` for safe resource management
- **Exception handling**: Manages exceptions during generation without crashing

Sources: [utils/callbacks.py:32-75]()

## Integration with Main Components

The utilities integrate with the main components of the Alpaca-LoRA system as follows:

```mermaid
graph TD
    subgraph "Integration"
        A["generate.py"] -->|"Creates"| B["Prompter instance"]
        A -->|"Uses"| C["Iteratorize for streaming"]
        
        D["Gradio Interface"] -->|"Displays"| E["Streamed output"]
        C -->|"Provides tokens to"| E
        
        F["finetune.py"] -->|"Uses"| B
        B -->|"Formats"| G["Training data prompts"]
    end
```

Sources: [utils/README.md:1-13]()

### Prompter Usage

In the generation and fine-tuning processes, the Prompter helps maintain consistent prompt formatting:

1. **During training**: Formats instructions and inputs in the training data into consistent prompts
2. **During inference**: Ensures user inputs follow the same format used during training
3. **After generation**: Extracts the model's actual response from the complete output

### Callbacks Usage

In the generation process, the callbacks utilities enable streaming output:

1. **Stream**: Acts as a token observer during generation
2. **Iteratorize**: Wraps the generation function to provide tokens as an iterator
3. **Integration with UI**: Allows the Gradio interface to display tokens as they're generated

## Summary

The utilities module provides crucial supporting functionality for the Alpaca-LoRA system:

- The **Prompter** utility ensures consistent formatting of prompts for both training and inference
- The **Callbacks** utilities enable streaming text generation for improved user experience

These components are essential for the proper functioning of the main training and inference pipelines, providing consistent prompt management and real-time output capabilities.

---

# Page: Prompter

# Prompter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/prompter.py](utils/prompter.py)

</details>



The Prompter is a dedicated utility class that manages prompt templates and facilitates the formatting of instructions and inputs for language models in the Alpaca-LoRA system. This documentation covers the Prompter class defined in `utils/prompter.py`, explaining its structure, functionality, and integration with the rest of the system.

## Purpose and Scope

The Prompter serves as an abstraction layer that handles the consistent formatting of prompts using predefined templates. Its primary responsibilities include:

- Loading and managing prompt templates from JSON configuration files
- Generating formatted prompts by combining instructions and optional inputs
- Extracting model responses from output text

By centralizing prompt management, the Prompter ensures consistent prompt formatting during both training and inference, while allowing for flexibility in prompt structure through configurable templates.

For information about callback utilities used in streaming text generation, see [Callbacks](#7.2).

## Class Structure

```mermaid
classDiagram
    class "Prompter" {
        +__slots__: tuple
        +template: dict
        +_verbose: bool
        +__init__(template_name: str, verbose: bool)
        +generate_prompt(instruction: str, input: Union[None, str], label: Union[None, str]) str
        +get_response(output: str) str
    }
```

### Attributes:
- `__slots__`: Memory optimization that restricts the class to only have the specified attributes
- `template`: Dictionary containing the loaded template configuration
- `_verbose`: Boolean flag controlling whether to print verbose output

### Methods:
- `__init__`: Initializes the Prompter with a specified template (defaults to "alpaca")
- `generate_prompt`: Creates formatted prompts from instructions and optional inputs
- `get_response`: Extracts the model's response from the full output text

Sources: [utils/prompter.py:10-26]()

## Template System

The Prompter uses JSON files stored in the `templates` directory to define prompt formats. Each template specifies how to structure prompts with and without input, as well as how to identify the response in model outputs.

### Template Structure

A typical template JSON file contains:
- `description`: A human-readable description of the template
- `prompt_input`: Format string for prompts with both instruction and input
- `prompt_no_input`: Format string for prompts with instruction only
- `response_split`: String marker used to extract responses from model output

### Template Loading Process

```mermaid
flowchart TD
    A["__init__(template_name)"] --> B{"template_name empty?"}
    B -->|"Yes"| C["Use default 'alpaca'"]
    B -->|"No"| D["Use provided template_name"]
    C --> E["Build path: templates/{name}.json"]
    D --> E
    E --> F{"File exists?"}
    F -->|"No"| G["Raise ValueError"]
    F -->|"Yes"| H["Load JSON into template dict"]
    H --> I{"verbose mode?"}
    I -->|"Yes"| J["Print template description"]
    I -->|"No"| K["Silent operation"]
```

Sources: [utils/prompter.py:13-26]()

## Prompt Generation

The `generate_prompt` method formats instructions and optional inputs according to the loaded template.

```mermaid
flowchart TD
    A["generate_prompt(instruction, input, label)"] --> B{"input provided?"}
    B -->|"Yes"| C["Use prompt_input format"]
    B -->|"No"| D["Use prompt_no_input format"]
    C --> E["Format with instruction and input"]
    D --> F["Format with instruction only"]
    E --> G{"label provided?"}
    F --> G
    G -->|"Yes"| H["Append label to prompt"]
    G -->|"No"| I["Return prompt as is"]
    H --> J["Final prompt"]
    I --> J
    J --> K{"verbose mode?"}
    K -->|"Yes"| L["Print prompt"]
    K -->|"No"| M["Return silently"]
```

Sources: [utils/prompter.py:28-48]()

## Response Extraction

The `get_response` method extracts just the model's response from the complete output text.

```mermaid
flowchart LR
    A["get_response(output)"] --> B["Split output using response_split"]
    B --> C["Take second part (after split)"]
    C --> D["Strip whitespace"]
    D --> E["Return clean response"]
```

Sources: [utils/prompter.py:50-51]()

## Integration with System Workflows

The Prompter class is an integral part of both training and inference pipelines in Alpaca-LoRA:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Training Data"] --> B["Prompter.generate_prompt()"]
        B --> C["Tokenized Training Examples"]
        C --> D["Model Fine-tuning"]
    end
    
    subgraph "Inference Pipeline"
        E["User Query"] --> F["Prompter.generate_prompt()"]
        F --> G["Model Inference"]
        G --> H["Raw Output"]
        H --> I["Prompter.get_response()"]
        I --> J["Processed Response"]
    end
```

### In Training

During the training process, the Prompter formats instruction-input-output triplets from the training dataset into properly structured prompts. This ensures that the model learns to respond in the expected format.

### In Inference

During inference (text generation), the Prompter:
1. Formats user queries into prompts that match the structure used during training
2. Extracts just the model's response from its complete output, removing template elements

Sources: [utils/prompter.py:28-51]()

## Usage Example

The following diagram illustrates a concrete example of how the Prompter processes data:

```mermaid
flowchart TD
    subgraph "Input Data"
        A["instruction='Translate to French'"]
        B["input='Hello world'"]
    end
    
    subgraph "Template File Content"
        C["prompt_input format string"]
        D["response_split='Output:'"]
    end
    
    E["prompter = Prompter('alpaca')"] --> F["prompt = prompter.generate_prompt(instruction, input)"]
    A --> F
    B --> F
    C --> F
    
    F --> G["Formatted prompt text"]
    
    G --> H["LLM inference"]
    
    H --> I["Raw model output with template text"]
    
    I --> J["response = prompter.get_response(model_output)"]
    D --> J
    
    J --> K["Clean response: 'Bonjour le monde'"]
```

## Code Example

Here's how to use the Prompter in practice:

```python
# Initialize with default template
prompter = Prompter(template_name="alpaca")

# Generate a prompt
prompt = prompter.generate_prompt(
    instruction="Explain quantum computing",
    input="Focus on qubits"  # Optional
)

# Send to model and get response
model_output = model.generate(prompt)

# Extract just the response part
response = prompter.get_response(model_output)
```

Sources: [utils/prompter.py:13-51]()

## Template File Example

The template file (e.g., `templates/alpaca.json`) might look like:

```json
{
  "description": "Template for the Alpaca dataset",
  "prompt_input": "Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.\n\nInstruction:\n{instruction}\n\nInput:\n{input}\n\nOutput:",
  "prompt_no_input": "Below is an instruction that describes a task. Write a response that appropriately completes the request.\n\nInstruction:\n{instruction}\n\nOutput:",
  "response_split": "Output:"
}
```

The `generate_prompt` method fills in the `{instruction}` and `{input}` placeholders, and the `get_response` method extracts the text after the `response_split` marker.

Sources: [utils/prompter.py:18-22]()

---

# Page: Callbacks

# Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/README.md](utils/README.md)
- [utils/callbacks.py](utils/callbacks.py)

</details>



## Purpose and Scope

The Callbacks module in the Alpaca-LoRA project provides essential utilities for streaming text generation output. Rather than waiting for an entire generated text sequence to complete before displaying results, callbacks enable incremental output display, creating a more responsive user experience. This is particularly important when generating longer text sequences where waiting for complete generation might result in poor user experience.

This document covers the callback implementation in the `utils/callbacks.py` file. For information about text generation parameters and the inference pipeline, see [Inference Pipeline](#5) and [Generation Parameters](#5.2).

Sources: [utils/README.md:9-13](), [utils/callbacks.py:1-4]()

## Key Components

The Callbacks module contains two primary classes:

1. `Stream`: A class implementing the `transformers.StoppingCriteria` interface for real-time token processing
2. `Iteratorize`: A utility that transforms callback-based functions into lazy iterators (generators)

These components work together to enable streaming generation in a thread-safe manner while maintaining compatibility with the Hugging Face Transformers library's generation pipeline.

Sources: [utils/callbacks.py:15-76]()

## Component Architecture

```mermaid
classDiagram
    class Stream {
        +callback_func
        +__init__(callback_func)
        +__call__(input_ids, scores): bool
    }
    
    class Iteratorize {
        +mfunc
        +c_callback
        +q: Queue
        +sentinel: object
        +kwargs: dict
        +stop_now: bool
        +thread: Thread
        +__init__(func, kwargs, callback)
        +__iter__()
        +__next__()
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
    }
    
    class transformers.StoppingCriteria {
        +__call__(input_ids, scores): bool
    }
    
    transformers.StoppingCriteria <|-- Stream
    Iteratorize --> Thread: "creates"
    Iteratorize --> Queue: "uses for\nthread communication"
```

Sources: [utils/callbacks.py:15-76]()

## Stream Class

The `Stream` class implements the `transformers.StoppingCriteria` interface, allowing it to be used as a callback mechanism during text generation without interrupting the generation process.

### Key Features:
- Inherits from `transformers.StoppingCriteria`
- Receives token IDs as they are generated
- Calls the provided callback function with each new token ID
- Always returns `False` to ensure generation continues

### Implementation:

```
Stream.__call__(input_ids, scores)
  ↓
  Check if callback_func exists
  ↓
  Call callback_func with the first element of input_ids
  ↓
  Return False (do not stop generation)
```

Sources: [utils/callbacks.py:15-22]()

## Iteratorize Class

The `Iteratorize` class is a thread-based utility that transforms a function that uses callbacks into a Python iterator, enabling standard iteration patterns (like `for` loops) on asynchronously generated content.

### Key Features:
- Uses a worker thread to run the target function
- Communicates between threads using a thread-safe `Queue`
- Implements Python's iterator protocol
- Provides context manager support (can be used with `with` statements)
- Supports graceful termination

### Implementation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Iteratorize
    participant Queue
    participant Thread
    participant TargetFunction

    Client->>Iteratorize: Initialize(func, kwargs, callback)
    Iteratorize->>Queue: Create queue
    Iteratorize->>Thread: Start thread with gentask()
    Thread->>TargetFunction: Execute with _callback
    
    loop For each generated token
        TargetFunction->>Iteratorize: Call _callback(token)
        Iteratorize->>Queue: Put token in queue
        Client->>Iteratorize: __next__()
        Iteratorize->>Queue: Get item from queue
        Iteratorize-->>Client: Return token
    end
    
    TargetFunction-->>Thread: Function completes
    Thread->>Queue: Put sentinel in queue
    Thread->>Iteratorize: Call c_callback with result (if exists)
    Client->>Iteratorize: __next__()
    Iteratorize->>Queue: Get sentinel
    Iteratorize-->>Client: Raise StopIteration
```

Sources: [utils/callbacks.py:25-76]()

## Integration with Text Generation

The callback utilities integrate with the text generation pipeline, enabling streaming output during model inference. This is particularly valuable for the Gradio interface, where users expect to see text appear incrementally.

```mermaid
flowchart TB
    subgraph "Text Generation Pipeline"
        A["generate.py"]
        B["Model.generate()"]
        C["Stream (StoppingCriteria)"]
        D["Token Processing"]
    end
    
    subgraph "Streaming Interface"
        E["Iteratorize"]
        F["Gradio Interface"]
        G["User Display"]
    end
    
    A -->|"Configures"| B
    B -->|"Includes"| C
    B -->|"Produces tokens"| D
    C -->|"Processes tokens"| E
    E -->|"Yields tokens"| F
    F -->|"Renders incrementally"| G
    
    classDef main fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G main
```

Sources: [utils/callbacks.py:15-76]()

## Usage Example

The typical usage pattern involves creating an `Iteratorize` instance around a text generation function that accepts a callback:

1. The generation function is defined to accept a callback parameter
2. The function is wrapped with `Iteratorize`
3. The resulting iterator yields tokens as they are generated

This pattern allows asynchronous token generation to be consumed in a synchronous manner through standard Python iteration constructs.

```
# Conceptual usage pattern (not actual code)

def generate_with_callback(prompt, callback=None, **kwargs):
    # Model setup and configuration
    # ...
    
    # Add Stream to stopping_criteria if callback exists
    if callback:
        stopping_criteria.append(Stream(callback_func=callback))
        
    # Generate text
    output = model.generate(inputs, stopping_criteria=stopping_criteria, **kwargs)
    return output

# Create iterator for streaming generation
stream_output = Iteratorize(
    generate_with_callback,
    kwargs={"prompt": user_prompt, **generation_config},
    callback=final_callback_function
)

# Consume generated tokens
for token in stream_output:
    # Process/display token
    update_interface(token)
```

Sources: [utils/callbacks.py:25-76]()

## Thread Safety and Error Handling

The `Iteratorize` class implements several important safety features:

1. **Queue-based communication**: Thread-safe passing of tokens between generation and consumption
2. **Sentinel object**: Clear termination signal to end iteration
3. **Exception handling**: Captures and reports exceptions in the generator thread
4. **Context manager support**: Clean termination when used with `with` statements
5. **Forced termination**: `stop_now` flag enables early termination

These features ensure that streaming text generation remains reliable even when errors occur or when generation needs to be interrupted.

Sources: [utils/callbacks.py:32-76]()

## Technical Details

### Stream Class Implementation

The `Stream` class is a lightweight implementation of Hugging Face's `StoppingCriteria` interface. It receives batches of generated token IDs and corresponding scores, calls the provided callback function with the first sequence in the batch, and always returns `False` to indicate generation should continue.

Sources: [utils/callbacks.py:15-22]()

### Iteratorize Threading Model

The `Iteratorize` class creates a background thread to run the text generation function. This approach keeps the main thread responsive while generation happens asynchronously:

```mermaid
flowchart LR
    subgraph "Main Thread"
        A["Client Code"]
        B["__next__() Method"]
        C["Queue.get()"]
    end
    
    subgraph "Generator Thread"
        D["gentask() Function"]
        E["Target Function"]
        F["_callback Function"]
        G["Queue.put()"]
    end
    
    A -->|"Iterates"| B
    B -->|"Waits for token"| C
    D -->|"Executes"| E
    E -->|"Calls"| F
    F -->|"Sends token"| G
    G -.->|"Token available"| C
    C -.->|"Returns token"| B
    B -.->|"Yields token"| A
    
    classDef thread1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef thread2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C thread1
    class D,E,F,G thread2
```

Sources: [utils/callbacks.py:25-76]()

## Conclusion

The Callbacks module provides essential infrastructure for streaming text generation in the Alpaca-LoRA project. By bridging the gap between asynchronous token generation and synchronous consumption patterns, these utilities enable responsive user interfaces and real-time token processing. The implementation is thread-safe, handles errors gracefully, and maintains compatibility with Hugging Face's generation pipeline.

Sources: [utils/callbacks.py:1-76](), [utils/README.md:9-13]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [DATA_LICENSE](DATA_LICENSE)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides guidance for developers who want to contribute to the Alpaca-LoRA project. It covers development environment setup, code quality standards, the contribution workflow, and licensing requirements for contributions to the codebase.

## Setting Up Your Development Environment

To prepare your development environment for contributing to Alpaca-LoRA:

1. Fork the repository from GitHub
2. Clone your fork locally
3. Set up the required dependencies
4. Configure the code quality tools

### Development Setup Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Configure Linting Tools"]
    D --> E["Ready for Development"]
    
    subgraph "Dependencies"
        F["peft"]
        G["transformers"]
        H["bitsandbytes"]
        I["black & isort"]
    end
    
    C --> "Dependencies"
```

Sources: [.gitignore](), [pyproject.toml](), [.github/workflows/lint.yml]()

### Files and Directories to Note

The project uses the following gitignore patterns to exclude certain files from version control:

- Model directories: `7B/`, `13B/`
- Output directories: `out/`
- Python cache: `__pycache__/`
- Checkpoints: `checkpoint**`
- LoRA weights: `lora-**`
- Weights & Biases logs: `wandb/`

This helps keep the repository clean while working with large model files and generated outputs.

## Code Quality Standards

The project maintains code quality through automated linting. All contributions must adhere to these standards to be merged.

### Linting Tools and Configuration

The project uses these style tools as defined in [pyproject.toml]():

- **black**: Code formatter with 79 character line length
- **isort**: Import sorter configured to be compatible with black

The [.github/workflows/lint.yml]() file defines a GitHub Actions workflow that automatically verifies code quality on all pull requests to the main branch.

### Code Quality Validation Process

```mermaid
flowchart TD
    A["Code Changes"] --> B["Local Lint Check"]
    B --> C["Push to Branch"]
    C --> D["GitHub Actions Lint Workflow"]
    D --> E{"Passes Linting?"}
    E -->|"Yes"| F["Ready for Review"]
    E -->|"No"| G["Fix Style Issues"]
    G --> B
```

Sources: [.github/workflows/lint.yml](), [pyproject.toml]()

To run the linters locally before submitting changes:

```
isort --check --diff .
black --check --diff .
```

## Contribution Workflow

The project follows a standard GitHub workflow for contributions, with specific emphasis on maintaining code quality.

### Pull Request Process

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Local Tests"]
    D --> E["Apply Code Formatting"]
    E --> F["Submit Pull Request"]
    F --> G["Automated CI Checks"]
    G -->|"Pass"| H["Code Review"]
    G -->|"Fail"| C
    H -->|"Approved"| I["Merge to main"]
    H -->|"Changes Requested"| C
```

Sources: [.github/workflows/lint.yml]()

### Project Components for Contribution

The following diagram shows the main components of the Alpaca-LoRA project that you might contribute to:

```mermaid
flowchart TD
    A["Alpaca-LoRA Codebase"] --> B["Training Pipeline"]
    A --> C["Inference Pipeline"]
    A --> D["Utility Modules"]
    A --> E["Export Tools"]
    
    B --> F["finetune.py"]
    C --> G["generate.py"]
    D --> H["utils/prompter.py"]
    D --> I["utils/callbacks.py"]
    E --> J["export_hf_checkpoint.py"]
    E --> K["export_state_dict_checkpoint.py"]
    
    F --> L["LoraConfig"]
    F --> M["TrainingArguments"]
    G --> N["GenerationConfig"]
    G --> O["Gradio Interface"]
    H --> P["Prompter Class"]
    I --> Q["Streaming Callbacks"]
    J --> R["HF Model Export"]
    K --> S["State Dict Export"]
```

Sources: System architecture diagrams

### Code-to-Function Relationship

This diagram illustrates how the code components you might modify relate to functional aspects of the system:

```mermaid
flowchart LR
    subgraph "Code Files"
        A["finetune.py"]
        B["generate.py"]
        C["utils/prompter.py"]
        D["utils/callbacks.py"]
        E["export_hf_checkpoint.py"]
        F["export_state_dict_checkpoint.py"]
    end
    
    subgraph "System Functions"
        G["LoRA Fine-tuning"]
        H["Text Generation"]
        I["Prompt Management"]
        J["Output Streaming"]
        K["Model Exporting"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> K
```

Sources: System architecture diagrams

## Contribution Guidelines

When contributing to the Alpaca-LoRA project:

1. **Focus on a specific component** - Target your changes to address a specific issue or enhancement
2. **Follow the coding standards** - Ensure your code passes the automated linting checks
3. **Include appropriate documentation** - Document any new functionality or changes to existing behavior
4. **Write meaningful commit messages** - Clearly describe the purpose of your changes
5. **Be responsive to feedback** - Address review comments promptly

## Licensing Requirements

All contributions to the Alpaca-LoRA project must comply with its licensing terms:

1. **Code contributions** must be compatible with the Apache License 2.0 ([LICENSE]())
2. **Data contributions** must comply with the ODC Attribution License ([DATA_LICENSE]())

By submitting a contribution, you agree that your work will be distributed under these licenses.

### License Application Flow

```mermaid
flowchart TD
    A["New Contribution"] --> B{"Contribution Type"}
    
    B -->|"Code"| C["Apache License 2.0"]
    B -->|"Data"| D["ODC Attribution License"]
    
    C --> E["Include Copyright Notice"]
    D --> F["Include Attribution"]
    
    E --> G["Submit Pull Request"]
    F --> G
```

Sources: [LICENSE](), [DATA_LICENSE]()

## Areas for Contribution

The project welcomes contributions in several areas:

| Area | Description | Relevant Files |
|------|-------------|----------------|
| Training Pipeline | Improvements to the fine-tuning process | finetune.py |
| Inference | Enhancements to text generation | generate.py |
| Prompt Templates | Adding or improving prompt templates | utils/prompter.py |
| UI Improvements | Enhancing the Gradio interface | generate.py |
| Documentation | Improving documentation and examples | README.md, docs |
| Export Utilities | Adding new export formats | export_*.py |

## Getting Help

If you need assistance during the contribution process, you can:

1. Open an issue on the GitHub repository
2. Refer to existing documentation
3. Study the existing codebase for examples

By following these guidelines, you can make valuable contributions to the Alpaca-LoRA project while maintaining its code quality standards.
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/book_cover.png](images/book_cover.png)
- [images/diffusion.png](images/diffusion.png)
- [images/mamba.png](images/mamba.png)
- [images/quant.png](images/quant.png)
- [images/toc.png](images/toc.png)

</details>



## Purpose and Scope

This document provides a technical introduction to the "Hands-On Large Language Models" codebase, a repository containing practical code examples that accompany the book of the same name authored by Jay Alammar and Maarten Grootendorst. The codebase is designed to provide hands-on experience with various aspects of Large Language Models (LLMs), from basic concepts to advanced techniques like fine-tuning and multimodal applications.

For detailed instructions on setting up your environment to run the code examples, see [Environment Setup]().

Sources: [README.md:1-13]()

## Repository Structure

The repository is organized by chapters, with each chapter having its own directory containing Jupyter notebooks and supporting files.

### Repository Organization Diagram

```mermaid
flowchart TD
    Root["HandsOnLLM Repository"] --> Ch1["chapter01: Introduction to Language Models"]
    Root --> Ch2["chapter02: Tokens and Embeddings"]
    Root --> Ch3["chapter03: Looking Inside Transformer LLMs"]
    Root --> Ch4["chapter04: Text Classification"]
    Root --> Ch5["chapter05: Text Clustering and Topic Modeling"]
    Root --> Ch6["chapter06: Prompt Engineering"]
    Root --> Ch7["chapter07: Advanced Text Generation Techniques"]
    Root --> Ch8["chapter08: Semantic Search and RAG"]
    Root --> Ch9["chapter09: Multimodal LLMs"]
    Root --> Ch10["chapter10: Creating Text Embedding Models"]
    Root --> Ch11["chapter11: Fine-tuning Representation Models"]
    Root --> Ch12["chapter12: Fine-tuning Generation Models"]
    Root --> Setup[".setup: Environment setup guides"]
    Root --> Bonus["bonus: Additional visual guides"]
```

Sources: [README.md:26-48]()

## Learning Path

The book and accompanying code follow a carefully structured learning path, building knowledge from foundational concepts to advanced applications and model development.

### Book Content Structure Diagram

```mermaid
flowchart TD
    subgraph "Foundations"
        Ch1["Chapter 1: Introduction to LMs"] --> Ch2["Chapter 2: Tokens and Embeddings"]
        Ch2 --> Ch3["Chapter 3: Inside Transformer LLMs"]
    end
    
    subgraph "BasicApplications"
        Ch3 --> Ch4["Chapter 4: Text Classification"]
        Ch4 --> Ch5["Chapter 5: Clustering and Topic Modeling"]
    end
    
    subgraph "GenerationTechniques"
        Ch5 --> Ch6["Chapter 6: Prompt Engineering"]
        Ch6 --> Ch7["Chapter 7: Advanced Text Generation"]
    end
    
    subgraph "AdvancedApplications"
        Ch7 --> Ch8["Chapter 8: Semantic Search and RAG"]
        Ch8 --> Ch9["Chapter 9: Multimodal LLMs"]
    end
    
    subgraph "ModelDevelopment"
        Ch9 --> Ch10["Chapter 10: Creating Embedding Models"]
        Ch10 --> Ch11["Chapter 11: Fine-tuning Representation Models"]
        Ch11 --> Ch12["Chapter 12: Fine-tuning Generation Models"]
    end
```

Sources: [README.md:26-43]()

## Core LLM Concepts

The code examples in this repository cover a wide range of LLM concepts, from basic building blocks to advanced applications.

### LLM Components and Hierarchy Diagram

```mermaid
graph TD
    LLM["Large Language Models"] --> Tokens["Tokens & Tokenization"]
    LLM --> Embeddings["Embeddings"]
    LLM --> Architecture["Model Architecture"]
    LLM --> Training["Training & Fine-tuning"]
    LLM --> Generation["Text Generation"]
    LLM --> Applications["Applications"]
    
    Tokens --> Vocabulary["Vocabulary"]
    Tokens --> TokenTypes["Word/Subword/Character"]
    
    Embeddings --> WordEmb["Word Embeddings"]
    Embeddings --> SentenceEmb["Sentence Embeddings"]
    Embeddings --> ContextualEmb["Contextual Embeddings"]
    
    Architecture --> TransformerArch["Transformer"]
    Architecture --> AttentionMech["Attention Mechanism"]
    Architecture --> BERTModels["BERT/Encoder Models"]
    Architecture --> GPTModels["GPT/Decoder Models"]
    Architecture --> T5Models["T5/Encoder-Decoder"]
    Architecture --> MultimodalArch["Multimodal Models"]
    
    Training --> PreTraining["Pre-training"]
    Training --> SFT["Supervised Fine-Tuning"]
    Training --> RLHF["Reinforcement Learning"]
    Training --> DPO["Direct Preference Optimization"]
    
    Generation --> Sampling["Sampling Strategies"]
    Generation --> Prompting["Prompt Engineering"]
    Generation --> CoT["Chain-of-Thought"]
    Generation --> RAG["Retrieval-Augmented Generation"]
    
    Applications --> Classification["Text Classification"]
    Applications --> Clustering["Text Clustering"]
    Applications --> Search["Semantic Search"]
    Applications --> Chat["Conversational AI"]
```

Sources: [README.md:1-43]()

## Running the Code Examples

The repository is designed for ease of use, with multiple options for running the code examples.

### Execution Environment Options Diagram

```mermaid
flowchart TD
    Decision{"Choose execution environment"} -->|"Recommended"| Colab["Google Colab (Free T4 GPU)"]
    Decision -->|"Alternative"| Local["Local Environment"]
    
    Colab --> ColabLinks["Use Open In Colab links in README"]
    Local --> SetupOptions{"Setup options"}
    
    SetupOptions -->|"Quick Start"| QuickGuide[".setup/ folder Quick-start guide"]
    SetupOptions -->|"Complete Setup"| CondaGuide[".setup/conda/ Conda & PyTorch setup"]
    
    ColabLinks --> Notebooks["Run chapter notebooks"]
    QuickGuide --> Notebooks
    CondaGuide --> Notebooks
```

Sources: [README.md:26-48]()

### Google Colab (Recommended)

The simplest way to run the code examples is through Google Colab, which provides free access to a T4 GPU [README.md:28-28](). Each chapter's notebook has an "Open in Colab" button in the README that will open the notebook directly in Google Colab [README.md:32-43]().

### Local Setup

For users who prefer to run the code locally, the repository provides setup guides:
- Quick start guide in the `.setup/` folder [README.md:46-46]().
- Complete setup guide, including Conda and PyTorch installation, in the `.setup/conda/` folder [README.md:46-46]().

Sources: [README.md:28-48]()

## Chapter Notebooks

Each chapter in the book has a corresponding Jupyter notebook in the repository:

| Chapter | Notebook | Topics Covered |
|---------|----------|----------------|
| Chapter 1 | `Chapter 1 - Introduction to Language Models.ipynb` | Basic concepts of LLMs, loading and using pre-trained models |
| Chapter 2 | `Chapter 2 - Tokens and Token Embeddings.ipynb` | Tokenization, word embeddings, contextual embeddings |
| Chapter 3 | `Chapter 3 - Looking Inside LLMs.ipynb` | Transformer architecture, attention mechanism, encoder-decoder models |
| Chapter 4 | `Chapter 4 - Text Classification.ipynb` | Using LLMs for classification tasks, fine-tuning for classification |
| Chapter 5 | `Chapter 5 - Text Clustering and Topic Modeling.ipynb` | Embedding-based clustering, topic modeling with LLMs |
| Chapter 6 | `Chapter 6 - Prompt Engineering.ipynb` | Crafting effective prompts, prompt strategies, few-shot learning |
| Chapter 7 | `Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb` | Chain-of-thought, agents, memory mechanisms |
| Chapter 8 | `Chapter 8 - Semantic Search.ipynb` | Vector databases, similarity search, retrieval-augmented generation |
| Chapter 9 | `Chapter 9 - Multimodal Large Language Models.ipynb` | Vision-language models, image+text processing |
| Chapter 10 | `Chapter 10 - Creating Text Embedding Models.ipynb` | Building and training custom embedding models |
| Chapter 11 | `Chapter 11 - Fine-Tuning BERT.ipynb` | Fine-tuning encoder models like BERT |
| Chapter 12 | `Chapter 12 - Fine-tuning Generation Models.ipynb` | Fine-tuning decoder models, SFT, RLHF, DPO |

Sources: [README.md:32-43]()

## Model Paradigms and Pipelines

The codebase distinguishes between two primary model paradigms: **Representation Models** (Encoder-based) and **Generative Models** (Decoder-based).

### LLM Pipeline Architecture Diagram

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Raw["Raw Text Data"]
        AppResults["Summaries/Answers"]
    end

    subgraph "Code Entity Space"
        Tokenization["Tokenizer (BPE/WordPiece)"]
        Embedding["SentenceTransformer / Embeddings"]
        
        subgraph "Representation Paradigm"
            Encoder["BERT / RoBERTa (Encoder)"]
            Classification["LogisticRegression / SoftmaxLoss"]
        end
        
        subgraph "Generative Paradigm"
            Decoder["Phi-3 / Llama-3 (Decoder)"]
            GenLogic["GenerationConfig / Greedy Search"]
        end
    end
    
    Raw --> Tokenization
    Tokenization --> Embedding
    Embedding --> Encoder
    Embedding --> Decoder
    
    Encoder --> Classification
    Decoder --> GenLogic
    
    Classification --> AppResults
    GenLogic --> AppResults
```

Sources: [README.md:32-43](), [README.md:83-95]()

## Additional Resources

In addition to the main book content, the repository includes bonus materials and visual guides to advanced architectures:

- **Quantization**: Techniques like INT8 and BitNet for model compression [README.md:86-86]().
- **Mamba/SSM**: State Space Models as alternatives to Transformers [README.md:85-85]().
- **Mixture of Experts (MoE)**: Gating mechanisms for sparse models [README.md:87-87]().
- **Reasoning Models**: Architectures like DeepSeek-R1 [README.md:90-90]().

For more information on these supplementary resources, see [Supplementary Resources]().

Sources: [README.md:83-95]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.setup/README.md](.setup/README.md)
- [.setup/conda/README.md](.setup/conda/README.md)
- [.setup/conda/common_issues.md](.setup/conda/common_issues.md)
- [.setup/images/build_tools_1.png](.setup/images/build_tools_1.png)
- [.setup/images/cuda_is_available.PNG](.setup/images/cuda_is_available.PNG)
- [.setup/images/jupyter1.PNG](.setup/images/jupyter1.PNG)
- [.setup/images/miniconda_linux.png](.setup/images/miniconda_linux.png)
- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)
- [requirements_min.txt](requirements_min.txt)

</details>



This document provides a comprehensive guide for setting up the environment required to run the code examples from the "Hands-On Large Language Models" repository. The guide covers cloud-based execution via Google Colab and local installation processes using Conda and pip.

## Setup Options Overview

There are two primary methods for running the code examples:

```mermaid
flowchart TD
    User(["User"]) --> Decision{"Choose execution environment"}
    
    Decision -->|"Recommended"| Colab["Google Colab (Free GPU)"]
    Decision -->|"Alternative"| Local["Local Environment"]
    
    Colab --> ColabLinks["Click 'Open In Colab' links in README"]
    Local --> SetupOptions{"Setup options"}
    
    SetupOptions -->|"Quick Start"| QuickGuide[".setup/ README Quick-start"]
    SetupOptions -->|"Complete Setup"| CondaGuide[".setup/conda/ Conda & PyTorch setup"]
    
    ColabLinks --> Notebooks["Run chapter notebooks"]
    QuickGuide --> Notebooks
    CondaGuide --> Notebooks
    
    Notebooks --> Dependencies["Install Python Dependencies"]
    Dependencies --> CoreDeps["Core Libraries (requirements.txt)"]
    Dependencies --> ChapterDeps["Chapter-specific Libraries"]
```

Sources: [requirements.txt:6-19](), [.setup/README.md:3-7]()

## Google Colab (Recommended)

The recommended approach for most users is Google Colab, which provides:
- Free access to T4 GPUs.
- Pre-installed core dependencies.
- No complex local setup required.

To use Google Colab, navigate to the repository README and click on the "Open in Colab" links provided for each notebook.

Sources: [.setup/README.md:6-7]()

## Local Environment Setup

If you prefer running the code locally, follow these steps to set up your environment using Miniconda.

### Installing Miniconda

Miniconda provides a minimal Python distribution with Conda for environment management. It is the preferred method for local usage as it handles complex C++ dependencies automatically for certain packages.

1. Download an installer that has **Python 3.10** pre-installed.
2. Follow the installation instructions for your operating system (Windows or Linux).

Sources: [.setup/conda/README.md:7-17]()

### Creating a Conda Environment

After installing Miniconda, open your terminal and create a dedicated environment named `thellmbook`:

```bash
conda create -n thellmbook python=3.10
conda activate thellmbook
```

Sources: [.setup/conda/README.md:21-31]()

### Installing Dependencies

There are two main approaches for installing the required dependencies:

```mermaid
flowchart TD
    Start(["Start"]) --> ChooseMethod{"Choose installation method"}
    
    ChooseMethod -->|"Complete (Pinned)"| Complete["pip install -r requirements.txt"]
    ChooseMethod -->|"Latest (Minimum)"| Latest["pip install -r requirements_min.txt"]
    ChooseMethod -->|"Modular"| Base["pip install -r requirements_base.txt"]
    
    Complete --> VerifySetup["Verify setup"]
    Latest --> VerifySetup
    Base --> ChapterByChapter["Install chapter-specific dependencies"]
    ChapterByChapter --> VerifySetup
```

Sources: [.setup/conda/README.md:37-58](), [requirements.txt:1-44]()

#### Option 1: Complete Installation (Recommended)
Install all dependencies at once using the pinned `requirements.txt` file to ensure reproducibility:

```bash
pip install -r requirements.txt
```

#### Option 2: Latest Versions
Use `requirements_min.txt` to install the latest versions of packages. Note that this might break certain examples if APIs have changed.

```bash
pip install -r requirements_min.txt
```

Sources: [requirements.txt:1-44](), [requirements_min.txt:1-44](), [.setup/conda/README.md:55-58]()

### Core Dependencies Breakdown

The repository relies on several key packages defined in the requirements files:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Core ML** | `torch` | 2.3.1 | Neural network operations [requirements.txt:11]() |
| | `transformers` | 4.41.2 | Pre-trained models and tokenizers [requirements.txt:12]() |
| | `sentence-transformers` | 3.0.1 | Text embeddings generation [requirements.txt:13]() |
| | `scikit-learn` | 1.5.0 | Traditional ML algorithms [requirements.txt:15]() |
| **Data Handling** | `numpy` | 1.26.4 | Numerical computations [requirements.txt:2]() |
| | `pandas` | 2.2.2 | Data manipulation [requirements.txt:3]() |
| | `datasets` | 2.20.0 | Dataset loading and processing [requirements.txt:4]() |
| **Environment** | `jupyterlab` | 4.2.2 | Interactive notebook environment [requirements.txt:7]() |
| | `ipywidgets` | 8.1.3 | Interactive widgets for notebooks [requirements.txt:8]() |

Sources: [requirements.txt:1-19]()

### Chapter-Specific Dependencies

Specialized libraries are required for advanced chapters:

| Package | Version | Used For |
|---------|---------|----------|
| `faiss-cpu` | 1.8.0 | Vector similarity search [requirements.txt:27]() |
| `bertopic` | 0.16.3 | Topic modeling [requirements.txt:28]() |
| `langchain` | 0.2.5 | LLM application development [requirements.txt:32]() |
| `trl` | 0.9.4 | Transformer reinforcement learning [requirements.txt:39]() |
| `peft` | 0.11.1 | Parameter-efficient fine-tuning [requirements.txt:40]() |
| `accelerate` | 0.31.0 | Distributed training and model loading [requirements.txt:41]() |
| `bitsandbytes` | 0.43.1 | 4-bit/8-bit quantization [requirements.txt:42]() |

Sources: [requirements.txt:25-43]()

## GPU Configuration

Most examples require a GPU to run efficiently. After preparing the environment, it is recommended to install the GPU version of PyTorch.

### Verifying GPU Availability
Check if your PyTorch installation can access the GPU:

```python
import torch
print(torch.cuda.is_available())
```

If this returns `False`, you may need to reinstall PyTorch following the official instructions at [pytorch.org](https://pytorch.org/) to match your CUDA version.

Sources: [.setup/README.md:26-27](), [.setup/conda/README.md:83-85]()

## Troubleshooting Common Issues

### Windows C++ Build Tools
**Error**: `error: Microsoft Visual C++ 14.0 or greater is required.`
**Solution**: This occurs when `pip` tries to compile packages from source (like `annoy` or `bertopic`). You must install the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) and select "Desktop development with C++".

Alternatively, you can install these specific packages via `conda` to use pre-compiled binaries:
```bash
conda config --append channels conda-forge
conda install bertopic=0.16.3 python-annoy=1.17.3
```

Sources: [.setup/README.md:16-18](), [.setup/conda/README.md:75-78](), [.setup/conda/common_issues.md:1-23]()

### Dependency Architecture

The following diagram maps the logical components of the environment to the specific code entities and configuration files:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        REQ["requirements.txt"]
        REQ_MIN["requirements_min.txt"]
        ENV_YML["environment.yml"]
    end

    subgraph "Code Entity Space"
        ENV_YML -->|"Defines"| CONDA_ENV["Conda Environment: thellmbook"]
        REQ -->|"Pip Install"| TORCH["torch==2.3.1"]
        REQ -->|"Pip Install"| TRANS["transformers==4.41.2"]
        REQ -->|"Pip Install"| BITS["bitsandbytes==0.43.1"]
        REQ -->|"Pip Install"| LLAMA_CPP["llama_cpp_python==0.2.78"]
    end

    subgraph "Hardware Mapping"
        TORCH -->|"Interface"| CUDA["torch.cuda.is_available()"]
        LLAMA_CPP -->|"CMake Args"| BLAS["-DLLAMA_BLAS=ON"]
    end

    subgraph "Chapter Usage"
        TRANS -->|"Used in"| PIPELINE["Hugging Face Pipeline"]
        BITS -->|"Used in"| QLORA["Quantized Fine-tuning"]
    end
```

Sources: [requirements.txt:11-42](), [environment.yml:1-13](), [.setup/conda/README.md:24-30]()

---

# Page: Foundational Concepts

# Foundational Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/Chapter 1 - Introduction to Language Models.ipynb](chapter01/Chapter 1 - Introduction to Language Models.ipynb)
- [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb](chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb)
- [chapter03/Chapter 3 - Looking Inside LLMs.ipynb](chapter03/Chapter 3 - Looking Inside LLMs.ipynb)

</details>



This page provides a high-level overview of the core concepts that form the foundation of Large Language Models (LLMs). These concepts are the essential building blocks for understanding how LLMs process information and how to interact with them programmatically.

For detailed implementation and in-depth technical explanations, refer to the child pages:
- **[Introduction to Language Models](#3.1)** — Basic concepts, loading models, and the Hugging Face pipeline.
- **[Tokens and Embeddings](#3.2)** — Text representation, tokenization algorithms, and vector spaces.
- **[Transformer Architecture](#3.3)** — Internal mechanics, attention heads, and hidden states.

## Core LLM Framework

The transition from raw text to model-generated output involves several distinct stages, moving from the "Natural Language Space" into the "Code Entity Space" where models operate on numerical tensors.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        RawText["Raw Text (String)"]
        OutputText["Generated Text (String)"]
    end
    
    subgraph "Code Entity Space (transformers library)"
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModelForCausalLM.from_pretrained()"]
        Pipe["pipeline('text-generation')"]
        
        InputIDs["input_ids (Tensor)"]
        Logits["logits / hidden_states"]
    end
    
    RawText --> Tokenizer
    Tokenizer --> InputIDs
    InputIDs --> Model
    Model --> Logits
    Logits --> OutputText
    
    RawText -.-> Pipe
    Pipe -.-> OutputText
```
Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:78-118](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63]()

## Language Model Paradigms

The codebase categorizes models based on their primary architectural orientation and intended use case. For a deep dive into these differences, see **[Introduction to Language Models](#3.1)**.

| Paradigm | Architecture | Primary Use Cases | Key Class Example |
| :--- | :--- | :--- | :--- |
| **Representation** | Encoder-only (BERT, RoBERTa) | Classification, Semantic Search, Clustering | `SentenceTransformer` |
| **Generation** | Decoder-only (GPT, Phi-3) | Chat, Reasoning, Text Completion | `AutoModelForCausalLM` |
| **Translation** | Encoder-Decoder (T5, BART) | Summarization, Translation | `AutoModelForSeq2SeqLM` |

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-87](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:50-51]()

## From Code to Execution: The Load-Wrap-Execute Pattern

The repository consistently follows a specific pattern for running inference with models like `microsoft/Phi-3-mini-4k-instruct`. This bridges the gap between raw model weights and interactive applications.

```mermaid
flowchart LR
    subgraph "1. Load (Code Entities)"
        AM["AutoModelForCausalLM"]
        AT["AutoTokenizer"]
    end
    
    subgraph "2. Wrap (Abstraction)"
        P["pipeline()"]
    end
    
    subgraph "3. Execute (Logic)"
        M["messages = [{'role': 'user', ...}]"]
        G["generator(messages)"]
    end
    
    AM & AT --> P
    P --> G
    M --> G
```

### Implementation Example
The initialization of a generation pipeline involves configuring parameters such as `device_map` for GPU utilization and `max_new_tokens` for output control.

```python
# Load & Wrap
model = AutoModelForCausalLM.from_pretrained("microsoft/Phi-3-mini-4k-instruct", device_map="cuda")
tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
generator = pipeline("text-generation", model=model, tokenizer=tokenizer)

# Execute
output = generator([{"role": "user", "content": "..."}])
```
Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-118](), [chapter01/Chapter 1 - Introduction to Language Models.ipynb:145-152]()

## Tokens and Embeddings

Before a Transformer can process text, the text must be converted into a numerical format. This is a two-step process:
1. **Tokenization**: Breaking text into discrete units (tokens) and mapping them to integer IDs.
2. **Embedding**: Mapping those integer IDs to high-dimensional vectors that capture semantic meaning.

For details on algorithms like BPE and WordPiece, see **[Tokens and Embeddings](#3.2)**.

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:9-10](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63]()

## Transformer Architecture

The Transformer is the underlying engine for all models in this repository. It utilizes a "Self-Attention" mechanism to allow tokens to "attend" to other tokens in a sequence, building a contextual understanding.

| Component | Role | Code Visibility |
| :--- | :--- | :--- |
| **Attention Heads** | Determine token relationships | Found in `hidden_states` / attention maps |
| **Feed-Forward Layers** | Transform token representations | Internal layers of `AutoModel` |
| **KV Cache** | Optimizes generation speed | Used during `model.generate()` |

For a dive into the internal layers and attention mechanisms, see **[Transformer Architecture](#3.3)**.

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:9-10](), [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:59-60]()

---

# Page: Introduction to Language Models

# Introduction to Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/Chapter 1 - Introduction to Language Models.ipynb](chapter01/Chapter 1 - Introduction to Language Models.ipynb)
- [chapter01/README.md](chapter01/README.md)

</details>



This document provides an overview of language models, explaining their basic concepts and demonstrating how to load and use them in practice. It serves as a foundation for understanding more advanced topics covered in later sections, such as embeddings, transformer architecture, and specialized applications.

## What are Language Models?

Language models are computational systems designed to understand, process, and generate human language. These models learn patterns and relationships in text data during training, enabling them to predict and generate contextually appropriate text based on input prompts.

Modern language models, particularly Large Language Models (LLMs), have demonstrated impressive capabilities in understanding context, generating coherent text, answering questions, and performing various language-related tasks.

```mermaid
flowchart TD
    subgraph "Language Model Evolution"
        N1["Statistical Language Models"]
        N2["Neural Network LMs"]
        N3["Recurrent Neural Networks"]
        N4["Transformer-based LMs"]
        N5["Large Language Models"]
        
        N1 --> N2
        N2 --> N3
        N3 --> N4
        N4 --> N5
    end
    
    subgraph "Types of Modern LMs"
        T1["Encoder-only Models"]
        T2["Decoder-only Models"]
        T3["Encoder-Decoder Models"]
        
        T1 --> T4["Example: BERT"]
        T2 --> T5["Example: GPT, Phi-3"]
        T3 --> T6["Example: T5, BART"]
    end
    
    N5 --> T1
    N5 --> T2
    N5 --> T3
```

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:9-20]()

## How Language Models Work

Language models process input text through several key steps: tokenization, embedding, processing through neural network layers, and output generation. In this repository, the **Phi-3** model is used as the primary example for generative tasks.

```mermaid
flowchart LR
    subgraph "Language Model Processing"
        A["Input Text"] --> B["Tokenization"]
        B --> C["Embedding Layer"]
        C --> D["Neural Network Processing"]
        D --> E["Output Generation"]
        E --> F["Generated Text"]
    end

    subgraph "Example"
        A1["'Create a joke about chickens'"] --> B1["['Create', 'a', 'joke', 'about', 'chickens']"]
        B1 --> C1["Numeric Vectors"]
        C1 --> D1["Transformer Layers"]
        D1 --> E1["Token Predictions"]
        E1 --> F1["'Why did the chicken join the band? Because it had the drumsticks!'"]
    end
```

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:145-152]()

## Loading and Using Language Models

The practical implementation of language models typically follows a **Load-Wrap-Execute** pattern using the Hugging Face `transformers` library.

### 1. Load: Model and Tokenizer

The first step is to load the model and its corresponding tokenizer onto the hardware (typically a GPU). The repository uses `AutoModelForCausalLM` for generative tasks.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(
    "microsoft/Phi-3-mini-4k-instruct",
    device_map="cuda",
    torch_dtype="auto",
    trust_remote_code=False,
)
tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
```

**Key Code Entities:**
*   `AutoModelForCausalLM`: A class that automatically instantiates the correct model architecture for causal language modeling (predicting the next token) [chapter01/Chapter 1 - Introduction to Language Models.ipynb:78-86]().
*   `AutoTokenizer`: Loads the specific vocabulary and subword splitting rules used during the model's training [chapter01/Chapter 1 - Introduction to Language Models.ipynb:87-87]().
*   `device_map="cuda"`: Directs the library to load the model weights into GPU VRAM [chapter01/Chapter 1 - Introduction to Language Models.ipynb:83-83]().

### 2. Wrap: The Pipeline API

While models and tokenizers can be used directly, the `pipeline` API provides a high-level wrapper that orchestrates the flow of data.

```python
from transformers import pipeline

# Create a pipeline
generator = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    return_full_text=False,
    max_new_tokens=500,
    do_sample=False
)
```

**Pipeline Configuration:**
*   `"text-generation"`: Sets the task type [chapter01/Chapter 1 - Introduction to Language Models.ipynb:111-111]().
*   `max_new_tokens=500`: Limits the length of the response [chapter01/Chapter 1 - Introduction to Language Models.ipynb:115-115]().
*   `do_sample=False`: Disables random sampling, resulting in deterministic "greedy" decoding [chapter01/Chapter 1 - Introduction to Language Models.ipynb:116-116]().

### 3. Execute: Inference

The final step is passing a prompt (structured as a list of message dictionaries) to the generator.

```python
messages = [
    {"role": "user", "content": "Create a funny joke about chickens."}
]

output = generator(messages)
print(output[0]["generated_text"])
```

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:107-152]()

## System Architecture: Code to Logic Mapping

The following diagrams bridge the gap between high-level NLP concepts and the specific code entities used in the repository.

### Data Flow Mapping
This diagram shows how natural language moves through the code entities defined in the `transformers` library.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["'Create a joke...'"]
        Output["'Why did the...'"]
    end

    subgraph "Code Entity Space"
        direction TB
        Pipeline["pipeline('text-generation')"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModelForCausalLM.from_pretrained()"]
        
        Pipeline -- "calls" --> Tokenizer
        Pipeline -- "calls" --> Model
    end

    Input --> Pipeline
    Pipeline --> Output
    
    subgraph "Internal Processing"
        direction LR
        T1["Text"] --> T2["Tokens"] --> T3["IDs"]
        M1["IDs"] --> M2["Logits"] --> M3["Next Token ID"]
    end
    
    Tokenizer -. "manages" .-> T1
    Model -. "manages" .-> M1
```

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:78-117]()

### Component Interaction Table

| Logical Component | Implementation Entity | Purpose |
| :--- | :--- | :--- |
| **Loader** | `from_pretrained()` | Fetches weights and config from Hugging Face Hub [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-87]() |
| **Processor** | `AutoModelForCausalLM` | The neural network (Phi-3) that computes probabilities [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-86]() |
| **Translator** | `AutoTokenizer` | Maps strings to integer IDs and back [chapter01/Chapter 1 - Introduction to Language Models.ipynb:87-87]() |
| **Orchestrator** | `pipeline` | Manages the loop between Tokenizer and Model [chapter01/Chapter 1 - Introduction to Language Models.ipynb:110-117]() |

## Practical Considerations

### Hardware Requirements
Running these models locally or in the cloud requires GPU acceleration. In the provided notebooks, the **NVIDIA T4** GPU is the recommended baseline.
*   **Action**: Ensure `accelerate` is installed to handle model sharding and device placement [chapter01/Chapter 1 - Introduction to Language Models.ipynb:56-56]().
*   **Colab**: Set runtime to "T4 GPU" [chapter01/Chapter 1 - Introduction to Language Models.ipynb:43-44]().

### Model Selection: Phi-3
The examples utilize `microsoft/Phi-3-mini-4k-instruct`. 
*   **Mini**: Refers to the parameter count (approx 3.8B), making it suitable for consumer GPUs [chapter01/Chapter 1 - Introduction to Language Models.ipynb:82-82]().
*   **4k**: The context window size (maximum tokens the model can "see" at once) [chapter01/Chapter 1 - Introduction to Language Models.ipynb:82-82]().
*   **Instruct**: Indicates the model has been fine-tuned to follow user instructions rather than just completing text [chapter01/Chapter 1 - Introduction to Language Models.ipynb:82-82]().

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:40-88]()

---

# Page: Tokens and Embeddings

# Tokens and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb](chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb)
- [chapter02/README.md](chapter02/README.md)

</details>



This document provides a technical explanation of tokens and embeddings, which are fundamental components in the operation of Large Language Models (LLMs). We'll explore how text is converted into numerical representations that machines can process, examine different tokenization approaches (BPE, WordPiece, Unigram), and understand how embeddings capture semantic meaning in vector space.

For information about the general introduction to LLMs, see [Introduction to Language Models](3.1). For details on the internal architecture of transformer models that utilize these tokens and embeddings, see [Transformer Architecture](3.3).

## Tokenization

Tokenization is the process of converting raw text into discrete units (tokens) that a language model can process. Different tokenization approaches divide text in different ways, creating various trade-offs between vocabulary size, token length, and computational efficiency.

### Tokenization Process

```mermaid
flowchart LR
    Input["Raw Text"] --> Tokenizer["AutoTokenizer"]
    Tokenizer --> TokenIDs["input_ids"]
    TokenIDs --> Model["AutoModel"]
    
    subgraph TokenizationExamples["Tokenization Algorithms"]
        BPE["BPE (GPT/Phi-3)"]
        WP["WordPiece (BERT)"]
        SP["SentencePiece/Unigram (T5/Llama)"]
    end
    
    Tokenizer -.-> BPE
    Tokenizer -.-> WP
    Tokenizer -.-> SP
```

In the codebase, tokenization is performed using the `AutoTokenizer` class from Hugging Face's `transformers` library [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:274-283](). The basic pattern involves loading a pre-trained tokenizer and converting text into a sequence of integer IDs [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:327-328]().

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:274-283](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:327-328]()

### Tokenization Algorithms and Examples

The codebase demonstrates tokenization with various LLM tokenizers, showing how differently they segment the same text based on their underlying algorithm:

| Tokenizer | Algorithm | Special Tokens | Behavior Note |
|-----------|-----------|----------------|---------------|
| **BERT (uncased)** | WordPiece | `[CLS]`, `[SEP]` | Uses `##` for subword continuation [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:529-561]() |
| **GPT-2** | BPE | None | Space-prefixed tokens; no start/end tokens by default [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:738-739]() |
| **T5** | Unigram/SP | `</s>` | Uses `_` (underscore) to represent spaces [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:890-905]() |
| **Phi-3** | BPE | `<s>`, `<|end|>` | Modern BPE implementation for generative tasks [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1414-1415]() |

**Byte-Pair Encoding (BPE)**: Used by GPT models, it iteratively merges the most frequent pairs of characters or character sequences into a single new token [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:663-670]().
**WordPiece**: Used by BERT, it chooses merges that maximize the likelihood of the training data [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1126-1132]().
**Unigram**: Used by T5, it starts with a large vocabulary and removes tokens that increase the overall loss the least [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1286-1294]().

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:529-561](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:663-670](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:738-739](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:890-905](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1126-1132](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1286-1294](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1414-1415]()

## Token Embeddings

After tokenization, token IDs are converted to vector representations through an embedding layer. These embeddings capture semantic relationships between tokens in a high-dimensional space.

### From IDs to Contextual Vectors

```mermaid
flowchart TD
    subgraph InputSpace["Input Space"]
        Text["'Hello world'"]
    end

    subgraph TokenizerSpace["Tokenizer Space (AutoTokenizer)"]
        IDs["[15496, 995]"]
    end

    subgraph ModelSpace["Model Space (AutoModel)"]
        Lookup["Embedding Layer (Static)"]
        Blocks["Transformer Blocks (Attention)"]
        Contextual["Contextualized Embeddings"]
    end

    Text --> IDs
    IDs --> Lookup
    Lookup --> Blocks
    Blocks --> Contextual
```

In the codebase, embeddings are generated using transformer models like `microsoft/deberta-v3-xsmall` [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1645-1659](). The output tensor typically has the shape `[batch_size, sequence_length, embedding_dimension]` [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1683-1736]().

*   **Static Embeddings**: The initial lookup where each ID maps to a fixed vector.
*   **Contextualized Embeddings**: The final hidden states where a token's representation depends on its neighbors (e.g., "bank" in "river bank" vs "bank account") [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1424-1435]().

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1610-1622](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1645-1659](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1683-1736](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1424-1435]()

## Text Embeddings and Pooling

While token embeddings represent individual units, text embeddings create a single vector for entire sentences. This is achieved via **Pooling**.

### Pooling Strategies
1.  **CLS Pooling**: Using the vector of the special `[CLS]` token (common in BERT) [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1850-1855]().
2.  **Mean Pooling**: Averaging all token embeddings in the sequence [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1890-1900]().

The `SentenceTransformer` library automates this process [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2056-2062]():
```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-mpnet-base-v2')
vector = model.encode("Best movie ever!") 
```

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1850-1855](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1890-1900](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2056-2062]()

## Practical Application: Song Recommendation

The codebase demonstrates how embedding techniques like **Word2Vec** can be applied to non-textual sequential data, such as music playlists.

### Word2Vec for Sequential Recommendation

```mermaid
flowchart LR
    Playlists["List of Song IDs"] --> W2V["Word2Vec(vector_size=32)"]
    W2V --> SongVectors["wv (KeyedVectors)"]
    SongVectors --> Sim["most_similar()"]
    
    subgraph CodeEntities["Code Implementation"]
        Train["Word2Vec(playlists, window=20)"]
        Query["model.wv.most_similar('2172')"]
    end
```

By treating a playlist as a "sentence" and a song ID as a "word," the `gensim` Word2Vec model learns song embeddings based on co-occurrence [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2277-2283]().

1.  **Training**: `Word2Vec(playlists, vector_size=32, window=20, negative=50)` [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2328-2331]().
2.  **Inference**: Using `model.wv.most_similar()` to find songs with similar vector representations [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2359-2367]().

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2277-2283](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2328-2331](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:2359-2367]()

## Summary

Tokens and embeddings form the foundation of how LLMs interpret and process text:

1.  **Tokenization** converts text into discrete tokens (BPE, WordPiece, or Unigram).
2.  **Token Embeddings** represent tokens as dense vectors.
3.  **Contextual Embeddings** (Hidden States) capture the meaning of tokens within a specific sequence.
4.  **Pooling** transforms token-level sequences into fixed-length sentence embeddings.
5.  **Sequential Embeddings** (like Word2Vec) extend these concepts to recommendation systems.

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter03/Chapter 3 - Looking Inside LLMs.ipynb](chapter03/Chapter 3 - Looking Inside LLMs.ipynb)
- [chapter03/README.md](chapter03/README.md)

</details>



This page provides a technical documentation of the Transformer architecture that powers Large Language Models (LLMs). It explains the internal structure, components, and mechanisms that allow these models to process and represent information.

## Purpose and Scope

This document focuses on the internal architecture of transformer-based language models, specifically decoder-only transformers used for text generation. It covers the structure of transformer layers, attention mechanisms, hidden states, and the mechanics of next-token prediction. The examples in this document reference the **Phi-3** model implementation as demonstrated in the codebase [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:1-25]().

## High-Level Architecture Overview

Transformer-based LLMs consist of several stacked layers that process token embeddings to predict the next token in a sequence. The diagram below maps the conceptual components to the specific class attributes found in the `Phi3ForCausalLM` model [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:589-614]().

```mermaid
graph TD
    Input["Input Tokens"] --> Embed["model.embed_tokens: Embedding Layer"]
    Embed --> Dropout["model.embed_dropout: Dropout Layer"]
    Dropout --> Layers["model.layers: nn.ModuleList of Phi3DecoderLayer"]
    Layers --> Norm["model.norm: Phi3RMSNorm"]
    Norm --> LMHead["lm_head: Linear Output Layer"]
    LMHead --> Logits["Logits for Vocabulary Tokens"]
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:589-614]()

In the Phi-3 model, this architecture consists of:
- An embedding layer that maps tokens to vectors [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:591-592]().
- 32 transformer layers (`Phi3DecoderLayer`) that process the embeddings [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:593-594]().
- A final normalization layer (`Phi3RMSNorm`) [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:611-612]().
- A language modeling head (`lm_head`) that projects to vocabulary-sized logits [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:613-614]().

## Core Components

### Embedding Layer

The embedding layer converts token IDs into continuous vector representations. In Phi-3, this is handled by `model.embed_tokens`.

```mermaid
graph LR
    TokenIDs["Token IDs (LongTensor)"] --> Embedding["embed_tokens: Embedding(32064, 3072)"]
    Embedding --> Vectors["Hidden States: torch.Size([1, seq_len, 3072])"]
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:591-592](), [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:715-716]()

The Phi-3 model uses an embedding dimension (hidden size) of 3,072 and has a vocabulary size of 32,064 tokens [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:591-592]().

### Transformer Layer (`Phi3DecoderLayer`)

Each transformer layer in the stack contains several sub-components that process the hidden states. The data flow within a single layer is as follows:

```mermaid
graph TD
    Input["Layer Input (Hidden States)"] --> InputNorm["input_layernorm: Phi3RMSNorm"]
    InputNorm --> Attention["self_attn: Phi3Attention"]
    Attention --> ResidAttn["+ Residual Connection (Input)"]
    ResidAttn --> AttnDropout["resid_attn_dropout: Dropout"]
    AttnDropout --> PostAttnNorm["post_attention_layernorm: Phi3RMSNorm"]
    PostAttnNorm --> MLP["mlp: Phi3MLP"]
    MLP --> ResidMLP["+ Residual Connection (Post-Attn)"]
    ResidMLP --> MLPDropout["resid_mlp_dropout: Dropout"]
    MLPDropout --> Output["Layer Output (Hidden States)"]
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:594-609]()

Each layer follows a pre-normalization pattern where `Phi3RMSNorm` is applied before the attention and MLP blocks [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:594-609]().

### Attention Mechanism (`Phi3Attention`)

The self-attention mechanism allows the model to focus on different parts of the input sequence. It projects the hidden states into Query (Q), Key (K), and Value (V) representations.

```mermaid
graph TD
    Input["Input Hidden States"] --> QKVProj["qkv_proj: Linear(3072, 9216)"]
    QKVProj --> Split["Split into Q, K, V"]
    Split --> RotaryEmb["rotary_emb: Phi3RotaryEmbedding"]
    RotaryEmb --> AttnScores["Attention Scores: Softmax(QK^T / sqrt(d))"]
    AttnScores --> WeightedSum["Weighted Sum of V"]
    WeightedSum --> OProj["o_proj: Linear(3072, 3072)"]
    OProj --> Output["Attention Output"]
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:595-598]()

Phi-3 utilizes **Rotary Positional Embeddings (RoPE)** via the `rotary_emb` component to inject positional information into the Q and K vectors [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:598]().

### Feed-Forward Network (`Phi3MLP`)

The MLP block applies non-linear transformations to the hidden states. It uses a gated linear unit (GLU) structure with SiLU activation.

```mermaid
graph TD
    Input["MLP Input"] --> GateUpProj["gate_up_proj: Linear(3072, 16384)"]
    GateUpProj --> Split["Split into Gate and Up (8192 each)"]
    Split --> Gate["Gate Path"]
    Split --> Up["Up Path"]
    Gate --> Activation["activation_fn: SiLU"]
    Activation --> Multiply["Element-wise Multiplication"]
    Up --> Multiply
    Multiply --> DownProj["down_proj: Linear(8192, 3072)"]
    DownProj --> Output["MLP Output"]
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:600-603]()

The `gate_up_proj` expands the hidden dimension from 3,072 to 16,384 (which is split into two 8,192 paths), and `down_proj` compresses it back to 3,072 [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:600-603]().

## Text Generation Process

The generation of text is an iterative process where the model predicts the next token, appends it to the input, and repeats.

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "AutoTokenizer"
    participant M as "Phi3ForCausalLM"
    participant S as "Sampling (Argmax/Top-P)"
    
    U->>T: "The capital of France is"
    T->>M: input_ids: [1, 6]
    M->>M: Forward Pass (32 Layers)
    M->>S: Logits: [1, 6, 32064]
    S->>M: next_token_id: "Paris" (5643)
    M->>T: Append "Paris" to sequence
    T->>U: "The capital of France is Paris"
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:639-693]()

The notebook demonstrates that for a sequence of length 6, the model produces hidden states of shape `[1, 6, 3072]` and logits of shape `[1, 6, 32064]` [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:715-764]().

## Performance Optimization: KV Caching

Key-Value (KV) caching is a technique to speed up generation by storing the `K` and `V` tensors of previous tokens so they don't need to be recomputed for every new token generated.

```mermaid
graph TD
    subgraph "Iteration N"
        NewToken["New Token Hidden State"] --> NewQKV["Compute Q, K, V for New Token"]
        NewQKV --> GetCache["Retrieve K, V from PastKeyValues"]
        GetCache --> FullAttn["Compute Attention using Full Context"]
        NewQKV --> UpdateCache["Store New K, V in PastKeyValues"]
    end
```

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:773-866]()

In the codebase, using `use_cache=True` in the model's forward pass returns a `past_key_values` object [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:814-817](). The notebook shows that KV caching can reduce the time to generate 100 tokens from ~21.9 seconds to ~6.66 seconds [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:834-866]().

## Model Dimensions Summary

The following table summarizes the architectural dimensions of the Phi-3-mini model used in the examples:

| Parameter | Value | Code Reference |
|-----------|-------|----------------|
| `vocab_size` | 32,064 | [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:591]() |
| `hidden_size` | 3,072 | [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:592]() |
| `num_hidden_layers` | 32 | [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:594]() |
| `intermediate_size` | 8,192 (per path) | [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:603]() |
| `num_attention_heads` | 32 | [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:595]() |

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:589-614]()

---

# Page: Basic Applications

# Basic Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/Chapter 4 - Text Classification.ipynb](chapter04/Chapter 4 - Text Classification.ipynb)
- [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb](chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb)

</details>



## Purpose and Scope

This page provides an overview of fundamental applications of Large Language Models (LLMs) covered in the "Hands-On Large Language Models" book. These applications represent the foundation for implementing practical NLP solutions with LLMs. This section focuses on text classification (Chapter 4) and text clustering/topic modeling (Chapter 5). For more advanced applications like semantic search and multimodal LLMs, see [Advanced Applications](#6).

## Overview of Basic LLM Applications

```mermaid
flowchart TD
    subgraph "Basic Applications"
        TC["Text Classification (Chapter 4)"]
        TCTM["Text Clustering & Topic Modeling (Chapter 5)"]
    end
    
    subgraph "Text Classification Approaches"
        TC --> RM["Representation Models"]
        TC --> GM["Generative Models"]
    end
    
    subgraph "Representation Models"
        RM --> TSM["Task-specific Models"]
        RM --> EBC["Embedding-based Classification"]
    end
    
    subgraph "Embedding Methods"
        EBC --> SC["Supervised Classification"]
        EBC --> ZSC["Zero-shot Classification"]
    end
    
    subgraph "Generative Models"
        GM --> EDM["Encoder-decoder Models (T5)"]
        GM --> LLM["Large Language Models (ChatGPT)"]
    end
    
    subgraph "Text Clustering & Topic Modeling"
        TCTM --> CL["Clustering Methods"]
        TCTM --> TM["Topic Modeling Techniques"]
    end
```

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:9-10](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:9-10]()

## Text Classification

Text classification involves assigning predefined categories to text documents. The implementations in the codebase demonstrate various approaches using both representation and generative models on the `rotten_tomatoes` dataset for sentiment analysis [chapter04/Chapter 4 - Text Classification.ipynb:125-126]().

For detailed implementation details, see [Text Classification](#4.1).

### Classification Pipeline Overview

```mermaid
flowchart LR
    Input["Input Text"] --> Processed["Processed Text"]
    Processed --> RepPath["Representation Path"]
    Processed --> GenPath["Generation Path"]
    
    RepPath --> Embeddings["Text Embeddings"]
    Embeddings --> ClassifierA["LogisticRegression"]
    Embeddings --> Similarity["Cosine Similarity"]
    
    GenPath --> Prompt["Prompting"]
    Prompt --> LLMGen["Text Generation"]
    
    ClassifierA --> Labels["Class Labels"]
    Similarity --> Labels
    LLMGen --> Labels
```

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:121-126](), [chapter04/Chapter 4 - Text Classification.ipynb:559-562](), [chapter04/Chapter 4 - Text Classification.ipynb:659-664]()

### Classification with Representation Models

Representation models encode text into numerical vectors (embeddings) that capture semantic meaning. The codebase demonstrates several approaches:

#### Task-specific Models
The implementation uses a pre-trained RoBERTa model (`cardiffnlp/twitter-roberta-base-sentiment-latest`) specifically fine-tuned for sentiment analysis [chapter04/Chapter 4 - Text Classification.ipynb:220-224](). It leverages the `transformers.pipeline` API for inference [chapter04/Chapter 4 - Text Classification.ipynb:263-268]().

#### Embedding-based Classification
The codebase demonstrates two approaches using text embeddings:

1.  **Supervised Classification**: Convert text to embeddings using a `SentenceTransformer` (e.g., `all-mpnet-base-v2`) and train a `LogisticRegression` classifier on these vectors [chapter04/Chapter 4 - Text Classification.ipynb:431-435](), [chapter04/Chapter 4 - Text Classification.ipynb:559-562]().
2.  **Zero-shot Classification**: Create embeddings for both documents and label descriptions (e.g., "A negative review") and classify based on the highest cosine similarity [chapter04/Chapter 4 - Text Classification.ipynb:647-652](), [chapter04/Chapter 4 - Text Classification.ipynb:703-705]().

### Classification with Generative Models

Generative models treat classification as a text generation task:

*   **Encoder-decoder Models (T5)**: The `google/flan-t5-small` model generates classification labels directly from a prompt [chapter04/Chapter 4 - Text Classification.ipynb:744-752]().
*   **Large Language Models (ChatGPT)**: The `gpt-3.5-turbo-0125` model is used for classification through prompt engineering and the OpenAI API [chapter04/Chapter 4 - Text Classification.ipynb:902-906](), [chapter04/Chapter 4 - Text Classification.ipynb:916-933]().

## Text Clustering and Topic Modeling

Text clustering and topic modeling involve organizing documents into meaningful groups and identifying underlying themes in document collections. Chapter 5 demonstrates these techniques using ArXiv abstracts [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:97-103]().

For detailed implementation details, see [Text Clustering and Topic Modeling](#4.2).

### Clustering and Topic Modeling Pipeline

```mermaid
flowchart LR
    Docs["Abstracts/Titles"] --> EmbGen["SentenceTransformer\nthenlper/gte-small"]
    EmbGen --> DimRed["UMAP"]
    
    subgraph "Clustering & Modeling"
        DimRed --> KMeans["KMeans"]
        DimRed --> BERTopic["BERTopic"]
    end
    
    KMeans --> Clusters["Document Clusters"]
    BERTopic --> Topics["Topic Representations"]
```

Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:175-179](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:235-238](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:843-847]()

### Key Techniques Covered
*   **Clustering**: Using `KMeans` to group document embeddings and evaluating the optimal number of clusters via the Elbow method and Silhouette scores [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:235-238](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:295-305]().
*   **Topic Modeling**: Implementing traditional methods like Latent Dirichlet Allocation (LDA) and Non-Negative Matrix Factorization (NMF), as well as modern LLM-based approaches like `BERTopic` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:620-625](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:843-847]().

## Implementation Considerations

When implementing basic LLM applications, consider these factors:

1.  **Model Selection**: Representation models (e.g., RoBERTa, MPNet) are efficient for classification, while generative models (e.g., T5, GPT) offer flexibility through prompting.
2.  **Resource Requirements**: Local models like `all-mpnet-base-v2` or `flan-t5-small` provide high performance with lower compute costs compared to large-scale APIs.
3.  **Dimensionality**: Clustering high-dimensional embeddings often requires dimensionality reduction techniques like UMAP for better performance [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:491-496]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:431-435](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:175-179](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:491-496]()

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/Chapter 4 - Text Classification.ipynb](chapter04/Chapter 4 - Text Classification.ipynb)
- [chapter04/README.md](chapter04/README.md)

</details>



## Purpose and Overview

This document explains how to use language models for text classification tasks, which involves categorizing text documents into predefined classes. We cover multiple classification approaches using both representation models (like BERT, RoBERTa) and generative models (like T5, ChatGPT).

The examples in this section leverage the `rotten_tomatoes` dataset [chapter04/Chapter 4 - Text Classification.ipynb:125-126](), a collection of movie reviews labeled as either positive (1) or negative (0) sentiment [chapter04/Chapter 4 - Text Classification.ipynb:153-156]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:60-126]()

## Classification Approaches

Text classification with language models can be approached in two primary ways:

```mermaid
flowchart TD
    A["Text Classification Approaches"] --> B["Representation Models"]
    A --> C["Generative Models"]
    
    B --> D["Task-specific Models"]
    B --> E["Embedding + Classifier"]
    B --> F["Zero-shot Classification"]
    
    C --> G["Encoder-Decoder Models"]
    C --> H["Large Language Models"]
    
    D --> D1["RoBERTa Sentiment"]
    E --> E1["SentenceTransformer + LogisticRegression"]
    F --> F1["Embedding Similarity"]
    G --> G1["FLAN-T5"]
    H --> H1["ChatGPT"]
```

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:173-1072]()

## Classification with Representation Models

Representation models transform text into vector representations (embeddings) that capture semantic meaning, which can then be used for classification through various methods.

### Task-Specific Models

Task-specific models are pre-trained transformer models that have been fine-tuned specifically for classification tasks. The example uses the `cardiffnlp/twitter-roberta-base-sentiment-latest` model [chapter04/Chapter 4 - Text Classification.ipynb:222-223]().

**Data Flow: Task-Specific Pipeline**
```mermaid
flowchart LR
    A["Input Text"] --> B["transformers.pipeline"]
    B -- "model='cardiffnlp/...'" --> C["Classification Head"]
    C --> D["Prediction Scores"]
    D --> E["Label Assignment\n(Negative/Positive)"]
```

Implementation using the Hugging Face `pipeline` [chapter04/Chapter 4 - Text Classification.ipynb:221-227]():

```python
pipe = pipeline(
    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
    tokenizer="cardiffnlp/twitter-roberta-base-sentiment-latest",
    return_all_scores=True,
    device="cuda:0"
)
```

The model outputs prediction scores for multiple classes (negative, neutral, positive). For binary classification, we compare the negative and positive scores to determine the final label [chapter04/Chapter 4 - Text Classification.ipynb:284-294](). This approach achieved an accuracy of 0.80 on the test set [chapter04/Chapter 4 - Text Classification.ipynb:335-335]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:220-335]()

### Supervised Classification with Embeddings

This approach separates the embedding generation from the classification task. First, text is converted to embeddings using a general-purpose model, then these embeddings are fed into a traditional classifier like `LogisticRegression` [chapter04/Chapter 4 - Text Classification.ipynb:518-519]().

**System Architecture: Embedding Classifier**
```mermaid
flowchart LR
    subgraph "Representation Space"
    A["Input Text"] --> B["SentenceTransformer.encode"]
    B -- "model='all-mpnet-base-v2'" --> C["768-dim Vector"]
    end
    
    subgraph "Code Entity Space"
    C --> D["sklearn.linear_model.LogisticRegression"]
    D -- "clf.predict()" --> E["y_pred (0/1)"]
    end
```

Implementation [chapter04/Chapter 4 - Text Classification.ipynb:359-522]():

```python
# Generate embeddings
model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
train_embeddings = model.encode(data["train"]["text"])
test_embeddings = model.encode(data["test"]["text"])

# Train classifier
clf = LogisticRegression(random_state=42)
clf.fit(train_embeddings, data["train"]["label"])

# Predict
y_pred = clf.predict(test_embeddings)
```

This approach achieved an accuracy of 0.85 on the test set [chapter04/Chapter 4 - Text Classification.ipynb:562-562]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:356-562]()

### Zero-Shot Classification

Zero-shot classification eliminates the need for a trained classifier by directly comparing text embeddings with label embeddings using `cosine_similarity` [chapter04/Chapter 4 - Text Classification.ipynb:681-681]().

```mermaid
flowchart LR
    A["Input Text"] --> B["SentenceTransformer"]
    B --> C["Text Embedding"]
    
    D["Label Descriptions\n('A negative review', 'A positive review')"] --> E["SentenceTransformer"]
    E --> F["Label Embeddings"]
    
    C & F --> G["sklearn.metrics.pairwise.cosine_similarity"]
    G --> H["np.argmax"]
    H --> I["Most Similar Label"]
```

Implementation [chapter04/Chapter 4 - Text Classification.ipynb:677-685]():

```python
# Create embeddings for labels
label_embeddings = model.encode(["A negative review", "A positive review"])

# Find best matching label through similarity
sim_matrix = cosine_similarity(test_embeddings, label_embeddings)
y_pred = np.argmax(sim_matrix, axis=1)
```

This zero-shot approach achieved an accuracy of 0.78 on the test set [chapter04/Chapter 4 - Text Classification.ipynb:705-705]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:637-705]()

## Classification with Generative Models

Generative models approach classification by generating text output in response to a prompted input.

### Encoder-Decoder Models

Encoder-decoder models like `google/flan-t5-small` [chapter04/Chapter 4 - Text Classification.ipynb:740-740]() can be used by framing classification as a text-to-text problem.

```mermaid
flowchart LR
    A["Prompt + Input Text"] --> B["transformers.pipeline\n('text2text-generation')"]
    B -- "google/flan-t5-small" --> C["Generated Text\n('positive'/'negative')"]
    C --> D["Mapping Function"]
    D --> E["Label (0/1)"]
```

Implementation [chapter04/Chapter 4 - Text Classification.ipynb:738-844]():

```python
# Create prompt
prompt = "Is the following sentence positive or negative? "
data = data.map(lambda example: {"t5": prompt + example['text']})

# Run inference
pipe = pipeline("text2text-generation", model="google/flan-t5-small", device="cuda:0")
for output in pipe(KeyDataset(data["test"], "t5")):
    text = output[0]["generated_text"]
    y_pred.append(0 if text == "negative" else 1)
```

This approach achieved an accuracy of 0.84 on the test set [chapter04/Chapter 4 - Text Classification.ipynb:883-883]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:736-883]()

### Large Language Models (ChatGPT)

LLMs like `gpt-3.5-turbo-0125` [chapter04/Chapter 4 - Text Classification.ipynb:921-921]() use prompt engineering to return specific class tokens.

**Code Entity Space: LLM Inference**
```mermaid
flowchart TD
    A["openai.OpenAI()"] --> B["client.chat.completions.create"]
    B -- "model='gpt-3.5-turbo-0125'" --> C["chat_completion.choices[0].message.content"]
    C --> D["int() parsing"]
```

Implementation with a strict prompt [chapter04/Chapter 4 - Text Classification.ipynb:910-928]():

```python
def chatgpt_generation(prompt, document, model="gpt-3.5-turbo-0125"):
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": prompt.replace("[DOCUMENT]", document)}
    ]
    chat_completion = client.chat.completions.create(messages=messages, model=model, temperature=0)
    return chat_completion.choices[0].message.content
```

This approach achieved the highest accuracy at 0.91 on the test set [chapter04/Chapter 4 - Text Classification.ipynb:1071-1071]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:891-1071]()

## Comparative Analysis

| Approach | Model | Accuracy | Implementation Complexity |
|----------|-------|----------|--------------------------|
| Task-specific | RoBERTa | 0.80 | Low (pipeline API) |
| Supervised w/ Embeddings | MPNet + LogReg | 0.85 | Medium |
| Zero-shot | MPNet + Similarity | 0.78 | Low |
| Encoder-Decoder | FLAN-T5 | 0.84 | Medium |
| Large Language Model | ChatGPT | 0.91 | Low (API calls) |

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:335](), [chapter04/Chapter 4 - Text Classification.ipynb:562](), [chapter04/Chapter 4 - Text Classification.ipynb:705](), [chapter04/Chapter 4 - Text Classification.ipynb:883](), [chapter04/Chapter 4 - Text Classification.ipynb:1071]()

---

# Page: Text Clustering and Topic Modeling

# Text Clustering and Topic Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb](chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb)
- [chapter05/README.md](chapter05/README.md)

</details>



## Purpose and Scope

This page demonstrates techniques for clustering text and modeling topics using language models. It covers the transition from traditional bag-of-words methods to modern embedding-based approaches. The documentation focuses on the implementation of document embeddings, dimensionality reduction, clustering algorithms (K-Means, HDBSCAN), and topic extraction using TF-IDF, LDA, NMF, and the BERTopic framework.

## Conceptual Overview

The core workflow involves transforming unstructured text into a structured vector space where geometric proximity represents semantic similarity.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    Docs["Abstracts/Titles"]
    end

    subgraph "Vector Space"
    Embedder["SentenceTransformer"]
    Vectors["Dense Embeddings"]
    end

    subgraph "Cluster Space"
    KMeans["KMeans/HDBSCAN"]
    Topics["Topic Keywords"]
    end

    Docs --> Embedder
    Embedder --> Vectors
    Vectors --> KMeans
    KMeans --> Topics
```

Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:9-19]()

## The Clustering Pipeline

The codebase implements a multi-stage pipeline to process ArXiv NLP abstracts [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:97-104]().

### 1. Document Embedding
The pipeline uses `SentenceTransformer` to generate dense vector representations. Specifically, the `thenlper/gte-small` model is used to encode document abstracts into 384-dimensional vectors [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:175-180]().

### 2. Traditional Topic Modeling (LDA & NMF)
Before using deep learning embeddings, the notebook demonstrates matrix factorization techniques using `scikit-learn`.

| Technique | Implementation Class | Logic |
| :--- | :--- | :--- |
| **LDA** | `LatentDirichletAllocation` | Probabilistic model based on Dirichlet distributions [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:416-424](). |
| **NMF** | `NMF` | Non-negative Matrix Factorization for linear dimensionality reduction [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:455-462](). |

### 3. K-Means Clustering and Evaluation
To determine the optimal number of clusters ($K$), the codebase implements evaluation metrics:
*   **Inertia (Elbow Method):** Measures the sum of squared distances of samples to their closest cluster center [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:217-233]().
*   **Silhouette Coefficient:** Measures how similar an object is to its own cluster compared to other clusters [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:244-257]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    Model["SentenceTransformer('thenlper/gte-small')"]
    KM["KMeans(n_clusters=k)"]
    Metrics["silhouette_score / inertia_"]
    end

    subgraph "Data Flow"
    Text["abstracts"] -- "encode()" --> Vecs["embeddings"]
    Vecs -- "fit()" --> KM
    KM -- "calculate" --> Metrics
    end
```
Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:178-257]()

## BERTopic Framework

The repository highlights **BERTopic**, a modular topic modeling technique that leverages transformers and c-TF-IDF (class-based TF-IDF) to create dense clusters and easily interpretable topics [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:541-550]().

### BERTopic Architecture
The framework consists of several sub-components that can be swapped independently:

1.  **Embeddings:** `SentenceTransformer` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:568-570]().
2.  **Dimensionality Reduction:** `UMAP` is used to reduce high-dimensional embeddings while preserving local structure [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:573-575]().
3.  **Clustering:** `HDBSCAN` identifies clusters of varying densities [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:578-580]().
4.  **Tokenization:** `CountVectorizer` handles word frequency [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:583-585]().
5.  **Weighting:** `ClassTfidfTransformer` extracts keywords per cluster [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:588-590]().

```mermaid
flowchart TD
    subgraph "BERTopic Pipeline"
    A["Embeddings (GTE)"] --> B["UMAP"]
    B --> C["HDBSCAN"]
    C --> D["Vectorization (CountVectorizer)"]
    D --> E["c-TF-IDF Weighting"]
    end
    
    E --> F["Topic Representations"]
    E --> G["Visualizations (pyLDAvis/DataMapPlot)"]
```
Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:565-605]()

## Visualization and Interpretation

The implementation provides several methods for interpreting the results:

*   **Intertopic Distance Map:** Visualizes topics in a 2D space to see how they relate to one another [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:631-633]().
*   **Barcharts:** Displays the most frequent and important words per topic based on c-TF-IDF scores [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:641-643]().
*   **Hierarchical Clustering:** Visualizes the merging of topics into a dendrogram [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:651-653]().
*   **DataMapPlot:** Creates static, publication-quality maps of the document clusters [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:700-713]().

### LLM-Based Labeling
A significant advancement demonstrated is using LLMs (like GPT-3.5 or Claude) to generate human-readable labels for topics discovered by BERTopic. This is implemented via `bertopic.representation.OpenAI` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:740-760]().

Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:631-760]()

## Advanced Topic Modeling Variants

The codebase explores specialized modeling scenarios:

| Variant | Purpose | Key Function/Class |
| :--- | :--- | :--- |
| **Hierarchical Topic Modeling** | Reducing the number of topics by merging similar ones. | `topic_model.reduce_topics()` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:673-675]() |
| **Dynamic Topic Modeling** | Tracking how topics change over time (e.g., ArXiv years). | `topic_model.topics_over_time()` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:843-855]() |
| **Multimodal Topic Modeling** | Clustering documents based on both text and images. | `VisualInheritance` (Conceptual) [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:875-885]() |
| **Zero-Shot Topic Modeling** | Assigning documents to predefined topics without training. | `topic_model.set_topic_labels()` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:800-815]() |

Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:673-885]()

---

# Page: Generation Techniques

# Generation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/Chapter 6 - Prompt Engineering.ipynb](chapter06/Chapter 6 - Prompt Engineering.ipynb)
- [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb](chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the various techniques used for text generation with Large Language Models (LLMs) in the Hands-On Large Language Models codebase. Generation techniques encompass the methods, strategies, and parameters used to control how LLMs produce text output from given inputs. This page serves as a high-level introduction to generation approaches, while more detailed implementations are covered in the child pages [Prompt Engineering](#5.1) and [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:9-10](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:9-10]()

## Generation Pipeline Overview

Text generation with LLMs follows a structured pipeline that transforms user input into model output. The generation process requires attention to several key components that affect the quality, relevance, and style of the generated text.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["User Input"] --> Tokenization["AutoTokenizer"]
        Tokenization --> PromptTemplate["apply_chat_template()"]
    end
    
    subgraph "Generation Parameters"
        Temperature["temperature"]
        TopP["top_p"]
        MaxTokens["max_new_tokens"]
    end
    
    subgraph "Model Inference"
        PromptTemplate --> ModelProcessing["AutoModelForCausalLM"]
        Temperature --> ModelProcessing
        TopP --> ModelProcessing
        MaxTokens --> ModelProcessing
        ModelProcessing --> TokenGeneration["pipeline('text-generation')"]
        TokenGeneration --> Output["Generated Text"]
    end
    
    subgraph "Advanced Techniques"
        CoT["Chain-of-Thought"]
        LangChain["LangChain Chains"]
        CoT --> ModelProcessing
        LangChain --> TokenGeneration
    end
```

The generation pipeline involves several stages:

1.  **Input Processing**: Converting user input to model-ready format using `AutoTokenizer` [chapter06/Chapter 6 - Prompt Engineering.ipynb:147-147]().
2.  **Generation Parameters**: Setting controls that influence text generation behavior like `do_sample` and `max_new_tokens` [chapter06/Chapter 6 - Prompt Engineering.ipynb:155-156]().
3.  **Model Inference**: Running the input through the model using `pipeline` or `llm.invoke()` [chapter06/Chapter 6 - Prompt Engineering.ipynb:150-157](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:133-133]().
4.  **Advanced Techniques**: Applying specialized methods to improve generation quality, such as using `PromptTemplate` and `LlamaCpp` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:83-93](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]().

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:137-158](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:83-93]()

## Key Generation Parameters

Generation parameters provide fine-grained control over how models generate text. These parameters affect aspects like creativity, coherence, and predictability of the output.

| Parameter | Description | Code Parameter | Effect |
| :--- | :--- | :--- | :--- |
| Temperature | Controls randomness | `temperature=` | Higher values (e.g., 1.0) produce more creative responses; lower values produce more deterministic responses |
| Top-p (nucleus sampling) | Filters low-probability tokens | `top_p=` | Lower values reduce randomness by selecting from only the highest probability tokens |
| Max tokens | Limits output length | `max_new_tokens=` | Sets the maximum number of tokens to generate |
| Sampling | Enables token sampling | `do_sample=` | When `True`, enables probabilistic sampling; when `False`, uses greedy decoding |

In the codebase, these parameters are used with `pipeline` as shown below:

```python
pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    return_full_text=False,
    max_new_tokens=500,
    do_sample=False,
)
```

For details on how these parameters influence decoding strategies, see [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:149-157](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:274-278](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:309-313]()

## Prompt Construction Techniques

Prompts are the instructions given to LLMs that guide the generation process. Effective prompt construction is essential for obtaining desired outputs.

```mermaid
flowchart TD
    subgraph "PromptComponents"
        Persona["Persona Definition"]
        Instruction["Clear Instructions"]
        Context["Contextual Information"]
        DataFormat["Output Format Specification"]
        Data["Input Data"]
    end
    
    subgraph "Pipeline"
        Persona & Instruction & Context & DataFormat & Data --> FullPrompt["PromptTemplate"]
        FullPrompt --> Invoke["llm.invoke() / basic_chain.invoke()"]
        Invoke --> Output["Generated Text"]
    end
    
    subgraph "PromptTypes"
        ZeroShot["Zero-Shot"]
        FewShot["Few-Shot"]
        CoT["Chain-of-Thought"]
        
        ZeroShot & FewShot & CoT --> PromptTechniques["Prompt Engineering Strategies"]
        PromptTechniques --> FullPrompt
    end
```

The codebase demonstrates various prompt construction techniques:

1.  **Simple Prompts**: Basic single-instruction prompts passed via `messages` [chapter06/Chapter 6 - Prompt Engineering.ipynb:197-204]().
2.  **Complex Structured Prompts**: Combining persona, context, and formatting instructions [chapter06/Chapter 6 - Prompt Engineering.ipynb:380-391]().
3.  **In-Context Learning**: Providing examples (One-shot/Few-shot) to guide the model [chapter06/Chapter 6 - Prompt Engineering.ipynb:538-552]().
4.  **Prompt Templates**: Using `langchain.PromptTemplate` to create reusable structures with variables like `{input_prompt}` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]().

For details on crafting effective prompts, see [Prompt Engineering](#5.1).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:197-204](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:538-552](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]()

## Reasoning and Tool-Augmented Generation

Beyond simple text generation, LLMs can be guided through complex reasoning tasks or augmented with external tools.

*   **Reasoning Techniques**: Methods like **Chain-of-Thought (CoT)** encourage the model to generate intermediate steps before reaching a final answer [chapter06/Chapter 6 - Prompt Engineering.ipynb:783-792]().
*   **Chains**: Using LangChain to link prompts and models together (`basic_chain = prompt | llm`) [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:173-173]().
*   **Agents and Tools**: Augmenting LLMs with capabilities like search (e.g., `DuckDuckGoSearchRun`) to access real-time information [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:50-50]().

For details on agents and tool integration, see [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:783-792](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:173-173]()

## Relationship to Other Components

Generation techniques form a bridge between the foundational model capabilities and practical applications.

```mermaid
flowchart TD
    subgraph "Foundational Models"
        Phi3["Phi-3-mini"]
        LlamaCpp["LlamaCpp (GGUF)"]
    end
    
    subgraph "Generation Techniques"
        PE["Prompt Engineering\n(Zero-shot, Few-shot)"]
        ATG["Advanced Generation\n(Chains, Memory, Agents)"]
    end
    
    subgraph "Applications"
        RAG["RAG Pipelines"]
        Agents["Tool-Augmented Agents"]
    end
    
    Phi3 --> PE
    LlamaCpp --> ATG
    PE --> RAG
    ATG --> Agents
```

Generation techniques build upon model fundamentals (covered in [Foundational Concepts](#3)) and enable various applications (covered in [Basic Applications](#4) and [Advanced Applications](#6)).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:141-146](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:86-93]()

## Summary

Generation techniques represent the interface between a raw language model and a functional AI system. They encompass:

1.  **Decoding Controls**: Managing how the model selects tokens via `temperature`, `top_p`, and `do_sample`.
2.  **Prompt Engineering**: Structuring instructions to maximize model performance.
3.  **Advanced Tooling**: Using frameworks like LangChain to manage state, memory, and external tool access.

For detailed strategies on guiding model output, refer to [Prompt Engineering](#5.1). For information on complex chains and agents, refer to [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:1-25](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:1-25]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/Chapter 6 - Prompt Engineering.ipynb](chapter06/Chapter 6 - Prompt Engineering.ipynb)
- [chapter06/README.md](chapter06/README.md)

</details>



## Purpose and Scope

This document covers prompt engineering techniques used to effectively interact with Large Language Models (LLMs). Prompt engineering is the practice of designing inputs that generate optimal outputs from language models. The techniques range from basic prompting to advanced methods for enhancing reasoning and ensuring consistent output formats.

For information about more advanced generative techniques beyond prompting, see [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:1-25]()

## Prompt Engineering Workflow

The diagram below illustrates the process of prompt engineering, from user intent to model output, mapping natural language concepts to the `transformers` `pipeline` implementation.

### Natural Language to Code Mapping: Pipeline Execution

```mermaid
flowchart LR
    UserIntent["User Intent"] --> PromptDesign["Prompt Design"]
    PromptDesign --> ModelInput["Model Input (List of Dicts)"]
    ModelInput --> PipeCall["pipe(messages)"]
    PipeCall --> ModelProcessing["AutoModelForCausalLM"]
    ModelProcessing --> Output["Generated Output"]
    
    subgraph "Prompt Engineering"
        PromptDesign
        components["Components:
        - Instruction
        - Context
        - Examples
        - Format Guidelines"]
        
        PromptDesign --- components
    end

    subgraph "Code Entity Space"
        PipeCall
        ModelProcessing
    end
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:60-157](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:137-157]()

## Basic Components of a Prompt

An effective prompt typically contains several key components:

```mermaid
flowchart TD
    Prompt["Complete Prompt"] --> Instruction["Instruction"]
    Prompt --> Context["Context"]
    Prompt --> Examples["Examples"]
    Prompt --> Format["Format Guidelines"]
    
    Instruction --> InstructionExample["'Create a funny joke about chickens.'"]
    Context --> ContextExample["'You are a professional comedian.'"]
    Examples --> ExamplesExample["Previous input/output pairs"]
    Format --> FormatExample["'Answer in exactly two sentences.'"]
```

In the codebase, prompts are constructed as message arrays with role-content pairs for chat-based models like `Phi-3-mini-4k-instruct`:

```python
messages = [
    {"role": "user", "content": "Create a funny joke about chickens."}
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:137-147](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:195-206](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:237-243]()

## Advanced Prompt Engineering Techniques

### Complex Prompts

Complex prompts combine multiple components to create more effective instructions for the model:

```mermaid
flowchart TD
    ComplexPrompt["Complex Prompt"] --> Persona["Persona"]
    ComplexPrompt --> Instruction["Instruction"]
    ComplexPrompt --> Context["Context"]
    ComplexPrompt --> DataFormat["Data Format"]
    ComplexPrompt --> Audience["Audience"]
    ComplexPrompt --> Tone["Tone"]
    ComplexPrompt --> Data["Input Data"]
```

The codebase demonstrates building complex prompts by combining multiple components into a single query string:

```python
# Prompt components
persona = "You are an expert in Large Language models..."
instruction = "Summarize the key findings of the paper provided..."
context = "Your summary should extract the most crucial points..."
data_format = "Create a bullet-point summary..."
audience = "The summary is designed for busy researchers..."
tone = "The tone should be professional and clear..."
data = f"Text to summarize: {text}"

# The full prompt
query = persona + instruction + context + data_format + audience + tone + data
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:359-391](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:432-436]()

### In-Context Learning: Providing Examples

In-context learning involves providing examples within the prompt to guide the model's behavior without weight updates:

```mermaid
flowchart LR
    Input["Input Query"] --> PromptTemplate["Prompt Template"]
    Examples["Example Input/Output Pairs"] --> PromptTemplate
    PromptTemplate --> FormattedPrompt["Formatted Prompt"]
    FormattedPrompt --> Model["Language Model"]
    Model --> Response["Generated Response"]

    subgraph "In-Context Learning"
        Examples
        FormattedPrompt
    end
```

The codebase demonstrates one-shot learning with a made-up word example:

```python
one_shot_prompt = [
    {
        "role": "user",
        "content": "A 'Gigamuru' is a type of Japanese musical instrument. An example of a sentence that uses the word Gigamuru is:"
    },
    {
        "role": "assistant",
        "content": "I have a Gigamuru that my uncle gave me as a gift. I love to play it at home."
    },
    {
        "role": "user", 
        "content": "To 'screeg' something is to swing a sword at it. An example of a sentence that uses the word screeg is:"
    }
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:520-553](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:582-589]()

### Chain Prompting: Breaking Down Problems

Chain prompting involves breaking complex tasks into smaller steps, where each step's output becomes input for the next step:

```mermaid
flowchart LR
    Prompt1["Initial Prompt"] --> Model1["LLM Call 1"]
    Model1 --> Output1["Intermediate Output"]
    Output1 --> Prompt2["Follow-up Prompt"]
    Prompt2 --> Model2["LLM Call 2"]
    Model2 --> FinalOutput["Final Output"]
```

The codebase demonstrates this by first generating a product name and slogan, then using that output to create a sales pitch:

```python
# First prompt to create name and slogan
product_prompt = [
    {"role": "user", "content": "Create a name and slogan for a chatbot that leverages LLMs."}
]
outputs = pipe(product_prompt)
product_description = outputs[0]["generated_text"]

# Second prompt using the output from the first
sales_prompt = [
    {"role": "user", "content": f"Generate a very short sales pitch for the following product: '{product_description}'"}
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:632-677]()

## Reasoning Techniques

### Chain-of-Thought Prompting

Chain-of-Thought (CoT) prompting encourages models to break down reasoning into explicit steps:

```mermaid
flowchart TD
    Problem["Problem Statement"] --> CoTPrompt["Chain-of-Thought Prompt"]
    CoTPrompt --> Model["Language Model"]
    Model --> ReasoningSteps["Reasoning Steps"]
    ReasoningSteps --> Answer["Final Answer"]
    
    subgraph "Reasoning Process"
        ReasoningSteps
        Step1["Step 1: Understanding"]
        Step2["Step 2: Analysis"]
        Step3["Step 3: Calculation"]
        Step4["Step 4: Conclusion"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
    end
```

The codebase demonstrates this with a math word problem:

```python
# Answering with chain-of-thought
cot_prompt = [
    {"role": "user", "content": "Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?"},
    {"role": "assistant", "content": "Roger started with 5 balls. 2 cans of 3 tennis balls each is 6 tennis balls. 5 + 6 = 11. The answer is 11."},
    {"role": "user", "content": "The cafeteria had 23 apples. If they used 20 to make lunch and bought 6 more, how many apples do they have?"}
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:783-792]()

### Zero-shot Chain-of-Thought

Zero-shot Chain-of-Thought adds simple phrases like "Let's think step-by-step" to encourage reasoning without explicit examples:

```python
# Zero-shot Chain-of-Thought
zeroshot_cot_prompt = [
    {"role": "user", "content": "The cafeteria had 23 apples. If they used 20 to make lunch and bought 6 more, how many apples do they have? Let's think step-by-step."}
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:838-845]()

### Tree-of-Thought

Tree-of-Thought expands on CoT by exploring multiple reasoning paths simultaneously:

```mermaid
flowchart TD
    Problem["Problem Statement"] --> TotPrompt["Tree-of-Thought Prompt"]
    TotPrompt --> Model["Language Model"]
    Model --> ExpertsReasoning["Multiple Expert Reasoners"]
    ExpertsReasoning --> Consensus["Consensus"]
    Consensus --> FinalAnswer["Final Answer"]
    
    subgraph "Expert Reasoning"
        ExpertsReasoning
        Expert1["Expert 1 Path"] 
        Expert2["Expert 2 Path"]
        Expert3["Expert 3 Path"]
        
        Expert1 --- Step11["Step 1.1"]
        Expert1 --- Step12["Step 1.2"]
        Expert2 --- Step21["Step 2.1"]
        Expert2 --- Step22["Step 2.2"]
        Expert3 --- Step31["Step 3.1"]
        Expert3 --- Step32["Step 3.2"]
    end
```

The codebase implements this by prompting the model to simulate multiple experts solving a problem:

```python
# Tree-of-Thought prompt
zeroshot_tot_prompt = [
    {"role": "user", "content": "Imagine three different experts are answering this question. All experts will write down 1 step of their thinking, then share it with the group..."}
]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:865-891](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:915-918]()

## Output Verification and Control

### Format Control Through Examples

Providing output format examples helps ensure consistent, well-structured responses:

```python
# Format control using examples
one_shot_template = """Create a short character profile for an RPG game. Make sure to only use this format:

{
  "description": "A SHORT DESCRIPTION",
  "name": "THE CHARACTER'S NAME",
  "armor": "ONE PIECE OF ARMOR",
  "weapon": "ONE OR MORE WEAPONS"
}
"""
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:1062-1077]()

### Grammar-Constrained Generation

For structured outputs like JSON, the codebase demonstrates using grammar constraints (via `llama-cpp-python`) to ensure valid output formats.

### Natural Language to Code Mapping: Constrained Generation

```mermaid
flowchart LR
    Prompt["User Prompt"] --> LLM_Create["Llama.create_chat_completion"]
    JSONSchema["JSON Schema Definition"] --> LLM_Create
    LLM_Create --> ResponseFormat["response_format={'type': 'json_object'}"]
    ResponseFormat --> ValidOutput["Valid JSON Output"]
    
    subgraph "Llama-CPP Internals"
        ConstraintSystem["Constraint System"]
        TokenFiltering["Token Filtering"]
        ConstraintSystem --> TokenFiltering
    end
    
    LLM_Create --- ConstraintSystem
```

The implementation uses the `response_format` parameter in `Llama.create_chat_completion`:

```python
# Generate output with JSON constraint
output = llm.create_chat_completion(
    messages=[
        {"role": "user", "content": "Create a warrior for an RPG in JSON format."},
    ],
    response_format={"type": "json_object"},
    temperature=0,
)['choices'][0]['message']["content"]
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:1156-1169](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:1192-1260]()

## Temperature and Sampling Parameters

The codebase demonstrates controlling output variation using sampling parameters within the `pipeline`:

```python
# Using high temperature for more creative outputs
output = pipe(messages, do_sample=True, temperature=1)

# Using top_p sampling
output = pipe(messages, do_sample=True, top_p=1)
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:274-313]()

## Model Loading and Pipeline Setup

The codebase uses the Hugging Face `transformers` library to load models and create text generation pipelines:

```python
# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(
    "microsoft/Phi-3-mini-4k-instruct",
    device_map="cuda",
    torch_dtype="auto",
    trust_remote_code=False,
)
tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")

# Create a pipeline
pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    return_full_text=False,
    max_new_tokens=500,
    do_sample=False,
)
```

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:137-157]()

---

# Page: Advanced Text Generation

# Advanced Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb](chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb)
- [chapter07/README.md](chapter07/README.md)

</details>



## Purpose and Scope

This document covers advanced techniques for text generation with Large Language Models (LLMs) that go beyond basic prompt engineering. It focuses on structured approaches to complex text generation tasks through the implementation of decoding strategies, LangChain chains, memory systems, and tool-augmented agents. For basic prompt engineering techniques, see [Prompt Engineering](5.1).

## Overview of Advanced Generation Techniques

Advanced text generation extends the capabilities of LLMs by orchestrating them in more sophisticated ways. Rather than treating them as standalone systems responding to individual prompts, these techniques create workflows where outputs and context are managed systematically.

```mermaid
flowchart TD
    subgraph "Foundation"
        Prompt["Prompt Engineering"] --> |builds on| Advanced["Advanced Text Generation"]
    end
    
    subgraph "Components"
        Advanced --> Chains["Chains"]
        Advanced --> Memory["Memory Systems"]
        Advanced --> Agents["Agents"]
    end
    
    subgraph "Applications"
        Chains --> Pipelines["Multi-step Generation Pipelines"]
        Memory --> Conversations["Context-aware Conversations"]
        Agents --> ToolUse["Tool-augmented Generation"]
    end
```

Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:60-136]()

## LLM Loading and Initialization

The codebase utilizes `LlamaCpp` to load quantized models (GGUF format) for efficient local execution. The `Phi-3-mini-4k-instruct-fp16.gguf` model is used as the primary engine for generation tasks.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_path` | "Phi-3-mini-4k-instruct-fp16.gguf" | Path to the GGUF model file |
| `n_gpu_layers` | -1 | Offloads all layers to GPU for maximum performance |
| `max_tokens` | 500 | Limits the length of the generated sequence |
| `n_ctx` | 2048 | Sets the context window size |

Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:69-93]()

## Chains

Chains connect multiple LLM operations together, allowing the output of one operation to feed into the input of another. This enables the creation of complex generation pipelines where each step can be specialized for a particular task.

### Basic Chain Structure

A basic chain consists of a `PromptTemplate` and an LLM. The template formats inputs before they are sent to the model.

```mermaid
flowchart LR
    Input["User Input"] --> PromptTemplate["langchain.PromptTemplate"]
    PromptTemplate --> |"Formatted Prompt"| LLM["langchain.LlamaCpp"]
    LLM --> |"Generated Text"| Output["Output"]
```

Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-174]()

### Multi-Step Chains

More complex chains can be created by connecting multiple LLM operations. In the codebase, this is achieved using the LangChain Expression Language (LCEL) pipe operator (`|`).

**Example: Story Generation Pipeline**
1. **Title Chain**: Creates a title based on a summary [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:260-280]().
2. **Character Chain**: Describes the main character using the summary and title [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:282-303]().
3. **Story Chain**: Generates a story using the summary, title, and character description [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:305-333]().

The final composition is defined as: `llm_chain = title | character | story` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:367-367]().

Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:228-393]()

## Memory Systems

Memory systems allow LLMs to maintain context across multiple interactions, crucial for conversational applications.

### Memory Architecture and Types

```mermaid
flowchart TD
    User["User Input"] --> Chain["langchain.chains.LLMChain"]
    Chain --> Response["Response"]
    Chain <--> Memory["BaseMemory Implementation"]
    
    subgraph "Memory Classes"
        Buffer["ConversationBufferMemory"]
        Window["ConversationBufferWindowMemory"]
        Summary["ConversationSummaryMemory"]
    end
    
    Memory --> Buffer
    Memory --> Window
    Memory --> Summary
```

| Memory Type | Class Name | Description |
|-------------|------------|-------------|
| **Full Buffer** | `ConversationBufferMemory` | Stores the complete history in `chat_history` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:517-534](). |
| **Windowed** | `ConversationBufferWindowMemory` | Keeps only the last `k` exchanges [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:631-641](). |
| **Summary** | `ConversationSummaryMemory` | Uses a separate `summary_llm` to compress history into a running summary [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:779-819](). |

Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:395-935]()

## Agents and Tool Integration

Agents use LLMs as reasoning engines to determine which tools to call and in what order.

### ReAct Pattern Implementation

The codebase implements the **Reasoning and Acting (ReAct)** pattern. The agent follows a loop of Thought, Action, Action Input, and Observation.

```mermaid
flowchart TD
    Input["User Query"] --> Agent["langchain.agents.AgentExecutor"]
    Agent --> |"Reasoning"| ToolSelection["Thought/Action Selection"]
    
    subgraph "Tools (langchain.tools.Tool)"
        Search["DuckDuckGoSearchResults"]
        Calculator["LLMMathChain"]
    end
    
    ToolSelection --> Search
    ToolSelection --> Calculator
    Search --> |"Observation"| Agent
    Calculator --> |"Observation"| Agent
    Agent --> |"Final Answer"| Output["Response"]
```

### Tool Configuration
Tools are defined using the `Tool` class, wrapping functions like `DuckDuckGoSearchResults().run` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:1004-1018]().

### Agent Execution
An agent is initialized using `create_react_agent` and managed by an `AgentExecutor` which handles the execution loop and error parsing:
```python
agent = create_react_agent(openai_llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
```
Sources: [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:943-1094]()

## Conclusion

Advanced text generation transitions from single-turn prompting to systemic orchestration. By utilizing LangChain's `Chains` for workflow, `Memory` for persistence, and `Agents` for tool-augmented reasoning, the codebase demonstrates how to build LLM applications that can handle multi-step logic and dynamic information retrieval.

---

# Page: Advanced Applications

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08/Chapter 8 - Semantic Search.ipynb](chapter08/Chapter 8 - Semantic Search.ipynb)
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb](chapter09/Chapter 9 - Multimodal Large Language Models.ipynb)

</details>



## Purpose and Scope

This document covers advanced applications of Large Language Models (LLMs) beyond basic text processing. The focus is on sophisticated techniques that leverage LLMs for complex tasks such as semantic search, retrieval-augmented generation (RAG), and multimodal processing. These represent state-of-the-art applications that address real-world challenges in information retrieval, knowledge grounding, and cross-modal understanding.

For information about basic applications like text classification and clustering, see [Basic Applications](#4).

For information about text generation techniques, see [Generation Techniques](#5).

## Overview of Advanced Applications

```mermaid
flowchart TD
    LLM["Large Language Models"]
    SS["Semantic Search"]
    RAG["Retrieval-Augmented Generation"]
    MLLM["Multimodal LLMs"]
    
    LLM --> SS
    LLM --> RAG
    LLM --> MLLM
    
    SS --> Dense["Dense Retrieval"]
    SS --> Lexical["Lexical Search"]
    SS --> Rerank["Reranking"]
    
    RAG --> RetComp["Retrieval Component"]
    RAG --> GenComp["Generation Component"]
    
    RetComp --> SS
    
    MLLM --> Vision["Image Understanding"]
    MLLM --> Audio["Audio Processing"]
    MLLM --> MultiGen["Multimodal Generation"]
```

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:9-24]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:9-24]()

## Semantic Search and RAG

Semantic search goes beyond traditional keyword matching by understanding the meaning behind queries. This enables finding relevant documents even when they don't contain the exact search terms. Retrieval-Augmented Generation (RAG) extends this by feeding the retrieved information into an LLM to generate grounded, factually accurate responses.

For a deep dive into these techniques, including hybrid search and local pipeline implementation, see **[Semantic Search and RAG](#6.1)**.

### Semantic Search Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Indexing Phase"
        Docs["Text Chunks"] --> EmbedModel["co.embed / SentenceTransformer"]
        EmbedModel --> Vectors["Embeddings"]
        Vectors --> Index["faiss.IndexFlatL2"]
    end
    
    subgraph "Retrieval Phase"
        Query["User Query"] --> QueryEmbed["Query Embedding"]
        QueryEmbed --> Search["index.search"]
        Index --> Search
        Search --> TopK["Top-K Results"]
    end
    
    subgraph "RAG Phase"
        TopK --> Context["Context Window"]
        Query --> Context
        Context --> LocalLLM["LlamaCpp / Phi-3"]
        LocalLLM --> Answer["Grounded Answer"]
    end
```

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:163-171]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:214-225]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1435-1445]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1795-1815]()

## Multimodal LLMs

Multimodal LLMs extend language models to process and generate content across different modalities, primarily text and images. These models use specialized encoders to project visual information into a space the language model can understand, enabling tasks like image captioning and visual question answering.

For detailed implementation examples using CLIP and LLaVA, see **[Multimodal LLMs](#6.2)**.

### Multimodal Inference Architecture

```mermaid
flowchart TD
    subgraph "Input Processing"
        Img["PIL.Image"] --> VisEnc["Vision Tower / CLIP"]
        Txt["User Prompt"] --> TxtEnc["Text Tokenizer"]
    end
    
    subgraph "Multimodal Model Space"
        VisEnc --> Projection["Multimodal Projector"]
        TxtEnc --> Embeddings["Input Embeddings"]
        Projection --> Combined["Combined Hidden States"]
        Embeddings --> Combined
    end
    
    subgraph "Generation"
        Combined --> LLM["Language Model Decoder"]
        LLM --> Response["Text Response"]
    end
```

Sources:
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:70-76]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:112-125]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:1320-1340]()

## Comparing Search and Retrieval Approaches

The codebase demonstrates several retrieval strategies that serve as the foundation for advanced applications:

| Approach | Implementation Entity | Key Characteristic |
|----------|-----------|------------|
| **Dense Retrieval** | `faiss.IndexFlatL2` | Semantic similarity via vector embeddings. [chapter08/Chapter 8 - Semantic Search.ipynb:214-215]() |
| **Lexical Search** | `rank_bm25.BM25Okapi` | Keyword matching using BM25 scoring. [chapter08/Chapter 8 - Semantic Search.ipynb:639-640]() |
| **Reranking** | `co.rerank` | Re-evaluating top candidates for higher precision. [chapter08/Chapter 8 - Semantic Search.ipynb:1120-1121]() |
| **Local RAG** | `langchain.chains.RetrievalQA` | Fully local generation grounded in private data. [chapter08/Chapter 8 - Semantic Search.ipynb:1812-1815]() |

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:214-215]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:639-640]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1120-1121]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1812-1815]()

## Conclusion

Advanced applications represent the integration of LLMs into broader system architectures. By combining retrieval mechanisms with generative capabilities (RAG) or expanding the input horizon to include vision (Multimodal), these techniques address the primary limitations of standalone text-based LLMs: lack of specific knowledge and lack of sensory context.

For details on implementation, proceed to:
- [Semantic Search and RAG](#6.1)
- [Multimodal LLMs](#6.2)

---

# Page: Semantic Search and RAG

# Semantic Search and RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08/Chapter 8 - Semantic Search.ipynb](chapter08/Chapter 8 - Semantic Search.ipynb)
- [chapter08/README.md](chapter08/README.md)

</details>



## Purpose and Scope

This document explains the implementation of semantic search and retrieval-augmented generation (RAG) in the Hands-On Large Language Models codebase. It covers techniques for finding semantically relevant content by vector-based text search and using that retrieved content to enhance language model outputs, making them more factual and contextually accurate.

## Semantic Search Implementation

Semantic search finds content based on meaning rather than just keywords by utilizing vector embeddings. The implementation follows a comprehensive pipeline:

### Semantic Search Data Flow

```mermaid
flowchart TD
    subgraph "Text_Preparation"
        rawText["text variable"] --> splitText["texts = text.split('.')"]
        splitText --> cleanText["texts = [t.strip(' \\n') for t in texts]"]
    end
    
    subgraph "Embedding_Generation"
        cleanText --> coEmbed["co.embed(texts, input_type='search_document')"]
        coEmbed --> embedsArray["embeds array (shape: 15, 4096)"]
    end
    
    subgraph "Index_Creation"
        embedsArray --> faissIdx["faiss.IndexFlatL2(dim)"]
        faissIdx --> addVec["index.add(np.float32(embeds))"]
    end
    
    subgraph "Search_Function"
        userQuery["query parameter"] --> queryEmbed["co.embed(texts=[query], input_type='search_query')"]
        queryEmbed --> similaritySearch["index.search(query_embed, k)"]
        similaritySearch --> resultsDF["pd.DataFrame(results)"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:99-122](), [chapter08/Chapter 8 - Semantic Search.ipynb:166-171](), [chapter08/Chapter 8 - Semantic Search.ipynb:183-195](), [chapter08/Chapter 8 - Semantic Search.ipynb:214-233]()

### Dense Retrieval Process

The core `search()` function implements the dense retrieval workflow, utilizing the `faiss.IndexFlatL2` object to calculate distances between the query vector and the stored document vectors.

```mermaid
flowchart LR
    subgraph "search_function_logic"
        userQuery["query: str"] --> embedQuery["co.embed(input_type='search_query')"]
        embedQuery --> findNeighbors["index.search(query_embeddings, k)"]
        findNeighbors --> formatResults["Create results list with 'texts' and 'distance'"]
        formatResults --> returnDF["return pd.DataFrame(results)"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:214-233]()

The implementation uses Cohere's embedding API for converting text to vectors and FAISS for efficient similarity search. Note the use of `input_type="search_document"` for indexing [chapter08/Chapter 8 - Semantic Search.ipynb:168-168]() and `input_type="search_query"` for searching [chapter08/Chapter 8 - Semantic Search.ipynb:218-218]().

### Keywords vs. Embeddings

The codebase also demonstrates traditional keyword search using the `rank_bm25` library to provide a baseline for lexical matching.

```mermaid
flowchart TD
    subgraph "Tokenization"
        inputText["texts (list of strings)"] --> tokenizer["bm25_tokenizer(text)"]
        tokenizer --> tokCorpus["tokenized_corpus"]
    end
    
    subgraph "BM25_Index"
        tokCorpus --> bm25Idx["BM25Okapi(tokenized_corpus)"]
    end
    
    subgraph "keyword_search_function"
        userQuery["query"] --> tokQuery["bm25_tokenizer(query)"]
        tokQuery --> scoreCalc["bm25.get_scores(tokenized_query)"]
        scoreCalc --> topHits["np.argsort(scores)[::-1][:k]"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:607-619](), [chapter08/Chapter 8 - Semantic Search.ipynb:654-657](), [chapter08/Chapter 8 - Semantic Search.ipynb:671-680]()

## Hybrid Search and Reranking

The implementation includes a more sophisticated search approach that combines multiple techniques. It uses a "two-stage" retrieval process where a fast, broad search (BM25) is followed by a more accurate reranking step using `co.rerank`.

```mermaid
flowchart TD
    subgraph "keyword_and_reranking_search_function"
        userQuery["query: str"] --> bm25Search["keyword_search(query, num_candidates)"]
        bm25Search --> candidateDocs["candidate_texts (list)"]
        candidateDocs --> reranker["co.rerank(query=query, documents=candidate_texts)"]
        reranker --> finalResults["top_k final results"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1184-1204]()

The reranking step applies a Cross-Encoder model via API to re-score the initial search results, significantly improving relevance by looking at the interaction between the query and each document:

```mermaid
flowchart LR
    retrievedDocs["Retrieved Documents"] --> rerankAPI["co.rerank(model='rerank-english-v3.0')"]
    userQuery["User Query"] --> rerankAPI
    rerankAPI --> sortedResults["Ranked Results with relevance_score"]
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1136-1139]()

## Retrieval-Augmented Generation (RAG)

RAG combines search with language model generation to provide more accurate, factual responses by injecting relevant context into the model's prompt.

### API-based RAG Implementation

The Cohere `co.chat` implementation natively supports RAG by accepting a `documents` parameter.

```mermaid
flowchart TD
    subgraph "API_based_RAG_Flow"
        userQuery["query: str"] --> searchFunc["search(query)"]
        searchFunc --> searchResults["results (DataFrame)"]
        searchResults --> docFormat["docs_dict = [{'text': text} for text in results['texts']]"]
        userQuery --> coChat["co.chat(message=query, documents=docs_dict)"]
        docFormat --> coChat
        coChat --> finalResponse["cohere.ChatResponse"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1299-1312]()

The Cohere API implementation provides citations that link generated content to source documents via `response.citations` [chapter08/Chapter 8 - Semantic Search.ipynb:1344-1344]().

### Local RAG Pipeline

For local deployment, the implementation uses LangChain to orchestrate the interaction between `LlamaCpp` and a local FAISS vector store.

```mermaid
flowchart TD
    subgraph "Local_Code_Entities"
        llm["LlamaCpp (Phi-3-mini-4k-instruct-Q8_0.gguf)"]
        embed["HuggingFaceEmbeddings (bge-small-en-v1.5)"]
        vectorStore["FAISS.from_texts(texts, embed)"]
        retriever["vectorStore.as_retriever(search_kwargs={'k': 3})"]
        qaChain["RetrievalQA.from_chain_type(llm, chain_type='stuff', retriever=retriever)"]
    end
    
    subgraph "Execution_Logic"
        userQuery["query"] --> qaChainInvoke["qa_chain.invoke(query)"]
        qaChainInvoke --> generatedOutput["result['result']"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1461-1478](), [chapter08/Chapter 8 - Semantic Search.ipynb:1807-1815](), [chapter08/Chapter 8 - Semantic Search.ipynb:1850-1856]()

The local RAG implementation uses:
- `LlamaCpp` for the language model (Phi-3-mini) [chapter08/Chapter 8 - Semantic Search.ipynb:1461-1478]()
- `HuggingFaceEmbeddings` (bge-small-en-v1.5) [chapter08/Chapter 8 - Semantic Search.ipynb:1807-1811]()
- `FAISS` for vector storage [chapter08/Chapter 8 - Semantic Search.ipynb:1814-1815]()
- LangChain's `RetrievalQA` for the RAG pipeline [chapter08/Chapter 8 - Semantic Search.ipynb:1850-1856]()

## RAG Prompt Engineering

The prompt template for the local RAG implementation follows the Phi-3 instruct format, incorporating the retrieved context.

```mermaid
flowchart LR
    subgraph "Prompt_Structure_Code"
        direction TB
        prefix["<|user|>"] --> context["Relevant information: {context}"]
        context --> question["Provide a concise answer: {question}<|end|>"]
        question --> suffix["<|assistant|>"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1834-1845]()

The prompt is wrapped in a `PromptTemplate` and passed to the `RetrievalQA` chain via `chain_type_kwargs` [chapter08/Chapter 8 - Semantic Search.ipynb:1850-1856]().

## Caveats and Limitations

The implementation demonstrates potential limitations, such as "hallucination" or irrelevant retrieval when the query is outside the scope of the knowledge base.

```mermaid
flowchart LR
    subgraph "Retrieval_Failure_Scenario"
        irrelevantQuery["Query: 'What is the mass of the moon?'"] --> searchFunc["search(query)"]
        searchFunc --> |"Returns closest vectors"| forcedResults["Texts about 'Interstellar' film"]
        forcedResults --> LLM["LLM Generation"]
        LLM --> Hallucination["Potential incorrect answer based on film context"]
    end
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1087-1090]()

## Implementation Dependencies

The main libraries used in the implementation:

| Component | Library | Purpose |
|-----------|---------|---------|
| Embeddings | `cohere`, `sentence-transformers` | Text to vector conversion |
| Vector Index | `faiss-cpu` | Similarity search [chapter08/Chapter 8 - Semantic Search.ipynb:50-50]() |
| Keyword Search | `rank_bm25` | Statistical text matching [chapter08/Chapter 8 - Semantic Search.ipynb:50-50]() |
| Language Model | `cohere`, `llama-cpp-python` | Text generation [chapter08/Chapter 8 - Semantic Search.ipynb:51-51]() |
| RAG Pipeline | `langchain` | Orchestration framework [chapter08/Chapter 8 - Semantic Search.ipynb:50-50]() |

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:49-51]()

## Complete RAG Pipeline Flow

This diagram shows how data flows through the complete RAG system from user query to final response:

```mermaid
flowchart TD
    userQuery["User Query"] --> retrievalSystem["retriever.get_relevant_documents(query)"]
    
    subgraph "Knowledge_Source"
        documents["texts (list)"]
        vectorEmbeddings["FAISS index"]
        documents --> |"FAISS.from_texts"| vectorEmbeddings
    end
    
    vectorEmbeddings --> retrievalSystem
    retrievalSystem --> relevantContexts["context (string)"]
    
    relevantContexts --> promptConstruction["PromptTemplate.format(context, question)"]
    userQuery --> promptConstruction
    
    promptConstruction --> llmProcessing["llm.invoke(formatted_prompt)"]
    llmProcessing --> augmentedResponse["Final Answer"]
```

Sources: [chapter08/Chapter 8 - Semantic Search.ipynb:1299-1312](), [chapter08/Chapter 8 - Semantic Search.ipynb:1834-1856]()

---

# Page: Multimodal LLMs

# Multimodal LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb](chapter09/Chapter 9 - Multimodal Large Language Models.ipynb)
- [chapter09/README.md](chapter09/README.md)
- [chapter09/images/car.png](chapter09/images/car.png)
- [chapter09/images/cat.png](chapter09/images/cat.png)
- [chapter09/images/puppy.png](chapter09/images/puppy.png)

</details>



## Purpose and Scope

Multimodal Large Language Models (MLLMs) represent an evolution of traditional LLMs, extending their capabilities beyond text to process and generate content across multiple modalities, such as images, audio, and video. This page focuses on the technical implementation of vision-language models, specifically exploring Contrastive Language-Image Pre-training (CLIP) and advanced visual reasoning models like LLaVA and Moondream. We examine how these models bridge the gap between "Natural Language Space" and "Visual Space" through shared embedding representations and multimodal inference pipelines.

## Multimodal Architecture and Entity Mapping

Multimodal models integrate specialized encoders with a unified processing framework. In the provided codebase, these concepts are implemented using the `transformers` library to load pre-trained vision and language components.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TextIn["Text Input"]
        Processor["CLIPProcessor / AutoProcessor"]
    end

    subgraph "Code Entity Space (Transformers)"
        Model["CLIPModel / AutoModelForVision2Seq"]
        VisionEnc["VisionTransformer (ViT)"]
        TextEnc["TextTransformer"]
    end

    subgraph "Visual Space"
        ImgIn["Image Input (PIL.Image)"]
    end

    TextIn --> Processor
    ImgIn --> Processor
    Processor -->|tokens/pixel_values| Model
    Model --> VisionEnc
    Model --> TextEnc
    VisionEnc -->|image_embeds| Projection["Multimodal Projection Layer"]
    TextEnc -->|text_embeds| Projection
    Projection -->|Similarity/Reasoning| Output["Prediction / Generation"]
```

Sources: [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:59-78](), [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:235-255]()

## CLIP: Contrastive Language-Image Pre-training

CLIP is a foundational multimodal architecture that learns to associate images with their textual descriptions. Instead of predicting a fixed set of classes, it learns a shared embedding space where related images and text strings are positioned closely together.

### CLIP Inference Pipeline

The implementation utilizes `CLIPProcessor` to handle both image resizing/normalization and text tokenization simultaneously.

```mermaid
sequenceDiagram
    participant App as Notebook/App
    participant Proc as CLIPProcessor
    participant Model as CLIPModel
    
    App->>Proc: Raw Image (puppy.png) + Text Captions
    Note over Proc: Normalize Pixels & Tokenize Text
    Proc->>App: inputs (dict)
    App->>Model: **inputs
    Model->>Model: Compute Cosine Similarity
    Model->>App: logits_per_image
    Note over App: Apply Softmax for Probabilities
```

Sources: [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:70-120]()

### Implementation Details

| Component | Code Entity | Role |
|:---|:---|:---|
| **Model Loading** | `CLIPModel.from_pretrained("openai/clip-vit-base-patch32")` | Loads the dual-encoder architecture [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:102-103]() |
| **Data Prep** | `CLIPProcessor.from_pretrained(...)` | Handles image transformation and text encoding [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:104-105]() |
| **Inference** | `model(**inputs)` | Returns similarity logits between image and text features [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:117-118]() |

## Zero-Shot Image Classification

By leveraging CLIP's shared embedding space, users can perform image classification without task-specific fine-tuning. This is achieved by comparing an image against a list of candidate text labels (e.g., "a photo of a cat", "a photo of a dog").

| Step | Operation | Code Reference |
|:---|:---|:---|
| 1 | Load Image | `Image.open(urlopen(url)).convert("RGB")` [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:74-75]() |
| 2 | Define Labels | `labels = ["a puppy", "a cat", "a car"]` [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:114-115]() |
| 3 | Extract Probabilities | `probs = outputs.logits_per_image.softmax(dim=1)` [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:119-120]() |

## Visual Question Answering (VQA) and Image Reasoning

While CLIP is excellent for matching, generative multimodal models like **LLaVA** (Large Language-and-Vision Assistant) and **Moondream** allow for complex reasoning and conversational interaction about visual content.

### Generative Multimodal Flow

Generative models use a vision encoder (like CLIP's ViT) as a "sensor" that feeds visual tokens into a standard LLM decoder (like Vicuna or Phi).

```mermaid
flowchart LR
    subgraph "Multimodal Inference Pipeline"
        IMG["Image Input"] --> V_ENC["Vision Encoder (ViT)"]
        TXT["Prompt: 'What is in this image?'"] --> T_TOK["Tokenizer"]
        
        V_ENC --> PROJ["Linear Projector"]
        PROJ -->|Visual Tokens| LLM["LLM Decoder (Causal LM)"]
        T_TOK -->|Text Tokens| LLM
        
        LLM --> GEN["Autoregressive Generation"]
    end
```

Sources: [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:235-260]()

### Key Generative Models in Codebase

*   **Moondream2**: A small-scale vision-language model capable of running efficiently on edge devices. It is initialized using `AutoModelForCausalLM` with `trust_remote_code=True` [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:235-245]().
*   **LLaVA**: Uses a projection matrix to connect a pre-trained CLIP vision encoder to a language model, allowing the LLM to "see" the image features as if they were text embeddings [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:255-260]().

## Implementation Summary

The multimodal examples demonstrate three primary patterns for interacting with non-text data:
1.  **Feature Extraction**: Using `CLIPModel` to get embeddings for downstream tasks like semantic search [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:140-150]().
2.  **Zero-Shot Matching**: Comparing images to arbitrary text strings using similarity logits [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:110-120]().
3.  **Visual Conversation**: Passing image pixel values and text prompts to a `CausalLM` for multi-turn reasoning [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:250-270]().

Sources: [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:1-270]()

---

# Page: Model Development

# Model Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter10/README.md](chapter10/README.md)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)
- [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb](chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb)

</details>



This document provides an overview of model development techniques for large language models. It covers the fundamental concepts, methodologies, and approaches used to create and fine-tune LLMs for various tasks. For specific techniques related to creating embedding models, see [Creating Text Embedding Models](#7.1); for fine-tuning representation models, see [Fine-tuning Representation Models](#7.2); and for fine-tuning generative models, see [Fine-tuning Generative Models](#7.3).

## Introduction to Model Development

Model development encompasses the processes of creating new models or adapting existing ones to perform specific tasks more effectively. It includes techniques such as:

- Training new models from scratch.
- Fine-tuning pre-trained models.
- Creating specialized embedding models using `SentenceTransformer` [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197]().
- Adapting models using techniques like PEFT (Parameter-Efficient Fine-Tuning) and QLoRA [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]().

Model development is crucial for tailoring general-purpose LLMs to specific domains, improving performance on particular tasks, and creating more efficient, specialized language models.

Sources: [README.md:39-43](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]()

## Model Development Pipeline

The model development lifecycle follows a structured process, from data preparation to deployment and evaluation.

### Model Development Workflow

```mermaid
flowchart TD
    subgraph "1. Data Preparation"
        A["load_dataset"] --> B["Data Cleaning"]
        B --> C["Data Processing"]
        C --> D["Train/Val/Test Split"]
    end

    subgraph "2. Model Selection"
        E["Architecture Choice"] --> F["SentenceTransformer / AutoModel"]
        F --> G["Parameter Configuration"]
    end

    subgraph "3. Training Strategy"
        H["Loss Function Selection"] --> I["SentenceTransformerTrainingArguments"]
        I --> J["Training Regime"]
        J --> K["Hyperparameter Tuning"]
    end

    subgraph "4. Training & Evaluation"
        L["SentenceTransformerTrainer.train"] --> M["Validation"]
        M --> N["Performance Analysis"]
        N -->|"Iterate"| L
        N -->|"Sufficient"| O["Final Evaluation"]
    end

    D --> E
    G --> H
    O --> P["Deployment"]
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:107-112](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285]()

## Types of Model Development

The repository covers three primary types of model development, each with distinct objectives and techniques:

```mermaid
graph TD
    subgraph "Model Development Types"
        A["LLM Development"] --> B["Embedding Model Development"]
        A --> C["Representation Model Fine-tuning"]
        A --> D["Generative Model Fine-tuning"]
    
        B -->|"Chapter 10"| B1["Creating text embeddings"]
        B -->|"Techniques"| B2["MultipleNegativesRankingLoss"]
        B -->|"Techniques"| B3["Contrastive learning"]
        B -->|"Techniques"| B4["TSDAE Unsupervised"]
        
        C -->|"Chapter 11"| C1["Fine-tuning BERT-like models"]
        C -->|"Techniques"| C2["Sequence Classification"]
        C -->|"Techniques"| C3["Token Classification/NER"]
        
        D -->|"Chapter 12"| D1["Fine-tuning generative models"]
        D -->|"Techniques"| D2["SFTTrainer"]
        D -->|"Techniques"| D3["DPOTrainer"]
        D -->|"Techniques"| D4["QLoRA / BitsAndBytes"]
    end
```

Sources: [README.md:41-43](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]()

## Creating Embedding Models

Creating embedding models involves training neural networks to transform text into dense vector representations. This often starts with a base model like `bert-base-uncased` [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:197-197](). For details, see [Creating Text Embedding Models](#7.1).

### Common Loss Functions for Embedding Models

| Loss Function | Description | Use Case |
|---------------|-------------|----------|
| `SoftmaxLoss` | Transforms embedding comparison into classification | Entailment/Contradiction data |
| `CosineSimilarityLoss` | Trains model based on similarity scores | Semantic similarity tasks |
| `MultipleNegativesRankingLoss` | Uses in-batch negatives for contrastive learning | Information retrieval |
| `DenoisingAutoEncoderLoss` | Unsupervised learning via text reconstruction | Domain adaptation (TSDAE) |

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:217-225](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:998-999](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1309-1310](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644]()

## Fine-tuning Representation Models

Fine-tuning representation models like BERT involves adapting pre-trained encoder models for specific classification or sequence labeling tasks. This typically uses the `Trainer` API from the `transformers` library [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](). For details, see [Fine-tuning Representation Models](#7.2).

## Fine-tuning Generative Models

Fine-tuning generative models involves adapting decoder-only models (e.g., TinyLlama) to follow instructions or align with human preferences. This process often utilizes `SFTTrainer` for Supervised Fine-Tuning and `DPOTrainer` for Direct Preference Optimization [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50](). For details, see [Fine-tuning Generative Models](#7.3).

## Model Development Tools and Libraries

The repository utilizes several key libraries for model development:

| Library | Purpose | Used In |
|---------|---------|---------|
| `transformers` | Access to pre-trained models and the `Trainer` API | All chapters |
| `sentence-transformers` | Creating and fine-tuning embedding models | Chapter 10 |
| `peft` | Parameter-efficient fine-tuning (LoRA/QLoRA) | Chapters 10, 11, 12 |
| `trl` | Transformer Reinforcement Learning (SFT/DPO) | Chapter 12 |
| `bitsandbytes` | 4-bit and 8-bit quantization for training | Chapter 12 |

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:49-51](), [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]()

## Code Structure and Entity Mapping

This diagram bridges the conceptual development types to the specific classes and files used in the codebase.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ST["SentenceTransformer"]
        TR["transformers.Trainer"]
        SFT["trl.SFTTrainer"]
        DPO["trl.DPOTrainer"]
        PEFT["peft.get_peft_model"]
    end
    
    subgraph "Natural Language Space"
        A["Embedding Models"] -- "uses" --> ST
        B["BERT Fine-tuning"] -- "uses" --> TR
        C["Generative Tuning"] -- "uses" --> SFT & DPO
        D["Memory Efficiency"] -- "uses" --> PEFT
    end
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]()

## Best Practices for Model Development

1. **Hardware Considerations**: Use GPU acceleration (e.g., T4 on Colab) for training efficiency [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:37-39]().
2. **Memory Management**: Use `bitsandbytes` for quantization to fit larger models on limited VRAM [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]().
3. **Efficient Training**: Use `SentenceTransformerTrainingArguments` to configure `fp16` mixed precision and evaluation steps [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285]().
4. **Data Handling**: Use the `datasets` library for efficient loading and mapping of training data [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:107-112]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:37-50]()

---

# Page: Creating Text Embedding Models

# Creating Text Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter10/README.md](chapter10/README.md)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)

</details>



## Purpose and Scope

This document describes how to create text embedding models that transform text into numerical vectors capturing semantic meaning. It covers both training models from scratch and fine-tuning pre-trained models using various techniques. The document explores different loss functions, training approaches (supervised, semi-supervised, and unsupervised), and evaluation methods to help you create effective embedding models for applications like semantic similarity, clustering, and retrieval.

## Training Pipeline Overview

Creating an effective text embedding model involves several key steps, from data preparation to final evaluation:

Title: Embedding Model Development Workflow
```mermaid
flowchart TD
    Data[/"Raw Text Data"/] --> Prepare["Data Preparation"]
    Prepare --> TrainDataset["Training Dataset"]
    
    ModelSelect["Model Selection"] --> Init["Model Initialization"]
    
    LossSelect["Loss Function Selection"] --> LossFn["Loss Function"]
    
    TrainDataset --> Train["SentenceTransformerTrainer.train()"]
    Init --> Train
    LossFn --> Train
    
    Train --> Evaluate["EmbeddingSimilarityEvaluator"]
    Evaluate --> |"Good Performance"| FinalModel["Final Embedding Model"]
    Evaluate --> |"Poor Performance"| Adjust["Adjust Parameters"]
    Adjust --> Train
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:59-74](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:289-296]()

## Data Preparation

The first step is to prepare appropriate datasets for training embedding models. The quality and characteristics of training data significantly impact model performance.

```python
from datasets import load_dataset

# Load MNLI dataset from GLUE
# 0 = entailment, 1 = neutral, 2 = contradiction
train_dataset = load_dataset("glue", "mnli", split="train").select(range(50_000))
train_dataset = train_dataset.remove_columns("idx")
```

For supervised learning approaches, datasets with labeled relationships between text pairs are essential. The notebook demonstrates using the MNLI (Multi-Genre Natural Language Inference) dataset, which contains premise-hypothesis pairs labeled with their relationship (entailment, neutral, or contradiction) [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:106-112]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:106-112]()

## Model Selection and Initialization

The next step is to select and initialize a model architecture. You can either start with a pre-trained model or initialize a new one:

```python
from sentence_transformers import SentenceTransformer

# Use a base model
embedding_model = SentenceTransformer('bert-base-uncased')
```

The `SentenceTransformer` class provides a convenient wrapper around transformer models, adding pooling layers to generate fixed-size sentence embeddings [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:193-197]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:193-197]()

## Loss Functions

The choice of loss function is crucial for training effective embedding models. Different loss functions are suitable for different types of tasks.

Title: Loss Function to Code Mapping
```mermaid
flowchart TD
    subgraph "Loss Functions in sentence_transformers.losses"
        SL["SoftmaxLoss"] --> |"Classification"| SC["Sentence Classification"]
        
        CSL["CosineSimilarityLoss"] --> |"Similarity"| SP["Sentence Pairs"]
        
        MNRL["MultipleNegativesRankingLoss"] --> |"Contrastive"| CP["Contrasting Positive/Negative Pairs"]
        
        DAEL["DenoisingAutoEncoderLoss"] --> |"Reconstruction"| SR["Sentence Reconstruction"]
    end
    
    SC & SP & CP & SR --> EM["SentenceTransformer"]
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:216-224](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:997-999](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1309-1311](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644]()

### Softmax Loss

Used for classification tasks, where the model learns to predict one of multiple classes:

```python
# Define the loss function with the number of labels
train_loss = losses.SoftmaxLoss(
    model=embedding_model,
    sentence_embedding_dimension=embedding_model.get_sentence_embedding_dimension(),
    num_labels=3  # For MNLI: entailment, neutral, contradiction
)
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:216-224]()

### Cosine Similarity Loss

Used for similarity learning, where pairs of texts are labeled with similarity scores:

```python
# Loss function for similarity tasks
train_loss = losses.CosineSimilarityLoss(model=embedding_model)
```

This loss minimizes the difference between the cosine similarity of embeddings and the target similarity score [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:997-999]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:997-999]()

### Multiple Negatives Ranking Loss

Used for contrastive learning, where the model learns to differentiate between similar and dissimilar pairs:

```python
# Loss function for contrastive learning
train_loss = losses.MultipleNegativesRankingLoss(model=embedding_model)
```

This loss treats other examples in the same batch as negative examples, encouraging the model to assign higher similarity to positive pairs than to negative pairs [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1309-1311]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1309-1311]()

## Training Approaches

There are several approaches to training embedding models, depending on the available data and specific requirements.

### Training with SoftmaxLoss

This approach is suitable for classification tasks:

```python
# Define the training arguments
args = SentenceTransformerTrainingArguments(
    output_dir="base_embedding_model",
    num_train_epochs=1,
    per_device_train_batch_size=32,
    per_device_eval_batch_size=32,
    warmup_steps=100,
    fp16=True,
    eval_steps=100,
    logging_steps=100,
)

# Train embedding model
trainer = SentenceTransformerTrainer(
    model=embedding_model,
    args=args,
    train_dataset=train_dataset,
    loss=train_loss,
    evaluator=evaluator
)
trainer.train()
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:272-296]()

### Fine-tuning Pre-trained Models

Fine-tuning an existing model (like `sentence-transformers/all-MiniLM-L6-v2`) on a new dataset:

```python
# Define model from pre-trained checkpoint
embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# Loss function
train_loss = losses.MultipleNegativesRankingLoss(model=embedding_model)

# Train model using the same training approach
trainer = SentenceTransformerTrainer(
    model=embedding_model,
    args=args,
    train_dataset=train_dataset,
    loss=train_loss,
    evaluator=evaluator
)
trainer.train()
```

Fine-tuning can achieve better performance with less data and training time compared to training from scratch [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1935-1961]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1935-1961]()

### Augmented SBERT

A semi-supervised approach using a `CrossEncoder` to create additional training data (silver labels) for a `BiEncoder`:

Title: Augmented SBERT Data Flow
```mermaid
flowchart TD
    subgraph "Augmented SBERT Process"
        GoldData["Gold Labeled Data"] --> CrossEncoder["CrossEncoder.fit()"]
        CrossEncoder --> TrainedCE["Trained CrossEncoder"]
        
        UnlabeledData["Unlabeled Data"] --> TrainedCE
        TrainedCE --> SilverData["Silver Labeled Data (Predicted Labels)"]
        
        GoldData & SilverData --> Combined["Combined Dataset"]
        Combined --> BiEncoder["SentenceTransformerTrainer.train()"]
        BiEncoder --> FinalModel["Final SentenceTransformer"]
    end
```

The process involves:
1. Fine-tune a `CrossEncoder` on a small labeled dataset (gold dataset) [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2239-2251]().
2. Use the `CrossEncoder` to label additional data (silver dataset) [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2292-2303]().
3. Train a bi-encoder (`SentenceTransformer`) on the combined gold and silver datasets [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2322-2326]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2239-2251](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2292-2303](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2322-2326]()

### Unsupervised Learning with TSDAE

Transformer-based Denoising AutoEncoder (TSDAE) allows training without labeled data by reconstructing original text from noisy versions.

Title: TSDAE Training Architecture
```mermaid
flowchart TD
    subgraph "TSDAE Reconstruction Pipeline"
        OrigText["Original Text"] --> Noise["DenoisingAutoEncoderDataset"]
        Noise --> DamagedText["Damaged Text (Deletion/Swap)"]
        
        DamagedText --> Encoder["SentenceTransformer (Encoder)"]
        Encoder --> Latent["Fixed-size Vector"]
        Latent --> Decoder["Transformer Decoder"]
        Decoder --> RecText["Reconstructed Text"]
        
        OrigText & RecText --> Loss["DenoisingAutoEncoderLoss"]
        Loss --> Update["Backpropagation"]
        Update --> Encoder
    end
```

The implementation involves:

```python
# Create a flat list of sentences
flat_sentences = mnli["premise"] + mnli["hypothesis"]

# Add noise to our input data
damaged_data = DenoisingAutoEncoderDataset(list(set(flat_sentences)))

# Use the denoising auto-encoder loss
train_loss = losses.DenoisingAutoEncoderLoss(
    embedding_model, tie_encoder_decoder=True
)
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2557-2565](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644]()

## Evaluation

Embedding models can be evaluated using datasets like STS-B (Semantic Textual Similarity Benchmark):

```python
from sentence_transformers.evaluation import EmbeddingSimilarityEvaluator

# Create an embedding similarity evaluator for stsb
val_sts = load_dataset('glue', 'stsb', split='validation')
evaluator = EmbeddingSimilarityEvaluator(
    sentences1=val_sts["sentence1"],
    sentences2=val_sts["sentence2"],
    scores=[score/5 for score in val_sts["label"]],  # Normalize scores to [0,1]
    main_similarity="cosine"
)

# Evaluate our trained model
results = evaluator(embedding_model)
```

The evaluator computes metrics such as Pearson and Spearman correlation between predicted similarities and human-annotated scores [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:244-252]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:244-252](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:541-542]()

For more comprehensive evaluation, the MTEB (Massive Text Embedding Benchmark) can be used:

```python
from mteb import MTEB

# Choose evaluation task
evaluation = MTEB(tasks=["Banking77Classification"])

# Calculate results
results = evaluation.run(embedding_model)
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:658-664]()

## Performance Comparison

The choice of training approach and loss function significantly impacts the performance of the resulting embedding model.

| Training Approach | Loss Function | Pearson Correlation | Spearman Correlation |
|-------------------|---------------|--------------------:|---------------------:|
| Base BERT | SoftmaxLoss | 0.371 | 0.451 |
| Base BERT | CosineSimilarityLoss | 0.722 | 0.725 |
| Base BERT | MultipleNegativesRankingLoss | 0.807 | 0.811 |
| Fine-tuned MiniLM | MultipleNegativesRankingLoss | 0.849 | 0.848 |
| Original MiniLM | (pre-trained) | 0.870 | 0.867 |

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:519-533](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1044-1057](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1356-1368](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1986-2002](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2039-2051]()

## Conclusion

Creating effective text embedding models involves selecting appropriate training data, model architecture, loss function, and training approach. The `sentence-transformers` library provides a comprehensive toolkit for developing custom embedding models tailored to specific requirements, supporting supervised, semi-supervised (Augmented SBERT), and unsupervised (TSDAE) paradigms.

---

# Page: Fine-tuning Representation Models

# Fine-tuning Representation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)
- [chapter11/README.md](chapter11/README.md)

</details>



## Purpose and Scope

This document details the technical implementation for fine-tuning representation models, specifically encoder-based architectures like BERT, for specialized downstream tasks. While general-purpose embeddings are useful, fine-tuning allows a model to adapt its internal representations to the specific nuances of a target domain or task.

This page covers:
*   **Sequence Classification**: Adapting models for sentiment analysis or intent detection.
*   **Token Classification**: Implementing Named Entity Recognition (NER).
*   **Layer Freezing**: Strategies for efficient training and preventing catastrophic forgetting.
*   **Few-Shot Learning with SetFit**: Using Contrastive Learning for data-scarce environments.
*   **Domain Adaptation**: Using Masked Language Modeling (MLM) to teach models new vocabularies.

For information about creating embedding models using Siamese networks, see [Creating Text Embedding Models](7.1). For fine-tuning generative models (LLMs), see [Fine-tuning Generative Models](7.3).

## Fine-tuning Architecture

In the codebase, fine-tuning typically involves loading a pre-trained `AutoModel` and attaching a task-specific head. The `transformers` library provides specialized classes for this purpose.

```mermaid
graph TD
    subgraph "Model Loading & Architecture"
        Pretrained["Pre-trained Weights\n(e.g., 'bert-base-uncased')"]
        AutoModel["AutoModelForSequenceClassification\n[transformers]"]
        
        Pretrained --> AutoModel
        AutoModel --> Config["Config\n(num_labels, id2label)"]
        Config --> Head["Classification Head\n(Linear + Softmax)"]
    end

    subgraph "Data Flow"
        Input["Raw Text"] --> Tokenizer["AutoTokenizer"]
        Tokenizer --> Tokens["Token IDs / Attention Mask"]
        Tokens --> AutoModel
        AutoModel --> Logits["Logits"]
        Logits --> Loss["CrossEntropyLoss"]
    end

    subgraph "Training Logic"
        Trainer["Trainer Class\n[transformers]"]
        Arguments["TrainingArguments"]
        
        Trainer --> Arguments
        Trainer --> Loss
        Loss --> Optimizer["AdamW Optimizer"]
        Optimizer --> Backprop["Backpropagation"]
    end
```
Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:194-200](), [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:450-465]()

## Sequence Classification

Sequence classification maps an entire input string to a single label. The codebase demonstrates this using the `AutoModelForSequenceClassification` class [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:450-465]().

### Implementation Steps
1.  **Data Preparation**: Datasets are loaded via `load_dataset` and tokenized using a map function that handles truncation and padding [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:400-415]().
2.  **Metric Definition**: An `compute_metrics` function is defined to calculate `accuracy` and `f1` using the `evaluate` library [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:430-445]().
3.  **Trainer Initialization**: The `Trainer` class encapsulates the training loop, handling device placement (GPU/CPU) and checkpointing [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:470-485]().

### Layer Freezing
To speed up training or preserve base features, layers can be frozen by setting `requires_grad = False` on specific parameters.
*   **Full Freeze**: Freezing the entire base model except the classification head [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:510-520]().
*   **Partial Freeze**: Freezing only the first $N$ layers of the transformer encoder [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:530-540]().

Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:400-540]()

## Token Classification (NER)

Token classification assigns a label to every individual token in the sequence. This is the standard approach for Named Entity Recognition (NER).

```mermaid
graph LR
    subgraph "NER Data Transformation"
        Raw["'Apple is based in Cupertino'"]
        Tokens["[Apple, is, based, in, Cupertino]"]
        Labels["[B-ORG, O, O, O, B-LOC]"]
        
        Raw -->|Tokenizer| Tokens
        Tokens -->|Alignment| Labels
    end

    subgraph "Model Entity Space"
        Model["AutoModelForTokenClassification"]
        TokenEmbeds["Token Embeddings\n(Hidden States)"]
        Classifier["Token-wise Linear Layer"]
        
        Tokens --> Model
        Model --> TokenEmbeds
        TokenEmbeds --> Classifier
        Classifier --> Output["Label Predictions"]
    end
```

The implementation uses the `seqeval` metric to evaluate entity-level performance rather than just per-token accuracy [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:600-615](). A key challenge in NER is aligning labels when the tokenizer splits a single word into multiple sub-tokens; the codebase handles this by assigning the label to the first sub-token and using a special ignore index (-100) for subsequent sub-tokens [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:580-595]().

Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:580-615]()

## Few-Shot Learning with SetFit

When labeled data is extremely scarce (e.g., 8-16 examples per class), standard fine-tuning often fails. The repository demonstrates **SetFit** (Sentence Transformer Fine-tuning), which uses a two-stage process:
1.  **Contrastive Fine-tuning**: Fine-tunes a `SentenceTransformer` using a `CosineSimilarityLoss` or `TripletLoss` on pairs of sentences [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:700-715]().
2.  **Classification Head Training**: Trains a logistic regression head on the generated embeddings [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:720-730]().

This approach is significantly more efficient than standard fine-tuning for small datasets and does not require a prompt-based architecture.

Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:700-730]()

## Domain Adaptation via Masked Language Modeling (MLM)

If the target text comes from a specialized domain (e.g., medical, legal, or technical manuals) that differs significantly from the model's pre-training data (Wikipedia/Books), the model can be adapted using Masked Language Modeling (MLM).

| Step | Component | Description |
| :--- | :--- | :--- |
| 1 | `DataCollatorForLanguageModeling` | Randomly masks 15% of tokens in the input [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:810-820](). |
| 2 | `AutoModelForMaskedLM` | Loads the model with a language modeling head instead of a classification head [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:830-840](). |
| 3 | `Trainer` | Continues pre-training on the unlabelled domain-specific corpus [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:850-860](). |

After this "continued pre-training," the model is then fine-tuned for the specific downstream task (Classification/NER) as described in previous sections.

Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:810-860]()

## Hyperparameter Considerations

Based on the implementations in `Chapter 11 - Fine-Tuning BERT.ipynb`, the following defaults are used for fine-tuning representation models:

| Hyperparameter | Value | Source |
| :--- | :--- | :--- |
| **Learning Rate** | `2e-5` | [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:460]() |
| **Batch Size** | `16` or `32` | [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:461]() |
| **Weight Decay** | `0.01` | [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:462]() |
| **Epochs** | `3` | [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:463]() |
| **Evaluation Strategy** | `epoch` | [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:464]() |

Sources: [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:460-465]()

---

# Page: Fine-tuning Generative Models

# Fine-tuning Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb](chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb)
- [chapter12/README.md](chapter12/README.md)

</details>



## Purpose and Scope

This document covers techniques for fine-tuning generative language models to improve their performance on specific tasks and align their outputs with human preferences. We focus on a two-stage approach: Supervised Fine-Tuning (SFT) followed by Direct Preference Optimization (DPO). The implementation utilizes QLoRA (Quantized Low-Rank Adaptation) for memory-efficient training of large models like TinyLlama.

For information about creating text embedding models, see [Creating Text Embedding Models](#7.1). For fine-tuning representation models like BERT, see [Fine-tuning Representation Models](#7.2).

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:2-25]()

## Two-Stage Fine-tuning Process

Fine-tuning generative models in this codebase follows a two-stage lifecycle:

1.  **Supervised Fine-Tuning (SFT)**: The model is trained on high-quality instruction-following data (e.g., `HuggingFaceH4/ultrachat_200k`) to learn the basic behavior of a chatbot.
2.  **Direct Preference Optimization (DPO)**: The model is further aligned using preference pairs (e.g., `argilla/distilabel-intel-orca-dpo-pairs`) to distinguish between "chosen" (good) and "rejected" (bad) responses.

Fine-tuning LLM Process Overview

```mermaid
flowchart TD
    subgraph "Preparation"
        RawData["HuggingFaceH4/ultrachat_200k"] --> Formatting["apply_chat_template"]
        Formatting --> BatchData["SFT Dataset"]
        BaseModel["TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T"] --> Quantization["BitsAndBytesConfig (4-bit)"]
    end
    
    subgraph "SFT Stage"
        BatchData --> SFTConfig["SFTTrainer Configuration"]
        Quantization --> LoRAConfig["LoraConfig"]
        SFTConfig --> SFTTraining["SFTTrainer.train()"]
        LoRAConfig --> SFTTraining
        SFTTraining --> SFTAdapter["SFT LoRA Adapter"]
    end
    
    subgraph "DPO Stage"
        PrefData["argilla/distilabel-intel-orca-dpo-pairs"] --> DPODataFormat["Format Preference Pairs"]
        DPODataFormat --> DPOConfig["DPOConfig"]
        SFTAdapter --> DPOTraining["DPOTrainer.train()"]
        DPOConfig --> DPOTraining
        DPOTraining --> DPOAdapter["DPO LoRA Adapter"]
    end
    
    subgraph "Deployment"
        SFTAdapter --> MergeSFT["AutoPeftModelForCausalLM.merge_and_unload()"]
        MergeSFT --> SFTMergedModel["SFT Merged Model"]
        DPOAdapter --> MergeDPO["AutoPeftModelForCausalLM.merge_and_unload()"]
        SFTMergedModel --> MergeDPO
        MergeDPO --> FinalModel["Final Model"]
        FinalModel --> Inference["transformers.pipeline"]
    end
```

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:59-581](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1332-1876]()

## QLoRA: Memory-Efficient Fine-tuning

The implementation uses QLoRA to reduce VRAM requirements by quantizing the base model to 4-bit while training low-rank adapters.

1.  **Quantization**: Handled by `BitsAndBytesConfig` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:751-760]().
2.  **Adapters**: Configured via `LoraConfig` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:885-908](), targeting specific linear layers like `q_proj`, `v_proj`, and `gate_proj`.

QLoRA Architecture and Code Mapping

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        BNB["BitsAndBytesConfig"]
        LC["LoraConfig"]
        SFTT["SFTTrainer"]
        APM["AutoPeftModelForCausalLM"]
    end

    subgraph "Natural Language Space"
        BNB --> |"Configures"| Q["4-bit NF4 Quantization"]
        LC --> |"Defines"| R["Rank (r=64) & Alpha (32)"]
        SFTT --> |"Executes"| TP["Training Loop"]
        APM --> |"Performs"| MU["Merge and Unload"]
    end

    Q --> Frozen["Frozen Base Weights"]
    R --> Trainable["Trainable Adapters"]
    TP --> Grad["Gradient Accumulation"]
```

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:636-864](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:885-908]()

## Supervised Fine-Tuning (SFT)

### Data Preparation for SFT
The dataset `HuggingFaceH4/ultrachat_200k` is loaded and formatted using the tokenizer's chat template [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:427-440]().

```python
def format_chat_template(row):
    # Uses tokenizer.apply_chat_template
    row["text"] = tokenizer.apply_chat_template(row["messages"], tokenize=False)
    return row
```
Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:427-440]()

### Model Setup and Quantization
The model is loaded with `load_in_4bit=True` using `BitsAndBytesConfig` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:751-760](). The `LoraConfig` targets all major linear modules in the TinyLlama architecture [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:898-902]().

### Training with SFTTrainer
The `SFTTrainer` class from the `trl` library is used to manage the training process [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1145-1160](). Key parameters include:
*   `max_seq_length=512`
*   `paged_adamw_32bit` optimizer for memory efficiency [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1120]().

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1113-1160]()

## Direct Preference Optimization (DPO)

DPO eliminates the need for a separate reward model (as in RLHF) by directly optimizing the policy using preference pairs.

### DPO Data Pipeline
The data must contain `prompt`, `chosen`, and `rejected` fields [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1455-1463]().

```python
def format_dpo_template(row):
    # Formats the system/user prompt and chosen/rejected responses
    row["prompt"] = f"<|system|>\n{row['system']}\n<|user|>\n{row['question']}\n<|assistant|>\n"
    row["chosen"] = row["chosen"] + "</s>"
    row["rejected"] = row["rejected"] + "</s>"
    return row
```
Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1455-1463]()

### DPOTrainer Configuration
The `DPOTrainer` uses a `beta` parameter (typically 0.1) to control the strength of the KL penalty against the reference model [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1850-1863]().

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1850-1863]()

## Model Lifecycle: Merge and Unload

Because QLoRA uses adapters, the final model is a combination of the frozen base and the trained weights. To deploy for inference without the PEFT overhead, the `merge_and_unload()` method is used.

```python
# Load the trained adapter onto the base model
model = AutoPeftModelForCausalLM.from_pretrained(
    "output_dir",
    torch_dtype=torch.float16,
)

# Merge adapter weights into base model weights
merged_model = model.merge_and_unload()
```

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1247-1272](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1907-1930]()

## Comparison of Fine-tuning Approaches

| Aspect | Supervised Fine-Tuning (SFT) | Direct Preference Optimization (DPO) |
| :--- | :--- | :--- |
| **Input Data** | Single "gold" response [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:427-440]() | Chosen vs. Rejected pairs [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1455-1463]() |
| **Trainer Class** | `trl.SFTTrainer` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1145]() | `trl.DPOTrainer` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1850]() |
| **Objective** | Maximize likelihood of target text | Maximize relative log-likelihood of chosen vs rejected |
| **Typical LR** | `2e-4` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1121]() | `1e-5` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1794]() |

Sources: [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1113-1160](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:1786-1863]()

---

# Page: Supplementary Resources

# Supplementary Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bonus/README.md](bonus/README.md)
- [images/bonus_overview.png](images/bonus_overview.png)

</details>



## Purpose and Scope

This document provides a high-level overview of the supplementary materials available for the "Hands-On Large Language Models" book. These resources extend the core content by exploring advanced architectures and specialized topics through a visual and illustrative style. 

This page serves as a parent directory for the following detailed guides:
- [Bonus Content Overview](#8.1) — An index of visual guides, short courses, and external articles.
- [Advanced Architecture Guides](#8.2) — Technical deep-dives into Mamba, Mixture of Experts (MoE), and reasoning models.

Sources: [bonus/README.md:1-12]()

## Overview of Supplementary Resources

The book establishes the fundamentals of LLMs, while the bonus materials explore complex topics that require in-depth visualization. These materials bridge the gap between foundational transformer concepts and cutting-edge developments in the field.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Concept["Advanced LLM Concepts"]
    end

    subgraph "Code Entity Space"
        direction LR
        BNB["bitsandbytes (Quantization)"]
        TR["transformers.Trainer"]
        LORA["peft.LoraConfig"]
    end

    Concept --> Bonus1["Visual Guide to Quantization"]
    Concept --> Bonus2["Mamba & State Space Models"]
    Concept --> Bonus3["Mixture of Experts (MoE)"]
    Concept --> Bonus4["Reasoning LLMs (DeepSeek-R1)"]
    Concept --> Bonus5["LLM Agents"]

    Bonus1 -.-> BNB
    Bonus4 -.-> TR
    Bonus1 -.-> LORA
```

Sources: [bonus/README.md:3-12](), [bonus/README.md:18-28]()

## Bonus Content Index

The following materials complement the main chapters of the book, providing additional context on specialized architectures and training paradigms. For a full breakdown of these resources, see [Bonus Content Overview](#8.1).

| Resource | Description | Primary Focus |
| :--- | :--- | :--- |
| **Transformer LLMs Course** | DeepLearning.ai short course. | Internal mechanics of Transformers. |
| **Quantization Guide** | Visual breakdown of INT8 and BitNet. | Efficiency and model compression. |
| **Mamba & SSMs** | Alternative to Attention-based models. | State Space Models and linear scaling. |
| **Mixture of Experts** | Gating and expert routing. | Scaling model capacity efficiently. |
| **Stable Diffusion** | Multimodal generation. | CLIP and Latent Diffusion Models. |
| **Reasoning LLMs** | Test-time compute and Chain-of-Thought. | DeepSeek-R1 and logic-heavy tasks. |
| **LLM Agents** | Tool use and autonomous workflows. | Function calling and iterative loops. |

Sources: [bonus/README.md:20-28]()

## Advanced Architecture Reference

Beyond basic Transformers, several advanced architectures have emerged to solve specific scaling and efficiency challenges. These are explored in detail in [Advanced Architecture Guides](#8.2).

### Architectural Evolution
The diagram below maps how the codebase concepts relate to advanced architectural implementations discussed in the supplementary materials.

```mermaid
flowchart LR
    subgraph "Standard Transformers"
        AT["Attention Mechanism"]
        FFN["Feed-Forward Network"]
    end

    subgraph "Advanced Architectures"
        SSM["State Space Models (Mamba)"]
        MOE["Mixture of Experts (MoE)"]
        RL["Reasoning (DeepSeek-R1)"]
    end

    AT -- "Replaced by" --> SSM
    FFN -- "Sparse Version" --> MOE
    RL -- "Uses" --> MOE
```

- **Mamba/SSM**: Focuses on replacing the quadratic complexity of standard attention with linear-time state updates.
- **Mixture of Experts (MoE)**: Utilizes a `Router` to activate only a subset of parameters (experts) per token.
- **DeepSeek-R1**: Combines MoE with rule-based verifiers and specialized reinforcement learning to enhance reasoning.

Sources: [bonus/README.md:23-27](), [bonus/README.md:63-115](), [bonus/README.md:179-207]()

## How to Navigate
- To see a full list of all available visual guides and external links, visit **[Bonus Content Overview](#8.1)**.
- For technical deep-dives into how Mamba, MoE, and Quantization work at an architectural level, visit **[Advanced Architecture Guides](#8.2)**.

---

# Page: Bonus Content Overview

# Bonus Content Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bonus/2_deeplearningai.md](bonus/2_deeplearningai.md)
- [bonus/3_quantization.md](bonus/3_quantization.md)
- [bonus/4_mamba.md](bonus/4_mamba.md)
- [bonus/5_mixture_of_experts.md](bonus/5_mixture_of_experts.md)
- [bonus/6_stable_diffusion.md](bonus/6_stable_diffusion.md)
- [bonus/7_reasoning_llms.md](bonus/7_reasoning_llms.md)
- [bonus/8_deepseek_r1.md](bonus/8_deepseek_r1.md)
- [bonus/9_agents.md](bonus/9_agents.md)
- [bonus/README.md](bonus/README.md)
- [images/bonus_overview.png](images/bonus_overview.png)

</details>



The "Hands-On Large Language Models" codebase includes a dedicated `bonus/` directory containing visual and illustrative guides that extend the foundational concepts discussed in the book. These resources address the rapid growth of Language AI by exploring complex topics such as state-of-the-art architectures (Mamba, MoE), advanced reasoning (DeepSeek-R1), and autonomous systems (Agents) [bonus/README.md:1-12]().

## Visual Learning Ecosystem

The bonus content is designed to bridge the gap between theoretical understanding and technical implementation through highly animated and illustrative articles.

### 1. Transformer Internals and Short Course
A collaboration with DeepLearning.ai, this course provides an animated deep dive into transformer components [bonus/2_deeplearningai.md:1-3]().
*   **Key Components:** Tokenization strategies, embeddings, and self-attention [bonus/2_deeplearningai.md:11-13]().
*   **Advanced Attention:** Coverage of KV cache, multi-query attention (MQA), grouped query attention (GQA), and sparse attention [bonus/2_deeplearningai.md:12-12]().

### 2. Model Optimization: Quantization
This guide extends Chapters 7 and 12 of the book, focusing on reducing computational requirements for training and inference [bonus/3_quantization.md:5-7]().
*   **Methods:** Post-training quantization (PTQ) and quantization-aware training (QAT) [bonus/3_quantization.md:13-13]().
*   **Innovations:** BitNet and ternary parameters (3 values) [bonus/3_quantization.md:13-13]().

### 3. Alternative Architectures: Mamba and MoE
These guides provide alternatives to the standard decoder-only transformer architecture discussed in Chapter 3 [bonus/4_mamba.md:1-5](), [bonus/5_mixture_of_experts.md:1-3]().
*   **Mamba/SSM:** Introduces State Space Models as a fundamentally different approach to sequence modeling [bonus/4_mamba.md:5-5]().
*   **Mixture of Experts (MoE):** Explains how models like Mixtral or DeepSeek-R1 use specialized sub-networks (experts) and dynamic routing [bonus/5_mixture_of_experts.md:5-9]().

### 4. Reasoning and DeepSeek-R1
Focuses on the paradigm shift from "train-time compute" to "test-time compute" [bonus/7_reasoning_llms.md:5-5]().
*   **DeepSeek-R1:** An open-weights reasoning model using a Mixture-of-Experts architecture with 256 experts (8 activated per token) [bonus/8_deepseek_r1.md:1-13]().
*   **Verifiers:** Implementation of rule-based verifiers to ensure reasoning processes follow standards (e.g., code compilation checks) [bonus/8_deepseek_r1.md:9-9]().

### 5. LLM Agents
Extends Chapters 7 and 8 by exploring autonomous behavior [bonus/9_agents.md:1-3]().
*   **Components:** Tools, Memory, and Planning [bonus/9_agents.md:11-11]().
*   **MCP:** Deep dive into the **Model Context Protocol** for standardized tool-use [bonus/9_agents.md:15-15]().
*   **Collaboration:** Multi-agent systems working toward predefined goals [bonus/9_agents.md:23-23]().

## Architectural Data Flow: Reasoning and Tools

The following diagram illustrates the flow from a user query to an autonomous action using the concepts of Reasoning LLMs and Agents described in the bonus materials.

**Reasoning to Agent Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Prompt"]
        ThoughtProcess["Chain-of-Thought / Reasoning"]
    end

    subgraph "Code Entity Space"
        ReasoningLLM["DeepSeek-R1 (MoE Architecture)"]
        Verifier["Rule-based Verifier"]
        MCP_Server["Model Context Protocol (MCP) Server"]
        ToolRegistry["Tool/Function Registry"]
    end

    UserQuery --> ReasoningLLM
    ReasoningLLM --> ThoughtProcess
    ThoughtProcess --> Verifier
    Verifier -- "Validated Reasoning" --> MCP_Server
    MCP_Server --> ToolRegistry
    ToolRegistry -- "Execute Function" --> Action["External API / Shell"]
```
Sources: [bonus/7_reasoning_llms.md:5-9](), [bonus/8_deepseek_r1.md:9-13](), [bonus/9_agents.md:15-19]()

## Comparative Architecture Overview

The bonus content highlights several shifts in LLM design compared to the standard transformer.

| Topic | Primary Book Chapter | Bonus Focus | Key Code/Concept |
| :--- | :--- | :--- | :--- |
| **Quantization** | Ch 7 & 12 | Advanced PTQ/QAT | `BitNet`, `INT8` [bonus/3_quantization.md:13-13]() |
| **SSM** | Ch 3 | Alternatives to Attention | `Mamba`, `Jamba (Hybrid)` [bonus/4_mamba.md:5-9]() |
| **MoE** | Ch 3 | Sparse Activation | `Expert Routing`, `V-MoE` [bonus/5_mixture_of_experts.md:5-13]() |
| **Reasoning** | Ch 6 & 12 | Test-time compute | `Chain-of-Thought`, `DeepSeek-R1` [bonus/7_reasoning_llms.md:5-5]() |
| **Agents** | Ch 7 & 8 | Autonomy | `ReAct`, `MCP`, `Multi-Agent` [bonus/9_agents.md:3-23]() |

## Data Flow: Mixture of Experts Routing

The Mixture of Experts (MoE) architecture, used in models like DeepSeek-R1, modifies the standard feed-forward layer.

**MoE Routing Mechanism**
```mermaid
graph LR
    subgraph "Input Processing"
        Token["Input Token Embedding"]
    end

    subgraph "MoE Layer (Code Entity)"
        Router["Gating Network / Router"]
        Expert1["Expert_0 (FFN)"]
        Expert2["Expert_1 (FFN)"]
        ExpertN["Expert_255 (FFN)"]
        Aggregator["Weighted Sum / Aggregator"]
    end

    Token --> Router
    Router -- "Top-K Selection (e.g., K=8)" --> Expert1
    Router --> Expert2
    Router -.-> ExpertN
    Expert1 --> Aggregator
    Expert2 --> Aggregator
    ExpertN --> Aggregator
    Aggregator --> Output["Next Layer Hidden State"]
```
Sources: [bonus/5_mixture_of_experts.md:9-9](), [bonus/8_deepseek_r1.md:13-13]()

## Multimodal Extensions
While the book focuses on text, the bonus material includes "The Illustrated Stable Diffusion" and "Vision-Language Models" (V-MoE).
*   **CLIP:** Explains the bridge between image and text embeddings [bonus/6_stable_diffusion.md:3-7]().
*   **Diffusion:** Detail on how text prompts guide the image generation process via cross-attention [bonus/6_stable_diffusion.md:11-11]().

Sources:
* [bonus/README.md:1-28]()
* [bonus/2_deeplearningai.md:1-13]()
* [bonus/3_quantization.md:5-17]()
* [bonus/4_mamba.md:1-9]()
* [bonus/5_mixture_of_experts.md:1-15]()
* [bonus/6_stable_diffusion.md:1-15]()
* [bonus/7_reasoning_llms.md:1-11]()
* [bonus/8_deepseek_r1.md:1-15]()
* [bonus/9_agents.md:1-25]()

---

# Page: Advanced Architecture Guides

# Advanced Architecture Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bonus/3_quantization.md](bonus/3_quantization.md)
- [bonus/4_mamba.md](bonus/4_mamba.md)
- [bonus/5_mixture_of_experts.md](bonus/5_mixture_of_experts.md)
- [bonus/7_reasoning_llms.md](bonus/7_reasoning_llms.md)
- [bonus/8_deepseek_r1.md](bonus/8_deepseek_r1.md)
- [images/bonus_bitnet.png](images/bonus_bitnet.png)
- [images/bonus_deepseek1.png](images/bonus_deepseek1.png)
- [images/bonus_deepseek2.png](images/bonus_deepseek2.png)
- [images/bonus_int8.png](images/bonus_int8.png)
- [images/bonus_moe.png](images/bonus_moe.png)
- [images/bonus_reasoning1.png](images/bonus_reasoning1.png)
- [images/bonus_reasoning2.png](images/bonus_reasoning2.png)
- [images/bonus_ssm1.png](images/bonus_ssm1.png)
- [images/bonus_vmoe.png](images/bonus_vmoe.png)
- [images/deepseek.png](images/deepseek.png)
- [images/moe.png](images/moe.png)
- [images/reasoning.png](images/reasoning.png)

</details>



This guide provides a technical deep-dive into advanced Large Language Model (LLM) architectures that serve as alternatives or enhancements to the standard Transformer model. It covers State Space Models (Mamba), Mixture of Experts (MoE), Quantization techniques, and the specialized training paradigms behind reasoning models like DeepSeek-R1.

## State Space Models and Mamba

While the book focuses primarily on decoder-based Transformer models [bonus/4_mamba.md:5-5](), the Mamba architecture introduces a fundamentally different approach to sequence modeling using **State Space Models (SSMs)**. Unlike Transformers, which have a quadratic complexity relative to sequence length due to the attention mechanism, SSMs aim for linear scaling [bonus/4_mamba.md:1-5]().

### Hybrid Architectures
Modern implementations often utilize hybrid approaches. For example, the **Jamba** model combines Transformer blocks with Mamba blocks to leverage the strengths of both: the high-quality recall of attention and the efficiency of SSMs [bonus/4_mamba.md:9-9]().

**Sources:** [bonus/4_mamba.md:1-12]()

## Mixture of Experts (MoE)

Mixture of Experts is a technique that enhances Transformer decoders by replacing dense feed-forward network (FFN) layers with sparse layers containing multiple specialized sub-networks, known as "experts" [bonus/5_mixture_of_experts.md:5-5]().

### Gating and Routing Mechanism
A learned **Gating Network** (or Router) dynamically routes each input token to the most appropriate expert(s). This allows a model to have a massive total parameter count while keeping the "active" parameters (and thus computational cost) per token relatively low [bonus/5_mixture_of_experts.md:9-9]().

### Data Flow: From Input to Expert
The following diagram illustrates how a token is processed through an MoE layer, specifically highlighting the routing logic.

**MoE Token Routing Flow**
```mermaid
graph TD
    Input["Token Embedding"] --> Router["GatingMechanism / Router"]
    Router -->|"Top-k Selection"| GateLogic{"Select Experts"}
    GateLogic -->|"Route to Expert 1"| Expert1["Expert_FFN_1"]
    GateLogic -->|"Route to Expert 2"| Expert2["Expert_FFN_2"]
    GateLogic -->|"Route to Expert N"| ExpertN["Expert_FFN_N"]
    
    Expert1 --> Aggregator["Weighted Summation"]
    Expert2 --> Aggregator
    ExpertN --> Aggregator
    Aggregator --> Output["Layer Output"]

    subgraph "MoE Layer Logic"
    Router
    GateLogic
    Expert1
    Expert2
    ExpertN
    end
```

**Sources:** [bonus/5_mixture_of_experts.md:1-16](), [bonus/8_deepseek_r1.md:13-13]()

## Model Quantization

Quantization reduces the computational and memory requirements of LLMs by decreasing the precision of model weights and activations [bonus/3_quantization.md:7-7]().

| Technique | Description | Bit Depth |
| :--- | :--- | :--- |
| **INT8 Quantization** | Scales weights to 8-bit integers using a scale factor. | 8-bit |
| **Post-Training (PTQ)** | Quantizing a model after training is complete. | Variable |
| **Quantization-Aware (QAT)** | Simulating quantization during training to minimize error. | Variable |
| **BitNet** | A specialized architecture using ternary parameters. | 1.58-bit ({-1, 0, 1}) |

The BitNet approach allows for extremely efficient inference by replacing complex multiplications with simple additions [bonus/3_quantization.md:13-15]().

**Sources:** [bonus/3_quantization.md:1-17]()

## Reasoning Architectures (DeepSeek-R1)

Reasoning models represent a shift from **train-time compute** (scaling data and model size) to **test-time compute** (scaling inference through "thinking" steps) [bonus/7_reasoning_llms.md:5-5]().

### DeepSeek-R1 Implementation
DeepSeek-R1 is a reasoning LLM that rivals proprietary models like OpenAI's o1 [bonus/8_deepseek_r1.md:5-5](). It utilizes several advanced architectural and training choices:

1.  **Architecture:** A large Mixture-of-Experts (MoE) structure with **256 experts**, where only **8 experts** are activated per token [bonus/8_deepseek_r1.md:13-13]().
2.  **Training:** Uses **Rule-based Verifiers** to ensure the reasoning process follows standards, such as checking if generated code actually compiles [bonus/8_deepseek_r1.md:9-9]().
3.  **Chain-of-Thought (CoT):** Encourages the model to demonstrate an extensive reasoning process before providing the final answer [bonus/7_reasoning_llms.md:5-5]().

### System Architecture: Reasoning Pipeline
This diagram bridges the conceptual "Reasoning" process with the structural components of the DeepSeek-R1 architecture.

**DeepSeek-R1 Reasoning and MoE Architecture**
```mermaid
graph LR
    UserPrompt["User Prompt"] --> MoE_Router["Router (Top-8 Selection)"]
    
    subgraph "Sparse MoE Backbone (256 Experts)"
        MoE_Router --> E1["Expert 1"]
        MoE_Router --> E2["Expert 2"]
        MoE_Router --> E256["Expert 256"]
    end
    
    E1 & E2 & E256 --> HiddenState["Combined Hidden State"]
    HiddenState --> CoT_Gen["Chain-of-Thought Generation"]
    
    subgraph "Training / Verification Loop"
        CoT_Gen --> Verifier["RuleBasedVerifier"]
        Verifier -->|"Check: Code Compiles?"| Reward["RL Reward Signal"]
    end
    
    CoT_Gen --> FinalAns["Final Answer Output"]
```

**Sources:** [bonus/7_reasoning_llms.md:1-12](), [bonus/8_deepseek_r1.md:1-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bonus/README.md](bonus/README.md)
- [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb](chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb)
- [chapter08/Chapter 8 - Semantic Search.ipynb](chapter08/Chapter 8 - Semantic Search.ipynb)
- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)
- [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb](chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb)
- [images/bonus_overview.png](images/bonus_overview.png)
- [requirements.txt](requirements.txt)
- [requirements_min.txt](requirements_min.txt)

</details>



This glossary provides technical definitions and code references for the core concepts, model architectures, and training methodologies implemented in the [Hands-On Large Language Models](https://github.com/HandsOnLLM/Hands-On-Large-Language-Models) repository. It serves as a bridge between the mathematical theory of Large Language Models and their practical implementation using libraries such as `transformers`, `sentence-transformers`, and `trl`.

## 1. Tokenization and Embeddings

Concepts related to how text is transformed into numerical formats that neural networks can process.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Token** | The basic unit of text processed by an LLM, which can be a word, subword, or character. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:62-63]() |
| **Vocabulary** | The fixed set of unique tokens a model was trained to recognize. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:161-163]() |
| **Embedding** | A high-dimensional vector representation of a token or sequence that captures semantic meaning. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:10-11]() |
| **Contextualized Embedding** | Embeddings where the vector for a token changes based on surrounding words (e.g., BERT outputs). | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:62-63]() |
| **Pooling** | The process of collapsing multiple token embeddings into a single vector (e.g., Mean Pooling). | [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:187-188]() |

**Sources:** [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1-200](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:180-200]()

## 2. Model Architectures and Components

This section defines the structural elements of the Transformer models used throughout the codebase.

### Transformer Logic Flow: Text to Hidden States
The following diagram illustrates the data flow from raw text input to the final hidden states using `transformers` library components.

**Diagram: Input Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Text String"]
    end

    subgraph "Code Entity Space"
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModel.from_pretrained()"]
        EmbedLayer["model.get_input_embeddings()"]
        HiddenStates["last_hidden_state"]
    end

    InputText --> Tokenizer
    Tokenizer -->|"input_ids"| EmbedLayer
    EmbedLayer -->|"token_embeddings"| Model
    Model --> HiddenStates
```
**Sources:** [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63](), [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:1-50]()

### Key Architectural Terms
*   **Attention Head**: A component of the Multi-Head Attention mechanism that allows the model to focus on different parts of the input sequence simultaneously [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:34-35]().
*   **Causal LM**: A generative model (like Phi-3) that predicts the next token based only on previous tokens [chapter01/Chapter 1 - Introduction to Language Models.ipynb:32-33]().
*   **Representation Model**: An encoder-only model (like BERT or RoBERTa) used for extracting semantic features rather than generating text [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:9-10]().

## 3. Training and Fine-tuning Techniques

The codebase focuses on efficient adaptation of pre-trained models.

*   **SFT (Supervised Fine-Tuning)**: The first stage of instruction tuning where a model is trained on prompt-response pairs [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:59-60]().
*   **QLoRA (Quantized LoRA)**: An efficient fine-tuning technique using 4-bit quantization via `bitsandbytes` and Low-Rank Adapters via `peft` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:43-50]().
*   **DPO (Direct Preference Optimization)**: A technique to align LLMs with human preferences without the complexity of RLHF [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:43-45]().
*   **MNR Loss (Multiple Negatives Ranking Loss)**: A loss function used in `sentence-transformers` for training embedding models with only positive pairs [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:41-43]().

**Sources:** [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:40-60](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:40-52]()

## 4. Retrieval and Search (RAG)

Concepts used in Chapter 8 for building Retrieval-Augmented Generation systems.

### RAG System Architecture
This diagram maps the RAG workflow to the specific classes and libraries used in the `Chapter 8` implementation.

**Diagram: RAG Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["User Question"]
        Context["Retrieved Documents"]
    end

    subgraph "Code Entity Space"
        VectorDB["faiss.IndexFlatL2"]
        Retriever["langchain_community.vectorstores.FAISS"]
        Embedder["cohere.Client.embed"]
        LLM["llama_cpp.Llama"]
    end

    UserQuery --> Embedder
    Embedder -->|"query_vector"| VectorDB
    VectorDB --> Retriever
    Retriever --> Context
    Context --> LLM
    UserQuery --> LLM
    LLM -->|"Final Answer"| Output["Response"]
```
**Sources:** [chapter08/Chapter 8 - Semantic Search.ipynb:48-54](), [chapter08/Chapter 8 - Semantic Search.ipynb:82-90](), [chapter08/Chapter 8 - Semantic Search.ipynb:163-170]()

### Retrieval Terms
*   **Dense Retrieval**: Using vector embeddings and similarity metrics (like Cosine Similarity) to find relevant documents [chapter08/Chapter 8 - Semantic Search.ipynb:62-63]().
*   **BM25**: A lexical search algorithm that ranks documents based on the appearance of query terms [chapter08/Chapter 8 - Semantic Search.ipynb:50-51]().
*   **Reranking**: A second-stage retrieval process where a more powerful model (e.g., Cohere Rerank) scores the top-K results from the first stage [chapter08/Chapter 8 - Semantic Search.ipynb:50-51]().

## 5. Abbreviations and Jargon

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BPE** | Byte Pair Encoding | A subword tokenization method used by GPT models [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:33-34](). |
| **PEFT** | Parameter-Efficient Fine-Tuning | Methods to tune models by updating only a small subset of parameters [requirements.txt:40-40](). |
| **TRL** | Transformer Reinforcement Learning | The library used for SFT and DPO training [requirements.txt:39-39](). |
| **MTEB** | Massive Text Embedding Benchmark | The standard evaluation suite for embedding models [requirements.txt:43-43](). |
| **FAISS** | Facebook AI Similarity Search | A library for efficient similarity search and clustering of dense vectors [requirements.txt:27-27](). |

**Sources:** [requirements.txt:1-44](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:30-40]()
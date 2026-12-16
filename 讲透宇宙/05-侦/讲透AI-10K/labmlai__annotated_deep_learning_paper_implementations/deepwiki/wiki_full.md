# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.labml.yaml](.labml.yaml)
- [docs/index.html](docs/index.html)
- [docs/sitemap.xml](docs/sitemap.xml)
- [docs/transformers/index.html](docs/transformers/index.html)
- [labml_nn/__init__.py](labml_nn/__init__.py)
- [labml_nn/transformers/__init__.py](labml_nn/transformers/__init__.py)
- [readme.md](readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



LabML Neural Networks (labml_nn) is a collection of annotated PyTorch implementations of deep learning research papers, designed to make complex algorithms more accessible and understandable. This repository provides clear, educational implementations with extensive documentation rendered as side-by-side formatted notes, rather than optimized production code.

The repository covers a wide range of deep learning topics, including transformers, diffusion models, GANs, reinforcement learning algorithms, optimizers, and normalization techniques. Each implementation closely follows the original research paper while adding explanatory comments and documentation.

For information about installation and setup, see [Installation and Setup](#1.1).

## Repository Structure

The labml_nn repository is organized into modules based on algorithm families. Each module contains implementation files, experiment examples, and documentation.

**Repository Architecture Diagram**

```mermaid
flowchart TD
    Root["labml_nn"] --> Transformers["transformers/"]
    Root --> Diffusion["diffusion/"]
    Root --> GANs["gan/"]
    Root --> RL["rl/"]
    Root --> Optimizers["optimizers/"]
    Root --> Normalization["normalization/"]
    Root --> FineTuning["lora/"]
    Root --> Graphs["graphs/"]
    Root --> Recurrent["lstm/ & hypernetworks/"]
    Root --> Others["Other specialized networks"]
    
    Transformers --> MHA["mha.py (MultiHeadAttention)"]
    Transformers --> Models["models.py (Encoder/Decoder)"]
    Transformers --> Variants["Various transformer variants"]
    
    Variants --> XL["xl/ (TransformerXL)"]
    Variants --> Switch["switch/ (SwitchTransformer)"]
    Variants --> GPT["gpt/ (GPT Architecture)"]
    Variants --> RETRO["retro/ (RETRO)"]
    Variants --> ViT["vit/ (Vision Transformer)"]
    
    Diffusion --> DDPM["ddpm/ (DDPM)"]
    Diffusion --> StableDiffusion["stable_diffusion/"]
    
    GANs --> Original["original/ (Original GAN)"]
    GANs --> CycleGAN["cycle_gan/ (CycleGAN)"]
    GANs --> StyleGAN["stylegan/ (StyleGAN2)"]
```

Sources: [labml_nn/__init__.py:1-153](), [readme.md:1-150]()

## Implementation Philosophy

Each implementation in labml_nn follows a consistent structure:

1. **Clear implementation code** with detailed comments
2. **Educational focus** prioritizing readability over performance optimizations
3. **Experiment examples** demonstrating usage
4. **Documentation** that explains the algorithm alongside the code

Every module is designed to be self-contained, allowing users to understand and use each algorithm independently.

## Documentation System

The repository features a comprehensive documentation system that renders the code with annotations as side-by-side formatted notes, available in multiple languages.

**Documentation Generation Flow**

```mermaid
flowchart LR
    SourceCode["Python Source Files\nwith Docstrings"] --> DocGen["Documentation\nGenerator"]
    DocGen --> HTML["HTML Documentation"]
    DocGen --> XML["docs/sitemap.xml"]
    
    HTML --> Translations
    Translations --> EN["English (original)\nnn.labml.ai"]
    Translations --> ZH["Chinese\nnn.labml.ai/zh/"]
    Translations --> JA["Japanese\nnn.labml.ai/ja/"]
```

Sources: [docs/sitemap.xml:1-1388](), [docs/index.html:1-221]()

## Major Component Categories

### Transformer Architectures

The transformers module is the largest component of the repository, implementing the original transformer architecture and numerous variants.

**Transformer Components and Variants**

```mermaid
flowchart TD
    TransformerBase["Transformer Core\n(transformers/)"] --> Components["Core Components"]
    TransformerBase --> Models["Model Architectures"]
    TransformerBase --> Variants["Specialized Variants"]
    
    Components --> MHA["MultiHeadAttention\n(mha.py)"]
    Components --> FFN["FeedForward\n(feed_forward.py)"]
    Components --> PE["PositionalEncoding\n(positional_encoding.py)"]
    
    Models --> Encoder["Encoder\n(models.py)"]
    Models --> Decoder["Decoder\n(models.py)"]
    Models --> EncoderDecoder["EncoderDecoder\n(models.py)"]
    Models --> AutoRegressive["AutoregressiveModel\n(models.py)"]
    
    Variants --> XL["TransformerXL\n(xl/)"]
    Variants --> Switch["SwitchTransformer\n(switch/)"]
    Variants --> Feedback["FeedbackTransformer\n(feedback/)"]
    Variants --> RoPE["RotaryPositionalEmbedding\n(rope/)"]
    Variants --> ALiBi["AttentionLinearBiases\n(alibi/)"]
    Variants --> RETRO["RETRO\n(retro/)"]
    Variants --> ViT["VisionTransformer\n(vit/)"]
    Variants --> GPT["GPTArchitecture\n(gpt/)"]
```

Sources: [labml_nn/transformers/__init__.py:1-110](), [docs/transformers/index.html:1-171]()

### Generative Models

The repository provides implementations of various generative models, including GANs and diffusion-based models.

**Generative Model Hierarchy**

```mermaid
flowchart TD
    GenerativeModels["Generative Models"] --> GANs["Generative Adversarial Networks\n(gan/)"]
    GenerativeModels --> DiffusionModels["Diffusion Models\n(diffusion/)"]
    
    GANs --> GAN["Original GAN\n(original/)"]
    GANs --> DCGAN["DCGAN\n(dcgan/)"]
    GANs --> CycleGAN["CycleGAN\n(cycle_gan/)"]
    GANs --> WGAN["WassersteinGAN\n(wasserstein/)"]
    GANs --> StyleGAN["StyleGAN2\n(stylegan/)"]
    
    DiffusionModels --> DDPM["DDPM\n(ddpm/)"]
    DiffusionModels --> StableDiffusion["StableDiffusion\n(stable_diffusion/)"]
    
    StableDiffusion --> LatentDiffusion["LatentDiffusion\n(latent_diffusion.py)"]
    StableDiffusion --> DDIM["DDIM\n(sampler/ddim.py)"]
    StableDiffusion --> UNet["UNet\n(model/unet.py)"]
```

Sources: [labml_nn/__init__.py:57-70](), [readme.md:54-67]()

### Training Infrastructure

The repository includes implementations of optimizers, normalization techniques, and experimental setups.

| Category | Components | Key Files |
|----------|------------|-----------|
| **Optimizers** | Adam, AMSGrad, RAdam, AdaBelief, Noam | optimizers/adam.py, optimizers/amsgrad.py, etc. |
| **Normalization** | BatchNorm, LayerNorm, GroupNorm, InstanceNorm | normalization/batch_norm/, normalization/layer_norm/, etc. |
| **Experiment Configs** | NLP Autoregression, MNIST, CIFAR10 | experiments/nlp_autoregression.py, experiments/mnist.py, etc. |

Sources: [labml_nn/__init__.py:107-123](), [readme.md:104-120]()

### Fine-tuning Techniques

The repository implements techniques for efficiently fine-tuning large pre-trained models, with a focus on parameter-efficient methods.

**Fine-tuning Methods**

```mermaid
flowchart TD
    FineTuning["Fine-tuning Techniques"] --> LoRA["Low-Rank Adaptation\n(lora/)"]
    FineTuning --> Distillation["Knowledge Distillation\n(distillation/)"]
    
    LoRA --> LoRALinear["LoRA Linear Layer"]
    LoRA --> LoRAEmbedding["LoRA Embedding"]
    LoRA --> LoRAGPT2["GPT2 with LoRA\n(lora/gpt2.py)"]
    
    Distillation --> Teacher["Teacher Model\n(large.py)"]
    Distillation --> Student["Student Model\n(small.py)"]
```

Sources: [labml_nn/__init__.py:50](), [readme.md:47]()

## Extensibility and Usage

The labml_nn library is designed to be both educational and practically useful. Users can:

1. **Study the implementations** to understand algorithms
2. **Run the experiment examples** to see algorithms in action
3. **Use components** in their own projects by installing the package via pip
4. **Extend the implementations** for research or applications

The repository is actively maintained, with new implementations added regularly. Users can follow the project on GitHub or Twitter for updates.

Sources: [setup.py:1-44](), [readme.md:145-149]()

## Package Dependencies

The library has the following main dependencies:

- PyTorch (`torch`)
- TorchText (`torchtext`) 
- TorchVision (`torchvision`)
- LabML (`labml`) - For experiment tracking
- einops - For tensor operations
- numpy - For numerical operations
- Other specialized libraries depending on the algorithm

Sources: [setup.py:23-30](), [requirements.txt:1-13]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.labml.yaml](.labml.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers the installation process and initial setup of the `labml_nn` library, which provides annotated implementations of deep learning papers. For information about the documentation system itself, see [Documentation System](#1.2).

## Overview of labml_nn Package

The `labml_nn` package is a collection of PyTorch implementations of various deep learning algorithms and architectures with detailed annotations. These implementations are designed to be educational, with side-by-side notes explaining the code.

```mermaid
flowchart TD
    A["labml_nn Package"] --> B["Paper Implementations"]
    A --> C["Installation Methods"]
    
    B --> B1["Transformers"]
    B --> B2["GANs"]
    B --> B3["Diffusion Models"]
    B --> B4["Reinforcement Learning"]
    B --> B5["Other Architectures"]
    
    C --> C1["pip install"]
    C --> C2["From Source"]
```

Sources: [setup.py:6-44]()

## Installation Methods

You can install the `labml_nn` package using pip or by cloning the repository and installing from source.

### Installing with pip

The simplest method is to install directly from PyPI:

```
pip install labml-nn
```

This will install the package and all its required dependencies.

Sources: [setup.py:6-44]()

### Installing from source

For the latest version or for development:

1. Clone the repository:
   ```
   git clone https://github.com/labmlai/annotated_deep_learning_paper_implementations.git
   ```

2. Navigate to the cloned directory:
   ```
   cd annotated_deep_learning_paper_implementations
   ```

3. Install the package and dependencies:
   ```
   pip install -e .
   ```

The `-e` flag installs the package in editable mode, which is useful for development.

Sources: [setup.py:6-44]()

## Dependencies

The `labml_nn` package depends on several other libraries. Here's a breakdown of the requirements:

### Core Dependencies

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| torch | 1.10 | PyTorch - deep learning framework |
| torchvision | 0.11 | Computer vision utilities for PyTorch |
| torchtext | 0.11 | Text processing utilities for PyTorch |
| labml | 0.4.147 | Experiment tracking toolkit |
| labml-helpers | 0.4.84 | Helper utilities for labml |
| numpy | 1.19 | Numerical computing |
| einops | 0.3.0 | Tensor operations simplification |

### Optional Dependencies

These dependencies are required for specific implementations:

| Dependency | Used For |
|------------|----------|
| matplotlib | Visualizations |
| gym[atari] | Reinforcement learning environments |
| opencv-python | Computer vision processing |
| Pillow | Image processing |
| faiss | Efficient similarity search |
| fairscale | Distributed training |

```mermaid
flowchart TD
    A["Dependencies Structure"] --> B["Core Dependencies"]
    A --> C["Implementation-Specific"]
    
    B --> B1["torch"]
    B --> B2["labml"]
    B --> B3["labml-helpers"]
    B --> B4["numpy"]
    B --> B5["einops"]
    
    C --> C1["matplotlib - Visualizations"]
    C --> C2["gym[atari] - RL"]
    C --> C3["opencv & Pillow - Vision"]
    C --> C4["faiss - kNN models"]
    C --> C5["fairscale - Distributed"]
```

Sources: [setup.py:23-30](), [requirements.txt:1-12]()

## Project Structure

When working with the labml_nn codebase, you'll encounter the following directory structure:

| Directory | Purpose |
|-----------|---------|
| labml_nn/ | Main implementation code |
| labml_nn/transformers/ | Transformer model implementations |
| labml_nn/diffusion/ | Diffusion model implementations |
| labml_nn/gan/ | GAN implementations |
| labml_nn/rl/ | Reinforcement learning algorithms |
| labml_nn/optimizers/ | Optimization algorithms |
| docs/ | Generated documentation |

Many implementations include Python notebook versions that demonstrate the usage of the implementations.

Sources: [setup.py:18-22](), [.gitignore:1-19]()

## Setting Up the Environment

### Development Environment Setup

If you're planning to contribute or modify the implementations, here's how to set up a development environment:

1. Create and activate a virtual environment (recommended):
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Clone the repository (if not done already):
   ```
   git clone https://github.com/labmlai/annotated_deep_learning_paper_implementations.git
   cd annotated_deep_learning_paper_implementations
   ```

3. Install all development dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Install the package in editable mode:
   ```
   pip install -e .
   ```

Sources: [setup.py:6-44](), [requirements.txt:1-12]()

### Configuration

Optionally, you can configure tracking settings using the `.labml.yaml` file. This affects how experimental metrics are tracked and logged.

Sources: [.labml.yaml:1-22]()

## Basic Usage

After installing the package, you can import specific implementations from the library. Here's how you might use it:

```python
# Import a specific model implementation
from labml_nn.transformers.basic import Encoder, Decoder

# Import optimization algorithms
from labml_nn.optimizers.adam import Adam

# Import training components
from labml_nn.experiments.nlp_autoregression import NLPAutoRegressionConfigs
```

Most implementations include examples showing how to train and evaluate the models.

```mermaid
flowchart LR
    A["User Code"] --> B["import labml_nn"]
    B --> C["Access Models"]
    B --> D["Access Utilities"]
    
    C --> C1["from labml_nn.transformers.basic import Encoder"]
    C --> C2["from labml_nn.diffusion.ddpm import DenoiseDiffusion"]
    C --> C3["from labml_nn.gan.dcgan import Generator"]
    
    D --> D1["from labml_nn.optimizers.adam import Adam"]
    D --> D2["from labml_nn.experiments import Experiment"]
```

## Integration with labml

The `labml_nn` package works together with the `labml` package, which provides experiment tracking and logging functionality. This integration allows you to:

1. Track metrics during training
2. Visualize results
3. Save and load models
4. Generate reports

For more details on these capabilities, refer to the main documentation.

Sources: [setup.py:23-30](), [.labml.yaml:1-22]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.html](docs/index.html)
- [docs/papers.json](docs/papers.json)
- [docs/sitemap.xml](docs/sitemap.xml)
- [docs/transformers/index.html](docs/transformers/index.html)
- [docs/transformers/primer_ez/readme.html](docs/transformers/primer_ez/readme.html)
- [docs/zh/index.html](docs/zh/index.html)
- [docs/zh/lora/experiment.html](docs/zh/lora/experiment.html)
- [docs/zh/lora/gpt2.html](docs/zh/lora/gpt2.html)
- [docs/zh/lora/index.html](docs/zh/lora/index.html)
- [docs/zh/sitemap.xml](docs/zh/sitemap.xml)
- [labml_nn/__init__.py](labml_nn/__init__.py)
- [labml_nn/transformers/__init__.py](labml_nn/transformers/__init__.py)
- [labml_nn/transformers/primer_ez/readme.md](labml_nn/transformers/primer_ez/readme.md)
- [readme.md](readme.md)
- [translate_cache/__init__.zh.json](translate_cache/__init__.zh.json)
- [translate_cache/lora/experiment.zh.json](translate_cache/lora/experiment.zh.json)
- [translate_cache/lora/gpt2.zh.json](translate_cache/lora/gpt2.zh.json)
- [utils/papers_list.py](utils/papers_list.py)

</details>



This page describes the documentation generation and management system used in the repository. This system transforms annotated source code into comprehensive, multi-language documentation with side-by-side code and explanations. If you're looking for information about the actual implementations of machine learning algorithms, see the respective algorithm documentation pages.

## Overview

The labml_nn documentation system converts annotated Python source code into a readable, navigable website (https://nn.labml.ai) with side-by-side code and explanations. This approach allows developers to maintain a single source of truth while producing detailed documentation that helps readers understand complex machine learning algorithm implementations.

```mermaid
flowchart TD
    A["Annotated Python Source Files"] -->|"Documentation Generator"| B["HTML Documentation"]
    A -->|"Extraction of Paper References"| C["papers.json"]
    B -->|"Generates"| D["Main Website (English)"]
    B -->|"Translation"| E["Translated Websites"]
    
    subgraph "Documentation Website"
        D
        E -->|"Chinese"| F["nn.labml.ai/zh/"]
        E -->|"Japanese"| G["nn.labml.ai/ja/"]
    end
    
    C -.->|"References"| D
```

Sources: [docs/sitemap.xml:1-1467](), [labml_nn/__init__.py:1-153](), [docs/index.html:1-221]()

## Documentation Format

The documentation follows a consistent format that presents code alongside explanations to help readers understand the implementation details.

### Side-by-Side Format

The documentation displays explanations on the left and corresponding code on the right, allowing readers to follow the implementation while reading the explanation.

```mermaid
flowchart LR
    subgraph "Documentation Page"
        A["Documentation Section"] --- B["Code Section"]
        
        subgraph "A"
            C["Explanation Text"]
            D["Mathematical Notation"]
            E["References to Papers"]
        end
        
        subgraph "B"
            F["Source Code"]
            G["Line Numbers"]
            H["Syntax Highlighting"]
        end
    end
```

Sources: [docs/index.html:45-175](), [docs/transformers/index.html:44-125]()

### Content Organization

The documentation is organized hierarchically by topics, with each implementation having its own section. This structure makes it easy to navigate and find specific implementations.

```mermaid
flowchart TD
    A["Main Index"] --> B["Topic Categories"]
    B --> C["Specific Implementations"]
    C --> D["Implementation Details"]
    
    subgraph "Example Path"
        E["index.html"] --> F["transformers/index.html"]
        F --> G["transformers/mha.html"]
    end
```

Sources: [docs/sitemap.xml:1-1467](), [docs/index.html:72-169](), [docs/transformers/index.html:73-116]()

## Documentation Generation

The documentation is generated from specially formatted Python source code with detailed docstrings that use markdown formatting. This allows the code and documentation to be maintained together.

### Source Code Annotation Format

The source code contains docstrings that serve as the basis for the documentation. These docstrings use markdown formatting for rich text features.

Example annotation pattern:
```
"""
# Title

This is a description of what the module/class/function does.

## Subtitle

More detailed explanation with:
- Bullet points
- Mathematical formulas
- Links to papers
"""
```

Sources: [labml_nn/transformers/__init__.py:1-110](), [labml_nn/__init__.py:1-153]()

### Documentation Generation Process

The documentation is generated using a custom tool that extracts docstrings and code, formats them, and produces HTML files.

```mermaid
flowchart TD
    A["Annotated Python Files"] -->|"Extract Docstrings"| B["Markdown Content"]
    A -->|"Extract Code"| C["Code Snippets"]
    B -->|"Process Markdown"| D["HTML Documentation"]
    C -->|"Syntax Highlighting"| E["Highlighted Code"]
    D --> F["Combined HTML Page"]
    E --> F
    F -->|"Generate"| G["Static Website Files"]
```

Sources: [utils/papers_list.py:1-93](), [docs/index.html:1-221]()

## Multi-Language Support

The documentation system supports multiple languages, allowing users to read the documentation in their preferred language.

### Translation Process

Documentation is translated into multiple languages (currently Chinese and Japanese) using a combination of automated translation and manual review.

```mermaid
flowchart TD
    A["English Documentation"] -->|"Translation Process"| B["Translation Cache Files"]
    B -->|"Generate"| C["Translated HTML Files"]
    
    subgraph "Translation System"
        D["Original Source Files"] --> E["Extract Translatable Text"]
        E --> F["Translation Cache"]
        F --> G["Generate Translated Documents"]
    end
    
    C -->|"Chinese"| H["docs/zh/"]
    C -->|"Japanese"| I["docs/ja/"]
```

Sources: [translate_cache/__init__.zh.json:1-52](), [docs/zh/sitemap.xml:1-558](), [docs/zh/index.html:1-221](), [docs/zh/lora/index.html:1-384]()

### Language Navigation

The website provides easy navigation between different language versions of the same page, allowing users to switch languages as needed.

Sources: [labml_nn/__init__.py:17-22](), [docs/index.html:72-79](), [docs/zh/index.html:77-79]()

## Paper Reference System

The documentation system includes a mechanism to link implementations to the original research papers they are based on.

### Paper Reference Collection

A utility script extracts paper references (arXiv IDs) from source code comments and generates a JSON file mapping these references to the relevant documentation pages.

```mermaid
flowchart TD
    A["Source Code with ArXiv References"] -->|"Extract References"| B["Collect Paper IDs"]
    B -->|"Group by Paper"| C["Map Papers to Pages"]
    C -->|"Generate"| D["papers.json"]
    D -->|"Used by"| E["Documentation Website"]
```

Sources: [utils/papers_list.py:1-93](), [docs/papers.json:1-192]()

### Paper Reference Format

Paper references in source code follow a consistent format, making it easy to extract and link to the original papers:

```
# Implementation of [Paper Title](https://arxiv.org/abs/XXXX.XXXXX)
```

Sources: [utils/papers_list.py:11-16](), [labml_nn/transformers/__init__.py:46-109]()

## Documentation Infrastructure

The documentation is built and published as a static website, making it fast and reliable.

### File Structure

The documentation system produces a structured set of HTML files organized by topic, with special index files for navigation.

```mermaid
flowchart TD
    A["Repository Root"] --> B["labml_nn/"]
    A --> C["docs/"]
    
    B --> D["Algorithm Implementations"]
    C --> E["HTML Documentation"]
    C --> F["sitemap.xml"]
    C --> G["papers.json"]
    C --> H["Language Directories"]
    
    H --> I["docs/zh/"]
    H --> J["docs/ja/"]
```

Sources: [docs/sitemap.xml:1-1467](), [readme.md:1-150](), [docs/index.html:1-221]()

### Sitemap Generation

The documentation system generates sitemap files for each language, helping search engines index the content correctly.

Sources: [docs/sitemap.xml:1-1467](), [docs/zh/sitemap.xml:1-558]()

## Integration with Development Workflow

The documentation system is integrated into the development workflow, ensuring that code and documentation remain synchronized.

```mermaid
flowchart LR
    A["Code Development"] --> B["Add/Update Documentation"]
    B --> C["Generate Documentation"]
    C --> D["Review Changes"]
    D --> E["Publish Website"]
    
    subgraph "Development Process"
        A
        B
    end
    
    subgraph "Documentation Process"
        C
        D
        E
    end
```

Sources: [readme.md:1-150](), [utils/papers_list.py:73-92]()

## Documentation Features

The documentation includes several features that enhance the reading experience.

### Mathematical Notation

The documentation supports LaTeX-style mathematical notation using KaTeX, allowing complex mathematical formulas to be displayed correctly.

Sources: [docs/index.html:26-27](), [docs/zh/lora/index.html:27-27]()

### Code Highlighting

The documentation includes syntax highlighting for code snippets, making them easier to read and understand.

Sources: [docs/index.html:173-174](), [docs/transformers/index.html:120-123]()

### Interactive Elements

The documentation includes some interactive elements like image zoom and navigation enhancements.

Sources: [docs/index.html:180-218](), [docs/transformers/index.html:130-168]()

## Conclusion

The documentation system provides a comprehensive, maintainable, and accessible way to document machine learning algorithm implementations. By keeping code and documentation together, it ensures that they remain synchronized, while the side-by-side presentation helps readers understand the implementation details more easily.

---

# Page: Transformer Architectures

# Transformer Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/basic/autoregressive_experiment.html](docs/transformers/basic/autoregressive_experiment.html)
- [docs/transformers/feedback/experiment.html](docs/transformers/feedback/experiment.html)
- [docs/transformers/mha.html](docs/transformers/mha.html)
- [docs/transformers/models.html](docs/transformers/models.html)
- [docs/transformers/positional_encoding.html](docs/transformers/positional_encoding.html)
- [labml_nn/normalization/deep_norm/experiment.ipynb](labml_nn/normalization/deep_norm/experiment.ipynb)
- [labml_nn/transformers/basic/autoregressive_experiment.ipynb](labml_nn/transformers/basic/autoregressive_experiment.ipynb)
- [labml_nn/transformers/basic/autoregressive_experiment.py](labml_nn/transformers/basic/autoregressive_experiment.py)
- [labml_nn/transformers/feedback/__init__.py](labml_nn/transformers/feedback/__init__.py)
- [labml_nn/transformers/feedback/experiment.py](labml_nn/transformers/feedback/experiment.py)
- [labml_nn/transformers/label_smoothing_loss.py](labml_nn/transformers/label_smoothing_loss.py)
- [labml_nn/transformers/mha.py](labml_nn/transformers/mha.py)
- [labml_nn/transformers/models.py](labml_nn/transformers/models.py)
- [labml_nn/transformers/positional_encoding.py](labml_nn/transformers/positional_encoding.py)
- [labml_nn/transformers/relative_mha.py](labml_nn/transformers/relative_mha.py)
- [labml_nn/transformers/utils.py](labml_nn/transformers/utils.py)

</details>



This page provides an overview of the transformer architectures implemented in the `labml_nn` repository. It covers the core transformer components, different variants, and how these components interact to form complete models for natural language processing tasks.

The document focuses on the implementation details of transformers rather than theoretical foundations. For information about training transformer models, see the training infrastructure section [Training Infrastructure](#7).

## Core Transformer Architecture

The transformer architecture, introduced in the "Attention Is All You Need" paper, relies on self-attention mechanisms instead of recurrence or convolution. The implementation in this repository follows the original architecture with some variations.

```mermaid
flowchart TD
    subgraph "Transformer Components"
        A["MultiHeadAttention"] --> B["TransformerLayer"]
        C["PositionalEncoding"] --> D["Embeddings"]
        E["FeedForward"] --> B
        D --> F["EncoderDecoder"]
        B --> G["Encoder"]
        B --> H["Decoder"]
        G --> F
        H --> F
    end
    subgraph "Variants"
        F --- I["AutoregressiveTransformer"]
        F --- J["FeedbackTransformer"]
    end
```

Sources: [labml_nn/transformers/mha.py:69-206](), [labml_nn/transformers/models.py:24-207]()

## Multi-Head Attention

Multi-Head Attention is a core component of transformer architectures that enables the model to focus on different parts of the input sequence simultaneously.

```mermaid
flowchart TB
    subgraph "MultiHeadAttention"
        A["Queries (Q)"] --> D["Scaled Dot-Product\nAttention"]
        B["Keys (K)"] --> D
        C["Values (V)"] --> D
        
        D --> E["Attention Outputs"]
        E --> G["Concatenate Heads"]
        G --> H["Linear Projection"]
        
        D -.-> F["Attention Weights"]
    end
    
    subgraph "Implementation Classes"
        MHA["MultiHeadAttention"] --> PMHA["PrepareForMultiHeadAttention"]
        MHA --> AP["attention_projection"]
        MHA --> GS["get_scores"]
    end
```

The implementation consists of the following components:

1. **PrepareForMultiHeadAttention**: Prepares query, key, and value vectors for attention computation
2. **MultiHeadAttention**: The main class that implements the multi-head attention mechanism

### Implementation Details

```
MultiHeadAttention(heads, d_model, dropout_prob=0.1, bias=True)
├── query = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
├── key = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
├── value = PrepareForMultiHeadAttention(d_model, heads, d_k, bias)
└── forward(query, key, value, mask=None)
    ├── Compute attention scores: Q·K^T / sqrt(d_k)
    ├── Apply mask (if provided)
    ├── Apply softmax to get attention weights
    └── Compute weighted values and project back
```

Key parameters:
- `heads`: Number of attention heads
- `d_model`: Model dimension
- `d_k`: Dimension per head (d_model / heads)
- `dropout_prob`: Dropout probability

Sources: [labml_nn/transformers/mha.py:33-66](), [labml_nn/transformers/mha.py:69-206]()

## Transformer Layers

The transformer architecture consists of encoder and decoder layers. Each layer has its own set of components.

```mermaid
flowchart TB
    subgraph "TransformerLayer"
        A["Input"] --> B["LayerNorm"]
        B --> C["Self-Attention"]
        C --> D["Add & Dropout"]
        
        subgraph "Decoder Only"
            D --> E["LayerNorm"]
            E --> F["Source Attention"]
            F --> G["Add & Dropout"]
            G --> H["LayerNorm"]
        end
        
        subgraph "Both Encoder & Decoder"
            D --> H["LayerNorm"]
            H --> I["FeedForward"]
            I --> J["Add & Dropout"]
        end
        
        J --> K["Output"]
    end
```

### Encoder

The encoder consists of multiple identical layers, each containing:
1. Multi-Head Self-Attention mechanism
2. Position-wise Feed-Forward Network

### Decoder

The decoder is similar to the encoder but includes an additional attention layer:
1. Masked Multi-Head Self-Attention mechanism
2. Multi-Head Attention over encoder output
3. Position-wise Feed-Forward Network

Sources: [labml_nn/transformers/models.py:60-128](), [labml_nn/transformers/models.py:131-150](), [labml_nn/transformers/models.py:153-172]()

## Positional Encoding

Since transformers do not have recurrence or convolution, they need positional encoding to incorporate sequence order information.

```mermaid
flowchart LR
    subgraph "PositionalEncoding Types"
        A["Fixed Sinusoidal\nPositionalEncoding"] 
        B["Learned\nPositionalEncoding"]
    end
    
    subgraph "Implementation"
        A --> C["get_positional_encoding()"]
        B --> D["EmbeddingsWithLearnedPositionalEncoding"]
        C --> E["EmbeddingsWithPositionalEncoding"]
    end
    
    subgraph "Usage"
        E --> F["Embeddings + PE"]
        D --> F
        F --> G["Transformer Input"]
    end
```

The repository implements two types of positional encodings:

1. **Fixed Sinusoidal Positional Encoding**: Uses sine and cosine functions of different frequencies
   ```
   PE_{pos, 2i} = sin(pos / 10000^{2i/d_model})
   PE_{pos, 2i+1} = cos(pos / 10000^{2i/d_model})
   ```

2. **Learned Positional Encoding**: Embeddings that are learned during training

Sources: [labml_nn/transformers/positional_encoding.py:30-61](), [labml_nn/transformers/models.py:24-39](), [labml_nn/transformers/models.py:42-57]()

## Transformer Variants

The repository implements several transformer variants with different architectural modifications.

### Basic Transformer

The basic transformer follows the architecture described in the "Attention Is All You Need" paper, with encoder and decoder components.

```mermaid
flowchart TB
    subgraph "EncoderDecoder"
        A["Input Tokens"] --> B["Source Embeddings"]
        B --> C["Encoder"]
        C --> D["Memory"]
        
        E["Target Tokens"] --> F["Target Embeddings"]
        F --> G["Decoder"]
        D --> G
        G --> H["Generator"]
        H --> I["Output Probabilities"]
    end
```

Source: [labml_nn/transformers/models.py:193-224]()

### Autoregressive Transformer

The autoregressive transformer is designed for text generation tasks, using only the encoder part of the transformer with causal masking.

```mermaid
flowchart LR
    subgraph "AutoregressiveTransformer"
        A["Input Tokens"] --> B["src_embed"]
        B --> C["encoder"]
        C --> D["generator"]
        D --> E["Output Logits"]
    end
    
    subgraph "Masking"
        F["subsequent_mask()"] --> G["Causal Masking"]
        G --> C
    end
```

Source: [labml_nn/transformers/basic/autoregressive_experiment.py:26-60]()

### Feedback Transformer

The feedback transformer adds recurrence to the transformer architecture by allowing each layer to attend to the outputs of all layers from previous time steps.

```mermaid
flowchart TB
    subgraph "FeedbackTransformer"
        A["Input Sequence"] --> B["Token Embeddings"]
        B --> C["For each input token"]
        
        C --> D["Layer Outputs"]
        D --> E["Memory Vector\n(Weighted Sum)"]
        E --> F["Cache Keys & Values"]
        F --> G["Next Token"]
        
        G --> C
    end
    
    subgraph "FeedbackAttention"
        H["Query"] --> J["Attention Scores"]
        I["Memory Keys/Values"] --> J
        J --> K["Attention Output"]
    end
```

Feedback Transformer has two implementations:
1. Original Feedback Transformer: Stores weighted sum of all layer outputs
2. Updated Feedback Transformer (with shared KV): Pre-computes and caches keys and values for better performance

Sources: [labml_nn/transformers/feedback/__init__.py:198-250](), [labml_nn/transformers/feedback/__init__.py:444-530]()

## Training and Configuration

The repository provides configurations and utilities for training transformer models.

```mermaid
flowchart TB
    subgraph "Training Components"
        A["NLPAutoRegressionConfigs"] --> B["Transformer Configs"]
        B --> C["Model Parameters"]
        
        D["Data Loaders"] --> E["Training Loop"]
        F["Optimizer"] --> E
        C --> E
        
        E --> G["Trained Model"]
    end
    
    subgraph "Example Configuration"
        H["Tiny Shakespeare"] --> I["Character Tokenizer"]
        I --> J["Batch Size/Sequence Length"]
        J --> K["Transformer Parameters"]
        K --> L["Noam Optimizer"]
    end
```

Common configuration parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| tokenizer | Type of tokenizer | 'character' |
| seq_len | Context/sequence length | 512 |
| batch_size | Batch size for training | 16 |
| d_model | Dimension of model | 256 |
| n_heads | Number of attention heads | 16 |
| d_ff | Dimension of feed-forward network | 1024 |
| optimizer | Optimizer type | 'Noam' |
| epochs | Number of training epochs | 32 |

Sources: [labml_nn/transformers/basic/autoregressive_experiment.ipynb:113-190](), [labml_nn/transformers/feedback/experiment.py:113-129]()

## Model Initialization and Generation

The typical workflow for using a transformer model involves:

1. Initialize model components (embeddings, attention, layers)
2. Construct encoder/decoder or autoregressive model
3. Create masks for attention (e.g., subsequent_mask for autoregressive generation) 
4. Pass inputs through the model
5. Generate outputs (typically using top-k or sampling)

Example model initialization for autoregressive transformer:

```python
model = AutoregressiveTransformer(
    encoder=transformer.encoder,
    src_embed=transformer.src_embed,
    generator=transformer.generator
)
```

Sources: [labml_nn/transformers/basic/autoregressive_experiment.py:96-105](), [labml_nn/transformers/utils.py:13-18]()

## Conclusion

The transformer implementations in the `labml_nn` repository provide modular and customizable components that can be combined to create various transformer architectures. The code is designed to be easy to understand and extend, making it suitable for research and educational purposes.

For practical applications, users can choose the appropriate transformer variant based on their specific task requirements and performance constraints.

---

# Page: Multi-Head Attention

# Multi-Head Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/feedback/experiment.html](docs/transformers/feedback/experiment.html)
- [labml_nn/transformers/feedback/__init__.py](labml_nn/transformers/feedback/__init__.py)
- [labml_nn/transformers/feedback/experiment.py](labml_nn/transformers/feedback/experiment.py)
- [labml_nn/transformers/label_smoothing_loss.py](labml_nn/transformers/label_smoothing_loss.py)
- [labml_nn/transformers/mha.py](labml_nn/transformers/mha.py)
- [labml_nn/transformers/positional_encoding.py](labml_nn/transformers/positional_encoding.py)
- [labml_nn/transformers/relative_mha.py](labml_nn/transformers/relative_mha.py)
- [labml_nn/transformers/utils.py](labml_nn/transformers/utils.py)

</details>



## Purpose and Overview

This document details the implementation of Multi-Head Attention (MHA), a key component in transformer architectures. MHA enables transformers to jointly attend to information from different representation subspaces at different positions, allowing the model to capture various aspects of the input sequence.

The implementation is based on the original transformer paper "Attention Is All You Need" and is a fundamental building block for all transformer variants in this codebase. For information about the complete transformer architecture, see [Transformer Architectures](#2).

Sources: [labml_nn/transformers/mha.py:1-22]()

## Attention Mechanism

At its core, attention computes a weighted sum of values (V) based on a similarity score between queries (Q) and keys (K). This can be expressed mathematically as:

$$\mathop{Attention}(Q, K, V) = \underset{seq}{\mathop{softmax}}\Bigg(\frac{Q K^\top}{\sqrt{d_k}}\Bigg)V$$

Where:
- Q (query), K (key), and V (value) are transformed input vectors
- $d_k$ is the dimensionality of the key vectors
- The scaling factor $\frac{1}{\sqrt{d_k}}$ prevents dot products from growing too large in magnitude

Multi-head attention runs this attention function in parallel across multiple "heads," allowing the model to attend to different parts of the input sequence simultaneously.

Sources: [labml_nn/transformers/mha.py:69-86]()

## Architecture Overview

```mermaid
flowchart LR
    subgraph "MultiHeadAttention"
        Input["Input Tensors\n(Query, Key, Value)"] --> |"Linear Projections"| PrepHeads
        
        subgraph PrepHeads["Prepare for Heads"]
            Q["Query\nPreparation"] 
            K["Key\nPreparation"]
            V["Value\nPreparation"]
        end
        
        PrepHeads --> |"Split into Heads"| AttHeads
        
        subgraph AttHeads["Attention Heads"]
            H1["Head 1"]
            H2["Head 2"]
            H3["..."]
            Hn["Head n"]
        end
        
        AttHeads --> |"Concatenate"| Concat["Concatenated\nOutput"]
        Concat --> |"Linear Projection"| Output["Final Output"]
    end
```

Sources: [labml_nn/transformers/mha.py:69-206]()

## Implementation Components

The implementation consists of two main classes:

1. `PrepareForMultiHeadAttention`: Handles linear transformations and splits vectors for parallel processing
2. `MultiHeadAttention`: Implements the core attention mechanism across multiple heads

### PrepareForMultiHeadAttention

This class prepares input vectors for multi-head attention by:
1. Applying a linear transformation to the input
2. Reshaping the result to separate heads

```mermaid
flowchart TD
    I["Input Tensor\n[seq_len, batch_size, d_model]"] --> L["Linear Transform\nWeights: [d_model, heads*d_k]"]
    L --> R["Reshape\n[seq_len, batch_size, heads, d_k]"]
    R --> O["Output\nReady for Attention"]
```

The class constructor takes:
- `d_model`: Dimension of the model (input feature size)
- `heads`: Number of attention heads
- `d_k`: Dimension of each head (d_model / heads)
- `bias`: Whether to include bias in the linear transformation

Sources: [labml_nn/transformers/mha.py:33-66]()

### MultiHeadAttention

This class implements parallel attention computations with these key steps:
1. Transform query, key, and value using `PrepareForMultiHeadAttention`
2. Compute attention scores (dot product of query and key)
3. Scale scores by $\frac{1}{\sqrt{d_k}}$
4. Apply optional masking (for autoregressive models)
5. Apply softmax to get attention weights
6. Compute weighted sum of values
7. Concatenate results from all heads
8. Apply final linear transformation

```mermaid
sequenceDiagram
    participant I as "Input (Q, K, V)"
    participant P as "Prepare Tensors"
    participant S as "Score Calculation"
    participant M as "Masking (optional)"
    participant A as "Attention Weights"
    participant W as "Weighted Sum"
    participant C as "Concatenation"
    participant O as "Output"
    
    I->>P: Pass query, key, value
    P->>S: Compute Q·K^T
    S->>S: Scale by 1/√(d_k)
    S->>M: Apply mask if provided
    M->>A: Apply softmax
    A->>W: Multiply with values
    W->>C: Concatenate head outputs
    C->>O: Final linear projection
```

Sources: [labml_nn/transformers/mha.py:69-206]()

## Implementation Details

### Class Structure and Parameters

The `MultiHeadAttention` class is initialized with:

| Parameter | Type | Description |
|-----------|------|-------------|
| heads | int | Number of attention heads |
| d_model | int | Model dimension (input feature size) |
| dropout_prob | float | Dropout probability (default: 0.1) |
| bias | bool | Whether to use bias in linear layers (default: True) |

Sources: [labml_nn/transformers/mha.py:90-118]()

### Forward Pass Calculation

The forward method takes:
- `query`: Query vectors of shape `[seq_len, batch_size, d_model]`
- `key`: Key vectors of shape `[seq_len, batch_size, d_model]`
- `value`: Value vectors of shape `[seq_len, batch_size, d_model]`
- `mask` (optional): Tensor of shape `[seq_len, seq_len, batch_size]` to mask out certain positions

The calculation follows these steps:

1. Prepare query, key, and value for attention
   ```python
   query = self.query(query)
   key = self.key(key)
   value = self.value(value)
   ```

2. Compute attention scores using the `get_scores` method
   ```python
   scores = self.get_scores(query, key)
   ```

3. Scale the scores and apply mask if provided
   ```python
   scores *= self.scale
   if mask is not None:
       scores = scores.masked_fill(mask == 0, float('-inf'))
   ```

4. Compute attention weights with softmax and apply dropout
   ```python
   attn = self.softmax(scores)
   attn = self.dropout(attn)
   ```

5. Compute weighted sum of values
   ```python
   x = torch.einsum("ijbh,jbhd->ibhd", attn, value)
   ```

6. Reshape and apply final output transformation
   ```python
   x = x.reshape(seq_len, batch_size, -1)
   return self.output(x)
   ```

Sources: [labml_nn/transformers/mha.py:147-206]()

### Score Calculation

The score calculation is implemented in the `get_scores` method, which computes the dot product between queries and keys:

```python
return torch.einsum('ibhd,jbhd->ijbh', query, key)
```

This uses Einstein summation notation to efficiently compute the dot products, resulting in scores of shape `[seq_len_q, seq_len_k, batch_size, heads]`.

Sources: [labml_nn/transformers/mha.py:121-129]()

## Integration with Transformer Architecture

Multi-head attention is used in different ways within transformer architectures:

1. **Self-attention** - Where query, key, and value all come from the same source
2. **Cross-attention** - Where query comes from one source, while key and value come from another

```mermaid
flowchart TB
    subgraph "Transformer"
        subgraph "Encoder"
            E_In["Input Embeddings"] --> E_MHA["Self-Attention\n(MultiHeadAttention)"]
            E_MHA --> E_FF["Feed Forward"]
            E_FF --> E_Out["Encoder Output"]
        end
        
        subgraph "Decoder"
            D_In["Input Embeddings"] --> D_SMHA["Masked Self-Attention\n(MultiHeadAttention)"]
            D_SMHA --> D_CMHA["Cross-Attention\n(MultiHeadAttention)"]
            E_Out --> D_CMHA
            D_CMHA --> D_FF["Feed Forward"]
            D_FF --> D_Out["Output Probabilities"]
        end
    end
```

In this implementation, the `MultiHeadAttention` class provides a flexible interface that handles both self-attention and cross-attention by allowing different tensors to be passed as query, key, and value.

Sources: [labml_nn/transformers/mha.py:147-206]()

## Masking in Attention

Masking is a crucial feature in attention, especially for autoregressive models where future information should not be accessible. The implementation supports masking through:

1. An optional `mask` parameter in the forward method
2. A `prepare_mask` method that formats the mask for attention computation

For causal (autoregressive) models, a subsequent mask is typically used, which is created using `subsequent_mask` from `transformers/utils.py`.

Sources: [labml_nn/transformers/mha.py:131-145](), [labml_nn/transformers/utils.py:13-18]()

## Usage Examples

Multi-Head Attention is used throughout the codebase in various transformer implementations:

1. In basic transformer models (encoder-decoder architectures)
2. In specialized variants like Feedback Transformer
3. In autoregressive models like GPT variants

### Example: Feedback Transformer

In the Feedback Transformer implementation, a specialized version of attention (`FeedbackAttention`) is used that extends the core principles of multi-head attention but adds recurrence by letting the model attend to outputs from previous time steps.

Sources: [labml_nn/transformers/feedback/__init__.py:54-195]()

## Conclusion

Multi-Head Attention is a fundamental building block in transformer architectures that enables models to attend to different parts of the input sequence in parallel. The implementation in this codebase provides a flexible and efficient implementation that can be used in various transformer variants.

For more information on how MHA fits into the broader transformer architecture, see [Basic Transformer Models](#2.2).

---

# Page: Basic Transformer Models

# Basic Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/basic/autoregressive_experiment.html](docs/transformers/basic/autoregressive_experiment.html)
- [docs/transformers/mha.html](docs/transformers/mha.html)
- [docs/transformers/models.html](docs/transformers/models.html)
- [docs/transformers/positional_encoding.html](docs/transformers/positional_encoding.html)
- [labml_nn/experiments/mnist.py](labml_nn/experiments/mnist.py)
- [labml_nn/experiments/nlp_autoregression.py](labml_nn/experiments/nlp_autoregression.py)
- [labml_nn/normalization/deep_norm/experiment.ipynb](labml_nn/normalization/deep_norm/experiment.ipynb)
- [labml_nn/optimizers/adam_warmup_cosine_decay.py](labml_nn/optimizers/adam_warmup_cosine_decay.py)
- [labml_nn/transformers/basic/autoregressive_experiment.ipynb](labml_nn/transformers/basic/autoregressive_experiment.ipynb)
- [labml_nn/transformers/basic/autoregressive_experiment.py](labml_nn/transformers/basic/autoregressive_experiment.py)
- [labml_nn/transformers/configs.py](labml_nn/transformers/configs.py)
- [labml_nn/transformers/gpt/__init__.py](labml_nn/transformers/gpt/__init__.py)
- [labml_nn/transformers/models.py](labml_nn/transformers/models.py)

</details>



This page documents the foundational transformer models implemented in the labml_nn repository. These implementations are based on the architecture introduced in the paper "Attention Is All You Need" and serve as building blocks for more complex transformer variants. For specialized transformer variants like Switch Transformer or Feedback Transformer, see [Specialized Transformer Variants](#2.3).

## Core Architecture Overview

The basic transformer architecture consists of two main components: an encoder and a decoder. The encoder processes the input sequence, while the decoder generates the output sequence based on the encoded information. Both components share similar structures with key differences in attention mechanisms.

```mermaid
graph TD
    subgraph "EncoderDecoder Class"
        Input["Input Tokens"] --> SrcEmbed["src_embed"]
        SrcEmbed --> Encoder["encoder"]
        Encoder --> Memory["memory"]
        
        TgtInput["Target Tokens"] --> TgtEmbed["tgt_embed"]
        TgtEmbed --> Decoder["decoder"]
        Memory --> Decoder
        Decoder --> Generator["generator"]
        Generator --> Output["Output Logits"]
    end
```

Sources: [labml_nn/transformers/models.py:193-224]()

## Core Components

### Embeddings and Positional Encodings

Transformers require positional information since they lack inherent sequential processing. The repository provides two embedding variants:

1. **Fixed Positional Encodings**: Uses sinusoidal functions as described in the original paper
2. **Learned Positional Encodings**: Uses trainable position vectors

```mermaid
graph LR
    subgraph "Embedding Classes"
        direction LR
        Tokens["Token IDs"] --> Embed["nn.Embedding"]
        Embed --> Scale["× √d_model"]
        PE["Positional Encodings"] --> Add["+"]
        Scale --> Add
        Add --> Output["Embedded Tokens with Position"]
    end
```

Sources: [labml_nn/transformers/models.py:24-57]()

#### Fixed Positional Encoding

The `EmbeddingsWithPositionalEncoding` class uses predefined sinusoidal functions:

```
PE(pos, 2i) = sin(pos / 10000^(2i/d_model))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))
```

Where `pos` is the position and `i` is the dimension index.

Sources: [labml_nn/transformers/models.py:24-39](), [labml_nn/transformers/positional_encoding.html]()

#### Learned Positional Encoding

The `EmbeddingsWithLearnedPositionalEncoding` class uses trainable parameters for position representation.

Sources: [labml_nn/transformers/models.py:42-57]()

### Transformer Layer

The `TransformerLayer` is the fundamental building block of both encoder and decoder stacks. It implements the "pre-norm" variant where layer normalization is applied before attention and feed-forward networks.

```mermaid
graph TD
    subgraph "TransformerLayer"
        Input["x"] --> Norm1["norm_self_attn"]
        Norm1 --> SelfAttn["self_attn"]
        SelfAttn --> Drop1["dropout"]
        Drop1 --> Add1["+"]
        Input --> Add1
        Add1 --> X1["x"]
        
        X1 -- "if src_attn exists" --> Norm2["norm_src_attn"]
        Norm2 --> SrcAttn["src_attn"]
        SrcAttn --> Drop2["dropout"]
        Drop2 --> Add2["+"]
        X1 --> Add2
        Add2 --> X2["x"]
        
        X1 -- "if no src_attn" --> X2
        
        X2 --> Norm3["norm_ff"]
        Norm3 --> FF["feed_forward"]
        FF --> Drop3["dropout"]
        Drop3 --> Add3["+"]
        X2 --> Add3
        Add3 --> Output["Output"]
    end
```

Sources: [labml_nn/transformers/models.py:60-128]()

The implementation supports both encoder and decoder layers:
- Encoder layer uses only self-attention
- Decoder layer uses both self-attention and source attention (to attend to encoder outputs)

### Encoder and Decoder

#### Encoder

The `Encoder` consists of multiple stacked transformer layers followed by layer normalization:

```mermaid
graph TD
    subgraph "Encoder"
        Input["Input (x, mask)"] --> EncoderLayer1["layers[0]"]
        EncoderLayer1 --> EncoderLayer2["layers[1]"]
        EncoderLayer2 --> Dots["..."]
        Dots --> EncoderLayerN["layers[n-1]"]
        EncoderLayerN --> Norm["norm"]
        Norm --> Output["Output"]
    end
```

Sources: [labml_nn/transformers/models.py:131-150]()

#### Decoder

The `Decoder` is similar to the encoder but includes cross-attention to the encoder's output:

```mermaid
graph TD
    subgraph "Decoder"
        Inputs["Inputs (x, memory, src_mask, tgt_mask)"] --> DecoderLayer1["layers[0]"]
        DecoderLayer1 --> DecoderLayer2["layers[1]"]
        DecoderLayer2 --> Dots["..."]
        Dots --> DecoderLayerN["layers[n-1]"]
        DecoderLayerN --> Norm["norm"]
        Norm --> Output["Output"]
    end
```

Sources: [labml_nn/transformers/models.py:153-172]()

### Generator

The `Generator` is a simple linear projection layer that transforms the decoder's output into vocabulary-sized logits:

```mermaid
graph LR
    subgraph "Generator"
        Input["Decoder Output"] --> Linear["projection (Linear)"]
        Linear --> Output["Logits"]
    end
```

Sources: [labml_nn/transformers/models.py:175-190]()

## Complete Encoder-Decoder Architecture

The `EncoderDecoder` class combines all the components to create a complete transformer model:

```mermaid
graph TD
    subgraph "EncoderDecoder Forward"
        SrcTgt["src, tgt, src_mask, tgt_mask"] --> Encode["encode()"]
        Encode --> Memory["enc (memory)"]
        Memory --> Decode["decode()"]
        SrcTgt --> Decode
        Decode --> Output["Output"]
    end
```

Sources: [labml_nn/transformers/models.py:193-224]()

## Autoregressive Model

For text generation tasks, the repository provides an `AutoregressiveTransformer` implementation that uses only the encoder part of the transformer, with a causal mask to prevent looking at future tokens:

```mermaid
graph TD
    subgraph "AutoregressiveTransformer"
        Input["Input Tokens"] --> SubMask["Create subsequent_mask"]
        Input --> SrcEmbed["src_embed"]
        SrcEmbed --> Encoder["encoder"]
        SubMask --> Encoder
        Encoder --> Generator["generator"]
        Generator --> Output["Output Logits"]
    end
```

Sources: [labml_nn/transformers/basic/autoregressive_experiment.py:26-60]()

The autoregressive model employs a triangular mask to ensure each position can only attend to previous positions, preventing information leakage from future tokens during training and inference.

## Training Configuration

The repository provides comprehensive configuration classes for training transformer models:

### NLPAutoRegressionConfigs

This class extends `TrainValidConfigs` to provide a reusable trainer for autoregressive NLP tasks:

```mermaid
graph TD
    subgraph "NLPAutoRegressionConfigs"
        Config["Configuration Options"] --> Model["model: Module"]
        Config --> Optimizer["optimizer: Adam"]
        Config --> Dataset["text: TextDataset"]
        Config --> Hyperparams["batch_size, seq_len, d_model, etc."]
        Config --> TrainUtils["loss_func, accuracy, etc."]
        
        Model --> Step["step() Method"]
        Step --> Train["Train Mode"]
        Step --> Eval["Eval Mode"]
        Step --> Sample["sample() Method"]
    end
```

Sources: [labml_nn/experiments/nlp_autoregression.py:41-198]()

### TransformerConfigs

This class provides a flexible way to configure transformer models with various options:

```mermaid
graph TD
    subgraph "TransformerConfigs"
        Config["Configuration Options"] --> Architecture["n_heads, d_model, n_layers"]
        Config --> Attention["encoder_attn, decoder_attn, decoder_mem_attn"]
        Config --> FFN["ffn: FeedForwardConfigs"]
        Config --> Layers["encoder_layer, decoder_layer"]
        Config --> Modules["encoder, decoder, src_embed, tgt_embed, generator"]
        
        Modules --> EncoderDecoder["encoder_decoder: EncoderDecoder"]
    end
```

Sources: [labml_nn/transformers/configs.py:144-326]()

## Example Usage

The repository includes a Jupyter notebook that demonstrates how to train a basic transformer model for text generation using the Tiny Shakespeare dataset:

```python
experiment.configs(conf, {
    # Use character level tokenizer
    'tokenizer': 'character',
    # Prompt separator is blank
    'prompt_separator': '',
    # Starting prompt for sampling
    'prompt': 'It is ',
    # Use Tiny Shakespeare dataset
    'text': 'tiny_shakespeare',

    # Use a context size of 512
    'seq_len': 512,
    # Train for 32 epochs
    'epochs': 32,
    # Batch size 16
    'batch_size': 16,
    # Switch between training and validation for 10 times per epoch
    'inner_iterations': 10,

    # Model size
    'd_model': 256,
    'transformer.n_heads': 16,
    'transformer.ffn.d_ff': 1024,

    # Use Noam optimizer
    'optimizer.optimizer': 'Noam',
    'optimizer.learning_rate': 1.,
})
```

Sources: [labml_nn/transformers/basic/autoregressive_experiment.ipynb:162-190]()

## Training Loop

The training loop for transformer models handles both training and evaluation modes:

```mermaid
graph TD
    subgraph "Training Loop"
        Start["start()"] --> RunConfig["conf.run()"]
        RunConfig --> CreateLoaders["Create Data Loaders"]
        CreateLoaders --> ForEpoch["For each epoch"]
        ForEpoch --> InnerIter["For each inner_iteration"]
        InnerIter --> TrainMode["Set mode.is_train=True"]
        TrainMode --> TrainSteps["Run training steps"]
        TrainSteps --> ValidMode["Set mode.is_train=False"]
        ValidMode --> ValidSteps["Run validation steps"]
        ValidSteps --> InnerIter
        InnerIter --> Sample["Sample from model"]
        Sample --> ForEpoch
    end
```

Sources: [labml_nn/experiments/nlp_autoregression.py:124-198](), [labml_nn/transformers/basic/autoregressive_experiment.py:108-150]()

## Summary Table of Key Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Embeddings | `EmbeddingsWithPositionalEncoding` | Embeds tokens with fixed positional encodings |
| Embeddings | `EmbeddingsWithLearnedPositionalEncoding` | Embeds tokens with learned positional encodings |
| Transformer Layer | `TransformerLayer` | Basic building block for encoder/decoder |
| Encoder | `Encoder` | Processes input sequence with self-attention |
| Decoder | `Decoder` | Generates output with self & cross-attention |
| Generator | `Generator` | Projects to vocabulary logits |
| Full Model | `EncoderDecoder` | Complete encoder-decoder model |
| Autoregressive | `AutoregressiveTransformer` | Model for text generation |
| Configuration | `TransformerConfigs` | Configurable transformer options |
| Training | `NLPAutoRegressionConfigs` | Training configuration for NLP tasks |

Sources: [labml_nn/transformers/models.py](), [labml_nn/transformers/basic/autoregressive_experiment.py](), [labml_nn/transformers/configs.py](), [labml_nn/experiments/nlp_autoregression.py]()

---

# Page: Specialized Transformer Variants

# Specialized Transformer Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/feedback/experiment.html](docs/transformers/feedback/experiment.html)
- [docs/transformers/knn/eval_knn.html](docs/transformers/knn/eval_knn.html)
- [docs/transformers/switch/experiment.html](docs/transformers/switch/experiment.html)
- [docs/transformers/switch/index.html](docs/transformers/switch/index.html)
- [docs/transformers/switch/readme.html](docs/transformers/switch/readme.html)
- [docs/transformers/xl/readme.html](docs/transformers/xl/readme.html)
- [labml_nn/transformers/compressive/readme.md](labml_nn/transformers/compressive/readme.md)
- [labml_nn/transformers/feedback/__init__.py](labml_nn/transformers/feedback/__init__.py)
- [labml_nn/transformers/feedback/experiment.py](labml_nn/transformers/feedback/experiment.py)
- [labml_nn/transformers/label_smoothing_loss.py](labml_nn/transformers/label_smoothing_loss.py)
- [labml_nn/transformers/mha.py](labml_nn/transformers/mha.py)
- [labml_nn/transformers/positional_encoding.py](labml_nn/transformers/positional_encoding.py)
- [labml_nn/transformers/relative_mha.py](labml_nn/transformers/relative_mha.py)
- [labml_nn/transformers/switch/__init__.py](labml_nn/transformers/switch/__init__.py)
- [labml_nn/transformers/switch/experiment.py](labml_nn/transformers/switch/experiment.py)
- [labml_nn/transformers/switch/readme.md](labml_nn/transformers/switch/readme.md)
- [labml_nn/transformers/utils.py](labml_nn/transformers/utils.py)
- [labml_nn/transformers/xl/readme.md](labml_nn/transformers/xl/readme.md)

</details>



This page documents advanced transformer architectures implemented in the labml_nn library that extend beyond the standard encoder-decoder or autoregressive transformers. These specialized variants introduce architectural modifications that enhance specific capabilities of transformer models. For information about basic transformer architectures, see [Basic Transformer Models](#2.2).

## Overview of Specialized Variants

The repository implements several specialized transformer variants, each designed to address particular limitations of standard transformers:

```mermaid
flowchart LR
    A["Standard Transformer"] --> B["Switch Transformer"]
    A --> C["Feedback Transformer"]
    A --> D["Transformer XL"]

    B -->|"Uses"| B1["Multiple Expert FFNs"]
    B -->|"Adds"| B2["Token Routing"]
    B -->|"Enables"| B3["More Parameters\nSame Computation"]

    C -->|"Uses"| C1["Memory Vectors"]
    C -->|"Adds"| C2["Sequential Processing"]
    C -->|"Enables"| C3["Attention to\nPrevious Outputs"]

    D -->|"Uses"| D1["Memory of\nPrevious Segments"]
    D -->|"Adds"| D2["Relative Positional\nEncodings"]
    D -->|"Enables"| D3["Longer Context\nAttention"]
```

Sources: [labml_nn/transformers/switch/__init__.py:1-39](), [labml_nn/transformers/feedback/__init__.py:1-40](), [labml_nn/transformers/xl/readme.md:1-24]()

## Switch Transformer

The Switch Transformer implements a form of conditional computation where each token is routed to only one of several Feed-Forward Networks (FFNs) in each transformer layer.

### Architecture

```mermaid
flowchart TD
    subgraph "SwitchTransformerLayer"
        A["Input"] --> B["Layer Norm"]
        B --> C["Multi-Head\nAttention"]
        C --> D["Add & Dropout"]
        D --> E["Layer Norm"]
        E --> F["SwitchFeedForward"]
        F --> G["Add & Dropout"]
        G --> H["Output"]
    end

    subgraph "SwitchFeedForward"
        I["Input Tokens"] --> J["Router (Linear)"]
        J --> K["Softmax"]
        K --> L["Get Max Probability\n& Routes"]
        L --> M["Select Tokens\nfor Each Expert"]
        
        M --> N1["Expert 1 (FFN)"]
        M --> N2["Expert 2 (FFN)"]
        M --> N3["Expert N (FFN)"]
        
        N1 --> O["Combine Results"]
        N2 --> O
        N3 --> O
        
        O --> P["Scale by\nRouting Probability"]
        P --> Q["Output"]
    end
```

Sources: [labml_nn/transformers/switch/__init__.py:48-165](), [labml_nn/transformers/switch/__init__.py:168-212]()

### Key Components

1. **SwitchFeedForward**: This module routes tokens to different experts (FFNs) based on a router network.
   - A router network (`self.switch`) determines probabilities for each expert
   - Each token is processed by only one expert (the one with highest probability)
   - Has capacity control to limit tokens per expert
   - Optional token dropping mechanism when expert capacity is exceeded
   - Can scale outputs by routing probability

2. **SwitchTransformerLayer**: Extends the standard transformer layer by replacing the standard FFN with `SwitchFeedForward`.

3. **SwitchTransformer**: Stacks multiple `SwitchTransformerLayer`s with a final layer normalization.

Sources: [labml_nn/transformers/switch/__init__.py:48-165](), [labml_nn/transformers/switch/__init__.py:168-212](), [labml_nn/transformers/switch/__init__.py:215-239]()

### Implementation Details

The Switch Transformer uses a router mechanism to direct each token to exactly one expert FFN:

```
Router Network: Linear(d_model, n_experts) -> Softmax
Routing Decision: argmax(router_output)
```

Each expert has a capacity limit based on the batch size:
```
expert_capacity = capacity_factor * (tokens_per_batch / n_experts)
```

The implementation includes a load balancing mechanism through an additional loss term to ensure even distribution of tokens across experts:
```
load_balancing_loss = n_experts * (route_frac * route_prob).sum()
```

Where:
- `route_frac` is the fraction of tokens routed to each expert
- `route_prob` is the mean routing probability for each expert

Sources: [labml_nn/transformers/switch/__init__.py:113-115](), [labml_nn/transformers/switch/experiment.py:124-140]()

## Feedback Transformer

The Feedback Transformer processes tokens sequentially rather than in parallel, allowing each position to attend to the outputs of all layers from previous steps.

### Architecture

```mermaid
flowchart TD
    subgraph "Token Processing (Sequential)"
        A1["Token at t=1"] --> B1["Process Token"]
        B1 --> C1["Store Memory"]
        
        A2["Token at t=2"] --> B2["Process Token"]
        C1 -->|"Memory"| B2
        B2 --> C2["Store Memory"]
        
        A3["Token at t=3"] --> B3["Process Token"]
        C2 -->|"Memory"| B3
        B3 --> C3["..."]
    end
    
    subgraph "FeedbackTransformerLayer"
        D["Input"] --> E["Layer Norm"]
        F["Memory from\nPrevious Tokens"] --> G["FeedbackAttention"]
        E --> G
        G --> H["Add & Dropout"]
        H --> I["Layer Norm"]
        I --> J["Feed Forward"]
        J --> K["Add & Dropout"]
        K --> L["Output"]
    end
    
    subgraph "Memory Calculation"
        M["Layer Outputs\n[Layer0, Layer1, ..., LayerN]"] --> N["Weighted Sum\n(softmax weights)"]
        N --> O["Memory Vector"]
    end
```

Sources: [labml_nn/transformers/feedback/__init__.py:54-195](), [labml_nn/transformers/feedback/__init__.py:198-249](), [labml_nn/transformers/feedback/__init__.py:252-310]()

### Key Components

1. **FeedbackAttention**: Computes attention between the current token and memory vectors from previous tokens.
   - Uses relative positional encodings
   - Computes attention scores between query (current token) and key (memory)

2. **FeedbackTransformerLayer**: Extends the standard transformer layer by using `FeedbackAttention` and processing tokens sequentially.

3. **FeedbackTransformer**: Original implementation that keeps the weighted sum of outputs from all layers as memory.

4. **FeedbackTransformerKV**: Optimized implementation that shares weights for keys and values among layers.
   - Caches precomputed keys and values for faster inference
   - Uses a custom `Stack` implementation for improved memory management

Sources: [labml_nn/transformers/feedback/__init__.py:54-195](), [labml_nn/transformers/feedback/__init__.py:198-249](), [labml_nn/transformers/feedback/__init__.py:252-310](), [labml_nn/transformers/feedback/__init__.py:444-529]()

### Implementation Details

The Feedback Transformer uses a memory vector that is a weighted sum of the outputs of all layers for previous tokens:

```
memory = Σ(softmax(weights) * layer_outputs)
```

Attention scores are calculated with relative positional encoding:
```
Q = query + query_pos_bias  
K = key
K_pos = key_pos_embeddings
Key_pos_bias = key_pos_bias

Attention = (Q·K + Q·K_pos + query_pos_bias·K + key_pos_bias)
```

The model processes tokens one-by-one, which slows training (5-10x) but can be faster during inference due to caching.

Sources: [labml_nn/transformers/feedback/__init__.py:115-155](), [labml_nn/transformers/feedback/__init__.py:303]()

## Transformer XL

Transformer XL extends the attention span beyond the standard fixed-length context by allowing each position to attend to previous segments.

### Architecture

```mermaid
flowchart LR
    subgraph "Standard Transformer Context"
        A["Limited Context\nWindow Size"]
    end
    
    subgraph "Transformer XL"
        B["Current Segment"] 
        C["Cached Previous\nSegment"]
        
        B -->|"Attends to"| B
        B -->|"Attends to"| C
        
        D["Relative Positional\nEncoding"]
        D -->|"Applied in"| B
        D -->|"Applied in"| C
    end
```

Sources: [labml_nn/transformers/xl/readme.md:1-24](), [labml_nn/transformers/relative_mha.py:1-8]()

The Transformer XL implementation uses relative positional encoding to distinguish positions across different segments. It caches activations from previous segments, allowing for a much longer effective context length while maintaining computational efficiency.

## Comparison of Specialized Variants

| Variant | Key Innovation | Advantage | Disadvantage | Training | Inference |
|---------|---------------|-----------|--------------|----------|-----------|
| Switch Transformer | Conditional routing to expert FFNs | More parameters with same computation | Load balancing challenges | Similar to standard | Similar to standard |
| Feedback Transformer | Sequential processing with memory | Attends to previous layer outputs | Slower sequential processing | 5-10x slower | Faster with caching |
| Transformer XL | Memory of previous segments | Longer attention span | More complex attention | Similar to standard | Similar to standard |

Sources: [labml_nn/transformers/switch/__init__.py:9-37](), [labml_nn/transformers/feedback/__init__.py:14-34](), [labml_nn/transformers/xl/readme.md:7-17]()

## Code Integration

All specialized transformer variants build upon the core transformer modules and can be integrated with the standard transformer architecture by replacing specific components:

```mermaid
flowchart TD
    A["Core Transformer Components"] --> B["MultiHeadAttention"]
    A --> C["FeedForward Network"]
    A --> D["PositionalEncoding"]

    B --> E["FeedbackAttention"]
    E --> G["FeedbackTransformer"]

    C --> F["SwitchFeedForward"]
    F --> H["SwitchTransformer"]

    B --> I["RelativeMultiHeadAttention"]
    I --> J["TransformerXL"]

    G --> K["Specialized Autoregressive Models"]
    H --> K
    J --> K
```

Sources: [labml_nn/transformers/switch/__init__.py:43-46](), [labml_nn/transformers/feedback/__init__.py:48-53](), [labml_nn/transformers/switch/experiment.py:182-192](), [labml_nn/transformers/feedback/experiment.py:76-83]()

## Usage Examples

### Switch Transformer

To create a Switch Transformer:

1. Create a `SwitchFeedForward` module specifying the number of experts
2. Create a `SwitchTransformerLayer` using this module
3. Create a `SwitchTransformer` with multiple layers

Key parameters:
- `n_experts`: Number of expert FFNs
- `capacity_factor`: Controls expert capacity
- `drop_tokens`: Whether to drop tokens exceeding capacity
- `is_scale_prob`: Whether to scale outputs by routing probability

Sources: [labml_nn/transformers/switch/experiment.py:182-192]()

### Feedback Transformer

To create a Feedback Transformer:

1. Create a `FeedbackAttention` module
2. Create a `FeedbackTransformerLayer` using this module
3. Create either `FeedbackTransformer` or `FeedbackTransformerKV` with multiple layers

The `FeedbackTransformerKV` variant should be preferred for better performance as it precomputes and caches keys and values.

Sources: [labml_nn/transformers/feedback/experiment.py:76-83](), [labml_nn/transformers/feedback/experiment.py:95-102]()

## Performance Considerations

- **Switch Transformer**: Performs best with a balanced distribution of tokens across experts. The `capacity_factor` and `drop_tokens` parameters can be tuned to manage routing efficiency.

- **Feedback Transformer**: Due to sequential processing, training is 5-10x slower than standard transformers. However, inference can be faster due to caching. The `FeedbackTransformerKV` variant significantly improves performance by sharing weights for keys and values.

- **Transformer XL**: Adds some memory overhead to store previous segment activations but provides a much longer effective context length.

Sources: [labml_nn/transformers/switch/__init__.py:17-29](), [labml_nn/transformers/feedback/__init__.py:14-23](), [labml_nn/transformers/xl/readme.md:7-17]()

These specialized transformer variants each address specific limitations of the standard transformer architecture, offering different trade-offs between computational efficiency, parameter efficiency, and modeling capability.

---

# Page: kNN Language Modeling

# kNN Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/transformers/knn/__init__.py](labml_nn/transformers/knn/__init__.py)
- [labml_nn/transformers/knn/build_index.py](labml_nn/transformers/knn/build_index.py)
- [labml_nn/transformers/knn/eval_knn.py](labml_nn/transformers/knn/eval_knn.py)
- [labml_nn/transformers/knn/train_model.py](labml_nn/transformers/knn/train_model.py)

</details>



This document explains the implementation of k-Nearest Neighbor Language Models (kNN-LM) in the codebase. kNN-LM enhances autoregressive transformer models by using a nearest neighbor search on previously seen context-token pairs to improve prediction quality. It is particularly effective for domain adaptation without pre-training. The implementation follows the paper ["Generalization through Memorization: Nearest Neighbor Language Models"](https://arxiv.org/abs/1911.00172).

For information about basic transformer models, see [Basic Transformer Models](#2.2). For specialized transformer variants, see [Specialized Transformer Variants](#2.3).

## Overview

A standard autoregressive language model estimates $p(w_t | c_t)$, where $w_t$ is the token at step $t$ and $c_t = (w_1, w_2, ..., w_{t-1})$ is the context. kNN-LM improves this estimation by searching for similar contexts in a datastore of key-value pairs $(f(c_i), w_i)$, where:

- $f(c_i)$ is an embedding of the context $c_i$
- $w_i$ is the token that followed context $c_i$ in the training data

The implementation uses the input to the feed-forward layer of the final transformer layer as the context embedding $f(c_t)$. [FAISS](https://github.com/facebookresearch/faiss) is used for efficient nearest neighbor search.

Sources: [labml_nn/transformers/knn/__init__.py:11-43]()

## System Architecture

The kNN-LM system consists of three main components that operate in sequence:

```mermaid
flowchart LR
    A["Train Transformer Model"]
    B["Build FAISS Index"]
    C["kNN-LM Evaluation"]
    
    A --> B
    B --> C
    
    A -->|"Saves model with\nff_input capability"| M[("Trained Model")]
    B -->|"Stores context embeddings\nand next tokens"| D[("FAISS Index\nkeys.npy\nvals.npy")]
    
    M --> B
    M --> C
    D --> C
```

1. **Train a transformer model**: A standard autoregressive transformer is trained on the target dataset.
2. **Build an index**: Process the training data to extract context embeddings $f(c_i)$ and their corresponding next tokens $w_i$, storing them in an efficient index.
3. **Evaluate kNN-LM**: During inference, combine predictions from the transformer with those from the k-nearest neighbors search.

Sources: [labml_nn/transformers/knn/__init__.py:30-43](), [labml_nn/transformers/knn/train_model.py:23-42](), [labml_nn/transformers/knn/build_index.py:8-13](), [labml_nn/transformers/knn/eval_knn.py:9-10]()

## Autoregressive Model

The autoregressive transformer model is the foundation of the kNN-LM system. It generates context embeddings that are used for nearest neighbor search.

```mermaid
classDiagram
    class AutoregressiveModel {
        +src_embed
        +encoder
        +generator
        +src_mask
        +ff_input
        +forward(src)
    }
    
    AutoregressiveModel --> "SrcEmbed" : embeds tokens
    AutoregressiveModel --> "Encoder" : processes tokens
    AutoregressiveModel --> "Generator" : generates next token
    
    note for AutoregressiveModel "Last encoder layer saves\ninput to feed-forward as f(c_t)"
```

The key modification to enable kNN-LM is setting `is_save_ff_input = True` on the last transformer layer, which captures the context embedding $f(c_t)$ for each position in the input sequence.

Sources: [labml_nn/transformers/knn/train_model.py:23-59](), [labml_nn/transformers/knn/__init__.py:25-26]()

## Building the FAISS Index

To create the datastore for kNN search, the system:

1. Processes the training data through the transformer model
2. Extracts $f(c_i)$ (context embeddings) and $w_i$ (next tokens)
3. Stores them in memory-mapped numpy arrays
4. Builds a FAISS index for efficient similarity search

```mermaid
flowchart TD
    A["gather_keys()\nCollect context embeddings"] --> B["Store in keys.npy\nvals.npy"]
    B --> C["build_index()\nCreate FAISS index"]
    C --> D["Train index with\nrandom sample"]
    D --> E["Add all keys\nto index"]
    E --> F["Save index\nto faiss.index"]
    
    subgraph "Memory-mapped Arrays"
        G["keys.npy: f(c_i)\nContext embeddings"]
        H["vals.npy: w_i\nNext tokens"]
    end
    
    B -->|"Creates"| G
    B -->|"Creates"| H
```

The implementation uses `IndexIVFPQ` from FAISS, which combines Inverted File Index with Product Quantization for efficient storage and search of high-dimensional vectors.

Sources: [labml_nn/transformers/knn/build_index.py:53-139]()

## kNN Inference and Interpolation

During evaluation, predictions are generated by combining the transformer model's output with the results from the k-nearest neighbors search:

```mermaid
flowchart TD
    A["Input Context"] --> B["Transformer Model"]
    B --> C["Generate f(c_t)\nContext Embedding"]
    C --> D["Query FAISS Index\nwith f(c_t)"]
    D --> E["Retrieve k Nearest\nf(c_i) and w_i"]
    E --> F["Calculate similarity scores\nbetween f(c_t) and f(c_i)"]
    F --> G["Compute kNN Distribution\np_kNN(w_t|c_t)"]
    
    B --> H["Transformer Distribution\np_LM(w_t|c_t)"]
    
    G --> I["Interpolate Distributions\np(w_t|c_t) = λ·p_kNN + (1-λ)·p_LM"]
    H --> I
    
    I --> J["Final Token Prediction"]
```

The key steps in the kNN inference process are:

1. Generate context embedding $f(c_t)$ from the transformer
2. Find k nearest neighbors in the index
3. Calculate similarity scores using cosine similarity
4. Create a distribution from the retrieved tokens
5. Interpolate with the transformer's prediction using weight λ

The interpolation weight λ balances the contribution of the transformer model and the kNN component. The implementation evaluates different λ values to find the optimal setting.

Sources: [labml_nn/transformers/knn/eval_knn.py:22-63](), [labml_nn/transformers/knn/eval_knn.py:66-109]()

## Implementation Workflow

The complete implementation consists of three main scripts:

1. **Training the Model** (`train_model.py`):
   - Configures and trains an autoregressive transformer
   - Enables saving of feed-forward inputs in the last layer

2. **Building the Index** (`build_index.py`):
   - Loads the trained model
   - Processes training data to extract context embeddings
   - Builds and saves the FAISS index

3. **Evaluation** (`eval_knn.py`):
   - Loads the model and index
   - Implements the kNN search and interpolation
   - Evaluates performance with different interpolation weights

```mermaid
sequenceDiagram
    participant TM as "train_model.py"
    participant BI as "build_index.py"
    participant EK as "eval_knn.py"
    participant FS as "File System"
    
    TM->>FS: Save transformer model
    Note over TM,FS: train_model.py trains and saves model
    
    BI->>FS: Load model
    BI->>BI: Process training data
    BI->>FS: Save keys.npy, vals.npy
    BI->>FS: Save faiss.index
    Note over BI,FS: build_index.py creates datastore
    
    EK->>FS: Load model
    EK->>FS: Load index and arrays
    EK->>EK: Run kNN-LM evaluation
    Note over EK: eval_knn.py combines transformer and kNN predictions
```

Sources: [labml_nn/transformers/knn/train_model.py:103-144](), [labml_nn/transformers/knn/build_index.py:142-156](), [labml_nn/transformers/knn/eval_knn.py:137-157]()

## kNN Search Implementation

The core of the kNN-LM approach is the nearest neighbor search and the computation of the kNN distribution:

```python
# Pseudocode for kNN function
1. Normalize query embeddings f(c_t) and retrieved key embeddings f(c_i)
2. Calculate cosine similarity between query and keys
3. Accumulate similarity scores for each token value w_i
4. Return token-wise logits
```

The implementation uses cosine similarity to measure the relevance of retrieved contexts to the current context. The similarity scores are then used to weight the contribution of each retrieved token.

A key aspect is the interpolation between the transformer and kNN predictions:

```python
# Pseudocode for interpolation
final_logits = knn_logits * lambda + transformer_logits * (1 - lambda)
```

This allows the model to balance between the generalization capabilities of the transformer and the memorization benefits of kNN.

Sources: [labml_nn/transformers/knn/eval_knn.py:22-63](), [labml_nn/transformers/knn/eval_knn.py:104-107]()

## Configuration and Usage

To use the kNN-LM implementation, you need to:

1. **Train a transformer model**:
   ```
   python -m labml_nn.transformers.knn.train_model
   ```

2. **Build the index**:
   ```
   python -m labml_nn.transformers.knn.build_index
   ```

3. **Evaluate the kNN-LM**:
   ```
   python -m labml_nn.transformers.knn.eval_knn
   ```

The implementation uses character-level tokenization and the tiny Shakespeare dataset by default for demonstration purposes. For larger datasets, more storage space would be required for the index.

Key configuration parameters include:
- `transformer.d_model`: Dimensionality of context embeddings
- Number of nearest neighbors to retrieve (set to 10 in the implementation)
- Interpolation weights (evaluated for values from 0 to 0.45)

Sources: [labml_nn/transformers/knn/train_model.py:111-129](), [labml_nn/transformers/knn/eval_knn.py:149]()

## Performance Benefits

The kNN-LM approach provides several advantages:

1. **Improved prediction quality**: By combining exact context matches with the transformer's generalized knowledge
2. **Domain adaptation**: Enables adapting to new domains without full retraining
3. **Memory efficiency**: The FAISS index provides efficient storage and retrieval of high-dimensional vectors

The implementation evaluates different interpolation weights to find the optimal balance between the transformer and kNN predictions, showcasing how the approach improves over the baseline transformer model.

Sources: [labml_nn/transformers/knn/__init__.py:8-10](), [labml_nn/transformers/knn/eval_knn.py:152-153]()

---

# Page: Fine-tuning Techniques

# Fine-tuning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RWKV/configs.html](docs/RWKV/configs.html)
- [docs/RWKV/experiment.html](docs/RWKV/experiment.html)
- [docs/RWKV/index.html](docs/RWKV/index.html)
- [docs/gan/wasserstein/index.html](docs/gan/wasserstein/index.html)
- [docs/lora/experiment.html](docs/lora/experiment.html)
- [docs/lora/gpt2.html](docs/lora/gpt2.html)
- [docs/lora/index.html](docs/lora/index.html)
- [labml_nn/lora/__init__.py](labml_nn/lora/__init__.py)
- [labml_nn/lora/experiment.ipynb](labml_nn/lora/experiment.ipynb)
- [labml_nn/lora/experiment.py](labml_nn/lora/experiment.py)
- [labml_nn/lora/gpt2.py](labml_nn/lora/gpt2.py)
- [labml_nn/rwkv/__init__.py](labml_nn/rwkv/__init__.py)
- [labml_nn/rwkv/configs.py](labml_nn/rwkv/configs.py)
- [labml_nn/rwkv/experiment.py](labml_nn/rwkv/experiment.py)

</details>



Fine-tuning techniques allow adapting pre-trained language models to specific tasks or domains with minimal computational resources. This page focuses on the implementation of Low-Rank Adaptation (LoRA), a parameter-efficient fine-tuning method in the `labml_nn` repository.

## Overview

Fine-tuning large language models traditionally requires significant computational resources as all model parameters need to be updated. Parameter-efficient fine-tuning methods like LoRA reduce this computational burden by training only a small subset of parameters while keeping most of the original model weights frozen.

```mermaid
flowchart TD
    subgraph "NaturalLanguageConcepts"
        LowRankAdapt["Low-Rank Adaptation (LoRA)"]
        LowRankMatrix["Low-Rank Matrices"]
        FreezingWeights["Freezing Pre-trained Weights"]
        ParameterEfficient["Parameter-Efficient Fine-tuning"]
    end
    
    subgraph "CodeEntities"
        LoRALinear["Linear class in lora/__init__.py"]
        LoRAEmbedding["Embedding class in lora/__init__.py"]
        LoRAParams["lora_a and lora_b parameters"]
        FrozenParams["requires_grad = False on weight"]
        ScalingFactor["self.scaling = alpha / r"]
    end
    
    LowRankAdapt --> LoRALinear
    LowRankAdapt --> LoRAEmbedding
    LowRankMatrix --> LoRAParams
    FreezingWeights --> FrozenParams
    ParameterEfficient --> ScalingFactor
```

Sources: [labml_nn/lora/__init__.py:1-22](). [labml_nn/lora/experiment.py:1-12]()

## Low-Rank Adaptation (LoRA)

LoRA, introduced in the paper [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685), adds trainable low-rank matrices to the frozen pre-trained weights.

### Mathematical Formulation

If we have a pre-trained weight matrix $W_0 \in \mathbb{R}^{d \times k}$, LoRA parameterizes the update as:

$W_0 + \Delta W = W_0 + BA$

Where:
- $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$
- The rank $r \ll \min(d, k)$
- Only parameters $A$ and $B$ are trained; $W_0$ remains frozen
- $\Delta W$ is initialized to zero at the beginning of training
- The output is scaled by a factor $\alpha/r$

```mermaid
graph LR
    X["Input (x)"] --> W0["Pre-trained Weights (W₀)"]
    X --> LoRA["LoRA Path"]
    W0 --> Add["Addition"]
    LoRA --> A["Matrix A (r×k)"]
    A --> B["Matrix B (d×r)"]
    B --> Scale["Scale by α/r"]
    Scale --> Add
    Add --> Y["Output (y)"]
```

Sources: [labml_nn/lora/__init__.py:28-45]()

### Key Components

The implementation includes two main LoRA module types:

1. **LoRA Linear Layer**: Replaces standard linear layers with LoRA-augmented versions
2. **LoRA Embedding Layer**: Applies the same concept to embedding layers

Both modules maintain the original frozen weights while adding trainable low-rank matrices.

Sources: [labml_nn/lora/__init__.py:28-151]()

## Implementation Details

### LoRA Linear Layer

The `Linear` class replaces a standard linear layer by adding the low-rank adaptation:

```mermaid
graph TD
    Input["Input Vector"] --> Original["Original Linear Layer (frozen)"]
    Input --> LoRAPath["LoRA Path"]
    LoRAPath --> LoRAA["Matrix A (r×input_size)"]
    LoRAA --> LoRAB["Matrix B (output_size×r)"]
    LoRAB --> Scale["Scale by α/r"]
    Original --> Addition["Addition"]
    Scale --> Addition
    Addition --> Output["Output Vector"]
```

Key implementation details:

1. The original weight matrix (`self.weight`) is frozen with `requires_grad = False`
2. Two trainable matrices, `lora_a` and `lora_b`, form the low-rank decomposition
3. During initialization, `lora_b` is set to zero so that $\Delta W = BA$ is initially zero
4. The forward pass computes: `result = nn.functional.linear(x, self.weight) + (x @ self.lora_a.T @ self.lora_b.T) * self.scaling`

Sources: [labml_nn/lora/__init__.py:28-98]()

### LoRA Embedding Layer

The `Embedding` class applies the same concept to embedding layers:

```mermaid
graph TD
    Input["Token IDs"] --> Original["Original Embedding (frozen)"]
    Input --> LoRAPath["LoRA Path"]
    LoRAPath --> LoRAA["Matrix A (r×vocab_size)"]
    LoRAA --> LoRAB["Matrix B (embed_dim×r)"]
    LoRAB --> Scale["Scale by α/r"]
    Original --> Addition["Addition"]
    Scale --> Addition
    Addition --> Output["Embeddings"]
```

Key implementation details:

1. The original embedding weights are frozen
2. During the forward pass, it computes: `result = nn.functional.embedding(x, self.weight) + (nn.functional.embedding(x, self.lora_a.T) @ self.lora_b.T) * self.scaling`

Sources: [labml_nn/lora/__init__.py:101-151]()

## Integration with Models: GPT-2 Example

The repository demonstrates LoRA integration with GPT-2 in the `GPTModel` class:

```mermaid
graph TD
    subgraph "GPT2_Model_with_LoRA"
        Embed["token_embedding (LoRA)"]
        PosEmbed["position_embedding (LoRA)"]
        Blocks["transformer blocks"]
        LMHead["lm_head (LoRA)"]
        
        subgraph "Transformer_Block"
            AttentionNorm["attn_norm"]
            Attention["Attention"]
            FFNNorm["ffn_norm"]
            FFN["Feed-Forward Network"]
            
            subgraph "Attention_with_LoRA"
                QKVProj["qkv_projection (LoRA)"]
                OutProj["output_projection (LoRA)"]
            end
            
            subgraph "FFN_with_LoRA"
                LinearIn["linear_in (LoRA)"]
                LinearOut["linear_out (LoRA)"]
            end
        end
    end
    
    Embed --> PosEmbed
    PosEmbed --> Blocks
    Blocks --> LMHead
    
    AttentionNorm --> Attention
    Attention --> Add1["Addition"]
    FFNNorm --> FFN
    FFN --> Add2["Addition"]
    
    QKVProj --> OutProj
    LinearIn --> Act["GELU Activation"]
    Act --> LinearOut
```

The integration replaces standard PyTorch layers with LoRA-enabled versions:

1. Token and position embeddings use `Embedding` with LoRA
2. All linear projections in attention mechanisms use `Linear` with LoRA
3. Feed-forward network layers use `Linear` with LoRA 
4. The final language model head uses `Linear` with LoRA

Sources: [labml_nn/lora/gpt2.py:19-192]()

## Fine-tuning Process

```mermaid
graph TD
    subgraph "FineTuningProcess"
        LoadModel["Loading Pre-trained Model"]
        InitLoRA["Initializing LoRA Layers"]
        LoadWeights["Loading Pre-trained Weights"]
        TrainLoRA["Training LoRA Parameters"]
    end
    
    subgraph "CodeImplementation"
        Trainer["Trainer class in experiment.py"]
        LoadPretrainedWeights["_load_pretrained_weights method"]
        TrainerRun["run method in Trainer"]
        GPTModelClass["GPTModel class in gpt2.py"]
        LoRALinear["Linear class in __init__.py"]
    end
    
    LoadModel --> Trainer
    InitLoRA --> GPTModelClass
    LoadWeights --> LoadPretrainedWeights
    TrainLoRA --> TrainerRun
    
    GPTModelClass --> LoRALinear
```

The fine-tuning process involves several steps:

### 1. Model Initialization

The `Trainer` class initializes a GPT-2 model with LoRA layers:

```python
self.model = GPTModel(
    layer_norm_epsilon=self.layer_norm_epsilon,
    d_model=self.d_model,
    n_layers=self.n_layers,
    n_heads=self.n_heads,
    n_positions=self.n_positions,
    vocab_size=self.vocab_size,
    r=self.lora_r,  # LoRA rank parameter
)
```

Sources: [labml_nn/lora/experiment.py:119-136]()

### 2. Loading Pre-trained Weights

The `_load_pretrained_weights` method loads pre-trained GPT-2 weights from HuggingFace:

1. Loads the original model using `AutoModelForCausalLM.from_pretrained("gpt2")`
2. Maps parameters from HuggingFace format to the custom implementation
3. Loads weights with `strict=False` to allow missing LoRA parameters
4. Verifies that only LoRA weights are not loaded from the pre-trained model

Sources: [labml_nn/lora/experiment.py:64-117]()

### 3. Training Loop

The `run` method in the `Trainer` class handles the training loop:

1. For each batch, processes input tokens through the model
2. Computes the cross-entropy loss
3. Performs backpropagation and optimizer steps
4. Only LoRA parameters receive gradient updates since original weights are frozen

Sources: [labml_nn/lora/experiment.py:143-169]()

### 4. Optimizer Configuration

The Adam optimizer is used with a configurable learning rate, optimizing only the trainable LoRA parameters:

```python
self.optimizer = Adam(self.model.parameters(), lr=self.learning_rate)
```

Sources: [labml_nn/lora/experiment.py:138]()

## Configuration Options

The implementation provides several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `lora_r` | Rank of LoRA matrices | 32 |
| `d_model` | Model embedding dimension | 768 (GPT-2) |
| `n_layers` | Number of transformer layers | 12 (GPT-2) |
| `n_heads` | Number of attention heads | 12 (GPT-2) |
| `learning_rate` | Learning rate for optimizer | 1e-4 |
| `batch_size` | Batch size for training | 32 |
| `epochs` | Number of training epochs | 10 |

Sources: [labml_nn/lora/experiment.py:32-49]()

## Example Usage

A complete example of fine-tuning GPT-2 with LoRA is provided in the `experiment.ipynb` notebook:

1. Install the library: `pip install labml-nn`
2. Import the `Trainer` class
3. Create and configure the experiment
4. Initialize the model and train

```python
from labml_nn.lora.experiment import Trainer
from labml import experiment

experiment.create(name="lora_gpt2")
trainer = Trainer()
experiment.configs(trainer)
trainer.initialize()

with experiment.start():
    trainer.run()
```

Sources: [labml_nn/lora/experiment.ipynb:1-74]()

## Advantages of LoRA

1. **Parameter Efficiency**: Significantly reduces the number of trainable parameters
   - For GPT-2 (124M params), with r=32, LoRA adds only ~4M trainable parameters
   
2. **Memory Efficiency**: Requires less GPU memory during training
   - Original weights don't need gradient storage
   
3. **Training Stability**: Often leads to more stable fine-tuning

4. **Model Composition**: Multiple LoRA adaptations can be combined or switched

Sources: [labml_nn/lora/__init__.py:1-22](), [labml_nn/lora/experiment.py:1-12]()

## Comparison with Other Fine-tuning Techniques

LoRA offers several advantages over other fine-tuning approaches:

| Technique | Parameter Efficiency | Training Stability | Implementation Complexity |
|-----------|---------------------|-------------------|---------------------------|
| Full Fine-tuning | Low | Medium | Low |
| LoRA | High | High | Medium |
| Adapter Layers | Medium | Medium | Medium |
| Prompt Tuning | Very High | Low | High |

The repository currently focuses on LoRA, but adaptation to other techniques would be possible within the same architecture.

## Conclusion

The LoRA implementation in this repository provides an efficient way to fine-tune large language models like GPT-2. By adding trainable low-rank matrices while keeping the original weights frozen, it significantly reduces computational requirements while maintaining model performance.

Future extensions could include additional parameter-efficient fine-tuning techniques or integration with more model architectures.

Sources: [labml_nn/lora/__init__.py](), [labml_nn/lora/experiment.py](), [labml_nn/lora/gpt2.py]()

---

# Page: Low-Rank Adaptation (LoRA)

# Low-Rank Adaptation (LoRA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RWKV/configs.html](docs/RWKV/configs.html)
- [docs/RWKV/experiment.html](docs/RWKV/experiment.html)
- [docs/RWKV/index.html](docs/RWKV/index.html)
- [docs/gan/wasserstein/index.html](docs/gan/wasserstein/index.html)
- [docs/lora/experiment.html](docs/lora/experiment.html)
- [docs/lora/gpt2.html](docs/lora/gpt2.html)
- [docs/lora/index.html](docs/lora/index.html)
- [labml_nn/lora/__init__.py](labml_nn/lora/__init__.py)
- [labml_nn/lora/experiment.ipynb](labml_nn/lora/experiment.ipynb)
- [labml_nn/lora/experiment.py](labml_nn/lora/experiment.py)
- [labml_nn/lora/gpt2.py](labml_nn/lora/gpt2.py)
- [labml_nn/rwkv/__init__.py](labml_nn/rwkv/__init__.py)
- [labml_nn/rwkv/configs.py](labml_nn/rwkv/configs.py)
- [labml_nn/rwkv/experiment.py](labml_nn/rwkv/experiment.py)

</details>



Low-Rank Adaptation (LoRA) is a technique for efficiently fine-tuning large language models by freezing the pre-trained model weights and injecting trainable rank decomposition matrices into each layer of the transformer. This method significantly reduces the number of trainable parameters while maintaining model quality, making fine-tuning large models more practical with limited computational resources.

This page documents the implementation of LoRA in the labml_nn library based on the paper [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685).

## Core Concept

LoRA works by freezing the pre-trained weights and adding a low-rank decomposition that can be trained efficiently:

1. For a pre-trained weight matrix $W_0 \in \mathbb{R}^{d \times k}$, LoRA introduces:
   - $W_0 + \Delta W = W_0 + BA$
   - Where $B \in \mathbb{R}^{d \times r}$, $A \in \mathbb{R}^{r \times k}$, and rank $r \ll \min(d, k)$

2. During fine-tuning:
   - Original weights $W_0$ are frozen (not updated)
   - Only $A$ and $B$ matrices are trained (significantly fewer parameters)
   - $\Delta W$ is initialized to zero at the beginning of training

3. The output is scaled by a factor $\frac{\alpha}{r}$ where $\alpha$ is a hyperparameter

```mermaid
flowchart LR
    subgraph "LoRA Architecture"
        W0["Pre-trained weights\n(Frozen)"]
        A["Matrix A\n(r × k)"]
        B["Matrix B\n(d × r)"]
        mult["×"]
        scale["× α/r"]
        add["+"]
        
        A --> mult
        B --> mult
        mult --> scale
        W0 --> add
        scale --> add
        add --> output["Modified Output"]
    end
```

Sources: [labml_nn/lora/__init__.py:28-98]()

## LoRA Components

The implementation provides two key LoRA components:

### LoRA Linear Layer

Replaces standard linear layers with LoRA-enhanced versions. It combines the frozen pre-trained weights with trainable low-rank matrices.

```mermaid
flowchart TD
    subgraph "LoRA Linear Layer"
        input["Input (x)"] --> originalpathway["Original Pathway"]
        input --> lorapathway["LoRA Pathway"]
        
        originalpathway --> W0["Pre-trained Linear\nW₀ (frozen)"]
        lorapathway --> A["Matrix A\n(r × in_features)"]
        A --> BA["Matrix B\n(out_features × r)"]
        BA --> scale["Scale by α/r"]
        
        W0 --> add("+")
        scale --> add
        add --> output["Output"]
    end
```

Implementation details:
- The pre-trained weight matrix $W_0$ is frozen
- Matrices $A$ and $B$ are trainable parameters
- $A$ is initialized with Kaiming initialization
- $B$ is initialized to zero, ensuring $\Delta W = BA$ is zero at initialization
- The output is computed as `x @ W0.T + (x @ A.T @ B.T) * scaling`

Sources: [labml_nn/lora/__init__.py:28-98]()

### LoRA Embedding Layer

Applies the same concept to embedding layers, replacing standard embeddings with LoRA-enhanced versions.

```mermaid
flowchart TD
    subgraph "LoRA Embedding Layer"
        input["Input (token ids)"] --> originalpathway["Original Pathway"]
        input --> lorapathway["LoRA Pathway"]
        
        originalpathway --> W0["Original Embedding\nW₀ (frozen)"]
        lorapathway --> A["Matrix A\n(r × num_embeddings)"]
        A --> BA["Matrix B\n(embedding_dim × r)"]
        BA --> scale["Scale by α/r"]
        
        W0 --> add("+")
        scale --> add
        add --> output["Embedding Output"]
    end
```

Implementation details:
- The pre-trained embedding matrix is frozen
- Matrices $A$ and $B$ are trainable parameters
- $A$ is initialized with normal distribution
- $B$ is initialized to zero
- Output is computed as `embedding(x, W0) + (embedding(x, A.T) @ B.T) * scaling`

Sources: [labml_nn/lora/__init__.py:101-151]()

## LoRA in GPT-2 Architecture

The implementation demonstrates the use of LoRA modules in a GPT-2 model, applying LoRA to all linear transformations in the model.

```mermaid
flowchart TD
    subgraph "GPT-2 with LoRA"
        input["Input Tokens"]
        
        input --> te["Token Embedding\n(with LoRA)"]
        input --> pe["Position Embedding\n(with LoRA)"]
        
        te --> add1(("+"))
        pe --> add1
        add1 --> blocks["Transformer Blocks"]
        
        subgraph "Transformer Block"
            ln1["Layer Norm"] --> attn["Multi-Head Attention"]
            subgraph "Multi-Head Attention with LoRA"
                qkv["QKV Projection\n(with LoRA)"]
                out["Output Projection\n(with LoRA)"]
            end
            ln2["Layer Norm"] --> ffn["Feed-Forward Network"]
            subgraph "FFN with LoRA"
                lin1["Linear In\n(with LoRA)"]
                lin2["Linear Out\n(with LoRA)"]
            end
        end
        
        blocks --> ln_f["Final Layer Norm"]
        ln_f --> lmhead["LM Head\n(with LoRA)"]
        lmhead --> output["Output Logits"]
    end
```

Key components using LoRA:
1. Token and position embeddings
2. Attention QKV projections
3. Attention output projections
4. Feed-forward network linear layers
5. Final language model head

Sources: [labml_nn/lora/gpt2.py:19-192]()

## LoRA-Enhanced Components in GPT-2

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Token Embedding | Transforms token IDs to embeddings | `GPTModel.token_embedding` using `Embedding` with LoRA |
| Position Embedding | Adds positional information | `GPTModel.position_embedding` using `Embedding` with LoRA |
| QKV Projection | Projects input to queries, keys, values | `MultiHeadAttention.qkv_projection` using `Linear` with LoRA |
| Attention Output | Projects attention output to model dimension | `MultiHeadAttention.output_projection` using `Linear` with LoRA |
| FFN Input | First linear layer in feed-forward network | `FFN.linear_in` using `Linear` with LoRA |
| FFN Output | Second linear layer in feed-forward network | `FFN.linear_out` using `Linear` with LoRA |
| LM Head | Projects to vocabulary for token prediction | `GPTModel.lm_head` using `Linear` with LoRA |

Sources: [labml_nn/lora/gpt2.py:19-192]()

## Fine-tuning Process

The implementation includes a training flow for fine-tuning GPT-2 with LoRA on the Tiny Shakespeare dataset.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        init["Initialize GPT-2 with LoRA modules"]
        load["Load pre-trained GPT-2 weights"]
        freeze["Freeze original parameters"]
        train["Train only LoRA parameters\n(A and B matrices)"]
        infer["Inference with combined\nW₀ + BA weights"]
        
        init --> load
        load --> freeze
        freeze --> train
        train --> infer
    end
```

Key features of the training process:
1. A trainer class `Trainer` manages the fine-tuning process
2. Pre-trained GPT-2 weights are loaded from Hugging Face
3. Parameter mapping is performed to match the model's architecture
4. Only LoRA parameters are trained, original weights remain frozen
5. Adam optimizer is used with a learning rate of 1e-4
6. A cross-entropy loss function is used for training

Implementation details:
- The `_load_pretrained_weights` method loads pre-trained weights and maps them to the model
- Weight matrices from convolutional layers are transposed to match the linear layers
- When loading weights, `strict=False` is used because LoRA parameters are not in the original model
- The trainer verifies that only LoRA parameters are missing in the loaded state

Sources: [labml_nn/lora/experiment.py:26-169]()

## Hyperparameters

Key hyperparameters for LoRA fine-tuning:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `lora_r` | Rank of the low-rank matrices | 32 |
| `alpha` | Scaling parameter | Equal to `r` if not specified |
| `learning_rate` | Learning rate for Adam optimizer | 1e-4 |
| `batch_size` | Training batch size | 32 |
| `epochs` | Number of training epochs | 10 |
| `context_len` | Context length for training | 512 |

Sources: [labml_nn/lora/experiment.py:26-52]()

## Benefits of LoRA

1. **Parameter Efficiency**:
   - LoRA dramatically reduces the number of trainable parameters
   - For a model with `d` and `k` dimensions and rank `r`, the reduction is by a factor of `dk/(r(d+k))`

2. **Memory Efficiency**:
   - Requires much less GPU memory compared to full fine-tuning
   - No need to store optimizer states for frozen parameters

3. **Adaptability**:
   - Multiple LoRA adapters can be trained for different tasks
   - Adapters can be switched without changing the base model

4. **Performance**:
   - Despite fewer parameters, LoRA often achieves performance comparable to full fine-tuning

## Evaluation and Usage

To evaluate the fine-tuned model or use it for inference:

1. Forward pass includes both the frozen weights and LoRA adaptations
2. During inference, the LoRA matrices can be merged with the original weights:
   - `W_merged = W₀ + (α/r) * BA`
   - This eliminates inference-time overhead

## Example Usage

The implementation includes a practical example of fine-tuning GPT-2 with LoRA on the Tiny Shakespeare dataset, available as a Colab notebook. The process includes:

1. Loading the pre-trained GPT-2 model
2. Adding LoRA modules to the model
3. Configuring the training process
4. Fine-tuning on Tiny Shakespeare
5. Evaluating the fine-tuned model

Sources: [labml_nn/lora/experiment.py:1-190](), [labml_nn/lora/experiment.ipynb:1-97]()

## Relationship to Other Fine-tuning Techniques

LoRA is part of a family of parameter-efficient fine-tuning methods:

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-tuning Methods"
        ft["Full Fine-tuning\n(All parameters)"]
        
        peft["Parameter-Efficient Methods"]
        
        peft --> lora["LoRA\n(Low-Rank Adaptations)"]
        peft --> prefix["Prefix Tuning\n(Adds prefix tokens)"]
        peft --> prompt["Prompt Tuning\n(Soft prompts)"]
        peft --> adapter["Adapter Methods\n(Add adapter modules)"]
    end
```

LoRA differs from other methods by:
1. Not adding extra inference latency (when matrices are merged)
2. Maintaining the exact same model architecture
3. Being applicable to any weight matrix, not just attention
4. Offering precise control over parameter count through rank `r`

---

# Page: Generative Models

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/diffusion/ddpm/experiment.html](docs/diffusion/ddpm/experiment.html)
- [docs/diffusion/ddpm/index.html](docs/diffusion/ddpm/index.html)
- [docs/diffusion/ddpm/readme.html](docs/diffusion/ddpm/readme.html)
- [docs/gan/index.html](docs/gan/index.html)
- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/diffusion/ddpm/__init__.py](labml_nn/diffusion/ddpm/__init__.py)
- [labml_nn/diffusion/ddpm/experiment.ipynb](labml_nn/diffusion/ddpm/experiment.ipynb)
- [labml_nn/diffusion/ddpm/experiment.py](labml_nn/diffusion/ddpm/experiment.py)
- [labml_nn/diffusion/ddpm/readme.md](labml_nn/diffusion/ddpm/readme.md)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



## Introduction and Overview

This document covers the generative model implementations in the `labml_nn` repository, providing an overview of different approaches to generating new data that resembles training examples. Generative models learn the underlying distribution of data, enabling them to synthesize novel examples, unlike discriminative models that only learn boundaries between classes.

This repository implements four main types of generative models:

1. Diffusion Models - specifically Denoising Diffusion Probabilistic Models (DDPM)
2. Generative Adversarial Networks (GANs) - various architectures and improvements
3. SketchRNN - specialized for sketch drawing generation
4. Capsule Networks - a different approach to feature representation

For fine-tuning techniques, see [Fine-tuning Techniques](#3).

```mermaid
graph TD
    G["Generative Models"] --> D["Diffusion Models"]
    G --> GAN["Generative Adversarial Networks"]
    G --> S["SketchRNN"]
    G --> C["Capsule Networks"]
    
    D --> DDPM["DDPM - Denoising Diffusion\nProbabilistic Models"]
    
    GAN --> GAN1["Original GAN"]
    GAN --> GAN2["DCGAN"]
    GAN --> GAN3["CycleGAN"]
    GAN --> GAN4["Wasserstein GAN"]
    GAN --> GAN5["WGAN with Gradient Penalty"]
    GAN --> GAN6["StyleGAN 2"]
    
    S --> SEQ["Sequence-to-Sequence VAE\nfor Sketch Generation"]
    
    C --> CapsNet["Dynamic Routing\nBetween Capsules"]
```

Sources: [labml_nn/diffusion/ddpm/__init__.py](labml_nn/diffusion/ddpm/__init__.py), [docs/gan/index.html](docs/gan/index.html), [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py), [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)

## Diffusion Models

Diffusion models are a class of generative models that work by gradually adding noise to data and then learning to reverse this process. The repository implements Denoising Diffusion Probabilistic Models (DDPM) based on the paper "Denoising Diffusion Probabilistic Models".

### DDPM Algorithm

The DDPM process involves:

1. **Forward Process**: Gradually adding noise to data over T timesteps
2. **Reverse Process**: Learning to predict and remove this noise to generate new samples
3. **Training**: Optimizing a noise prediction network using simplified loss

```mermaid
graph TD
    subgraph "DDPM Process"
        A["Data x₀"] -->|"Forward Process\nq(xₜ|x₀)"| B["Noisy Data xₜ"]
        B --> C["UNet Model\nε_θ(xₜ,t)"]
        C --> D["Noise Prediction"]
        E["Random Noise xT"] -->|"Sampling Process\np_sample"| F["Generated Sample x₀"]
    end
    
    subgraph "Code Implementation"
        DD["DenoiseDiffusion Class"] --> QS["q_sample()\nAdd noise to data"]
        DD --> PS["p_sample()\nRemove noise step"]
        DD --> LS["loss()\nTrain noise predictor"]
        UN["UNet Class"] --> TM["Time Embedding"]
        UN --> DN["Down/Up Sampling"]
        UN --> AT["Attention Blocks"]
    end
```

Sources: [labml_nn/diffusion/ddpm/__init__.py:172-287](labml_nn/diffusion/ddpm/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:34-159](labml_nn/diffusion/ddpm/experiment.py)

### Key Components

The DDPM implementation consists of:

1. **DenoiseDiffusion Class** - Core algorithm managing forward and reverse processes
   - `q_xt_x0()` - Gets distribution of noisy data at time t
   - `q_sample()` - Samples noisy data by adding noise
   - `p_sample()` - Samples from the reverse process by predicting noise
   - `loss()` - Calculates the simplified loss for training

2. **UNet Model** - Neural network architecture for noise prediction
   - Time embedding to condition on diffusion step
   - Down/up sampling path with residual connections
   - Self-attention layers at specific resolutions

3. **Training Configuration**
   - Support for MNIST and CelebA datasets
   - Configurable hyperparameters like number of steps, learning rate
   - Visualization of generated samples during training

Sources: [labml_nn/diffusion/ddpm/__init__.py:172-287](labml_nn/diffusion/ddpm/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:80-156](labml_nn/diffusion/ddpm/experiment.py)

## Generative Adversarial Networks (GANs)

The repository implements several GAN variants, each improving on the original adversarial training approach.

### GAN Architecture

GANs consist of two competing networks:
1. **Generator** - Creates fake samples from random noise
2. **Discriminator** - Attempts to distinguish real from fake samples

These networks train in an adversarial process where the generator improves at creating realistic samples as the discriminator improves at detection.

```mermaid
graph TD
    subgraph "GAN Training Process"
        A["Random Noise z"] --> B["Generator G(z)"]
        B --> C["Generated Samples"]
        C --> D["Discriminator D"]
        E["Real Samples"] --> D
        D --> F["Real/Fake Classification"]
        F -->|"Generator Loss"| B
        F -->|"Discriminator Loss"| D
    end
    
    subgraph "GAN Variants"
        OR["Original GAN"] --> FC["Fully Connected Nets"]
        DC["DCGAN"] --> CV["Convolutional Architecture"]
        CY["CycleGAN"] --> CYC["Cycle Consistency"]
        WG["Wasserstein GAN"] --> WD["Wasserstein Distance"]
        GP["WGAN-GP"] --> GRP["Gradient Penalty"]
        ST["StyleGAN2"] --> STY["Style-based Generator"]
    end
```

Sources: [docs/gan/index.html:74-79](docs/gan/index.html)

### Implemented GAN Variants

The repository includes these GAN architectures:

1. **Original GAN** - The foundational implementation with MLPs
2. **DCGAN** - Uses convolutional networks for better image generation
3. **CycleGAN** - For unpaired image-to-image translation with cycle consistency
4. **Wasserstein GAN** - Uses Wasserstein distance for more stable training
5. **WGAN with Gradient Penalty** - Improves WGAN with gradient penalty
6. **StyleGAN 2** - High-resolution image generation with style-based generator

Each implementation includes detailed annotations explaining the architecture and training methods.

Sources: [docs/gan/index.html:74-79](docs/gan/index.html)

## SketchRNN

SketchRNN is an implementation of the paper "A Neural Representation of Sketch Drawings". It's a sequence-to-sequence variational autoencoder that learns to generate sketch drawings by predicting a series of strokes.

### Architecture

The model consists of:
1. **Encoder** - Bidirectional LSTM processing input strokes
2. **Latent Space** - VAE sampling to create the latent representation
3. **Decoder** - LSTM decoder predicting strokes as mixture of bivariate Gaussians

```mermaid
graph TD
    subgraph "SketchRNN Architecture"
        A["Input Sketch\n(sequence of strokes)"] --> B["EncoderRNN\n(BiLSTM)"]
        B --> C["Latent Vector z\n(VAE sampling)"]
        C --> D["DecoderRNN\n(LSTM)"]
        D --> E["BivariateGaussianMixture"]
        E --> F["Generated Strokes"]
    end
    
    subgraph "Code Implementation"
        SD["StrokesDataset\nClass"] --> DP["Data Preprocessing"]
        ER["EncoderRNN"] --> LV["z, mu, sigma_hat\nLatent Variables"]
        DR["DecoderRNN"] --> BGM["BivariateGaussianMixture"]
        BGM --> QD["q Distribution\n(pen state)"]
        BGM --> GMD["Gaussian Mixture\n(coordinates)"]
        RL["ReconstructionLoss"] --> TL["Total Loss"]
        KL["KLDivLoss"] --> TL
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:50-126](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:197-238](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:241-307](labml_nn/sketch_rnn/__init__.py)

### Implementation Details

The SketchRNN implementation includes:

1. **StrokesDataset** - Loads and preprocesses stroke-based drawings
   - Handles sequence data of form (Δx, Δy, pen_state)
   - Scales and normalizes stroke data

2. **EncoderRNN** - Processes input strokes
   - Bidirectional LSTM encoder
   - Produces mean (μ) and log variance (σ̂) for latent space

3. **DecoderRNN** - Generates new strokes
   - LSTM decoder conditioned on latent vector z
   - Outputs mixture of Gaussian distributions for stroke coordinates
   - Predicts pen state probabilities (pen down, pen up, end-of-sequence)

4. **BivariateGaussianMixture** - Models stroke coordinates
   - Mixture of bivariate Gaussian distributions
   - Temperature adjustment for sampling

5. **Loss Functions**
   - Reconstruction loss for stroke coordinates and pen states
   - KL divergence loss for latent space regularization

6. **Sampler** - Generates new sketches from the model

Sources: [labml_nn/sketch_rnn/__init__.py:50-126](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:129-178](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:197-307](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:312-361](labml_nn/sketch_rnn/__init__.py), [labml_nn/sketch_rnn/__init__.py:370-455](labml_nn/sketch_rnn/__init__.py)

## Capsule Networks

Capsule Networks represent a different approach to feature representation, using vectors of neurons (capsules) instead of scalar neurons. While not strictly generative in the traditional sense, they include a reconstruction network that acts as a regularizer.

### Architecture

The Capsule Network implementation includes:

1. **Squash Function** - Non-linear activation that preserves vector direction
2. **Router** - Dynamic routing algorithm between capsule layers
3. **MarginLoss** - Loss function for classification with capsules
4. **Reconstruction Network** - Decoder to reconstruct input from capsule outputs

```mermaid
graph TD
    subgraph "Capsule Network Architecture"
        A["Input Image"] --> B["Convolutional Layer"]
        B --> C["Primary Capsules"]
        C --> D["Router\n(Dynamic Routing)"]
        D --> E["Digit Capsules"]
        E --> F["Length Calculation"]
        F --> G["Classification"]
        
        E --> H["Reconstruction Network"]
        H --> I["Reconstructed Image"]
    end
    
    subgraph "Code Implementation"
        SQ["Squash Class"] --> VA["Vector Activation"]
        RT["Router Class"] --> DR["Dynamic Routing Algorithm"]
        RT --> WM["Weight Matrix W_ij"]
        ML["MarginLoss"] --> PL["Positive/Negative Terms"]
        MN["MNISTCapsuleNetworkModel"] --> CN["Conv1 (9×9)"]
        MN --> PC["Primary Capsules"]
        MN --> DC["Digit Capsules"]
        MN --> RN["Reconstruction Network"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:39-71](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:73-134](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:136-186](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/mnist.py:29-97](labml_nn/capsule_networks/mnist.py)

### Key Components

1. **Squash Function** - Normalizes vector length while preserving direction
   ```
   v_j = (||s_j||² / (1 + ||s_j||²)) * (s_j / ||s_j||)
   ```

2. **Router** - Implements dynamic routing between capsules:
   - Calculates initial predictions û_j|i = W_ij u_i
   - Iteratively updates coupling coefficients c_ij
   - Computes weighted sum s_j = Σ_i c_ij û_j|i
   - Applies squash function to get v_j

3. **MarginLoss** - Classification loss function:
   ```
   L_k = T_k max(0, m⁺ - ||v_k||)² + λ(1-T_k)max(0, ||v_k|| - m⁻)²
   ```

4. **MNIST Model** - Complete implementation for MNIST digit classification:
   - Convolutional layer to extract initial features
   - Primary capsules created from convolutional features
   - Digit capsules connected via dynamic routing
   - Reconstruction network for regularization

Sources: [labml_nn/capsule_networks/__init__.py:39-71](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:73-134](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/__init__.py:136-186](labml_nn/capsule_networks/__init__.py), [labml_nn/capsule_networks/mnist.py:29-97](labml_nn/capsule_networks/mnist.py)

## Training Infrastructure

Each generative model implementation is supported by the repository's training infrastructure, which includes:

1. **Configs Classes** - Configuration management for experiments
   - Hyperparameter settings
   - Dataset loading and preprocessing
   - Model initialization
   - Training loop management

2. **Loss Functions** - Model-specific loss functions
   - Reconstruction losses
   - KL divergence losses
   - Adversarial losses

3. **Visualization** - Tools to visualize generated samples
   - Image generation during training
   - Sample plotting and visualization
   - Interpolation in latent space

4. **Experiment Tracking** - Integration with labml for experiment tracking
   - Loss tracking
   - Sample visualization
   - Model checkpointing

```mermaid
graph TD
    subgraph "Training Infrastructure"
        A["Configs Classes"] --> B["Model Initialization"]
        A --> C["Dataset Loading"]
        A --> D["Training Loop"]
        
        E["Loss Functions"] --> F["Optimization"]
        F --> D
        
        D --> G["Visualization"]
        D --> H["Checkpoint Saving"]
        D --> I["Metric Tracking"]
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:458-611](labml_nn/sketch_rnn/__init__.py), [labml_nn/diffusion/ddpm/experiment.py:34-159](labml_nn/diffusion/ddpm/experiment.py), [labml_nn/capsule_networks/mnist.py:100-159](labml_nn/capsule_networks/mnist.py)

## Summary

The generative models in this repository represent a diverse set of approaches to data generation:

- **Diffusion Models (DDPM)** - Progressive denoising approach
- **GANs** - Adversarial training between generator and discriminator
- **SketchRNN** - Sequence-based VAE for sketch generation
- **Capsule Networks** - Alternative neural architecture with reconstruction capability

Each implementation provides detailed annotations explaining the theory, architecture, and training process, making them valuable resources for understanding and extending generative models.

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/diffusion/ddpm/evaluate.html](docs/diffusion/ddpm/evaluate.html)
- [docs/diffusion/ddpm/experiment.html](docs/diffusion/ddpm/experiment.html)
- [docs/diffusion/ddpm/index.html](docs/diffusion/ddpm/index.html)
- [docs/diffusion/ddpm/readme.html](docs/diffusion/ddpm/readme.html)
- [docs/diffusion/ddpm/unet.html](docs/diffusion/ddpm/unet.html)
- [labml_nn/diffusion/ddpm/__init__.py](labml_nn/diffusion/ddpm/__init__.py)
- [labml_nn/diffusion/ddpm/evaluate.py](labml_nn/diffusion/ddpm/evaluate.py)
- [labml_nn/diffusion/ddpm/experiment.ipynb](labml_nn/diffusion/ddpm/experiment.ipynb)
- [labml_nn/diffusion/ddpm/experiment.py](labml_nn/diffusion/ddpm/experiment.py)
- [labml_nn/diffusion/ddpm/readme.md](labml_nn/diffusion/ddpm/readme.md)
- [labml_nn/diffusion/ddpm/unet.py](labml_nn/diffusion/ddpm/unet.py)

</details>



This page documents the implementation of Denoising Diffusion Probabilistic Models (DDPM) in the codebase. Diffusion models are a class of generative models that learn to generate data by gradually denoising a variable initialized with random noise. The implementation is based on the paper "Denoising Diffusion Probabilistic Models" by Ho et al.

## System Overview

The diffusion model implementation consists of two main processes:

1. **Forward Process**: Gradually adds noise to data over T timesteps
2. **Reverse Process**: Learns to denoise data by predicting and removing noise at each step

### Diffusion Model Architecture

```mermaid
flowchart TD
    A["Input Data x₀"] --> B["Forward Process q(xₜ|x₀)"]
    B --> C["Noisy Data xₜ"]
    C --> D["Noise Prediction Model ε_θ(xₜ, t)"]
    D --> E["Predicted Noise ε"]
    E --> F["Loss Calculation"]
    G["Random Noise xT"] --> H["Reverse Process p_θ(x₀|xₜ)"]
    D --> H
    H --> I["Generated Sample x₀"]
```

Sources:
- [labml_nn/diffusion/ddpm/__init__.py:11-161]()
- [labml_nn/diffusion/ddpm/unet.py:8-22]()

## Core Components

### DenoiseDiffusion Class

The `DenoiseDiffusion` class is the central implementation of the diffusion process, handling noise schedules, sampling, and loss calculation:

```mermaid
classDiagram
    class DenoiseDiffusion {
        +eps_model: nn.Module
        +n_steps: int
        +beta: Tensor
        +alpha: Tensor
        +alpha_bar: Tensor
        +sigma2: Tensor
        +q_xt_x0(x0, t) Tuple[Tensor, Tensor]
        +q_sample(x0, t, eps) Tensor
        +p_sample(xt, t) Tensor
        +loss(x0, noise) Tensor
    }
```

Sources:
- [labml_nn/diffusion/ddpm/__init__.py:172-287]()

Key methods include:
- `q_xt_x0`: Calculates the parameters of distribution q(x_t|x_0)
- `q_sample`: Samples from q(x_t|x_0) by adding noise to x_0
- `p_sample`: Samples from p_θ(x_{t-1}|x_t) to denoise one step
- `loss`: Calculates the simplified loss for training

### Noise Prediction with U-Net

The system uses a U-Net architecture to predict noise. The U-Net model has:

1. A contracting path (downsampling)
2. An expanding path (upsampling) 
3. Skip connections between corresponding layers
4. Time step embeddings to condition the model

```mermaid
flowchart TD
    subgraph "UNet Architecture"
        Input["Input (x_t, t)"] --> TimeEmb["TimeEmbedding"]
        Input --> ImgProj["ImageProjection"]
        
        ImgProj --> DownPath["Downsampling Path"]
        DownPath --> Middle["MiddleBlock"]
        Middle --> UpPath["Upsampling Path"]
        
        TimeEmb --> DownPath
        TimeEmb --> Middle
        TimeEmb --> UpPath
        
        DownPath --"Skip Connections"--> UpPath
        
        UpPath --> Final["Final Normalization & Conv"]
        Final --> Output["Output (Noise Prediction)"]
    end
    
    subgraph "Components"
        subgraph "DownBlock"
            DB_in["Input"] --> DB_res["ResidualBlock"]
            DB_res --> DB_attn["Optional AttentionBlock"]
            DB_attn --> DB_out["Output"]
        end
        
        subgraph "UpBlock"
            UB_in["Input + Skip Connection"] --> UB_res["ResidualBlock"]
            UB_res --> UB_attn["Optional AttentionBlock"]
            UB_attn --> UB_out["Output"]
        end
        
        subgraph "ResidualBlock"
            RB_in["Input"] --> RB_norm1["GroupNorm + Activation"]
            RB_norm1 --> RB_conv1["Conv2D"]
            TimeEmb2["TimeEmbedding"] --> RB_temb["Linear + Activation"]
            RB_temb --> RB_add["Add to Features"]
            RB_conv1 --> RB_add
            RB_add --> RB_norm2["GroupNorm + Activation"]
            RB_norm2 --> RB_conv2["Conv2D"]
            RB_in --"Shortcut"--> RB_skip["Optional Projection"]
            RB_skip --> RB_out["Add Shortcut + Output"]
            RB_conv2 --> RB_out
        end
    end
```

Sources:
- [labml_nn/diffusion/ddpm/unet.py:308-417]()
- [labml_nn/diffusion/ddpm/unet.py:86-140]()
- [labml_nn/diffusion/ddpm/unet.py:211-248]()

## Mathematical Foundation

### Forward Process

The forward process gradually adds noise to the data over T timesteps:

```
q(x_t | x_{t-1}) = N(x_t; √(1-β_t) x_{t-1}, β_t I)
q(x_{1:T} | x_0) = ∏_{t=1}^T q(x_t | x_{t-1})
```

Where β_1, ..., β_T is the variance schedule. This can be simplified to sample x_t directly:

```
q(x_t|x_0) = N(x_t; √(α̅_t) x_0, (1-α̅_t) I)
```

Where α_t = 1 - β_t and α̅_t = ∏_{s=1}^t α_s

In the code, this is implemented in the `q_sample` method which adds noise to the input:

```python
def q_sample(self, x0: torch.Tensor, t: torch.Tensor, eps: Optional[torch.Tensor] = None):
    # Sample from q(x_t|x_0)
    # Get epsilon if not provided
    if eps is None:
        eps = torch.randn_like(x0)
    
    # Get mean and variance of q(x_t|x_0)
    mean, var = self.q_xt_x0(x0, t)
    # Sample from q(x_t|x_0)
    return mean + (var ** 0.5) * eps
```

Sources:
- [labml_nn/diffusion/ddpm/__init__.py:23-41]()
- [labml_nn/diffusion/ddpm/__init__.py:198-231]()

### Reverse Process

The reverse process removes noise starting from x_T ~ N(0, I):

```
p_θ(x_{t-1} | x_t) = N(x_{t-1}; μ_θ(x_t, t), σ_t^2 I)
p_θ(x_{0:T}) = p_θ(x_T) ∏_{t=1}^T p_θ(x_{t-1} | x_t)
```

Where the mean μ_θ(x_t, t) is parameterized by:

```
μ_θ(x_t, t) = (1/√α_t) * (x_t - (β_t/√(1-α̅_t)) * ε_θ(x_t, t))
```

In the code, the `p_sample` method implements this by predicting the noise and using it to determine the prior mean:

```python
def p_sample(self, xt: torch.Tensor, t: torch.Tensor):
    # Sample from p_θ(x_{t-1}|x_t)
    # Predict noise
    eps_theta = self.eps_model(xt, t)
    # Get α_t and α̅_t
    alpha = gather(self.alpha, t)
    alpha_bar = gather(self.alpha_bar, t)
    # Calculate mean
    eps_coef = (1 - alpha) / (1 - alpha_bar) ** .5
    mean = 1 / (alpha ** 0.5) * (xt - eps_coef * eps_theta)
    # Calculate variance
    var = gather(self.sigma2, t)
    # Sample and return
    eps = torch.randn(xt.shape, device=xt.device)
    return mean + (var ** .5) * eps
```

Sources:
- [labml_nn/diffusion/ddpm/__init__.py:42-54]()
- [labml_nn/diffusion/ddpm/__init__.py:232-262]()

### Loss Function

The simplified loss function is:

```
L_simple(θ) = E_{t,x_0,ε} [||ε - ε_θ(√(α̅_t) x_0 + √(1-α̅_t)ε, t)||²]
```

This trains the model to predict the noise that was added to the image.

The implementation selects a random timestep for each image in a batch and computes the MSE between the true and predicted noise:

```python
def loss(self, x0: torch.Tensor, noise: Optional[torch.Tensor] = None):
    # Get batch size
    batch_size = x0.shape[0]
    # Get random t for each sample
    t = torch.randint(0, self.n_steps, (batch_size,), device=x0.device, dtype=torch.long)
    
    # Generate random noise if not provided
    if noise is None:
        noise = torch.randn_like(x0)
    
    # Get x_t by adding noise to x_0
    xt = self.q_sample(x0, t, eps=noise)
    # Predict noise
    eps_theta = self.eps_model(xt, t)
    
    # Return MSE loss
    return F.mse_loss(noise, eps_theta)
```

Sources:
- [labml_nn/diffusion/ddpm/__init__.py:147-149]()
- [labml_nn/diffusion/ddpm/__init__.py:264-287]()

## Implementation Details

### U-Net Architecture Components

The U-Net architecture is composed of several specialized components:

| Component | Description |
|-----------|-------------|
| `TimeEmbedding` | Creates sinusoidal embeddings of timestep t |
| `ResidualBlock` | Block with normalization, activation, convolution, and skip connection |
| `AttentionBlock` | Implements multi-head self-attention for capturing global structure |
| `DownBlock` | Combines ResidualBlock and optional AttentionBlock for downsampling path |
| `UpBlock` | Combines ResidualBlock and optional AttentionBlock for upsampling path |
| `MiddleBlock` | Special block at the lowest resolution with attention |
| `Upsample` | Increases spatial resolution by 2x |
| `Downsample` | Decreases spatial resolution by 2x |

Sources:
- [labml_nn/diffusion/ddpm/unet.py:44-61]() (TimeEmbedding)
- [labml_nn/diffusion/ddpm/unet.py:86-140]() (ResidualBlock)
- [labml_nn/diffusion/ddpm/unet.py:143-208]() (AttentionBlock)
- [labml_nn/diffusion/ddpm/unet.py:211-229]() (DownBlock)
- [labml_nn/diffusion/ddpm/unet.py:232-252]() (UpBlock)
- [labml_nn/diffusion/ddpm/unet.py:255-273]() (MiddleBlock)

### U-Net Forward Pass

The U-Net forward pass process:

```mermaid
flowchart TD
    A["Input: (x_t, t)"] --> B["Get time embeddings"]
    A --> C["Project image to feature maps"]
    C --> D["Process through down blocks"]
    D --> E["Store features at each resolution"]
    D --> F["Process through middle block"]
    F --> G["Process through up blocks"]
    G --> H["Get skip connections from down path"]
    G --> I["Concatenate features"]
    I --> J["Final normalization and convolution"]
    J --> K["Output: predicted noise"]
    
    B --> D
    B --> F
    B --> G
```

Sources:
- [labml_nn/diffusion/ddpm/unet.py:383-417]()

## Training and Sampling

### Training Process

The training process involves:

1. Sample a batch of real images x₀
2. Sample random timesteps t
3. Add noise to create x_t
4. Predict noise using the model
5. Compute MSE loss between actual and predicted noise
6. Update model parameters

```mermaid
flowchart TD
    A["Initialize model with parameters θ"] --> B["For each epoch"]
    B --> C["For each batch of images x₀"]
    C --> D["Sample random timesteps t"]
    D --> E["Add noise to create x_t"]
    E --> F["Predict noise ε_θ(x_t, t)"]
    F --> G["Compute loss ||ε - ε_θ(x_t, t)||²"]
    G --> H["Update parameters θ"]
    H --> C
    C --> I["Generate samples periodically"]
    I --> B
```

Sources:
- [labml_nn/diffusion/ddpm/experiment.py:123-145]()
- [labml_nn/diffusion/ddpm/experiment.py:146-158]()

### Sampling Process

To generate samples, the reverse process is applied starting from random noise:

1. Sample x_T ~ N(0, I)
2. For t = T, T-1, ..., 1:
   - Predict noise ε_θ(x_t, t)
   - Sample x_{t-1} ~ p_θ(x_{t-1}|x_t)
3. Return x_0 as the generated image

```python
def sample(self):
    # Start with random noise
    x = torch.randn([self.n_samples, self.image_channels, self.image_size, self.image_size],
                   device=self.device)
    
    # Remove noise for T steps
    for t_ in range(self.n_steps):
        t = self.n_steps - t_ - 1
        # Sample from p_θ(x_{t-1}|x_t)
        x = self.diffusion.p_sample(x, x.new_full((self.n_samples,), t, dtype=torch.long))
        
    return x
```

Sources:
- [labml_nn/diffusion/ddpm/experiment.py:104-122]()
- [labml_nn/diffusion/ddpm/evaluate.py:222-235]()

### Image Interpolation

The model can also interpolate between two images:

```mermaid
flowchart TD
    A["Image 1 (x₁)"] --> B["Add noise to timestep t: q(x_t|x₁)"]
    C["Image 2 (x₂)"] --> D["Add noise to timestep t: q(x_t|x₂)"]
    
    B --> E["Linear interpolation: x̄_t = (1-λ)x_t^1 + λx_t^2"]
    D --> E
    
    E --> F["Denoise x̄_t for t steps to get x̄_0"]
    F --> G["Interpolated Image"]
```

Sources:
- [labml_nn/diffusion/ddpm/evaluate.py:131-202]()

## Configurations and Integration

The system includes configuration classes for training and evaluation:

```mermaid
classDiagram
    class Configs {
        +device: torch.device
        +eps_model: UNet
        +diffusion: DenoiseDiffusion
        +image_channels: int
        +image_size: int
        +n_channels: int
        +channel_multipliers: List[int]
        +is_attention: List[int]
        +n_steps: int
        +batch_size: int
        +learning_rate: float
        +init()
        +sample()
        +train()
        +run()
    }
    
    class Sampler {
        +device: torch.device
        +diffusion: DenoiseDiffusion
        +image_channels: int
        +image_size: int
        +sample()
        +sample_animation()
        +interpolate()
        +interpolate_animate()
    }
    
    Configs -- DenoiseDiffusion
    Configs -- UNet
    Sampler -- DenoiseDiffusion
```

Sources:
- [labml_nn/diffusion/ddpm/experiment.py:34-99]()
- [labml_nn/diffusion/ddpm/evaluate.py:24-67]()

## Conclusion

This documentation covers the implementation of Denoising Diffusion Probabilistic Models (DDPM) in the codebase. The system provides a complete pipeline for training diffusion models, generating samples, and performing image interpolations. The implementation closely follows the mathematical framework described in the original DDPM paper, with customizations for efficient training and inference.

Sources:
- [labml_nn/diffusion/ddpm/__init__.py]()
- [labml_nn/diffusion/ddpm/unet.py]()
- [labml_nn/diffusion/ddpm/experiment.py]()
- [labml_nn/diffusion/ddpm/evaluate.py]()

---

# Page: Generative Adversarial Networks

# Generative Adversarial Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gan/index.html](docs/gan/index.html)

</details>



## Purpose and Scope

This document covers the Generative Adversarial Network (GAN) implementations in the `labml_nn` repository. GANs are a class of deep learning frameworks where two neural networks - a generator and a discriminator - compete against each other in a minimax game. This page provides a technical overview of the GAN architecture and the various GAN implementations in the repository including the Original GAN, DCGAN, Cycle GAN, Wasserstein GAN, Wasserstein GAN with Gradient Penalty, and StyleGAN 2.

For information about other generative models like Diffusion Models, see [Diffusion Models](#4.1), and for SketchRNN, see [SketchRNN](#4.3).

## GAN Architecture Overview

### Basic GAN Architecture

```mermaid
flowchart LR
    A["Random Noise z"] --> B["Generator G(z)"]
    B --> C["Generated Data G(z)"]
    D["Real Data x"] --> E["Discriminator D"]
    C --> E
    E --> F["D(G(z)) - Probability\nof being real"]
    E --> G["D(x) - Probability\nof being real"]
    
    subgraph "Generator Loss"
        H["log(1-D(G(z))) or -log(D(G(z)))"]
    end
    
    subgraph "Discriminator Loss"
        I["-(log(D(x)) + log(1-D(G(z))))"]
    end
    
    F --> H
    F --> I
    G --> I
```

Sources: docs/gan/index.html

### Training Process

```mermaid
sequenceDiagram
    participant G as "Generator G"
    participant D as "Discriminator D"
    participant L as "Loss Functions"
    
    Note over G,D: Initialization
    
    loop Each training iteration
        Note over D: Freeze Generator
        
        D->>G: Request generated samples
        G->>D: Return fake samples G(z)
        
        Note over D: Get real samples x
        
        D->>L: Calculate discriminator loss
        L->>D: Update discriminator weights
        
        Note over G: Freeze Discriminator
        
        G->>D: Generate new fake samples G(z)
        D->>G: Evaluate fake samples
        G->>L: Calculate generator loss
        L->>G: Update generator weights
    end
```

Sources: docs/gan/index.html

## GAN Implementations in Repository

The repository contains implementations of several key GAN variants, each addressing different challenges in the original GAN formulation:

```mermaid
flowchart TD
    A["GANs in labml_nn"] --> B["Original GAN"]
    A --> C["DCGAN"]
    A --> D["Cycle GAN"]
    A --> E["Wasserstein GAN"]
    A --> F["WGAN with Gradient Penalty"]
    A --> G["StyleGAN 2"]
    
    B --> B1["Vanilla GAN with MLPs"]
    
    C --> C1["Deep Convolutional Architecture"]
    
    D --> D1["Unpaired Image-to-Image Translation"]
    D --> D2["Cycle Consistency Loss"]
    
    E --> E1["Earth Mover Distance"]
    E --> E2["Weight Clipping"]
    
    F --> F1["Gradient Penalty for Lipschitz"]
    F --> E
    
    G --> G1["Style-based Generator"]
    G --> G2["Progressive Growing"]
    G --> G3["Path Length Regularization"]
```

Sources: docs/gan/index.html

## GAN Variants

### Original GAN

The original GAN implementation uses the adversarial training paradigm where a generator and discriminator are trained simultaneously. The generator tries to produce realistic samples to fool the discriminator, while the discriminator tries to distinguish between real and generated samples.

Key features:
- Binary cross-entropy loss
- MLP architecture for both networks
- Minimax optimization objective

### DCGAN (Deep Convolutional GAN)

DCGAN extends the original GAN by using deep convolutional neural networks for both the generator and discriminator, making it more suitable for image generation tasks.

Key features:
- Convolutional architecture
- Batch normalization
- Leaky ReLU activations
- Architectural guidelines for stable training

### Cycle GAN

Cycle GAN enables unpaired image-to-image translation across domains (e.g., horses to zebras) without requiring paired training examples.

Key features:
- Two generator-discriminator pairs (G_A→B, D_B and G_B→A, D_A)
- Cycle consistency loss
- Identity mapping loss
- Adversarial loss for each generator

### Wasserstein GAN

Wasserstein GAN (WGAN) improves training stability by using the Wasserstein distance (Earth Mover's distance) instead of the Jensen-Shannon divergence used in the original GAN.

Key features:
- Wasserstein loss function
- Weight clipping for Lipschitz constraint
- Critic (discriminator) outputs real values, not probabilities
- More stable training dynamics

### Wasserstein GAN with Gradient Penalty

WGAN with Gradient Penalty (WGAN-GP) further improves WGAN by replacing weight clipping with a gradient penalty to enforce the Lipschitz constraint.

Key features:
- Gradient penalty term
- Improved training stability
- No batch normalization in the critic
- Better sample quality

### StyleGAN 2

StyleGAN 2 is an advanced GAN architecture for high-quality image generation with controllable style.

Key features:
- Style-based generator architecture
- Progressive growing
- Path length regularization
- Adaptive instance normalization (AdaIN)
- Mapping network from latent space to style space

## Code Structure

```mermaid
classDiagram
    class Generator {
        forward(z)
        to(device)
    }
    
    class Discriminator {
        forward(x)
        to(device)
    }
    
    class GANConfigs {
        generator_optimizer
        discriminator_optimizer
        device
        img_size
        latent_dim
    }
    
    class Trainer {
        step(real_imgs)
        train()
        sample(n_samples)
    }
    
    Trainer --> Generator
    Trainer --> Discriminator
    Trainer --> GANConfigs
```

Sources: docs/gan/index.html

## Common Components Across Implementations

All GAN implementations in the repository share certain common elements:

| Component | Purpose | Common Implementation |
|-----------|---------|------------------------|
| Generator | Creates samples from noise | Neural network with upsampling layers |
| Discriminator | Distinguishes real vs. fake | Neural network with downsampling layers |
| Loss Function | Guides adversarial training | Cross-entropy or Wasserstein distance |
| Training Loop | Alternating training steps | First D, then G, with different loss functions |
| Sample Visualization | Monitoring generation quality | Grid of generated samples during training |

## Implementation Specifics

Each GAN implementation has specific modifications to the standard architecture:

### Original GAN
- Uses simple MLPs for generator and discriminator
- Implements the original minimax loss function
- Basic implementation without stabilization techniques

### DCGAN
- Replaces MLPs with convolutional layers
- Uses strided convolutions for downsampling
- Uses transposed convolutions for upsampling
- Implements batch normalization in both networks

### Cycle GAN
- Implements two domain translators (G_A→B and G_B→A)
- Uses cycle consistency loss to enforce bijective mapping
- Includes identity loss to preserve color and content
- Specialized for unpaired image domain translation

### Wasserstein GAN
- Modifies discriminator to be a critic (no sigmoid)
- Implements weight clipping to enforce Lipschitz constraint
- Uses different update schedules (more critic updates per generator update)
- Tracks Wasserstein estimate during training

### WGAN with Gradient Penalty
- Adds gradient penalty term to the critic loss
- Removes batch normalization from the critic
- Implements interpolation between real and generated samples
- Computes gradient norms for the penalty

### StyleGAN 2
- Implements mapping network from z-space to w-space
- Uses AdaIN for style modulation
- Implements multiple levels of style injection
- Includes path length regularization and R1 regularization

## Related Modules and Extensions

GANs in the repository can be combined with other modules:

- Normalization techniques from [Normalization Techniques](#7.2)
- Optimizers from [Optimizers](#7.1)
- Training configurations from [Experiment Configurations](#7.3)

Sources: docs/gan/index.html

## Summary

The GAN implementations in this repository provide annotated, readable implementations of key GAN architectures from research literature. These implementations serve as educational resources for understanding how GANs work and how they have evolved over time to address challenges in training stability, sample quality, and specific applications like unpaired image translation.

---

# Page: SketchRNN

# SketchRNN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



SketchRNN is a sequence-to-sequence variational auto-encoder for generating and reconstructing sketch drawings. It implements the paper "A Neural Representation of Sketch Drawings" and uses recurrent neural networks for both the encoder and decoder. The model learns to reconstruct stroke-based simple drawings by predicting a series of strokes, with the decoder predicting each stroke as a mixture of Gaussians.

## Architecture Overview

SketchRNN follows a standard sequence-to-sequence variational auto-encoder architecture with specialized components for handling sketch data.

```mermaid
flowchart TD
    input["Input Sketch\n(Sequence of strokes)"] --> encoder["EncoderRNN\n(Bidirectional LSTM)"]
    encoder --> z["Latent Vector (z)"]
    z --> decoder["DecoderRNN\n(LSTM)"]
    decoder --> strokes["Output Strokes\n(Gaussian Mixture)"]
    decoder --> pen["Pen State\n(p1, p2, p3)"]
    
    subgraph "Training Losses"
        rl["ReconstructionLoss"] --> sl["StrokeLoss"]
        rl --> pl["PenLoss"]
        kl["KLDivLoss"]
    end
    
    strokes --> sl
    pen --> pl
    z --> kl
```

Sources: [labml_nn/sketch_rnn/__init__.py:13-18](), [labml_nn/sketch_rnn/__init__.py:197-206](), [labml_nn/sketch_rnn/__init__.py:241-264](), [labml_nn/sketch_rnn/__init__.py:312-348](), [labml_nn/sketch_rnn/__init__.py:351-360]()

## Data Representation

The model works with sketch data represented as sequences of strokes. Each stroke is represented as a 5-dimensional vector:

```mermaid
flowchart LR
    stroke["Stroke (5D Vector)"] --> dx["Δx\n(Horizontal displacement)"]
    stroke --> dy["Δy\n(Vertical displacement)"]
    stroke --> p1["p1\n(Pen down for next stroke)"]
    stroke --> p2["p2\n(Pen up for next stroke)"]
    stroke --> p3["p3\n(End of drawing)"]
    
    subgraph "Preprocessing"
        raw["Raw sketch data\n(.npz file)"] --> scaled["Scaled\nstrokes"]
        scaled --> mask["Sequence mask"]
        scaled --> sos["Add start-of-sequence\n(0,0,1,0,0)"]
    end
```

Each sketch is a sequence of these stroke vectors. The dataset loads `.npz` files from the Quick Draw dataset, filters sequences by length, and normalizes the displacement values.

Sources: [labml_nn/sketch_rnn/__init__.py:50-126]()

## Encoder

The encoder is a bidirectional LSTM that processes the sequence of strokes and outputs a latent vector representation (z).

```mermaid
flowchart LR
    input["Input\n(seq_len, batch_size, 5)"] --> lstm["Bidirectional LSTM"]
    lstm --> hidden["Hidden state\n(batch_size, 2*enc_hidden_size)"]
    hidden --> mu["μ\n(batch_size, d_z)"]
    hidden --> sigma_hat["σ_hat\n(batch_size, d_z)"]
    mu --> z["z = μ + σ·N(0,1)"]
    sigma_hat -- "σ = exp(σ_hat/2)" --> z
```

Key components of the encoder:
- Bidirectional LSTM processes the input stroke sequence
- The hidden state is transformed to produce mean (μ) and log variance (σ_hat)
- The latent vector (z) is sampled using the reparameterization trick

Sources: [labml_nn/sketch_rnn/__init__.py:197-238]()

## Decoder

The decoder is an LSTM that takes the latent vector (z) and generates a sequence of strokes. Each stroke is predicted as a mixture of bivariate Gaussians for the displacement (Δx, Δy) and a categorical distribution for the pen state.

```mermaid
flowchart TD
    input["Input\n[Previous stroke; z]"] --> lstm["LSTM"]
    z["Latent Vector (z)"] --> init["Initial State\ntanh(W_z·z + b_z)"]
    init --> lstm
    lstm --> state["Next State"]
    lstm --> outputs["Hidden outputs"]
    outputs --> mixture["Gaussian Mixture\n(π, μ_x, μ_y, σ_x, σ_y, ρ_xy)"]
    outputs --> q_logits["Pen State Logits\n(q1, q2, q3)"]
    
    subgraph "BivariateGaussianMixture"
        mixture --> pi["Categorical Distribution (π)"]
        mixture --> gmm["Gaussian Mixture Model"]
    end
```

Key aspects of the decoder:
- LSTM processes previous stroke and latent vector z
- Initial state is derived from z
- Outputs parameters for a mixture of bivariate Gaussians and pen state logits
- The model uses n_distributions (default: 20) bivariate Gaussians in the mixture

Sources: [labml_nn/sketch_rnn/__init__.py:241-309](), [labml_nn/sketch_rnn/__init__.py:129-195]()

## Loss Functions

SketchRNN uses two main loss components:

1. **Reconstruction Loss**: Combines two terms:
   - Stroke loss: Negative log-likelihood of the observed displacements under the predicted mixture
   - Pen state loss: Cross-entropy loss for the pen state prediction

2. **KL Divergence Loss**: Regularizes the latent space to follow a standard normal distribution

The total loss is a weighted sum of these components:
```
Loss = ReconstructionLoss + kl_div_loss_weight * KLDivLoss
```

Where the default `kl_div_loss_weight` is 0.5.

Sources: [labml_nn/sketch_rnn/__init__.py:312-360](), [labml_nn/sketch_rnn/__init__.py:492]()

## Sampling Process

The sampling process generates new sketches by:
1. Encoding an input sketch to get the latent vector z
2. Starting with a start-of-sequence token
3. Iteratively predicting new strokes using the decoder
4. Sampling from the predicted distributions
5. Stopping when an end-of-sequence token is predicted

```mermaid
flowchart TD
    input["Input Sketch"] --> encoder["Encoder"]
    encoder --> z["Latent Vector (z)"]
    z --> decoder["Decoder Loop"]
    
    subgraph "Decoder Loop"
        init["Initialize with SOS\n(0,0,1,0,0)"] --> step["Generate Next Stroke"]
        step --> dist["Get Distributions\n(π, GMM, q)"]
        dist --> sample["Sample Stroke\n(Δx, Δy, p1, p2, p3)"]
        sample --> check{"Is p3 = 1?"}
        check -->|"No"| step
        check -->|"Yes"| end["End Sampling"]
    end
    
    end --> plot["Plot Sequence\nof Strokes"]
```

When plotting, the cumulative sum of displacements is calculated to get absolute coordinates, and strokes are split at points where the pen is lifted.

Sources: [labml_nn/sketch_rnn/__init__.py:363-455]()

## Training Configuration

The `Configs` class manages the training process with these default parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| enc_hidden_size | 256 | Encoder LSTM hidden size |
| dec_hidden_size | 512 | Decoder LSTM hidden size |
| d_z | 128 | Latent vector dimension |
| n_distributions | 20 | Number of Gaussian distributions in mixture |
| kl_div_loss_weight | 0.5 | Weight of KL divergence loss |
| temperature | 0.4 | Temperature for sampling |
| max_seq_length | 200 | Maximum sequence length to use |

The model is trained with the Adam optimizer with a learning rate of 1e-3 (paper suggests 1e-4).

Sources: [labml_nn/sketch_rnn/__init__.py:458-601](), [labml_nn/sketch_rnn/__init__.py:612-631]()

## Data Loading and Preprocessing

The implementation works with data from the Quick Draw dataset:

1. Data is loaded from `.npz` files located in `data/sketch/{dataset_name}.npz`
2. Strokes with length between 10 and `max_seq_length` are selected
3. Displacements are clamped to [-1000, 1000] and scaled by their standard deviation
4. Each stroke is represented as (Δx, Δy, p1, p2, p3)
5. Data is padded with start-of-sequence and end-of-sequence tokens

Sources: [labml_nn/sketch_rnn/__init__.py:50-126](), [labml_nn/sketch_rnn/__init__.py:519-532]()

## Training and Evaluation Flow

```mermaid
flowchart TD
    config["Initialize Configs\n(dataset_name: 'bicycle')"] --> init["Initialize Model\n(Encoder, Decoder, Sampler)"]
    init --> load["Load Dataset\n(train/valid)"]
    load --> train["Training Loop"]
    
    subgraph "Step Function"
        data["Process Batch Data"] --> encode["Encode Sequence"]
        encode --> decode["Decode Sequence"]
        decode --> loss["Calculate Losses\n(Reconstruction + KL)"]
        loss --> optimize["Optimize Parameters"]
    end
    
    train --> sample["Sample Sketches\n(for visualization)"]
```

The training process involves:
1. Initializing the encoder and decoder
2. Loading the dataset (default: 'bicycle')
3. Training with combined reconstruction and KL divergence losses
4. Periodically sampling sketches for visualization

Sources: [labml_nn/sketch_rnn/__init__.py:543-609](), [labml_nn/sketch_rnn/__init__.py:612-631]()

## Usage Example

To train the model:

1. Ensure you've downloaded data from Quick Draw Dataset and placed it in `data/sketch` folder
2. Run the script with default configurations (bicycle dataset)

The model will train for 100 epochs, periodically sampling sketches to visualize the generation quality.

Sources: [labml_nn/sketch_rnn/__init__.py:20-25](), [labml_nn/sketch_rnn/__init__.py:612-634]()

---

# Page: Recurrent Networks

# Recurrent Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [docs/transformers/feedback/readme.html](docs/transformers/feedback/readme.html)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/__init__.py](labml_nn/hypernetworks/__init__.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)
- [labml_nn/hypernetworks/hyper_lstm.py](labml_nn/hypernetworks/hyper_lstm.py)
- [labml_nn/lstm/__init__.py](labml_nn/lstm/__init__.py)
- [labml_nn/recurrent_highway_networks/__init__.py](labml_nn/recurrent_highway_networks/__init__.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/sitemap.py](utils/sitemap.py)

</details>



This page provides an overview of the recurrent neural network implementations in the `labml_nn` repository. Recurrent networks are a family of neural network architectures designed to process sequential data by maintaining hidden states that capture information from previous elements in the sequence.

## Overview of Recurrent Network Architectures

The repository implements several recurrent neural network architectures, each with their own strengths:

```mermaid
graph TD
    RecurrentNetworks["Recurrent Networks"] --> LSTM["LSTM: Long Short-Term Memory"]
    RecurrentNetworks --> RHN["RHN: Recurrent Highway Networks"]
    RecurrentNetworks --> HyperLSTM["HyperLSTM: Hypernetwork LSTM"]
    
    LSTM --> LSTMCell["LSTMCell Class"]
    LSTM --> LSTMModel["LSTM Class (multi-layer)"]
    
    RHN --> RHNCell["RHNCell Class"]
    RHN --> RHNModel["RHN Class (multi-layer)"]
    
    HyperLSTM --> HyperLSTMCell["HyperLSTMCell Class"]
    HyperLSTM --> HyperLSTMModel["HyperLSTM Class (multi-layer)"]
```

Each implementation follows a common pattern:
1. A cell class that implements the core recurrent unit for a single timestep
2. A model class that composes multiple cells to form a multi-layer network

Sources: [labml_nn/lstm/__init__.py](), [labml_nn/recurrent_highway_networks/__init__.py](). [labml_nn/hypernetworks/hyper_lstm.py]()

## Implementation Framework

The module provides base implementations with a consistent interface for different recurrent networks:

```mermaid
graph LR
    subgraph "Interface Pattern"
        Cell["Cell Class"] -- "processes single timestep" --> x_t["Input x_t"] 
        Cell -- "maintains" --> State["Internal State"]
        Cell -- "outputs" --> h_t["Hidden State h_t"]
        x_t --> Cell
        
        Model["Model Class"] -- "stacks" --> Cell
        Model -- "processes" --> Sequence["Input Sequence"]
        Model -- "outputs" --> OutputSequence["Output Sequence"]
    end
```

Sources: [labml_nn/lstm/__init__.py:20-101](), [labml_nn/lstm/__init__.py:103-158]()

## Long Short-Term Memory (LSTM)

LSTM networks are designed to overcome the vanishing gradient problem in standard RNNs, enabling them to learn long-term dependencies.

### LSTM Cell Architecture

The LSTM cell maintains two types of states:
- **Cell state (c)**: Long-term memory 
- **Hidden state (h)**: Output/short-term memory

It uses four gates to control information flow:

```mermaid
graph TD
    x["Input (x_t)"] --> InputTransform["Input Linear Layer"]
    h_prev["Previous Hidden State (h_{t-1})"] --> HiddenTransform["Hidden Linear Layer"]
    
    InputTransform --> Gates["Gates ifgo"]
    HiddenTransform --> Gates
    
    Gates --> i["Input Gate (i_t)"]
    Gates --> f["Forget Gate (f_t)"]
    Gates --> g["Cell Input (g_t)"]
    Gates --> o["Output Gate (o_t)"]
    
    i --> mul1["×"]
    g --> mul1
    
    f --> mul2["×"]
    c_prev["Previous Cell State (c_{t-1})"] --> mul2
    
    mul1 --> add["+"]
    mul2 --> add
    
    add --> c["New Cell State (c_t)"]
    
    c --> tanh["tanh"]
    tanh --> mul3["×"]
    o --> mul3
    
    mul3 --> h["New Hidden State (h_t)"]
```

The update equations for the LSTM cell are:

```
i_t = σ(W_xi * x_t + W_hi * h_{t-1} + b_i)
f_t = σ(W_xf * x_t + W_hf * h_{t-1} + b_f)
g_t = tanh(W_xg * x_t + W_hg * h_{t-1} + b_g)
o_t = σ(W_xo * x_t + W_ho * h_{t-1} + b_o)

c_t = f_t ⊙ c_{t-1} + i_t ⊙ g_t
h_t = o_t ⊙ tanh(c_t)
```

Where ⊙ represents element-wise multiplication.

Sources: [labml_nn/lstm/__init__.py:20-101]()

### LSTM Implementation Details

The `LSTMCell` class efficiently implements the cell by:
1. Combining linear transformations for all gates into a single operation
2. Optionally applying layer normalization
3. Computing gate activations in parallel

The `LSTM` class creates a multi-layer LSTM by:
1. Stacking multiple `LSTMCell` instances
2. Processing time steps sequentially
3. Feeding each layer's output to the next layer

Sources: [labml_nn/lstm/__init__.py:20-101](), [labml_nn/lstm/__init__.py:103-158]()

## Recurrent Highway Networks (RHN)

Recurrent Highway Networks extend recurrent architectures with highway connections, enabling deeper processing within a single time step.

### RHN Cell Architecture

The RHN cell relies on a state vector and highway layers that allow information to flow through multiple transformations:

```mermaid
graph TD
    x["Input (x_t)"] --> d0["Depth Layer 0"]
    s_prev["Previous State (s_{t-1})"] --> d0
    
    d0 --> h0["Transform h_0"]
    d0 --> g0["Gate g_0"]
    d0 --> c0["Carry Gate c_0 = 1-g_0"]
    
    h0 --> mul1["×"]
    g0 --> mul1
    
    s_prev --> mul2["×"]
    c0 --> mul2
    
    mul1 --> add1["+"]
    mul2 --> add1
    
    add1 --> s0["Intermediate State s_0"]
    
    s0 --> d1["Depth Layer 1"]
    d1 --> h1["Transform h_1"]
    d1 --> g1["Gate g_1"]
    d1 --> c1["Carry Gate c_1 = 1-g_1"]
    
    h1 --> mul3["×"]
    g1 --> mul3
    
    s0 --> mul4["×"]
    c1 --> mul4
    
    mul3 --> add2["+"]
    mul4 --> add2
    
    add2 --> sD["Final State (s_t)"]
```

The update equations for the RHN cell are:

```
h_d^t = tanh(W_h^d * s_{d-1}^t)
g_d^t = σ(W_g^d * s_{d-1}^t)
c_d^t = 1 - g_d^t  # Coupled gate

s_d^t = h_d^t ⊙ g_d^t + s_{d-1}^t ⊙ c_d^t
```

Where `d` represents the depth layer index from 0 to D.

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-107]()

### RHN Implementation Details

The `RHNCell` class implements a single RHN cell with:
1. Configurable depth of highway layers
2. Combined linear transformations for h and g gates
3. Coupled gates where c = 1-g for simplicity

The `RHN` class implements a multi-layer RHN by:
1. Stacking multiple `RHNCell` instances
2. Processing time steps sequentially
3. Passing each layer's output to the next layer

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-107](), [labml_nn/recurrent_highway_networks/__init__.py:110-164]()

## HyperLSTM

HyperLSTM is an innovative approach where a smaller network (the hypernetwork) dynamically generates parameters for a larger LSTM network.

### HyperLSTM Architecture

The HyperLSTM consists of:

```mermaid
graph TD
    x["Input (x_t)"] --> concat["Concatenate [h_{t-1}, x_t]"]
    h_prev["Previous Hidden State (h_{t-1})"] --> concat
    
    concat --> hyper_lstm["Hypernetwork (Small LSTM)"]
    h_hat_prev["Previous Hyper Hidden State"] --> hyper_lstm
    c_hat_prev["Previous Hyper Cell State"] --> hyper_lstm
    
    hyper_lstm --> h_hat["New Hyper Hidden State"]
    hyper_lstm --> c_hat["New Hyper Cell State"]
    
    h_hat --> z_h["Feature Vectors z_h"]
    h_hat --> z_x["Feature Vectors z_x"]
    h_hat --> z_b["Feature Vectors z_b"]
    
    z_h --> d_h["Scaling Vectors d_h"]
    z_x --> d_x["Scaling Vectors d_x"]
    z_b --> d_b["Bias Vectors d_b"]
    
    d_h --> scaled_weights["Scaled Weight Matrices"]
    W_h["Base Weight Matrices"] --> scaled_weights
    
    h_prev --> transformed_h["h Transform"]
    scaled_weights --> transformed_h
    
    x --> transformed_x["x Transform"] 
    scaled_weights --> transformed_x
    
    transformed_h --> gates["LSTM Gates i,f,g,o"]
    transformed_x --> gates
    d_b --> gates
    
    gates --> c["New Cell State (c_t)"]
    c_prev["Previous Cell State (c_{t-1})"] --> c
    
    c --> h["New Hidden State (h_t)"]
```

Key innovation: Rather than computing weights directly, the hypernetwork generates scaling factors that dynamically modify the base weight matrices of the main LSTM.

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-199]()

### HyperLSTM Implementation Details

The `HyperLSTMCell` class:
1. Uses a small LSTM (hypernetwork) to generate feature vectors
2. Transforms these into scaling vectors for weights and biases
3. Applies scaled weights to compute gate activations efficiently
4. Uses layer normalization for better performance

The `HyperLSTM` class:
1. Stacks multiple `HyperLSTMCell` instances
2. Maintains both main LSTM states and hypernetwork states
3. Processes sequences step by step as in standard LSTM

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-199](), [labml_nn/hypernetworks/hyper_lstm.py:202-273]()

## Training and Usage

The recurrent network implementations can be used for sequence modeling tasks like language modeling and text generation. The repository includes training code for experimentation:

```mermaid
graph TD
    subgraph "AutoregressiveModel"
        Embedding["Token Embedding"] --> RecurrentNetwork["Recurrent Network (LSTM/RHN/HyperLSTM)"]
        RecurrentNetwork --> OutputGenerator["Linear Output Layer"]
    end
    
    subgraph "Training Configuration"
        ModelConfig["Model (d_model=512)"]
        DataConfig["Data (Shakespeare)"]
        TrainingConfig["Training (Adam, lr=2.5e-4)"]
    end
    
    InputText["Input Tokens"] --> Embedding
    OutputGenerator --> Predictions["Next Token Predictions"]
    
    ModelConfig --> AutoregressiveModel
    DataConfig --> TrainingLoop["Training Loop"]
    TrainingConfig --> TrainingLoop
    
    AutoregressiveModel --> TrainingLoop
```

The `experiment.py` file in the `hypernetworks` module demonstrates how to configure and train these networks on the Shakespeare dataset for text generation.

Sources: [labml_nn/hypernetworks/experiment.py:13-31](), [labml_nn/hypernetworks/experiment.py:33-46]()

## Conclusion

The recurrent network implementations in this repository provide a unified framework for working with different architectures:

| Architecture | Key Features | Best Use Cases |
|--------------|--------------|----------------|
| LSTM | Gating mechanisms, stable gradients | General sequence modeling |
| RHN | Highway connections, deep per-timestep processing | Complex temporal dependencies |
| HyperLSTM | Dynamic parameters via hypernetwork | Adaptive sequence modeling |

All implementations follow consistent patterns, making it easy to understand the differences between architectures and experiment with various configurations.

Sources: [labml_nn/lstm/__init__.py](), [labml_nn/recurrent_highway_networks/__init__.py](), [labml_nn/hypernetworks/hyper_lstm.py]()

---

# Page: LSTM and Variants

# LSTM and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/transformers/feedback/readme.html](docs/transformers/feedback/readme.html)
- [labml_nn/hypernetworks/__init__.py](labml_nn/hypernetworks/__init__.py)
- [labml_nn/hypernetworks/hyper_lstm.py](labml_nn/hypernetworks/hyper_lstm.py)
- [labml_nn/lstm/__init__.py](labml_nn/lstm/__init__.py)
- [labml_nn/recurrent_highway_networks/__init__.py](labml_nn/recurrent_highway_networks/__init__.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/sitemap.py](utils/sitemap.py)

</details>



This document provides a comprehensive overview of Long Short-Term Memory (LSTM) networks and their variants as implemented in the labml_nn repository. LSTMs are a fundamental type of recurrent neural network architecture that effectively handles long-term dependencies in sequential data by addressing the vanishing gradient problem.

## Long Short-Term Memory (LSTM)

LSTM networks maintain two types of state information:
- Cell state (c): Acts as long-term memory
- Hidden state (h): Functions as short-term memory

### LSTM Cell Architecture

```mermaid
graph TD
    X["Input (x_t)"] --> I["Input Gate (i_t)"]
    X --> F["Forget Gate (f_t)"]
    X --> G["Cell Candidate (g_t)"]
    X --> O["Output Gate (o_t)"]
    
    H["Previous Hidden State (h_{t-1})"] --> I
    H --> F
    H --> G
    H --> O
    
    I --> IM["σ (Sigmoid)"]
    F --> FM["σ (Sigmoid)"]
    G --> GM["tanh"]
    O --> OM["σ (Sigmoid)"]
    
    FM --> FMC["× (Element-wise multiply)"]
    PC["Previous Cell State (c_{t-1})"] --> FMC
    
    IM --> IMC["× (Element-wise multiply)"]
    GM --> IMC
    
    FMC --> ADD["+ (Element-wise add)"]
    IMC --> ADD
    
    ADD --> CC["Current Cell State (c_t)"]
    
    CC --> TANH["tanh"]
    TANH --> HM["× (Element-wise multiply)"]
    OM --> HM
    
    HM --> HC["Current Hidden State (h_t)"]
    
    CC --> NC["Next Cell State"]
    HC --> NH["Next Hidden State"]
```

Sources: [labml_nn/lstm/__init__.py:20-100]()

The LSTM cell computation follows these equations:

\begin{align}
c_t &= \sigma(f_t) \odot c_{t-1} + \sigma(i_t) \odot \tanh(g_t) \\
h_t &= \sigma(o_t) \odot \tanh(c_t)
\end{align}

Where the gates are computed as:

\begin{align}
i_t, f_t, g_t, o_t &= lin_h(h_{t-1}) + lin_x(x_t)
\end{align}

These gates control information flow:
- Input gate (i): Controls what new information to store
- Forget gate (f): Controls what information to discard
- Cell candidate (g): Proposes new values
- Output gate (o): Controls what to output

### LSTMCell Implementation

The `LSTMCell` class implements a single LSTM cell with these key components:

```mermaid
classDiagram
    class LSTMCell {
        +hidden_lin: Linear
        +input_lin: Linear
        +layer_norm: ModuleList[LayerNorm]
        +layer_norm_c: LayerNorm/Identity
        +forward(x, h, c): Tuple[Tensor, Tensor]
    }
```

Key implementation details:
- Combines the linear transformations for all gates to optimize computation
- Optionally applies layer normalization for better performance
- Processes a single timestep of data

Sources: [labml_nn/lstm/__init__.py:20-100]()

### Multi-layer LSTM

```mermaid
graph TD
    X["Input Sequence [n_steps, batch_size, input_size]"] --> L1["LSTM Layer 1"]
    L1 --> L2["LSTM Layer 2"]
    L2 --> L3["LSTM Layer n_layers"]
    L3 --> O["Output Sequence"]
    
    H1["h_1, c_1"] --> L1
    L1 --> H1_OUT["Updated h_1, c_1"]
    
    H2["h_2, c_2"] --> L2
    L2 --> H2_OUT["Updated h_2, c_2"]
    
    H3["h_n, c_n"] --> L3
    L3 --> H3_OUT["Updated h_n, c_n"]
```

The `LSTM` class stacks multiple LSTM cells to create a deeper network:
- Each layer processes the output from the previous layer
- Initial states can be provided or initialized with zeros
- Returns both the output sequence and final states

Sources: [labml_nn/lstm/__init__.py:103-158]()

## LSTM Variants

### HyperLSTM

HyperLSTM implements a dynamic hypernetwork where a smaller LSTM generates weight modifications for a larger LSTM on each timestep.

```mermaid
graph TD
    X["Input (x_t)"] --> COMB["Concatenate [h_{t-1}, x_t]"]
    H["Previous Hidden State (h_{t-1})"] --> COMB
    
    COMB --> HLSTM["Hyper LSTM Cell"]
    HLSTM --> HHAT["Hyper Hidden State (ĥ_t)"]
    
    HHAT --> ZH["z_h^{i,f,g,o} = Linear(ĥ_t)"]
    HHAT --> ZX["z_x^{i,f,g,o} = Linear(ĥ_t)"]
    HHAT --> ZB["z_b^{i,f,g,o} = Linear(ĥ_t)"]
    
    ZH --> DH["d_h^{i,f,g,o} = Linear(z_h)"]
    ZX --> DX["d_x^{i,f,g,o} = Linear(z_x)"]
    ZB --> DB["d_b^{i,f,g,o} = Linear(z_b)"]
    
    H --> WH["W_h × h_{t-1}"]
    X --> WX["W_x × x_t"]
    
    WH --> SCALE_H["d_h ⊙ (W_h × h_{t-1})"]
    DH --> SCALE_H
    
    WX --> SCALE_X["d_x ⊙ (W_x × x_t)"]
    DX --> SCALE_X
    
    SCALE_H --> ADD["+ (Addition)"]
    SCALE_X --> ADD
    DB --> ADD
    
    ADD --> GATES["i_t, f_t, g_t, o_t"]
    GATES --> COMPUTE["LSTM Computation"]
    
    COMPUTE --> NEW_H["New Hidden State (h_t)"]
    COMPUTE --> NEW_C["New Cell State (c_t)"]
```

Key concepts:
- A smaller LSTM (hyper LSTM) generates feature vectors based on the current input and previous state
- These feature vectors are transformed to produce dynamic scaling factors
- The scaling factors modify the weights of the main LSTM on each timestep
- This allows the network to adapt its parameters based on context

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-199](), [labml_nn/hypernetworks/hyper_lstm.py:202-273]()

### Recurrent Highway Networks (RHN)

RHNs extend the concept of highway networks to recurrent architectures. They process information through multiple transformation steps within a single timestep.

```mermaid
graph TD
    X["Input (x_t)"] --> D0["Depth 0"]
    S["Previous State (s_{t-1})"] --> D0
    
    D0 --> H0["h_0^t = tanh(lin_hx(x) + lin_hs(s_{t-1}))"]
    D0 --> G0["g_0^t = σ(lin_gx(x) + lin_gs(s_{t-1}))"]
    
    H0 --> MULT0["×"]
    G0 --> MULT0
    
    S --> MULT0_C["×"]
    G0 --> NEG["1-g_0^t"]
    NEG --> MULT0_C
    
    MULT0 --> ADD0["+"]
    MULT0_C --> ADD0
    
    ADD0 --> S0["s_0^t"]
    
    S0 --> D1["Depth 1"]
    D1 --> H1["h_1^t = tanh(lin_hs(s_0^t))"]
    D1 --> G1["g_1^t = σ(lin_gs(s_0^t))"]
    
    H1 --> MULT1["×"]
    G1 --> MULT1
    
    S0 --> MULT1_C["×"]
    G1 --> NEG1["1-g_1^t"]
    NEG1 --> MULT1_C
    
    MULT1 --> ADD1["+"]
    MULT1_C --> ADD1
    
    ADD1 --> S1["s_1^t"]
    
    S1 --> DN["..."] 
    DN --> SD["s_D^t (Final State)"]
```

Key concepts:
- The state flows through multiple "depth" steps within a single timestep
- At each depth, the state can be transformed or carried forward
- The transform gate (g) determines how much of the state to transform
- The carry gate (1-g) determines how much of the previous state to maintain
- This allows deeper processing of information without adding timesteps

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-107](), [labml_nn/recurrent_highway_networks/__init__.py:110-164]()

## Comparison of LSTM Variants

| Variant | Key Features | Implementation Class | Advantages |
|---------|-------------|----------------------|------------|
| Standard LSTM | Cell state, input/forget/output gates | `LSTMCell`, `LSTM` | Solves vanishing gradients, baseline architecture |
| HyperLSTM | Dynamic parameter generation | `HyperLSTMCell`, `HyperLSTM` | Parameter adaptation, context-sensitive processing |
| RHN | Multiple transformation depths per timestep | `RHNCell`, `RHN` | Deeper processing without increasing sequence length |

Sources: [labml_nn/lstm/__init__.py](), [labml_nn/hypernetworks/hyper_lstm.py](), [labml_nn/recurrent_highway_networks/__init__.py]()

## Implementation Details

### Standard LSTM Implementation

The standard LSTM consists of:
- `LSTMCell`: Implements a single LSTM cell with forward pass
- `LSTM`: Implements a multi-layer LSTM network that processes sequences

Key implementation details:
- Optimized computation by combining linear transformations for all gates
- Optional layer normalization for improved training
- Stacking multiple cells for deep networks
- Clean state management between layers and timesteps

Sources: [labml_nn/lstm/__init__.py:20-158]()

### HyperLSTM Implementation

HyperLSTM consists of:
- `HyperLSTMCell`: Implements the core HyperLSTM mechanics
- `HyperLSTM`: Implements a multi-layer HyperLSTM network

Key implementation details:
- Smaller hypernetwork processes combined input and previous hidden state
- Generates feature vectors (`z_h`, `z_x`, `z_b`) for dynamic parameter scaling
- Transforms feature vectors to scaling factors using linear layers
- Applies scaling factors to modify main LSTM weights
- Efficient implementation with layer normalization

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-273]()

### RHN Implementation

RHN consists of:
- `RHNCell`: Implements a single RHN cell with configurable depth
- `RHN`: Implements a multi-layer RHN network

Key implementation details:
- Processes state through multiple transformation depths
- Uses combined transform and carry gates at each depth
- Efficient implementation with shared parameters
- Suitable for tasks requiring deep state processing

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-164]()

Each implementation follows a similar pattern of providing both a cell-level class and a sequence-level class, making them interchangeable in many applications while offering different computational trade-offs.

---

# Page: HyperNetworks

# HyperNetworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [docs/transformers/feedback/readme.html](docs/transformers/feedback/readme.html)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/__init__.py](labml_nn/hypernetworks/__init__.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)
- [labml_nn/hypernetworks/hyper_lstm.py](labml_nn/hypernetworks/hyper_lstm.py)
- [labml_nn/lstm/__init__.py](labml_nn/lstm/__init__.py)
- [labml_nn/recurrent_highway_networks/__init__.py](labml_nn/recurrent_highway_networks/__init__.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/sitemap.py](utils/sitemap.py)

</details>



HyperNetworks are neural networks that generate weights for other networks. This document covers the implementation of dynamic hypernetworks in the labml_nn library, with a specific focus on HyperLSTM. The concept was introduced in the paper [HyperNetworks](https://arxiv.org/abs/1609.09106) by David Ha, Andrew Dai, and Quoc V. Le.

## Overview of HyperNetworks

HyperNetworks use a smaller network to generate weights of a larger network. There are two main variants:

1. **Static HyperNetworks**: Generate weights (kernels) for convolutional networks
2. **Dynamic HyperNetworks**: Generate parameters of a recurrent neural network for each step

In traditional recurrent networks, parameters remain constant for each step. Dynamic HyperNetworks, however, produce different parameters for each step, allowing for more flexible computations at the cost of increased complexity.

```mermaid
graph TD
    subgraph "HyperNetwork Concept"
        A["Input x"] --> B["HyperNetwork (Small)"]
        B --> C["Generated Parameters"]
        A --> D["Main Network (Large)"]
        C --> D
        D --> E["Output"]
    end
```

Sources: [labml_nn/hypernetworks/hyper_lstm.py:7-35]()

## HyperLSTM Architecture

HyperLSTM is a specific implementation of a dynamic hypernetwork where a smaller LSTM network (the hypernetwork) generates scaling factors for the weight matrices of a larger LSTM (the main network). 

The HyperLSTM has the structure of a standard LSTM, but the parameters at each step are modified by the smaller hypernetwork LSTM. This allows the network to adapt its weights based on the current context.

```mermaid
graph TD
    subgraph "HyperLSTM Cell Architecture"
        Input["Input x_t"] --> Concat["Concatenate [h_{t-1}, x_t]"]
        Concat --> HyperLSTM["Hyper LSTM (Small)"]
        HyperLSTM --> ZVectors["Feature vectors z_h, z_x, z_b"]
        ZVectors --> ScaleFactors["Scale factors d_h, d_x, d_b"]
        ScaleFactors --> ScaledWeights["Scaled weight matrices"]
        Input --> MainComputation["Main LSTM computation"]
        ScaledWeights --> MainComputation
        MainComputation --> Output["Output h_t, c_t"]
    end
```

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-134](), [labml_nn/hypernetworks/hyper_lstm.py:35-70]()

## Weight Scaling Optimization

Computing entire weight matrices dynamically would be computationally expensive. Instead, HyperLSTM uses a weight scaling approach where the hypernetwork generates vectors that scale the rows of static weight matrices.

For a weight matrix $W_h$ with shape $N_h \times N_h$, directly computing it would require the hypernetwork to output a tensor of size $N_h \times N_h$. The weight scaling approach is more efficient:

```mermaid
graph LR
    subgraph "Weight Scaling Mechanism"
        Z["Feature vector z"] --> D["Linear: d(z) = W_hz z"]
        W["Static weight matrix W_hd"] --> Scale["Element-wise multiplication d(z) ⊙ (W_hd h)"]
        D --> Scale
        H["Hidden state h"] --> InputTransform["W_hd h"]
        InputTransform --> Scale
        Scale --> Output["Scaled Output"]
    end
```

This optimization significantly reduces the number of parameters while maintaining the ability to dynamically adapt weights.

Sources: [labml_nn/hypernetworks/hyper_lstm.py:42-69]()

## HyperLSTM Implementation Details

The implementation consists of two main classes:

1. `HyperLSTMCell`: The core cell that implements the hypernetwork mechanism
2. `HyperLSTM`: A wrapper that creates a network of HyperLSTMCell layers

### HyperLSTMCell

The `HyperLSTMCell` class handles the following components:

1. A smaller LSTM (hyper LSTM) that takes concatenated input `[h_t-1, x_t]`
2. Linear transformations to generate feature vectors for weights
3. Linear transformations to generate scale factors from feature vectors
4. Computation with scaled weight matrices

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Hyper LSTM | Process input and previous state | `self.hyper = LSTMCell(...)` |
| Feature Vector Generation | Create z vectors | `self.z_h`, `self.z_x`, `self.z_b` |
| Scale Factor Generation | Create d vectors | `self.d_h`, `self.d_x`, `self.d_b` |
| Weight Matrices | Static weights to be scaled | `self.w_h`, `self.w_x` |
| Layer Normalization | Normalize activations | `self.layer_norm`, `self.layer_norm_c` |

Sources: [labml_nn/hypernetworks/hyper_lstm.py:85-149]()

### Forward Computation

The forward pass of `HyperLSTMCell` follows these steps:

1. Concatenate the current input and previous output: `x_hat = [h, x]`
2. Process through the hyper LSTM: `h_hat, c_hat = self.hyper(x_hat, h_hat, c_hat)`
3. Generate feature vectors: `z_h`, `z_x`, `z_b`
4. Generate scale factors: `d_h`, `d_x`, `d_b`
5. Apply scaled transformations to compute gates: `i`, `f`, `g`, `o`
6. Update cell state and output: `c_next`, `h_next`

```mermaid
flowchart TD
    subgraph "HyperLSTMCell Forward Pass"
        A["Input: x, h, c, h_hat, c_hat"] --> B["Concatenate x_hat = [h, x]"]
        B --> C["Process through hyper LSTM"]
        C --> D["Generate feature vectors z_h, z_x, z_b"]
        D --> E["Generate scale factors d_h, d_x, d_b"]
        E --> F["Scale and apply transformations"]
        F --> G["Compute gates i, f, g, o"]
        G --> H["Update c_next = f⊙c + i⊙tanh(g)"]
        H --> I["Compute h_next = o⊙tanh(c_next)"]
        I --> J["Return h_next, c_next, h_hat, c_hat"]
    end
```

Sources: [labml_nn/hypernetworks/hyper_lstm.py:151-198]()

### HyperLSTM Class

The `HyperLSTM` class handles creating a stacked network of `HyperLSTMCell` instances, enabling the creation of deep HyperLSTM networks. It manages:

1. Initialization of multiple layers
2. State management across layers
3. Processing sequences through the stacked cells

Sources: [labml_nn/hypernetworks/hyper_lstm.py:202-273]()

## Usage Example

Here's how HyperLSTM is typically used in a text generation model:

```mermaid
graph TD
    subgraph "HyperLSTM Text Generation Model"
        A["Input Text Tokens"] --> B["Embedding Layer"]
        B --> C["HyperLSTM"]
        C --> D["Hidden States Sequence"]
        D --> E["Linear Output Layer"]
        E --> F["Token Probabilities"]
    end
```

The implementation includes an experiment that trains a HyperLSTM to predict text on the Shakespeare dataset. The experiment compares HyperLSTM with a standard LSTM, allowing for performance comparison between the two approaches.

Sources: [labml_nn/hypernetworks/experiment.py:13-61](), [labml_nn/hypernetworks/hyper_lstm.py:15-16]()

## Comparison with Standard LSTM

HyperLSTM adds complexity over standard LSTM but provides the ability to dynamically adapt weights based on input context:

| Feature | Standard LSTM | HyperLSTM |
|---------|---------------|-----------|
| Parameters | Fixed for all time steps | Dynamically adapted at each step |
| Network size | Single LSTM network | Main LSTM + smaller hyper LSTM |
| Computation cost | Lower | Higher due to additional LSTM computation |
| Adaptability | Limited to cell state changes | Can adapt actual weight matrices |
| Implementation complexity | Simpler | More complex with weight generation logic |

The standard LSTM implementation in the library follows the same basic structure but without the hypernetwork components for weight generation.

Sources: [labml_nn/lstm/__init__.py:20-100](), [labml_nn/hypernetworks/experiment.py:57-65]()

## Relationship to Other Recurrent Networks

HyperLSTM takes a different approach compared to other advanced recurrent networks like Recurrent Highway Networks (RHN):

| Network Type | Parameter Adaptation Method | Depth Handling |
|--------------|---------------------------|---------------|
| HyperLSTM | Dynamic weight generation via hypernetwork | Multiple layers of dynamically-weighted LSTMs |
| Standard LSTM | Fixed weights with gating | Multiple stacked layers |
| Recurrent Highway Network | Highway connections with gating mechanisms | Deep processing within each layer through recurrent depth |

While Recurrent Highway Networks focus on creating deep paths for gradient flow within each layer, HyperLSTM focuses on dynamic adaptation of parameters based on input context.

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-108](), [labml_nn/hypernetworks/hyper_lstm.py:30-34]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rl/ppo/gae.html](docs/rl/ppo/gae.html)
- [labml_nn/rl/__init__.py](labml_nn/rl/__init__.py)
- [labml_nn/rl/dqn/__init__.py](labml_nn/rl/dqn/__init__.py)
- [labml_nn/rl/dqn/experiment.py](labml_nn/rl/dqn/experiment.py)
- [labml_nn/rl/dqn/model.py](labml_nn/rl/dqn/model.py)
- [labml_nn/rl/dqn/replay_buffer.py](labml_nn/rl/dqn/replay_buffer.py)
- [labml_nn/rl/game.py](labml_nn/rl/game.py)
- [labml_nn/rl/ppo/__init__.py](labml_nn/rl/ppo/__init__.py)
- [labml_nn/rl/ppo/experiment.py](labml_nn/rl/ppo/experiment.py)
- [labml_nn/rl/ppo/gae.py](labml_nn/rl/ppo/gae.py)

</details>



This document provides an overview of the reinforcement learning (RL) implementations in the labml_nn repository. The codebase includes implementations of key RL algorithms: Proximal Policy Optimization (PPO) and Deep Q Networks (DQN), along with supporting components like Generalized Advantage Estimation (GAE) and Prioritized Experience Replay. These implementations are designed to work with Atari games, specifically Breakout.

## Architecture Overview

The RL implementations in this repository are structured around two main algorithms with shared infrastructure for game environments.

```mermaid
flowchart TB
    subgraph "Game Environment"
        Game["Game (Atari Wrapper)"]
        Worker["Worker (Multiprocessing)"]
    end

    subgraph "RL Algorithms"
        subgraph "PPO Implementation"
            ClippedPPOLoss["ClippedPPOLoss"]
            ClippedValueFunctionLoss["ClippedValueFunctionLoss"]
            GAE["Generalized Advantage Estimation"]
            PPO_Trainer["PPO Trainer"]
        end

        subgraph "DQN Implementation"
            QFuncLoss["QFuncLoss (TD Error)"]
            ReplayBuffer["Prioritized Replay Buffer"]
            DuelingNetwork["Dueling Network"]
            DQN_Trainer["DQN Trainer"]
        end
    end

    Game --> Worker
    Worker --> PPO_Trainer
    Worker --> DQN_Trainer
    
    GAE --> PPO_Trainer
    ClippedPPOLoss --> PPO_Trainer
    ClippedValueFunctionLoss --> PPO_Trainer
    
    QFuncLoss --> DQN_Trainer
    ReplayBuffer --> DQN_Trainer
    DuelingNetwork --> DQN_Trainer
```

Sources: [labml_nn/rl/__init__.py](), [labml_nn/rl/ppo/__init__.py](), [labml_nn/rl/dqn/__init__.py](), [labml_nn/rl/game.py]()

## Game Environment

The repository provides a wrapper for Atari games with multiprocessing support, allowing efficient parallel sampling of experiences.

### Game Wrapper

The `Game` class wraps the OpenAI Gym environment for Atari games with several preprocessing steps:

1. Applies the same action for four frames and returns the last frame
2. Converts observation frames to grayscale and scales them to 84×84 pixels
3. Stacks four frames from the last four actions
4. Tracks episode information (total reward, episode length)
5. Resets the environment after each life lost (in games with multiple lives)

```mermaid
flowchart LR
    subgraph "Game Environment"
        direction TB
        reset["reset()"]
        step["step(action)"]
        process["_process_obs(obs)"]
    end

    subgraph "Observation Processing"
        direction TB
        convert["Convert to grayscale"]
        resize["Resize to 84x84"]
        stack["Stack 4 frames"]
        maxpool["Max of last 2 frames"]
    end

    reset --> process
    step --> process
    process --> convert
    convert --> resize
    resize --> maxpool
    maxpool --> stack
```

Sources: [labml_nn/rl/game.py:17-133]()

### Multiprocessing Workers

To sample efficiently, the implementation uses Python's multiprocessing to run multiple game environments in parallel:

1. `Worker` class creates a new process with a pipe connection
2. `worker_process` function runs in the child process and manages the `Game` instance
3. The main process communicates with workers through pipe connections

Sources: [labml_nn/rl/game.py:135-168](), [labml_nn/rl/ppo/experiment.py:134-141](), [labml_nn/rl/dqn/experiment.py:91-102]()

## Proximal Policy Optimization (PPO)

PPO is a policy gradient algorithm that allows for multiple gradient updates per sample while preventing large policy changes.

### Algorithm Components

The PPO implementation consists of these main components:

```mermaid
flowchart TB
    subgraph "PPO Implementation Components"
        GAE["GAE: Generalized Advantage Estimation"]
        PPOLoss["ClippedPPOLoss: Policy Loss"]
        ValueLoss["ClippedValueFunctionLoss"]
        Trainer["Trainer: Training Loop & Sampling"]
        Model["Model: Neural Network Policy & Value Function"]
    end

    subgraph "Data Flow"
        Sample["Sample experiences from environment"]
        Advantages["Calculate advantages with GAE"]
        Train["Train on mini-batches"]
        Update["Update model parameters"]
    end

    Sample --> Advantages
    Advantages --> Train
    Train --> Update
    Update --> Sample

    GAE --> Advantages
    PPOLoss --> Train
    ValueLoss --> Train
    Model --> Sample
    Model --> Train
```

Sources: [labml_nn/rl/ppo/__init__.py](), [labml_nn/rl/ppo/gae.py](), [labml_nn/rl/ppo/experiment.py]()

### Clipped PPO Loss

The core idea of PPO is to limit the policy change in each update using a clipped surrogate objective:

```python
ratio = torch.exp(log_pi - sampled_log_pi)  # New/old policy probability ratio
clipped_ratio = ratio.clamp(min=1.0 - clip, max=1.0 + clip)
policy_reward = torch.min(ratio * advantage, clipped_ratio * advantage)
```

This approach restricts the ratio between the new and old policies to be within `[1-ε, 1+ε]`, preventing destabilizing large policy updates.

Sources: [labml_nn/rl/ppo/__init__.py:140-179]()

### Generalized Advantage Estimation (GAE)

GAE calculates advantages by taking a weighted average of different n-step returns, balancing bias and variance:

1. Calculates temporal difference (TD) errors: 
   ```python
   delta = rewards[:, t] + self.gamma * last_value - values[:, t]
   ```
   
2. Recursively computes advantages:
   ```python
   last_advantage = delta + self.gamma * self.lambda_ * last_advantage
   ```

GAE with λ=1 is equivalent to Monte Carlo returns, while λ=0 is equivalent to TD(0) returns.

Sources: [labml_nn/rl/ppo/gae.py](), [docs/rl/ppo/gae.html]()

### PPO Experiment

The experiment implementation demonstrates training a PPO agent on Atari Breakout:

1. Creates multiple worker processes for parallel environment sampling
2. Samples trajectories using the current policy
3. Calculates advantages using GAE
4. Updates the policy using mini-batch gradient descent
5. Tracks metrics during training

The neural network model consists of a convolutional backbone that processes game frames followed by separate heads for the policy (action probabilities) and value function.

Sources: [labml_nn/rl/ppo/experiment.py]()

## Deep Q Networks (DQN)

DQN is a value-based reinforcement learning algorithm that uses a neural network to approximate Q-values.

### DQN Key Components

```mermaid
flowchart TB
    subgraph "DQN Implementation"
        QFuncLoss["QFuncLoss: TD Error"]
        ReplayBuffer["ReplayBuffer: Prioritized Experience Replay"]
        DuelingNetwork["Model: Dueling Network Architecture"]
        Trainer["Trainer: Training & Experience Collection"]
        TargetNetwork["Target Network: Stable Learning"]
    end

    subgraph "Training Flow"
        Collect["Collect experiences with ε-greedy"]
        Store["Store in prioritized replay buffer"]
        Sample["Sample batch with priorities"]
        ComputeLoss["Compute TD errors and loss"]
        UpdateNet["Update Q-network"]
        UpdateTarget["Periodically update target network"]
    end

    Collect --> Store
    Store --> Sample
    Sample --> ComputeLoss
    ComputeLoss --> UpdateNet
    UpdateNet --> UpdateTarget
    UpdateTarget --> Collect

    QFuncLoss --> ComputeLoss
    ReplayBuffer --> Store
    ReplayBuffer --> Sample
    DuelingNetwork --> Collect
    DuelingNetwork --> ComputeLoss
    TargetNetwork --> ComputeLoss
```

Sources: [labml_nn/rl/dqn/__init__.py](), [labml_nn/rl/dqn/model.py](), [labml_nn/rl/dqn/replay_buffer.py](), [labml_nn/rl/dqn/experiment.py]()

### Q-Function Loss

DQN aims to minimize the temporal difference (TD) error between the current Q-value estimate and the target:

```python
# Current Q-value for the taken action
q_sampled_action = q.gather(-1, action.to(torch.long).unsqueeze(-1)).squeeze(-1)

# Target Q-value (with Double Q-learning)
best_next_action = torch.argmax(double_q, -1)  # Action selection from online network
best_next_q_value = target_q.gather(-1, best_next_action.unsqueeze(-1)).squeeze(-1)  # Value from target network

# TD target
q_update = reward + self.gamma * best_next_q_value * (1 - done)

# TD error used for prioritized replay
td_error = q_sampled_action - q_update
```

DQN uses a separate target network (updated less frequently) to stabilize learning.

Sources: [labml_nn/rl/dqn/__init__.py:34-165]()

### Dueling Network Architecture

The implementation uses a dueling network architecture that separates the state value and action advantage functions:

```mermaid
flowchart TB
    Input["Input: 4x84x84 Game Frames"] --> ConvLayers["Convolutional Layers"]
    ConvLayers --> Flatten["Flatten: 7x7x64 → 3136"]
    Flatten --> SharedLayer["Shared Layer: 512 units"]
    
    SharedLayer --> ValueStream["Value Stream:
    256 units → 1 unit (V)"]
    
    SharedLayer --> AdvantageStream["Advantage Stream:
    256 units → Action values (A)"]
    
    ValueStream --> Combine["Q(s,a) = V(s) + (A(s,a) - mean(A(s,·)))"]
    AdvantageStream --> Combine
    
    Combine --> Output["Output: Q-values for each action"]
```

This architecture allows the network to learn which states are valuable without having to learn the effect of each action for each state.

Sources: [labml_nn/rl/dqn/model.py]()

### Prioritized Experience Replay

The implementation uses prioritized experience replay to sample important transitions more frequently:

1. Transitions are stored with priorities based on their TD error: `p_i = |δ_i| + ε`
2. Sampling probability is proportional to priority raised to power α: `P(i) ∝ p_i^α`
3. Importance sampling weights correct for the bias in the update: `w_i = (1/N * 1/P(i))^β`
4. Binary segment trees enable efficient implementation of sum and minimum operations

The buffer implementation uses efficient binary segment trees for operations like finding the sum of priorities and sampling based on priorities.

Sources: [labml_nn/rl/dqn/replay_buffer.py]()

### DQN Experiment

The experiment demonstrates training a DQN agent on Atari Breakout:

1. Creates worker processes for environment interaction
2. Collects experiences using ε-greedy exploration
3. Stores transitions in the prioritized replay buffer
4. Samples batches and updates the network
5. Periodically updates the target network
6. Schedules exploration and prioritized replay parameters

Sources: [labml_nn/rl/dqn/experiment.py]()

## Training Infrastructure

Both PPO and DQN implementations share common training infrastructure patterns:

```mermaid
flowchart LR
    subgraph "Common Training Infrastructure"
        direction TB
        Worker["Worker Processes"]
        Tracking["Tracking & Logging"]
        Hyperparams["Dynamic Hyperparameters"]
        Experience["Experience Collection"]
    end
    
    subgraph "Algorithm-Specific Components"
        direction TB
        PPO["PPO Components"]
        DQN["DQN Components"]
    end
    
    Worker --> Experience
    Experience --> |"PPO"|PPO
    Experience --> |"DQN"|DQN
    PPO --> Tracking
    DQN --> Tracking
    Hyperparams --> PPO
    Hyperparams --> DQN
```

Key shared patterns include:
- Worker processes for parallel sampling
- Common observation preprocessing
- Metrics tracking and logging
- Dynamic hyperparameters (learning rate, exploration rate, etc.)
- Structured training loops

Sources: [labml_nn/rl/ppo/experiment.py](), [labml_nn/rl/dqn/experiment.py](), [labml_nn/rl/game.py]()

## Summary

The reinforcement learning implementations in this repository provide clear, modular, and well-documented implementations of PPO and DQN algorithms. They include key enhancements like:

1. Generalized Advantage Estimation for PPO
2. Dueling Network Architecture for DQN
3. Prioritized Experience Replay for DQN
4. Double Q-learning for stability in DQN
5. Efficient parallel environment sampling

These implementations serve as educational references for understanding reinforcement learning algorithms and building blocks for further research and applications.

Sources: [labml_nn/rl/__init__.py]()

---

# Page: Proximal Policy Optimization

# Proximal Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rl/ppo/gae.html](docs/rl/ppo/gae.html)
- [labml_nn/rl/__init__.py](labml_nn/rl/__init__.py)
- [labml_nn/rl/game.py](labml_nn/rl/game.py)
- [labml_nn/rl/ppo/__init__.py](labml_nn/rl/ppo/__init__.py)
- [labml_nn/rl/ppo/experiment.py](labml_nn/rl/ppo/experiment.py)
- [labml_nn/rl/ppo/gae.py](labml_nn/rl/ppo/gae.py)

</details>



Proximal Policy Optimization (PPO) is a policy gradient method for reinforcement learning that enables efficient and stable policy updates. This document covers the implementation of PPO in the `labml_nn` library, focusing on the algorithm's mechanics, architecture, and practical usage. For information about Deep Q-Networks, see [Deep Q-Networks](#6.2).

## Overview

PPO addresses a fundamental challenge in policy gradient methods: how to perform multiple gradient updates while preventing the policy from changing too drastically. Traditional policy gradient methods can only safely perform a single gradient update per batch of data before the policy deviates too much from the one used to collect the samples.

PPO solves this by introducing a clipped surrogate objective function that limits the policy update, allowing multiple optimization steps on the same data batch without destabilizing training.

In this implementation, PPO is combined with:
- Generalized Advantage Estimation (GAE)
- Value function clipping
- Entropy bonus for exploration

Sources: [labml_nn/rl/ppo/__init__.py:4-25]()

## Theory and Mathematical Background

PPO optimizes a clipped surrogate objective function designed to prevent excessive policy updates:

```
L^CLIP(θ) = E[ min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t) ]
```

Where:
- `r_t(θ)` is the ratio of the probability of taking action a_t under the current policy compared to the old policy
- `A_t` is the advantage function
- `ε` is the clipping range (typically 0.1 or 0.2)

The complete PPO loss combines three components:

```
L^CLIP+VF+EB(θ) = L^CLIP(θ) + c1 * L^VF(θ) - c2 * L^EB(θ)
```

Where:
- `L^VF` is the value function loss
- `L^EB` is the entropy bonus
- `c1` and `c2` are coefficients

Sources: [labml_nn/rl/ppo/__init__.py:34-179]()

## Implementation Architecture

The PPO implementation consists of several interrelated components:

```mermaid
flowchart TD
    subgraph "PPO Core Components"
        direction TB
        A["ClippedPPOLoss"] --> B["Policy clipping calculation"]
        C["ClippedValueFunctionLoss"] --> D["Value clipping calculation"]
        E["GAE"] --> F["Advantage estimation"]
    end
    
    subgraph "Training Infrastructure"
        direction TB
        G["Trainer"] --> H["Sample collection"]
        G --> I["Policy update"]
        G --> J["Value update"]
        K["Model"] --> L["Policy (π) and Value (V)"]
    end
    
    E -.-> G
    A -.-> G
    C -.-> G
    K -.-> G
```

Title: PPO System Architecture

Sources: [labml_nn/rl/ppo/__init__.py:1-208](), [labml_nn/rl/ppo/gae.py:1-82](), [labml_nn/rl/ppo/experiment.py:37-70]()

### Core Classes

1. **ClippedPPOLoss**: Implements the clipped surrogate objective for policy updates
2. **ClippedValueFunctionLoss**: Implements the clipped value function loss
3. **GAE**: Calculates advantage estimates using Generalized Advantage Estimation
4. **Model**: Neural network that outputs both policy (action distribution) and value function
5. **Trainer**: Orchestrates the training process

Sources: [labml_nn/rl/ppo/__init__.py:34-179](), [labml_nn/rl/ppo/__init__.py:182-207](), [labml_nn/rl/ppo/gae.py:18-82](), [labml_nn/rl/ppo/experiment.py:37-70](), [labml_nn/rl/ppo/experiment.py:90-352]()

## PPO Algorithm Flow

```mermaid
flowchart TD
    A["Sample Collection"] --> B["Collect trajectories using current policy"]
    B --> C["Compute advantages using GAE"]
    C --> D["Policy Update"]
    D --> E["Compute ratio r_t(θ)"]
    E --> F["Clip ratio to limit update size"]
    F --> G["Optimize clipped objective"]
    G --> H["Value Function Update"]
    H --> I["Clip value function change"]
    I --> J["Optimize value function"]
    J --> K["Entropy Bonus"]
    K --> L["Add entropy bonus to encourage exploration"]
    L --> M["Iterate for multiple epochs"]
    M --> A
```

Title: PPO Algorithm Flow

Sources: [labml_nn/rl/ppo/experiment.py:158-226](), [labml_nn/rl/ppo/experiment.py:227-263]()

## Generalized Advantage Estimation

GAE is a key component of PPO that balances bias and variance in advantage estimation:

```mermaid
flowchart LR
    A["Compute TD errors
    δ_t = r_t + γV(s_{t+1}) - V(s_t)"] --> B["Calculate advantages
    Â_t = δ_t + γλδ_{t+1} + ... + (γλ)^{T-t-1}δ_{T-1}"]
    B --> C["Normalize advantages
    Advantage normalization reduces variance"]
```

Title: Generalized Advantage Estimation Process

GAE uses two hyperparameters:
- `γ` (gamma): Discount factor for rewards
- `λ` (lambda): Controls the bias-variance tradeoff in advantage estimation

Sources: [labml_nn/rl/ppo/gae.py:18-82]()

## PPO Implementation Details

### ClippedPPOLoss

This class implements the core PPO algorithm - the clipped surrogate objective:

```python
ratio = torch.exp(log_pi - sampled_log_pi)
clipped_ratio = ratio.clamp(min=1.0 - clip, max=1.0 + clip)
policy_reward = torch.min(ratio * advantage, clipped_ratio * advantage)
```

The `ratio` represents how much the current policy's action probabilities differ from the sampling policy. Clipping prevents large policy changes that could destabilize training.

Sources: [labml_nn/rl/ppo/__init__.py:141-179]()

### ClippedValueFunctionLoss

Similar to policy clipping, the value function is also clipped to limit changes:

```python
clipped_value = sampled_value + (value - sampled_value).clamp(min=-clip, max=clip)
vf_loss = torch.max((value - sampled_return) ** 2, (clipped_value - sampled_return) ** 2)
```

This prevents the value function from changing too dramatically between updates.

Sources: [labml_nn/rl/ppo/__init__.py:204-207]()

### GAE Implementation

GAE calculates advantages by working backward through a trajectory:

```python
delta = rewards[:, t] + self.gamma * last_value - values[:, t]
last_advantage = delta + self.gamma * self.lambda_ * last_advantage
advantages[:, t] = last_advantage
```

This recursive formula efficiently implements the GAE equation.

Sources: [labml_nn/rl/ppo/gae.py:71-74]()

## Training Process

```mermaid
flowchart TD
    A["Initialize
    - Model
    - Optimizer
    - Workers
    - Hyperparameters"] --> B["Run training loop"]
    
    B --> C["Sample data from environment"]
    C --> D["Calculate advantages"]
    D --> E["Train for multiple epochs"]
    
    subgraph "For each epoch"
        E --> F["Shuffle data"]
        F --> G["Create mini-batches"]
        G --> H["Calculate losses"]
        H --> I["Update model parameters"]
        I --> F
    end
    
    I --> B
```

Title: PPO Training Process

Sources: [labml_nn/rl/ppo/experiment.py:323-342](), [labml_nn/rl/ppo/experiment.py:227-263]()

### Data Collection

The `sample()` method collects trajectory data using the current policy:

1. Execute the current policy in parallel environments
2. Store observations, actions, rewards, values, and log probabilities
3. Calculate advantages using GAE
4. Prepare data for training (flatten and convert to tensors)

This implementation uses multiple workers for efficient parallel sampling.

Sources: [labml_nn/rl/ppo/experiment.py:158-226]()

### Policy and Value Network Model

```mermaid
flowchart TD
    A["Input: Game frames
    (4, 84, 84)"] --> B["Convolutional layers
    3 CNN layers"]
    B --> C["Flatten layer"]
    C --> D["Linear layer
    (512 features)"]
    D --> E["Policy head
    (action logits)"]
    D --> F["Value head
    (state value)"]
    E --> G["Categorical distribution
    (action probabilities)"]
```

Title: Policy and Value Network Architecture

The model takes game frames as input and outputs both:
- A policy distribution over possible actions
- A value function estimate

Sources: [labml_nn/rl/ppo/experiment.py:37-82]()

## Configuration and Hyperparameters

The PPO implementation includes several key hyperparameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `learning_rate` | Learning rate for optimizer | 1e-3 |
| `epochs` | Number of epochs to train on sampled data | 8 |
| `n_workers` | Number of parallel workers | 8 |
| `worker_steps` | Steps per worker per update | 128 |
| `batches` | Number of mini-batches | 4 |
| `value_loss_coef` | Value loss coefficient | 0.5 |
| `entropy_bonus_coef` | Entropy bonus coefficient | 0.01 |
| `clip_range` | PPO clipping parameter | 0.1 |
| `gamma` | Discount factor | 0.99 |
| `lambda_` | GAE parameter | 0.95 |

These can be adjusted to optimize performance for different environments.

Sources: [labml_nn/rl/ppo/experiment.py:358-381](), [labml_nn/rl/ppo/gae.py:19-23]()

## Example Usage

To train a PPO agent on Atari Breakout, the experiment can be run directly:

1. Create the experiment configuration
2. Initialize the trainer with hyperparameters
3. Run the training loop
4. Monitor performance metrics

The training loop will:
- Sample data from the environment
- Calculate advantages
- Update the policy and value function
- Track performance metrics

Sources: [labml_nn/rl/ppo/experiment.py:354-397]()

## Integration with Game Environment

PPO integrates with game environments through a wrapper that:
1. Processes game frames (grayscale conversion, resizing)
2. Stacks multiple frames to capture motion
3. Handles reward tracking and episode termination
4. Supports parallel execution through multiprocessing

This design allows efficient data collection across multiple game instances.

Sources: [labml_nn/rl/game.py:17-169]()

## Conclusion

The PPO implementation in `labml_nn` provides a robust and efficient reinforcement learning algorithm with:
- Stable policy updates through clipping
- Balanced advantage estimation with GAE
- Parallel data collection for efficiency
- Value function clipping for stable learning
- Entropy bonus to encourage exploration

This makes it well-suited for a variety of reinforcement learning tasks, particularly for environments with continuous state and discrete action spaces like Atari games.

---

# Page: Deep Q-Networks

# Deep Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/rl/dqn/__init__.py](labml_nn/rl/dqn/__init__.py)
- [labml_nn/rl/dqn/experiment.py](labml_nn/rl/dqn/experiment.py)
- [labml_nn/rl/dqn/model.py](labml_nn/rl/dqn/model.py)
- [labml_nn/rl/dqn/replay_buffer.py](labml_nn/rl/dqn/replay_buffer.py)

</details>



This document provides a technical overview of the Deep Q-Network (DQN) implementation in the `labml_nn` repository. It covers the core algorithm, model architecture, prioritized experience replay, and training process. For information about other reinforcement learning algorithms like Proximal Policy Optimization, see [Proximal Policy Optimization](#6.1).

## 1. DQN Algorithm Overview

Deep Q-Networks combine Q-learning with deep neural networks to approximate the action-value function for discrete action spaces. This implementation includes several important extensions to the original DQN algorithm:

1. **Dueling Network Architecture** - Separates state value and action advantage estimation
2. **Prioritized Experience Replay** - Samples important transitions more frequently
3. **Double Q-Learning** - Reduces overestimation bias in Q-values

```mermaid
flowchart LR
    A["Environment<br>(Atari Breakout)"] --> |"state s_t"| B["DQN Agent"]
    B --> |"action a_t"| A
    A --> |"reward r_t"| B
    B --> |"updates"| C["Neural Network<br>(Q-Function)"]
    C --> |"Q-values"| B
    B --> D["Prioritized<br>Replay Buffer"]
    D --> |"sample batch"| B
    B --> |"target network<br>updates"| E["Target Network<br>(frozen copy)"]
    E --> |"target Q-values"| B
```

Sources: [labml_nn/rl/dqn/__init__.py:12-17](), [labml_nn/rl/dqn/experiment.py:9-12]()

## 2. Optimal Action-Value Function

The DQN algorithm aims to find the optimal action-value function Q*(s,a), which represents the expected return when taking action a in state s and following the optimal policy thereafter:

$$Q^*(s,a) = \max_\pi \mathbb{E} \Big[r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + ... | s_t = s, a_t = a, \pi\Big]$$

This can be expressed using the Bellman equation:

$$Q^*(s,a) = \mathop{\mathbb{E}}_{s' \sim \varepsilon} \Big[r + \gamma \max_{a'} Q^* (s', a') | s, a\Big]$$

Sources: [labml_nn/rl/dqn/__init__.py:34-48]()

## 3. Neural Network Architecture

### 3.1 Dueling Network Architecture

The implementation uses a dueling network architecture which decomposes the Q-function into state value (V) and action advantage (A):

$$Q(s,a) = V(s) + \Big(A(s,a) - \frac{1}{|\mathcal{A}|} \sum_{a' \in \mathcal{A}} A(s,a')\Big)$$

This architecture allows the network to learn which states are valuable without having to learn the effect of each action for each state.

```mermaid
flowchart TD
    I["Input<br>State 4x84x84"] --> C["Convolutional Layers"]
    C --> F["Fully Connected<br>Layer (512 units)"]
    F --> |"Shared Features"| S["State Value Stream<br>V(s)"]
    F --> |"Shared Features"| A["Action Advantage Stream<br>A(s,a)"]
    S --> SV["State Value<br>V(s)"]
    A --> AA["Action Advantages<br>A(s,a)"]
    SV --> Q["Q-Values<br>Q(s,a) = V(s) + (A(s,a) - mean(A(s,a')))"]
    AA --> Q
```

Sources: [labml_nn/rl/dqn/model.py:18-46]()

### 3.2 Network Implementation

The network consists of:

1. **Convolutional Layers** - Process the 84×84 game frames
   - 3 convolutional layers with ReLU activations
   
2. **Value Stream** - Estimates the state value V(s)
   - Fully connected layers (512→256→1)
   
3. **Advantage Stream** - Estimates the action advantages A(s,a)
   - Fully connected layers (512→256→4)

The final Q-values are computed by combining the value and advantage streams.

Sources: [labml_nn/rl/dqn/model.py:49-106]()

## 4. Training Process

### 4.1 Loss Function

DQN uses temporal difference (TD) learning with a target network to provide stable training targets:

$$\mathcal{L}_i(\theta_i) = \mathop{\mathbb{E}}_{(s,a,r,s') \sim U(D)} \Bigg[\bigg(r + \gamma \textcolor{orange}{Q}\Big(s', \mathop{\operatorname{argmax}}_{a'} \textcolor{cyan}{Q}(s', a'; \textcolor{cyan}{\theta_i}); \textcolor{orange}{\theta_i^{-}}\Big) - Q(s,a;\theta_i)\bigg) ^ 2\Bigg]$$

Where:
- $\theta_i$ - Parameters of the online network
- $\theta_i^{-}$ - Parameters of the target network (updated periodically)
- $D$ - Replay buffer

The implementation uses Huber loss instead of MSE for better stability with outliers.

Sources: [labml_nn/rl/dqn/__init__.py:50-99](), [labml_nn/rl/dqn/__init__.py:102-165]()

### 4.2 Double Q-Learning

To reduce overestimation bias, double Q-learning separates action selection and evaluation:
1. The online network selects the best action: $\mathop{\operatorname{argmax}}_{a'} Q(s', a'; \theta_i)$
2. The target network evaluates that action: $Q(s', \mathop{\operatorname{argmax}}_{a'} Q(s', a'; \theta_i); \theta_i^{-})$

```mermaid
sequenceDiagram
    participant B as "Batched Experiences<br>(s, a, r, s', done)"
    participant OQ as "Online Q-Network<br>(θ)"
    participant TQ as "Target Q-Network<br>(θ⁻)"
    participant L as "Loss Function"
    
    B->>OQ: Forward s through network
    OQ->>B: Q(s,a;θ)
    B->>OQ: Forward s' through network
    OQ->>B: Q(s',a';θ)
    B->>TQ: Forward s' through network
    TQ->>B: Q(s',a';θ⁻)
    
    B->>L: Calculate double-Q target
    Note over L: argmax_a' Q(s',a';θ) selects action
    Note over L: Q(s',argmax_a' Q(s',a';θ);θ⁻) evaluates action
    
    L->>B: TD error and loss
    B->>B: Update priorities in replay buffer
```

Sources: [labml_nn/rl/dqn/__init__.py:68-99](), [labml_nn/rl/dqn/experiment.py:164-205]()

## 5. Prioritized Experience Replay

### 5.1 Prioritized Sampling

Prioritized Experience Replay (PER) samples transitions with probability proportional to their TD error:

$$P(i) = \frac{p_i^\alpha}{\sum_k p_k^\alpha}$$

Where:
- $p_i = |\delta_i| + \epsilon$ is the priority (TD error plus a small constant)
- $\alpha$ determines how much prioritization is used (α=0 is uniform sampling)

### 5.2 Importance Sampling Correction

To correct the bias introduced by non-uniform sampling, importance sampling weights are applied:

$$w_i = \bigg(\frac{1}{N} \frac{1}{P(i)}\bigg)^\beta$$

Where $\beta$ is annealed from an initial value to 1 over the course of training.

### 5.3 Binary Segment Tree Implementation

The implementation uses binary segment trees for efficient computation of:
1. Cumulative sum of priorities (for sampling)
2. Minimum priority (for normalization of importance weights)

This provides O(log n) performance for both operations.

```mermaid
flowchart TD
    R["Root Node<br>Sum of all priorities"] --> L["Left Child<br>Sum of first half"]
    R --> R2["Right Child<br>Sum of second half"]
    L --> LL["Left Grandchild"]
    L --> LR["Right Grandchild"]
    R2 --> RL["Right Left Grandchild"]
    R2 --> RR["Right Right Grandchild"]
    LL --> Leaf1["Leaf: p₁α"]
    LL --> Leaf2["Leaf: p₂α"]
    LR --> Leaf3["Leaf: p₃α"]
    LR --> Leaf4["Leaf: p₄α"]
    RL --> Leaf5["Leaf: p₅α"]
    RL --> Leaf6["Leaf: p₆α"]
    RR --> Leaf7["Leaf: p₇α"]
    RR --> Leaf8["Leaf: p₈α"]
```

Sources: [labml_nn/rl/dqn/replay_buffer.py:20-277]()

## 6. Training Loop Implementation

The `Trainer` class manages the entire DQN training process:

1. **Initialization**
   - Create model and target model
   - Create prioritized replay buffer
   - Setup exploration schedule
   - Initialize environment workers

2. **Sampling Loop**
   - Sample actions using ε-greedy policy
   - Collect transitions from environments
   - Store transitions in replay buffer

3. **Training Loop**
   - Sample batch from replay buffer
   - Compute TD targets using double Q-learning
   - Update network parameters
   - Update priorities in replay buffer
   - Periodically update target network

### 6.1 Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `updates` | Total number of updates | 1,000,000 |
| `epochs` | Training epochs per update | 8 |
| `n_workers` | Number of parallel environments | 8 |
| `worker_steps` | Steps per worker per update | 4 |
| `mini_batch_size` | Batch size for training | 32 |
| `update_target_model` | Target network update frequency | 250 |
| `learning_rate` | Initial learning rate | 1e-4 |

Sources: [labml_nn/rl/dqn/experiment.py:38-252](), [labml_nn/rl/dqn/experiment.py:254-290]()

### 6.2 Exploration Strategy

The implementation uses ε-greedy exploration with a linear schedule:
- Starts at ε = 1.0 (100% random actions)
- Decreases to 0.1 after 25,000 updates
- Further decreases to 0.01 by the mid-point of training

```mermaid
flowchart TD
    S["Start"] --> A["Get Q-values from network<br>q_value = model(obs)"]
    A --> B["Sample exploration variable<br>is_random ~ Uniform[0,1] < ε"]
    B --> |"is_random = True"| C["Sample random action<br>action ~ Uniform{0,1,2,3}"]
    B --> |"is_random = False"| D["Choose greedy action<br>action = argmax_a Q(s,a)"]
    C --> E["Execute action in environment"]
    D --> E
    E --> F["Store (s,a,r,s',done) in replay buffer"]
    F --> G["End"]
```

Sources: [labml_nn/rl/dqn/experiment.py:109-127](), [labml_nn/rl/dqn/experiment.py:67-73]()

## 7. Code Organization

The DQN implementation is structured into four main files:

1. **`__init__.py`** - Main algorithm definitions and loss function
2. **`model.py`** - Dueling network architecture implementation
3. **`replay_buffer.py`** - Prioritized experience replay implementation
4. **`experiment.py`** - Training loop and environment interaction

The system interacts with the game environments through the Worker class from the `labml_nn.rl.game` module.

Sources: [labml_nn/rl/dqn/__init__.py:1-166](), [labml_nn/rl/dqn/model.py:1-107](), [labml_nn/rl/dqn/replay_buffer.py:1-278](), [labml_nn/rl/dqn/experiment.py:1-291]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experiments/mnist.html](docs/experiments/mnist.html)
- [docs/normalization/batch_norm/index.html](docs/normalization/batch_norm/index.html)
- [docs/normalization/batch_norm/readme.html](docs/normalization/batch_norm/readme.html)
- [docs/normalization/layer_norm/index.html](docs/normalization/layer_norm/index.html)
- [docs/normalization/layer_norm/readme.html](docs/normalization/layer_norm/readme.html)
- [labml_nn/experiments/mnist.py](labml_nn/experiments/mnist.py)
- [labml_nn/experiments/nlp_autoregression.py](labml_nn/experiments/nlp_autoregression.py)
- [labml_nn/normalization/batch_norm/__init__.py](labml_nn/normalization/batch_norm/__init__.py)
- [labml_nn/normalization/layer_norm/__init__.py](labml_nn/normalization/layer_norm/__init__.py)
- [labml_nn/normalization/layer_norm/readme.md](labml_nn/normalization/layer_norm/readme.md)
- [labml_nn/optimizers/__init__.py](labml_nn/optimizers/__init__.py)
- [labml_nn/optimizers/ada_belief.py](labml_nn/optimizers/ada_belief.py)
- [labml_nn/optimizers/adam.py](labml_nn/optimizers/adam.py)
- [labml_nn/optimizers/adam_warmup.py](labml_nn/optimizers/adam_warmup.py)
- [labml_nn/optimizers/adam_warmup_cosine_decay.py](labml_nn/optimizers/adam_warmup_cosine_decay.py)
- [labml_nn/optimizers/amsgrad.py](labml_nn/optimizers/amsgrad.py)
- [labml_nn/optimizers/mnist_experiment.py](labml_nn/optimizers/mnist_experiment.py)
- [labml_nn/optimizers/noam.py](labml_nn/optimizers/noam.py)
- [labml_nn/optimizers/performance_test.py](labml_nn/optimizers/performance_test.py)
- [labml_nn/optimizers/radam.py](labml_nn/optimizers/radam.py)
- [labml_nn/transformers/configs.py](labml_nn/transformers/configs.py)
- [labml_nn/transformers/gpt/__init__.py](labml_nn/transformers/gpt/__init__.py)

</details>



This page describes the core training infrastructure used across different models in the labml_nn repository. The infrastructure provides modular and configurable components for training deep learning models, including:

1. Training configurations for different tasks
2. Optimizer implementations
3. Normalization techniques
4. Training loops and utilities

For specific model implementations, see [Transformer Architectures](#2), [Fine-tuning Techniques](#3), or [Generative Models](#4).

## Overview of Training Infrastructure

The training infrastructure in this codebase follows a modular design pattern where components can be mixed and matched for different tasks. At its core are configurable experiment classes, optimizers, and utilities for managing training workflows.

```mermaid
flowchart TD
    A["TrainValidConfigs"] --> B["NLPAutoRegressionConfigs"]
    A --> C["MNISTConfigs"]
    
    D["GenericAdaptiveOptimizer"] --> E["Adam"]
    E --> F["AMSGrad"]
    F --> G["RAdam"]
    G --> H["AdaBelief"]
    
    I["OptimizerConfigs"] --> D
    
    J["WeightDecay"] --> D
    
    K["Normalization"] --> L["BatchNorm"]
    K --> M["LayerNorm"]
    
    B -.-> N["Experiment"]
    C -.-> N
    I -.-> N
    L -.-> N
    M -.-> N
```

Sources: [labml_nn/experiments/nlp_autoregression.py](), [labml_nn/optimizers/__init__.py](), [labml_nn/normalization/batch_norm/__init__.py](), [labml_nn/normalization/layer_norm/__init__.py]()

## Training Configurations

The codebase uses a configuration system to define and customize training workflows for different tasks.

### Base Training Configuration

The base class for training configurations is `TrainValidConfigs`, which provides shared functionality for training and validation loops, metric tracking, and model management.

Task-specific configurations extend this base class to customize the training process for different scenarios.

### NLP Autoregression Configuration

```mermaid
classDiagram
    class TrainValidConfigs {
        +run()
        +init()
        +step(batch, batch_idx)
    }
    
    class NLPAutoRegressionConfigs {
        +model: Module
        +optimizer: torch.optim.Adam
        +device: torch.device
        +text: TextDataset
        +batch_size: int
        +seq_len: int
        +n_tokens: int
        +tokenizer: Callable
        +prompt: str
        +d_model: int
        +train_loader: DataLoader
        +valid_loader: DataLoader
        +init()
        +step(batch, batch_idx)
        +sample()
    }
    
    TrainValidConfigs <|-- NLPAutoRegressionConfigs
```

`NLPAutoRegressionConfigs` is designed for autoregressive text generation tasks, with:

- Text dataset with tokenization
- Sequence modeling
- Optional sampling functionality for text generation
- Configurable data loaders with shuffling options
- Gradient clipping

Key components:
- `step()`: Handles a training or validation step
- `sample()`: Generates text samples during training
- Various data loader options (sequential or shuffled)

Sources: [labml_nn/experiments/nlp_autoregression.py:41-104]()

Example configuration options:
```python
# Text dataset options
'text': 'tiny_shakespeare'
# Tokenizer options
'tokenizer': 'character' or 'basic_english'
# Optimizer options through OptimizerConfigs
'optimizer.optimizer': 'Adam'
'optimizer.learning_rate': 1.5e-4
```

## Optimizers

The codebase implements a range of optimization algorithms as extensions of PyTorch's `Optimizer` class.

### Optimizer Architecture

```mermaid
classDiagram
    class Optimizer {
        +step(closure)
        +zero_grad()
    }
    
    class GenericAdaptiveOptimizer {
        +init_state(state, group, param)
        +step_param(state, group, grad, param)
        +step(closure)
    }
    
    class WeightDecay {
        +weight_decay: float
        +weight_decouple: bool
        +absolute: bool
        +defaults()
        +__call__(param, grad, group)
    }
    
    class Adam {
        +get_mv(state, group, grad)
        +get_lr(state, group)
        +adam_update(state, group, param, m, v)
        +step_param(state, group, grad, param)
    }
    
    Optimizer <|-- GenericAdaptiveOptimizer
    GenericAdaptiveOptimizer <|-- Adam
    WeightDecay -- Adam : uses
```

Sources: [labml_nn/optimizers/__init__.py:70-164](), [labml_nn/optimizers/adam.py:50-214]()

### Generic Adaptive Optimizer

The `GenericAdaptiveOptimizer` serves as a base class for adaptive optimization algorithms like Adam and its variants. It provides common functionality:

- Parameter group management
- State initialization
- Template method for optimization steps
- Handling sparse gradients

Sources: [labml_nn/optimizers/__init__.py:70-164]()

### Weight Decay

Weight decay is implemented as a separate class to allow for:
- Decoupled weight decay (applied directly to parameters)
- Regular weight decay (added to gradients)
- Absolute or learning-rate-dependent scaling

Sources: [labml_nn/optimizers/__init__.py:167-218]()

### Optimizer Implementations

The repository includes several optimizer implementations:

| Optimizer | Key Features | Source |
|-----------|--------------|--------|
| Adam | Basic Adam implementation | [labml_nn/optimizers/adam.py]() |
| AMSGrad | Maintains maximum of second moments | [labml_nn/optimizers/amsgrad.py]() |
| RAdam | Rectified Adam with variance correction | [labml_nn/optimizers/radam.py]() |
| AdaBelief | Uses variance of gradients for adaptive learning | [labml_nn/optimizers/ada_belief.py]() |
| Noam | Warmup period with exponential decay | [labml_nn/optimizers/noam.py]() |
| AdamWarmup | Linear warmup for learning rate | [labml_nn/optimizers/adam_warmup.py]() |
| AdamWarmupCosineDecay | Warmup + cosine decay schedule | [labml_nn/optimizers/adam_warmup_cosine_decay.py]() |

Each extends the optimization process in different ways, primarily by modifying:
1. How adaptive learning rates are calculated
2. How learning rates are scheduled
3. How momentum and variance are tracked and used

## Normalization Techniques

The codebase implements two primary normalization techniques: Batch Normalization and Layer Normalization.

### Batch Normalization

Batch Normalization normalizes activations across the batch dimension, which helps stabilize training by reducing internal covariate shift.

Key characteristics:
- Normalizes each feature independently across the batch
- Tracks running statistics during training for inference
- Applies scaling and shifting through learnable parameters
- Has different behavior during training and inference

Implementation details:
```python
# During training:
mean = x.mean(dim=[0, 2])
var = (x ** 2).mean(dim=[0, 2]) - mean ** 2

# Update moving averages
self.exp_mean = (1 - momentum) * self.exp_mean + momentum * mean
self.exp_var = (1 - momentum) * self.exp_var + momentum * var

# Normalize
x_norm = (x - mean) / torch.sqrt(var + eps)

# Scale and shift
x_norm = self.scale * x_norm + self.shift
```

Sources: [labml_nn/normalization/batch_norm/__init__.py:103-206]()

### Layer Normalization

Layer Normalization normalizes across feature dimensions, making it more suitable for sequence models and when batch sizes are small.

Key characteristics:
- Normalizes across feature dimensions for each sample independently
- Does not require running statistics for inference
- Particularly effective for NLP tasks and transformers
- Works well with variable sequence lengths and small batches

Implementation details:
```python
# Calculate mean and variance across feature dimensions
dims = [-(i + 1) for i in range(len(self.normalized_shape))]
mean = x.mean(dim=dims, keepdim=True)
var = (x ** 2).mean(dim=dims, keepdim=True) - mean ** 2

# Normalize
x_norm = (x - mean) / torch.sqrt(var + self.eps)

# Scale and shift
x_norm = self.gain * x_norm + self.bias
```

Sources: [labml_nn/normalization/layer_norm/__init__.py:43-131]()

## Training Loop Workflow

The training infrastructure implements a standardized training workflow with customization points for different tasks.

```mermaid
flowchart TB
    A["Start Training"] --> B["Initialize Models & Optimizers"]
    B --> C["Initialize Tracking"]
    C --> D["For each epoch"]
    D --> E["For each batch"]
    E --> F["Process Batch (step)"]
    
    F --> G{"Is Training?"}
    G -->|Yes| H["Forward pass & Calculate loss"]
    G -->|No| I["Forward pass & Calculate loss"]
    
    H --> J["Calculate gradients"]
    J --> K["Apply gradient clipping"]
    K --> L["Optimizer step"]
    L --> M["Log metrics"]
    
    I --> M
    
    M --> N{"More batches?"}
    N -->|Yes| E
    N -->|No| O{"More epochs?"}
    O -->|Yes| D
    O -->|No| P["End Training"]
```

Sources: [labml_nn/experiments/nlp_autoregression.py:124-172](), [labml_nn/optimizers/mnist_experiment.py:64-105]()

### Step Function Workflow

The core of the training loop is the `step` function, which:

1. Sets the model to train or eval mode
2. Transfers data to the correct device
3. Runs a forward pass through the model
4. Calculates loss and additional metrics
5. If training:
   - Calculates gradients
   - Clips gradients if configured
   - Updates parameters with optimizer
   - Clears gradients
6. Logs metrics

Example from NLPAutoRegressionConfigs:
```python
def step(self, batch: any, batch_idx: BatchIndex):
    # Set training/eval mode
    self.model.train(self.mode.is_train)
    
    # Move data to the device
    data, target = batch[0].to(self.device), batch[1].to(self.device)
    
    # Update global step when in training mode
    if self.mode.is_train:
        tracker.add_global_step(data.shape[0] * data.shape[1])
    
    # Forward pass
    with self.mode.update(is_log_activations=batch_idx.is_last and self.is_log_model_activations):
        output, *_ = self.model(data)
    
    # Calculate and log loss
    loss = self.loss_func(output, target)
    tracker.add("loss.", loss)
    
    # Calculate and log accuracy
    self.accuracy(output, target)
    self.accuracy.track()
    
    # Train the model
    if self.mode.is_train:
        # Calculate gradients
        loss.backward()
        # Clip gradients
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=self.grad_norm_clip)
        # Take optimizer step
        self.optimizer.step()
        # Log parameters and gradients
        if batch_idx.is_last and self.is_log_model_params_grads:
            tracker.add('model', self.model)
        # Clear gradients
        self.optimizer.zero_grad()
    
    # Save metrics
    tracker.save()
```

Sources: [labml_nn/experiments/nlp_autoregression.py:124-172]()

## Putting It All Together

The training infrastructure components work together to create a flexible and modular system. Here's an example of how they might be used for an NLP task:

```mermaid
sequenceDiagram
    participant Config as NLPAutoRegressionConfigs
    participant Model as TransformerModel
    participant Optimizer as Adam
    participant DataLoader as ShuffledLoader
    participant Tracker as MetricsTracker
    
    Config->>Model: Initialize
    Config->>Optimizer: Initialize(model.parameters())
    Config->>DataLoader: Initialize(text, batch_size, seq_len)
    Config->>Tracker: Configure metrics
    
    loop For each epoch
        loop For each batch
            DataLoader->>Config: Get batch
            Config->>Model: Forward pass
            Model->>Config: Return outputs
            Config->>Config: Calculate loss
            Config->>Optimizer: Backward & step
            Config->>Tracker: Log metrics
        end
        Config->>Config: Sample generation
    end
```

Sources: [labml_nn/experiments/nlp_autoregression.py](), [labml_nn/transformers/gpt/__init__.py:221-260]()

## Summary

The training infrastructure provides a comprehensive framework for implementing and training deep learning models:

1. **Configurations**: Flexible configuration classes for different tasks
2. **Optimizers**: A range of optimization algorithms with consistent interfaces
3. **Normalization**: Batch and layer normalization implementations
4. **Training Loop**: Standardized training workflow with customization points
5. **Utilities**: Metrics tracking, device management, checkpointing

This infrastructure enables the implementation of various model architectures while reusing common training components and patterns.

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/optimizers/__init__.py](labml_nn/optimizers/__init__.py)
- [labml_nn/optimizers/ada_belief.py](labml_nn/optimizers/ada_belief.py)
- [labml_nn/optimizers/adam.py](labml_nn/optimizers/adam.py)
- [labml_nn/optimizers/adam_warmup.py](labml_nn/optimizers/adam_warmup.py)
- [labml_nn/optimizers/amsgrad.py](labml_nn/optimizers/amsgrad.py)
- [labml_nn/optimizers/mnist_experiment.py](labml_nn/optimizers/mnist_experiment.py)
- [labml_nn/optimizers/noam.py](labml_nn/optimizers/noam.py)
- [labml_nn/optimizers/performance_test.py](labml_nn/optimizers/performance_test.py)
- [labml_nn/optimizers/radam.py](labml_nn/optimizers/radam.py)

</details>



This page documents the gradient-based optimization algorithms implemented in the `labml_nn/optimizers` module. It covers adaptive optimizers like Adam, AMSGrad, RAdam, AdaBelief, as well as learning rate scheduling optimizers like Noam and AdamWarmup. These implementations serve both as practical tools for neural network optimization and as educational resources with annotated explanations of the underlying mathematics and algorithms.

For information about training with these optimizers, see [Training Infrastructure](#7) and [Experiment Configurations](#7.3).

## Optimizer Architecture

The optimizers in this module are implemented through a hierarchical class structure, with common functionality factored into base classes.

### Inheritance Hierarchy

```mermaid
classDiagram
    class GenericAdaptiveOptimizer {
        +__init__(params, defaults, lr, betas, eps)
        +init_state(state, group, param)
        +step_param(state, group, grad, param)
        +step(closure)
    }
    class WeightDecay {
        +__init__(weight_decay, weight_decouple, absolute)
        +defaults()
        +__call__(param, grad, group)
    }
    class Adam {
        +__init__(params, lr, betas, eps, weight_decay, optimized_update)
        +init_state(state, group, param)
        +get_mv(state, group, grad)
        +get_lr(state, group)
        +adam_update(state, group, param, m, v)
        +step_param(state, group, grad, param)
    }
    class AMSGrad {
        +__init__(params, lr, betas, eps, weight_decay, optimized_update, amsgrad)
        +init_state(state, group, param)
        +get_mv(state, group, grad)
    }
    class RAdam {
        +__init__(params, lr, betas, eps, weight_decay, optimized_update, amsgrad, degenerated_to_sgd)
        +step_param(state, group, grad, param)
        +calc_rectification_term(beta2, step)
        +r_adam_update(state, group, param, m, v)
    }
    class AdaBelief {
        +__init__(params, lr, betas, eps, weight_decay, amsgrad, degenerate_to_sgd, rectify)
        +init_state(state, group, param)
        +get_ms(state, group, grad)
        +step_param(state, group, grad, param)
    }
    class Noam {
        +__init__(params, lr, betas, eps, weight_decay, optimized_update, amsgrad, warmup, d_model)
        +get_lr(state, group)
    }
    class AdamWarmup {
        +__init__(params, lr, betas, eps, weight_decay, optimized_update, amsgrad, warmup)
        +get_lr(state, group)
    }
    
    GenericAdaptiveOptimizer <|-- Adam
    Adam <|-- AMSGrad
    AMSGrad <|-- RAdam
    RAdam <|-- AdaBelief
    AMSGrad <|-- Noam
    AMSGrad <|-- AdamWarmup
```

Sources: [labml_nn/optimizers/\_\_init\_\_.py:70-164](). [labml_nn/optimizers/adam.py:50-214](). [labml_nn/optimizers/amsgrad.py:27-109](). [labml_nn/optimizers/radam.py:148-274](). [labml_nn/optimizers/ada_belief.py:45-159](). [labml_nn/optimizers/noam.py:20-64](). [labml_nn/optimizers/adam_warmup.py:18-61]().

### Optimization Process Flow

The optimization step follows this general flow across all optimizer implementations:

```mermaid
flowchart TD
    subgraph "GenericAdaptiveOptimizer.step"
        A["Calculate loss (if closure provided)"] --> B["Iterate through parameter groups"]
        B --> C["For each parameter with gradient"]
        C --> D["Get gradient tensor"]
        D --> E["Initialize state if empty"]
        E --> F["Call step_param"]
    end
    
    subgraph "Optimizer-specific step_param"
        G["Apply weight decay"] --> H["Calculate moments (get_mv/get_ms)"]
        H --> I["Increment step count"]
        I --> J["Update parameter (adam_update/r_adam_update)"]
    end
    
    subgraph "Optimizer-specific update"
        K["Get learning rate (get_lr)"] --> L["Calculate step size"]
        L --> M["Apply update to parameter"]
    end
    
    F --> G
    J --> K
```

Sources: [labml_nn/optimizers/\_\_init\_\_.py:122-164](). [labml_nn/optimizers/adam.py:194-214](). [labml_nn/optimizers/radam.py:178-198]().

## Base Classes and Utilities

### GenericAdaptiveOptimizer

This is the base class for all adaptive optimizers in the module. It defines a common structure with template methods that subclasses implement:

- `init_state`: Initialize optimizer state for a parameter
- `step_param`: Implement parameter-specific update logic
- `step`: Template method that orchestrates the optimization process

Sources: [labml_nn/optimizers/\_\_init\_\_.py:70-164]().

### WeightDecay

The `WeightDecay` class implements L2 weight decay with flexible options:

| Mode | Description |
|------|-------------|
| `weight_decouple=True, absolute=True` | Direct parameter decay by factor `(1-weight_decay)` |
| `weight_decouple=True, absolute=False` | Decay by factor `(1-lr*weight_decay)` |
| `weight_decouple=False` | Add `weight_decay * parameter` to gradient |

This separation allows optimizers to handle weight decay consistently across different implementations.

Sources: [labml_nn/optimizers/\_\_init\_\_.py:167-218]().

## Optimizer Implementations

### Adam

Adam (Adaptive Moment Estimation) maintains exponential moving averages of gradients and their squares to adapt the learning rate for each parameter individually.

The update rule for Adam is:

```
m_t = β₁ * m_{t-1} + (1 - β₁) * g_t
v_t = β₂ * v_{t-1} + (1 - β₂) * g_t²
m̂_t = m_t / (1 - β₁ᵗ)
v̂_t = v_t / (1 - β₂ᵗ)
θ_t = θ_{t-1} - α * m̂_t / (√v̂_t + ε)
```

Where:
- `m_t` is the first moment (momentum)
- `v_t` is the second moment (uncentered variance)
- `β₁`, `β₂` are decay rates for the moments
- `α` is the learning rate
- `ε` is a small constant to prevent division by zero

The implementation includes an `optimized_update` flag that optimizes the computation by rearranging terms:

```
θ_t = θ_{t-1} - α * √(1-β₂ᵗ)/(1-β₁ᵗ) * m_t / (√v_t + ε̂)
```

where `ε̂ = ε * (1-β₂ᵗ)`.

Sources: [labml_nn/optimizers/adam.py:1-214]().

### AMSGrad

AMSGrad is a variant of Adam that addresses convergence issues by maintaining the maximum of all past second moments:

```
v̂_t = max(v̂_{t-1}, v_t)
```

This prevents the adaptive learning rates from decreasing too quickly, which can happen with Adam in some scenarios.

AMSGrad implements this by adding a `max_exp_avg_sq` state variable and using `torch.maximum()` to maintain the maximum value.

Sources: [labml_nn/optimizers/amsgrad.py:1-109]().

### RAdam (Rectified Adam)

RAdam addresses the high variance of adaptive learning rates during early training by adding a rectification term:

```
r_t = sqrt(((ρ_t-2)*(ρ_t-4)*ρ_∞)/((ρ_∞-2)*(ρ_∞-4)*ρ_t))
```

where:
- `ρ_∞ = 2/(1-β₂) - 1`
- `ρ_t = ρ_∞ - 2t*β₂ᵗ/(1-β₂ᵗ)`

The rectification term is applied to the Adam update when `ρ_t ≥ 5`. When the rectification term cannot be reliably calculated, RAdam can fall back to SGD with momentum.

Sources: [labml_nn/optimizers/radam.py:1-294]().

### AdaBelief

AdaBelief modifies how adaptive learning rates are calculated by tracking the variance of gradient rather than its square:

```
s_t = β₂ * s_{t-1} + (1 - β₂) * (g_t - m_t)²
```

This helps improve stability and generalization. AdaBelief can also incorporate RAdam's rectification mechanism through the `rectify` flag.

Sources: [labml_nn/optimizers/ada_belief.py:1-160]().

### Noam Optimizer

Noam implements the learning rate schedule from the "Attention Is All You Need" paper, with warmup followed by decay:

```
lr = α * (1/√d_model) * min(1/√t, t/warmup^(3/2))
```

Where:
- `α` is the base learning rate
- `d_model` is the model dimension
- `warmup` is the number of warmup steps
- `t` is the current step

This schedule increases the learning rate linearly for `warmup` steps and then decreases it proportionally to the inverse square root of the step number.

Sources: [labml_nn/optimizers/noam.py:1-89]().

### AdamWarmup

A simpler warmup implementation that linearly increases the learning rate during a warmup period:

```
lr = step*α/warmup  (during warmup)
lr = α              (after warmup)
```

This is useful for stabilizing training in the early stages.

Sources: [labml_nn/optimizers/adam_warmup.py:1-62]().

## Usage Example

The optimizers can be used like standard PyTorch optimizers, as demonstrated in the MNIST example:

```python
# Create model and optimizer
model = Model()
optimizer = Adam(model.parameters(), lr=1.5e-4)

# Training loop
for data, target in data_loader:
    optimizer.zero_grad()
    output = model(data)
    loss = loss_function(output, target)
    loss.backward()
    optimizer.step()
```

The module provides a configurable experiment setup in `mnist_experiment.py` that allows testing different optimizers with minimal code changes.

Sources: [labml_nn/optimizers/mnist_experiment.py:22-137]().

## Parameter Groups and States

### Parameter Groups

PyTorch optimizers support parameter groups, which allow different hyperparameters for different sets of parameters:

```python
optimizer = Adam([
    {'params': model.feature_extractor.parameters()},
    {'params': model.classifier.parameters(), 'lr': 1e-3}
])
```

Parameter groups are particularly useful for transfer learning, where you might want different learning rates for pre-trained and newly added layers.

Sources: [labml_nn/optimizers/\_\_init\_\_.py:34-56]().

### Optimizer States

Optimizers maintain state for each parameter that includes:
- Step count (number of updates)
- First moment (momentum)
- Second moment (squared gradients or variance)
- Additional algorithm-specific states (e.g., maximum of past second moments for AMSGrad)

These states are accessed via `optimizer.state[parameter]` and are automatically initialized on the first use of a parameter.

Sources: [labml_nn/optimizers/\_\_init\_\_.py:58-61]().

## Performance Considerations

A performance comparison between the custom Adam implementation and PyTorch's built-in Adam shows similar performance, with the custom implementation being slightly faster in some scenarios:

```
TorchAdam warmup: 222.59ms
TorchAdam: 1,356.01ms
MyAdam warmup: 119.15ms
MyAdam: 1,192.89ms
```

This indicates that the implementations in this module are not only educational but also efficient for practical use.

Sources: [labml_nn/optimizers/performance_test.py:1-56]().

---

# Page: Normalization Techniques

# Normalization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experiments/mnist.html](docs/experiments/mnist.html)
- [docs/normalization/batch_norm/index.html](docs/normalization/batch_norm/index.html)
- [docs/normalization/batch_norm/readme.html](docs/normalization/batch_norm/readme.html)
- [docs/normalization/layer_norm/index.html](docs/normalization/layer_norm/index.html)
- [docs/normalization/layer_norm/readme.html](docs/normalization/layer_norm/readme.html)
- [labml_nn/normalization/batch_norm/__init__.py](labml_nn/normalization/batch_norm/__init__.py)
- [labml_nn/normalization/layer_norm/__init__.py](labml_nn/normalization/layer_norm/__init__.py)
- [labml_nn/normalization/layer_norm/readme.md](labml_nn/normalization/layer_norm/readme.md)

</details>



This page provides a technical overview of the normalization techniques implemented in the `labml_nn` repository. Normalization layers are essential components in deep neural networks that help stabilize and accelerate training by controlling the distribution of layer inputs. This document covers the implementation details of Batch Normalization and Layer Normalization, their mathematical foundations, and usage patterns.

## Overview of Normalization

Normalization techniques address the problem of internal covariate shift - the phenomenon where the distribution of network activations changes during training as network parameters update. By stabilizing these distributions, normalization layers improve gradient flow and enable faster training with higher learning rates.

Sources: [labml_nn/normalization/batch_norm/__init__.py:14-27](), [labml_nn/normalization/layer_norm/__init__.py:10-34]()

## Batch Normalization

Batch Normalization (BatchNorm) normalizes activations across the batch dimension, ensuring that the input to each layer has a consistent distribution throughout training.

### Theory and Mathematical Foundation

BatchNorm addresses internal covariate shift by normalizing each feature independently to have zero mean and unit variance across a mini-batch. For a given feature, the normalization is computed as:

$$\hat{x}^{(k)} = \frac{x^{(k)} - \mathbb{E}[x^{(k)}]}{\sqrt{Var[x^{(k)}] + \epsilon}}$$

Where:
- $x^{(k)}$ is the $k$-th feature
- $\mathbb{E}[x^{(k)}]$ is the mean of the feature across the batch
- $Var[x^{(k)}]$ is the variance of the feature across the batch
- $\epsilon$ is a small constant for numerical stability

After normalization, the output is scaled and shifted using learnable parameters:

$$y^{(k)} = \gamma^{(k)} \hat{x}^{(k)} + \beta^{(k)}$$

Where:
- $\gamma^{(k)}$ is a scale parameter
- $\beta^{(k)}$ is a shift parameter

These parameters allow the network to recover the original representation if necessary.

Sources: [labml_nn/normalization/batch_norm/__init__.py:29-89]()

### Implementation Details

The `BatchNorm` class implements batch normalization with the following key components:

```python
class BatchNorm(Module):
    def __init__(self, channels, *, eps=1e-5, momentum=0.1, 
                 affine=True, track_running_stats=True):
        # Initialize parameters and buffers
        
    def forward(self, x):
        # Normalize input tensor
```

Key parameters:
- `channels`: Number of features/channels
- `eps`: Small constant for numerical stability
- `momentum`: Parameter for exponential moving average
- `affine`: Whether to use learnable scale and shift parameters
- `track_running_stats`: Whether to track running mean and variance

During training, the mean and variance are calculated from the mini-batch. The implementation also maintains exponential moving averages of mean and variance for inference. The normalization is performed across the batch dimension, and for 4D inputs (like images), also across height and width dimensions.

Sources: [labml_nn/normalization/batch_norm/__init__.py:103-207]()

### Normalization Dimensions in BatchNorm

Depending on the input shape, BatchNorm normalizes across different dimensions:

1. For 4D input (B × C × H × W) - normalizes across batch, height, and width dimensions:
   $$\text{BN}(X) = \gamma \frac{X - \underset{B, H, W}{\mathbb{E}}[X]}{\sqrt{\underset{B, H, W}{Var}[X] + \epsilon}} + \beta$$

2. For 2D input (B × C) - normalizes across batch dimension:
   $$\text{BN}(X) = \gamma \frac{X - \underset{B}{\mathbb{E}}[X]}{\sqrt{\underset{B}{Var}[X] + \epsilon}} + \beta$$

3. For 3D input (B × C × L) - normalizes across batch and sequence length dimensions:
   $$\text{BN}(X) = \gamma \frac{X - \underset{B, L}{\mathbb{E}}[X]}{\sqrt{\underset{B, L}{Var}[X] + \epsilon}} + \beta$$

Sources: [labml_nn/normalization/batch_norm/__init__.py:107-128]()

## Layer Normalization

Layer Normalization (LayerNorm) addresses several limitations of BatchNorm by normalizing across the feature dimension instead of the batch dimension.

### Motivation

BatchNorm has several limitations:
- Requires maintaining running statistics
- Complicated to apply in RNNs
- Performance degrades with small batch sizes
- Computationally expensive in distributed training

Layer Normalization provides a simpler alternative that works across a wider range of settings.

Sources: [labml_nn/normalization/layer_norm/__init__.py:13-29]()

### Implementation Details

The `LayerNorm` class implements layer normalization with the following structure:

```python
class LayerNorm(Module):
    def __init__(self, normalized_shape, *, eps=1e-5, 
                 elementwise_affine=True):
        # Initialize parameters
        
    def forward(self, x):
        # Normalize input tensor
```

Key parameters:
- `normalized_shape`: Shape of the elements (except the batch)
- `eps`: Small constant for numerical stability
- `elementwise_affine`: Whether to use learnable scale and shift parameters

Unlike BatchNorm, LayerNorm calculates mean and variance across the feature dimension for each sample independently. This makes it more suitable for scenarios with small batch sizes or variable sequence lengths, common in NLP tasks.

Sources: [labml_nn/normalization/layer_norm/__init__.py:43-131]()

### Normalization Dimensions in LayerNorm

Depending on the input shape, LayerNorm normalizes across different dimensions:

1. For 2D input (B × C) - normalizes across feature dimension:
   $$\text{LN}(X) = \gamma \frac{X - \underset{C}{\mathbb{E}}[X]}{\sqrt{\underset{C}{Var}[X] + \epsilon}} + \beta$$

2. For 3D input (L × B × C) - normalizes across feature dimension:
   $$\text{LN}(X) = \gamma \frac{X - \underset{C}{\mathbb{E}}[X]}{\sqrt{\underset{C}{Var}[X] + \epsilon}} + \beta$$

3. For 4D input (B × C × H × W) - normalizes across feature, height, and width dimensions:
   $$\text{LN}(X) = \gamma \frac{X - \underset{C, H, W}{\mathbb{E}}[X]}{\sqrt{\underset{C, H, W}{Var}[X] + \epsilon}} + \beta$$

Sources: [labml_nn/normalization/layer_norm/__init__.py:47-69]()

## Comparing Normalization Techniques

### Normalization Dimensions Comparison

The diagram below illustrates the key difference between BatchNorm and LayerNorm in terms of which dimensions they normalize across:

```mermaid
graph TD
    subgraph "BatchNorm vs LayerNorm"
        subgraph "Input Tensor (B × C × H × W)"
            input["Input Tensor"]
        end
        
        subgraph "BatchNorm"
            bn_calc["Calculate Statistics"]
            bn_norm["Normalize across B, H, W dimensions\nfor each feature C"]
            bn_affine["Apply γ and β parameters"]
        end
        
        subgraph "LayerNorm"
            ln_calc["Calculate Statistics"]
            ln_norm["Normalize across C, H, W dimensions\nfor each sample in batch B"]
            ln_affine["Apply γ and β parameters"]
        end
        
        input --> bn_calc
        input --> ln_calc
        bn_calc --> bn_norm
        bn_norm --> bn_affine
        ln_calc --> ln_norm
        ln_norm --> ln_affine
    end
```

Sources: [labml_nn/normalization/batch_norm/__init__.py:107-128](), [labml_nn/normalization/layer_norm/__init__.py:47-69]()

### Implementation Architecture

The diagram below shows the implementation architecture of both normalization techniques:

```mermaid
classDiagram
    class Module {
        <<Abstract>>
    }
    
    class BatchNorm {
        +channels: int
        +eps: float
        +momentum: float
        +affine: bool
        +track_running_stats: bool
        +scale: Parameter
        +shift: Parameter
        +exp_mean: Buffer
        +exp_var: Buffer
        +__init__(channels, eps, momentum, affine, track_running_stats)
        +forward(x: Tensor) Tensor
    }
    
    class LayerNorm {
        +normalized_shape: Size
        +eps: float
        +elementwise_affine: bool
        +gain: Parameter
        +bias: Parameter
        +__init__(normalized_shape, eps, elementwise_affine)
        +forward(x: Tensor) Tensor
    }
    
    Module <|-- BatchNorm
    Module <|-- LayerNorm
```

Sources: [labml_nn/normalization/batch_norm/__init__.py:103-207](), [labml_nn/normalization/layer_norm/__init__.py:43-131]()

## Usage in Neural Networks

Normalization layers are typically placed after linear or convolutional layers and before activation functions. The diagram below illustrates a common pattern:

```mermaid
graph LR
    input["Input"] --> linear["Linear/Conv Layer"]
    linear --> norm["Normalization Layer\n(BatchNorm/LayerNorm)"]
    norm --> act["Activation Function"]
    act --> next["Next Layer..."]
```

### BatchNorm Usage Notes

1. When using BatchNorm after a linear layer, you can omit the bias term in the linear layer since it gets canceled by normalization.
2. During training, the forward pass calculates batch statistics and updates running averages.
3. During inference, the running statistics are used instead of batch statistics.
4. You should call `.train()` or `.eval()` on the model to switch between training and inference modes.

Sources: [labml_nn/normalization/batch_norm/__init__.py:74-90]()

### LayerNorm Usage Notes

1. LayerNorm is particularly useful in NLP tasks and transformer models.
2. It's more stable with small batch sizes compared to BatchNorm.
3. It doesn't require tracking running statistics, making it simpler to implement in certain scenarios.

Sources: [labml_nn/normalization/layer_norm/__init__.py:30-34]()

## Common Applications and Trade-offs

| Normalization | Typical Applications | Advantages | Limitations |
|---------------|---------------------|------------|-------------|
| BatchNorm     | CNNs, Vision tasks  | - Reduces internal covariate shift<br>- Well-established for vision tasks<br>- Makes networks less sensitive to initialization | - Requires running statistics<br>- Less effective with small batches<br>- Complex in distributed settings |
| LayerNorm     | RNNs, Transformers, NLP tasks | - Works well with small batches<br>- Simpler implementation for sequences<br>- No running statistics needed | - May not be optimal for all CNN architectures |

Sources: [labml_nn/normalization/batch_norm/__init__.py:9-94](), [labml_nn/normalization/layer_norm/__init__.py:9-34]()

## Conclusion

Both BatchNorm and LayerNorm are essential techniques for stabilizing neural network training. While BatchNorm normalizes across the batch dimension and has been the dominant choice for vision tasks, LayerNorm normalizes across the feature dimension and has become the standard for NLP tasks, particularly in transformer architectures. Understanding their differences and appropriate use cases is crucial for designing efficient neural networks.

The implementation in this repository provides clear, annotated implementations of both techniques that can be studied to understand their inner workings.

---

# Page: Experiment Configurations

# Experiment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/experiments/mnist.py](labml_nn/experiments/mnist.py)
- [labml_nn/experiments/nlp_autoregression.py](labml_nn/experiments/nlp_autoregression.py)
- [labml_nn/lora/experiment.ipynb](labml_nn/lora/experiment.ipynb)
- [labml_nn/lora/experiment.py](labml_nn/lora/experiment.py)
- [labml_nn/lora/gpt2.py](labml_nn/lora/gpt2.py)
- [labml_nn/optimizers/adam_warmup_cosine_decay.py](labml_nn/optimizers/adam_warmup_cosine_decay.py)
- [labml_nn/rwkv/__init__.py](labml_nn/rwkv/__init__.py)
- [labml_nn/rwkv/configs.py](labml_nn/rwkv/configs.py)
- [labml_nn/rwkv/experiment.py](labml_nn/rwkv/experiment.py)
- [labml_nn/transformers/configs.py](labml_nn/transformers/configs.py)
- [labml_nn/transformers/gpt/__init__.py](labml_nn/transformers/gpt/__init__.py)

</details>



This document explains how experiments are configured and run across different models in the labml_nn repository. The experiment configuration system provides a standardized way to set up, train, validate, and track machine learning experiments across various model architectures from transformers to GANs and reinforcement learning algorithms. For information about the specific optimizers used in these experiments, see [Optimizers](#7.1), and for normalization techniques, see [Normalization Techniques](#7.2).

## Configuration Hierarchy

The experiment configuration system follows a hierarchical structure, where specialized configurations inherit from more general base classes.

```mermaid
flowchart TD
    A["TrainValidConfigs"] --> B["NLPAutoRegressionConfigs"]
    A --> G["MNISTConfigs"]
    B --> C["GPT Configs"]
    B --> D["RWKV Configs"]
    A --> E["Trainer (LoRA)"]
    
    F["BaseConfigs"] --> A
    F --> T["TransformerConfigs"]
    F --> FF["FeedForwardConfigs"]
    
    subgraph "Base Configuration System"
        F
        A
    end
    
    subgraph "Task-Specific Configurations"
        B
        G
    end
    
    subgraph "Model-Specific Configurations"
        C
        D
        E
        T
        FF
    end
```

Sources: [labml_nn/experiments/nlp_autoregression.py:41-92](), [labml_nn/transformers/gpt/__init__.py:87-105](), [labml_nn/lora/experiment.py:26-62](), [labml_nn/transformers/configs.py:144-197](), [labml_nn/experiments/mnist.py:24-41]()

## Base Configuration System

At the core of the experiment framework is the `TrainValidConfigs` class, which handles the basic training and validation loop along with tracking metrics and model outputs.

### TrainValidConfigs

The `TrainValidConfigs` class provides:
- Training and validation loop management
- Epoch and iteration tracking
- Model and optimizer configuration
- Metric tracking and logging
- Model checkpointing

```mermaid
classDiagram
    class TrainValidConfigs {
        +model: Module
        +optimizer: torch.optim.Adam
        +device: torch.device
        +is_save_models: bool
        +init()
        +step(batch, batch_idx)
        +run()
    }
    
    class BatchIndex {
        +idx: int
        +total: int
        +is_last: bool
    }
    
    TrainValidConfigs --> BatchIndex: uses
```

Sources: [labml_nn/experiments/nlp_autoregression.py:41-45](), [labml_nn/experiments/mnist.py:24-63]()

## Task-Specific Configurations

The base configuration system is extended to handle specific types of tasks, such as NLP autoregression or image classification.

### NLPAutoRegressionConfigs

This class extends `TrainValidConfigs` for autoregressive NLP tasks:

```mermaid
classDiagram
    class NLPAutoRegressionConfigs {
        +text: TextDataset
        +batch_size: int
        +seq_len: int
        +n_tokens: int
        +tokenizer: Callable
        +prompt: str
        +prompt_separator: str
        +loss_func: Module
        +accuracy: Accuracy
        +d_model: int
        +grad_norm_clip: float
        +train_loader: DataLoader
        +valid_loader: DataLoader
        +step(batch, batch_idx)
        +sample()
    }
    
    NLPAutoRegressionConfigs --> CrossEntropyLoss: uses
    NLPAutoRegressionConfigs --> Accuracy: tracks
```

Key features of `NLPAutoRegressionConfigs`:
- Text dataset handling
- Tokenization configuration
- Sequence length and batch size management
- Training and validation data loaders
- Loss and accuracy tracking
- Sample generation during training

Sources: [labml_nn/experiments/nlp_autoregression.py:41-198]()

### MNISTConfigs

Similar to `NLPAutoRegressionConfigs`, the `MNISTConfigs` class extends `TrainValidConfigs` for image classification tasks using the MNIST dataset.

Sources: [labml_nn/experiments/mnist.py:24-106]()

## Model-Specific Configurations

Different models have their own configuration classes that inherit from the task-specific configurations and add model-specific parameters.

### Transformer Configurations

The `TransformerConfigs` class provides a comprehensive configuration system for transformer models:

```mermaid
classDiagram
    class TransformerConfigs {
        +n_heads: int
        +d_model: int
        +n_layers: int
        +dropout: float
        +n_src_vocab: int
        +n_tgt_vocab: int
        +encoder_attn: MultiHeadAttention
        +decoder_attn: MultiHeadAttention
        +decoder_mem_attn: MultiHeadAttention
        +ffn: FeedForwardConfigs
        +encoder_layer: TransformerLayer
        +decoder_layer: TransformerLayer
        +encoder: Encoder
        +decoder: Decoder
        +src_embed: Module
        +tgt_embed: Module
        +generator: Generator
        +encoder_decoder: EncoderDecoder
    }
    
    class FeedForwardConfigs {
        +ffn: FeedForward
        +d_model: int
        +d_ff: int
        +dropout: float
        +activation: nn.Module
        +is_gated: bool
    }
    
    TransformerConfigs --> FeedForwardConfigs: contains
```

Sources: [labml_nn/transformers/configs.py:144-326]()

### GPT Configurations

The GPT model extends `NLPAutoRegressionConfigs` with transformer-specific configurations:

```python
class Configs(NLPAutoRegressionConfigs):
    model: GPT
    transformer: TransformerConfigs
    weight_decay: float = 0.1
    warmup_steps: int = 128 * 128 * 20
    optimizer = 'transformer_optimizer'
```

Sources: [labml_nn/transformers/gpt/__init__.py:87-105]()

### LoRA Fine-tuning Configurations

The `Trainer` class in the LoRA module configures experiments for fine-tuning pre-trained models with LoRA:

```python
class Trainer(BaseConfigs):
    device: torch.device
    layer_norm_epsilon: float = 1e-05
    d_model: int = 768
    n_layers: int = 12
    n_heads: int = 12
    n_positions: int = 1024
    vocab_size: int = 50257
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 1e-4
    context_len: int = 512
    lora_r: int = 32
    text: TensorDataset = "tiny_shakespeare"
    tokenizer = AutoTokenizer.from_pretrained("gpt2")
    model: GPTModel
    optimizer: torch.optim.Adam
    loss_func = torch.nn.CrossEntropyLoss()
    data_loader: DataLoader
```

Sources: [labml_nn/lora/experiment.py:26-62]()

## Experiment Configuration Components

Let's examine the key components that make up experiment configurations.

### Model Configuration

Models are configured through dedicated configuration classes or directly within experiment configurations:

```mermaid
flowchart TD
    A["Model Configuration"] --> B["Architecture Parameters"]
    A --> C["Weight Initialization"]
    A --> D["Device Placement"]
    
    B --> B1["d_model: Embedding Size"]
    B --> B2["n_layers: Number of Layers"]
    B --> B3["n_heads: Number of Attention Heads"]
    
    C --> C1["Custom Initialization Functions"]
    C --> C2["Pre-trained Weight Loading"]
    
    D --> D1["CPU/GPU Configuration"]
    D --> D2["Multi-GPU Support"]
```

Sources: [labml_nn/transformers/gpt/__init__.py:146-158](), [labml_nn/lora/experiment.py:119-135]()

### Optimizer Configuration

Optimizers are configured through the `OptimizerConfigs` class or custom optimizer options:

```python
# GPT custom optimizer with weight decay
@option(NLPAutoRegressionConfigs.optimizer)
def transformer_optimizer(c: NLPAutoRegressionConfigs):
    # Apply weight decay only to linear layer weights
    decay = set()
    for mn, m in c.model.named_modules():
        for pn, p in m.named_parameters():
            fpn = f'{mn}.{pn}' if mn else pn
            if fpn.endswith('weight') and isinstance(m, nn.Linear):
                decay.add(fpn)
    # ...
```

Sources: [labml_nn/transformers/gpt/__init__.py:161-218](), [labml_nn/experiments/nlp_autoregression.py:201-212]()

### Dataset Configuration

Datasets are configured using various options, with data loaders specifically tailored to the task:

```mermaid
flowchart TD
    A["Dataset Configuration"] --> B["Data Source"]
    A --> C["Data Loaders"]
    A --> D["Tokenization"]
    
    B --> B1["TextFileDataset"]
    B --> B2["MNIST"]
    B --> B3["Custom Datasets"]
    
    C --> C1["Sequential Loaders"]
    C --> C2["Shuffled Loaders"]
    C --> C3["Batch Size"]
    
    D --> D1["Character Tokenizer"]
    D --> D2["Basic English Tokenizer"]
    D --> D3["HuggingFace Tokenizers"]
```

Sources: [labml_nn/experiments/nlp_autoregression.py:257-337](), [labml_nn/lora/experiment.py:172-189]()

## Experiment Execution Flow

The experiment execution follows a standardized process across different model architectures.

```mermaid
sequenceDiagram
    participant U as User
    participant E as Experiment
    participant C as Configs
    participant M as Model
    participant T as Trainer
    participant Tr as Tracker
    
    U->>E: create(name="experiment_name")
    U->>C: create configuration object
    U->>E: configs(conf, overrides)
    U->>E: add_pytorch_models({'model': conf.model})
    U->>E: start()
    E->>C: run()
    
    loop For each epoch
        C->>T: train mode
        loop For train batches
            T->>M: forward(batch)
            M-->>T: outputs
            T->>M: backward()
            T->>Tr: track metrics
        end
        
        C->>T: eval mode
        loop For validation batches
            T->>M: forward(batch)
            M-->>T: outputs
            T->>Tr: track metrics
        end
        
        C->>T: sample()
        T->>M: generate sample
        T->>Tr: log sample
        
        C->>E: save checkpoint
    end
```

Sources: [labml_nn/transformers/gpt/__init__.py:221-265](), [labml_nn/lora/experiment.py:143-169](), [labml_nn/experiments/nlp_autoregression.py:104-172]()

## Configuration Lifecycle

The typical lifecycle of experiment configurations includes:

1. **Creation**: Create a configuration object for a specific model
2. **Initialization**: Set default values for configuration parameters
3. **Customization**: Override default values with specific experiment settings
4. **Validation**: Ensure all required parameters are set and valid
5. **Execution**: Run the experiment with the configured settings
6. **Tracking**: Monitor and log metrics during execution
7. **Checkpointing**: Save model state periodically

### Example: Configuring a GPT Experiment

```python
# Create experiment
experiment.create(name="gpt")
# Create configs
conf = Configs()
# Override configurations
experiment.configs(conf, {
    'tokenizer': 'character',
    'prompt_separator': '',
    'prompt': 'It is ',
    'text': 'tiny_shakespeare',
    'seq_len': 128,
    'epochs': 32,
    'batch_size': 128,
    'inner_iterations': 10,
    'transformer.d_model': 512,
    'transformer.ffn.d_ff': 2048,
    'transformer.n_heads': 8,
    'transformer.n_layers': 6
})
# Set models for saving and loading
experiment.add_pytorch_models({'model': conf.model})
# Start the experiment
with experiment.start():
    # Run training
    conf.run()
```

Sources: [labml_nn/transformers/gpt/__init__.py:221-265]()

### Example: Configuring a LoRA Fine-tuning Experiment

```python
experiment.create(name="lora_gpt2")
trainer = Trainer()
experiment.configs(trainer)
trainer.initialize()
with experiment.start():
    trainer.run()
```

Sources: [labml_nn/lora/experiment.ipynb:18-62]()

## Configuration Options System

The configuration system uses a decorator-based approach to define options for configuration parameters:

```mermaid
flowchart TD
    A["@option Decorator"] --> B["Configuration Class Property"]
    A --> C["Option Function"]
    
    C --> D["Creates/Returns Configuration Object"]
    
    E["aggregate"] --> F["Multiple Configuration Settings"]
```

For example, to define the optimizer for `NLPAutoRegressionConfigs`:

```python
@option(NLPAutoRegressionConfigs.optimizer)
def _optimizer(c: NLPAutoRegressionConfigs):
    optimizer = OptimizerConfigs()
    optimizer.parameters = c.model.parameters()
    optimizer.optimizer = 'Adam'
    optimizer.d_model = c.d_model
    return optimizer
```

Sources: [labml_nn/experiments/nlp_autoregression.py:201-212](), [labml_nn/transformers/configs.py:52-60]()

## Tracking and Metrics

The experiment configurations system integrates with a tracking system to monitor and log metrics during training and validation:

```python
# Set tracker configurations
tracker.set_scalar("accuracy.*", True)
tracker.set_scalar("loss.*", True)
tracker.set_text("sampled", False)
# Add a hook to log module outputs
hook_model_outputs(self.mode, self.model, 'model')
```

Key metrics tracked include:
- Loss values
- Accuracy measurements
- Model parameters and gradients
- Model activations
- Generated samples

Sources: [labml_nn/experiments/nlp_autoregression.py:104-111](), [labml_nn/experiments/mnist.py:49-62]()

## Summary

The experiment configurations system in labml_nn provides a flexible and extensible framework for setting up and running machine learning experiments across different models and tasks. It offers:

1. **Hierarchical Configuration**: Base configurations that can be extended for specific tasks and models
2. **Standardized Interface**: Consistent approach to defining and using configurations
3. **Component Modularity**: Easy swapping of optimizers, models, datasets, etc.
4. **Metric Tracking**: Built-in tracking of training progress and results
5. **Experiment Lifecycle Management**: From initialization to checkpointing

This system enables researchers and practitioners to efficiently experiment with various deep learning architectures and techniques while maintaining a consistent interface and code structure.

---

# Page: Other Models

# Other Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



This page provides an overview of diverse neural network architectures implemented in the repository that don't fit into the major categories of transformers, GANs, diffusion models, recurrent networks, or fine-tuning techniques. These implementations demonstrate specialized architectural approaches that address specific challenges in deep learning.

## 1. Sketch RNN

Sketch RNN is a sequence-to-sequence variational autoencoder designed to generate stroke-based drawings. It learns to reconstruct and generate sketches by predicting a series of strokes.

### Architecture

```mermaid
flowchart TD
    subgraph "Sketch RNN Architecture"
        Input["Input Strokes Sequence 
        (Δx, Δy, p1, p2, p3)"] --> Encoder
        
        subgraph "EncoderRNN"
            Encoder["Bidirectional LSTM"] --> |"h"| MuSigma["mu_head & sigma_head"]
            MuSigma --> |"μ, σ"| ZSampling["z = μ + σ⋅N(0,I)"]
        end
        
        ZSampling --> |"z"| Decoder
        
        subgraph "DecoderRNN"
            Decoder["LSTM"] --> |"outputs"| MixtureHeads["Mixture & q_head"]
            MixtureHeads --> |"(π, μx, μy, σx, σy, ρxy), q"| Output["Predicted strokes
            & halting probabilities"]
        end
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:197-238](), [labml_nn/sketch_rnn/__init__.py:241-309]()

### Key Components

1. **Encoder**: A bidirectional LSTM that encodes the input sketch sequence into a latent vector z.
2. **Decoder**: An LSTM that generates parameters for a mixture of bivariate Gaussians at each step.
3. **Bivariate Gaussian Mixture**: Models the distribution of the next stroke's coordinates.

The model generates sketches by sampling from these distributions:

```mermaid
flowchart LR
    subgraph "Generation Process"
        z["Latent Vector z"] --> DecoderState["Initial Decoder State"]
        DecoderState --> Loop["For each timestep"]
        
        Loop --> |"Decode"| Params["Mixture Parameters
        π, μx, μy, σx, σy, ρxy"]
        
        Params --> |"Sample"| Stroke["Next Stroke
        (Δx, Δy, p1, p2, p3)"]
        
        Stroke --> |"Update"| DecoderState
        Stroke --> |"Accumulate"| Drawing["Final Drawing"]
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:363-455]()

### Implementation Details

SketchRNN processes stroke data where each stroke is a 5-dimensional vector:
- (Δx, Δy): The displacement along x and y axes
- (p₁, p₂, p₃): Pen state indicators (pen down, pen up, end of sketch)

The model uses a custom loss function combining:
- Reconstruction loss for strokes and pen states
- KL divergence to regularize the latent space

```python
# Loss functions
loss_stroke = -torch.mean(mask * torch.log(1e-5 + probs))
loss_pen = -torch.mean(target[:, :, 2:] * q_logits)
loss_R = loss_stroke + loss_pen
loss_KL = -0.5 * torch.mean(1 + sigma_hat - mu ** 2 - torch.exp(sigma_hat))
```

Sources: [labml_nn/sketch_rnn/__init__.py:312-360]()

## 2. Capsule Networks

Capsule Networks are neural networks that model hierarchical relationships by grouping neurons into capsules that represent entities and their properties.

### Theory and Motivation

Traditional CNNs suffer from limitations in understanding spatial hierarchies. Capsule Networks address this by:
1. Representing entities as vectors (capsules)
2. Using dynamic routing to establish part-whole relationships
3. Preserving more spatial information than pooling operations

### Architecture Components

```mermaid
flowchart TD
    subgraph "Capsule Network Core Components"
        Input["Input Tensor"] --> Conv["Convolutional Layers"]
        Conv --> PrimaryCaps["Primary Capsules
        (Initial feature detection)"]
        PrimaryCaps --> |"Dynamic Routing"| DigiCaps["Digit Capsules
        (Classification capsules)"]
        DigiCaps --> |"Length"| Output["Class Probabilities"]
        DigiCaps --> |"Masked"| Decoder["Reconstruction Decoder"]
        Decoder --> Reconstruction["Reconstructed Input"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:39-135](), [labml_nn/capsule_networks/mnist.py:29-97]()

### Key Components

1. **Squash Function**: Non-linear activation that normalizes vectors while preserving direction
   ```python
   # Squash function: shrink vectors with small magnitudes to near 0
   # and vectors with large magnitudes to unit vectors
   return (s2 / (1 + s2)) * (s / torch.sqrt(s2 + self.epsilon))
   ```

2. **Router**: Implements dynamic routing algorithm
   ```python
   # Dynamic routing iteratively refines agreement between
   # lower and higher level capsules
   for i in range(self.iterations):
       c = self.softmax(b)  # coupling coefficients
       s = torch.einsum('bij,bijm->bjm', c, u_hat)  # weighted sum
       v = self.squash(s)  # squash function to get output vector
       a = torch.einsum('bjm,bijm->bij', v, u_hat)  # agreement
       b = b + a  # update logits
   ```

3. **MarginLoss**: Loss function for class existence
   ```python
   # Loss function for class existence with margin
   loss = labels * F.relu(self.m_positive - v_norm) + \
          self.lambda_ * (1.0 - labels) * F.relu(v_norm - self.m_negative)
   ```

### MNIST Capsule Network

The implementation includes a complete model for MNIST classification using Capsule Networks:

```mermaid
flowchart TD
    subgraph "MNIST CapsNet Implementation"
        Input["Input: 28×28 Image"] --> Conv1["Conv Layer (256 filters)"]
        Conv1 --> Conv2["PrimaryCapsules (32×8 capsules)"]
        Conv2 --> Router["Dynamic Routing"]
        Router --> DigitCaps["Digit Capsules (10×16 vectors)"]
        DigitCaps --> |"Vector Length"| Output["Classification Output"]
        DigitCaps --> |"Mask"| Decoder["Reconstruction Decoder
        (3 fully connected layers)"]
        Decoder --> Recon["Reconstructed Image"]
    end
```

Sources: [labml_nn/capsule_networks/mnist.py:29-97]()

## 3. Graph Attention Networks

Graph Attention Networks (GAT) are designed to work with graph-structured data, using attention mechanisms to aggregate information from neighboring nodes.

### Architecture and Variants

The repository implements two variants:
1. **GAT**: Original Graph Attention Network
2. **GATv2**: Enhanced version fixing the "static attention" problem

```mermaid
flowchart TD
    subgraph "Graph Attention Networks"
        Input["Input Node Features
        h = {h₁, h₂, ..., hₙ}"] --> |"Linear Transform"| Transformed["Transformed Features
        g = {g₁, g₂, ..., gₙ}"]
        
        Transformed --> Attention["Attention Mechanism"]
        AdjMat["Adjacency Matrix"] --> Attention
        
        Attention --> |"Masked Attention Scores"| AttnCoef["Attention Coefficients
        α = softmax(e)"]
        
        AttnCoef --> |"Weighted Aggregation"| Output["Output Node Features
        h' = {h'₁, h'₂, ..., h'ₙ}"]
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:34-198](), [labml_nn/graphs/gatv2/__init__.py:63-237]()

### Attention Mechanisms

#### GAT vs GATv2

The key difference between GAT and GATv2 is how they compute attention:

| Model | Attention Mechanism | Characteristic |
|-------|---------------------|----------------|
| GAT   | eᵢⱼ = LeakyReLU(aᵀ[Whᵢ ‖ Whⱼ]) | Static attention ranking for all queries |
| GATv2 | eᵢⱼ = aᵀLeakyReLU(W[hᵢ ‖ hⱼ]) | Dynamic attention ranking |

```mermaid
flowchart LR
    subgraph "Attention Mechanisms Comparison"
        direction TB
        
        subgraph "GAT"
            GATh1["Node Features"] --> GATt["Linear Transform"]
            GATt --> GATc["Concatenate Pairs"] 
            GATc --> GATa["LeakyReLU"]
            GATa --> GATw["aᵀ(activation)"]
            GATw --> GATm["Masked Attention"]
        end
        
        subgraph "GATv2"
            Gh1["Node Features"] --> Gt["Linear Transform"]
            Gt --> Gc["Concatenate Pairs"]
            Gc --> Ga["LeakyReLU"]
            Ga --> Gw["aᵀ(activation)"]
            Gw --> Gm["Masked Attention"]
        end
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:86-179](), [labml_nn/graphs/gatv2/__init__.py:122-221]()

### Implementation for Node Classification

Both implementations include models for node classification on the Cora citation network dataset:

```mermaid
flowchart LR
    subgraph "GAT/GATv2 for Node Classification"
        Input["Node Features"] --> |"Dropout"| Layer1["GAT/GATv2 Layer
        (Multi-head, Concatenated)"]
        
        Layer1 --> |"Activation (ELU)"| Dropout["Dropout"]
        
        Dropout --> Layer2["GAT/GATv2 Layer
        (Single-head, Averaged)"]
        
        Layer2 --> Output["Class Logits"]
    end
```

Sources: [labml_nn/graphs/gat/experiment.py:109-150](), [labml_nn/graphs/gatv2/experiment.py:21-66]()

## 4. HyperNetworks

HyperNetworks are neural networks that generate weights for another network (target network). They provide a way to create dynamic network architectures where parameters are context-dependent.

### Architecture

```mermaid
flowchart TD
    subgraph "HyperLSTM Architecture"
        Input["Input x"] --> LSTM["Main LSTM Cell"]
        
        Input --> HyperNet["HyperNetwork
        (weight generator)"]
        
        HyperNet --> |"Generated Weights"| LSTM
        
        LSTM --> Output["Output & Next State"]
    end
```

Sources: [labml_nn/hypernetworks/experiment.py:13-30]()

### Key Components

1. **HyperNetwork**: A smaller network that generates parameters for the main network
2. **Target Network**: The network that uses the generated weights (LSTM in this implementation)

The implementation uses a `HyperLSTM` as an autoregressive model for next token prediction:

```python
# Auto-regressive model with HyperLSTM
x = self.src_embed(x)
res, state = self.lstm(x)  # lstm is a HyperLSTM
return self.generator(res), state
```

While the full hypernetwork implementation is not shown in the provided files, the experiment demonstrates how to use a `HyperLSTM` for language modeling on the Tiny Shakespeare dataset.

Sources: [labml_nn/hypernetworks/experiment.py:13-30]()

## 5. PonderNet

PonderNet is an adaptive computation model that dynamically decides how many computational steps to apply based on the input.

### Concept and Implementation

```mermaid
flowchart TD
    subgraph "PonderNet Architecture"
        Input["Input x"] --> State1["Initial State h₁"]
        
        State1 --> Step1["Step Function s(x, h₁)"]
        Step1 --> |"Prediction ŷ₁"| Out1["Prediction"]
        Step1 --> |"Halting λ₁"| Halt1{"Halt?"}
        Step1 --> |"Next State h₂"| State2["State h₂"]
        
        Halt1 -->|"Yes"| End["End Computation"]
        Halt1 -->|"No"| State2
        
        State2 --> Step2["Step Function s(x, h₂)"]
        Step2 --> |"..."| Continue["..."]
    end
```

Sources: [labml_nn/adaptive_computation/ponder_net/__init__.py:71-177]()

### Key Elements

1. **Step Function**: Produces a prediction, next state, and halting probability at each step
   ```python
   # Step function in PonderNet
   h = self.gru(x, h)  # Update state
   lambda_n = self.lambda_prob(self.lambda_layer(h))[:, 0]  # Halting probability
   y_n = self.output_layer(h)[:, 0]  # Prediction
   ```

2. **Halting Mechanism**: Computes probability of stopping at each step
   ```python
   # Halting probability at step n
   p_n = un_halted_prob * lambda_n
   un_halted_prob = un_halted_prob * (1 - lambda_n)
   ```

3. **Loss Functions**:
   - Reconstruction Loss: Weighted sum of losses at each step
   - Regularization Loss: KL divergence between halting distribution and a target geometric distribution

Sources: [labml_nn/adaptive_computation/ponder_net/__init__.py:180-268]()

PonderNet is implemented for the Parity Task, where the model learns to count the number of 1s in a binary sequence and determine if it's odd or even.

## Summary

These diverse model architectures demonstrate specialized approaches to various deep learning challenges:

| Model | Purpose | Key Innovation |
|-------|---------|----------------|
| SketchRNN | Sketch generation | Seq2seq VAE with mixture density network |
| Capsule Networks | Object recognition | Vector-based capsules with dynamic routing |
| GAT/GATv2 | Graph node classification | Self-attention for graphs |
| HyperNetworks | Dynamic weight generation | Network that generates weights for another network |
| PonderNet | Adaptive computation | Dynamic number of computational steps |

Each model represents a unique approach to neural network design, addressing specific limitations of traditional architectures or tackling specialized tasks.

---

# Page: Graph Attention Networks

# Graph Attention Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)

</details>



## Purpose and Scope

This document provides a technical overview of Graph Attention Networks (GAT) and Graph Attention Networks v2 (GATv2) implementations in the labml_nn library. It covers the architectural details, attention mechanisms, and implementation specifics of both models. We focus on how these networks process graph-structured data by leveraging attention mechanisms to weigh neighbor nodes' features adaptively.

Sources: [labml_nn/graphs/gat/__init__.py:8-26](), [labml_nn/graphs/gatv2/__init__.py:7-15]()

## Introduction to Graph Attention Networks

Graph Attention Networks (GAT) are neural networks designed to work with graph-structured data. Unlike standard neural networks that work with grid-like data (images) or sequence data (text), GATs operate on graphs where nodes are connected through edges. The key innovation of GATs is the attention mechanism that allows each node to focus on different neighboring nodes with varying importance when updating its features.

In this implementation, each GAT consists of multiple Graph Attention Layers stacked together. The first implementation follows the original paper "Graph Attention Networks" by Veličković et al., while the GATv2 implementation addresses limitations in the original model based on the paper "How Attentive are Graph Attention Networks?" by Brody et al.

**Graph Attention Network Architecture**

```mermaid
flowchart TD
    subgraph "Graph Data"
        A["Input Graph"] --> B["Node Features h"]
        A --> C["Adjacency Matrix adj_mat"]
    end
    
    subgraph "GAT Network"
        D["GraphAttentionLayer 1"] --> E["Activation (ELU)"]
        E --> F["GraphAttentionLayer 2"]
    end
    
    B --> D
    C --> D
    C --> F
    F --> G["Output Node Classifications"]
    
    subgraph "GraphAttentionLayer"
        H["Linear Transformation"] --> I["Attention Scores"]
        I --> J["Masked & Normalized Attention"]
        J --> K["Weighted Feature Aggregation"]
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:34-198](), [labml_nn/graphs/gat/experiment.py:109-150]()

## Attention Mechanism Details

### GAT Attention

The original GAT computes attention as follows:

1. First, node features are transformed through a linear layer:
   ```
   g = W·h
   ```

2. For each pair of connected nodes i and j, compute attention score:
   ```
   e_ij = LeakyReLU(a^T [g_i || g_j])
   ```
   where `||` denotes concatenation and `a` is a learnable weight vector.

3. The attention scores are masked using the adjacency matrix (setting scores to -∞ for non-connected nodes).

4. The scores are normalized using softmax to get attention coefficients:
   ```
   α_ij = softmax_j(e_ij)
   ```

5. The output features for each node are computed as a weighted sum of neighbor features:
   ```
   h'_i = ∑_j α_ij·g_j
   ```

This is implemented in the `GraphAttentionLayer.forward` method.

```mermaid
flowchart LR
    A["Input Features h"] --> B["Linear Transform: g = W·h"]
    C["Adjacency Matrix"] --> D["Mask Attention"]
    
    B --> E["Compute e_ij = LeakyReLU(a^T[g_i || g_j])"]
    E --> D
    D --> F["Normalize: α_ij = softmax(e_ij)"]
    F --> G["Aggregate: h'_i = ∑_j α_ij·g_j"]
    G --> H["Output Features h'"]
```

Sources: [labml_nn/graphs/gat/__init__.py:86-198]()

### GATv2 Attention

GATv2 addresses a limitation in the original GAT by allowing for dynamic attention. The key difference is in how attention scores are computed:

```
GAT:   e_ij = LeakyReLU(a^T [W·h_i || W·h_j])
GATv2: e_ij = a^T·LeakyReLU(W_l·h_i + W_r·h_j)
```

This seemingly small change enables GATv2 to have different attention rankings for different query nodes, while GAT always assigns the same ranking regardless of the query node.

```mermaid
flowchart LR
    A["Input Features h"] --> B["Linear Transforms: g_l = W_l·h, g_r = W_r·h"]
    C["Adjacency Matrix"] --> D["Mask Attention"]
    
    B --> E["Compute e_ij = a^T·LeakyReLU(g_l_i + g_r_j)"]
    E --> D
    D --> F["Normalize: α_ij = softmax(e_ij)"]
    F --> G["Aggregate: h'_i = ∑_j α_ij·g_r_j"]
    G --> H["Output Features h'"]
```

Sources: [labml_nn/graphs/gatv2/__init__.py:63-237]()

## Multi-Head Attention

Both GAT and GATv2 use multi-head attention to stabilize the learning process. In a multi-head setup:

1. Multiple independent attention mechanisms (heads) are computed in parallel.
2. The outputs of these heads are either concatenated (in intermediate layers) or averaged (in the final layer).

The implementation supports both strategies through the `is_concat` parameter:
- When `is_concat=True`, the outputs of heads are concatenated: h'_i = ||_{k=1}^K h'_i^k
- When `is_concat=False`, the outputs of heads are averaged: h'_i = (1/K) ∑_{k=1}^K h'_i^k

```mermaid
flowchart TD
    A["Input Features h"] --> B["Head 1"]
    A --> C["Head 2"]
    A --> D["..."]
    A --> E["Head K"]
    
    B --> F["Output Features h'_1"]
    C --> G["Output Features h'_2"]
    D --> H["..."]
    E --> I["Output Features h'_K"]
    
    subgraph "First Layer (is_concat=True)"
        F --> J["Concatenate"]
        G --> J
        H --> J
        I --> J
        J --> K["h'_i = ||_{k=1}^K h'_i^k"]
    end
    
    subgraph "Final Layer (is_concat=False)"
        F --> L["Average"]
        G --> L
        H --> L
        I --> L
        L --> M["h'_i = (1/K) ∑_{k=1}^K h'_i^k"]
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:62-72](), [labml_nn/graphs/gat/__init__.py:191-198](), [labml_nn/graphs/gatv2/__init__.py:92-103](), [labml_nn/graphs/gatv2/__init__.py:230-237]()

## Implementation Details

### Core Components

The implementation consists of the following key components:

1. **GraphAttentionLayer**: The basic building block of GAT
2. **GraphAttentionV2Layer**: The improved version in GATv2
3. **GAT**: A two-layer GAT model
4. **GATv2**: A two-layer GATv2 model

#### Component Relationships

```mermaid
classDiagram
    class Module {
        <<abstract>>
    }
    
    class GraphAttentionLayer {
        +in_features: int
        +out_features: int
        +n_heads: int
        +is_concat: bool
        +n_hidden: int
        +linear: Linear
        +attn: Linear
        +activation: LeakyReLU
        +softmax: Softmax
        +dropout: Dropout
        +forward(h, adj_mat)
    }
    
    class GraphAttentionV2Layer {
        +in_features: int
        +out_features: int
        +n_heads: int
        +is_concat: bool
        +n_hidden: int
        +linear_l: Linear
        +linear_r: Linear
        +attn: Linear
        +activation: LeakyReLU
        +softmax: Softmax
        +dropout: Dropout
        +forward(h, adj_mat)
    }
    
    class GAT {
        +layer1: GraphAttentionLayer
        +activation: ELU
        +output: GraphAttentionLayer
        +dropout: Dropout
        +forward(x, adj_mat)
    }
    
    class GATv2 {
        +layer1: GraphAttentionV2Layer
        +activation: ELU
        +output: GraphAttentionV2Layer
        +dropout: Dropout
        +forward(x, adj_mat)
    }
    
    Module <|-- GraphAttentionLayer
    Module <|-- GraphAttentionV2Layer
    Module <|-- GAT
    Module <|-- GATv2
    
    GAT o-- GraphAttentionLayer
    GATv2 o-- GraphAttentionV2Layer
```

Sources: [labml_nn/graphs/gat/__init__.py:34-198](), [labml_nn/graphs/gatv2/__init__.py:63-237](), [labml_nn/graphs/gat/experiment.py:109-150](), [labml_nn/graphs/gatv2/experiment.py:21-66]()

### GAT and GATv2 Class Structure

Both the GAT and GATv2 classes follow a similar structure - they're composed of:

1. An input attention layer (`layer1`) that uses concatenation of multiple heads
2. An activation function (ELU)
3. An output attention layer (`output`) that averages multiple heads
4. Dropout regularization applied before each layer

The main difference is that GAT uses `GraphAttentionLayer` while GATv2 uses `GraphAttentionV2Layer`.

Here's a table comparing the two:

| Feature | GAT | GATv2 |
|---------|-----|-------|
| Base attention layer | GraphAttentionLayer | GraphAttentionV2Layer |
| Attention mechanism | LeakyReLU(a^T [W·h_i \|\| W·h_j]) | a^T·LeakyReLU(W_l·h_i + W_r·h_j) |
| Weight sharing | N/A | Optional through share_weights parameter |
| Activation | ELU | ELU |
| Dropout | Yes | Yes |

Sources: [labml_nn/graphs/gat/experiment.py:109-150](), [labml_nn/graphs/gatv2/experiment.py:21-66]()

## Training on the Cora Dataset

The implementation includes code to train both GAT and GATv2 on the Cora dataset, a standard benchmark for graph learning tasks:

1. **Dataset**: Cora consists of 2708 scientific publications (nodes) with 5429 citations (edges). Each paper has a 1433-dimensional feature vector representing word occurrences and belongs to one of 7 classes.

2. **Training Process**: 
   - The dataset is split into training (500 nodes) and validation sets
   - Full batch gradient descent is used (all nodes are processed at once)
   - Adam optimizer with weight decay is used
   - Cross-entropy loss for node classification

3. **Configuration**: The experiment uses the following hyperparameters:
   - Learning rate: 5e-3
   - Weight decay: 5e-4
   - Dropout rate: 0.6 (GAT) or 0.7 (GATv2)
   - Number of hidden units: 64
   - Number of attention heads: 8

```mermaid
flowchart TD
    A["Load Cora Dataset"] --> B["Preprocess Data"]
    B --> C["Split into Train/Validation"]
    C --> D["Initialize Model"]
    
    D --> E["Training Loop"]
    E --> F["Forward Pass"]
    F --> G["Calculate Loss"]
    G --> H["Backward Pass"]
    H --> I["Update Weights"]
    
    I --> J{{"More Epochs?"}}
    J -->|"Yes"| E
    J -->|"No"| K["Final Evaluation"]
    
    subgraph "Each Epoch"
        E
        F
        G
        H
        I
    end
```

Sources: [labml_nn/graphs/gat/experiment.py:195-254](), [labml_nn/graphs/gatv2/experiment.py:91-109]()

## Performance and Static vs. Dynamic Attention

A key insight from the GATv2 paper is the identification of the "static attention" problem in GAT. In the original GAT:

- For any query node, the ranking of keys (neighboring nodes) is determined only by the key nodes themselves
- This means the attention mechanism can't learn to prioritize different neighbors based on the query node
- GATv2 fixes this by changing the order of operations in the attention mechanism

This limitation becomes apparent on tasks like dictionary lookup, where GAT fails but GATv2 succeeds. In more standard benchmarks like Cora, the performance difference is less dramatic, but GATv2 generally performs better.

Sources: [labml_nn/graphs/gatv2/__init__.py:16-54]()

## Usage Example

To use the GAT or GATv2 models on your own graph data, you need:

1. Node features: A tensor of shape `[n_nodes, in_features]`
2. Adjacency matrix: A boolean tensor of shape `[n_nodes, n_nodes]` or `[n_nodes, n_nodes, 1]`

The models can then be used as follows:

```python
# For GAT
model = GAT(in_features, n_hidden, n_classes, n_heads, dropout)

# For GATv2
model = GATv2(in_features, n_hidden, n_classes, n_heads, dropout, share_weights)

# Forward pass
logits = model(node_features, adjacency_matrix)
```

The output `logits` can be used for node classification or other downstream tasks.

Sources: [labml_nn/graphs/gat/experiment.py:135-150](), [labml_nn/graphs/gatv2/experiment.py:51-66]()

---

# Page: Capsule Networks

# Capsule Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



This document provides an annotated implementation of Capsule Networks (CapsNet) based on the paper "Dynamic Routing Between Capsules" by Hinton et al. Capsule networks represent an architectural approach to deep learning that aims to address some fundamental limitations of convolutional neural networks, particularly in preserving spatial hierarchies and viewpoint invariant representations.

The implementation includes the core CapsNet components, the dynamic routing algorithm, and a practical application for MNIST digit classification. For other vision model implementations in this repository, see [SketchRNN](#4.3).

## 1. Core Concepts of Capsule Networks

Traditional neural networks use scalar outputs from neurons, but capsule networks use vectors. Each capsule outputs a vector where:
- The **length** of the vector represents the probability that an entity exists
- The **orientation** of the vector encodes the instantiation parameters of the entity

This approach enables capsule networks to better preserve spatial relationships between features and achieve more robust viewpoint invariance than traditional CNNs.

```mermaid
graph LR
    subgraph "Capsule Network Key Concepts"
        A["Scalar Neuron"] --> |"Evolution"| B["Vector Capsule"]
        B --> C["Length = Probability"]
        B --> D["Orientation = Properties"]
        E["Hierarchical Features"] --> F["Dynamic Routing"]
        F --> G["Agreement-based Routing"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:10-26](). [labml_nn/capsule_networks/mnist.py:7-13]().

## 2. Implementation Architecture

The Capsule Networks implementation consists of three primary components: the Squash activation function, the Dynamic Routing algorithm, and the Margin Loss function.

```mermaid
flowchart TD
    subgraph "CapsNet Core Components"
        A["Input Features"] --> B["Squash Activation"]
        C["Lower-level Capsules"] --> D["Router"]
        D --> E["Higher-level Capsules"]
        E --> F["MarginLoss"]
        F --> G["Classification Output"]
    end
    
    subgraph "MNIST Model Architecture"
        H["Input Image (28x28x1)"] --> I["Conv1 (256@20x20)"]
        I --> J["Conv2 (256@6x6)"]
        J --> K["Primary Capsules (32x6x6x8)"]
        K --> L["Digit Capsules (10x16)"]
        L --> M["Length: Class Probability"]
        L --> N["Decoder Network"]
        N --> O["Reconstructed Image"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:10-26](), [labml_nn/capsule_networks/mnist.py:29-97]().

### 2.1 Squash Activation Function

The squash function is a non-linear activation specifically designed for capsule networks. It normalizes vectors to have length between 0 and 1 while preserving their orientation:

$$\mathbf{v}_j = \frac{{\lVert \mathbf{s}_j \rVert}^2}{1 + {\lVert \mathbf{s}_j \rVert}^2} \frac{\mathbf{s}_j}{\lVert \mathbf{s}_j \rVert}$$

The implementation handles numerical stability by adding a small epsilon when calculating the vector norm.

```python
def forward(self, s: torch.Tensor):
    # Calculate squared norm of vectors
    s2 = (s ** 2).sum(dim=-1, keepdims=True)
    # Apply squash function with epsilon for numerical stability
    return (s2 / (1 + s2)) * (s / torch.sqrt(s2 + self.epsilon))
```

Sources: [labml_nn/capsule_networks/__init__.py:39-70]().

### 2.2 Dynamic Routing Algorithm

The routing algorithm is a core innovation in capsule networks that determines how information is passed between layers of capsules. It implements an iterative agreement-based routing mechanism:

```mermaid
sequenceDiagram
    participant L as "Lower Capsules"
    participant R as "Router"
    participant H as "Higher Capsules"
    
    L->>R: "Forward capsule outputs u_i"
    R->>R: "Initialize routing logits b_ij = 0"
    loop for r iterations
        R->>R: "Calculate c_ij = softmax(b_ij)"
        R->>H: "Calculate s_j = ∑_i c_ij * u_hat_j|i"
        H->>H: "Apply squash: v_j = squash(s_j)"
        H->>R: "Update b_ij += v_j · u_hat_j|i"
    end
    R->>H: "Output capsule vectors v_j"
```

The router maps capsules from one layer to the next using weight matrices and dynamically adjusted coupling coefficients:

1. The input capsules (`u_i`) are transformed by weight matrices (`W_ij`) to create predictions (`û_j|i`)
2. Initially, routing logits (`b_ij`) are set to zero
3. For a specified number of iterations:
   - Coupling coefficients (`c_ij`) are computed using softmax on logits
   - Weighted sum of predictions creates the input to higher-level capsules
   - The squash function is applied to the weighted sum
   - Routing logits are updated based on agreement between predictions and outputs

Sources: [labml_nn/capsule_networks/__init__.py:73-133]().

### 2.3 Margin Loss Function

Capsule networks use a specialized loss function that enforces a margin between the lengths of the output capsules:

$$\mathcal{L}_k = T_k \max(0, m^{+} - \lVert\mathbf{v}_k\rVert)^2 + \lambda (1 - T_k) \max(0, \lVert\mathbf{v}_k\rVert - m^{-})^2$$

Where:
- `T_k` is 1 if class k is present and 0 otherwise
- `m+` is the positive margin (typically 0.9)
- `m-` is the negative margin (typically 0.1)
- `λ` is a down-weighting factor (typically 0.5) to prevent the lengths of capsules from shrinking early in training

The first term penalizes the capsule when its length is less than `m+` for correct classes, while the second term penalizes when the length is greater than `m-` for incorrect classes.

Sources: [labml_nn/capsule_networks/__init__.py:136-186]().

## 3. MNIST Classifier Implementation

The repository includes a concrete implementation of a Capsule Network for MNIST digit classification in `MNISTCapsuleNetworkModel`.

### 3.1 Model Architecture

The MNIST CapsNet model follows this structure:

1. **First Convolutional Layer**: 256 filters of size 9×9, ReLU activation
2. **Second Convolutional Layer**: 32×8 = 256 filters of size 9×9, stride 2
3. **Primary Capsules**: Reshape output to 32×6×6 capsules, each with 8 dimensions
4. **Digit Capsules**: 10 capsules (one per digit) with 16 dimensions each
5. **Decoder Network**: Reconstructs the input image from the digit capsules (16×10 → 512 → 1024 → 784)

| Layer | Output Shape | Parameters |
|-------|--------------|------------|
| Input | [batch_size, 1, 28, 28] | - |
| Conv1 | [batch_size, 256, 20, 20] | 9×9 kernels, 256 channels |
| Conv2 | [batch_size, 256, 6, 6] | 9×9 kernels, stride 2 |
| PrimaryCaps | [batch_size, 32×6×6, 8] | Reshape and permute |
| DigitCaps | [batch_size, 10, 16] | Dynamic routing |
| Decoder | [batch_size, 784] | Fully connected layers |
| Output | [batch_size, 28, 28] | Reshape to image |

Sources: [labml_nn/capsule_networks/mnist.py:29-97]().

### 3.2 Routing Process

In the MNIST implementation, routing occurs between the primary capsules and digit capsules:

```mermaid
flowchart LR
    subgraph "Dynamic Routing in MNISTCapsuleNetworkModel"
        PC["Primary Capsules\n32×6×6 capsules\n8 dimensions each"] --> |"W_ij\nTransformation"| PV["Prediction Vectors\nû_j|i"]
        PV --> |"Routing\nAlgorithm\n(3 iterations)"| DC["Digit Capsules\n10 capsules\n16 dimensions each"]
        DC --> |"Vector Length"| PROB["Class Probabilities"]
    end
```

The routing algorithm connects 1,152 (32×6×6) primary capsules to 10 digit capsules, with each primary capsule having 8 dimensions and each digit capsule having 16 dimensions.

Sources: [labml_nn/capsule_networks/mnist.py:46-50]().

### 3.3 Reconstruction as Regularization

The MNIST CapsNet implementation includes a decoder network that reconstructs the input image from the digit capsules. This serves as a form of regularization:

1. Only the capsule corresponding to the correct digit is used (others are masked)
2. The decoder consists of three fully connected layers (16×10 → 512 → 1024 → 784)
3. The reconstruction loss (MSE) is scaled by 0.0005 and added to the margin loss

```python
# Create a mask to maskout all other capsules
mask = torch.eye(10, device=data.device)[pred]
# Mask the digit capsules to get only the capsule that made the prediction
reconstructions = self.decoder((caps * mask[:, :, None]).view(x.shape[0], -1))
```

Sources: [labml_nn/capsule_networks/mnist.py:84-95]().

## 4. Training Process

The training process for the MNIST Capsule Network includes:

1. **Forward Pass**: 
   - Transform input through convolutional layers
   - Create primary capsules
   - Route to digit capsules
   - Calculate reconstruction

2. **Loss Calculation**:
   - Margin loss for classification
   - MSE loss for reconstruction (weighted by 0.0005)
   - Total loss = margin loss + reconstruction loss

3. **Prediction**:
   - The length of each digit capsule represents the probability of that digit
   - The digit with the longest capsule vector is the prediction

The implementation uses Adam optimizer with a learning rate of 1e-3.

Sources: [labml_nn/capsule_networks/mnist.py:118-153]().

## 5. Advantages and Limitations

### 5.1 Advantages of Capsule Networks

- Better handling of spatial hierarchies between features
- Improved viewpoint invariance compared to CNNs
- Requires fewer parameters and training data for equivalent performance on certain tasks
- More interpretable internal representations

### 5.2 Limitations

- Computationally intensive due to the routing algorithm
- More complex to implement than traditional CNNs
- Limited scalability to larger and more complex datasets
- Still an active area of research with ongoing developments

Sources: [labml_nn/capsule_networks/__init__.py:10-26]().

## 6. Usage Example

To run the MNIST Capsule Network example:

```python
from labml import experiment
from labml_nn.capsule_networks.mnist import Configs

# Create and configure the experiment
experiment.create(name='capsule_network_mnist')
conf = Configs()
experiment.configs(conf, {'optimizer.optimizer': 'Adam',
                         'optimizer.learning_rate': 1e-3})

# Add model tracking
experiment.add_pytorch_models({'model': conf.model})

# Run the experiment
with experiment.start():
    conf.run()
```

Sources: [labml_nn/capsule_networks/mnist.py:162-178]().

This implementation provides a clear, modular approach to understanding and experimenting with Capsule Networks, which remain an important architectural innovation in deep learning research.
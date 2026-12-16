<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INFO.md](INFO.md)
- [README.md](README.md)
- [chapter_multilayer-perceptrons/index.md](chapter_multilayer-perceptrons/index.md)
- [static/frontpage/_images/logos/Cornell-University.svg](static/frontpage/_images/logos/Cornell-University.svg)
- [static/frontpage/_images/logos/Nanjing-University.png](static/frontpage/_images/logos/Nanjing-University.png)
- [static/frontpage/_images/logos/University-of-Ghana.png](static/frontpage/_images/logos/University-of-Ghana.png)
- [static/frontpage/_images/logos/University-of-Oslo.png](static/frontpage/_images/logos/University-of-Oslo.png)
- [static/frontpage/_images/logos/University-of-Southern-California.png](static/frontpage/_images/logos/University-of-Southern-California.png)
- [static/frontpage/_images/logos/Yale-University.svg](static/frontpage/_images/logos/Yale-University.svg)
- [static/frontpage/_images/logos/logoimg1.png](static/frontpage/_images/logos/logoimg1.png)
- [static/frontpage/_images/logos/logoimg2.png](static/frontpage/_images/logos/logoimg2.png)
- [static/frontpage/_images/logos/logoimg3.png](static/frontpage/_images/logos/logoimg3.png)
- [static/frontpage/_images/logos/logoimg4.png](static/frontpage/_images/logos/logoimg4.png)
- [static/frontpage/_images/logos/logoimg5.png](static/frontpage/_images/logos/logoimg5.png)
- [static/frontpage/_images/logos/logoimg6.png](static/frontpage/_images/logos/logoimg6.png)
- [static/frontpage/_images/logos/logoimg7.png](static/frontpage/_images/logos/logoimg7.png)
- [static/frontpage/frontpage.html](static/frontpage/frontpage.html)

</details>



The D2L.ai repository hosts the code and content for the "Dive into Deep Learning" (D2L) book, an interactive open-source textbook that teaches deep learning with code, mathematics, and discussions. The book integrates narrative explanations, mathematical formulations, visualizations, and executable code examples across multiple deep learning frameworks.

This page provides a high-level overview of the D2L.ai project's architecture, components, and organization. For information about the build system specifically, see [Build System](#1.2). For details on how the project supports multiple frameworks, see [Framework Support](#1.3).

## Project Purpose and Scope

The D2L.ai project aims to:

1. Provide a freely available deep learning resource
2. Present sufficient technical depth to serve as an entry point for applied machine learning
3. Include runnable code examples showing practical implementations
4. Support rapid updates from both maintainers and the community
5. Enable interactive learning and experimentation

The project delivers a complete educational system with integrated teaching materials, code, and interactive notebooks that can be run on various platforms including locally, on Google Colab, Amazon SageMaker, and Amazon SageMaker Studio Lab.

Sources: [README.md:20-27](), [static/frontpage/frontpage.html:200-206]()

## System Architecture

The D2L.ai system consists of multiple integrated components that work together to deliver the educational content, code examples, and interactive experiences.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Book Content System"
        Content["Markdown Content"] --> Build["d2lbook Build Process"]
        Config["config.ini"] --> Build
        
        Build --> HTML["HTML Output"]
        Build --> PDF["PDF Output"]
        Build --> Notebooks["Jupyter Notebooks"]
        Build --> D2LLib["d2l Library Package"]
    end
    
    subgraph "Core Library"
        D2LLib --> HParam["HyperParameters"]
        HParam --> Module["Module"]
        HParam --> DataModule["DataModule"]
        HParam --> Trainer["Trainer"]
        
        Module --> EncoderDecoder["EncoderDecoder"]
        Module --> Classifier["Classifier"]
    end
    
    subgraph "Framework Implementations"
        D2LLib --> PyTorch["PyTorch Version"]
        D2LLib --> MXNet["MXNet Version"]
        D2LLib --> TensorFlow["TensorFlow Version"]
        D2LLib --> JAX["JAX Version"]
    end
    
    subgraph "Deployment"
        HTML --> Website["d2l.ai Website"]
        Notebooks --> Colab["Google Colab"]
        Notebooks --> SageMaker["Amazon SageMaker"]
        Notebooks --> StudioLab["SageMaker Studio Lab"]
    end
```

The system architecture consists of:

1. **Book Content System**: Manages source content and builds various output formats
2. **Core Library**: Provides the code implementation used in examples
3. **Framework Implementations**: Adapts code to work across multiple deep learning frameworks
4. **Deployment**: Distributes content to users through multiple channels

Sources: [INFO.md:30-67](), [static/frontpage/frontpage.html:410-437](), [README.md:1-27]()

### Core Library Components

The D2L library provides a consistent interface across different deep learning frameworks. Its architecture is organized around several key abstractions:

```mermaid
classDiagram
    HyperParameters <|-- Module
    HyperParameters <|-- DataModule
    HyperParameters <|-- Trainer
    
    Module <|-- Classifier
    Module <|-- EncoderDecoder
    
    EncoderDecoder *-- Encoder
    EncoderDecoder *-- Decoder
    
    Encoder <|-- BERTEncoder
    Encoder <|-- TransformerEncoder
    Encoder <|-- Seq2SeqEncoder
    
    Decoder <|-- TransformerDecoder
    Decoder <|-- Seq2SeqDecoder
    
    DataModule <|-- FashionMNIST
    DataModule <|-- TimeMachine
    DataModule <|-- MTFraEng
    
    class HyperParameters {
        +save_hyperparameters()
    }
    
    class Module {
        +forward()
        +loss()
        +configure_optimizers()
        +training_step()
        +validation_step()
    }
    
    class DataModule {
        +get_dataloader()
        +train_dataloader()
        +val_dataloader()
    }
    
    class Trainer {
        +prepare_data()
        +prepare_model()
        +fit()
        +fit_epoch()
    }
```

The library follows an object-oriented design where:

- `HyperParameters` class serves as the foundation for all components, providing unified handling of model parameters
- `Module` represents neural network modules with forward passes and training logic
- `DataModule` encapsulates dataset loading and preprocessing
- `Trainer` handles the training loop and evaluation

This design promotes consistency across different deep learning examples and makes it easier to read and understand the code while allowing framework-specific implementations.

Sources: [chapter_multilayer-perceptrons/index.md:1-39](), [README.md:20-27]()

## Content Organization

The D2L content is organized in a progressive manner, guiding readers from fundamental concepts to advanced deep learning applications.

```mermaid
flowchart LR
    subgraph "Fundamentals"
        MathPreliminaries["Math & Preliminaries"]
        LinearNetworks["Linear Networks"]
        MLPs["Multilayer Perceptrons"]
    end
    
    subgraph "Model Architectures"
        CNNs["Convolutional Networks"]
        RNNs["Recurrent Networks"]
        Attention["Attention Mechanisms"]
        Modern["Transformer Models"]
    end
    
    subgraph "Performance & Optimization"
        GPU["GPU Computing"]
        Parallel["Parallel Computing"]
        OptAlgo["Optimization Algorithms"]
        HyperOpt["Hyperparameter Optimization"]
    end
    
    subgraph "Applications"
        CV["Computer Vision"]
        NLP["Natural Language Processing"]
        RecSys["Recommender Systems"]
        RL["Reinforcement Learning"]
        GP["Gaussian Processes"]
    end
    
    Fundamentals --> Model Architectures
    Model Architectures --> Performance & Optimization
    Model Architectures --> Applications
    Performance & Optimization --> Applications
```

The book's chapters are structured to build on previous knowledge:

1. **Fundamentals**: Introduces mathematical concepts and basic neural networks
2. **Model Architectures**: Covers specialized architectures for different domains
3. **Performance & Optimization**: Explores techniques for efficient training and deployment
4. **Applications**: Demonstrates the application of deep learning to various domains

Each section includes interactive Jupyter notebooks that allow readers to run and modify code examples, fostering a learn-by-doing approach.

Sources: [static/frontpage/frontpage.html:444-461](), [README.md:10-18]()

## Build System

The D2L.ai project uses a custom build tool called `d2lbook` to generate multiple output formats from the same source files. This ensures consistency across different versions of the book and facilitates maintenance.

```mermaid
flowchart TD
    Content["Markdown + Code"] --> D2LBook["d2lbook Build Process"]
    Config["config.ini"] --> D2LBook
    
    D2LBook --> HTML["HTML Generation"]
    D2LBook --> PDF["PDF Generation"]
    D2LBook --> Notebooks["Jupyter Notebooks"]
    D2LBook --> D2LLib["d2l Library Package"]
    
    D2LBook --> MXBook["MXNet Version"]
    D2LBook --> PyTorchBook["PyTorch Version"]
    D2LBook --> TFBook["TensorFlow Version"]
    D2LBook --> JAXBook["JAX Version"]
    
    HTML --> Website["d2l.ai Website"]
    
    Notebooks --> Colab["Google Colab Integration"]
    Notebooks --> SageMaker["Amazon SageMaker Integration"]
    Notebooks --> StudioLab["SageMaker Studio Lab Integration"]
    
    D2LLib --> PyPI["PyPI Package"]
```

The build system:

1. Takes Markdown files with embedded code as input
2. Generates framework-specific versions of the content
3. Produces multiple output formats (HTML, PDF, notebooks)
4. Creates the d2l library package for installation
5. Deploys content to various platforms

This allows readers to choose their preferred deep learning framework and learning environment while maintaining the same core educational content.

Sources: [INFO.md:30-67](), [static/frontpage/frontpage.html:410-437]()

## Framework Support

A key feature of D2L.ai is its support for multiple deep learning frameworks. This is achieved through careful abstraction and implementation of the code examples across frameworks.

| Framework | Description | Adaptation |
|-----------|-------------|------------|
| PyTorch | Primary implementation in recent versions | Full implementation of all examples |
| MXNet/NumPy | Original implementation | Full implementation of all examples |
| TensorFlow | Added support for TensorFlow users | Implementation of most examples |
| JAX | Newest framework addition | Implementation of core examples |

The multi-framework support allows readers to learn deep learning concepts with their preferred tools while understanding the underlying principles that transcend specific frameworks.

Sources: [static/frontpage/frontpage.html:387-401](), [README.md:5]()

## Educational Content Format

Each section of the book follows a consistent format that integrates multiple learning modalities:

1. **Exposition**: Clear explanations of concepts
2. **Mathematics**: Formal notation and derivations
3. **Code**: Executable examples in multiple frameworks
4. **Figures**: Visual representations of concepts

This integrated approach allows readers to understand both the theory and practice of deep learning, with immediate feedback through running code.

```mermaid
graph TD
    subgraph "Section Structure"
        Narrative["Narrative Exposition"]
        Math["Mathematical Formulation"]
        Code["Executable Code"]
        Figures["Visualizations"]
    end
    
    subgraph "Interactive Learning"
        Notebook["Jupyter Notebook Environment"]
        RunLocal["Run Locally"]
        RunCloud["Run on Cloud Platforms"]
        Community["Community Discussion"]
    end
    
    Section["Book Section"] --> Narrative
    Section --> Math
    Section --> Code
    Section --> Figures
    
    Code --> Notebook
    Notebook --> RunLocal
    Notebook --> RunCloud
    Notebook --> Community
```

The code in each section can be run directly in the book's online version or through Jupyter notebooks that can be downloaded or accessed via cloud platforms.

Sources: [static/frontpage/frontpage.html:444-461](), [README.md:10-18]()

## Community Engagement

The D2L.ai project is designed for community engagement and continuous improvement:

1. **Open-source development**: All content and code available on GitHub
2. **Community contributions**: Users can suggest improvements via pull requests
3. **Discussion forum**: Platform for asking questions and sharing ideas
4. **Multiple translations**: Community-driven translations to other languages
5. **University adoption**: Used in courses at over 500 universities

This community-focused approach ensures the book stays relevant, accurate, and useful to learners worldwide.

Sources: [static/frontpage/frontpage.html:403-405](), [static/frontpage/frontpage.html:470-475](), [README.md:29-32]()

## Getting Started

There are multiple ways to engage with the D2L content:

| Method | Description | Target Audience |
|--------|-------------|----------------|
| Read online | Access the book at [d2l.ai](https://d2l.ai) | Anyone wanting to browse content |
| Run code locally | Install the d2l library and run Jupyter notebooks | Those wanting to experiment extensively |
| Use Google Colab | Run notebooks in the browser without installation | Casual learners or those without local GPU |
| Use Amazon SageMaker | Run in AWS environment with GPU support | Those needing more computational resources |
| Use SageMaker Studio Lab | Free alternative to run notebooks | Students and researchers |

The ability to run the book's code in different environments makes it accessible to users with varying technical setups and needs.

Sources: [static/frontpage/frontpage.html:410-437](), [README.md:9]()

---


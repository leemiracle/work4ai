<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 9 Examples · fetched 2026-11-17 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom-image-dataset/README.md](examples/custom-image-dataset/README.md)
- [examples/mnist-inference-web/Cargo.toml](examples/mnist-inference-web/Cargo.toml)
- [examples/mnist/Cargo.toml](examples/mnist/Cargo.toml)
- [examples/mnist/README.md](examples/mnist/README.md)
- [examples/mnist/examples/mnist.rs](examples/mnist/examples/mnist.rs)
- [examples/mnist/src/lib.rs](examples/mnist/src/lib.rs)
- [examples/modern-lstm/README.md](examples/modern-lstm/README.md)
- [examples/simple-regression/README.md](examples/simple-regression/README.md)
- [examples/text-classification/Cargo.toml](examples/text-classification/Cargo.toml)
- [examples/text-classification/README.md](examples/text-classification/README.md)
- [examples/text-generation/Cargo.toml](examples/text-generation/Cargo.toml)
- [examples/text-generation/README.md](examples/text-generation/README.md)
- [examples/wgan/README.md](examples/wgan/README.md)

</details>



This document describes the practical examples provided in the Burn repository that demonstrate the framework's capabilities across different domains, including supervised training, generative modeling, natural language processing, image classification, web deployment, and advanced neural network architectures [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]().

For detailed walkthroughs of specific example categories, see [MNIST and Image Classification](#9.1), [Text Classification and Generation](#9.2), [Basic Workflow Guide](#9.3), and [Advanced Examples](#9.4).

Sources: [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]()

---

## Purpose and Organization

The examples in Burn serve as both learning resources and reference implementations. Each example demonstrates specific features or workflows, from basic model training loops to advanced deployment scenarios like WebAssembly-based browser inference or reinforcement learning agents.

Examples are structured as independent packages within the `examples/` directory. Each example typically includes a library crate containing model and data logic plus one or more executable binaries for training, inference, or evaluation [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]().

Sources: [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]()

---

## Example Package Structure

Each example follows Rust's standard cargo package pattern containing:

- **Library crate** (`src/lib.rs`): Contains reusable modules for model definition, dataset loading, and training logic.
- **Executable examples** (`examples/*.rs` or `src/main.rs`): Binary entry points for training, inference, or evaluation.
- **Cargo.toml**: Describes dependencies, features, and example binaries.

### Diagram: MNIST Example Structure

This diagram maps the high-level conceptual components of the MNIST example to key code entities within the codebase, illustrating the flow from model definition through dataset and training logic:

```mermaid
graph TB
subgraph "Natural Language Space"
    Model["Neural Network Model"]
    Data["Data Pipeline"]
    Logic["Training Logic"]
    Binary["Executable Entry Point"]
end

subgraph "Code Entity Space (examples/mnist/)"
    Model --> ModelStruct["Model struct in src/model.rs"]
    Data --> DataMod["mod data in src/data.rs"]
    Logic --> TrainMod["mod training in src/training.rs"]
    Binary --> MainFunc["fn main() in examples/mnist/examples/mnist.rs"]
end

MainFunc -- "calls" --> RunTrain["training::run(device)"]
RunTrain -- "uses" --> TrainMod
TrainMod -- "instantiates" --> ModelStruct
```

Sources: [examples/mnist/README.md:3-8](), [examples/mnist/src/lib.rs:1-3](), [examples/mnist/examples/mnist.rs:27-27]()

---

## Running Examples and Backend Selection

To run examples, use `cargo run` with the relevant package and example name, specifying backend features at compile time. Feature flags enable selecting CPU or GPU backends transparently.

### Common Backend Feature Flags

| Feature   | Description                                      | Source                                                  |
|-----------|--------------------------------------------------|---------------------------------------------------------|
| `flex`    | Pure-Rust CPU backend (`burn-flex`)              | [examples/text-classification/Cargo.toml:19-19]()       |
| `wgpu`    | GPU backend using `burn-wgpu` (WebGPU/Metal)     | [examples/text-classification/Cargo.toml:17-17]()       |
| `cuda`    | Native CUDA backend using CubeCL                 | [examples/text-classification/Cargo.toml:21-21]()       |
| `metal`   | GPU backend on Apple Metal                       | [examples/text-classification/Cargo.toml:23-23]()       |

Example invocation with backend selection:

```bash
cargo run -p mnist --example mnist --release --features flex
```

Sources: [examples/text-classification/Cargo.toml:17-23](), [examples/mnist/README.md:15-18]()

---

### Diagram: Text Classification Architecture

This diagram shows how natural language processing concepts map to code entities in the `text-classification` example, highlighting the tokenizer, transformer model, and training orchestrator:

```mermaid
graph TB
subgraph "Natural Language Space"
    Tokenizer["Tokenization Pipeline"]
    TransformerModel["Transformer Architecture"]
    TrainingOrchestrator["Supervised Training Loop"]
end

subgraph "Code Entity Space (examples/text-classification/)"
    Tokenizer --> TokenizerCrate["tokenizers::Tokenizer"]
    TransformerModel --> TextModelStruct["model::TextClassifierModel"]
    TrainingOrchestrator --> LearnerBuilder["burn::train::LearnerBuilder"]
end

LearnerBuilder -- "trains" --> TextModelStruct
TextModelStruct -- "uses" --> TokenizerCrate
```

Sources: [examples/text-classification/README.md:1-5](), [examples/text-classification/Cargo.toml:47-50]()

---

## Example Categories Overview

The repository offers comprehensive examples spanning different machine learning domains:

### Image Classification

- **MNIST Training**: Trains a CNN model on MNIST, including data pipeline setup, batch loading, and a complete training loop with metric reporting [examples/mnist/README.md:3-8]().
- **Custom Image Dataset**: Loading and training on image data arranged in folders (e.g., CIFAR-10) using the `ImageFolderDataset` pattern [examples/custom-image-dataset/README.md:1-5]().
- **MNIST Web Inference**: Demonstration of WebAssembly-based inference for MNIST — enabling browser deployment [examples/mnist-inference-web/Cargo.toml:5-6]().

For details, see [MNIST and Image Classification](#9.1).

Sources: [examples/mnist/README.md:3-8](), [examples/custom-image-dataset/README.md:1-5](), [examples/mnist-inference-web/Cargo.toml:5-6]()

---

### Natural Language Processing

- **Text Classification**: Implements transformer-based text classification on AG News and DbPedia datasets. Supports multiple backends, LoRA finetuning, and multi-GPU DDP training [examples/text-classification/README.md:3-5]().
- **Text Generation**: Autoregressive text generation example leveraging HuggingFace datasets [examples/text-generation/README.md:1-8]().

For details, see [Text Classification and Generation](#9.2).

Sources: [examples/text-classification/README.md:3-5](), [examples/text-generation/README.md:1-8]()

---

### Basic Workflows

- **Basic Workflow Guide**: Step-by-step tutorial walking through model creation, data loading, training, and inference.
- **Simple Regression**: Demonstrates regression using custom datasets (e.g., California Housing) with feature scaling and training [examples/simple-regression/README.md:1-11]().
- **Wasserstein GAN (WGAN)**: Generative adversarial network training on MNIST for digit generation [examples/wgan/README.md:1-4]().

For details, see [Basic Workflow Guide](#9.3).

Sources: [examples/simple-regression/README.md:1-11](), [examples/wgan/README.md:1-4]()

---

### Advanced Examples

- **Reinforcement Learning**: Example DQN agent utilizing Burn’s RL crate demonstrating environment interaction and policy learning.
- **Modern LSTM**: Advanced LSTM implementation with combined input/hidden weights and bidirectional layers suitable for sequence data [examples/modern-lstm/README.md:1-8]().
- **No-std Embedded Inference**: Running Burn models on embedded devices without standard library support.
- **Multi-GPU Distributed Training**: Setup for DDP across GPUs [examples/text-classification/Cargo.toml:26-26]().
- **Remote Backend Server & Browser-Based Remote Inference**: Examples of remote execution architectures using WebSocket or Iroh transports.

For details, see [Advanced Examples](#9.4).

Sources: [examples/modern-lstm/README.md:1-8](), [examples/text-classification/Cargo.toml:26-26]()

---

## Summary Table of Example Topics and Corresponding Child Pages

| Topic                      | Description                                                  | See Section |
|----------------------------|--------------------------------------------------------------|-------------|
| MNIST and Image Classification | CNN models, data loaders, training loops, custom image datasets, web inference | 9.1         |
| Text Classification and Generation | Transformer models, finetuning, multiple backends, tokenization, text generation | 9.2         |
| Basic Workflow Guide       | Step-by-step training and inference workflow examples; custom loops; regression; GAN | 9.3         |
| Advanced Examples          | Reinforcement learning, advanced LSTM, no-std inference, multi-GPU, remote backend, custom kernels | 9.4         |

Sources: [examples/mnist/README.md:3-8](), [examples/text-classification/README.md:3-5]()

---

### Diagram: Overview of Examples and Code Relationships

```mermaid
graph LR
    subgraph "Natural Language Space"
        ImgCls["Image Classification"]
        TxtCls["Text Classification and Generation"]
        BasicWL["Basic Workflow"]
        Advanced["Advanced Examples"]
    end

    subgraph "Code Entity Space (examples/)"
        MNIST["mnist/"]
        ImgDS["custom-image-dataset/"]
        TxtClsPkg["text-classification/"]
        TxtGenPkg["text-generation/"]
        RegPkg["simple-regression/"]
        WganPkg["wgan/"]
        LstmPkg["modern-lstm/"]
        MnistWeb["mnist-inference-web/"]

        MNIST -.-> ImgCls
        ImgDS -.-> ImgCls
        MnistWeb -.-> ImgCls
        TxtClsPkg -.-> TxtCls
        TxtGenPkg -.-> TxtCls
        RegPkg -.-> BasicWL
        WganPkg -.-> BasicWL
        LstmPkg -.-> Advanced
    end

    ImgCls --> MNIST
    ImgCls --> ImgDS
    ImgCls --> MnistWeb
    TxtCls --> TxtClsPkg
    TxtCls --> TxtGenPkg
    BasicWL --> RegPkg
    BasicWL --> WganPkg
    Advanced --> LstmPkg
```

Sources: [examples/mnist/README.md:3-8](), [examples/custom-image-dataset/README.md:1-5](), [examples/text-classification/README.md:3-5](), [examples/text-generation/README.md:1-8](), [examples/simple-regression/README.md:1-11](), [examples/wgan/README.md:1-4](), [examples/modern-lstm/README.md:1-8](), [examples/mnist-inference-web/Cargo.toml:5-6]()

---

This completes the high-level overview of Burn's example ecosystem. For hands-on instructions and source code details, please refer to the corresponding child pages listed above.

---


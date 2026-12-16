<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and scope

This page outlines the setup path for BitNet.cpp: build the project, prepare a model, and run an initial inference. BitNet.cpp is an inference framework for 1-bit LLMs, with optimized inference on CPU and GPU. [README.md:50-56]()

For detailed instructions, see [Installation and Build](#2.1), [Model Preparation](#2.2), and [Running Your First Inference](#2.3).

Sources: [README.md:50-56]()

## Setup workflow

The first-use process has three linked stages: build the environment, prepare a compatible model, then pass that model to an inference entry point. The repository’s Python requirements include dependencies for its top-level Python scripts and reference llama.cpp’s conversion requirements. [requirements.txt:1-10]()

**Diagram: Setup stages and user-facing entities**

```mermaid
flowchart LR
    A["Install dependencies"] --> B["Build BitNet.cpp"]
    B --> C["Prepare GGUF model"]
    C --> D["Run first inference"]
    A -.-> E["requirements.txt"]
    B -.-> F["BitNet.cpp"]
    C -.-> G["BitNet-b1.58-2B-4T"]
    D -.-> H["CPU or GPU inference"]
```

Sources: [README.md:50-55](), [README.md:60-71](), [requirements.txt:1-10]()

## Installation and build

Begin by preparing the required dependencies and building BitNet.cpp for your platform. The project describes CPU and GPU inference as supported options; platform-specific prerequisites and build steps belong in [Installation and Build](#2.1). [README.md:50-55]()

Sources: [README.md:50-55](), [requirements.txt:1-10]()

## Model preparation

Choose a model and prepare it for inference before launching the runtime. The repository highlights `BitNet-b1.58-2B-4T` as a language model and lists `BitNet-embedding-0.6B` and `BitNet-embedding-270M` as embedding models. Download and conversion details are covered in [Model Preparation](#2.2). [README.md:60-88]()

Sources: [README.md:60-88]()

## Running your first inference

Once the build and model are ready, run inference using the prepared model. BitNet.cpp supports CPU and GPU inference; the basic invocation and its options are documented in [Running Your First Inference](#2.3). [README.md:50-55]()

**Diagram: User intent mapped to project entities**

```mermaid
flowchart LR
    A["Run a language model"] --> B["BitNet-b1.58-2B-4T"]
    B --> C["BitNet.cpp inference framework"]
    C --> D["CPU inference"]
    C --> E["GPU inference"]
    F["Generate embeddings"] --> G["BitNet-embedding-0.6B"]
    F --> H["BitNet-embedding-270M"]
```

Sources: [README.md:50-55](), [README.md:60-88]()

## Next steps

Follow the child pages in order: [Installation and Build](#2.1) for prerequisites and compilation, [Model Preparation](#2.2) for model download and preparation, and [Running Your First Inference](#2.3) to start inference. The repository overview and model listings provide context for choosing a model. [README.md:50-55](), [README.md:60-88]()

Sources: [README.md:50-55](), [README.md:60-88](), [requirements.txt:1-10]()

---


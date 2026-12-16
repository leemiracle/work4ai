<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 6 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page provides guidelines and instructions for developers who want to contribute to the InternLM-XComposer repository. It covers environment setup, codebase understanding, contribution workflow, and best practices for development.

## Purpose and Scope

This document focuses on the technical aspects of contributing to the InternLM-XComposer codebase. For information about the model architecture, see [Model Architecture](#2), and for usage information, see [Usage and Deployment](#4).

## Development Environment Setup

### Prerequisites

- Python 3.8 or above
- CUDA 11.4 or above (recommended for GPU development)
- Git for version control

### Environment Setup Steps

1. **Clone the repository**

```bash
git clone https://github.com/InternLM/InternLM-XComposer.git
cd InternLM-XComposer
```

2. **Create and activate a conda environment**

```bash
conda create -n intern_clean python=3.9 -y
conda activate intern_clean
```

3. **Install PyTorch**

```bash
# For best compatibility:
pip install torch==2.0.1+cu117 torchvision==0.15.2+cu117 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117
```

4. **Install required packages**

```bash
pip install transformers==4.33.2 timm==0.4.12 sentencepiece==0.1.99 gradio==4.13.0 markdown2==2.4.10 xlsxwriter==3.1.2 einops
```

5. **Install flash-attention2 (recommended)**

Flash-attention2 is strongly recommended to save GPU memory, especially when working with high-resolution images or videos.

6. **Install additional packages for specific development tasks**

```bash
# For 4-bit inference
pip install lmdeploy

# For fine-tuning
pip install deepspeed==0.12.3 peft==0.8.2
```

Sources: [docs/install.md:4-47](docs/install.md:4-47), [docs/install_CN.md:4-40](docs/install_CN.md:4-40)

## Repository Structure

Understanding the repository structure is crucial for effective development and contribution.

### Development Repository Structure

```mermaid
graph TD
    Root["Root Directory"] --> Finetune["finetune/"]
    Root --> Evaluation["evaluation/"]
    Root --> Projects["projects/"]
    Root --> ExampleCode["example_code/"]
    Root --> Docs["docs/"]
    
    Finetune --> Configs["Config Files (ds_config_zero2.json)"]
    Finetune --> Scripts["Training Scripts"]
    
    Evaluation --> Benchmarks["Benchmark Scripts"]
    Evaluation --> Metrics["Evaluation Metrics"]
    
    Projects --> ShareGPT4V["ShareGPT4V/"]
    Projects --> OmniLive["InternLM-XComposer-2.5-OmniLive/"]
    Projects --> DualFocus["DualFocus/"]
    
    ExampleCode --> Usage["Usage Examples"]
    ExampleCode --> FourBit["4bit/"]
    
    Docs --> Install["install.md"]
    Docs --> OtherDocs["Other Documentation"]
```

Sources: [README.md:125-140](README.md:125-140), [finetune/ds_config_zero2.json:1-34](finetune/ds_config_zero2.json:1-34)

## Contribution Workflow

### Contribution Process

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Setup["Set Up Environment"]
    Setup --> Branch["Create Feature Branch"]
    Branch --> Changes["Make Changes"]
    Changes --> Test["Run Tests"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    Issue["Report Issue"] -.-> Branch
```

### Step-by-Step Contribution Guide

1. **Fork the repository**
   - Fork the [InternLM-XComposer](https://github.com/InternLM/InternLM-XComposer) repository to your GitHub account.

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/InternLM-XComposer.git
   cd InternLM-XComposer
   ```

3. **Set up upstream remote**
   ```bash
   git remote add upstream https://github.com/InternLM/InternLM-XComposer.git
   ```

4. **Create a new branch for your feature or bugfix**
   ```bash
   git checkout -b feature-name
   ```

5. **Make your changes**
   - Implement your feature or fix
   - Add or update tests as necessary
   - Update documentation if needed

6. **Commit your changes with clear commit messages**
   ```bash
   git add .
   git commit -m "Brief description of changes"
   ```

7. **Pull the latest changes from upstream**
   ```bash
   git pull upstream main
   ```

8. **Push your changes to your fork**
   ```bash
   git push origin feature-name
   ```

9. **Submit a pull request**
   - Go to the original repository
   - Click "New pull request"
   - Select your fork and branch
   - Add a detailed description of your changes

Sources: [README.md:22-23](README.md:22-23)

## Development Areas

Developers can contribute to multiple aspects of the InternLM-XComposer project. Understanding which areas you want to focus on will help you navigate the codebase more effectively.

### Development Areas Map

```mermaid
graph TD
    subgraph "Development Components"
        CoreModel["Core Model Development"] --> VisionEncoder["Vision Encoder (ViT)"]
        CoreModel --> LLMBackend["LLM Backend (7B Parameters)"]
        CoreModel --> ModelIntegration["Modality Integration"]
        
        Projects["Project Development"] --> ShareGPT4VDev["ShareGPT4V Development"]
        Projects --> OmniLiveDev["OmniLive Development"]
        Projects --> DualFocusDev["DualFocus Development"]
        
        Tools["Tool Development"] --> FinetuningTools["Finetuning Tools"]
        Tools --> InferenceOpt["Inference Optimization"]
        Tools --> EvalFramework["Evaluation Framework"]
        Tools --> DemoApps["Demo Applications"]
    end
    
    subgraph "Technical Areas"
        DataProc["Data Processing"] --> DataLoaders["DataLoaders"]
        DataProc --> DataMixing["Data Mixing"]
        
        Training["Training Methods"] --> FullFinetuning["Full Parameter Finetuning"]
        Training --> LoRAFinetuning["LoRA Finetuning"]
        
        Inference["Inference Techniques"] --> BitQuantization["4-bit Quantization"]
        Inference --> MultiGPU["Multi-GPU Inference"]
        Inference --> LMDeploy["LMDeploy Integration"]
    end
```

Sources: [README.md:62-76](README.md:62-76), [README.md:439-480](README.md:439-480)

## Common Development Tasks

### Working with Model Variants

InternLM-XComposer has multiple variants that a developer might need to work with:

| Model Variant | Primary Purpose | Memory Requirements |
|---------------|-----------------|---------------------|
| InternLM-XComposer-2.5 | Video understanding, multi-image dialog | Standard (7B) |
| InternLM-XComposer-2.5-4bit | Memory-efficient version | Reduced (4-bit quantized) |
| InternLM-XComposer-2.5-OmniLive | Streaming video and audio | Standard (7B) |
| InternLM-XComposer-2.5-Reward | Multi-modal reward model | Standard (7B) |

Sources: [README.md:128-140](README.md:128-140)

### Finetuning Development

When working on finetuning capabilities, be aware of these components:

1. **Configuration Files**: Located in the `finetune/` directory, including DeepSpeed configuration in `ds_config_zero2.json`
2. **Training Methods**:
   - Full parameter finetuning
   - LoRA finetuning (more memory efficient)
3. **Data Handling**: Data mixing for different modalities

Sources: [finetune/ds_config_zero2.json:1-34](finetune/ds_config_zero2.json:1-34), [README.md:482-483](README.md:482-483)

### Inference Optimization Development

For developers working on inference optimization:

1. **4-bit Quantization**: Using LMDeploy for quantization
2. **Multi-GPU Inference**: Using the `accelerate` library
3. **Memory Optimizations**: Flash-attention2 integration

Sources: [README.md:439-480](README.md:439-480)

### Project Development

When contributing to specific projects like ShareGPT4Video:

1. **Project Structure**: Each project has its dedicated directory under `projects/`
2. **README Files**: Contain project-specific information
3. **Evaluation**: Project-specific evaluation methods and metrics

Sources: [projects/ShareGPT4Video/README.md:1-43](projects/ShareGPT4Video/README.md:1-43)

## Testing and Evaluation

### Testing Approaches

1. **For model changes**:
   - Run the appropriate evaluation benchmarks (see `evaluation/` directory)
   - Test with various input types (images, videos, text)

2. **For utility scripts and tools**:
   - Test edge cases and error handling
   - Ensure compatibility with different environments

### Evaluation Benchmarks

The project uses multiple benchmarks for evaluation:

- Image benchmarks (MMDU, MMStar, RealWorldQA, etc.)
- Video benchmarks (MVBench, MLVU, Video-MME, etc.)
- Structural understanding benchmarks (DocVQA, ChartQA, etc.)

Sources: [README.md:141-157](README.md:141-157)

## Best Practices for Development

### Code Style

1. **Follow the project's existing style**
2. **Add proper docstrings to new functions and classes**
3. **Use meaningful variable and function names**
4. **Keep the codebase clean by including entries in `.gitignore` for:
   - Python cache files (`__pycache__/`, `*.pyc`)
   - Model weights (`.pth` files)
   - Build artifacts
   - Local environment files

Sources: [.gitignore:1-130](.gitignore:1-130)

### Memory Management

Working with large multimodal models requires careful memory management:

1. **Use flash-attention2 when possible**
2. **Consider 4-bit quantization for testing large models**
3. **Use gradient checkpointing and other memory optimization techniques**
4. **Multi-GPU distribution for large workloads**

Sources: [README.md:439-451](README.md:439-451)

## Community and Support

For questions or discussions about contributing:

- Join the community on [Discord](https://discord.gg/xa29JuW87d)
- Connect on [WeChat](https://r.vansin.top/?r=internwx)

Contributions are welcome in all areas, from model improvements to documentation updates.

Sources: [README.md:22-23](README.md:22-23)

## Resources for Development

### Model Checkpoints

For development and testing, you can access model checkpoints from:

- HuggingFace: [internlm/internlm-xcomposer2d5-7b](https://huggingface.co/internlm/internlm-xcomposer2d5-7b)
- ModelScope: [Shanghai_AI_Laboratory/internlm-xcomposer2d5-7b](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm-xcomposer2d5-7b)

### Documentation

Refer to these documentation sources when developing:

- Installation guide: [docs/install.md](docs/install.md)
- Technical reports: See references in [README.md](README.md)
- Evaluation details: [evaluation/README.md](evaluation/README.md)

Sources: [README.md:125-140](README.md:125-140), [README.md:187-189](README.md:187-189)
<!-- source: DeepWiki mcp.deepwiki.com · repo jquesnelle/yarn · page 7 Contributing Guide · fetched 2026-11-28 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This guide provides information for developers who want to contribute to the YaRN repository or adapt its context extension techniques for their own projects. For understanding the theoretical foundations of YaRN, please refer to [Core Concepts](#2) and [YaRN RoPE Implementation](#2.1).

## Development Environment Setup

To set up your development environment for contributing to YaRN:

```bash
# Clone the repository
git clone https://github.com/jquesnelle/yarn
cd yarn

# Install in development mode
pip install -e .

# For evaluations
pip install git+https://github.com/EleutherAI/lm-evaluation-harness

# For training with DeepSpeed
accelerate config
```

Sources: [README.md:46-55]()

## Repository Structure

The YaRN codebase is organized around these main components:

```mermaid
graph TD
    A["YaRN Repository"] --> B["Core Implementation"]
    A --> C["Training Pipeline"]
    A --> D["Evaluation Framework"]
    
    B --> B1["scaled_rope/modeling_llama_yarn.py"]
    B --> B2["scaled_rope/modeling_llama_together_yarn.py"] 
    B --> B3["scaled_rope/configuration_llama.py"]
    
    C --> C1["finetune.py"]
    C --> C2["train.sh"]
    C --> C3["truncate.py"]
    
    D --> D1["eval.sh"]
    D --> D2["eval-harness.sh"]
    D --> D3["eval/perplexity.py"]
    D --> D4["eval/model_loader.py"]
```

### Key Files and Their Purpose

| File | Purpose |
|------|---------|
| `scaled_rope/modeling_llama_yarn.py` | Core implementation of YaRN's RoPE scaling for LLaMA |
| `scaled_rope/modeling_llama_together_yarn.py` | Extension for Together.ai's LLaMA variant |
| `scaled_rope/configuration_llama.py` | Configuration classes for YaRN parameters |
| `finetune.py` | Main script for fine-tuning models with YaRN |
| `train.sh` | Orchestrates the fine-tuning process |
| `eval.sh` | Script for running basic evaluations |
| `eval-harness.sh` | Script for evaluating with lm-evaluation-harness |
| `eval/perplexity.py` | Measures perplexity across different context lengths |

Sources: [README.md:61-75]()

## YaRN Core Implementation Classes

The core YaRN implementation contains several key classes that implement different RoPE scaling techniques:

```mermaid
graph TD
    A["YaRN Implementation"] --> B["RoPE Scaling Classes"]
    A --> C["Attention Implementations"]
    
    B --> B1["LlamaRotaryEmbedding"]
    B --> B2["LlamaLinearScalingRotaryEmbedding"]
    B --> B3["LlamaDynamicNTKScalingRotaryEmbedding"]
    B --> B4["LlamaYaRNScaledRotaryEmbedding"]
    B --> B5["LlamaDynamicYaRNScaledRotaryEmbedding"]
    
    C --> C1["LlamaAttention"]
    C --> C2["LlamaFlashAttention2"]
    C --> C3["LlamaSdpaAttention"]
```

Each class serves a specific purpose:
- `LlamaRotaryEmbedding`: Base RoPE implementation
- `LlamaLinearScalingRotaryEmbedding`: Simple linear scaling approach
- `LlamaNTKScalingRotaryEmbedding`: NTK-aware scaling method
- `LlamaYaRNScaledRotaryEmbedding`: Core YaRN implementation with interpolation
- `LlamaDynamicYaRNScaledRotaryEmbedding`: Dynamic version that adapts to input length

These implementations integrate with different attention mechanisms to provide efficient context extension.

## Contribution Areas

When contributing to YaRN, focus on these main areas:

### 1. Core Algorithm Improvements

- Enhancing RoPE scaling methods
- Optimizing performance on different hardware
- Improving numerical stability for extreme context lengths

### 2. Model Architecture Support

- Extending YaRN to new model architectures beyond LLaMA, Mistral, and SOLAR
- Integrating with other frameworks or libraries

### 3. Training Pipeline Enhancements

- Improving fine-tuning efficiency
- Supporting new training techniques
- Optimizing for different hardware configurations

### 4. Evaluation Extensions

- Adding new evaluation benchmarks for long context models
- Implementing visualization tools
- Analyzing model behavior at various context lengths

## Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Test Locally"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
```

1. **Fork the Repository**: Create your own fork of the YaRN repository
2. **Create a Branch**: Work on your changes in a dedicated branch
3. **Implement Changes**: Make your improvements or additions
4. **Test Locally**: Verify your changes with local testing
5. **Submit a Pull Request**: Include a detailed description of your changes
6. **Code Review**: Address any feedback from maintainers
7. **Merge**: Changes are merged into the main codebase

## Implementation Guidelines

### Modifying Core Algorithms

When modifying the YaRN implementation:

1. Understand the mathematical principles behind RoPE and YaRN scaling
2. Test your changes across multiple context lengths (8K, 32K, 64K, 128K)
3. Compare perplexity metrics with baseline implementations
4. Document the theoretical foundation of any algorithmic changes

### Extending to New Architectures

To add YaRN support for a new model architecture:

1. Create a new modeling file in the `scaled_rope/` directory
2. Adapt the YaRN scaling classes for the target architecture
3. Update configuration classes to include YaRN parameters
4. Implement compatible attention mechanisms
5. Test with both short and long context inputs
6. Evaluate against baseline models without YaRN scaling

## Training and Evaluation

### Training Process

YaRN models are trained using:

```bash
# Configure training with DeepSpeed
./train.sh
```

The training process uses the following datasets:
- For LLaMA models: `pg_books-tokenized-bos-eos-chunked-65536`
- For Mistral models: `yarn-train-tokenized-16k-mistral`

Sources: [README.md:56-66]()

### Evaluation Methods

To evaluate YaRN models:

```bash
# Basic evaluations
./eval.sh

# Benchmark evaluations with lm-evaluation-harness
./eval-harness.sh
```

When contributing new evaluation methods:
1. Follow the patterns in existing evaluation scripts
2. Include perplexity measurements at multiple context lengths
3. Compare against baseline models with standard RoPE
4. Document the evaluation methodology and results

Sources: [README.md:68-75]()

## Documentation Standards

When contributing to YaRN:

1. Add clear docstrings to all new functions and classes
2. Document parameters, return values, and exceptions
3. Include mathematical explanations for algorithmic changes
4. Update README.md for user-facing changes
5. Add usage examples where appropriate

## Reporting Issues

When reporting issues:

1. Provide a clear description of the problem
2. Include steps to reproduce the issue
3. Specify your environment details (Python version, frameworks, hardware)
4. Attach relevant logs or error messages

## License and Citation

YaRN is published under the Llama 2 license. When using or extending YaRN, please cite the paper:

```
@inproceedings{
      peng2024yarn,
      title={Ya{RN}: Efficient Context Window Extension of Large Language Models},
      author={Bowen Peng and Jeffrey Quesnelle and Honglu Fan and Enrico Shippole},
      booktitle={The Twelfth International Conference on Learning Representations},
      year={2024},
      url={https://openreview.net/forum?id=wHBfxhZu1u}
}
```

Sources: [README.md:77-88]()
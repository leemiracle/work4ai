<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 8 Community and Support · fetched 2026-11-26 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This document provides technical information about accessing support, engaging with the Liquid AI community, and contributing to the ecosystem. It covers official support channels, community projects, educational resources, and contribution guidelines for the Liquid AI Cookbook.

For information about getting started with the repository itself, see [Getting Started](). For details on specific example applications, see [Example Applications]().

---

## Overview

The Liquid AI Cookbook repository provides multiple channels for support, development, and community interaction. These resources span web infrastructure, model repositories, and local repository scripts.

### Community-to-Code Entity Mapping

The following diagram bridges natural language community entities and support channels with their concrete implementation paths and code entities in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_DOCS["Official Documentation"]
        NL_PLAYGROUND["Interactive Playground"]
        NL_DISCORD["Community Discord Server"]
        NL_ISSUES["GitHub Bug Reports"]
    end

    subgraph "CodeEntitySpace"
        README["README.md:1-30"]
        FINETUNE["finetuning/scripts/unsloth-sft-lfm2.5.py"]
        EXAMPLES["examples/ directory"]
        WEBGPU_DEMO["examples/vl-webgpu-demo/"]
    end

    NL_DOCS -->|"References API specs"| README
    NL_PLAYGROUND -->|"Demonstrates inference in"| EXAMPLES
    NL_DISCORD -->|"Drives pull requests via"| README
    NL_ISSUES -->|"Tracks code bugs in"| FINETUNE
    README -->|"Links models to"| WEBGPU_DEMO
```

Sources: [README.md:1-30](), [finetuning/scripts/unsloth-sft-lfm2.5.py:1-39]()

---

## Official Support Channels

### Documentation
Technical documentation is hosted at `docs.liquid.ai` and covers model specifications, API references, and deployment guides.
Sources: [README.md:9]()

### Playground
The Liquid AI Playground (`playground.liquid.ai`) provides an interactive environment for testing LFM models (`Base`, `Instruct`, `Thinking`, `Tool`) without local setup.
Sources: [README.md:8]()

### LEAP SDK Documentation
Mobile-specific documentation at `leap.liquid.ai` covers the LEAP Edge SDK for Android (`Kotlin`) and iOS (`Swift`) integration.
Sources: [README.md:10,61]()

### Discord Community
The official Discord server (`discord.com/invite/liquid-ai`) provides real-time support, announcements, and direct engineering access.
Sources: [README.md:13,29](), [examples/vl-webgpu-demo/README.md:3](), [examples/audio-webgpu-demo/README.md:3]()

---

## Community Engagement and Built-with-LFM Projects

### Technical Deep Dives
Regular recorded sessions cover advanced implementation topics, walking contributors through code layout and inference tuning.
Sources: [README.md:27]()

### Built with LFM and Community Projects
The repository tracks third-party applications and community projects that integrate LFM models as an inference backend:
- **Third-Party Apps**: Commercial or external integrations powered by LFM models [README.md:25]().
- **Community Projects**: Open-source contributions and community-led implementations [README.md:26]().

Sources: [README.md:25-26]()

---

## Contribution Guidelines and Workflow

### Contribution Architecture

The contribution lifecycle moves from natural language task definitions to code modifications, script validations, and pull request integration.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_IDEA["Feature Proposal / Bug Fix"]
        NL_REVIEW["Maintainer Review"]
    end

    subgraph "CodeEntitySpace"
        FORK["git clone / fork repo<br/>README.md:28"]
        DEV["Implement Script<br/>finetuning/scripts/"]
        TEST["Run Validation<br/>torch.cuda.is_available()"]
        PR["Submit Pull Request<br/>README.md:28"]
    end

    NL_IDEA --> FORK
    FORK --> DEV
    DEV --> TEST
    TEST --> PR
    PR --> NL_REVIEW
```

Sources: [README.md:28](), [finetuning/scripts/unsloth-sft-lfm2.5.py:58-70]()

### Adding a Fine-Tuning Script
When contributing fine-tuning examples, scripts must conform to the architectural pattern established in `finetuning/scripts/unsloth-sft-lfm2.5.py`.

Key requirements for new scripts:
- **Dependency Management**: Use inline script metadata for `uv` compatibility [finetuning/scripts/unsloth-sft-lfm2.5.py:1-12]().
- **Argument Parsing**: Implement `parse_args()` to handle model paths, datasets, and training hyperparameters [finetuning/scripts/unsloth-sft-lfm2.5.py:72-212]().
- **Hardware Validation**: Include checks for CUDA availability using `check_cuda()` and `torch.cuda.is_available()` [finetuning/scripts/unsloth-sft-lfm2.5.py:58-70]().
- **Documentation**: Provide clear CLI examples in the docstring for local and cloud execution [finetuning/scripts/unsloth-sft-lfm2.5.py:19-39]().

Sources: [finetuning/scripts/unsloth-sft-lfm2.5.py:1-212]()

### Contributing WebGPU Demos
WebGPU demos should follow the modular structure found in the `vl-webgpu-demo`:
- **Inference Pipeline**: Logic separated into `infer.js` and `webgpu-inference.js` [examples/vl-webgpu-demo/README.md:132-135]().
- **Configuration**: Model URLs and quantization options in `config.js` [examples/vl-webgpu-demo/README.md:131]().
- **Build System**: Use `Vite` for bundling and `npm` for task management [examples/vl-webgpu-demo/README.md:126,143-168]().

Sources: [examples/vl-webgpu-demo/README.md:124-168]()

---

## Support Resources Matrix

| Need | Primary Channel | Implementation Pointer |
|------|----------------|-------------------|
| Model API questions | Documentation | [README.md:9]() |
| Bug reports | GitHub Issues | [README.md:29]() |
| Fine-tuning help | Discord / Scripts | [finetuning/scripts/unsloth-sft-lfm2.5.py:1-39]() |
| Model testing | Playground | [README.md:8]() |
| Mobile SDK help | LEAP docs | [README.md:10,61]() |
| Community Showcase | Discord / README | [README.md:26]() |
| WebGPU/Browser help | Hugging Face Spaces | [examples/vl-webgpu-demo/README.md:9]() |

Sources: [README.md:8-13,25-30](), [examples/vl-webgpu-demo/README.md:1-10]()

---


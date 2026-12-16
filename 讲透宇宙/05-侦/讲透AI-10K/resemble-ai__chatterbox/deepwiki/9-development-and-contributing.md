<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 9 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install_check.yml](.github/workflows/install_check.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides guidance for developers who want to contribute to the Chatterbox TTS system, including development environment setup, project structure understanding, and contribution workflows. This covers the technical aspects of working with the codebase and submitting improvements.

For information about using the system as an end user, see the **Getting Started** page.

## Purpose and Scope

This document covers the development environment setup, project architecture from a contributor perspective, code organization, and guidelines for making contributions to the Chatterbox TTS repository. It includes information about the build system, testing procedures, and the overall development workflow.

## License and Legal

The Chatterbox TTS system is released under the MIT License, providing broad permissions for use, modification, and distribution.

**License Details**
- **License Type**: MIT License
- **Copyright**: (c) 2025 Resemble AI
- **Permissions**: Commercial use, modification, distribution, private use
- **Limitations**: No warranty, no liability
- **Requirements**: Include license and copyright notice

All contributions to the project will be licensed under the same MIT License terms.

**Sources**: [LICENSE:1-21]()

## Development Environment Setup

### Prerequisites and System Requirements

Chatterbox TTS is developed and tested on Python 3.10 or higher. The project supports Linux, macOS (including Apple Silicon via MPS), and Windows.

**Sources**: [pyproject.toml:6](), [.github/workflows/install_check.yml:16-19]()

### Installation from Source

For development, install from source to enable code modifications:

```bash
# Clone the repository
git clone https://github.com/resemble-ai/chatterbox.git
cd chatterbox

# Install in editable mode
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing you to modify code without reinstalling. The CI environment uses this method to verify the installation process.

**Sources**: [.github/workflows/install_check.yml:21-23]()

### Dependency Management

All dependencies are defined in `pyproject.toml`. The project uses version pinning for core deep learning libraries to ensure stability.

**Core Dependencies**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.6.0 | Deep learning framework (2.9.0+ for Python 3.14+) |
| `torchaudio` | 2.6.0 | Audio processing utilities |
| `transformers` | 5.2.0 | Model backbone architectures |
| `diffusers` | 0.29.0 | Flow matching and diffusion utilities |
| `librosa` | 0.11.0 | Audio loading and analysis |
| `resemble-perth` | master | Neural watermarking |
| `s3tokenizer` | - | Speech token extraction |
| `conformer` | 0.3.2 | S3Gen encoder architecture |
| `safetensors` | 0.5.3 | Model weight serialization |

**Sources**: [pyproject.toml:11-32]()

## Project Structure

### Directory Layout

The repository follows a standard Python package structure with source code in `src/`.

```
chatterbox/
├── src/chatterbox/          # Main package source
│   ├── tts.py               # ChatterboxTTS implementation
│   ├── tts_turbo.py         # ChatterboxTurboTTS implementation
│   ├── mtl_tts.py           # ChatterboxMultilingualTTS implementation
│   ├── vc.py                # ChatterboxVC implementation
│   ├── models/              # Model architectures
│   │   ├── t3/              # T3 (Token-to-Token) logic
│   │   ├── s3gen/           # S3Gen (Token-to-Waveform) logic
│   │   └── voice_encoder/   # Speaker embedding logic
│   ├── tokenizers/          # Text processing
│   └── utils/               # Shared utilities
├── gradio_tts_app.py        # Gradio UI for standard TTS
├── gradio_tts_turbo_app.py  # Gradio UI for Turbo TTS
├── multilingual_app.py      # Gradio UI for Multilingual TTS
├── voice_conversion_app.py  # Gradio UI for Voice Conversion
├── pyproject.toml           # Package metadata
└── LICENSE                  # MIT License file
```

**Sources**: [pyproject.toml:42-43](), [LICENSE:1-21]()

## Core System Architecture for Contributors

### Code-Level Architecture Map

Contributors should understand how the high-level API classes interact with the underlying model implementations.

**Diagram: API to Implementation Mapping**

```mermaid
graph TB
    subgraph "Public API Layer (src/chatterbox/)"
        ChatterboxTTS["ChatterboxTTS (tts.py)"]
        ChatterboxTurboTTS["ChatterboxTurboTTS (tts_turbo.py)"]
        ChatterboxMultilingualTTS["ChatterboxMultilingualTTS (mtl_tts.py)"]
        ChatterboxVC["ChatterboxVC (vc.py)"]
    end
    
    subgraph "Model Components (src/chatterbox/models/)"
        T3["T3 Model (t3/model.py)"]
        S3Gen["S3Gen Model (s3gen/model.py)"]
        VoiceEncoder["VoiceEncoder (voice_encoder/model.py)"]
    end
    
    subgraph "Logic & Config"
        T3Config["T3Config (t3/config.py)"]
        S3Token2Mel["S3Token2Mel (s3gen/model.py)"]
        HiFTGenerator["HiFTGenerator (s3gen/hift_generator.py)"]
    end
    
    ChatterboxTTS --> T3
    ChatterboxTTS --> S3Gen
    ChatterboxTTS --> VoiceEncoder
    
    ChatterboxTurboTTS --> T3
    ChatterboxTurboTTS --> S3Gen
    
    ChatterboxMultilingualTTS --> T3
    
    ChatterboxVC --> S3Gen
    ChatterboxVC --> VoiceEncoder
    
    T3 --> T3Config
    S3Gen --> S3Token2Mel
    S3Gen --> HiFTGenerator
```

**Sources**: [src/chatterbox/tts.py:1-20](), [src/chatterbox/models/t3/model.py:1-15](), [src/chatterbox/models/s3gen/model.py:1-10]()

### Data Flow Architecture

The following diagram illustrates the data flow from input text to output audio, mapping the stages to specific code entities.

**Diagram: Pipeline Data Flow**

```mermaid
graph LR
    subgraph "Input Processing"
        Text["Input Text"]
        Ref["Reference Audio"]
    end

    subgraph "Tokenization & Encoding"
        Tokenizer["EnTokenizer / MTLTokenizer"]
        VEnc["VoiceEncoder.encode()"]
    end

    subgraph "Generation Pipeline"
        T3Gen["T3.generate_ar()"]
        S3GenProc["S3Gen.token2wav()"]
    end

    Text --> Tokenizer
    Ref --> VEnc
    Tokenizer --> T3Gen
    VEnc --> T3Gen
    T3Gen --> S3GenProc
    S3GenProc --> Out["Final Waveform"]
```

**Sources**: [src/chatterbox/tts.py:80-120](), [src/chatterbox/models/t3/model.py:280-320](), [src/chatterbox/models/s3gen/model.py:400-450]()

## Testing and Validation

### Automated Installation Check
The project uses GitHub Actions to verify that the package can be installed on a clean environment.

**Sources**: [.github/workflows/install_check.yml:1-24]()

### Development Testing Procedures
When modifying the codebase, developers should verify functionality across the following areas:

1.  **Inference Integrity**: Run `example_tts.py` or `example_vc.py` to ensure the core pipeline produces audible speech without errors.
2.  **UI Verification**: Launch the Gradio apps (e.g., `gradio_tts_app.py`) to verify that parameter changes (CFG weight, exaggeration) behave as expected.
3.  **Device Support**: Verify that the code runs on the target device (CPU, CUDA, or MPS) by passing the `device` argument to `from_pretrained`.

## Contribution Guidelines

### Code Standards
- Use type hints for all function signatures.
- Follow the existing directory structure for new models or utilities.
- Ensure all new dependencies are added to `pyproject.toml` with appropriate version constraints.

### Submitting Changes
1.  **Fork the Repository**: Create a personal fork of `resemble-ai/chatterbox`.
2.  **Create a Feature Branch**: Use descriptive names for branches (e.g., `feat/add-new-tokenizer`).
3.  **Verify CI**: Ensure the `Test Installation` workflow passes on your branch.
4.  **Submit a Pull Request**: Provide a detailed description of the changes and any performance or quality impacts.

**Sources**: [.github/workflows/install_check.yml:1-10](), [pyproject.toml:1-10]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo jianfch/stable-ts · page 8 Development and Maintenance · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [stable_whisper/_version.py](stable_whisper/_version.py)
- [stable_whisper/whisper_word_level/__init__.py](stable_whisper/whisper_word_level/__init__.py)
- [stable_whisper/whisper_word_level/mlx_whisper.py](stable_whisper/whisper_word_level/mlx_whisper.py)

</details>



This document provides essential information for developers who want to contribute to or extend the stable-ts library. It covers the development environment setup, project structure, dependency management, and compatibility considerations. For specific information about testing procedures, see [Testing](#7.1), and for version history, see [Version History and Changelog](#7.2).

## Development Environment Setup

Setting up a development environment for stable-ts requires understanding its dependencies and structure. The project is designed with modularity in mind, allowing for compatibility with multiple Whisper implementations.

### Basic Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/jianfch/stable-ts.git
   cd stable-ts
   ```

2. Install in development mode with all extras:
   ```bash
   pip install -e ".[fw,hf,mlx]"
   ```

This installs the package in editable mode with all optional dependencies for different model backends.

Sources: [setup.py:15-50]()

### Dependency Structure

stable-ts maintains a flexible dependency structure with core requirements and optional extras that enable different Whisper backends.

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["numpy"]
        B["torch"]
        C["torchaudio"]
        D["tqdm"]
        E["openai-whisper"]
    end
    
    subgraph "Optional Extras"
        F["faster-whisper [fw]"]
        G["transformers [hf]"]
        H["optimum [hf]"]
        I["accelerate [hf]"]
        J["mlx-whisper [mlx]"]
    end
    
    K["stable-ts Developer"] --> L["Development Installation"]
    L --> M["Core + Selected Extras"]
    M --> A & B & C & D & E
    M -.-> F & G & H & I & J
```

Sources: [setup.py:26-45]()

## Project Structure Overview

The stable-ts project is structured to maintain flexibility across different Whisper implementations while providing enhanced timestamp functionality.

### Core Architecture for Developers

```mermaid
classDiagram
    class "WhisperCompatibility" {
        +warn_compatibility_issues()
        +get_valid_language()
        +get_tokenizer()
        +as_vanilla()
    }
    
    class "ModelWrappers" {
        +Original Whisper
        +Faster-Whisper
        +HF Whisper
        +MLX Whisper
    }
    
    class "Core Functionality" {
        +Alignment System
        +Timestamp Refinement
        +Stabilization
    }
    
    class "Developer" {
        +Extends Functionality
        +Fixes Bugs
        +Improves Performance
    }
    
    "Developer" --> "WhisperCompatibility": Manages
    "Developer" --> "ModelWrappers": Extends
    "Developer" --> "Core Functionality": Enhances
    "ModelWrappers" --> "WhisperCompatibility": Uses
    "Core Functionality" --> "ModelWrappers": Builds on
```

Sources: [stable_whisper/whisper_compatibility.py:1-352]()

## Dependency Management

stable-ts is designed to work with multiple versions of Whisper and related libraries. Understanding how dependencies are managed is crucial for development.

### Core and Optional Dependencies

The package uses a modular approach to dependencies:

| Dependency Type | Package(s) | Purpose |
|----------------|------------|---------|
| Core | numpy, torch, torchaudio, tqdm, openai-whisper | Basic functionality |
| Faster-Whisper | faster-whisper | CTranslate2-based optimized inference |
| Hugging Face | transformers, optimum, accelerate | HF implementation support |
| MLX | mlx-whisper | Apple Silicon optimization |

When developing, you can install specific extras based on which implementation you're working with:

```bash
# For Faster-Whisper development
pip install -e ".[fw]"

# For Hugging Face Whisper development
pip install -e ".[hf]"

# For MLX Whisper development
pip install -e ".[mlx]"
```

Sources: [setup.py:26-45]()

## Whisper Compatibility Management

A critical aspect of development for stable-ts is managing compatibility with different Whisper implementations and versions.

### Compatibility Framework

```mermaid
flowchart LR
    A["Developer Changes"] --> B{"Compatibility Check"}
    B -- "Compatible" --> C["Merge"]
    B -- "Incompatible" --> D["Fix Compatibility"]
    D --> B
    
    subgraph "Compatibility Layer"
        E["whisper_compatibility.py"]
        F["Version Checks"]
        G["API Adapters"]
        H["Feature Detection"]
    end
    
    B --> E
    E --- F
    E --- G
    E --- H
```

The compatibility layer manages differences between various Whisper implementations and versions, providing a unified interface for the core functionality.

Sources: [stable_whisper/whisper_compatibility.py:1-352]()

### Version Compatibility

stable-ts maintains compatibility with specific versions of the OpenAI Whisper package. Current compatible versions include:

- 20230314
- 20230918
- 20231105
- 20231106
- 20231117
- 20240927
- 20240930

When developing, be aware of these version constraints and test against supported versions.

Sources: [stable_whisper/whisper_compatibility.py:11-20]()

## Code Architecture for Developers

Understanding the code architecture is essential for effective development. The following diagram shows the key components and their relationships from a developer's perspective.

```mermaid
graph TD
    subgraph "Developer Interface"
        A["Extension Points"]
        B["API Surface"]
        C["CLI Entry Point"]
    end
    
    subgraph "Core Components"
        D["WhisperResult"]
        E["Alignment System"]
        F["Timestamp Refinement"]
        G["Model Integration"]
    end
    
    subgraph "Compatibility Layer"
        H["whisper_compatibility.py"]
        I["Model Adapters"]
    end
    
    A --> D & E & F & G
    B --> D & E & F
    C --> B
    G --> H
    H --> I
    
    classDef default width:150px;
```

Key extension points for developers include:

1. Adding support for new ASR models
2. Improving alignment algorithms
3. Enhancing timestamp refinement methods
4. Adding new output formats

Sources: [stable_whisper/whisper_compatibility.py:1-352](), [setup.py:15-50]()

## Contributing Guidelines

When contributing to stable-ts, keep these key considerations in mind:

1. **Whisper Compatibility**: Ensure changes maintain compatibility with supported Whisper versions
2. **Model Agnosticism**: Code should work across different model implementations when possible
3. **Error Handling**: Provide graceful fallbacks when specific implementations aren't available
4. **Documentation**: Include clear docstrings and update relevant documentation

### Development Workflow

```mermaid
sequenceDiagram
    participant D as Developer
    participant G as Git Repository
    participant C as CI System
    participant P as PyPI
    
    D->>D: Set up development environment
    D->>D: Make changes
    D->>D: Run local tests
    D->>G: Submit pull request
    G->>C: Run CI tests
    C-->>G: Report test results
    G-->>D: Review feedback
    D->>D: Address feedback
    D->>G: Update PR
    G->>G: Merge PR
    G->>P: Release new version
```

## Common Development Tasks

### Adding Support for a New Model Backend

To add support for a new ASR model backend:

1. Create a new adapter in the whisper_word_level module
2. Implement the necessary conversion between the model's output format and the WhisperResult structure
3. Add appropriate dependency management in setup.py
4. Ensure compatibility with existing timestamp refinement methods

### Extending the CLI

The command-line interface is defined through an entry point in setup.py:

```python
entry_points={
    "console_scripts": ["stable-ts=stable_whisper.whisper_word_level:cli"],
}
```

To extend the CLI, modify the cli function in the whisper_word_level module to add new options and functionality.

Sources: [setup.py:46-48]()

## Conclusion

Development for stable-ts requires understanding its modular architecture, dependency management, and compatibility considerations. By following the guidelines in this document and leveraging the flexible architecture, you can effectively contribute to or extend the library.

For specific information about testing procedures, see [Testing](#7.1), and for version history and changelog details, see [Version History and Changelog](#7.2).

---


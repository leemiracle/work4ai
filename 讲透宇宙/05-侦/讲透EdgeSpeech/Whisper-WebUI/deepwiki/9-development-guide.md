<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 9 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [modules/whisper/insanely_fast_whisper_inference.py](modules/whisper/insanely_fast_whisper_inference.py)
- [modules/whisper/whisper_Inference.py](modules/whisper/whisper_Inference.py)
- [modules/whisper/whisper_factory.py](modules/whisper/whisper_factory.py)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the Whisper-WebUI project. It covers development environment setup, project structure, modification guidelines, testing procedures, and contribution workflow.

For user installation and usage instructions, please refer to the [Overview](#1) and [Installation Options](#1.1) pages.

## Setting Up Development Environment

### Prerequisites

Before beginning development, ensure you have the following installed:

- Git
- Python (3.10 - 3.12)
- FFmpeg
- CUDA Toolkit (for GPU acceleration, optional)

### Local Development Setup

1. Clone the repository:
```bash
git clone https://github.com/jhj0517/Whisper-WebUI.git
cd Whisper-WebUI
```

2. Configure your environment based on your hardware:
   - Review `requirements.txt` and modify the `--extra-index-url` line to match your device
   - Default is for Nvidia GPUs with CUDA 12.4
   - For Intel GPUs, use the Intel URL
   - For different CUDA versions, select the appropriate URL

3. Set up a virtual environment:
```bash
# For Windows
python -m venv venv
venv\Scripts\activate

# For macOS/Linux
python -m venv venv
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the application:
```bash
python app.py
```

### Docker Development Setup

For development with Docker:

1. Build the Docker image:
```bash
docker compose build
```

2. Run the container:
```bash
docker compose up
```

This provides a consistent development environment with all dependencies pre-configured.

Sources: [README.md:41-73](), [requirements.txt:1-25](), [Dockerfile:1-35]()

## Project Architecture

The Whisper-WebUI project is organized into several key components with clearly defined interfaces to facilitate extension and customization.

```mermaid
graph TD
    subgraph "Project Architecture"
        App["App Class
        (Main Orchestrator)"]
        
        App --> WF["WhisperFactory"]
        App --> TVad["VAD Service"]
        App --> TBgm["BGM Separation"]
        App --> TDiar["Diarization Service"]
        App --> TTrans["Translation Services"]
        
        WF --> TP["Transcription Pipeline"]
        
        TP --> |"implements"| W1["Whisper"]
        TP --> |"implements"| W2["Faster Whisper"]
        TP --> |"implements"| W3["Insanely Fast Whisper"]
        
        TTrans --> |"implements"| NLLB["NLLB Model"]
        TTrans --> |"implements"| DeepL["DeepL API"]
        
        App --> UI["Gradio Web Interface"]
    end
```

### Core Components

Each component in the system is designed to be modular and extensible, with clear interfaces for integration:

| Component | Description | Extension Point |
|-----------|-------------|----------------|
| App Class | Central orchestrator | Command-line arguments |
| Whisper Factory | Creates transcription implementations | Adding new Whisper variants |
| Transcription Pipeline | Base class for transcription | Implementing custom pipelines |
| VAD Service | Detects speech segments | Custom VAD implementation |
| BGM Separator | Removes background music | Custom separation algorithms |
| Diarizer | Identifies speakers | Custom diarization approaches |
| Translation | Translates text | New translation services |
| Gradio UI | Web interface | UI customization |

Sources: [README.md:11-35]()

## Development Workflow

Follow this workflow when contributing to the project:

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Branch["Create Feature Branch"]
    Branch --> Modify["Make Code Changes"]
    Modify --> Test["Run Tests"]
    Test -->|"Tests Pass"| PR["Create Pull Request"]
    Test -->|"Tests Fail"| Modify
    PR --> CI["Continuous Integration"]
    CI -->|"CI Passes"| Review["Code Review"]
    CI -->|"CI Fails"| Modify
    Review -->|"Approved"| Merge["Merge to Main"]
    Review -->|"Changes Requested"| Modify
```

### Making Changes

1. Create a new branch for your feature or fix:
```bash
git checkout -b feature/your-feature-name
```

2. Implement your changes following the project's architecture

3. Test your changes locally

4. Commit with descriptive messages:
```bash
git commit -m "Add feature: description of changes"
```

5. Push your branch and create a pull request

Sources: [.github/workflows/ci.yml:1-102]()

## Testing Framework

The project uses pytest for testing across multiple Python versions and configurations.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        RunTests["pytest"] --> MainTests["Main Application Tests"]
        RunTests --> BackendTests["Backend API Tests"]
        RunTests --> ShellTests["Shell Script Tests"]
        
        MainTests --> TranscriptionTests["Transcription Tests"]
        MainTests --> AudioProcessingTests["Audio Processing Tests"]
        MainTests --> TranslationTests["Translation Tests"]
        
        BackendTests --> APIEndpointTests["API Endpoint Tests"]
        BackendTests --> TaskManagementTests["Task Management Tests"]
        
        CI["Continuous Integration"]
        CI --> |"Runs"| MatrixTest["Test Matrix"]
        MatrixTest --> Python310["Python 3.10"]
        MatrixTest --> Python311["Python 3.11"] 
        MatrixTest --> Python312["Python 3.12"]
    end
```

### Running Tests

To run all tests:
```bash
python -m pytest tests
```

For backend API tests:
```bash
python -m pytest backend/tests
```

### Adding New Tests

When implementing new features:
1. Create corresponding test files
2. Cover both successful execution and edge cases
3. Mock external dependencies when appropriate
4. Test across multiple Python versions if possible

Sources: [.github/workflows/ci.yml:15-71]()

## Extending Core Components

The system is designed to be extended through clear inheritance and interface patterns.

### Adding a New Whisper Implementation

```mermaid
classDiagram
    class BaseTranscriptionPipeline {
        <<abstract>>
        +transcribe()
        +update_model()
        +run()
        +transcribe_file()
        +transcribe_youtube()
        +transcribe_mic()
        +offload()
    }
    
    class WhisperInference {
        +transcribe()
        +update_model()
    }
    
    class FasterWhisperInference {
        +transcribe()
        +update_model()
    }
    
    class InsanelyFastWhisperInference {
        +transcribe()
        +update_model()
    }
    
    class YourCustomImplementation {
        +transcribe()
        +update_model()
    }
    
    BaseTranscriptionPipeline <|-- WhisperInference
    BaseTranscriptionPipeline <|-- FasterWhisperInference
    BaseTranscriptionPipeline <|-- InsanelyFastWhisperInference
    BaseTranscriptionPipeline <|-- YourCustomImplementation
    
    class WhisperFactory {
        +create_whisper_inference()
    }
    
    WhisperFactory ..> WhisperInference : creates
    WhisperFactory ..> FasterWhisperInference : creates
    WhisperFactory ..> InsanelyFastWhisperInference : creates
    WhisperFactory ..> YourCustomImplementation : creates
```

To add a new Whisper implementation:
1. Create a new class that inherits from `BaseTranscriptionPipeline`
2. Implement required methods: `transcribe()`, `update_model()`, etc.
3. Update the `WhisperFactory` class to recognize and create your implementation

### Adding a New Translation Service

```mermaid
classDiagram
    class TranslationBase {
        <<abstract>>
        +translate()
        +update_model()
    }
    
    class NLLBInference {
        +translate()
        +update_model()
    }
    
    class DeepLAPI {
        +translate_deepl()
    }
    
    class YourTranslationService {
        +translate()
        +update_model()
    }
    
    TranslationBase <|-- NLLBInference
    TranslationBase <|-- YourTranslationService
```

To add a new translation service:
1. Create a class that implements the translation interface
2. Implement required methods
3. Integrate it into the App class

Sources: [README.md:11-31]()

## Code Style and Standards

Follow these guidelines when contributing code:

- Adhere to PEP 8 style guidelines
- Use descriptive variable and function names
- Include docstrings for all functions and classes
- Write meaningful commit messages
- Add appropriate tests for new features
- Update documentation for user-facing changes

## Documentation

When adding features or making significant changes:

1. Update relevant documentation
2. Add docstrings to new functions and classes
3. Consider adding a new wiki page for major features
4. Update the README.md if necessary

## Building with Docker

Docker provides a consistent environment for development and deployment:

### Development Build

```bash
docker compose build
docker compose up
```

### Production Build

```bash
docker build -t whisper-webui:latest .
docker run -p 7860:7860 whisper-webui:latest
```

Docker configurations map volumes for persistent storage of models and outputs:
- `/Whisper-WebUI/models`: Stores model files
- `/Whisper-WebUI/outputs`: Stores generated outputs

Sources: [Dockerfile:1-35](), [.dockerignore:1-11]()

## Troubleshooting Common Issues

### GPU/CUDA Issues

- Ensure compatible CUDA versions between PyTorch and your GPU drivers
- Modify the `--extra-index-url` in requirements.txt to match your CUDA version
- For CPU-only usage, use the appropriate URL in requirements.txt

### Memory Usage

Each Whisper implementation has different memory requirements:

| Implementation | Precision | Beam Size | Max GPU Memory | Max CPU Memory |
|----------------|-----------|-----------|---------------|----------------|
| openai/whisper | fp16 | 5 | 11325MB | 9439MB |
| faster-whisper | fp16 | 5 | 4755MB | 3244MB |

Consider using faster-whisper for better memory efficiency.

### Model Loading Errors

- Check that model files are in the correct directory structure
- For custom models, place them in `models/Whisper/` corresponding to the implementation
- For Hugging Face models, use the repository ID in the UI dropdown

Sources: [README.md:102-118]()

## License and Contribution Terms

Whisper-WebUI is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same terms.

Sources: [LICENSE:1-202]()

---

The development guide presented above provides a comprehensive overview for contributors to the Whisper-WebUI project. By following these guidelines, developers can effectively extend and improve the system while maintaining its architecture and quality standards.
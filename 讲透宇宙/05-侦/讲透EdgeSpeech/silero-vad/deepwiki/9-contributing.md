<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 9 Contributing · fetched 2026-11-25 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This page outlines how to contribute to the Silero Voice Activity Detection (VAD) project. Whether you're fixing bugs, adding language integrations, improving documentation, or enhancing the core functionality, this guide will help you understand the contribution process.

For information on using Silero VAD, see the [Home](#1) and [Basic Usage](#4) pages. For technical details about the model architecture, see the [Architecture](#2) page.

## Ways to Contribute

There are many ways to contribute to the Silero VAD project, regardless of your technical expertise:

| Contribution Type | Description | Suitable For |
|-------------------|-------------|--------------|
| Bug Reports | Report issues you encounter when using Silero VAD | All users |
| Feature Requests | Suggest new features or improvements | All users |
| Documentation | Improve or expand documentation | Users familiar with the project |
| Code Examples | Add or enhance examples in various languages | Developers |
| Core Functionality | Improve the main VAD model or utilities | Experienced contributors |
| Testing | Validate functionality across environments | Developers |

Sources: [README.md:146-153](), [.github/ISSUE_TEMPLATE/bug_report.md:1-52](), [.github/ISSUE_TEMPLATE/feature_request.md:1-27]()

## Contribution Workflow

The general process for contributing to Silero VAD follows these steps:

```mermaid
flowchart LR
    subgraph "Preparation"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Set Up Environment"]
    end
    
    subgraph "Development"
        C --> D["Create Branch"]
        D --> E["Make Changes"]
        E --> F["Test Changes"]
        F --> G["Commit Changes"]
    end
    
    subgraph "Submission"
        G --> H["Push to Fork"]
        H --> I["Create Pull Request"]
        I --> J["Address Feedback"]
        J --> K["Merged!"]
    end
```

Sources: [README.md:1-179]()

## Repository Structure

Understanding the repository structure is essential for effective contributions. The following diagram shows the key directories and files mapped to their contribution areas:

**Repository Structure by Contribution Area**

```mermaid
graph TD
    subgraph "Core Python Package - src/silero_vad/"
        A["__init__.py<br/>load_silero_vad function"]
        B["utils.py<br/>read_audio, save_audio, collect_chunks"]
        C["utils_vad.py<br/>get_speech_timestamps, VADIterator"]
        D["model.py<br/>OnnxWrapper class"]
    end
    
    subgraph "Model Assets - files/"
        E["silero_vad.onnx<br/>ONNX runtime model"]
        F["silero_vad.jit<br/>TorchScript model"] 
    end
    
    subgraph "Build & Distribution"
        G["pyproject.toml<br/>Project configuration"]
        H["hubconf.py<br/>torch.hub integration"]
    end
    
    subgraph "Language Examples - examples/"
        I["cpp/<br/>ONNX Runtime + LibTorch"]
        J["go/<br/>ONNX Runtime bindings"]
        K["java*/<br/>JNI implementations"]
        L["csharp/<br/>.NET ONNX Runtime"]
        M["rust-example/<br/>ort crate usage"]
        N["haskell/<br/>Functional approach"]
    end
    
    subgraph "Development Tools"
        O["datasets/<br/>Training data structure"]
        P["tuning/<br/>Model optimization"]
        Q[".github/<br/>Issue templates, workflows"]
    end
    
    A --> E
    A --> F
    B --> C
    C --> D
    G --> A
    H --> A
```

**Key Contribution Areas by File Path**

| Area | Primary Files | Key Classes/Functions |
|------|---------------|----------------------|
| Core VAD Logic | `src/silero_vad/utils_vad.py` | `get_speech_timestamps`, `VADIterator` |
| Audio Processing | `src/silero_vad/utils.py` | `read_audio`, `save_audio`, `collect_chunks` |
| Model Loading | `src/silero_vad/__init__.py`, `src/silero_vad/model.py` | `load_silero_vad`, `OnnxWrapper` |
| Package Distribution | `pyproject.toml`, `hubconf.py` | Project metadata, torch.hub functions |
| Language Bindings | `examples/*/` | Platform-specific implementations |

Sources: [pyproject.toml:1-36](), [src/silero_vad/__init__.py](), [src/silero_vad/utils.py](), [src/silero_vad/utils_vad.py]()

## Setting Up Your Development Environment

Before contributing code, set up your development environment according to the project specifications defined in `pyproject.toml`:

**Development Environment Requirements**

```mermaid
flowchart TD
    subgraph "System Requirements"
        A["Python ≥3.8<br/>(3.8-3.12 supported)"]
        B["1GB+ RAM"]
        C["CPU with AVX/AVX2/AVX-512"]
    end
    
    subgraph "Core Dependencies - pyproject.toml"
        D["torch≥1.12.0<br/>Deep learning framework"]
        E["torchaudio≥0.12.0<br/>Audio I/O operations"]
        F["onnxruntime≥1.16.1<br/>Cross-platform inference"]
    end
    
    subgraph "Audio Backend (choose one)"
        G["FFmpeg<br/>Recommended for most users"]
        H["sox_io<br/>Linux/Unix systems"]
        I["soundfile<br/>Pure Python option"]
    end
    
    subgraph "Development Tools"
        J["Git<br/>Version control"]
        K["Text Editor/IDE<br/>Code editing"]
        L["Terminal<br/>Command line access"]
    end
    
    A --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

**Installation Steps**

1. **Fork and Clone Repository**:
   ```bash
   git clone https://github.com/your-username/silero-vad.git
   cd silero-vad
   ```

2. **Set Up Python Environment**:
   ```bash
   # Create virtual environment (recommended)
   python -m venv silero-dev
   source silero-dev/bin/activate  # Windows: silero-dev\Scripts\activate
   ```

3. **Install Dependencies from pyproject.toml**:
   ```bash
   # Install core dependencies
   pip install torch>=1.12.0 torchaudio>=0.12.0 onnxruntime>=1.16.1
   
   # Install in development mode
   pip install -e .
   ```

4. **Install Audio Backend**:
   ```bash
   # Option 1: FFmpeg (recommended)
   conda install -c conda-forge 'ffmpeg<7'
   
   # Option 2: sox_io (Linux/Unix)
   sudo apt-get install sox libsox-fmt-all
   
   # Option 3: soundfile
   pip install soundfile
   ```

5. **Verify Installation**:
   ```bash
   python -c "import silero_vad; print('Installation successful')"
   ```

**Testing Your Setup**

Run basic functionality tests to ensure your environment is working:

```bash
# Test model loading
python -c "
import silero_vad
model, utils = silero_vad.load_silero_vad()
print('Model loaded successfully')
"

# Test audio processing
python -c "
import silero_vad
wav = silero_vad.read_audio('path/to/test.wav')  # Use your test file
print(f'Audio loaded: {wav.shape}')
"
```

Sources: [pyproject.toml:12-31](), [README.md:34-59]()

## Reporting Issues

### Bug Reports

When reporting bugs, please use the bug report template and include:

1. A clear description of the issue
2. Steps to reproduce
3. Expected behavior
4. Environment information (OS, Python version, PyTorch version, etc.)
5. Any relevant code samples or error messages

To report a bug, create a new issue using the bug report template in the GitHub repository.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-52]()

### Feature Requests

When requesting features, please use the feature request template and include:

1. A clear description of the proposed feature
2. The motivation behind the feature
3. Potential implementation approaches
4. Alternative solutions you've considered

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-27]()

### Questions and Support

For general questions or support:

1. First, check the [wiki](https://github.com/snakers4/silero-models/wiki) to see if your question is already answered
2. If not, create a new issue using the questions/help/support template

Sources: [.github/ISSUE_TEMPLATE/questions---help---support.md:1-12]()

## Code Contributions

### Core Components

When contributing to core components, focus on the specific modules and their responsibilities:

**Core Module Structure and Contribution Areas**

```mermaid
flowchart TD
    subgraph "src/silero_vad/__init__.py"
        A["load_silero_vad()<br/>Main entry point"]
        B["torch.hub integration<br/>Hub loading functions"]
    end
    
    subgraph "src/silero_vad/utils_vad.py"
        C["get_speech_timestamps()<br/>Batch processing"]
        D["VADIterator class<br/>Streaming processing"]
        E["collect_chunks()<br/>Speech extraction"]
        F["drop_chunks()<br/>Silence removal"]
    end
    
    subgraph "src/silero_vad/utils.py"
        G["read_audio()<br/>File I/O operations"]
        H["save_audio()<br/>Audio output"]
        I["validate_input()<br/>Input validation"]
    end
    
    subgraph "src/silero_vad/model.py"
        J["OnnxWrapper class<br/>ONNX Runtime interface"]
        K["Model validation<br/>Format checking"]
    end
    
    A --> J
    C --> J
    D --> J
    C --> E
    C --> F
    G --> C
    G --> D
    E --> H
```

**Core Component Contribution Guidelines**

| Component | File Path | Key Functions/Classes | Contribution Focus |
|-----------|-----------|----------------------|-------------------|
| **Model Loading** | `src/silero_vad/__init__.py` | `load_silero_vad()` | Model format support, error handling |
| **VAD Processing** | `src/silero_vad/utils_vad.py` | `get_speech_timestamps()`, `VADIterator` | Algorithm improvements, performance |
| **Audio I/O** | `src/silero_vad/utils.py` | `read_audio()`, `save_audio()` | Format support, backend compatibility |
| **ONNX Interface** | `src/silero_vad/model.py` | `OnnxWrapper` | Runtime optimization, compatibility |

**Code Quality Standards**

1. **Maintain Compatibility**: Both ONNX and JIT model formats must work
2. **Input Validation**: Add proper validation in `validate_input()` functions
3. **Error Handling**: Use descriptive error messages with context
4. **Performance**: Profile changes, especially for `VADIterator` streaming use cases
5. **Documentation**: Update docstrings following existing format
6. **Testing**: Test with various audio formats and sampling rates

### Language Integrations

Contributing to language integrations requires understanding the model deployment architecture and specific implementation patterns for each language.

**Model Format to Language Implementation Mapping**

```mermaid
graph TD
    subgraph "Model Assets"
        A["silero_vad.onnx<br/>Cross-platform ONNX model"]
        B["silero_vad.jit<br/>PyTorch TorchScript model"]
    end
    
    subgraph "Python Implementations"
        C["load_silero_vad()<br/>Primary Python interface"]
        D["OnnxWrapper class<br/>ONNX Runtime binding"]
        E["JIT model loading<br/>torch.jit.load()"]
    end
    
    subgraph "Native Language Bindings"
        F["examples/cpp/<br/>ONNX Runtime C++ API"]
        G["examples/cpp_libtorch/<br/>LibTorch C++ API"]
        H["examples/go/<br/>onnxruntime-go bindings"]
        I["examples/java*/<br/>ONNX Runtime Java API"]
        J["examples/csharp/<br/>Microsoft.ML.OnnxRuntime"]
        K["examples/rust-example/<br/>ort crate"]
        L["examples/haskell/<br/>silero-vad package"]
    end
    
    A --> F
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    
    B --> C
    B --> G
    
    C --> D
    C --> E
```

**Language-Specific Contribution Guidelines**

| Language | Directory | Key Dependencies | Implementation Notes |
|----------|-----------|------------------|---------------------|
| **C++** | `examples/cpp/` | ONNX Runtime C++ API | Use `Ort::Session`, handle memory management |
| **C++ LibTorch** | `examples/cpp_libtorch/` | LibTorch C++ API | Use `torch::jit::load()`, tensor operations |
| **Go** | `examples/go/` | `onnxruntime-go` | Interface with ONNX Runtime via CGO |
| **Java** | `examples/java*/` | ONNX Runtime Java | Use `OrtSession`, handle JNI memory |
| **C#** | `examples/csharp/` | `Microsoft.ML.OnnxRuntime` | .NET Standard 2.0+ compatibility |
| **Rust** | `examples/rust-example/` | `ort` crate | Safe Rust bindings to ONNX Runtime |
| **Haskell** | `examples/haskell/` | Custom bindings | Functional interface design |

**Contributing to Language Integrations**

When adding or improving language integrations:

1. **Model Loading Pattern**: Follow the established pattern of loading `silero_vad.onnx` or `silero_vad.jit`
2. **Audio Preprocessing**: Implement 16kHz sampling rate conversion and normalization
3. **Inference Interface**: Maintain consistent input/output formats across languages
4. **Error Handling**: Handle model loading failures, audio format issues, and runtime errors
5. **Memory Management**: Properly manage memory allocation/deallocation for native libraries
6. **Documentation**: Include setup instructions, dependencies, and usage examples

Sources: [examples/cpp/](), [examples/go/](), [examples/java/](), [examples/csharp/](), [examples/rust-example/](), [examples/haskell/]()

## Documentation Contributions

Good documentation is essential for the project. When contributing to documentation:

1. **Accuracy**: Ensure information is accurate and up-to-date
2. **Clarity**: Write clear, concise explanations
3. **Examples**: Include practical examples
4. **Formatting**: Follow the existing documentation format
5. **Links**: Include links to related resources

### Wiki Contributions

The wiki is a comprehensive resource for users. Contributions to the wiki should:

1. Be organized and structured
2. Include diagrams where helpful
3. Provide code examples
4. Explain concepts at an appropriate technical level
5. Be accessible to users with different levels of expertise

## Development Workflow

The development workflow follows standard GitHub practices with specific considerations for the silero-vad project:

**Development Process Flow**

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Fork Repository"] --> B["git clone"]
        B --> C["Create Feature Branch<br/>git checkout -b feature-name"]
        C --> D["Make Changes<br/>Edit code/docs"]
        D --> E["Test Changes<br/>Run validation"]
    end
    
    subgraph "Quality Assurance"
        E --> F["Test Core Functions<br/>load_silero_vad, get_speech_timestamps"]
        F --> G["Test Audio I/O<br/>read_audio, save_audio"]
        G --> H["Validate Model Loading<br/>ONNX and JIT formats"]
        H --> I["Check Documentation<br/>Docstrings, examples"]
    end
    
    subgraph "Submission"
        I --> J["Commit Changes<br/>git commit -m 'description'"]
        J --> K["Push to Fork<br/>git push origin feature-name"]
        K --> L["Create Pull Request<br/>Via GitHub interface"]
        L --> M["Address Review Feedback"]
        M --> N["Merge to Main"]
    end
```

**Testing Checklist for Contributors**

Before submitting a pull request, verify:

| Test Area | Command/Check | Expected Outcome |
|-----------|---------------|------------------|
| **Model Loading** | `model, utils = load_silero_vad()` | No errors, both model and utils returned |
| **ONNX Compatibility** | `load_silero_vad(onnx=True)` | ONNX model loads successfully |
| **JIT Compatibility** | `load_silero_vad(onnx=False)` | JIT model loads successfully |
| **Audio Processing** | `read_audio('test.wav')` | Audio tensor with correct shape |
| **VAD Functionality** | `get_speech_timestamps(wav, model)` | Speech timestamps returned |
| **Streaming** | `VADIterator(model)` | Iterator initializes correctly |

## Communication Channels

Development discussions and support:

1. **GitHub Issues**: Primary channel for bug reports, feature requests, and questions
2. **Pull Request Reviews**: Code review discussions happen in PR comments  
3. **Telegram Chat**: [Silero Speech telegram chat](https://t.me/silero_speech) for real-time discussion
4. **Email**: Technical inquiries to [hello@silero.ai](mailto:hello@silero.ai)
5. **GitHub Discussions**: For broader architectural discussions

**Issue Templates Available**

- Bug Report: `.github/ISSUE_TEMPLATE/bug_report.md`
- Feature Request: `.github/ISSUE_TEMPLATE/feature_request.md`  
- Questions/Help/Support: `.github/ISSUE_TEMPLATE/questions---help---support.md`

Sources: [README.md:146-153](), [.github/ISSUE_TEMPLATE/]()

## Code of Conduct

All contributors are expected to adhere to the project's Code of Conduct, which promotes a respectful and inclusive environment for all participants.

The Code of Conduct covers:
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards others

Unacceptable behavior includes harassment, trolling, derogatory comments, and other unprofessional conduct.

Sources: [CODE_OF_CONDUCT.md:1-76]()

## Citation

If you contribute to the project and it becomes part of a publication, please use the following citation format:

```
@misc{Silero VAD,
  author = {Silero Team},
  title = {Silero VAD: pre-trained enterprise-grade Voice Activity Detector (VAD), Number Detector and Language Classifier},
  year = {2024},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/snakers4/silero-vad}},
  commit = {insert_some_commit_here},
  email = {hello@silero.ai}
}
```

Sources: [README.md:154-168]()
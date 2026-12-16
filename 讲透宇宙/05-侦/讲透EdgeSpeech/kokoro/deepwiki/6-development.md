<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 6 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [kokoro/modules.py](kokoro/modules.py)
- [tests/test_custom_stft.py](tests/test_custom_stft.py)

</details>



This page provides essential information for developers who want to contribute to the Kokoro TTS project or extend its functionality. Kokoro is a dual-language project with both Python and JavaScript implementations, requiring different development setups depending on your target platform. For information about running tests specifically, see [Testing](#6.1).

## Development Environment Setup

Kokoro supports both Python and JavaScript development workflows. Choose the appropriate setup based on your development goals.

### Python Development Setup

#### Prerequisites

- Python 3.10-3.12 (recommended for compatibility)
- Git
- CUDA-capable GPU (optional, for accelerated training/inference)
- Development IDE with Python support

#### Setting Up Python Environment

```bash
# Clone the repository
git clone https://github.com/hexgrad/kokoro.git
cd kokoro

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package in development mode
pip install -e .

# Install development dependencies (if available)
pip install pytest torch torchvision torchaudio transformers
```

### JavaScript Development Setup

#### Prerequisites

- Node.js (version 16 or higher)
- npm or yarn package manager

#### Setting Up JavaScript Environment

```bash
# Navigate to JavaScript package directory
cd kokoro.js

# Install dependencies
npm install

# For demo development
cd demo
npm install
```

Sources: [pyproject.toml:1-39](), [kokoro.js structure from architecture diagrams]

## Project Structure

Kokoro follows a modular architecture with dual Python/JavaScript implementations. The following diagram shows the development structure and relationships between components:

### Development Architecture Overview

```mermaid
graph TD
    subgraph "Python Development"
        PyPackage["kokoro package"]
        PyModules["modules.py"]
        PyPipeline["pipeline.py"]
        PyModel["model.py"]
        PyISTFT["istftnet.py"]
        PyCustomSTFT["custom_stft.py"]
        PyMain["__main__.py"]
        PyInit["__init__.py"]
    end
    
    subgraph "JavaScript Development"
        JSPackage["kokoro.js package"]
        JSKokoro["kokoro.js"]
        JSVoices["voices.js"]
        JSSplitter["splitter.js"]
        JSDemo["demo/ (React app)"]
    end
    
    subgraph "Testing & Build"
        Tests["tests/"]
        TestSTFT["test_custom_stft.py"]
        PyProject["pyproject.toml"]
        PackageJSON["package.json"]
        UVLock["uv.lock"]
    end
    
    PyPackage --> PyModules
    PyPackage --> PyPipeline
    PyPackage --> PyModel
    PyPackage --> PyISTFT
    PyPackage --> PyCustomSTFT
    PyPackage --> PyMain
    PyPackage --> PyInit
    
    JSPackage --> JSKokoro
    JSPackage --> JSVoices
    JSPackage --> JSSplitter
    JSPackage --> JSDemo
    
    Tests --> TestSTFT
    PyProject --> PyPackage
    PackageJSON --> JSPackage
```

### Repository Directory Layout

The repository contains both Python and JavaScript implementations:

```
kokoro/
├── kokoro/               # Python package
│   ├── __init__.py       # Package initialization and logging
│   ├── __main__.py       # CLI entry point
│   ├── pipeline.py       # KPipeline implementation
│   ├── model.py          # KModel neural TTS synthesis
│   ├── istftnet.py       # Audio synthesis networks
│   ├── custom_stft.py    # ONNX-compatible STFT implementation
│   └── modules.py        # Neural network components
├── kokoro.js/            # JavaScript package
│   ├── kokoro.js         # Main TTS class for browser/Node.js
│   ├── voices.js         # Voice management
│   ├── splitter.js       # Text segmentation
│   ├── phonemize.js      # Text processing
│   └── demo/             # React demo application
├── tests/                # Test suite
│   └── test_custom_stft.py  # STFT implementation tests
├── demo/                 # Python/Gradio demo
├── pyproject.toml        # Python build configuration
└── uv.lock              # Python dependency lock file
```

Sources: [kokoro/modules.py:1-184](), [tests/test_custom_stft.py:1-82](), [pyproject.toml structure from architecture diagrams]

## Development Workflow

### Branching Strategy

When contributing to Kokoro, follow these guidelines:

1. Create feature branches from `main`
2. Use descriptive branch names (e.g., `feature/add-new-language`, `fix/device-selection-bug`)
3. Submit pull requests to `main` when ready for review

### Coding Standards

#### Python Code Standards

Kokoro follows standard Python coding practices:

- Use type hints for function and method signatures
- Follow PEP 8 style guidelines
- Document classes and functions using docstrings
- Use proper imports and module organization

#### JavaScript Code Standards

For the JavaScript implementation:

- Use modern ES6+ syntax
- Follow consistent naming conventions
- Document classes and functions
- Use proper module exports/imports

### Neural Network Development

When working with the neural components in `modules.py`, understand the key classes:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `TextEncoder` | Converts text embeddings to features | `forward()` |
| `ProsodyPredictor` | Predicts duration, F0, and energy | `forward()`, `F0Ntrain()` |
| `CustomAlbert` | BERT-based text encoding | `forward()` |
| `LinearNorm` | Normalized linear layers | `forward()` |
| `LayerNorm` | Custom layer normalization | `forward()` |

Sources: [kokoro/modules.py:11-18](), [kokoro/modules.py:35-69](), [kokoro/modules.py:91-135](), [kokoro/modules.py:180-184]()

## Testing Framework

Kokoro includes a comprehensive testing framework to ensure reliability of core components.

### Test Structure

The testing framework validates critical audio processing components:

```mermaid
graph TD
    subgraph "Test Organization"
        TestDir["tests/"]
        TestCustomSTFT["test_custom_stft.py"]
    end
    
    subgraph "Test Targets"
        CustomSTFT["CustomSTFT class"]
        TorchSTFT["TorchSTFT (reference)"]
        AudioProcessing["Audio reconstruction"]
    end
    
    subgraph "Test Cases"
        ReconstructionTest["test_stft_reconstruction"]
        ConsistencyTest["test_magnitude_phase_consistency"]
        BatchTest["test_batch_processing"]
        WindowTest["test_different_window_sizes"]
    end
    
    TestDir --> TestCustomSTFT
    TestCustomSTFT --> ReconstructionTest
    TestCustomSTFT --> ConsistencyTest
    TestCustomSTFT --> BatchTest
    TestCustomSTFT --> WindowTest
    
    ReconstructionTest --> CustomSTFT
    ReconstructionTest --> TorchSTFT
    ConsistencyTest --> AudioProcessing
```

### Key Test Cases

The test suite includes several critical validation scenarios:

| Test Function | Purpose | Validation |
|---------------|---------|------------|
| `test_stft_reconstruction()` | Compare CustomSTFT vs TorchSTFT output | Audio fidelity |
| `test_magnitude_phase_consistency()` | Validate magnitude/phase extraction | Spectral accuracy |
| `test_batch_processing()` | Ensure batch operations work correctly | Scalability |
| `test_different_window_sizes()` | Test various STFT window configurations | Flexibility |

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_custom_stft.py

# Run with verbose output
pytest -v tests/test_custom_stft.py
```

### Test Fixtures and Utilities

The test framework includes reusable fixtures:

- `sample_audio()`: Generates synthetic sine wave test signals
- Audio comparison utilities with configurable tolerance levels
- Batch processing validation for multiple input sizes

Sources: [tests/test_custom_stft.py:9-17](), [tests/test_custom_stft.py:20-31](), [tests/test_custom_stft.py:33-45](), [tests/test_custom_stft.py:47-64](), [tests/test_custom_stft.py:66-82]()

## Building and Packaging

Kokoro supports building for both Python and JavaScript ecosystems.

### Python Package Building

Kokoro uses modern Python packaging with `pyproject.toml` configuration:

```bash
# Install build dependencies
pip install build

# Build the package
python -m build
```

This creates both wheel and source distributions in the `dist/` directory.

### JavaScript Package Building

For the JavaScript implementation:

```bash
# Navigate to JavaScript package
cd kokoro.js

# Build for browser/Node.js distribution
npm run build

# Build demo application
cd demo
npm run build
```

### Build System Architecture

```mermaid
graph TD
    subgraph "Python Build System"
        PyProjectTOML["pyproject.toml"]
        UVLock["uv.lock"]
        PyBuild["python -m build"]
        PyDist["dist/ (wheels + sdist)"]
    end
    
    subgraph "JavaScript Build System"
        PackageJSON["package.json"]
        NPMBuild["npm run build"]
        JSDist["JavaScript distributions"]
    end
    
    subgraph "Deployment Targets"
        PyPI["PyPI Repository"]
        NPM["NPM Registry"]
        HuggingFace["HuggingFace Spaces"]
    end
    
    PyProjectTOML --> PyBuild
    UVLock --> PyBuild
    PyBuild --> PyDist
    PyDist --> PyPI
    PyDist --> HuggingFace
    
    PackageJSON --> NPMBuild
    NPMBuild --> JSDist
    JSDist --> NPM
```

### Package Configuration Details

| Configuration | Python | JavaScript |
|--------------|--------|------------|
| **Main config file** | `pyproject.toml` | `package.json` |
| **Dependencies** | `uv.lock` | `package-lock.json` |
| **Build system** | `hatchling` | `npm`/`webpack` |
| **Target platforms** | PyPI, pip install | NPM, browser, Node.js |

## Performance and Development Considerations

### Audio Processing Performance

When developing audio processing components, consider these optimization strategies:

1. **STFT Implementation**: The `CustomSTFT` class provides ONNX-compatible alternatives to PyTorch's native STFT
2. **Neural Module Efficiency**: Components in `modules.py` use optimized architectures
3. **Memory Management**: Proper tensor handling and device placement

### Neural Network Development Guidelines

When extending or modifying neural components:

| Component | Development Focus | Key Considerations |
|-----------|-------------------|-------------------|
| `TextEncoder` | Text feature extraction | Embedding dimensions, CNN/LSTM balance |
| `ProsodyPredictor` | Prosody modeling | Duration prediction accuracy, F0 modeling |
| `CustomAlbert` | Text understanding | BERT compatibility, performance optimization |

### Testing Performance Components

Use the existing test framework as a model for testing new components:

```python
# Example test pattern from test_custom_stft.py
def test_new_component():
    # Create test data
    test_input = torch.randn(1, 16000)
    
    # Initialize component
    component = NewComponent()
    
    # Test output
    output = component(test_input)
    
    # Validate results
    assert output.shape[0] == test_input.shape[0]
    assert torch.allclose(output, expected_output, rtol=1e-3)
```

Sources: [tests/test_custom_stft.py:20-31](), [kokoro/modules.py:35-69](), [pyproject.toml structure from architecture diagrams]

## License and Contribution

Kokoro is licensed under the Apache License 2.0. All contributions must comply with this license.

Key points from the license:

- You can freely use, modify, and distribute the code
- You must include the original copyright notice
- Modifications must be clearly marked
- No warranty is provided

Sources: [LICENSE:1-202]()

## Next Steps

After setting up your development environment, you may want to:

1. Run the tests to ensure everything is working correctly (see [Testing](#6.1))
2. Try the examples to understand how the API works
3. Explore the implementation of core components (KPipeline, KModel)

Sources: [pyproject.toml:1-39](), [examples/device_examples.py:1-45]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [TTS/tts/utils/managers.py](TTS/tts/utils/managers.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/tts_tests/test_speedy_speech_train.py](tests/tts_tests/test_speedy_speech_train.py)
- [tests/tts_tests/test_tacotron2_d-vectors_train.py](tests/tts_tests/test_tacotron2_d-vectors_train.py)
- [tests/tts_tests/test_tacotron2_speaker_emb_train.py](tests/tts_tests/test_tacotron2_speaker_emb_train.py)
- [tests/tts_tests/test_tacotron2_train.py](tests/tts_tests/test_tacotron2_train.py)
- [tests/tts_tests/test_tacotron_train.py](tests/tts_tests/test_tacotron_train.py)
- [tests/tts_tests/test_vits_d-vectors_train.py](tests/tts_tests/test_vits_d-vectors_train.py)
- [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py](tests/tts_tests/test_vits_multilingual_speaker_emb_train.py)
- [tests/tts_tests/test_vits_speaker_emb_train.py](tests/tts_tests/test_vits_speaker_emb_train.py)
- [tests/tts_tests/test_vits_train.py](tests/tts_tests/test_vits_train.py)

</details>



This guide is intended for developers who want to contribute to the Coqui TTS repository. It covers setting up a development environment, understanding the codebase structure, testing your changes, and contributing to the project. For information on using TTS models or APIs, please refer to the [Introduction](#1) or [API Overview](#3.1).

## Setting Up Development Environment

### Prerequisites

- Python 3.9, 3.10, or 3.11 (Python 3.12 is not supported yet)
- Git
- C compiler for Cython extensions

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/coqui-ai/TTS.git
cd TTS

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows, use venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

This installs the package in "editable" mode with all development dependencies, allowing you to modify the code without reinstalling.

Sources: [setup.py:35-36](), [requirements.txt:1-57]()

## Repository Structure

### Code Organization

```mermaid
graph TD
    subgraph "Repository Structure"
        Main["TTS Repository"]
        Main --> Code["TTS Package"]
        Main --> Tests["tests/"]
        Main --> Docs["docs/"]
        Main --> Examples["examples/"]
        
        Code --> Bin["bin/ (CLI tools)"]
        Code --> TTSCore["tts/ (Core TTS models)"]
        Code --> Vocoder["vocoder/ (Audio generators)"]
        Code --> Encoder["encoder/ (Speaker encoders)"]
        Code --> Utils["utils/ (Common utilities)"]
        Code --> Server["server/ (Web server)"]
        
        TTSCore --> Models["models/ (Model implementations)"]
        TTSCore --> Layers["layers/ (Neural network layers)"]
        TTSCore --> TTSUtils["utils/ (TTS utilities)"]
        TTSCore --> Datasets["datasets/ (Data loaders)"]
        
        Tests --> TTSTests["tts_tests/ (TTS model tests)"]
        Tests --> VocoderTests["vocoder_tests/ (Vocoder tests)"]
        Tests --> EncoderTests["encoder_tests/ (Encoder tests)"]
    end
```

The repository follows a modular structure where different components are organized into separate packages. The core TTS functionality is in the `TTS/tts/` directory, with supporting components like vocoders and encoders in their respective directories.

Key files:
- `setup.py`: Package metadata and build configuration
- `pyproject.toml`: Build system requirements and tool configurations
- `TTS/VERSION`: Current version number
- `requirements.txt`: Core dependencies
- `requirements.dev.txt`: Development dependencies

Sources: [setup.py:80-141]()

## Build System

### Package Configuration

The package uses setuptools with Cython extensions for performance-critical components:

```mermaid
graph LR
    subgraph "Build System Components"
        Setup["setup.py"]
        PyProject["pyproject.toml"]
        Version["TTS/VERSION"]
        Requirements["requirements.txt"]
        
        Setup --> Version["Reads version"]
        Setup --> Requirements["Includes dependencies"]
        Setup --> Cython["Builds Cython extensions"]
        Setup --> EntryPoints["Defines CLI entry points"]
        
        PyProject --> BuildReqs["Build requirements"]
        PyProject --> ToolConfig["Tool configurations"]
    end
```

The build system compiles Cython extensions for performance-critical algorithms and defines entry points for command-line tools like `tts` and `tts-server`.

Sources: [setup.py:74-79](), [setup.py:120-121](), [pyproject.toml:1-20]()

## Testing Framework

### Running Tests

To run tests:

```bash
# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests/tts_tests/test_tacotron2_train.py
```

### Test Structure

```mermaid
graph TD
    subgraph "Testing Workflow"
        Config["1. Create Model Configuration"] --> 
        Train["2. Train for One Epoch"] -->
        Checkpoint["3. Save Checkpoint"] -->
        Inference["4. Run Inference"] -->
        Continue["5. Test Continued Training"]
    end
```

Tests for TTS models typically:
1. Create a model configuration
2. Train the model for one epoch
3. Save and load checkpoints
4. Run inference with the trained model
5. Continue training from the checkpoint

Example test files demonstrate this pattern for different models (Tacotron2, VITS, etc.).

Sources: [tests/tts_tests/test_tacotron2_train.py:38-72](), [tests/tts_tests/test_vits_train.py:37-71]()

## Contribution Workflow

```mermaid
graph LR
    subgraph "Contribution Process"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Branch["Create Branch"]
        Branch --> Code["Write Code & Tests"]
        Code --> Test["Run Tests"]
        Test --> Format["Format Code"]
        Format --> PR["Create Pull Request"]
        PR --> Review["Code Review"]
        Review --> Merge["Merge to Main"]
    end
```

### Code Style

The project uses:
- Black for code formatting (line length: 120)
- isort for import sorting
- flake8 for linting

Run these before submitting code:

```bash
black TTS tests
isort TTS tests
flake8 TTS tests
```

Sources: [pyproject.toml:10-20]()

## Release Process

Coqui TTS uses GitHub Actions for automated releases to PyPI:

```mermaid
graph TD
    subgraph "Release Workflow"
        Version["1. Update Version in TTS/VERSION"] --> 
        Tag["2. Create Git Tag (v{version})"] -->
        Push["3. Push Tag to GitHub"] -->
        Actions["4. GitHub Actions Workflow"] -->
        Build["5. Build Package Distributions"] -->
        Upload["6. Upload to PyPI"]
    end
```

The release process:
1. Update version in `TTS/VERSION`
2. Create and push a tag with format `v{version}`
3. GitHub Actions workflow:
   - Verifies the tag matches the version
   - Builds source and wheel distributions for Python 3.9, 3.10, and 3.11
   - Uploads distributions to PyPI

Sources: [.github/workflows/pypi-release.yml:1-94]()

## Embedding Manager Development

If you're working on the embedding system (for speaker or language embeddings):

The `EmbeddingManager` class handles loading, saving, and computing embeddings:

```mermaid
graph TD
    subgraph "EmbeddingManager Structure"
        EmbedManager["EmbeddingManager"]
        EmbedManager --> LoadFile["load_embeddings_from_file"]
        EmbedManager --> SaveFile["save_embeddings_to_file"]
        EmbedManager --> Compute["compute_embedding_from_clip"]
        EmbedManager --> GetEmbed["get_embedding_by_clip"]
        EmbedManager --> GetMean["get_mean_embedding"]
        
        LoadFile --> Embeddings["self.embeddings (by clip)"]
        LoadFile --> EmbedByName["self.embeddings_by_names (by speaker)"]
        
        Compute --> Encoder["self.encoder.compute_embedding()"]
    end
```

The embedding system supports:
- Loading embeddings from single or multiple files
- Computing embeddings from audio clips
- Getting embeddings by clip ID or speaker name
- Computing mean embeddings for a speaker

Sources: [TTS/tts/utils/managers.py:109-383]()

## Model Testing Patterns

When writing tests for a new model:

```python
# 1. Create a model configuration
config = ModelConfig(
    batch_size=8,
    text_cleaner="english_cleaners",
    use_phonemes=True,
    phoneme_language="en-us",
    epochs=1,
    run_eval=True
)

# 2. Save the configuration
config.save_json(config_path)

# 3. Train the model
command_train = f"python TTS/bin/train_tts.py --config_path {config_path}"
run_cli(command_train)

# 4. Find the checkpoint
continue_path = max(glob.glob(os.path.join(output_path, "*/")), key=os.path.getmtime)
continue_config_path = os.path.join(continue_path, "config.json")
continue_restore_path, _ = get_last_checkpoint(continue_path)

# 5. Run inference
inference_command = f"tts --text 'This is a test.' --config_path {continue_config_path} --model_path {continue_restore_path}"
run_cli(inference_command)

# 6. Continue training
command_train = f"python TTS/bin/train_tts.py --continue_path {continue_path}"
run_cli(command_train)
```

This pattern ensures your model can be trained, saved, loaded, and used for inference.

Sources: [tests/tts_tests/test_vits_train.py:15-72](), [tests/tts_tests/test_tacotron2_train.py:14-72]()

## Best Practices

1. **Documentation**: Add docstrings to classes and functions, with type hints for parameters.

2. **Testing**: Write tests for new features, covering both happy paths and edge cases.

3. **Compatibility**: Maintain backward compatibility with existing model checkpoints.

4. **Performance**: Use Cython for performance-critical code; profile before and after changes.

5. **Code Style**: Follow the established style with Black, isort, and flake8.

6. **Versioning**: Follow semantic versioning (MAJOR.MINOR.PATCH) when updating version numbers.

Sources: [setup.py:25-37](), [setup.py:122-139]()

---


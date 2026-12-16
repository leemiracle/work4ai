<!-- source: DeepWiki mcp.deepwiki.com · repo magenta/magenta · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.isort.cfg](.isort.cfg)
- [.pylintrc](.pylintrc)
- [conftest.py](conftest.py)
- [magenta/contrib/rnn_test.py](magenta/contrib/rnn_test.py)
- [magenta/contrib/training.py](magenta/contrib/training.py)
- [magenta/models/onsets_frames_transcription/model_tpu.py](magenta/models/onsets_frames_transcription/model_tpu.py)
- [magenta/models/score2perf/datagen_beam.py](magenta/models/score2perf/datagen_beam.py)
- [magenta/models/score2perf/modalities_test.py](magenta/models/score2perf/modalities_test.py)
- [magenta/models/score2perf/score2perf.py](magenta/models/score2perf/score2perf.py)
- [magenta/models/score2perf/transformer_autoencoder.py](magenta/models/score2perf/transformer_autoencoder.py)
- [magenta/models/svg_vae/glyphazzn.py](magenta/models/svg_vae/glyphazzn.py)
- [magenta/models/svg_vae/image_vae.py](magenta/models/svg_vae/image_vae.py)
- [magenta/models/svg_vae/svg_decoder.py](magenta/models/svg_vae/svg_decoder.py)
- [magenta/models/svg_vae/svg_decoder_loss.py](magenta/models/svg_vae/svg_decoder_loss.py)
- [magenta/version.py](magenta/version.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to or modify the Magenta codebase. It covers setup instructions, development workflow, code organization, and best practices for contributing to the project. For information about specific models, please refer to their respective documentation pages.

## Setting Up Development Environment

### Prerequisites

Before you begin developing with Magenta, you'll need:

- Python 3.8 (recommended)
- Git
- System dependencies for audio processing:
  - Linux: `apt-get install libasound2-dev libjack-dev sox ffmpeg`
  - macOS: `brew install sox ffmpeg`

### Installation for Development

To set up Magenta for development:

```bash
# Clone the repository
git clone https://github.com/magenta/magenta.git
cd magenta

# Install dependencies in development mode
pip install -e .[test]
```

For additional features, you can install optional dependencies:

```bash
# For Apache Beam-based data generation
pip install -e .[beam]

# For onsets and frames transcription in real-time
pip install -e .[onsets_frames_realtime]
```

Sources: [setup.py:27-66](), [.github/workflows/build.yml:15-18]()

## Codebase Organization

```mermaid
graph TD
    A["magenta/"] --> B["models/"]
    A --> C["scripts/"]
    A --> D["interfaces/"]
    A --> E["contrib/"]
    A --> F["version.py"]
    
    B --> B1["music_vae/"]
    B --> B2["performance_rnn/"]
    B --> B3["onsets_frames_transcription/"]
    B --> B4["sketch_rnn/"]
    B --> B5["score2perf/"]
    B --> B6["svg_vae/"]
    B --> B7["Other models..."]
    
    C --> C1["convert_dir_to_note_sequences.py"]
    C --> C2["Other utility scripts..."]
    
    D --> D1["midi/"]
    D --> D2["Other interfaces..."]
    
    E --> E1["rnn.py"]
    E --> E2["training.py"]
```

The Magenta codebase is organized into several key directories:

- **models/**: Contains implementations of all machine learning models. Each model has its own subdirectory.
- **scripts/**: Utility scripts for data processing and other tasks.
- **interfaces/**: Tools for interacting with models, including MIDI interfaces.
- **contrib/**: Contributed modules and utilities. Contains backported or forked functionality.

Sources: [magenta/version.py](), [magenta/contrib/training.py](), [magenta/contrib/rnn_test.py]()

## Development Workflow

```mermaid
flowchart LR
    A["Setup Environment"] --> B["Write Code"]
    B --> C["Run Linting\npylint magenta"]
    C --> D["Run Tests\npytest"]
    D --> E["Submit PR"]
    E --> F["Code Review"]
    F --> G["Merge"]
    
    C -.->|Fix issues| B
    D -.->|Fix failures| B
    F -.->|Address feedback| B
```

### 1. Environment Setup

Ensure you have set up your development environment as described above.

### 2. Code Development

When developing for Magenta:

- Create a new branch for your feature or fix
- Follow the code organization patterns established in the codebase
- Make incremental changes with clear purposes

### 3. Code Verification

Before submitting a pull request:

- Run pylint: `pylint magenta`
- Run tests: `pytest`

### 4. Pull Request

- Submit a PR to the main repository
- Include clear descriptions of your changes
- Reference any related issues

Sources: [.github/workflows/build.yml:20-22](), [.pylintrc](), [conftest.py]()

## Adding New Models

When implementing a new model in Magenta, follow these guidelines to ensure it integrates well with the rest of the framework.

```mermaid
flowchart TD
    A["Identify Model Type"] --> B["Create Directory\nmagenta/models/your_model/"]
    B --> C["Implement Core Classes"]
    C --> D["Create Data Processing\nPipeline"]
    D --> E["Implement Training\nLogic"]
    E --> F["Add Inference Code"]
    F --> G["Write Tests"]
    G --> H["Create Examples/Demo"]
    
    subgraph "Core Model Components"
    C
    D
    E
    F
    end
```

### Model Structure

Your model should typically include the following components:

- A model class that implements the core logic
- Data processing pipelines for preparing training data
- Training scripts
- Inference/generation scripts
- Tests for all components

### Using Registries

Magenta often uses the TensorFlow registry pattern for registering models and hyperparameters:

```python
@registry.register_model
class YourModel(t2t_model.T2TModel):
    # Model implementation
    pass

@registry.register_hparams
def your_model_hyperparameters():
    # Define hyperparameters
    return hparams
```

Sources: [magenta/models/svg_vae/svg_decoder.py:33-38](), [magenta/models/svg_vae/image_vae.py:39-66](), [magenta/models/score2perf/score2perf.py:546-587]()

## Testing Framework

Magenta uses pytest for running tests. Tests are automatically run by the CI pipeline when pull requests are submitted.

### Running Tests

```bash
# Run all tests
pytest

# Run tests for a specific module
pytest magenta/models/your_model

# Run a specific test
pytest magenta/models/your_model/your_test.py::YourTestClass::test_function
```

### Test Structure

Tests should be placed in files with names ending in `_test.py` in the same directory as the code they're testing. Test classes should inherit from `tf.test.TestCase` for TensorFlow-specific testing utilities.

Example test structure:

```python
import tensorflow as tf
from magenta.models.your_model import your_module

class YourModuleTest(tf.test.TestCase):
  
  def setUp(self):
    # Setup code
    pass
    
  def test_your_function(self):
    # Test code
    self.assertEqual(expected, actual)
```

Sources: [magenta/contrib/rnn_test.py:30-56](), [magenta/models/score2perf/modalities_test.py:27-55](), [conftest.py]()

## Code Style and Standards

Magenta follows the Google Python Style Guide with some modifications. Key style points include:

### Formatting

- 2-space indentation
- 80 character line length
- Use spaces around operators

### Naming Conventions

- `snake_case` for functions and variables
- `CamelCase` for classes
- `UPPERCASE` for constants

### Documentation

- Use docstrings for all public functions, classes, and methods
- Include parameter descriptions and return value descriptions
- Add examples where appropriate

Sources: [.pylintrc:165-315](), [.isort.cfg]()

## Creating Data Pipelines

Data processing is a crucial part of machine learning models in Magenta. The framework provides utilities for creating data processing pipelines, especially for music data.

```mermaid
flowchart LR
    A["Raw Data\n(MIDI/Audio)"] --> B["Conversion to\nNoteSequence"]
    B --> C["Feature Extraction"]
    C --> D["TFRecord Creation"]
    D --> E["Training Pipeline"]
    
    subgraph "Data Augmentation"
    F["Time Stretching"]
    G["Transposition"]
    H["Splitting"]
    end
    
    B --> F & G & H --> C
```

### Using Apache Beam

Magenta uses Apache Beam for many data processing tasks. Example of a Beam pipeline:

```python
def generate_examples(input_transform, output_dir, ...):
    with beam.Pipeline(options=pipeline_options) as p:
        p |= 'input_transform' >> input_transform
        p |= 'filter_invalid_notes' >> beam.Map(filter_invalid_notes)
        p |= 'extract_examples' >> beam.ParDo(ExtractExamplesDoFn(...))
        p |= 'write' >> beam.io.WriteToTFRecord(...)
```

Sources: [magenta/models/score2perf/datagen_beam.py:315-455]()

## Common Libraries and Utilities

### NoteSequence

NoteSequence is the core data structure for representing music in Magenta. It's a protocol buffer that contains notes, chords, and other musical information. Most music models in Magenta use this format.

### TensorFlow Integration

Magenta is built on TensorFlow and uses many TF patterns:

- Model classes often inherit from TensorFlow base classes
- Models register themselves with TensorFlow's registry system
- Magenta leverages TensorFlow's training, evaluation, and serving infrastructure

### HParams

Hyperparameters are managed using the `HParams` class in `magenta.contrib.training`:

```python
hparams = contrib_training.HParams(
    batch_size=32,
    learning_rate=0.001,
    # other hyperparameters...
)
```

Sources: [magenta/contrib/training.py:300-698](), [magenta/models/onsets_frames_transcription/model_tpu.py:341-385]()

## Troubleshooting

### Common Issues

1. **Dependency Conflicts**: Magenta has specific version requirements for dependencies. Use virtual environments to isolate installations.

2. **CUDA/GPU Issues**: When using GPU acceleration, ensure compatible versions of CUDA, cuDNN, and TensorFlow.

3. **Audio Backend Problems**: Issues with audio libraries can often be resolved by installing system dependencies like `libasound2-dev` and `libjack-dev`.

### Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Magenta Discussion Group**: For general questions and community support

Sources: [setup.py:27-52]()

By following this development guide, you should be able to contribute effectively to the Magenta project, build upon its functionality, and integrate it into your own creative applications.

---


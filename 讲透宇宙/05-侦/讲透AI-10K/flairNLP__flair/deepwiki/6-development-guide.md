<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [flair/__init__.py](flair/__init__.py)
- [flair/class_utils.py](flair/class_utils.py)
- [flair/splitter.py](flair/splitter.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [resources/docs/KOR_docs/README.md](resources/docs/KOR_docs/README.md)
- [setup.py](setup.py)
- [tests/resources/text_sequences/resume1.txt](tests/resources/text_sequences/resume1.txt)
- [tests/test_sentence_labeling.py](tests/test_sentence_labeling.py)

</details>



This guide is intended for developers who want to contribute to the Flair NLP library codebase. It covers the development environment setup, codebase structure, testing procedures, and contribution guidelines. For information about using Flair for model training and evaluation, see [Model Training and Evaluation](#6.2).

## Development Environment Setup

### Prerequisites

Flair requires:
- Python 3.9 or higher
- PyTorch 1.13.1 or higher

Sources: [setup.py:17-24](), [requirements.txt:20-23](), [CONTRIBUTING.md:27-29]()

### Setting Up Your Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/flairNLP/flair.git
   cd flair
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   pip install -e .
   ```

The `-e` flag installs Flair in development mode, allowing you to modify the code without reinstalling.

Sources: [CONTRIBUTING.md:30-34]()

### Cache and Device Configuration

Flair uses environment variables to configure various aspects of its behavior:

- `FLAIR_CACHE_ROOT`: Controls the cache directory (defaults to `~/.flair`)
- `FLAIR_DEVICE`: Controls which device to use for computation (defaults to first available GPU or CPU)

Sources: [flair/__init__.py:11-34]()

## Codebase Structure

### Core Components

Flair's codebase is organized into several key modules, with a focus on modularity and extensibility.

```mermaid
graph TD
    subgraph "Core Structure"
        A["flair"]
        A --> B["data"]
        A --> C["nn"]
        A --> D["embeddings"]
        A --> E["trainers"]
        A --> F["models"]
        A --> G["datasets"]
        A --> H["visual"]
    end

    subgraph "Data Processing"
        B --> B1["Sentence"]
        B --> B2["Token"]
        B --> B3["Dictionary"]
        B --> B4["Span"]
    end

    subgraph "Neural Network Components"
        C --> C1["Model"]
        C --> C2["Classifier"]
        C --> C3["DefaultClassifier"]
        C --> C4["FewshotClassifier"]
    end

    subgraph "Embeddings"
        D --> D1["TokenEmbeddings"]
        D --> D2["DocumentEmbeddings"]
        D --> D3["StackedEmbeddings"]
        D --> D4["TransformerEmbeddings"]
    end

    subgraph "Training Infrastructure"
        E --> E1["ModelTrainer"]
        E --> E2["TrainerPlugin"]
    end
```

Sources: [flair/__init__.py:43-49]()

### Key Classes and Their Relationships

The following diagram shows the relationship between the core classes in Flair:

```mermaid
classDiagram
    class DataPoint {
        <<abstract>>
        +get_embedding() Vector
        +to()
    }
    
    class Sentence {
        +tokens List[Token]
        +get_spans(layer_name) List[Span]
        +to_tagged_string() String
        +apply_annotation(layer_name)
    }
    
    class Token {
        +text String
        +idx int
        +add_tag(tag_type, tag_value)
        +get_tag(tag_type) Label
    }
    
    class Model {
        <<abstract>>
        +forward_loss() Loss
        +predict(sentences)
        +evaluate() Result
        +save(model_path)
        +load(model_path)
    }
    
    class Classifier {
        <<abstract>>
        +predict(sentences)
    }
    
    class Embeddings {
        <<abstract>>
        +embed(sentences)
        +embedding_length int
    }
    
    class SentenceSplitter {
        <<abstract>>
        +split(text) List[Sentence]
        +_perform_split(text) List[Sentence]
    }
    
    DataPoint <|-- Sentence
    DataPoint <|-- Token
    Sentence o-- Token : contains
    Model <|-- Classifier
    Classifier --> Embeddings : uses
    Embeddings --> Sentence : embeds
    SentenceSplitter --> Sentence : creates
```

Sources: [flair/splitter.py:15-29](), [flair/splitter.py:72-119]()

## Development Workflow

### Git Workflow

1. **Fork the repository**: Create your own fork of the Flair repository.
2. **Create a feature branch**: Work on your changes in a dedicated branch.
3. **Make changes**: Implement your feature or fix.
4. **Write tests**: Add tests for your changes.
5. **Submit a pull request**: Create a PR against the main repository.

### Commit Guidelines

When committing changes, follow these guidelines:

- If there's an existing issue, include the issue number at the start of your commit message.
- Use meaningful commit messages that describe what you did.
- Example: `GH-42: Added new type of embeddings: DocumentEmbedding.`

Sources: [CONTRIBUTING.md:12-17]()

## Code Style and Formatting

Flair uses several tools to ensure code quality and consistency:

- **Black**: For code formatting
- **Ruff**: For import organization
- **Mypy**: For type checking

The project configuration for these tools is defined in `pyproject.toml`.

```mermaid
flowchart LR
    A["Your Code"] --> B["Black Formatter"]
    B --> C["Ruff Linter"]
    C --> D["Mypy Type Checker"]
    D --> E["Pytest"]
    E --> F["Ready for Commit"]
```

To format your code manually:

```bash
black .
ruff --fix .
```

These checks are automatically run when you execute tests.

Sources: [pyproject.toml:1-15](), [pyproject.toml:41-49](), [pyproject.toml:51-113](), [CONTRIBUTING.md:59-65]()

## Testing

Flair uses pytest for testing. There are different types of tests you can run:

### Basic Tests

These tests check code formatting, linting, and basic functionality:

```bash
pytest
```

### Integration Tests

Integration tests train small models to verify that the training functionality works correctly:

```bash
pytest --runintegration
```

The integration tests take longer to run, so it's recommended to run the basic tests first.

```mermaid
graph TD
    A["Contributor Code"] --> B["Basic Tests"]
    B -- "Pass" --> C["Integration Tests"]
    C -- "Pass" --> D["Ready for Pull Request"]
    B -- "Fail" --> E["Fix Issues"]
    C -- "Fail" --> E
    E --> B
```

Sources: [CONTRIBUTING.md:36-57](), [.github/workflows/ci.yml:8-36]()

## Continuous Integration

Flair uses GitHub Actions for continuous integration. The CI workflow:

1. Sets up a Python 3.9 environment
2. Installs Flair dependencies
3. Runs tests
4. Caches downloaded models/datasets for faster future runs

This ensures that all contributions maintain code quality and don't break existing functionality.

Sources: [.github/workflows/ci.yml:1-36]()

## Common Development Tasks

### Adding a New Dependency

To add a new dependency:

1. Add it to `requirements.txt` for runtime dependencies
2. Add it to `requirements-dev.txt` for development dependencies
3. Update `setup.py` if needed

Sources: [requirements.txt:1-26](), [requirements-dev.txt:1-16](), [setup.py:1-24]()

### Creating a New Class

When creating a new class:

1. Follow the existing patterns and inheritance hierarchy
2. Make use of abstract base classes when appropriate
3. Implement all required methods from parent classes
4. Add type hints to all methods and parameters
5. Add docstrings in Google style format

```python
from abc import ABC, abstractmethod

class MyNewClass(ABC):
    """Short description of the class.
    
    Longer description that explains what this class does
    and how to use it.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    """
    
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
    
    @abstractmethod
    def my_abstract_method(self):
        """Description of what this method does.
        
        Args:
            No arguments
            
        Returns:
            Description of return value
        """
        raise NotImplementedError
```

Sources: [flair/splitter.py:15-29](), [pyproject.toml:109-111]()

### Finding Subclasses

Flair provides utility functions for working with class hierarchies:

- `get_non_abstract_subclasses`: Get all non-abstract subclasses of a given class
- `get_state_subclass_by_name`: Find a subclass by name

Use these functions when you need to work with different implementations of an abstract class.

Sources: [flair/class_utils.py:14-26]()

## Common Issues and Solutions

### Import Errors

If you encounter import errors for optional dependencies, use the `lazy_import` function:

```python
from flair.class_utils import lazy_import

# Import a module with optional dependency
spacy = lazy_import("word-embeddings", "spacy")

# Import specific symbols from a module
Word2Vec, KeyedVectors = lazy_import(
    "word-embeddings", "gensim.models", "Word2Vec", "KeyedVectors"
)
```

Sources: [flair/class_utils.py:30-50]()

### Device Configuration

If you're having issues with GPU usage, you can force Flair to use the CPU by setting:

```python
import os
os.environ["FLAIR_DEVICE"] = "cpu"
import flair
```

Sources: [flair/__init__.py:25-34]()

## Contributing Your Changes

1. Before submitting a PR, ensure:
   - Your code is formatted correctly (Black, Ruff)
   - All tests pass
   - You've added tests for your new features
   - You've updated documentation if necessary

2. Create a Pull Request with:
   - A clear description of the changes
   - Reference to any related issues
   - Any additional context that might be helpful

Sources: [CONTRIBUTING.md:1-9]()

## Documentation

When adding new features, make sure to update the documentation:

1. Add docstrings in Google style format to all new classes and methods
2. Update README.md if necessary
3. Consider adding examples to the tutorials directory

Sources: [docs/conf.py:102-111]()

---


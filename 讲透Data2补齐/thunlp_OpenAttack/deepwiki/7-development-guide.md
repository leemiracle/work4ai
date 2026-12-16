<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenAttack · page 7 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deployment.yaml](.github/workflows/deployment.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [OpenAttack/attackers/uat/__init__.py](OpenAttack/attackers/uat/__init__.py)
- [OpenAttack/version.py](OpenAttack/version.py)
- [OpenAttack/victim/classifiers/transformers.py](OpenAttack/victim/classifiers/transformers.py)
- [demo_deo.py](demo_deo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-doc.txt](requirements-doc.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/run_test.py](test/run_test.py)
- [test/test_default_text_processor.py](test/test_default_text_processor.py)
- [test/test_meta_classifier.py](test/test_meta_classifier.py)

</details>



This guide provides information for developers who want to contribute to the OpenAttack framework. It covers setting up a development environment, understanding the project structure, implementing new components, testing your changes, and the process for submitting contributions.

For information about using OpenAttack, see [Overview](#1) and [Usage Examples](#5).

## Development Environment Setup

### Prerequisites

- Python 3.6 or higher
- Git

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/thunlp/OpenAttack.git
   cd OpenAttack
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

3. Install the package in development mode:
   ```bash
   python setup.py develop
   ```

The development requirements include standard dependencies plus additional tools for development:

| Development Tool | Purpose |
|------------------|---------|
| black | Code formatter |
| twine | Package publishing tool |
| language_tool_python | Grammar error checking |

Sources: [requirements-dev.txt](), [requirements.txt](), [setup.py:10-13]()

## Development Workflow

The typical development workflow for contributing to OpenAttack follows these steps:

```mermaid
graph TD
    Clone["Clone Repository"] --> InstallDev["Install Dev Dependencies"]
    InstallDev --> Develop["Implement Changes"]
    Develop --> RunTests["Run Unit Tests"]
    RunTests -- "Tests Pass" --> PR["Create Pull Request"]
    RunTests -- "Tests Fail" --> Develop
    PR --> Review["Code Review"]
    Review -- "Changes Requested" --> Develop
    Review -- "Approved" --> Merge["Merge to Repository"]
```

Sources: [.github/workflows/test.yaml](), [test/run_test.py]()

## Project Structure

OpenAttack is organized in a modular architecture that allows for easy extension of various components. The main package components are:

```mermaid
classDiagram
    class OpenAttack {
        Main Package
    }
    OpenAttack --> Attackers
    OpenAttack --> Victim
    OpenAttack --> TextProcess
    OpenAttack --> AttackEval
    OpenAttack --> DataManager
    
    class Attackers {
        +ClassificationAttacker
        +TextBuggerAttacker
        +PWWSAttacker
        +UATAttacker
        +etc...
    }
    
    class Victim {
        +Classifier
        +TransformersClassifier
        +etc...
    }
    
    class TextProcess {
        +Tokenizer
        +Substitution
        +Language Support
    }
    
    class AttackEval {
        +AttackEval
        +Metrics
    }
    
    class DataManager {
        +DataManager
    }
```

Sources: [OpenAttack/attackers/uat/__init__.py](), [OpenAttack/victim/classifiers/transformers.py]()

## Implementing New Components

### Creating a New Attacker

To implement a new attack method, you need to create a class that inherits from `ClassificationAttacker` and implements the required methods:

```mermaid
classDiagram
    ClassificationAttacker <|-- YourNewAttacker
    
    class ClassificationAttacker {
        +attack(victim, sentence, goal)
    }
    
    class YourNewAttacker {
        +TAGS
        +__init__(...)
        +attack(victim, sentence, goal)
    }
```

Key steps:

1. Create a new directory in `OpenAttack/attackers/` for your attacker
2. Implement the `attack()` method which takes a victim model, input sentence, and attack goal
3. Define the `TAGS` property to indicate what capabilities your attacker requires from victim models
4. Add proper documentation describing the attack method and its parameters

Example skeleton based on the UAT attacker:

```python
from ..classification import ClassificationAttacker, Classifier, ClassifierGoal
from ...text_process.tokenizer import Tokenizer, get_default_tokenizer
from ...utils import get_language, check_language, language_by_name
from ...tags import Tag

class YourNewAttacker(ClassificationAttacker):
    @property
    def TAGS(self):
        return { self.__lang_tag, Tag("get_pred", "victim") }

    def __init__(self, param1=default1, tokenizer=None, lang=None):
        """
        Your attacker documentation here.
        
        Args:
            param1: Description of parameter
            tokenizer: A tokenizer that will be used during the attack
            lang: The language used in attacker
        """
        # Initialize language tag and tokenizer
        if tokenizer is not None:
            self.__lang_tag = get_language([tokenizer])
        else:
            self.__lang_tag = language_by_name(lang)
            
        if tokenizer is None:
            tokenizer = get_default_tokenizer(self.__lang_tag)
        self.tokenizer = tokenizer
        
        # Initialize other parameters
        
    def attack(self, victim: Classifier, sentence: str, goal: ClassifierGoal):
        """
        Implement the attack logic here
        """
        # Your attack implementation
        # Return modified sentence if successful, None otherwise
```

Sources: [OpenAttack/attackers/uat/__init__.py:10-64]()

### Implementing a Custom Victim Model

To create a custom victim model (classifier that can be attacked), implement a class that inherits from `Classifier`:

```mermaid
classDiagram
    Classifier <|-- YourCustomClassifier
    
    class Classifier {
        +get_pred(input_)
        +get_prob(input_)
        +get_grad(input_, labels)
    }
    
    class YourCustomClassifier {
        +TAGS
        +__init__(...)
        +get_pred(input_)
        +get_prob(input_)
    }
```

Essential implementation requirements:

1. Implement at minimum `get_pred()` to return predictions for input sentences
2. Optionally implement `get_prob()` for probability outputs and `get_grad()` for gradient-based attacks
3. Define the `TAGS` property to indicate supported languages and capabilities

Example based on test implementation:

```python
import OpenAttack
import numpy as np

class YourCustomClassifier(OpenAttack.Classifier):
    def __init__(self):
        # Initialize your model
        pass
    
    @property
    def TAGS(self):
        # Define capabilities and language
        return {TAG_English}
    
    def get_pred(self, input_):
        # Input is a list of strings
        # Returns a numpy array of predictions
        return self.get_prob(input_).argmax(axis=1)
    
    def get_prob(self, input_):
        # Returns probability distribution over classes
        # Shape: [batch_size, num_classes]
        # Implementation depends on your model
        pass
```

Sources: [test/test_meta_classifier.py:5-17](), [OpenAttack/victim/classifiers/transformers.py:10-171]()

## Testing

OpenAttack uses Python's `unittest` framework for testing. Tests are located in the `test/` directory.

### Running Tests

To run all tests:

```bash
cd test
python run_test.py
```

To run a specific test file:

```bash
python run_test.py --file test_specific_file.py
```

Sources: [test/run_test.py:1-24]()

### Writing Tests

When adding new functionality, create corresponding tests:

1. Create a new file in the `test/` directory named `test_your_feature.py`
2. Write test cases that inherit from `unittest.TestCase`
3. Implement test methods that verify your component works correctly

Example test structure:

```python
import OpenAttack
import unittest

class TestYourFeature(unittest.TestCase):
    def test_basic_functionality(self):
        # Initialize your component
        component = YourComponent()
        
        # Test the functionality
        result = component.some_method("test input")
        
        # Assert expected results
        self.assertEqual(expected_output, result)
```

Sources: [test/test_meta_classifier.py:19-72](), [test/test_default_text_processor.py:1-41]()

## Continuous Integration

OpenAttack uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TD
    Push["Push to master/dev"] --> RunTests["Run Tests"]
    PR["Pull Request"] --> RunTests
    RunTests -- "Fail" --> Notify["Notify Failure"]
    RunTests -- "Pass" --> Ready["Ready for Review/Merge"]
    
    Release["Create Release"] --> BuildPackage["Build Package"]
    BuildPackage --> PublishPyPI["Publish to PyPI"]
```

### Test Workflow

The test workflow runs automatically on pushes to master/dev branches and on pull requests:

1. Sets up Python environment
2. Installs OpenAttack and its dependencies
3. Runs all tests in the test directory

Sources: [.github/workflows/test.yaml:1-22]()

### Deployment Workflow

The deployment workflow runs when a new release is published:

1. Updates version number based on the release tag
2. Builds distribution packages
3. Publishes to PyPI

Sources: [.github/workflows/deployment.yaml:1-26](), [OpenAttack/version.py]()

## Versioning and Releases

OpenAttack follows semantic versioning. When contributing:

1. Don't modify the version in `OpenAttack/version.py` - it's updated automatically during releases
2. Tag releases with version numbers (e.g., `v0.2.0`)
3. Releases published on GitHub are automatically deployed to PyPI

Sources: [setup.py:3-5](), [.github/workflows/deployment.yaml:17-19]()

## Code Quality Guidelines

1. Format your code with Black before submitting PRs
2. Write clear docstrings for all classes and methods
3. Include proper type annotations
4. Make sure all tests pass before submitting your changes

## Troubleshooting

### Common Issues

1. **Installation Problems**:
   - Ensure you have compatible versions of dependencies (e.g., `torch>=1.5.1`, `transformers>=4.0.0`)
   - Try installing with `pip install -e .` if `setup.py develop` fails

2. **Test Failures**:
   - Verify you've installed all dependencies with `pip install -r requirements-dev.txt`
   - Check that you're running tests from the `test/` directory
   - Inspect error messages for specific issues

3. **Development Environment**:
   - For debugging, consider installing additional tools like `pytest` for more verbose test output
   - If working with language models, ensure you have sufficient disk space for model downloads

Sources: [requirements-dev.txt](), [requirements.txt]()
<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to the EasyOCR project. It provides information about setting up a development environment, understanding the codebase structure, following contribution guidelines, and implementing new features. For information about using EasyOCR as a library, see [Basic Usage](#3). For advanced usage including custom models, see [Advanced Usage](#8).

## Setting Up Development Environment

### Prerequisites

Before you begin contributing to EasyOCR, ensure you have the following installed:

- Python 3.6+
- Git
- PyTorch (with appropriate CUDA version if using GPU)

### Development Setup

1. Fork the EasyOCR repository on GitHub
2. Clone your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/EasyOCR.git
cd EasyOCR
```

3. Set up a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install dependencies and the package in development mode:

```bash
pip install -r requirements.txt
pip install -e .
```

This installs EasyOCR in development mode, allowing you to make changes to the code and see them reflected immediately without reinstalling.

Sources: [README.md:34-52](), [setup.py:1-35]()

## Codebase Structure

### High-Level Architecture

The following diagram illustrates the main components of EasyOCR and their relationships:

```mermaid
graph TD
    User["User Application"] --> |Uses| Reader["easyocr.Reader Class"]
    CLI["Command Line Interface (cli.py)"] --> |Uses| Reader
    
    Reader --> |Instantiates| DetModel["Detection Model"]
    Reader --> |Instantiates| RecModel["Recognition Model"]
    
    DetModel --> |Options| CRAFT["CRAFT Model"]
    DetModel --> |Options| DBNet["DBNet Model"]
    
    RecModel --> |Options| Gen1["Generation 1 Models"]
    RecModel --> |Options| Gen2["Generation 2 Models"]
    RecModel --> |Options| Custom["Custom Models"]
    
    DetModel --> Processor["OCR Processing Pipeline"]
    RecModel --> Processor
    
    LangResources["Language Resources"] --> RecModel
    Config["Configuration System"] --> |Provides paths & parameters| Reader
    
    subgraph "Resources"
        LangResources --> CharSets["Character Sets (easyocr/character/*.txt)"]
        LangResources --> Dictionaries["Dictionaries (easyocr/dict/*.txt)"]
    end
```

Sources: [README.md:114-126](), [easyocr/__init__.py:1-4]()

### Key Components

1. **Reader Class**: The main interface for the library, responsible for initializing detection and recognition models.
2. **Detection Models**: Responsible for locating text areas in an image (CRAFT or DBNet).
3. **Recognition Models**: Convert detected text areas into actual text strings.
4. **Language Resources**: Character sets and dictionaries for different languages.
5. **CLI**: Command-line interface for using EasyOCR without writing Python code.

Sources: [README.md:54-101](), [easyocr/cli.py:1-284]()

### OCR Processing Pipeline

The following diagram shows the flow of data through the OCR processing pipeline:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess Image"]
    B --> C["Text Detection"]
    C --> D["Group Text Boxes"]
    D --> E["Extract Text Regions"]
    E --> F["Text Recognition"]
    F --> G["Post-Processing"]
    G --> H["Format Results"]
    H --> I["Final Output"]
    
    C -->|"CRAFT or DBNet"| C1["Probability Map"]
    C1 --> C2["Bounding Boxes"]
    C2 --> D
    
    F -->|"CNN + RNN + CTC"| F1["Character Probabilities"]
    F1 -->|"Decode"| F2["Text Strings"]
    F2 --> G
    
    G -->|"Optional"| G1["Apply Dictionary"]
    G -->|"Optional"| G2["Group into Paragraph"]
    G1 --> H
    G2 --> H
```

Sources: [README.md:134-140]()

## Contribution Guidelines

EasyOCR welcomes contributions from the community. Here are the guidelines for contributing:

### Types of Contributions

1. **Bug Fixes**: Identify and fix bugs in the codebase.
2. **Feature Enhancements**: Add new features or improve existing ones.
3. **Documentation**: Improve documentation, tutorials, and examples.
4. **New Languages**: Add support for new languages.
5. **New Models**: Implement new detection or recognition models.

### Contribution Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant Fork as "Developer's Fork"
    participant Origin as "JaidedAI/EasyOCR"
    
    Developer->>Origin: Fork repository
    Developer->>Fork: Clone fork locally
    Developer->>Fork: Create feature branch
    Developer->>Fork: Make changes
    Developer->>Fork: Run tests
    Developer->>Fork: Commit changes
    Developer->>Fork: Push branch
    Developer->>Origin: Create pull request
    Origin->>Origin: Code review
    Origin->>Origin: Approve changes
    Origin->>Origin: Merge pull request
```

Sources: [README.md:143-153]()

### Pull Request Guidelines

1. Create a descriptive pull request that explains the changes made.
2. Reference any related issues in your pull request description.
3. Ensure your code passes all tests.
4. Follow the existing code style.
5. Update documentation as needed.

Sources: [README.md:143-153]()

## Adding New Languages

Adding support for a new language requires the following steps:

```mermaid
graph TD
    A["Create character set file"] --> B["Create dictionary file"]
    B --> C["Submit pull request"]
    C --> D["Project maintainers review"]
    D --> E["Maintainers create recognition model"]
    E --> F["Language added to supported list"]
    
    A -.- A1["easyocr/character/yourlanguagecode_char.txt"]
    B -.- B1["easyocr/dict/yourlanguagecode.txt"]
```

### Character Set File Requirements

1. Create a file named `yourlanguagecode_char.txt` in the `easyocr/character` directory.
2. Include all characters used in the language.
3. Format should follow the pattern of existing character set files.

### Dictionary File Requirements

1. Create a file named `yourlanguagecode.txt` in the `easyocr/dict` directory.
2. Include a list of common words in the language (ideally 30,000+ words).
3. Each word should be on a new line.

### Special Considerations

If your language has unique elements like right-to-left writing or characters that change form based on position, provide detailed information in your pull request.

Sources: [README.md:155-167]()

## Adding New Detection Models

EasyOCR supports multiple text detection models. Currently, CRAFT and DBNet are implemented. To add a new detection model:

```mermaid
graph TD
    A["Create model class"] --> B["Implement detection interface"]
    B --> C["Update Reader class"]
    C --> D["Add model initialization"]
    D --> E["Submit pull request"]
    
    A -.- A1["Model should output bounding boxes"]
    B -.- B1["Must be compatible with recognition pipeline"]
    C -.- C1["Add as detection option"]
```

### Implementation Requirements

1. Detection models should conform to the existing interface.
2. The model should output bounding boxes in the expected format.
3. Update the Reader class to support the new detection model.

Sources: [README.md:115-125]()

## Adding New Recognition Models

EasyOCR supports different recognition models for different languages. To add a custom recognition model:

```mermaid
graph TD
    A["Train custom model"] --> B["Save model weights"]
    B --> C["Create model definition"]
    C --> D["Update Reader class"]
    D --> E["Submit pull request"]
    
    A -.- A1["Follow training guide in custom_model.md"]
    C -.- C1["Define network architecture"]
```

### Model Training

Follow the guidelines in [custom_model.md](https://github.com/JaidedAI/EasyOCR/blob/master/custom_model.md) for training custom recognition models.

### Implementation Requirements

1. Recognition models should conform to the existing interface.
2. The model should output character probabilities that can be decoded by the existing decoders.
3. Update the Reader class to support the new recognition model.

Sources: [README.md:109-113]()

## Development Tips

### Using Debug Mode

When developing new features or fixing bugs, you can enable verbose logging:

```python
reader = easyocr.Reader(['en'], verbose=True)
```

### Model Loading and Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Config as "Configuration System"
    participant ModuleDir as "Model Directory"
    participant Models as "Model Repository"
    
    User->>Reader: Initialize(languages)
    Reader->>Config: Get model paths
    Config->>Reader: Return model configurations
    
    Reader->>ModuleDir: Check if models exist
    
    alt Models not available locally
        Reader->>Models: Download required models
        Models->>ModuleDir: Store downloaded models
    end
    
    Reader->>ModuleDir: Load detection model
    Reader->>ModuleDir: Load recognition models for languages
    
    User->>Reader: readtext(image)
    Reader->>Reader: Process image through pipeline
    Reader->>User: Return recognized text
```

This diagram illustrates how models are loaded and configured when using EasyOCR. Understanding this flow is important when implementing new features or models.

Sources: [README.md:57-59](), [README.md:91-99]()

### Testing Changes

After making changes, ensure they work as expected:

1. Test with a simple image:
```python
import easyocr
reader = easyocr.Reader(['en'])
result = reader.readtext('test_image.jpg')
print(result)
```

2. Test with the command-line interface:
```bash
easyocr -l en -f test_image.jpg
```

Sources: [easyocr/cli.py:240-279]()

## Release Process

EasyOCR follows a semantic versioning scheme. When contributing changes that should be part of a release:

1. Update version number in:
   - `easyocr/__init__.py`
   - `setup.py`

2. Add release notes to `releasenotes.md` describing the changes.

3. Follow the contribution workflow to submit your changes.

Sources: [easyocr/__init__.py:3](), [setup.py:19](), [releasenotes.md:1-85]()

## Troubleshooting Common Development Issues

### Dependency Issues

If you encounter dependency issues, make sure you have installed all required dependencies:

```bash
pip install -r requirements.txt
```

### Model Loading Issues

If your code has trouble loading models:

1. Check that the model files exist in the expected location.
2. Verify that the model names match what the code is looking for.
3. Ensure your internet connection is working if the code is trying to download models.

### GPU Issues

When developing with GPU support:

1. Ensure PyTorch is installed with the correct CUDA version.
2. Check that your GPU drivers are up to date.
3. Use `torch.cuda.is_available()` to verify that PyTorch can access your GPU.

Sources: [README.md:50]()

## Additional Resources

- [Custom Model Training Guide](https://github.com/JaidedAI/EasyOCR/blob/master/custom_model.md)
- [Detection Model Training Guide](https://github.com/JaidedAI/EasyOCR/blob/master/trainer/craft/README.md)
- [Official Website Documentation](https://www.jaided.ai/easyocr/documentation)
- [Model Hub](https://www.jaided.ai/easyocr/modelhub)

Sources: [README.md:109-113](), [README.md:101]()
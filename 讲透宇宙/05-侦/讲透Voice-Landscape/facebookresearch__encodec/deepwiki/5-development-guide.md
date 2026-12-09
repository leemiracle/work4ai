<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/encodec · page 5 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)

</details>



This guide provides information for developers who want to contribute to or modify the EnCodec neural audio codec. It covers the development workflow, building and testing procedures, and guidelines for contributing to the project. For version history information, see [Version History](#5.1). For detailed building and testing instructions, see [Building and Testing](#5.2). For bug reporting guidelines, see [Bug Reporting](#5.3).

## Development Environment Setup

To begin developing for EnCodec, you'll need to set up an appropriate development environment with the necessary dependencies and tools.

### Prerequisites

- Python 3.7 or higher
- Git
- pip and venv (for creating virtual environments)
- flake8 and mypy (for linting)
- pdoc3 (for documentation generation)

### Setting Up Your Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/encodec.git
   cd encodec
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. Install dependencies and development tools:
   ```bash
   pip install -e .
   pip install flake8 mypy pdoc3
   ```

Sources: [Makefile:5-6](), [CONTRIBUTING.md:1-9]()

## Development Workflow

The diagram below illustrates the typical development workflow for contributing to EnCodec:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Make Code Changes"]
    D --> E["Run Linters"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -->|No| D
    G -->|Yes| H["Update Documentation"]
    H --> I["Create Pull Request"]
    I --> J["Complete CLA"]
    J --> K["Address Review Feedback"]
    K --> L["Merge to Main"]
    
    style A stroke-width:2px
    style L stroke-width:2px
```

Sources: [CONTRIBUTING.md:5-15]()

## Code Structure and Organization

The EnCodec codebase is organized into several modules, each with a specific responsibility in the audio compression and decompression pipeline.

```mermaid
graph TD
    A["encodec Package"] --> B["encodec.model"]
    A --> C["encodec.modules"]
    A --> D["encodec.quantization"]
    A --> E["encodec.msstftd"]
    A --> F["encodec.balancer"]
    A --> G["encodec.utils"]
    A --> H["encodec.distrib"]
    A --> I["encodec.__main__"]
    
    C --> C1["encodec.modules.seanet"]
    D --> D1["encodec.quantization.ac"]
    
    B -->|"implements"| J["EncodecModel"]
    C1 -->|"implements"| K["SEANetEncoder/Decoder"]
    D -->|"implements"| L["ResidualVectorQuantizer"]
    E -->|"implements"| M["MultiScaleSTFTDiscriminator"]
    F -->|"implements"| N["Balancer"]
    H -->|"implements"| O["DistributedTraining"]
    I -->|"implements"| P["CLI Interface"]
```

### Key Code Entities

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `encodec.model` | `EncodecModel` | Main model implementation, encoder-decoder architecture |
| `encodec.modules.seanet` | `SEANetEncoder`, `SEANetDecoder` | Audio encoder and decoder neural networks |
| `encodec.quantization` | `ResidualVectorQuantizer` | Vector quantization for audio compression |
| `encodec.msstftd` | `MultiScaleSTFTDiscriminator` | Discriminator for model training |
| `encodec.balancer` | `Balancer` | Balances various loss components during training |
| `encodec.__main__` | Command-line interface | Handles CLI commands for compression/decompression |

Sources: [Makefile:8-15]()

## Building and Testing

EnCodec uses a Makefile to standardize build and test operations. Below are the key commands available for development:

### Build and Test Commands

```mermaid
flowchart LR
    A["make linter"] -->|"runs flake8 & mypy"| B["Code Quality Check"]
    C["make tests"] -->|"runs unit tests & integration tests"| D["Test Verification"]
    E["make docs"] -->|"generates HTML documentation"| F["Documentation Build"]
    G["make dist"] -->|"creates distribution package"| H["Package Creation"]
    I["make all"] -->|"runs linter, tests, docs, dist"| J["Complete Build"]
    K["make live"] -->|"serves docs via HTTP"| L["Live Documentation"]
```

### Running Tests

The test suite verifies both individual components and end-to-end functionality:

1. Module tests check individual components:
   ```bash
   python -m encodec.binary
   python -m encodec.compress
   python -m encodec.model
   # etc.
   ```

2. Integration tests verify compression and decompression with both models:
   ```bash
   # Test 24kHz model
   python -m encodec test_24k.wav test_24k.ecdc -f
   python -m encodec test_24k.ecdc test_24k_decompressed.wav -f
   
   # Test 48kHz model
   python -m encodec test_48k.wav test_48k.ecdc -f -q
   python -m encodec test_48k.ecdc test_48k_decompressed.wav -f -q
   ```

To run all tests at once:
```bash
make tests
```

Sources: [Makefile:8-21]()

## Documentation

Documentation is built using pdoc3, which generates HTML documentation from docstrings.

### Generating Documentation

```bash
make docs  # Generates HTML documentation in the docs/ directory
make live  # Serves documentation via HTTP for live viewing
```

When contributing, ensure that all new code includes proper docstrings that explain:
- Purpose of the function/class
- Parameters and their types
- Return values
- Exceptions that might be raised
- Usage examples where applicable

Sources: [Makefile:23-24](), [Makefile:32-33]()

## Contribution Guidelines

EnCodec is an implementation of a research paper, so the maintainers accept primarily bug fixes rather than new features.

### Pull Request Process

1. Fork the repository and create your branch from `main`
2. Make your changes following the code style guidelines
3. Add tests for any new functionality
4. Update documentation as necessary
5. Ensure all tests pass by running `make tests`
6. Submit your pull request
7. Complete the Contributor License Agreement (CLA)

### Code Style and Quality

All contributions should adhere to the project's coding standards:

- Follow PEP 8 style guidelines for Python code
- Use type hints wherever possible for better code readability
- Run `make linter` to verify your code meets style requirements
- Write docstrings for all public functions and classes

Sources: [CONTRIBUTING.md:5-15](), [Makefile:5-6]()

## Building Distribution Packages

To build a distribution package:

```bash
make dist
```

This command will generate HTML documentation and create a source distribution package in the `dist/` directory.

Sources: [Makefile:26-27]()

## Debugging Tools and Tips

When developing or debugging EnCodec, consider these tips:

1. **Modular Testing**: Use the individual module tests to isolate issues:
   ```bash
   python -m encodec.model  # Test just the model module
   ```

2. **Audio Processing Verification**: 
   - Check the audio quality after compression/decompression
   - Examine the number of codebooks used for different bandwidth targets

3. **Environment Cleanup**:
   ```bash
   make clean  # Removes generated docs, distribution files, and egg info
   ```

Sources: [Makefile:29-30]()

## Development Workflow Diagram

```mermaid
graph TD
    A["Development Tasks"] --> B["Code Changes"]
    A --> C["Testing"]
    A --> D["Documentation"]
    
    B --> B1["Edit Source Files"]
    B --> B2["Run Linter"]
    B --> B3["Fix Style Issues"]
    
    C --> C1["Run Unit Tests"]
    C --> C2["Run Integration Tests"]
    C --> C3["Verify Audio Quality"]
    
    D --> D1["Update Docstrings"]
    D --> D2["Generate HTML Docs"]
    D --> D3["Verify Documentation"]
    
    B1 --> E["Contribution Ready"]
    C3 --> E
    D3 --> E
    
    E --> F["Create Pull Request"]
```

Sources: [Makefile:1-35](), [CONTRIBUTING.md:5-15]()

## EnCodec Development to Code Entity Mapping

```mermaid
graph LR
    A["Development Activities"] --> B["Quality Assurance"]
    A --> C["Feature Development"]
    A --> D["Documentation"]
    
    B --> B1["make linter"]
    B --> B2["make tests"]
    
    C --> C1["encodec.model.EncodecModel"]
    C --> C2["encodec.modules.seanet"]
    C --> C3["encodec.quantization.ResidualVectorQuantizer"]
    
    D --> D1["make docs"]
    D --> D2["make live"]
    
    B1 -->|"uses"| B11["flake8"]
    B1 -->|"uses"| B12["mypy"]
    
    B2 -->|"tests"| B21["encodec.binary"]
    B2 -->|"tests"| B22["encodec.compress"]
    B2 -->|"tests"| B23["encodec.model"]
    B2 -->|"tests"| B24["encodec.modules.seanet"]
    B2 -->|"tests"| B25["encodec.msstftd"]
    B2 -->|"tests"| B26["encodec.quantization.ac"]
    B2 -->|"tests"| B27["encodec.balancer"]
```

Sources: [Makefile:5-15]()

## Conclusion

This development guide provides the essential information needed to contribute to the EnCodec project. By following these guidelines and using the provided tools, you can ensure that your contributions maintain the high quality standards of the project.

Remember that EnCodec is primarily a research implementation, so focus on bug fixes rather than extensive feature additions. All contributions should be thoroughly tested and well-documented.

---


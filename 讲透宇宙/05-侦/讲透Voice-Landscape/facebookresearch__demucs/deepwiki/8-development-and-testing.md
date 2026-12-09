<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 8 Development and Testing · fetched 2026-12-09 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/linux.md](docs/linux.md)

</details>



This document provides information about the development workflow and testing infrastructure for the Demucs project. It is intended for developers who want to contribute to the codebase or modify it for their own purposes. For information about using Demucs for audio separation, see [Command-Line Interface](#3) or [Python API](#4).

## Development Setup

### Prerequisites

Before starting development on Demucs, you need:

1. Python 3.8 or later
2. FFmpeg (required for audio processing)
3. Git

### Setting up a Development Environment

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Set Up Development Environment"]
    C --> D["Run Tests"]
    
    B1["pip install -r requirements.txt"] --> B
    B2["pip install '.[dev]'"] --> B
    
    C1["make linter"] --> C
    
    D1["make tests"] --> D
```

1. Clone the repository:
   ```
   git clone https://github.com/facebookresearch/demucs.git
   cd demucs
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install '.[dev]'  # Development dependencies
   ```

3. Verify your setup by running the linter and tests:
   ```
   make linter
   make tests
   ```

Sources: [.github/workflows/linter.yml:25-30](), [Makefile:1-8]()

## Code Quality Tools

Demucs uses several tools to maintain code quality:

### Linting and Type Checking

```mermaid
flowchart LR
    A["Source Code"] --> B["Flake8"]
    A --> C["MyPy"]
    B --> D["Code Quality Report"]
    C --> D
```

The project uses:
- **Flake8**: For style checking and identifying programming errors
- **MyPy**: For static type checking

Run both tools with:
```
make linter
```

Sources: [Makefile:3-5](), [.github/workflows/linter.yml:33-36]()

## Testing Infrastructure

### Testing Components

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        A["make tests"]
        B["make test_train"]
        C["make test_eval"]
        
        A --> B
        A --> C
    end
    
    subgraph "Training Tests"
        B --> D["Training Pipeline Tests"]
        D --> D1["Model Creation"]
        D --> D2["Dataset Loading"]
        D --> D3["Training Loop"]
    end
    
    subgraph "Evaluation Tests"
        C --> E1["Basic Separation"]
        C --> E2["Two-stem Mode"]
        C --> E3["Different Output Formats"]
        C --> E4["Segmented Processing"]
        C --> E5["API Usage"]
        C --> E6["Model Listing"]
    end
```

The testing infrastructure consists of two primary components:

1. **Training Tests** (`make test_train`):
   - Tests the model training pipeline
   - Uses a small test MUSDB dataset
   - Tests with simplified model parameters
   - Verifies data loading, training loop, and model creation

2. **Evaluation Tests** (`make test_eval`):
   - Tests the separation functionality
   - Verifies different modes of operation:
     - Basic separation
     - Two-stem mode (vocals/accompaniment)
     - Different output formats (MP3, FLAC)
     - Bit depth options (int24)
     - Clip mode options
     - Segmented processing
     - Python API functionality
     - Model listing

Sources: [Makefile:7-23]()

### Running Tests Locally

To run specific test components:

```bash
# Run all tests
make tests

# Run only training tests
make test_train

# Run only evaluation tests
make test_eval
```

The test audio file (`test.mp3`) is included in the repository for evaluation tests.

Sources: [Makefile:15-23]()

## Continuous Integration

```mermaid
flowchart TD
    A["Git Push/PR"] --> B["GitHub Actions"]
    
    subgraph "CI Workflows"
        B --> C["Linter Workflow"]
        B --> D["Tests Workflow"]
        
        C --> C1["Set Up Python 3.8"]
        C1 --> C2["Install Dependencies"]
        C2 --> C3["Run make linter"]
        
        D --> D1["Set Up Python 3.8"]
        D1 --> D2["Install Dependencies + FFmpeg"]
        D2 --> D3["Run make test_eval"]
    end
    
    C3 --> E["CI Results"]
    D3 --> E
```

Demucs uses GitHub Actions for continuous integration with two primary workflows:

1. **Linter Workflow**:
   - Triggered on pushes to main and pull requests
   - Runs `make linter` to verify code quality
   - Uses Python 3.8 on Ubuntu

2. **Tests Workflow**:
   - Triggered on pushes to main and pull requests
   - Runs `make test_eval` to verify separation functionality
   - Uses Python 3.8 on Ubuntu with FFmpeg installed

The CI system caches the Python environment to speed up workflow execution.

Sources: [.github/workflows/tests.yml:1-36](), [.github/workflows/linter.yml:1-36]()

## Project Structure for Testing

```mermaid
graph LR
    subgraph "Test Files & Directories"
        A["tests/musdb"] --> B["Test Dataset"]
        C["test.mp3"] --> D["Test Audio File"]
        E["Makefile"] --> F["Test Targets"]
        G[".github/workflows"] --> H["CI Configuration"]
    end
    
    subgraph "Test Output Directories"
        I["separated/"] --> J["Separation Results"]
        K["tests/"] --> L["Generated Test Data"]
    end
```

The repository includes:

- **Test Dataset**: Generated in `tests/musdb` (downloaded during `make test_train`)
- **Test Audio**: `test.mp3` for separation tests
- **Test Outputs**: Stored in `separated/` (gitignored)
- **CI Configuration**: Stored in `.github/workflows/`

Sources: [Makefile:25-28](), [.gitignore:1-18]()

## Debugging Tips

### Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Missing FFmpeg | Install via system package manager (`apt-get install ffmpeg`) or conda (`conda install ffmpeg -c conda-forge`) |
| Failed linter | Run `make linter` locally to identify and fix issues |
| Test dataset errors | Make sure `tests/musdb` is properly created with `make tests/musdb` |
| Segmentation issues | Test with smaller segments using `--segment` flag |

### Testing with Different Options

To test specific functionality, you can use the commands from the `test_eval` target:

```bash
# Test basic separation
python3 -m demucs -n demucs_unittest test.mp3

# Test two-stem mode
python3 -m demucs -n demucs_unittest --two-stems=vocals test.mp3

# Test different output formats
python3 -m demucs -n demucs_unittest --mp3 test.mp3
python3 -m demucs -n demucs_unittest --flac --int24 test.mp3

# Test API functionality
python3 -m demucs.api -n demucs_unittest --segment 8 test.mp3
```

Sources: [Makefile:15-23](), [docs/linux.md:1-28]()

## Code Structure for Development and Testing

```mermaid
classDiagram
    class Main {
        __main__.py
        Entry point for CLI
    }
    
    class API {
        api.py
        Python API entry point
    }
    
    class TestWorkflow {
        Makefile
        Test targets
        GitHub workflows
    }
    
    class TestData {
        test.mp3
        tests/musdb/
    }
    
    TestWorkflow --> Main: Tests
    TestWorkflow --> API: Tests
    TestWorkflow ..> TestData: Uses
```

The testing infrastructure interacts with the main components of Demucs:

1. **CLI Entry Point**: `demucs/__main__.py` - Tested with various arguments
2. **Python API**: `demucs/api.py` - Tested for programmatic usage
3. **Test Workflow**: Defined in `Makefile` and GitHub workflow files
4. **Test Data**: Includes test audio and a small MUSDB dataset

Sources: [Makefile:15-23](), [.github/workflows/tests.yml:1-36]()

## Contributing Guidelines

When contributing to Demucs, follow these steps:

1. Set up your development environment as described above
2. Make your changes
3. Run linter checks with `make linter`
4. Run tests with `make tests` or the appropriate test target
5. Ensure CI checks pass before submitting a pull request

For significant changes, consider:
- Adding new test cases
- Updating documentation
- Following the existing code style

Sources: [.github/workflows/linter.yml:1-36](), [.github/workflows/tests.yml:1-36]()

---


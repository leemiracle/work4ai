<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 5 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [scripts/install_deps.sh](scripts/install_deps.sh)

</details>



## Purpose and Scope

This guide provides information for developers who want to contribute to the RoboPianist project. It covers setting up your development environment, testing procedures, continuous integration workflows, and code style guidelines. For information about using RoboPianist as an end user, see [Overview](#1) and [Installation](#1.1).

## Development Environment Setup

RoboPianist development requires setting up a proper environment that includes all dependencies needed for both running the system and contributing to it.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Install System Dependencies"]
    C --> D["Create Python Environment"]
    D --> E["Install RoboPianist in Development Mode"]
    E --> F["Verify Installation"]
    F --> G["Begin Development"]
    
    C --> C1["FluidSynth"]
    C --> C2["PortAudio"]
    C --> C3["FFmpeg"]
    
    E --> E1["Development Dependencies"]
    E1 --> E11["Testing Tools"]
    E1 --> E12["Linting Tools"]
    E1 --> E13["Documentation Tools"]
```

### 1. Clone the Repository

```bash
git clone https://github.com/google-research/robopianist.git
cd robopianist
```

### 2. Initialize Submodules

RoboPianist uses Git submodules for the MuJoCo Menagerie, which contains the Shadow Hand models:

```bash
git submodule init && git submodule update
```

### 3. Install System Dependencies

The `install_deps.sh` script installs system-level dependencies required by RoboPianist:

```bash
bash scripts/install_deps.sh
```

This script:
- Installs FluidSynth and PortAudio for audio synthesis
- Installs FFmpeg for video recording
- Downloads default soundfonts
- Sets up the Shadow Hand model from MuJoCo Menagerie

You can customize the installation with these flags:
- `--no-soundfonts`: Skip downloading soundfonts
- `--no-menagerie`: Skip copying Shadow Hand models

### 4. Create a Python Environment

Using Conda is recommended:

```bash
conda create -n pianist python=3.10
conda activate pianist
```

### 5. Install in Development Mode

To install RoboPianist with development dependencies:

```bash
pip install -e ".[dev]"
```

The `[dev]` extra installs additional packages needed for development, such as testing and linting tools.

### 6. Verify Installation

Run the test suite to verify your installation:

```bash
make test
```

Sources: [README.md:64-81](), [scripts/install_deps.sh:1-89]()

## Project Structure

RoboPianist follows a modular architecture to separate concerns clearly. Understanding this structure is essential for effective development.

```mermaid
flowchart TD
    A["robopianist/"] --> B["models/"]
    A --> C["music/"]
    A --> D["tasks/"]
    A --> E["wrappers/"]
    A --> F["cli/"]
    A --> G["utils/"]
    
    B --> B1["hands/"]
    B --> B2["piano/"]
    
    B1 --> B11["third_party/shadow_hand/"]
    
    C --> C1["midi/"]
    C --> C2["soundfonts/"]
    C --> C3["data/"]
    
    D --> D1["piano_with_shadow_hands.py"]
    D --> D2["piano_with_one_shadow_hand.py"]
    D --> D3["self_actuated_piano.py"]
    
    F --> F1["player.py"]
    F --> F2["preprocess.py"]
    F --> F3["soundfont.py"]
```

Key directories and their purposes:
- `models/`: Contains the physical models for hands and piano
- `music/`: MIDI file processing and sound synthesis
- `tasks/`: Task definitions that combine models with reward functions
- `wrappers/`: Environment wrappers for additional functionality
- `cli/`: Command-line interface tools
- `utils/`: Shared utilities

Sources: [MANIFEST.in:1-7](), [README.md:16-36]()

## Testing

RoboPianist uses a comprehensive testing approach to ensure code quality and functionality.

### Running Tests

The project uses `pytest` for testing. To run the test suite:

```bash
# Run all tests
make test

# Run specific tests
pytest path/to/test_file.py
```

### Writing Tests

When adding new features, also add corresponding tests. Tests should be placed in a parallel directory structure with a `test_` prefix:

```
robopianist/
  models/
    test_models/
      test_piano.py
  tasks/
    test_tasks/
      test_piano_with_shadow_hands.py
```

Test files should follow these naming conventions:
- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`

### Test Coverage

Aim for high test coverage, especially for core components like the piano model, shadow hands, and task implementations.

## Continuous Integration

RoboPianist uses GitHub Actions for continuous integration to ensure code quality and compatibility.

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["GitHub Actions"]
    
    B --> C["CI Workflow"]
    B --> D["Docs Workflow"]
    
    C --> C1["Code Checkout"]
    C1 --> C2["Install Dependencies"]
    C2 --> C3["Run Tests"]
    C3 --> C4["Lint Code"]
    
    D --> D1["Code Checkout"]
    D1 --> D2["Install Dependencies"]
    D2 --> D3["Build Documentation"]
    D3 --> D4["Deploy to GitHub Pages"]
    
    C4 -- "Success" --> E["CI Badge Green"]
    C4 -- "Failure" --> F["CI Badge Red"]
    
    D4 -- "Success" --> G["Docs Badge Green"]
    D4 -- "Failure" --> H["Docs Badge Red"]
```

### CI Workflow

The CI workflow (`.github/workflows/ci.yml`) runs on all pull requests and pushes to the main branch. It:
1. Checks out the code
2. Sets up Python
3. Installs dependencies
4. Runs tests with pytest
5. Checks code style with linters

### Documentation Workflow

The documentation workflow (`.github/workflows/docs.yml`) builds and deploys the documentation to GitHub Pages.

### Badges

The repository displays badges showing the status of these workflows:
- [![build][tests-badge]][tests]: Status of the CI workflow
- [![docs][docs-badge]][docs]: Status of the documentation workflow

Sources: [README.md:3-11]()

## Code Style and Configuration

RoboPianist follows Google's Python style guide with some project-specific adaptations.

### Code Formatting

The project uses the following tools for code formatting and linting:
- `black`: For automatic code formatting
- `isort`: For import sorting
- `flake8`: For linting
- `mypy`: For static type checking

### Pre-commit Hooks

It's recommended to set up pre-commit hooks to automatically check code style before committing:

```bash
pip install pre-commit
pre-commit install
```

### Type Annotations

RoboPianist uses type annotations throughout the codebase. New code should include proper type annotations to improve code readability and catch type errors early.

The `py.typed` marker file (included in MANIFEST.in) indicates that the project supports type checking.

### Contributing Code

When contributing code:
1. Create a feature branch from the main branch
2. Make your changes following the code style guidelines
3. Ensure all tests pass locally
4. Submit a pull request
5. Address any CI failures or reviewer comments

## Package Distribution

RoboPianist is distributed on PyPI. Understanding the packaging process is helpful for contributors.

```mermaid
flowchart TD
    A["Development Files"] --> B["setup.py"]
    A --> C["MANIFEST.in"]
    A --> D["README.md"]
    A --> E["LICENSE"]
    
    B --> F["Package Configuration"]
    C --> G["Additional Files to Include"]
    D --> H["Package Description"]
    E --> I["License Information"]
    
    F & G & H & I --> J["Build Package"]
    J --> K["PyPI Distribution"]
    
    L["User"] --> M["pip install robopianist"]
    M --> K
```

### Package Contents

The `MANIFEST.in` file specifies additional files to include in the package distribution:
- Shadow Hand models
- Soundfonts
- MIDI data
- Type checking marker

### Building and Publishing

Building and publishing the package is handled by the maintainers. The package version is managed in the package metadata.

Sources: [MANIFEST.in:1-7]()

## Asset Management

RoboPianist relies on several external assets that need special handling during development.

### Soundfonts

Soundfonts are used for audio synthesis. The basic installation includes the TimGM6mb.sf2 soundfont, but additional soundfonts can be installed:

```bash
robopianist soundfont --download
```

Additional soundfont management commands are available through the CLI.

### Shadow Hand Models

The Shadow Hand models are sourced from the MuJoCo Menagerie. The installation script automatically checks out the correct commit and copies the necessary files.

Sources: [scripts/install_deps.sh:60-89]()

## Working with MIDI Data

For development involving MIDI processing, understanding the dataset preprocessing is important.

### PIG Dataset

The PIG dataset needs special preprocessing for use with RoboPianist. See the CLI documentation for preprocessing commands:

```bash
robopianist preprocess --help
```

Sources: [README.md:110-112]()

## Troubleshooting Development Issues

Common issues that may arise during development:

1. **Missing Dependencies**: Ensure all system dependencies are installed using the install_deps.sh script
2. **Soundfont Issues**: Check soundfont installation with `robopianist soundfont --list`
3. **Submodule Problems**: Ensure submodules are correctly initialized
4. **Installation Verification**: Run `make test` to verify installation

For more specific troubleshooting, refer to the [FAQ](#6) page.

Sources: [README.md:122-124]()

---


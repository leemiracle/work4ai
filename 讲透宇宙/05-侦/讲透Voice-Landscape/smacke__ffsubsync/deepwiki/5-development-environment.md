<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 5 Development Environment · fetched 2026-12-09 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Makefile](Makefile)
- [ffsubsync/file_utils.py](ffsubsync/file_utils.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/blacken.sh](scripts/blacken.sh)
- [scripts/bump-version.py](scripts/bump-version.py)
- [scripts/deploy.sh](scripts/deploy.sh)

</details>



This page documents how to set up and configure a development environment for contributing to the FFSubSync project. It covers the prerequisites, installation steps, development tools, and workflow recommendations for effective development. For information about the testing framework, see [Testing Framework](#5.1), and for CI/CD configuration, see [Continuous Integration](#5.2).

## Prerequisites

Before setting up the development environment, ensure you have the following prerequisites installed:

1. **Python**: Version 3.6 or higher (supports Python 3.6-3.13)
2. **ffmpeg**: Required for audio extraction functionality
3. **Git**: Required for version control

### Installing Prerequisites

#### FFmpeg Installation

Install ffmpeg according to your operating system:

```bash
# macOS (using Homebrew)
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html and add to PATH
```

> **Note**: For Windows users, make sure `ffmpeg` is on your system PATH and can be referenced from the command line.

```mermaid
flowchart LR
    subgraph "Prerequisites"
        Python["Python 3.6+"] --> DevEnv["Development Environment"]
        FFmpeg["ffmpeg binary"] --> DevEnv
        Git["Git"] --> DevEnv
    end
```

Sources: []()

## Getting the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/smacke/ffsubsync.git
cd ffsubsync
```

## Development Environment Setup

It's recommended to use a virtual environment for development to isolate dependencies. Here's how to set up the development environment:

```mermaid
flowchart TD
    Clone["Clone Repository"] --> CreateVenv["Create Virtual Environment"]
    CreateVenv --> InstallDev["Install Development Dependencies"]
    InstallDev --> InstallPkg["Install Package in Development Mode"]
    InstallPkg --> Ready["Ready for Development"]
```

### Setting Up a Virtual Environment

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Installing Dependencies

FFSubSync has two types of dependencies:
1. Runtime dependencies (required for the application to run)
2. Development dependencies (required for development, testing, etc.)

```bash
# Install runtime dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Install the package in development mode
pip install -e .
```

The primary runtime dependencies include:

| Dependency | Purpose |
|------------|---------|
| ffmpeg-python | Interface with FFmpeg for audio extraction |
| webrtcvad or webrtcvad-wheels | Voice Activity Detection |
| auditok | Alternative audio detection method |
| numpy | Numerical processing and FFT-based alignment |
| srt | Processing SRT subtitle files |
| pysubs2 | Additional subtitle format support |
| rich | Terminal formatting and UI |
| tqdm | Progress bars |

Sources: []()

## Development Tools

FFSubSync uses several tools to maintain code quality and consistency. These tools are listed in `requirements-dev.txt` [requirements-dev.txt:1-9]() and integrated into the `Makefile` for easy execution.

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        Black["black: Code Formatter"] --> CodeQuality["Code Quality Checks"]
        Mypy["mypy: Type Checker"] --> CodeQuality
        Pytest["pytest: Testing Framework"] --> CodeQuality
        Flake8["flake8: Linter"] --> CodeQuality
    end

    CodeQuality --> CI["GitHub Actions CI"]
```

### Code Formatting

The project uses [black](https://github.com/psf/black) for code formatting. The `Makefile` provides targets for formatting and checking:

```bash
# Format all Python files in the project
make black

# Check if files are formatted correctly without changing them
make blackcheck
```
The `black` target executes `scripts/blacken.sh` [Makefile:16](), which in turn runs `black` on the `ffsubsync` and `tests` directories [scripts/blacken.sh:6-7]().

Sources: [requirements-dev.txt:1](), [Makefile:16-20](), [scripts/blacken.sh:1-7]()

### Type Checking

FFSubSync uses [mypy](http://mypy-lang.org/) for static type checking. The `Makefile` includes a target for this:

```bash
# Run type checking
make typecheck
```
This command executes `mypy ffsubsync` [Makefile:26]().

Sources: [requirements-dev.txt:3](), [Makefile:25-27]()

### Linting

Use [flake8](https://flake8.pycqa.org/en/latest/) to lint the code. The `Makefile` provides a `lint` target:

```bash
make lint
```
This target simply runs `flake8` [Makefile:23]().

Sources: [requirements-dev.txt:2](), [Makefile:22-24]()

## Development Workflow

The typical development workflow involves:

1. Creating a feature branch
2. Making code changes
3. Running tests locally
4. Submitting a pull request

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CreateBranch["Create Feature Branch"] --> MakeChanges["Make Code Changes"]
        MakeChanges --> RunTests["Run Tests (make check_no_typing)"]
        RunTests --> Formatting["Run Code Formatting (make black)"]
        Formatting --> TypeChecking["Run Type Checking (make typecheck)"]
        TypeChecking --> Linting["Run Linting (make lint)"]
        Linting --> SubmitPR["Submit Pull Request"]
        SubmitPR --> CI["CI Runs Checks"]
        CI --> Review["Code Review"]
        Review --> Merge["Merge to main"]
    end
```

### Running Tests

Run the test suite to ensure your changes don't break existing functionality. The `Makefile` provides targets for running tests:

```bash
# Run all tests and checks (blackcheck, typecheck, check_no_typing)
make test

# Run tests with coverage report, omitting specific files
make check_no_typing
```
The `check_no_typing` target runs `pytest --cov-config=.coveragerc --cov=ffsubsync` [Makefile:29](). The `.coveragerc` file specifies files to omit from coverage reports, such as `ffsubsync/ffsubsync_gui.py` and version files [.coveragerc:2](). For more details, see [Testing Framework](#5.1).

Sources: [requirements-dev.txt:4-5](), [Makefile:28-34](), [.coveragerc:1-2]()

### Running the Application in Development Mode

When developing, you can run the application directly from your development environment:

```bash
# Run using Python
python -m ffsubsync.main video.mp4 -i unsynchronized.srt -o synchronized.srt

# Or use the development version of the entry points
python -m ffsubsync.main --help
```

Sources: []()

## Package Structure and Components

Understanding the package structure helps navigate the codebase:

```mermaid
graph TD
    subgraph "Development Package Structure"
        Root["ffsubsync/"] --> Main["main.py: CLI Entry Point"]
        Root --> Speech["speech_transformers.py: Speech Detection"]
        Root --> Subtitles["subtitle_parser.py: Subtitle Processing"]
        Root --> Aligners["aligners.py: Alignment Algorithms"]
        Root --> VAD["vad.py: Voice Activity Detection"] 
        Root --> FileUtils["file_utils.py: File Handling"]
        
        Main --> CLI["CLI Handling"]
        Speech --> VideoTransformer["VideoSpeechTransformer: Extract Speech from Video"]
        Speech --> SubTransformer["SubtitleSpeechTransformer: Extract Speech from Subtitles"]
        VAD --> WebRTC["WebRTCVAD"]
        VAD --> Auditok["AuditokVAD"]
        VAD --> Silero["SileroVAD"]
        
        Aligners --> FFTAligner["FFTAligner: FFT-Based Alignment"]
        Aligners --> MaxScoreAligner["MaxScoreAligner"]
        
        Subtitles --> GenericParser["GenericSubtitleParser"]
        Subtitles --> SubtitleShifting["Subtitle Offset Application"]

        FileUtils --> OpenFileContextManager["open_file: Context Manager for File/URL Handling"]
    end
```

The `ffsubsync/file_utils.py` module provides the `open_file` context manager [ffsubsync/file_utils.py:8-11](), which handles opening local files, standard input/output streams, and remote URLs [ffsubsync/file_utils.py:15-28](). This utility simplifies file access across various input types.

Sources: [ffsubsync/file_utils.py:1-37]()

## Entry Points and Integration

FFSubSync provides multiple entry points that all invoke the same main function:

```mermaid
flowchart TD
    subgraph "Development Entry Points"
        FFS["ffs command"] --> Main["ffsubsync.main.main()"]
        SubSync["subsync command"] --> Main
        FFSubSync["ffsubsync command"] --> Main
        DevRun["python -m ffsubsync.main"] --> Main
    end
    
    Main --> Execution["Command Execution"]
```

When developing new features or fixing bugs, understanding how these entry points connect to the core functionality is essential.

Sources: []()

## Versioning

FFSubSync uses [versioneer](https://github.com/python-versioneer/python-versioneer) for version management, which automatically extracts version information from git tags. This is important to understand when making releases or when testing different versions of the package during development. The `scripts/bump-version.py` script [scripts/bump-version.py:1-19]() is used to increment the version and create a git tag. The `Makefile` includes a `bump` target to execute this script [Makefile:10-11]().

For more details on version management, see [Version Management](#6.1).

Sources: [requirements-dev.txt:9](), [scripts/bump-version.py:1-19](), [Makefile:10-11]()

## Contribution Workflow

Contributions are welcome! Please adhere to the [CODE_OF_CONDUCT.md]() [CODE_OF_CONDUCT.md:1-76]() and follow these general steps:

1.  **Fork the repository** and create a new branch for your feature or bug fix.
2.  **Implement your changes**, ensuring they align with the project's coding standards (checked by `black`, `flake8`, `mypy`).
3.  **Write or update tests** to cover your changes.
4.  **Run all local checks** (`make test`) to ensure everything passes.
5.  **Commit your changes** with a clear and concise message.
6.  **Push your branch** to your fork.
7.  **Open a Pull Request** against the `main` branch of the original repository.

The `scripts/deploy.sh` script [scripts/deploy.sh:1-43]() is used for releasing new versions, which includes checks for a clean working tree and a tagged revision before uploading to PyPI. This script also handles updating the `latest` branch.

Sources: [CODE_OF_CONDUCT.md:1-76](), [scripts/deploy.sh:1-43]()

## Troubleshooting Development Issues

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Ensure ffmpeg is installed and available on PATH |
| Missing dependencies | Run `pip install -r requirements.txt` and `pip install -r requirements-dev.txt` |
| Tests failing | Check output for specific errors, ensure all dependencies are installed |
| Type errors | Run `make typecheck` to identify type issues |
| Code formatting issues | Run `make black` to fix formatting |

## Additional Resources

For developers, these additional resources may be helpful:

1.  [Testing Framework](#5.1) — Unit and integration test architecture, pytest markers, test-data submodule, and per-feature test modules.
2.  [Continuous Integration](#5.2) — GitHub Actions workflows: CI matrix, build, docker-publish, and coverage reporting.
3.  [Core System Architecture](#2) - Understand the overall system design
4.  [Speech Detection](#2.1) - Details on the speech detection subsystem
5.  [Alignment Algorithm](#2.3) - Information about the FFT-based alignment algorithm
6.  [Package Structure and Distribution](#6) - Documentation on the package structure

---


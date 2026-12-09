<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 8 Development · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [venvs/manage_venvs.sh](venvs/manage_venvs.sh)
- [venvs/run_tests.sh](venvs/run_tests.sh)

</details>



This page provides resources and guidance for developers who wish to work on or extend the aeneas codebase. It covers setting up a development environment, running tests, and extending the system with new features. For information about installing aeneas for regular use, see [Installation and Setup](#7).

## Development Environment Setup

Setting up a proper development environment is crucial for working with aeneas. The repository includes helpful scripts to manage Python virtual environments for different Python versions.

### Virtual Environment Management

The `manage_venvs.sh` script provides a comprehensive way to create and manage development environments for aeneas:

```mermaid
flowchart TD
    User["Developer"] -->|"bash manage_venvs.sh <python-version> <action>"| Script["manage_venvs.sh"]
    
    Script -->|"install"| CreateVenv["Create Virtual Environment"]
    Script -->|"deps"| InstallDeps["Install Dependencies"]
    Script -->|"tests"| CopyTests["Copy Tests"]
    Script -->|"sdist"| InstallSDist["Install from Source Dist"]
    Script -->|"uninstall"| RemoveVenv["Remove Virtual Environment"]
    Script -->|"full"| FullSetup["Complete Setup\n(install+deps+tests)"]
    
    CreateVenv --> VenvDir["Virtual Environment Directory"]
    InstallDeps --> DepsInstalled["Numpy, lxml, etc."]
    CopyTests --> TestsReady["Tests Ready to Run"]
    
    subgraph "Supported Python Versions"
        Py27["Python 2.7"]
        Py35["Python 3.5"]
        Py36["Python 3.6"]
        PyPy["PyPy"]
    end
```

Sources: [venvs/manage_venvs.sh:1-292]()

To set up a development environment:

1. **Create a virtual environment**:
   ```bash
   bash venvs/manage_venvs.sh py2.7 install  # For Python 2.7
   # Or
   bash venvs/manage_venvs.sh py3.6 install  # For Python 3.6
   # Or
   bash venvs/manage_venvs.sh pypy install   # For PyPy
   ```

2. **Install dependencies**:
   ```bash
   bash venvs/manage_venvs.sh py2.7 deps
   ```

3. **Complete setup** (create environment, install dependencies, and prepare tests):
   ```bash
   bash venvs/manage_venvs.sh py2.7 full
   ```

### Key Dependencies

The development environment installs the following dependencies:

| Category | Dependencies |
|----------|-------------|
| Core | numpy, lxml |
| Web Services | boto3, requests |
| Text Processing | BeautifulSoup4 |
| Media Processing | Pillow |
| File Formats | tgt, youtube-dl |

Sources: [venvs/manage_venvs.sh:41-82]()

## Testing Framework

aeneas includes a comprehensive testing framework with different test categories to ensure code quality and correctness.

### Test Categories

```mermaid
graph TD
    subgraph "Test Categories"
        Fast["Fast Tests\n(Unit Tests)"]
        Bench["Benchmark Tests\n(Performance)"]
        Tool["Tool Tests\n(CLI Tools)"]
        Long["Long Tests\n(Comprehensive)"]
        Net["Network Tests\n(Web Services)"]
    end
    
    Developer -->|"run_tests.sh"| TestRunner["Test Runner"]
    TestRunner --> Fast
    TestRunner --> Bench
    TestRunner --> Tool
    TestRunner --> Long
    TestRunner --> Net
    
    Fast -->|"Validates"| CoreFunctionality["Core Functionality"]
    Bench -->|"Measures"| Performance["Performance"]
    Tool -->|"Tests"| CLITools["Command Line Tools"]
    Long -->|"Validates"| EdgeCases["Edge Cases & Integration"]
    Net -->|"Tests"| WebServices["Web Services Integration"]
```

Sources: [venvs/run_tests.sh:50-78]()

### Running Tests

The `run_tests.sh` script provides a convenient way to run tests:

```bash
bash venvs/run_tests.sh py2.7 all      # Run all tests
bash venvs/run_tests.sh py2.7 fast     # Run only fast tests
bash venvs/run_tests.sh py2.7 nonet    # Run all tests except network tests
bash venvs/run_tests.sh py2.7 noben    # Run all tests except benchmark tests
```

Tests are run using the `run_all_unit_tests.py` script, which accepts flags to specify test categories:

```
-v: Verbose output
-b: Run benchmark tests
-t: Run tool tests
-l: Run long tests
-n: Run network tests
```

Sources: [venvs/run_tests.sh:1-228]()

## Source Code Structure

Understanding the aeneas source code structure is essential for development.

```mermaid
classDiagram
    class Task {
        +audio_file_path
        +text_file_path
        +sync_map_file_path
        +configuration
        +output_sync_map_file()
    }
    
    class ExecuteTask {
        +task
        +execute()
        -_execute_single_level_task()
        -_execute_multi_level_task()
    }
    
    class AudioProcessing {
        +AudioFile
        +AudioFileMFCC
        +compute_mfcc()
    }
    
    class TextProcessing {
        +TextFile
        +parse_text()
    }
    
    class TTSEngine {
        +BaseTTSWrapper
        +ESpeakTTSWrapper
        +FestivalTTSWrapper
        +synthesize_text()
    }
    
    class Aligner {
        +DTWAligner
        +compute_alignment()
    }
    
    class CExtensions {
        +CDTW
        +CMFCC
        +CEW
        +CFW
    }
    
    Task <-- ExecuteTask
    ExecuteTask --> AudioProcessing
    ExecuteTask --> TextProcessing
    ExecuteTask --> TTSEngine
    ExecuteTask --> Aligner
    AudioProcessing <-- CExtensions
    TTSEngine <-- CExtensions
    Aligner <-- CExtensions
```

## Extending aeneas

aeneas is designed to be extensible in several key areas. Developers can add new functionality while maintaining compatibility with the existing system.

### Core Extension Points

```mermaid
graph TD
    subgraph "Extension Points"
        TTS["Text-to-Speech Engines"]
        OutputFormats["Sync Map Output Formats"]
        AdjustmentAlgorithms["Boundary Adjustment Algorithms"]
        CExtensions["C Extensions"]
    end
    
    TTS -->|"Extend"| TTSEngine["BaseTTSWrapper Class"]
    OutputFormats -->|"Extend"| SyncMapFormatter["SyncMapFormatter Class"]
    AdjustmentAlgorithms -->|"Extend"| ABA["AdjustBoundaryAlgorithm Class"]
    CExtensions -->|"Optimize"| PerformanceCritical["Performance-Critical Code"]
    
    TTSEngine --> CustomTTS["Your Custom TTS Implementation"]
    SyncMapFormatter --> CustomFormat["Your Custom Output Format"]
    ABA --> CustomAlgorithm["Your Custom Adjustment Algorithm"]
    PerformanceCritical --> OptimizedCode["Your Optimized C Implementation"]
```

### Adding a New TTS Engine

To add support for a new Text-to-Speech engine:

1. Create a new class that inherits from `BaseTTSWrapper`
2. Implement the required methods, especially `synthesize_multiple()`
3. Register the new TTS engine in the appropriate configuration system

### Adding a New Output Format

To add a new sync map output format:

1. Add a new output format identifier in the appropriate configuration
2. Create a formatter class that converts the internal sync map representation to the desired format
3. Register the new formatter in the output format handler

### Working with C Extensions

For performance-critical code, aeneas uses C extensions. To work with these extensions:

1. Ensure your development environment has the necessary C/C++ compilers
2. Understand the existing C extensions:
   - CDTW: Dynamic Time Warping implemented in C
   - CMFCC: MFCC extraction implemented in C
   - CEW: eSpeak wrapper in C
   - CFW: Festival wrapper in C++

Sources: [venvs/manage_venvs.sh:153-160]()

## Building and Packaging

The development scripts include functionality for creating source distributions:

```bash
bash venvs/manage_venvs.sh py2.7 sdist     # Install from source distribution
```

This command uninstalls any existing aeneas installation, installs the new distribution, and runs diagnostic checks to ensure everything is working correctly.

Sources: [venvs/manage_venvs.sh:84-162]()

## Development Best Practices

When contributing to aeneas, consider these best practices:

1. **Test Coverage**: Ensure your changes have appropriate test coverage
2. **Documentation**: Update documentation to reflect your changes
3. **Compatibility**: Maintain compatibility with supported Python versions
4. **Performance**: Be mindful of performance implications, especially for audio processing code
5. **C Extensions**: Provide Python fallbacks for C extensions to ensure compatibility

## Contribution Workflow

For contributing to aeneas:

1. Set up your development environment
2. Make your changes
3. Run tests to ensure functionality
4. Create a pull request with a clear description of your changes

---


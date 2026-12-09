<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 6 Command Line Interface · fetched 2026-12-09 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/downloader.py](aeneas/downloader.py)
- [aeneas/tests/net_test_downloader.py](aeneas/tests/net_test_downloader.py)
- [aeneas/tools/abstract_cli_program.py](aeneas/tools/abstract_cli_program.py)
- [aeneas/tools/download.py](aeneas/tools/download.py)
- [docs/source/_static/execute_job_help.txt](docs/source/_static/execute_job_help.txt)
- [docs/source/_static/execute_task_examples.txt](docs/source/_static/execute_task_examples.txt)
- [docs/source/_static/execute_task_examples_all.txt](docs/source/_static/execute_task_examples_all.txt)
- [docs/source/_static/execute_task_help.txt](docs/source/_static/execute_task_help.txt)
- [docs/source/_static/execute_task_help_arg.txt](docs/source/_static/execute_task_help_arg.txt)
- [docs/source/_static/execute_task_list_parameters.txt](docs/source/_static/execute_task_list_parameters.txt)
- [docs/source/_static/execute_task_list_values.txt](docs/source/_static/execute_task_list_values.txt)
- [docs/source/clitutorial.rst](docs/source/clitutorial.rst)

</details>



This document provides comprehensive documentation for the command line tools available in the aeneas package. The command line interface (CLI) allows users to access and control aeneas functionality through terminal commands without writing Python code. For information about using aeneas as a Python library, see [Python API](#2.1).

## CLI Architecture Overview

All command line tools in aeneas are built on a common foundation that handles argument parsing, help display, logging, and error management. The diagram below illustrates the architecture of the CLI system:

```mermaid
classDiagram
    class AbstractCLIProgram {
        +NAME
        +HELP
        +run(arguments)
        +perform_command()
        +print_help()
        +print_error()
        +print_info()
        +exit(code)
    }
    
    class ExecuteTaskCLI {
        +NAME = "execute_task"
        +HELP
        +perform_command()
        +check_input_parameters()
        +process_task()
    }
    
    class ExecuteJobCLI {
        +NAME = "execute_job"
        +HELP
        +perform_command()
        +validate_job_container()
        +process_job()
    }
    
    class DownloadCLI {
        +NAME = "download"
        +HELP
        +perform_command()
    }
    
    AbstractCLIProgram <|-- ExecuteTaskCLI
    AbstractCLIProgram <|-- ExecuteJobCLI
    AbstractCLIProgram <|-- DownloadCLI
    
    note for AbstractCLIProgram "Base class for all CLI tools"
    note for ExecuteTaskCLI "Processes a single synchronization task"
    note for ExecuteJobCLI "Processes multiple tasks as a batch job"
    note for DownloadCLI "Downloads media from external sources"
```

Sources: [aeneas/tools/abstract_cli_program.py:43-457]()

The `AbstractCLIProgram` class provides common functionality that all CLI tools inherit, including:

- Argument parsing and command execution
- Help message generation
- Verbosity control and logging
- Error handling and reporting
- File validation utilities

## Common CLI Features

All aeneas command line tools share these common features and options:

### Standard Help Commands

```
-h                  # Print short help message
--help              # Print detailed help message
--version           # Print program name and version information
--help-rconf        # List all runtime configuration parameters
```

### Verbosity and Logging Options

```
-v, --verbose       # Enable verbose output to console
-vv, --very-verbose # Enable more detailed verbose output with timestamps
-l, --log           # Log output to a temporary file
-l=FILE, --log=FILE # Log output to a specific file
```

### Runtime Configuration

```
-r=CONF, --runtime-configuration=CONF # Apply custom runtime configuration
```

The runtime configuration allows fine-tuning of various processing parameters. Runtime configuration strings use a `key1=value1|key2=value2` format.

Sources: [aeneas/tools/abstract_cli_program.py:84-107](), [aeneas/tools/abstract_cli_program.py:278-322](), [docs/source/clitutorial.rst:434-546]()

## Primary CLI Tools

### execute_task

The `execute_task` tool is the primary interface for processing a single audio-text synchronization task. It takes an audio file, a text file, configuration parameters, and produces a synchronized map output file.

#### Basic Usage

```
python -m aeneas.tools.execute_task AUDIO_FILE TEXT_FILE CONFIG_STRING OUTPUT_FILE [OPTIONS]
```

For YouTube audio sources:
```
python -m aeneas.tools.execute_task YOUTUBE_URL TEXT_FILE CONFIG_STRING OUTPUT_FILE -y [OPTIONS]
```

#### Key Options

- `--skip-validator`: Skip validation of the configuration string
- `--rate`: Print the rate (characters per second) of each fragment
- `--zero`: Print fragments with zero duration
- `--output-html`: Generate an HTML file for fine-tuning
- `--presets-word`: Apply presets for word-level alignment
- `-y, --youtube`: Download audio from YouTube instead of using a local file

#### Configuration Parameters

The CONFIG_STRING parameter uses a pipe-separated format:

```
key1=value1|key2=value2|key3=value3
```

Common parameters include:

- `is_text_type`: Format of the text file (plain, parsed, subtitles, etc.)
- `task_language`: Language of the text (e.g., eng, ita, deu)
- `os_task_file_format`: Format of the output sync map file (json, smil, srt, etc.)

To list all available parameters:
```
python -m aeneas.tools.execute_task --list-parameters
```

To list values for a specific parameter:
```
python -m aeneas.tools.execute_task --list-values=PARAM
```

#### Built-in Examples

The tool includes many built-in examples that can be run to demonstrate various features:

```
python -m aeneas.tools.execute_task --examples      # List basic examples
python -m aeneas.tools.execute_task --examples-all  # List all examples
python -m aeneas.tools.execute_task --example-json  # Run a specific example
```

Sources: [docs/source/clitutorial.rst:86-432](), [docs/source/_static/execute_task_help.txt:1-38](), [docs/source/_static/execute_task_help_arg.txt:1-59]()

### execute_job

The `execute_job` tool processes multiple synchronization tasks as a batch job. It takes a container (ZIP file or directory) with multiple audio and text files plus a configuration file.

#### Basic Usage

```
python -m aeneas.tools.execute_job CONTAINER OUTPUT_DIR [CONFIG_STRING] [OPTIONS]
```

#### Container Structure

A typical job container includes:
- Audio files
- Text files
- A configuration file (`config.txt` or `config.xml`)

Example of a job container structure:
```
job.zip
├── config.txt
└── OEBPS
    └── Resources
        ├── sonnet001.mp3
        ├── sonnet001.txt
        ├── sonnet002.mp3
        ├── sonnet002.txt
        ├── sonnet003.mp3
        └── sonnet003.txt
```

#### Configuration Files

Two formats are supported:

1. **TXT Config** (`config.txt`) - Simple, all tasks share the same settings
2. **XML Config** (`config.xml`) - More flexible, allows different settings per task

Sources: [docs/source/clitutorial.rst:566-683](), [docs/source/_static/execute_job_help.txt:1-28]()

### download

The `download` tool provides functionality to download audio files from online sources, primarily YouTube videos.

#### Basic Usage

```
python -m aeneas.tools.download YOUTUBE_URL [OUTPUT_FILE] [OPTIONS]
```

#### Key Options

- `--list`: List available audio streams without downloading
- `--format=IDX`: Download audio stream with a specific format
- `--largest-audio`: Download the largest audio stream (default)
- `--smallest-audio`: Download the smallest audio stream

#### Requirements

The download tool requires the `youtube-dl` Python module to be installed:
```
pip install youtube-dl
```

Sources: [aeneas/downloader.py:25-242](), [aeneas/tools/download.py:24-125]()

## CLI Workflow

The following diagram illustrates the typical workflow for using the aeneas CLI tools:

```mermaid
flowchart TB
    subgraph "Input Preparation"
        A["Audio File"] --> |"Local file"| C["execute_task"]
        T["Text File"] --> C
        
        Y["YouTube URL"] --> |"-y flag"| C
        
        X["Configuration String"] --> C
    end
    
    subgraph "Single Task Processing"
        C --> V["(Optional) Validation"]
        V --> P["Task Processing"]
        P --> O["Sync Map Output"]
    end
    
    subgraph "Batch Processing"
        MA["Multiple Audio Files"] --> J["Container (ZIP)"]
        MT["Multiple Text Files"] --> J
        CF["Config File"] --> J
        
        J --> E["execute_job"]
        E --> MO["Multiple Sync Maps Output"]
    end
    
    O --> U["Use in Applications"]
    MO --> U
```

Sources: [docs/source/clitutorial.rst:6-107](), [docs/source/clitutorial.rst:566-599]()

## YouTube Integration

Aeneas provides the ability to download audio from YouTube videos for alignment purposes. This functionality is integrated into both the `execute_task` tool and the dedicated `download` tool.

### Using YouTube with execute_task

```
python -m aeneas.tools.execute_task YOUTUBE_URL TEXT_FILE CONFIG_STRING OUTPUT_FILE -y [OPTIONS]
```

Additional YouTube-specific options:
- `--keep-audio`: Do not delete the downloaded audio file after processing
- `--largest-audio`: Download the largest audio stream (default)

### Standalone Download Tool

For more control over the download process, use the dedicated download tool:

```
python -m aeneas.tools.download YOUTUBE_URL [OUTPUT_FILE] [OPTIONS]
```

#### Download Process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Download CLI"
    participant Downloader
    participant YouTubeDL
    participant FileSystem
    
    User->>CLI: Run download command
    CLI->>Downloader: Create Downloader instance
    Downloader->>YouTubeDL: Extract video information
    YouTubeDL-->>Downloader: Return available audio streams
    
    alt --list option specified
        Downloader-->>CLI: Return stream list
        CLI-->>User: Display available streams
    else Normal download
        Downloader->>Downloader: Select best stream
        Downloader->>YouTubeDL: Download selected stream
        YouTubeDL->>FileSystem: Save audio file
        Downloader-->>CLI: Return file path
        CLI-->>User: Display success message
    end
```

Sources: [aeneas/downloader.py:66-242](), [aeneas/tools/download.py:39-125](), [docs/source/clitutorial.rst:413-432]()

## Example Commands

Here are some practical examples of using the CLI tools:

### Basic Task with JSON Output

```bash
python -m aeneas.tools.execute_task audio.mp3 text.txt "is_text_type=plain|task_language=eng|os_task_file_format=json" output.json
```

### YouTube Audio with SRT Output

```bash
python -m aeneas.tools.execute_task https://www.youtube.com/watch?v=VIDEO_ID text.txt "is_text_type=subtitles|task_language=eng|os_task_file_format=srt" output.srt -y
```

### Word-Level Alignment

```bash
python -m aeneas.tools.execute_task audio.mp3 words.txt "is_text_type=plain|task_language=eng|os_task_file_format=json" output.json --presets-word
```

### Processing a Job Container

```bash
python -m aeneas.tools.execute_job job.zip output_dir/
```

### Downloading Audio from YouTube

```bash
python -m aeneas.tools.download https://www.youtube.com/watch?v=VIDEO_ID output.mp3
```

### Listing Available Audio Streams

```bash
python -m aeneas.tools.download https://www.youtube.com/watch?v=VIDEO_ID --list
```

Sources: [docs/source/clitutorial.rst:144-145](), [docs/source/clitutorial.rst:420-421](), [docs/source/_static/execute_job_help.txt:24-26](), [aeneas/tools/download.py:56-62]()

## Runtime Configuration

The runtime configuration allows fine-tuning of internal parameters. These are passed using the `-r` or `--runtime-configuration` switch.

### Common Runtime Configuration Examples

| Purpose | Configuration String |
|---------|----------------------|
| Disable C extensions | `-r="c_extensions=False"` |
| Set DTW margin to 10 seconds | `-r="dtw_margin=10"` |
| Use Festival TTS instead of eSpeak | `-r="tts=festival"` |
| Set time resolution to 0.05 seconds | `-r="mfcc_window_length=0.150\|mfcc_window_shift=0.050"` |
| Use AWS Polly TTS with caching | `-r="tts=aws\|tts_cache=True"` |
| Set temporary directory | `-r="tmp_path=/path/to/tmp/"` |

Sources: [docs/source/clitutorial.rst:433-547]()

## CLI Implementation Details

The CLI tools in aeneas follow an object-oriented architecture centered around the `AbstractCLIProgram` class. This approach ensures consistent behavior across all tools while allowing each specific tool to implement its unique functionality.

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant CLI as "Concrete CLI Class"
    participant Abstract as "AbstractCLIProgram"
    participant Core as "Core Aeneas Components"
    
    User->>Main: Run command (sys.argv)
    Main->>CLI: Create instance
    Main->>CLI: Call run(sys.argv)
    CLI->>Abstract: run(sys.argv)
    
    Abstract->>Abstract: Parse common options
    Abstract->>Abstract: Setup logging
    Abstract->>CLI: perform_command()
    
    CLI->>Core: Perform actual work
    Core-->>CLI: Return results
    
    CLI-->>Abstract: Return exit code
    Abstract-->>Main: Exit with code
    Main-->>User: Display output
```

The `AbstractCLIProgram` provides several key services to concrete CLI implementations:

1. **Argument parsing** - Processing command line arguments consistently
2. **Help generation** - Standardized help formatting
3. **Logging** - Console and file-based logging
4. **Error handling** - Consistent error reporting
5. **Input/output validation** - File existence and permission checking

Sources: [aeneas/tools/abstract_cli_program.py:44-136](), [aeneas/tools/abstract_cli_program.py:279-386]()

## Conclusion

The aeneas command line interface provides powerful tools for audio-text synchronization without requiring Python programming knowledge. The primary tools—`execute_task`, `execute_job`, and `download`—offer a comprehensive set of features for both single-task processing and batch operations.

For more details on specific aspects of the CLI tools, see:
- [execute_task Tool](#6.1) for detailed documentation on processing single tasks
- [execute_job Tool](#6.2) for batch processing of multiple tasks
- [Other CLI Tools](#6.3) for additional utilities like download and convert_syncmap

---


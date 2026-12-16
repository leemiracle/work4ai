<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 5 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/args.py](lib/cli/args.py)
- [lib/utils.py](lib/utils.py)
- [locales/es/LC_MESSAGES/lib.cli.args.mo](locales/es/LC_MESSAGES/lib.cli.args.mo)
- [locales/es/LC_MESSAGES/lib.cli.args.po](locales/es/LC_MESSAGES/lib.cli.args.po)
- [locales/kr/LC_MESSAGES/lib.cli.args.mo](locales/kr/LC_MESSAGES/lib.cli.args.mo)
- [locales/kr/LC_MESSAGES/lib.cli.args.po](locales/kr/LC_MESSAGES/lib.cli.args.po)
- [locales/lib.cli.args.pot](locales/lib.cli.args.pot)
- [locales/ru/LC_MESSAGES/lib.cli.args.mo](locales/ru/LC_MESSAGES/lib.cli.args.mo)
- [locales/ru/LC_MESSAGES/lib.cli.args.po](locales/ru/LC_MESSAGES/lib.cli.args.po)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)

</details>



This wiki page documents the command line interface (CLI) for Faceswap, which allows users to run the core operations (extract, train, convert) and various utilities via terminal commands. For information about the graphical user interface, see [Graphical User Interface](#6).

## Overview

The command line interface provides a structured way to access all Faceswap functionality through terminal commands. It handles argument parsing, validation, and script execution across all Faceswap operations.

```mermaid
flowchart TD
    User["User"] -->|"faceswap.py [command] [options]"| CLI["Command Line Interface"]
    CLI --> Extract["Extract Process"]
    CLI --> Train["Train Process"]
    CLI --> Convert["Convert Process"]
    CLI --> Tools["Utility Tools"]
    
    Extract --> Plugins["Plugin System"]
    Train --> Plugins
    Convert --> Plugins
    
    subgraph "Command Processing"
        ArgParser["Argument Parser"] --> Validation["Argument Validation"]
        Validation --> ScriptExecution["Script Execution"]
    end
    
    CLI --> ArgParser
```

Sources: [lib/cli/args.py:86-127](), [scripts/convert.py:65-266](), [scripts/extract.py:30-180]()

## CLI Architecture

The CLI system is built using Python's `argparse` library with custom extensions for better help formatting, validation, and execution.

```mermaid
classDiagram
    class FullHelpArgumentParser {
        +error(message)
    }
    
    class SmartFormatter {
        +_split_lines(text, width)
    }
    
    class FaceSwapArgs {
        +global_arguments
        +argument_list
        +optional_arguments
        +get_info()
        +get_argument_list()
        +get_optional_arguments()
        +_get_global_arguments()
    }
    
    class ScriptExecutor {
        +execute_script(arguments)
    }
    
    FullHelpArgumentParser <|-- argparse.ArgumentParser
    SmartFormatter <|-- argparse.HelpFormatter
    FaceSwapArgs --> FullHelpArgumentParser
    FaceSwapArgs --> SmartFormatter
    FaceSwapArgs --> ScriptExecutor
```

Sources: [lib/cli/args.py:26-31](), [lib/cli/args.py:33-84](), [lib/cli/args.py:87-294]()

### Key Components

1. **FullHelpArgumentParser** - Extends `argparse.ArgumentParser` to display full help text when errors occur
2. **SmartFormatter** - Extends `argparse.HelpFormatter` to allow custom formatting in help text
3. **FaceSwapArgs** - Base class for defining command line arguments for all Faceswap commands
4. **ScriptExecutor** - Executes the appropriate script based on the given command

## Command Structure

All Faceswap commands follow this general structure:

```
python faceswap.py [command] [options]
```

Where `[command]` is one of:
- `extract` - Extract faces from images/videos
- `train` - Train a model on extracted faces
- `convert` - Apply the trained model to swap faces
- Various utility commands (e.g., `effmpeg`, `sort`, etc.)

## Global Arguments

These arguments are available for all Faceswap commands:

| Argument | Description |
|----------|-------------|
| `-h, --help` | Show help message and exit |
| `-X, --exclude-gpus` | Exclude specific GPUs from use |
| `-C, --configfile` | Override saved config with custom config file |
| `-L, --loglevel` | Set log level (INFO, VERBOSE, DEBUG, TRACE) |
| `-F, --logfile` | Path to store log file |

Sources: [lib/cli/args.py:170-237]()

## Command Execution Flow

When you run a Faceswap command, this is what happens behind the scenes:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "faceswap.py"
    participant Parser as "FullHelpArgumentParser"
    participant FaceSwapArgs
    participant ScriptExecutor
    participant Script as "Command Script (extract.py, etc.)"
    
    User->>CLI: "python faceswap.py [command] [options]"
    CLI->>Parser: Parse command and options
    Parser->>FaceSwapArgs: Create command-specific parser
    FaceSwapArgs->>Parser: Add arguments to parser
    Parser->>FaceSwapArgs: Parse and validate arguments
    FaceSwapArgs->>ScriptExecutor: Execute script with arguments
    ScriptExecutor->>Script: Initialize script with arguments
    Script->>User: Execute operation and return results
```

Sources: [lib/cli/args.py:106-121]()

## Main Commands

### Extract Command

The extract command detects faces in images or videos, aligns them, and saves them for training.

#### Key Options

| Option | Description |
|--------|-------------|
| `-i, --input-dir` | Input directory of images or video |
| `-o, --output-dir` | Output directory for extracted faces |
| `-D, --detector` | Detector to use (opencv, mtcnn, s3fd, etc.) |
| `-A, --aligner` | Aligner to use (fan, cv2-dnn) |
| `-nm, --normalization` | Normalize images (None, clahe, hist, mean) |
| `-r, --rotate-images` | Rotate images to find more faces |
| `-min, --min-size` | Minimum size of face to extract |
| `-sk, --skip-existing` | Skip frames already extracted |
| `-sf, --skip-faces` | Skip frames where no faces were detected |

Example:
```bash
python faceswap.py extract -i /path/to/input -o /path/to/faces -D s3fd -A fan
```

Sources: [scripts/extract.py:30-62](), [scripts/extract.py:135-179]()

### Train Command

The train command trains a model on extracted faces.

#### Key Options

| Option | Description |
|--------|-------------|
| `-A, --input-A` | Input directory for face set A |
| `-B, --input-B` | Input directory for face set B |
| `-m, --model-dir` | Directory to save model |
| `-t, --trainer` | Trainer to use (original, dfaker, etc.) |
| `-bs, --batch-size` | Batch size for training |
| `-it, --iterations` | Training iterations |
| `-s, --save-interval` | Save interval for model snapshots |
| `-ss, --snapshot` | Snapshot interval for sample creation |

Example:
```bash
python faceswap.py train -A /path/to/faces/a -B /path/to/faces/b -m /path/to/model -t original -bs 16
```

### Convert Command

The convert command applies the trained model to swap faces in images or videos.

#### Key Options

| Option | Description |
|--------|-------------|
| `-i, --input-dir` | Input directory of images or video |
| `-o, --output-dir` | Output directory for converted images/video |
| `-m, --model-dir` | Directory containing the trained model |
| `-a, --alignments` | Path to alignments file |
| `-w, --writer` | Writer plugin to use (opencv, ffmpeg, etc.) |
| `-c, --color-adjustment` | Color adjustment method |
| `-M, --mask-type` | Masker to use (none, extended, etc.) |
| `-ref, --reference-video` | Reference video for frame rate/resolution |

Example:
```bash
python faceswap.py convert -i /path/to/input -o /path/to/output -m /path/to/model
```

Sources: [scripts/convert.py:65-107](), [scripts/convert.py:148-199]()

## Argument Processing

```mermaid
flowchart TD
    Start["User enters command"] --> ParseCmd["Parse command"]
    ParseCmd --> GetArgs["Get command-specific arguments"]
    GetArgs --> AddGlobal["Add global arguments"]
    AddGlobal --> Parse["Parse all arguments"]
    Parse --> ValidateArgs["Validate arguments"]
    ValidateArgs --> Execute["Execute script with arguments"]
    
    subgraph "FaceSwapArgs class"
        GetArgs
        AddGlobal
        ValidateArgs
    end
```

Sources: [lib/cli/args.py:268-276](), [lib/cli/args.py:277-293]()

## Internationalization

The CLI supports multiple languages through the `gettext` translation system. The following languages are supported:

- English (default)
- Spanish
- Russian
- Korean

```mermaid
flowchart LR
    CLI["CLI Text"] --> Gettext["gettext"]
    Gettext --> Locale["Locale Detection"]
    Locale --> Translations["Translation Files (.po/.mo)"]
    Translations --> User["Localized Output"]
```

Sources: [lib/cli/args.py:21-23](), [locales/ru/LC_MESSAGES/lib.cli.args.po](), [locales/es/LC_MESSAGES/lib.cli.args.po](), [locales/kr/LC_MESSAGES/lib.cli.args.po]()

## Configuration System

The CLI can load configuration from files instead of requiring all options to be specified on the command line.

```mermaid
flowchart TD
    Command["Command Line Options"] --> |Override| ConfigFile["Configuration File"]
    ConfigFile --> |Load| Plugin["Plugin Configuration"]
    Plugin --> Execute["Execute Command"]
```

Sources: [lib/cli/args.py:196-202]()

## Backend Selection

Faceswap supports multiple backends (CPU, NVIDIA, DirectML, ROCm, Apple Silicon), and the CLI handles selecting and configuring the appropriate backend.

```mermaid
flowchart TD
    CLI["CLI Arguments"] --> BackendCheck{"Backend Check"}
    BackendCheck --> |"-X, --exclude-gpus"| GPUSelection["GPU Selection"]
    GPUSelection --> |Selected Backend| CommandExecution["Command Execution"]
    BackendCheck --> |No GPU Options| DefaultBackend["Default Backend from .faceswap"]
    DefaultBackend --> CommandExecution
```

Sources: [lib/utils.py:34-122](), [lib/cli/args.py:181-194](), [lib/cli/args.py:277-293]()

## Common Issues and Tips

1. **Missing arguments**: Make sure to include all required positional arguments for the command.

2. **Path issues**: Use absolute paths or properly escape relative paths when specifying directories.

3. **GPU issues**: If you encounter GPU-related errors, use `-X` to exclude problematic GPUs.

4. **Log levels**: 
   - `INFO`: Default level, shows general progress information
   - `VERBOSE`: More detailed information
   - `DEBUG`: Developer-level information for troubleshooting
   - `TRACE`: Extremely detailed logging (creates very large log files)

5. **Getting help**: Use `-h` or `--help` with any command to see detailed help information:
   ```bash
   python faceswap.py extract -h
   ```

---


<!-- source: DeepWiki mcp.deepwiki.com · repo volatilityfoundation/volatility3 · page 5 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yaml](.github/workflows/ruff.yaml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [volatility3/cli/__init__.py](volatility3/cli/__init__.py)
- [volatility3/cli/volshell/__init__.py](volatility3/cli/volshell/__init__.py)
- [volatility3/framework/exceptions.py](volatility3/framework/exceptions.py)
- [volatility3/framework/interfaces/plugins.py](volatility3/framework/interfaces/plugins.py)
- [volatility3/framework/layers/avml.py](volatility3/framework/layers/avml.py)
- [volatility3/framework/layers/cloudstorage.py](volatility3/framework/layers/cloudstorage.py)
- [volatility3/framework/layers/resources.py](volatility3/framework/layers/resources.py)
- [volatility3/framework/plugins/layerwriter.py](volatility3/framework/plugins/layerwriter.py)
- [volatility3/framework/symbols/windows/pdb.json](volatility3/framework/symbols/windows/pdb.json)
- [volatility3/framework/symbols/windows/pdbconv.py](volatility3/framework/symbols/windows/pdbconv.py)
- [volshell.py](volshell.py)

</details>



This page documents the command-line interface (CLI) for Volatility 3, which is the primary way users interact with the framework to perform memory analysis tasks. For information about the interactive shell environment, see [VolShell Interactive Environment](#5.1).

## Overview

Volatility 3's CLI provides a standardized way to:
- Discover available plugins
- Request necessary information from users
- Apply automagic modules to automatically configure memory images
- Execute plugins
- Display analysis results

The CLI is implemented primarily in the `CommandLine` class found in the framework's CLI module.

Sources: [volatility3/cli/__init__.py:88-922]()

## Architecture

The Command Line Interface serves as a bridge between the user and the Volatility 3 framework. It handles argument parsing, plugin selection, configuration setup, and result rendering.

```mermaid
flowchart TD
    User["User"] --> |"Executes via command line"| CLI["Command Line Interface (vol.py)"]
    CLI --> |"Parses arguments"| AP["Argument Parsing"]
    CLI --> |"Finds and loads"| P["Available Plugins"]
    CLI --> |"Selects and runs"| AM["Automagic Modules"]
    CLI --> |"Sets up"| C["Configuration"]
    CLI --> |"Constructs"| PL["Plugin Instance"]
    CLI --> |"Handles"| E["Exceptions"]
    
    PL --> |"Runs"| PR["Plugin Run"]
    PR --> |"Produces"| TG["TreeGrid Results"]
    TG --> |"Renders through"| R["Renderer"]
    R --> |"Outputs to"| User
    
    subgraph "Configuration"
        C 
        CS["Context"]
        LS["Layer Stacking"]
        SR["Symbol Resolution"]
    end
    
    C --> CS
    C --> LS
    C --> SR
```

Sources: [volatility3/cli/__init__.py:103-516]()

## Command Structure

The Volatility 3 CLI uses a command structure where a main command (`vol`) is followed by global options, a plugin name, and plugin-specific options:

```
vol [global options] plugin_name [plugin options]
```

When executed, the CLI follows this workflow:
1. Loads system defaults
2. Parses global arguments
3. Discovers and registers available plugins
4. Processes the selected plugin and its requirements
5. Configures the execution context
6. Runs the plugin
7. Renders the results

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CommandLine"
    participant Parser as "ArgumentParser"
    participant Plugins as "Plugin System"
    participant Context as "Context"
    participant Automagic as "Automagic"
    participant SelectedPlugin as "Selected Plugin"
    participant Renderer as "Renderer"
    
    User->>CLI: vol command with arguments
    CLI->>CLI: load_system_defaults()
    CLI->>Parser: Create ArgumentParser
    CLI->>Parser: Add global arguments
    CLI->>Plugins: import_files() to discover plugins
    CLI->>Parser: Add plugin subparsers
    Parser->>Parser: Parse arguments
    CLI->>Context: Create Context
    CLI->>Context: Populate configuration
    CLI->>Automagic: choose_automagic()
    CLI->>SelectedPlugin: construct_plugin()
    SelectedPlugin->>SelectedPlugin: run()
    SelectedPlugin-->>CLI: Return TreeGrid
    CLI->>Renderer: Create renderer
    CLI->>Renderer: render(TreeGrid)
    Renderer-->>User: Display results
```

Sources: [volatility3/cli/__init__.py:103-156](), [volatility3/cli/__init__.py:266-394]()

## Basic Usage

### Running Volatility

Volatility 3 can be run using the `vol` command, which is defined in the project configuration:

```
vol -f <memory_image> <plugin_name> [plugin_options]
```

For example:
```
vol -f /home/user/samples/memory.dmp windows.info
```

Sources: [README.md:29-42](), [pyproject.toml:65-66]()

### Listing Available Plugins

Plugins are automatically discovered and registered when Volatility 3 starts. You can see the list of available plugins by running the help command:

```
vol --help
```

Sources: [volatility3/cli/__init__.py:345-364]()

### Plugin Selection and Help

To get help for a specific plugin:

```
vol <plugin_name> --help
```

This displays the plugin's description, available options, and usage information.

Sources: [volatility3/cli/__init__.py:376-382]()

## Global Configuration Options

The CLI supports several global options that affect how Volatility 3 operates:

| Option | Description |
|--------|-------------|
| `-f, --file` | Specifies the memory image file to analyze |
| `-v, --verbosity` | Increases output verbosity (can be used multiple times) |
| `-p, --plugin-dirs` | Specifies additional plugin directories |
| `-s, --symbol-dirs` | Specifies additional symbol directories |
| `-c, --config` | Loads configuration from a JSON file |
| `-o, --output-dir` | Directory for output files |
| `--parallelism` | Enables parallel processing (processes, threads, or off) |
| `--cache-path` | Changes the default path for caching |
| `--offline` | Prevents online searches for symbol files |
| `--write-config` | Writes configuration to a file |
| `-r, --renderer` | Specifies the output renderer |
| `-q, --quiet` | Suppresses progress feedback |

Sources: [volatility3/cli/__init__.py:119-236]()

## Memory Image Specification

The most common way to specify a memory image is using the `-f` option:

```
vol -f /path/to/memory.dmp windows.info
```

This is actually shorthand for the automagic layer stacker configuration. Internally, the CLI converts this to a URI for the layer stacker:

```
vol --single-location=file:///path/to/memory.dmp windows.info
```

Volatility 3 supports various input formats through its layer system, including:
- Raw memory dumps
- Crash dumps
- Hibernation files
- Various virtualization formats
- Cloud storage (with appropriate plugins)

Sources: [volatility3/cli/__init__.py:414-422](), [volatility3/framework/layers/resources.py:104-281](), [volatility3/framework/layers/cloudstorage.py:1-56](), [volatility3/framework/layers/avml.py:1-231]()

## Output and Rendering

The CLI provides different renderers for output formatting:

| Renderer | Description |
|----------|-------------|
| quick | Default renderer that displays a simple table |
| pretty-text | More visually appealing text renderer |
| json | JSON formatted output |
| csv | CSV formatted output |
| null | No output (useful for performance testing) |

Example:
```
vol -f memory.dmp windows.pslist --renderer=csv
```

You can also filter output and hide columns:
```
vol -f memory.dmp windows.pslist --filter PID=4 --hide-columns offset
```

Sources: [volatility3/cli/__init__.py:109-114](), [volatility3/cli/__init__.py:252-264]()

## File Handling

Volatility 3 plugins can generate files as part of their output, such as extracted artifacts. These files are managed through the `FileHandlerInterface`:

```mermaid
classDiagram
    class FileHandlerInterface {
        <<interface>>
        +String preferred_filename
        +__init__(filename)
        +close()
        +sanitize_filename()
    }
    
    class CLIFileHandler {
        -_get_final_filename()
    }
    
    class CLIMemFileHandler {
        +close()
    }
    
    class CLIDirectFileHandler {
        +close()
    }
    
    FileHandlerInterface <|-- CLIFileHandler
    CLIFileHandler <|-- CLIMemFileHandler
    CLIFileHandler <|-- CLIDirectFileHandler
```

The CLI provides two implementations:
- `CLIDirectFileHandler`: Writes directly to a file
- `CLIMemFileHandler`: Buffers in memory and writes at close time

Files are automatically written to the output directory specified by `-o/--output-dir`.

Sources: [volatility3/cli/__init__.py:763-858](), [volatility3/framework/interfaces/plugins.py:22-83]()

## Error Handling

The CLI implements comprehensive error handling to provide useful feedback when something goes wrong:

1. **Requirements validation errors**: When plugin requirements can't be satisfied
2. **Memory access errors**: When the memory file is invalid or a memory address can't be accessed
3. **Symbol errors**: Issues with symbol tables or symbol lookups
4. **Layer errors**: Problems with memory layers
5. **General plugin errors**: Other errors that occur during plugin execution

When an error occurs, the CLI tries to provide specific guidance on how to resolve it:

```mermaid
flowchart TD
    Run["vol.run()"] --> Try["Try to run plugin"]
    Try --> |"Unsatisfied requirements"| UE["process_unsatisfied_exceptions()"]
    Try --> |"Plugin execution error"| PE["process_exceptions()"]
    
    UE --> TR["Translation layer error?"]
    UE --> SR["Symbol table error?"]
    
    TR --> |"Yes"| TRH["Provide layer guidance"]
    SR --> |"Yes"| SRH["Provide symbol guidance"]
    
    PE --> IA["Is InvalidAddressException?"]
    PE --> SE["Is SymbolError?"]
    PE --> LE["Is LayerException?"]
    PE --> ME["Is MissingModuleException?"]
    PE --> OE["Other error"]
    
    IA --> |"Yes"| IAH["Show address, layer, and possible causes"]
    SE --> |"Yes"| SEH["Show symbol and table details"]
    LE --> |"Yes"| LEH["Show layer details"]
    ME --> |"Yes"| MEH["Show missing module"]
    OE --> GH["Show generic help and bug URL"]
```

Sources: [volatility3/cli/__init__.py:578-665](), [volatility3/cli/__init__.py:667-701](), [volatility3/framework/exceptions.py:1-165]()

## Configuration System

The CLI uses a hierarchical configuration system to manage settings:

1. **Default configuration**: Loaded from system defaults
2. **CLI arguments**: Provided on the command line
3. **Configuration files**: Loaded with the `--config` option
4. **Extensions**: Added with the `--extend` option

Configuration is populated into a context object that is passed to plugins:

```mermaid
flowchart TD
    Start["CLI Startup"] --> SD["Load System Defaults"]
    SD --> AP["Parse Arguments"]
    AP --> FC["Load File Config if specified"]
    FC --> PRC["Process CLI arguments"]
    PRC --> EXT["Apply Extensions"]
    EXT --> PC["Populate Context Configuration"]
    PC --> CP["Construct Plugin"]
    CP --> RP["Run Plugin"]
    
    subgraph "Context Configuration"
        CC["Context.config"]
        BL["Base Layers"]
        PLC["Plugin Config"]
        AM["Automagic Settings"]
    end
    
    PC --> CC
    CC --> BL
    CC --> PLC
    CC --> AM
```

Sources: [volatility3/cli/__init__.py:534-576](), [volatility3/cli/__init__.py:703-751]()

## Example Usage

Here are some common examples of using the Volatility 3 CLI:

### Basic System Information
```
vol -f memory.dmp windows.info
```

### Process Listing
```
vol -f memory.dmp windows.pslist
```

### Finding Hidden Processes
```
vol -f memory.dmp windows.psscan
```

### Extracting Registry Hives
```
vol -f memory.dmp windows.registry.hivelist
```

### Network Connections
```
vol -f memory.dmp windows.netstat
```

### Memory Dump Analysis with Increased Verbosity
```
vol -vvv -f memory.dmp windows.modules
```

### Saving Plugin Output to CSV
```
vol -f memory.dmp windows.pslist --renderer=csv -o /path/to/output
```

### Using a Configuration File
```
vol -c config.json windows.dlllist
```

Sources: [README.md:28-42]()

## Performance Considerations

The CLI has several features to improve performance:

1. **Parallelism**: Enable with `--parallelism` (processes or threads)
2. **Caching**: Symbol information is cached between runs
3. **Progress reporting**: Can be disabled with `--quiet` for batch processing

Additional layers such as those for cloud storage can affect performance based on network conditions.

Sources: [volatility3/cli/__init__.py:136-146](), [volatility3/cli/__init__.py:318-332]()

---


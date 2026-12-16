<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



The CANtools Command Line Interface (CLI) provides a set of powerful utilities for working with CAN bus data directly from the terminal. This page covers the available commands, their options, and usage patterns. For information about the Python API, see [Basic Usage](#1.2).

## Overview

The CANtools CLI is accessible after installation through the `cantools` command or via `python -m cantools`. It offers several subcommands for common CAN bus operations:

```mermaid
flowchart TD
    User[fa:fa-user "User"] --> CLI["fa:fa-terminal cantools"]
    CLI --> Decode["decode\nDecode CAN frames"]
    CLI --> Monitor["monitor\nMonitor CAN bus in real-time"]
    CLI --> Plot["plot\nVisualize signal data"]
    CLI --> GenC["generate_c_source\nGenerate C code"]
    CLI --> Convert["convert\nConvert database formats"]
    CLI --> Dump["dump\nDump database in human-readable format"]
    CLI --> List["list\nList database information"]
    
    Decode --> Files["CAN database files\n(DBC, KCD, SYM, ARXML, CDD)"]
    Monitor --> Files
    Plot --> Files
    GenC --> Files
    Convert --> Files
    Dump --> Files
    List --> Files
```

Sources: [README.rst:84-379]()

## General Usage Pattern

All CLI commands follow this general syntax:

```
cantools <command> [options] <database-file> [additional-arguments]
```

Where:
- `<command>` is one of the available subcommands (decode, monitor, etc.)
- `[options]` are command-specific options
- `<database-file>` is the path to a CAN database file (DBC, KCD, SYM, ARXML, or CDD)
- `[additional-arguments]` are any additional command-specific arguments

Most commands read from standard input or write to standard output, enabling them to be used in Unix-style pipelines.

Sources: [README.rst:85-188]()

## Subcommands

### Decode Command

The `decode` command parses and decodes CAN frames from standard input, typically from the Linux `candump` utility.

```mermaid
graph TD
    subgraph "cantools decode"
        Input["fa:fa-arrow-right Input Stream\n(candump output)"] --> Parser["Input Parser"]
        Parser --> FrameID["Frame ID Identification"]
        FrameID --> Database["Database Lookup"]
        Database --> Decoder["Message Decoder"]
        Decoder --> Output["fa:fa-arrow-right Output\n(Decoded Messages)"]
    end
    
    subgraph "Options"
        SingleLine["--single-line\nCompact output format"]
        Prune["--prune\nPrune signal names"]
    end
    
    SingleLine --> Output
    Prune --> Output
```

#### Usage

```
cantools decode [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--single-line` | Print each decoded message on a single line |
| `--prune` | Remove the message name from signal names |

#### Example

```
$ candump vcan0 | cantools decode motohawk.dbc
  vcan0  1F0   [8]  80 4A 0F 00 00 00 00 00 ::
ExampleMessage(
    Enable: 'Enabled' -,
    AverageRadius: 0.0 m,
    Temperature: 255.92 degK
)
```

With `--single-line`:

```
$ candump vcan0 | cantools decode --single-line motohawk.dbc
  vcan0  1F0   [8]  80 4A 0F 00 00 00 00 00 :: ExampleMessage(Enable: 'Enabled' -, AverageRadius: 0.0 m, Temperature: 255.92 degK)
```

The decode command handles multiple input formats, including various timestamp formats and CAN frame representations.

Sources: [README.rst:86-120](), [tests/test_command_line.py:75-286](), [tests/test_command_line.py:297-367]()

### Monitor Command

The `monitor` command provides a text-based user interface for real-time monitoring of CAN bus traffic.

```mermaid
graph TD
    subgraph "cantools monitor"
        Input["fa:fa-arrow-right CAN Bus Input"] --> Parser["Frame Parser"]
        Parser --> MessageDecoder["Message Decoder"]
        MessageDecoder --> UI["Text-based User Interface"]
        UI --> Display["Live Display"]
        
        subgraph "Controls"
            Filter["Filter Messages"]
            PlayPause["Play/Pause"]
            Reset["Reset View"]
            Quit["Quit"]
        end
        
        Filter --> UI
        PlayPause --> UI
        Reset --> UI
        Quit --> UI
    end
```

#### Usage

```
cantools monitor [options] <database-file>
```

#### Controls

- **Quit**: Exit the monitor (Ctrl-C can also be used)
- **Filter**: Only display messages or signals matching a regular expression
- **Play/Pause**: Toggle between running and frozen display
- **Reset**: Reset the monitor to its initial state

#### Example

```
$ cantools monitor motohawk.dbc
```

This opens an interactive interface displaying decoded CAN messages in real-time.

Sources: [README.rst:368-391]()

### Plot Command

The `plot` command visualizes CAN bus data using matplotlib, creating graphical plots of signal values over time.

```mermaid
graph TD
    subgraph "cantools plot"
        Input["fa:fa-arrow-right CAN Log Input"] --> Parser["Log Parser"]
        Parser --> Decoder["Message & Signal Decoder"]
        Decoder --> SignalSeparator["Signal Selection & Grouping"]
        SignalSeparator --> Plotter["Matplotlib Plotting"]
        Plotter --> Display["Graphical Display"]
    end
    
    subgraph "Options"
        SignalSelector["Signal Selection\n(supports wildcards)"]
        SubplotGrouping["Subplot Grouping\n(- separator)"]
        AxisGrouping["Axis Grouping\n(, separator)"]
        Style["Style Selection"]
    end
    
    SignalSelector --> SignalSeparator
    SubplotGrouping --> SignalSeparator
    AxisGrouping --> SignalSeparator
    Style --> Plotter
```

#### Usage

```
cantools plot [options] <database-file> [signal_patterns]
```

#### Options

| Option | Description |
|--------|-------------|
| `--style` | Use a specific matplotlib style |
| `--list-styles` | List available matplotlib styles |
| `--auto-color` | Automatically assign colors to signals |
| `--ylabel` | Set a label for the Y-axis |

#### Signal Patterns and Grouping

- Wildcards: Use `*` (any characters) and `?` (one character) in signal patterns
- Subplot separation: Use `-` between signal groups to create separate subplots
- Same-subplot different axis: Use `,` to group signals on different Y-axes
- Signal formatting: Use `:` after a signal name followed by a matplotlib format string (e.g., `:->`)

#### Example

```
$ cat candump-log.log | cantools plot abs.dbc '*33.*fl:-<' '*33.*fr:->' - '*33.*rl:-<' '*33.*rr:->'
```

This plots signals matching the patterns in two separate subplots with different line styles.

Note: Matplotlib is not installed by default with cantools. To use the plot command, install the optional dependency:

```
$ python -m pip install cantools[plot]
```

Sources: [README.rst:122-196]()

### Generate C Source Command

The `generate_c_source` command creates C source code from a CAN database for embedded applications.

```mermaid
graph TD
    subgraph "cantools generate_c_source"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Generator["C Code Generator"]
        Generator --> HeaderFile["Header File (.h)"]
        Generator --> SourceFile["Source File (.c)"]
        Generator --> OptionalFuzzer["Optional Fuzzer Files\n(with --generate-fuzzer)"]
    end
    
    subgraph "Generated Code Elements"
        Structs["Message Structs"]
        Functions["Pack/Unpack Functions"]
        SignalFunctions["Signal Encode/Decode Functions"]
        Constants["Frame IDs & Constants"]
    end
    
    subgraph "Options"
        BitFields["--bit-fields\nUse bit fields in structs"]
        NodeFilter["--node\nFilter by sender node"]
        DbName["--database-name\nCustom namespace"]
        FloatOptions["Float handling options"]
        FuzzerGen["--generate-fuzzer\nGenerate fuzzer code"]
    end
    
    Generator --> Structs
    Generator --> Functions
    Generator --> SignalFunctions
    Generator --> Constants
    
    BitFields --> Generator
    NodeFilter --> Generator
    DbName --> Generator
    FloatOptions --> Generator
    FuzzerGen --> Generator
```

#### Usage

```
cantools generate_c_source [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--bit-fields` | Use C bit fields for signal access |
| `--node <node>` | Generate code only for messages from a specific node |
| `--database-name <name>` | Set a custom namespace for all types and functions |
| `--use-float` | Use float instead of double for floating point numbers |
| `--no-floating-point-numbers` | Generate code without floating point types |
| `--generate-fuzzer` | Generate fuzzer code for testing |
| `-o <dir>` | Output directory for generated files |

#### Example

```
$ cantools generate_c_source motohawk.dbc
Successfully generated motohawk.h and motohawk.c.
```

With custom options:

```
$ cantools generate_c_source --database-name my_database_name --bit-fields motohawk.dbc
Successfully generated my_database_name.h and my_database_name.c.
```

The generated code includes message structs, pack/unpack functions, signal encode/decode functions, and various constants like frame IDs and signal choices.

Sources: [README.rst:282-367](), [tests/test_command_line.py:1260-1539]()

### Convert Command

The `convert` command translates CAN databases between supported formats.

```mermaid
graph TD
    subgraph "cantools convert"
        Input["fa:fa-arrow-right Input Database"] --> Parser["Format Parser & Detector"]
        Parser --> Database["Internal Database Representation"]
        Database --> Formatter["Output Format Generator"]
        Formatter --> Output["fa:fa-arrow-right Output Database"]
    end
    
    subgraph "Supported Formats"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
    end
    
    DBC <--> Parser
    KCD <--> Parser
    SYM <--> Parser
    ARXML <--> Parser
    
    DBC <--> Formatter
    KCD <--> Formatter
    SYM <--> Formatter
    ARXML <--> Formatter
```

#### Usage

```
cantools convert <input-file> <output-file>
```

The input and output formats are determined by file extensions.

#### Example

```
$ cantools convert motohawk.dbc motohawk.kcd
```

This converts a DBC file to KCD format.

Sources: [tests/test_command_line.py:1210-1258]()

### Dump Command

The `dump` command prints a human-readable representation of a CAN database.

```mermaid
graph TD
    subgraph "cantools dump"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Analyzer["Database Analyzer"]
        Analyzer --> Formatter["Human-Readable Formatter"]
        Formatter --> Output["fa:fa-arrow-right Formatted Output"]
    end
    
    subgraph "Displayed Elements"
        Messages["Messages"]
        Signals["Signals"]
        Layout["Bit Layout"]
        SignalTree["Signal Tree"]
        Choices["Signal Choices"]
    end
    
    Analyzer --> Messages
    Analyzer --> Signals
    Analyzer --> Layout
    Analyzer --> SignalTree
    Analyzer --> Choices
    
    subgraph "Options"
        WithComments["--with-comments\nShow signal comments"]
        NoStrict["--no-strict\nIgnore validation errors"]
    end
    
    WithComments --> Formatter
    NoStrict --> Parser
```

#### Usage

```
cantools dump [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--with-comments` | Include signal comments in the output |
| `--no-strict` | Process the database even if it contains validation errors |
| `--prune` | Remove the message name from signal names |

#### Example

```
$ cantools dump motohawk.dbc
================================= Messages =================================

  ------------------------------------------------------------------------

  Name:           ExampleMessage
  Id:             0x1f0
  Length:         8 bytes
  Cycle time:     - ms
  Senders:        PCM1
  Layout:
  
                         Bit
  
            7   6   5   4   3   2   1   0
          +---+---+---+---+---+---+---+---+
        0 |<-x|<---------------------x|<--|
          +---+---+---+---+---+---+---+---+
            |                       +-- AverageRadius
            +-- Enable
  ...
```

Sources: [README.rst:196-239](), [tests/test_command_line.py:738-978]()

### List Command

The `list` command prints database information in a format that is easier to parse by shell scripts compared to the `dump` command.

```mermaid
graph TD
    subgraph "cantools list"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Analyzer["Database Analyzer"]
        Analyzer --> Formatter["Script-Friendly Formatter"]
        Formatter --> Output["fa:fa-arrow-right Formatted Output"]
    end
    
    subgraph "Options"
        All["--all (-a)\nShow all information"]
    end
    
    All --> Analyzer
```

#### Usage

```
cantools list [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--all`, `-a` | Show all available information |

#### Example

```
$ cantools list -a motohawk.dbc
ExampleMessage:
  Comment[None]: Example message used as template in MotoHawk models.
  Frame ID: 0x1f0 (496)
  Size: 8 bytes
  Is extended frame: False
  Signals:
    Enable:
      Type: Integer
      Start bit: 7
      Length: 1 bits
      Unit: -
      Is signed: False
      Named values:
        0: Disabled
```

Sources: [README.rst:256-281]()

## Common Usage Patterns

### Pipeline Usage

CANtools commands are designed to work well in Unix-style pipelines:

```
candump vcan0 | cantools decode motohawk.dbc | grep Temperature
```

### Multiple Database Files

Most commands accept multiple database files:

```
cantools decode database1.dbc database2.dbc database3.kcd
```

### Options Ordering

Generally, options should precede the database file(s):

```
cantools dump --with-comments --no-strict motohawk.dbc
```

## CLI Architecture

The following diagram illustrates how the CLI integrates with the rest of the CANtools library:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["cantools._main()"] --> CommandParser["Command Parser"]
        CommandParser --> SubCommandDispatcher["Subcommand Dispatcher"]
        
        SubCommandDispatcher --> DecodeCMD["decode()"]
        SubCommandDispatcher --> MonitorCMD["monitor()"]
        SubCommandDispatcher --> PlotCMD["plot()"]
        SubCommandDispatcher --> GenCCMD["generate_c_source()"]
        SubCommandDispatcher --> ConvertCMD["convert()"]
        SubCommandDispatcher --> DumpCMD["dump()"]
        SubCommandDispatcher --> ListCMD["list()"]
    end
    
    subgraph "CANtools Core Library"
        Database["Database Class"] --> Parser["Format Parsers"]
        Database --> Messages["Message Objects"]
        Messages --> Signals["Signal Objects"]
        Database --> Codecs["Encode/Decode Functions"]
        Database --> CodeGenerator["C Code Generator"]
    end
    
    DecodeCMD --> Database
    MonitorCMD --> Database
    PlotCMD --> Database
    GenCCMD --> CodeGenerator
    ConvertCMD --> Database
    DumpCMD --> Database
    ListCMD --> Database
```

Sources: [tests/test_command_line.py:1-20]()

## Conclusion

The CANtools CLI provides a comprehensive set of utilities for working with CAN databases and messages. Whether you need to decode CAN frames, monitor a CAN bus, generate C code, or convert between database formats, the command-line interface offers a straightforward and powerful approach.

For programmatic access to the same functionality, see the Python API documentation in [Basic Usage](#1.2).

---


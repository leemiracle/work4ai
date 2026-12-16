<!-- source: DeepWiki mcp.deepwiki.com · repo wader/fq · page 4 Using fq · fetched 2026-11-16 -->

# Using fq

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo.svg](doc/demo.svg)
- [doc/display_decode_value.svg](doc/display_decode_value.svg)
- [doc/display_decode_value_d.svg](doc/display_decode_value_d.svg)
- [doc/display_decode_value_dv.svg](doc/display_decode_value_dv.svg)
- [doc/display_decode_value_dv2.svg](doc/display_decode_value_dv2.svg)
- [doc/display_json.svg](doc/display_json.svg)
- [doc/usage.md](doc/usage.md)
- [internal/shquote/shquote.go](internal/shquote/shquote.go)
- [internal/shquote/shquote_test.go](internal/shquote/shquote_test.go)
- [pkg/cli/cli.go](pkg/cli/cli.go)
- [pkg/fqtest/fqtest.go](pkg/fqtest/fqtest.go)
- [pkg/interp/funcs.jq](pkg/interp/funcs.jq)
- [pkg/interp/internal.jq](pkg/interp/internal.jq)
- [pkg/interp/interp.go](pkg/interp/interp.go)
- [pkg/interp/interp.jq](pkg/interp/interp.jq)
- [pkg/interp/options.jq](pkg/interp/options.jq)
- [pkg/interp/testdata/args.fqtest](pkg/interp/testdata/args.fqtest)
- [pkg/interp/testdata/color.fqtest](pkg/interp/testdata/color.fqtest)
- [pkg/interp/testdata/debug.fqtest](pkg/interp/testdata/debug.fqtest)
- [pkg/interp/testdata/hexdump.fqtest](pkg/interp/testdata/hexdump.fqtest)
- [pkg/interp/testdata/options.fqtest](pkg/interp/testdata/options.fqtest)
- [pkg/interp/testdata/raw.fqtest](pkg/interp/testdata/raw.fqtest)
- [pkg/interp/testdata/version.fqtest](pkg/interp/testdata/version.fqtest)

</details>



This page provides a comprehensive guide to using fq from the command line. It covers basic command-line usage, display options, interactive mode, working with binary data, and common examples. For information about fq's core architecture and internals, see [Core Architecture](#2).

## Command-line Basics

fq uses a jq-like syntax for processing binary files. The basic command structure is:

```
fq [OPTIONS] [--] [EXPR] [FILE...]
```

There are multiple ways to provide input to fq:

```sh
fq . file                         # Process a specific file
fq < file                         # Process stdin
cat file | fq                     # Pipe to fq
fq . *.png *.mp3                  # Process multiple files
fq '.frames[0]' *.mp3             # Apply a specific query
fq '.frames[-1] | tobytes' file.mp3 > last_frame  # Extract and save data
```

### Command-Line Flow

The following diagram illustrates how data flows through fq from input to output:

```mermaid
flowchart TD
    Input["Input Sources"] --> CLI["Command Line Interface"]
    CLI --> Interp["fq Interpreter"]
    Interp --> Output["Output Methods"]
    
    subgraph "Input Sources"
        Files["Files\n(*.mp3, *.mp4, etc.)"]
        StdIn["Standard Input"]
        NullInput["Null Input (-n)"]
        StringInput["String Input (-R)"]
    end
    
    subgraph "Command Line Interface"
        Options["Options\n(-d, -o, -V, etc.)"]
        Query["JQ Query\n(.frames[0], etc.)"]
        REPL["Interactive Mode (-i)"]
    end
    
    subgraph "fq Interpreter"
        Probe["Format Probing\nor Explicit Decode"]
        JQExec["JQ Expression\nExecution"]
        Decode["Binary Decoding"]
        Functions["Format and Utility\nFunctions"]
    end
    
    subgraph "Output Methods"
        DisplayFunc["display/d Functions"]
        ToValue["tovalue (-V)"]
        RawOutput["Raw Output (-r)"]
        HexDump["hexdump/hd"]
    end
    
    Files --> CLI
    StdIn --> CLI
    NullInput --> CLI
    StringInput --> CLI
    Options --> CLI
    Query --> CLI
    REPL --> CLI
    CLI --> Probe
    Probe --> Decode
    Decode --> JQExec
    Functions --> JQExec
    JQExec --> DisplayFunc
    JQExec --> ToValue
    JQExec --> RawOutput
    JQExec --> HexDump
```

Sources: [pkg/interp/interp.go:344-439](), [pkg/cli/cli.go:264-287]()

### Common Command-Line Options

fq supports many command-line options, including:

| Option | Description |
|--------|-------------|
| `-d NAME` | Force decoding as a specific format |
| `-i` | Start interactive REPL |
| `-V` | Output JSON value instead of decode tree |
| `-Vr` | Output raw string for string values |
| `-o KEY=VALUE` | Set option (global or format-specific) |
| `-n` | Null input mode |
| `-s` | Slurp all inputs into an array |
| `-r` | Raw string output (no quotes) |
| `-c` | Compact output |
| `-C` | Force color output |
| `-M` | Force monochrome output |

For a complete list of options, run `fq -h`.

Sources: [pkg/interp/options.jq:382-519](), [pkg/interp/testdata/args.fqtest:1-126]()

## Display Options

The `display` function (shorthand: `d`) is the primary function for viewing decoded data. When no output function is explicitly used, `display` is used by default.

### Display Function Variants

fq provides several display function variants for different viewing needs:

| Function | Description | Equivalent To |
|----------|-------------|---------------|
| `d` / `display` | Standard display with truncated arrays | `display({})` |
| `da` | Display without truncated arrays | `display({array_truncate: 0, string_truncate: 0})` |
| `dd` | Display without truncating arrays or raw bytes | `display({array_truncate: 0, string_truncate: 0, display_bytes: 0})` |
| `dv` | Verbose display with bit ranges | `display({array_truncate: 0, string_truncate: 0, verbose: true})` |
| `ddv` | Verbose display without any truncation | `display({array_truncate: 0, string_truncate: 0, display_bytes: 0, verbose: true})` |
| `hexdump` / `hd` | Hexadecimal dump only | `hexdump({})` |

Sources: [pkg/interp/interp.jq:5-58](), [doc/usage.md:15-176]()

### Display Output Components

When displaying decode values, the output typically contains several components:

```mermaid
flowchart TD
    Input["Input Data"] --> IsDecodeValue{"Is Decode Value?"}
    IsDecodeValue -->|"Yes"| DisplayOptions["Display Functions"]
    IsDecodeValue -->|"No"| JSONOutput["JSON Output\n(or Raw String)"]
    
    DisplayOptions --> DisplayDefault["d/display\nDefault Display"]
    DisplayOptions --> DisplayArray["da\nNo Array Truncation"]
    DisplayOptions --> DisplayBytes["dd\nNo Truncation"]
    DisplayOptions --> DisplayVerbose["dv\nVerbose Display"]
    DisplayOptions --> DisplayVerboseBytes["ddv\nVerbose, No Truncation"]
    DisplayOptions --> HexDump["hexdump/hd\nHexadecimal Dump"]
    
    DisplayDefault --> OutputComponents
    DisplayArray --> OutputComponents
    DisplayBytes --> OutputComponents
    DisplayVerbose --> OutputComponents
    DisplayVerboseBytes --> OutputComponents
    HexDump --> HexOutput["Hexadecimal\nDump Only"]
    
    subgraph "OutputComponents"
        AddressColumn["Address Column\n(Byte Offset)"]
        HexColumn["Hex Column\n(Binary Data)"]
        ASCIIColumn["ASCII Column\n(Printable Chars)"]
        TreeView["Value Tree View\n(Decoded Structure)"]
    end
    
    JSONOutput --> FinalOutput["Final Output"]
    OutputComponents --> FinalOutput
    HexOutput --> FinalOutput
```

Sources: [doc/usage.md:124-175](), [doc/display_decode_value.svg](), [doc/display_decode_value_d.svg](), [doc/display_decode_value_dv.svg]()

### Display Examples

Here's how different display functions affect output:

1. Default display (accessing a specific path):
   ```sh
   fq '.frames[1].header' file.mp3
   ```
   Shows only the root level of the header.

2. Full tree display:
   ```sh
   fq '.frames[1].header | d' file.mp3
   ```
   Shows the full tree structure of the header.

3. Verbose display with bit ranges:
   ```sh
   fq '.frames[1].header | dv' file.mp3
   ```
   Shows the full tree with bit ranges and additional information.

4. Hexadecimal dump:
   ```sh
   fq '.frames[1].header | hexdump' file.mp3
   ```
   Shows only the hexadecimal representation.

Sources: [doc/display_decode_value.svg](), [doc/display_decode_value_d.svg](), [doc/display_decode_value_dv.svg](), [pkg/interp/testdata/hexdump.fqtest:1-12]()

## Interactive REPL

fq provides an interactive Read-Eval-Print Loop (REPL) for exploring and manipulating binary data.

### Starting the REPL

```sh
# Start REPL with null input
fq -i

# Start REPL with a file
fq -i . file.mp3

# Start REPL with a specific query
fq -i '.frames[0]' file.mp3
```

### REPL Workflow

The REPL allows you to interactively explore data with nested REPL levels:

```mermaid
stateDiagram-v2
    [*] --> REPL_Start: "fq -i [file]"
    
    REPL_Start --> Main_REPL: "Initialize"
    Main_REPL --> Evaluating: "Enter query"
    Evaluating --> Result_Display: "Process query"
    Result_Display --> Main_REPL: "Show result"
    
    Main_REPL --> Sub_REPL: "query | repl"
    Sub_REPL --> Sub_Evaluating: "Enter sub-query"
    Sub_Evaluating --> Sub_Result_Display: "Process sub-query"
    Sub_Result_Display --> Sub_REPL: "Show result"
    
    Sub_REPL --> Main_REPL: "Ctrl-D (Exit sub-REPL)"
    Main_REPL --> [*]: "Ctrl-D (Exit REPL)"
    
    Evaluating --> Main_REPL: "Ctrl-C (Interrupt)"
    Sub_Evaluating --> Sub_REPL: "Ctrl-C (Interrupt)"
```

Sources: [doc/usage.md:177-234](), [pkg/interp/testdata/args.fqtest:49-60]()

### REPL Example

Here's a sample REPL session:

```
$ fq -i . file.mp3
mp3> .frames[0]                # Access the first frame
mp3> .frames[0] | repl         # Start a nested REPL for the first frame
> .frames[0] mp3_frame> .header   # Access the header of the first frame
> .frames[0] mp3_frame> ^D     # Exit nested REPL
mp3> ^D                        # Exit main REPL
```

Within the REPL, you can:
- Execute any jq expression
- Use `query | repl` to start a nested REPL focused on a specific part of the data
- Press Ctrl-D to exit the current REPL level
- Press Ctrl-C to interrupt the current evaluation

Sources: [doc/usage.md:177-234](), [pkg/interp/repl.jq](), [pkg/interp/interp.go:452-517]()

## Working with Binary Data

fq provides various functions for working with binary data, allowing you to manipulate, transform, and extract bits and bytes.

### Binary Functions

```mermaid
flowchart TD
    Data["Input Data"] --> BinaryFunctions["Binary Functions"]
    
    subgraph "BinaryFunctions"
        ToBits["tobits\n(Convert to bits)"]
        ToBytes["tobytes\n(Convert to bytes)"]
        ToBitsRange["tobitsrange\n(Preserve source range)"]
        ToBytesRange["tobytesrange\n(Preserve source range)"]
    end
    
    BinaryFunctions --> Operations["Binary Operations"]
    
    subgraph "Operations"
        Index["[index]\n(Access bit/byte)"]
        Slice["[start:end]\n(Slice bits/bytes)"]
        Explode["explode\n(Convert to array)"]
    end
    
    Operations --> Usage["Usage Examples"]
    
    subgraph "Usage"
        ExtractData["Extract Data\n(tobytes > file)"]
        Transform["Transform\n(slice, modify, etc.)"]
        Decode["Decode as Format\n(tobytes | format)"]
    end
```

Sources: [doc/usage.md:361-430](), [pkg/interp/testdata/raw.fqtest:1-6]()

### Binary Data Examples

Here are some examples of working with binary data:

```sh
# Access byte at index 1
fq -n '[0x12, 0x34, 0x56] | tobytes[1]'  # Results in 0x34

# Slice bits from index 4 to 12
fq -n '[0x12, 0x34, 0x56] | tobits[4:12]'  # Results in 0x23

# Extract first JPEG found in file
fq 'first(.. | select(format=="jpeg")) | tobytes' file > file.jpeg

# Extract binary data from a specific range
fq '.somefield | tobytesrange[10:20] | tobytes' file > extracted_data
```

For advanced operations, fq also supports binary arrays where you can combine numbers, strings, and other binaries:

```sh
# Create binary from concatenated elements
fq -n '[0, 123, 255] | tobytes'

# Concatenate bytes with nested arrays
fq -n '[0, [123, 255]] | tobytes'

# Create binary from bits
fq -n '[0, 1, 1, 0, 0, 1, 1, 0 | tobits]'  # Results in byte 0x66 ("f")
```

Sources: [doc/usage.md:378-429]()

## Format Decoding

fq can decode various binary formats, either through automatic probing or explicit format specification.

### Using Format Decoders

```sh
# Let fq auto-detect the format (default)
fq . file

# Force decoding as a specific format
fq -d mp4 file.mp4

# Ignore validity assertions for potentially corrupted files
fq -o force=true -d mp4 file.mp4

# Decode a specific byte range as MP3 frame
fq -d bytes '.[100:] | mp3_frame | d' file.mp3
```

### Format-specific Options

Many formats support additional options that can be set via `-o`:

```sh
# Set MP3-specific option to limit sync seek
fq -d mp3 -o max_sync_seek=100 . file.mp3

# Equivalent using function syntax
fq -d bytes 'mp3({max_sync_seek: 100})' file.mp3
```

To see available options for a format, use `fq -h mp3` or `help(mp3)` in the REPL.

Sources: [doc/usage.md:87-92](), [pkg/interp/funcs.jq:483-499]()

## Practical Examples

The following examples demonstrate common fq use cases:

### Extracting and Transforming Metadata

```sh
# Get MP3 frame header as JSON
fq -V '.frames[1].header' file.mp3

# Get byte positions for the first 10 MP3 frames
fq '.frames[0:10] | map(tobytesrange.start)' file.mp3

# Get encoder software used in an MP3 file
fq -r '.frames[0].tag.encoder | tovalue' file.mp3
```

### Finding and Comparing Data

```sh
# Compare AVC SPS between two MP4 files
fq -n 'def f: .. | select(format=="avc_sps"); diff(input|f; input|f)' a.mp4 b.mp4

# Find TCP streams with HTTP GET requests in a PCAP file
fq '.tcp_connections | grep("GET /.* HTTP/1.?")' file.pcap

# Find the widest PNG in a directory
fq -rn '[inputs | [input_filename, first(.chunks[] | select(.type=="IHDR") | .width)]] | max_by(.[1]) | .[0]' *.png
```

### Format Conversion

```sh
# Convert YAML to JSON
fq -r 'tojson({indent:2})' file.yml

# Add token to URL
echo -n "https://host.org" | fq -Rsr 'from_url | .user.username="token" | tourl'

# Extract JSON and base64 encoded URL parameter
echo 'https://host?p=eyJhIjoiaGVsbG8ifQ%3D%3D' | fq -R 'from_url.query.p | from_base64 | fromjson'
```

### Data Analysis

```sh
# Generate histogram of sample sizes
fq '.. | select(.type=="stsz")? as $stsz | .entries | count | max_by(.[1])[1] as $m | ($stsz | topath | path_to_expr), (.[] | "\(.[0]): \((100*.[1]/$m)*"=") \(.[1])") | println' file.mp4

# Find values that include a specific byte position
fq '.. | select(scalars and in_bytes_range(0x123))' file
```

Sources: [doc/usage.md:235-315](), [doc/demo.svg:1-74]()

## Configuration

fq can be configured through various methods:

### Command-line Options

Use `-o KEY=VALUE` to set options:

```sh
# Set display bytes to 32
fq -o display_bytes=32 . file

# Use byte arrays instead of base64 for binary JSON
fq -o bits_format=byte_array -V . file
```

### Environment Variables

- `NO_COLOR`: Disable color output
- `CLIUNICODE`: Enable unicode characters in output
- `LOGFILE`: Redirect logging to a file (development)

### Configuration File

Add custom functions by creating an `init.fq` file in:
- `$HOME/.config/fq` (Linux, BSD)
- `$HOME/Library/Application Support/fq` (macOS)
- `%AppData%` (Windows)

This file will be automatically loaded when fq starts.

Sources: [doc/usage.md:897-955](), [pkg/cli/cli.go:153-175]()

## Summary

This guide covered the main aspects of using fq from the command line:

1. **Basic Command-line Usage**: Running queries on binary files
2. **Display Options**: Different ways to visualize decoded data
3. **Interactive REPL**: Exploring data interactively
4. **Binary Data Manipulation**: Working with bits and bytes
5. **Format Decoding**: Supporting various binary formats
6. **Practical Examples**: Real-world use cases
7. **Configuration**: Customizing fq behavior

To learn more about fq's query language, see the [JQ Query Language and Interpreter](#2.1) page. For information about supported formats, see the [Format Decoders](#3) page.

Sources: [doc/usage.md:1-13](), [pkg/interp/interp.go:377-439]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ssut/payload-dumper-go · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This page provides instructions for installing, configuring, and using payload-dumper-go to extract partitions from Android OTA (Over-The-Air) payload files. For information about the core components and internal architecture, see [Core Components](#3).

## Prerequisites

Before using payload-dumper-go, ensure you have the following dependencies installed:

- `xz`: The only external dependency required, used for decompression

Additionally, for optimal performance:
- Using an SSD is highly recommended, as HDD speed can be a bottleneck during extraction

Sources: [README.md:16-18]()

## Installation

There are several ways to install payload-dumper-go depending on your operating system.

### Linux and macOS (From releases)

1. Download the latest binary from the [releases page](https://github.com/ssut/payload-dumper-go/releases)
2. Extract the contents to a directory on your system
3. Make the binary executable:
   ```bash
   chmod +x payload-dumper-go
   ```
4. Add the directory to your PATH environment variable:
   ```bash
   export PATH=$PATH:/path/to/payload-dumper-go
   ```
   
> **Note:** To make the PATH change permanent, add the export command to your shell profile file (e.g., `.bashrc` or `.zshrc`).

### macOS (Homebrew)

For macOS users with Homebrew installed, simply run:

```bash
brew install payload-dumper-go
```

### Windows

1. Download the latest binary from the [releases page](https://github.com/ssut/payload-dumper-go/releases)
2. Extract the contents to a directory on your system
3. Add the directory to your system PATH:
   - Open Start menu and search for "Environment Variables"
   - Click "Edit the system environment variables"
   - Click the "Environment Variables" button
   - Under "System Variables", edit the "Path" variable
   - Add the path to the directory containing the extracted binary
   - Click "OK" on all windows to save changes

Sources: [README.md:24-59]()

## Basic Usage

The general command syntax for payload-dumper-go is:

```bash
payload-dumper-go [options] [inputfile]
```

Where `[inputfile]` can be either:
- A direct `payload.bin` file
- A ZIP archive containing a `payload.bin` file (like an OTA package)

Sources: [main.go:124-128]()

## Command-Line Options

payload-dumper-go supports the following command-line options:

| Option | Shorthand | Description | Default |
|--------|-----------|-------------|---------|
| `--concurrency` | `-c` | Number of worker threads for parallel extraction | 4 |
| `--list` | `-l` | Show list of partitions without extracting | false |
| `--output` | `-o` | Set custom output directory | timestamp-based directory name |
| `--partitions` | `-p` | Extract only specified partitions (comma-separated) | all partitions |

Sources: [main.go:57-65]()

## Usage Workflow

Here's a diagram showing the typical workflow when using payload-dumper-go:

```mermaid
flowchart TD
    A["Input File"] -->|"ZIPfile.zip"| B["Extract payload.bin"]
    A -->|"payload.bin"| C["Process directly"]
    B --> D["Parse Payload"]
    C --> D
    D --> E{"List only mode?"}
    E -->|"Yes (-l flag)"| F["Display partitions list"]
    E -->|"No"| G["Setup extraction"]
    G --> H{"Specific partitions?"}
    H -->|"Yes (-p flag)"| I["Extract selected partitions"]
    H -->|"No"| J["Extract all partitions"]
    I --> K["Output files to directory"]
    J --> K
```

Sources: [main.go:47-121]()

## Command Line Arguments to Program Flow

This diagram shows how command-line arguments map to the internal processing flow:

```mermaid
flowchart TD
    A["payload-dumper-go"] --> B["flag.Parse()"]
    B --> C{"Input is ZIP?"}
    C -->|"Yes"| D["extractPayloadBin()"]
    C -->|"No"| E["Use directly"]
    D & E --> F["NewPayload()"]
    F --> G["payload.Open()"]
    F --> H["payload.Init()"]
    H --> I{"list flag (-l)?"}
    I -->|"Yes"| J["Exit after listing"]
    I -->|"No"| K["Create output directory"]
    K --> L["payload.SetConcurrency(concurrency)"]
    L --> M{"partitions flag (-p)?"}
    M -->|"Yes"| N["payload.ExtractSelected()"]
    M -->|"No"| O["payload.ExtractAll()"]
```

Sources: [main.go:47-121](), [main.go:15-45]()

## Example Usage

### Listing Partitions

To list all partitions in a payload.bin file without extracting:

```bash
payload-dumper-go -l path/to/payload.bin
```

Or for a ZIP file containing payload.bin:

```bash
payload-dumper-go -l path/to/ota.zip
```

### Extracting All Partitions

To extract all partitions from a payload file:

```bash
payload-dumper-go path/to/payload.bin
```

### Extracting Specific Partitions

To extract only the system and vendor partitions:

```bash
payload-dumper-go -p system,vendor path/to/payload.bin
```

### Setting Output Directory

To specify a custom output directory:

```bash
payload-dumper-go -o extracted_partitions path/to/payload.bin
```

### Adjusting Concurrency

To increase extraction speed on systems with more CPU cores:

```bash
payload-dumper-go -c 8 path/to/payload.bin
```

Sources: [main.go:47-121]()

## Extraction Process

When extracting partitions, payload-dumper-go performs the following steps:

1. Opens and parses the input file (extracting from ZIP if necessary)
2. Reads the payload manifest to identify available partitions
3. Creates worker threads according to the concurrency setting
4. Processes each partition with checksum verification
5. Writes extracted files to the output directory

The extraction process displays a progress bar for each partition being extracted.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Payload as "Payload Handler"
    participant Workers as "Worker Pool"
    participant FS as "File System"
    
    User->>CLI: Execute with arguments
    CLI->>Payload: Create new Payload object
    CLI->>Payload: Open payload file
    CLI->>Payload: Initialize payload
    
    alt List only mode
        Payload->>CLI: Return partition list
        CLI->>User: Display partitions
    else Extract mode
        CLI->>FS: Create output directory
        CLI->>Payload: Set concurrency
        
        alt Extract selected partitions
            CLI->>Payload: ExtractSelected()
        else Extract all partitions
            CLI->>Payload: ExtractAll()
        end
        
        Payload->>Workers: Create worker pool
        loop For each partition
            Payload->>Workers: Assign extraction tasks
            Workers->>FS: Write extracted files
        end
        
        Payload->>CLI: Return completion status
        CLI->>User: Display completion
    end
```

Sources: [main.go:47-121]()

## Limitations

- Incremental OTA (delta) payloads are not currently supported

Sources: [README.md:20-22]()

## Performance Considerations

payload-dumper-go achieves high performance through parallel processing of partition extraction. By default, it uses 4 worker threads, but this can be adjusted using the `-c` option.

For optimum performance:
- Use an SSD rather than HDD
- Adjust concurrency based on your system's CPU cores (higher values may improve performance on multi-core systems)
- The tool uses external `xz` instead of pure Go implementation for significantly faster decompression

Sources: [README.md:11-13](), [README.md:112-153]()

---


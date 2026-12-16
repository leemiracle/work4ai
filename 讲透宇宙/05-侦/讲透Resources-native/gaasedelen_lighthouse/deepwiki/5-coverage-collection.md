<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lighthouse · page 5 Coverage Collection · fetched 2026-11-16 -->

# Coverage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coverage/README.md](coverage/README.md)
- [screenshots/overview.gif](screenshots/overview.gif)
- [screenshots/themes.png](screenshots/themes.png)
- [screenshots/xref.gif](screenshots/xref.gif)

</details>



This page provides an overview of the different methods for collecting code coverage data that can be used with Lighthouse. Coverage collection is the process of generating data that records which parts of a program were executed during runtime, which Lighthouse then visualizes in your disassembler.

For information about how Lighthouse processes and maps this coverage data to your binary, see [Coverage Mapping](#3.3).

## Coverage Collection Workflow

Coverage collection is typically performed outside of the Lighthouse plugin. The general workflow involves:

1. Selecting a coverage collection tool (DynamoRIO, Intel PIN, Frida)
2. Executing your target application with the instrumentation tool
3. Collecting the resulting coverage data file
4. Loading the coverage file into Lighthouse for visualization and analysis

```mermaid
flowchart TB
    subgraph "Target Application"
        BinaryExec["Executable Binary"]
    end
    
    subgraph "Coverage Collection Tools"
        DRcov["DynamoRIO drcov"]
        PinTool["Intel PIN Tool"]
        FridaTool["Frida Script"]
    end
    
    subgraph "Coverage Files"
        DrcovFile["drcov.log File"]
        ModoffFile["Module+Offset File"]
        AddrFile["Address Trace File"]
    end
    
    subgraph "Lighthouse Plugin"
        CoverageReader["CoverageReader"]
        Director["CoverageDirector"]
    end
    
    BinaryExec --> DRcov
    BinaryExec --> PinTool
    BinaryExec --> FridaTool
    
    DRcov --> DrcovFile
    PinTool --> DrcovFile
    FridaTool --> DrcovFile
    
    DrcovFile --> CoverageReader
    ModoffFile --> CoverageReader
    AddrFile --> CoverageReader
    
    CoverageReader --> Director
```

Sources: [coverage/README.md:1-39]()

## Coverage Collection Tools

Lighthouse supports multiple methods for collecting code coverage data. Each method has its own advantages and is suitable for different scenarios.

### DynamoRIO

DynamoRIO is a powerful runtime code manipulation system that can be used to collect code coverage using its `drcov` module.

**Example usage:**
```
..\DynamoRIO-Windows-7.0.0-RC1\bin64\drrun.exe -t drcov -- boombox.exe
```

This command will execute `boombox.exe` with DynamoRIO's coverage tool, producing a `.log` file that can be loaded into Lighthouse.

Sources: [coverage/README.md:7-15]()

### Intel PIN Tool

Intel PIN is a dynamic binary instrumentation framework that allows for collecting coverage data. Lighthouse includes a custom pintool contributed by Agustin Gianni.

**Example usage:**
```
pin.exe -t CodeCoverage64.dll -- boombox.exe
```

Pre-compiled binaries for Windows are available on the project's releases page. For macOS and Linux, users need to compile the pintool themselves following the instructions provided with the tool.

Sources: [coverage/README.md:17-27]()

### Frida (Experimental)

Frida provides a dynamic instrumentation toolkit that works across multiple platforms, including mobile devices. Lighthouse offers experimental support for Frida-based code coverage via a custom script.

**Example usage:**
```
sudo python frida-drcov.py bb-bench
```

This approach is particularly useful for mobile applications or cases where other instrumentation methods may not be applicable.

Sources: [coverage/README.md:29-37]()

## Supported Coverage Formats

Lighthouse can load coverage data in several formats, offering flexibility in how you collect and process coverage information.

```mermaid
flowchart TB
    subgraph "Coverage File Formats"
        Drcov["drcov Format"]
        ModOff["Module+Offset Format"]
        AddrTrace["Address Trace Format"]
        Custom["Custom Format"]
    end
    
    subgraph "Parser Components"
        DrcovParser["DrcovParser"]
        ModOffParser["ModOffParser"]
        AddrParser["AddrParser"]
        CustomParser["Custom Parser"]
    end
    
    subgraph "Lighthouse Core"
        CoverageFile["CoverageFile Base Class"]
        Reader["CoverageReader"]
        Director["CoverageDirector"]
    end
    
    Drcov --> DrcovParser
    ModOff --> ModOffParser
    AddrTrace --> AddrParser
    Custom --> CustomParser
    
    DrcovParser --> CoverageFile
    ModOffParser --> CoverageFile
    AddrParser --> CoverageFile
    CustomParser --> CoverageFile
    
    CoverageFile --> Reader
    Reader --> Director
```

### drcov Format

This is the native format produced by DynamoRIO's drcov module, Intel PIN tool, and the Frida script included with Lighthouse. It's a binary format that efficiently stores coverage information.

### Module+Offset Format

A simple, human-readable text format that specifies coverage by module name and offset:

```
boombox+3a06
boombox+3a09
boombox+3a0f
boombox+3a15
...
```

Each line represents an executed instruction or basic block, naming the module (e.g., `boombox.exe`) and a relative offset from the image base. This format is recommended for its simplicity and readability.

### Address Trace Format

A straightforward format that lists absolute addresses:

```
0x14000419c
0x1400041a0
0x1400045dc
0x1400045e1
0x1400045e2
...
```

These can be either instruction addresses or basic block addresses. The main requirement is that addresses in the trace must match the address space within the disassembler database. Addresses that cannot be mapped to a function in the database are discarded.

### Custom Trace Formats

For specialized needs, you can create a custom coverage format by subclassing Lighthouse's `CoverageFile` parser interface and placing your parser in the `parsers` folder.

Sources: [coverage/README.md:39-80]()

## Coverage Data Processing Flow

When a coverage file is loaded into Lighthouse, it goes through several stages of processing before being visualized in the disassembler.

```mermaid
sequenceDiagram
    participant User
    participant CoverageReader as "CoverageReader"
    participant CoverageDirector as "CoverageDirector"
    participant DatabaseMetadata as "DatabaseMetadata"
    participant Painter as "DatabasePainter"
    
    User->>CoverageReader: Load coverage file
    CoverageReader->>CoverageReader: Parse coverage data
    CoverageReader->>CoverageDirector: Forward parsed data
    CoverageDirector->>DatabaseMetadata: Get binary metadata
    DatabaseMetadata->>CoverageDirector: Return function/block info
    CoverageDirector->>CoverageDirector: Map coverage to binary
    CoverageDirector->>Painter: Signal coverage ready
    Painter->>User: Visualize coverage in disassembler
```

The process involves:

1. **Loading**: The user loads a coverage file into Lighthouse.
2. **Parsing**: The `CoverageReader` parses the file according to its format.
3. **Mapping**: The `CoverageDirector` maps the coverage data to functions and basic blocks in the binary using `DatabaseMetadata`.
4. **Visualization**: The `DatabasePainter` component visualizes the coverage in the disassembler.

This integration allows you to see exactly which parts of your binary were executed during the coverage collection process.

Sources: [coverage/README.md:1-80]()

## Integration with Lighthouse

The coverage data collection tools output files that are directly compatible with Lighthouse. After collecting coverage data, you can:

1. Open your binary in IDA Pro or Binary Ninja
2. Use Lighthouse to load the coverage file(s)
3. Analyze the coverage data through Lighthouse's various visualization and analysis features

This integration provides a seamless workflow from coverage collection to analysis, helping you understand your binary's runtime behavior.

Sources: [coverage/README.md:3-5]()

## Best Practices

When collecting coverage data for use with Lighthouse:

- Choose the appropriate collection tool based on your target platform and requirements
- For simple scenarios, DynamoRIO is often the easiest starting point
- Use the Module+Offset format when creating custom coverage collection tools, as it's the most readable and flexible
- Ensure that the binary being analyzed in the disassembler is the same one that was executed during coverage collection
- For complex or custom scenarios, consider extending Lighthouse's parser system

Following these practices will help ensure that your coverage data is correctly collected and interpreted by Lighthouse.

Sources: [coverage/README.md:1-80]()

---


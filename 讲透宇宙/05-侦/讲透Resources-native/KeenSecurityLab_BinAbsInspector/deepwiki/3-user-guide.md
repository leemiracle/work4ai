<!-- source: DeepWiki mcp.deepwiki.com · repo KeenSecurityLab/BinAbsInspector · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ghidra_scripts/BinAbsInspector.java](ghidra_scripts/BinAbsInspector.java)

</details>



This guide provides comprehensive instructions for using BinAbsInspector, a static analyzer for automated reverse engineering and vulnerability scanning in binaries. It covers installation, configuration, and operation across different interfaces. For technical details about the internal workings, see [Technical Details](#5), and for development information, see [Developer Guide](#4).

## Installation

BinAbsInspector requires Ghidra and Z3 to be installed on your system. Follow these steps to set up the environment:

### Prerequisites

1. **Ghidra**: Install Ghidra according to the [Ghidra's documentation](https://github.com/NationalSecurityAgency/ghidra#install)
2. **Z3 Theorem Prover**: Install Z3 (tested version: 4.8.15)

### Platform-Specific Z3 Installation

#### Windows
- Download a pre-built Z3 package from the official releases
- Extract the zip file
- Add a PATH environment variable pointing to the bin directory

#### Linux
There are two recommended options:
1. Download a suitable pre-build package from official releases
   - Extract the zip file
   - Copy the .so files to `/usr/local/lib/`
2. Build Z3 from source
   - Follow the "Building Z3 using make and GCC/Clang" instructions

#### macOS
- Similar to Linux installation

### Installing the BinAbsInspector Extension

1. Download the extension zip file from the release page
2. Install according to Ghidra Extension Notes:
   - Start Ghidra
   - Select `File → Install Extension`
   - Navigate to the downloaded zip file and select it
   - Restart Ghidra to complete the installation

Sources: [README.md:5-15]()

## Usage Methods

BinAbsInspector can be used in three different ways:

```mermaid
flowchart TD
    A["Binary File"] --> B{"Choose Interface"}
    B -->|"Option 1"| C["Headless Mode"]
    B -->|"Option 2"| D["Ghidra GUI"]
    B -->|"Option 3"| E["Docker Container"]
    
    C --> F["analyzeHeadless Command"]
    D --> G["Script Manager"]
    E --> H["Docker Command"]
    
    F --> I["Analysis Results"]
    G --> I
    H --> I
    
    I --> J["CWE Reports"]
```

### Headless Mode

Running BinAbsInspector from the command line without the Ghidra GUI:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless <projectPath> <projectName> -import <file> -postScript BinAbsInspector "@@<scriptParams>"
```

Parameters:
- `<projectPath>`: Path to Ghidra project
- `<projectName>`: Name of Ghidra project
- `<file>`: Binary file to analyze
- `<scriptParams>`: Configuration options for BinAbsInspector

Example:
```
/opt/ghidra/support/analyzeHeadless ~/projects TestProject -import ~/binaries/test.bin -postScript BinAbsInspector "@@-all -json"
```

Sources: [README.md:28-48]()

### Ghidra GUI Mode

To run BinAbsInspector from within Ghidra's graphical interface:

1. Run Ghidra and import the target binary into a project
2. Analyze the binary with default settings
3. When analysis is complete, open `Window → Script Manager`
4. Find and double-click on `BinAbsInspector.java`
5. Set parameters in the configuration window and click OK
6. View the CWE reports in the console window
7. Double-click addresses in the report to navigate to the corresponding location in the code

Sources: [README.md:50-55](), [ghidra_scripts/BinAbsInspector.java:115-160]()

### Docker Mode

For containerized analysis:

1. Build the Docker image:
   ```
   git clone https://github.com/KeenSecurityLab/BinAbsInspector.git
   cd BinAbsInspector
   docker build . -t bai
   ```

2. Run the container:
   ```
   docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
   ```

Example:
```
docker run -v $(pwd):/data/workspace bai "@@-all -json" -import /data/workspace/test.bin
```

Sources: [README.md:57-64](), [Dockerfile:1-63]()

## Configuration Parameters

BinAbsInspector provides numerous options to customize the analysis process. These parameters can be passed via command line in headless mode or set in the GUI configuration dialog.

```mermaid
classDiagram
    class "BinAbsInspector Config" {
        <<interface>>
        Analysis Configuration
        Output Configuration
        Checker Selection
    }
    
    class "Analysis Configuration" {
        -K element
        -Call string length
        -Z3 timeout
        -Analysis timeout
        -Entry point
        -External map
    }
    
    class "Output Configuration" {
        -JSON format
        -Debug logging
    }
    
    class "Checker Selection" {
        -All checkers
        -Specific CWEs
    }
    
    "BinAbsInspector Config" --> "Analysis Configuration"
    "BinAbsInspector Config" --> "Output Configuration"
    "BinAbsInspector Config" --> "Checker Selection"
```

### Analysis Configuration Parameters

| Parameter | Format | Description | Default |
|-----------|--------|-------------|---------|
| `-K <kElement>` | Integer | KSet size limit | 5 |
| `-callStringK <callStringMaxLen>` | Integer | Call string maximum length | 1 |
| `-Z3Timeout <timeout>` | Integer | Z3 solver timeout (milliseconds) | 1000 |
| `-timeout <timeout>` | Integer | Overall analysis timeout (seconds) | 300 |
| `-entry <address>` | Hex address | Entry address for analysis | Automatic |
| `-externalMap <file>` | Path | External function model configuration file | Built-in |
| `-disableZ3` | Flag | Disable Z3 constraint solver | Enabled |

### Output Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `-json` | Output in JSON format instead of plain text |
| `-debug` | Enable detailed debugging log output |

### Checker Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `-all` | Enable all vulnerability checkers |
| `-check "<cweNo1>[;<cweNo2>...]"` | Enable specific checkers by CWE number |

Sources: [README.md:34-48](), [ghidra_scripts/BinAbsInspector.java:117-130]()

## Analysis Process

BinAbsInspector follows a structured approach to analyze binaries and detect vulnerabilities.

```mermaid
sequenceDiagram
    participant User
    participant BinAbsInspector as "BinAbsInspector"
    participant PrepareProgram as "prepare\nProgram()"
    participant Analyze as "analyze()"
    participant InterSolver as "InterSolver"
    participant Checkers as "CheckerManager"
    
    User->>BinAbsInspector: Run with parameters
    BinAbsInspector->>BinAbsInspector: Parse configuration
    BinAbsInspector->>PrepareProgram: Setup environment
    PrepareProgram-->>BinAbsInspector: Program ready
    BinAbsInspector->>Analyze: Start analysis
    
    alt Entry address specified
        Analyze->>InterSolver: Analyze from specified address
    else Entry not specified
        Analyze->>InterSolver: Analyze from main()
        alt main() not found
            Analyze->>InterSolver: Analyze from entry point
        end
    end
    
    InterSolver-->>Analyze: Analysis complete
    BinAbsInspector->>Checkers: Run vulnerability checkers
    Checkers-->>BinAbsInspector: Return vulnerability reports
    BinAbsInspector->>User: Display/output results
```

The analysis follows these steps:

1. Parse and apply configuration settings
2. Prepare the program and load required function models
3. Determine the entry point for analysis:
   - Use specified entry address if provided
   - Otherwise try to use `main()` function
   - Fall back to ELF entry point if needed
4. Perform abstract interpretation-based analysis
5. Run vulnerability checkers on the analyzed program
6. Report findings (in console or JSON format)

Sources: [ghidra_scripts/BinAbsInspector.java:32-99](), [ghidra_scripts/BinAbsInspector.java:115-160]()

## Understanding Results

BinAbsInspector produces reports for detected vulnerabilities based on Common Weakness Enumeration (CWE) classification. Results include:

1. CWE number and description
2. Location information (address and function)
3. Detailed explanation of the issue
4. Severity level

In GUI mode, the tool:
- Highlights vulnerable locations with a red background color
- Adds comments to the code with vulnerability details
- Displays a summary in the console window

For JSON output (via the `-json` option), a structured report is generated with machine-readable details of all detected issues.

Sources: [ghidra_scripts/BinAbsInspector.java:101-113]()

## Supported Vulnerability Checkers

BinAbsInspector can detect multiple types of vulnerabilities, organized by CWE numbers:

| CWE | Description | Checker |
|-----|-------------|---------|
| CWE78 | OS Command Injection | Detects unsanitized command execution |
| CWE119 | Buffer Overflow (generic) | Identifies general memory boundary violations |
| CWE125 | Out-of-bounds Read | Detects reading beyond buffer boundaries |
| CWE134 | Format String Vulnerability | Identifies uncontrolled format strings |
| CWE190 | Integer Overflow | Detects arithmetic operations that may overflow |
| CWE367 | Time-of-check Time-of-use (TOCTOU) | Identifies race conditions |
| CWE415 | Double Free | Detects memory freed multiple times |
| CWE416 | Use After Free | Identifies use of already freed memory |
| CWE426 | Untrusted Search Path | Detects path traversal issues |
| CWE467 | Use of sizeof() on Pointer Type | Identifies potential size miscalculations |
| CWE476 | NULL Pointer Dereference | Detects dereferences of null pointers |
| CWE676 | Use of Dangerous Function | Identifies calls to unsafe functions |
| CWE787 | Out-of-bounds Write | Detects writing beyond buffer boundaries |

To enable specific checkers, use the `-check` parameter followed by a semicolon-separated list of CWE numbers. For example, to check only for buffer overflows and format string vulnerabilities:

```
... -postScript BinAbsInspector "@@-check \"119;134\""
```

Sources: [README.md:66-81]()

## Troubleshooting

### Common Issues

1. **Z3 Installation Problems**
   - Ensure Z3 is properly installed and accessible in the system path
   - Verify that Z3 version is compatible (tested with 4.8.15)
   - For Java binding issues, replace the provided libraries with your own package

2. **Analysis Timeouts**
   - Increase timeout values using `-Z3Timeout` and `-timeout` parameters
   - For complex binaries, consider analyzing specific functions instead of the entire program

3. **Memory Issues**
   - Adjust the KSet size limit with the `-K` parameter
   - Increase JVM memory allocation for Ghidra

4. **No Vulnerabilities Found**
   - Verify that appropriate checkers are enabled
   - Check that the binary is properly imported and analyzed in Ghidra
   - Ensure the entry point or analyzed function is correct

Sources: [README.md:7-13](), [ghidra_scripts/BinAbsInspector.java:135-154]()

## Advanced Usage

### Custom Function Models

BinAbsInspector uses function models to understand the behavior of external libraries and functions. You can provide custom function models through an external map file:

```
-externalMap path/to/model/file
```

The model file defines how external functions behave in terms of:
- Parameter handling
- Return values
- Memory effects
- Taint propagation

### Performance Tuning

To optimize the analysis performance:

1. Adjust the KSet size (`-K` parameter)
   - Smaller values improve performance but may reduce precision
   - Larger values provide better precision but increase analysis time

2. Modify call string length (`-callStringK` parameter)
   - Controls the context sensitivity of the analysis
   - Higher values provide more precise results but increase analysis time

3. Set appropriate timeouts
   - Z3 solver timeout controls time spent on complex constraints
   - Analysis timeout prevents excessive processing on large binaries

Sources: [README.md:36-42]()

---


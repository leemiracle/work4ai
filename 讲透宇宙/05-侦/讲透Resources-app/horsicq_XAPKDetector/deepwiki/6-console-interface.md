<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XAPKDetector · page 6 Console Interface · fetched 2026-11-16 -->

# Console Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console_source/console_source.pro](console_source/console_source.pro)
- [console_source/main_console.cpp](console_source/main_console.cpp)

</details>



The console interface of XAPKDetector, implemented as the `xapkdc` utility, provides a headless entry point for automated analysis and server-side processing. It leverages the core scanning libraries without requiring a graphical environment, making it suitable for CI/CD pipelines and integration into larger security toolsets.

## CLI Entry Point and Argument Parsing

The CLI application is defined in `console_source/main_console.cpp` and uses `QCommandLineParser` to handle user input. The application is built as a console-only binary (`CONFIG += console`) and excludes GUI dependencies (`QT -= gui`) [console_source/console_source.pro:1-13]().

### Command-Line Arguments

The following table details the supported flags and their impact on the scanning engine:

| Flag | Long Name | Description | Engine Impact |
| :--- | :--- | :--- | :--- |
| `-r` | `--recursivescan` | Recursive scan | Scans subdirectories if the target is a folder. |
| `-d` | `--deepscan` | Deep scan | Performs intensive analysis beyond standard headers. |
| `-e` | `--heuristicscan`| Heuristic scan | Enables pattern-based detection for unknown variants. |
| `-a` | `--alltypes` | Scan all types | Disables format filtering; attempts to scan every file. |
| `-x` | `--xml` | Result as XML | Sets output format to XML. |
| `-j` | `--json` | Result as JSON | Sets output format to JSON. |
| `-c` | `--csv` | Result as CSV | Sets output format to CSV. |
| `-t` | `--tsv` | Result as TSV | Sets output format to TSV. |

**Sources:** [console_source/main_console.cpp:91-114](), [console_source/main_console.cpp:131-138]()

## Implementation and Data Flow

The CLI follows a linear execution path from argument parsing to result serialization. It utilizes `SpecAbstract` as the high-level interface to the `XScanEngine`.

### Analysis Pipeline

1.  **Initialization**: The `main` function sets up `QCoreApplication` metadata and initializes the `QCommandLineParser` [console_source/main_console.cpp:72-87]().
2.  **File Discovery**: The `ScanFiles` function iterates through positional arguments. If an argument is a directory or a wildcard, it uses `XBinary::findFiles` to populate a list of target paths [console_source/main_console.cpp:29-41]().
3.  **Engine Execution**: For each file, the application invokes `SpecAbstract().scanFile()`, passing the `SCAN_OPTIONS` struct derived from the CLI flags [console_source/main_console.cpp:52]().
4.  **Result Modeling**: The `XScanEngine::SCAN_RESULT` (containing a list of detection records) is wrapped in a `ScanItemModel` [console_source/main_console.cpp:54]().
5.  **Serialization**: Depending on the flags, the model is converted to the requested format via `model.toString()` or printed with terminal colors using `model.coloredOutput()` [console_source/main_console.cpp:58-68]().

### CLI Execution Logic

The diagram below illustrates the association between the command-line entry point and the core engine classes.

**CLI to Engine Association**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "Scan Results"
        "Output Formats"
    end

    subgraph "Code Entity Space"
        main["main() in main_console.cpp"]
        ScanFiles["ScanFiles() function"]
        SA["SpecAbstract class"]
        XSE["XScanEngine::SCAN_RESULT"]
        SIM["ScanItemModel class"]
        XB["XBinary::findFiles"]
    end

    "User Command" --> main
    main --> ScanFiles
    ScanFiles --> XB
    ScanFiles --> SA
    SA -- "returns" --> XSE
    XSE -- "loaded into" --> SIM
    SIM -- "generates" --> "Scan Results"
    "Output Formats" -- "selected by" --> main
```
**Sources:** [console_source/main_console.cpp:29-70](), [console_source/main_console.cpp:72-148]()

## Output Formats and Terminal Handling

The `xapkdc` tool supports five distinct output modes. If no specific format flag is provided, the tool defaults to a human-readable text output with ANSI color codes.

### Format Selection Logic

The application maps CLI flags to `XBinary::FORMATTYPE` enums to determine how `ScanItemModel` should serialize the data.

| Code Logic | Format Type | File Output / Console Pipe |
| :--- | :--- | :--- |
| `pScanOptions->bResultAsCSV` | `FORMATTYPE_CSV` | Comma-separated values |
| `pScanOptions->bResultAsJSON` | `FORMATTYPE_JSON` | Structured JSON object |
| `pScanOptions->bResultAsTSV` | `FORMATTYPE_TSV` | Tab-separated values |
| `pScanOptions->bResultAsXML` | `FORMATTYPE_XML` | XML document |
| (Default) | `FORMATTYPE_TEXT` | Colored terminal output |

**Sources:** [console_source/main_console.cpp:56-68]()

### Scan Coordination Diagram

The following diagram shows the sequence of operations within `ScanFiles` and how it reuses the `SpecAbstract` layer to coordinate the scan.

**Scan Process Sequence**
```mermaid
sequenceDiagram
    participant M as main_console.cpp
    participant XB as XBinary (Core)
    participant SA as SpecAbstract (Engine)
    participant SIM as ScanItemModel (Formatter)

    M->>XB: findFiles(sFileName, &listFileNames)
    loop for each file
        M->>SA: scanFile(sFileName, pScanOptions)
        SA-->>M: XScanEngine::SCAN_RESULT
        M->>SIM: Create model with scanResult.listRecords
        alt Format is Text
            M->>SIM: coloredOutput()
        else Format is JSON/XML/CSV/TSV
            M->>SIM: toString(formatType)
            SIM-->>M: QString result
            Note over M: printf(result)
        end
    end
```
**Sources:** [console_source/main_console.cpp:29-70](), [console_source/main_console.cpp:141]()

## Build Configuration

The console interface is defined in `console_source/console_source.pro`. It includes the necessary engine components for Android and archive analysis:
*   `use_dex`: Enables Dalvik Executable parsing [console_source/console_source.pro:4]().
*   `use_archive`: Enables ZIP/APK container handling [console_source/console_source.pro:5]().
*   `use_pdf`: Enables PDF format detection [console_source/console_source.pro:6]().
*   `specabstract`: Integrates the abstract scanning layer from the `_mylibs` submodule [console_source/console_source.pro:21-24]().

On Windows, it specifically includes a manifest file (`windows.manifest.xml`) and disables the default EXE manifest embedding to ensure proper execution environment handling [console_source/console_source.pro:26-29]().

**Sources:** [console_source/console_source.pro:1-33]()

---


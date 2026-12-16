<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 4 Processing and Reporting System · fetched 2026-11-16 -->

# Processing and Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/netlog.py](cuckoo/common/netlog.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/core/resultserver.py](cuckoo/core/resultserver.py)
- [cuckoo/data/signatures/__init__.py](cuckoo/data/signatures/__init__.py)
- [cuckoo/data/signatures/extractor/__init__.py](cuckoo/data/signatures/extractor/__init__.py)
- [cuckoo/data/signatures/linux/__init__.py](cuckoo/data/signatures/linux/__init__.py)
- [cuckoo/processing/behavior.py](cuckoo/processing/behavior.py)
- [cuckoo/processing/debug.py](cuckoo/processing/debug.py)
- [cuckoo/processing/extracted.py](cuckoo/processing/extracted.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/platform/windows.py](cuckoo/processing/platform/windows.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [cuckoo/web/src/scss/components/_errors.scss](cuckoo/web/src/scss/components/_errors.scss)
- [cuckoo/web/templates/analysis/pages/sidebar.html](cuckoo/web/templates/analysis/pages/sidebar.html)
- [cuckoo/web/templates/analysis/pages/summary/_errors.html](cuckoo/web/templates/analysis/pages/summary/_errors.html)
- [cuckoo/web/templates/analysis/pages/summary/_info.html](cuckoo/web/templates/analysis/pages/summary/_info.html)
- [tests/files/jsbeautifier1.js](tests/files/jsbeautifier1.js)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_resultserver.py](tests/test_resultserver.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



The Processing and Reporting System is the backbone of Cuckoo Sandbox's analysis workflow, responsible for transforming raw data collected during malware execution into structured, meaningful results. This page covers how Cuckoo processes raw analysis artifacts and generates comprehensive reports that detail malware behavior.

For details about the analysis system that generates the raw data, see [Analysis Systems](#3). For information about the web interface that displays the reports, see [Web Interface](#5).

## Overview

After Cuckoo performs sample analysis in a guest machine, the raw data needs to be processed, structured, and converted into meaningful reports. The Processing and Reporting System handles this in three main stages:

1. **Processing**: Raw data is parsed and structured into a standardized format
2. **Signatures**: Processed data is matched against behavioral signatures to identify malicious patterns
3. **Reporting**: Structured data and signature matches are converted into various report formats

```mermaid
flowchart TD
    subgraph "Processing System"
        A["Raw Analysis Data"] --> B["Processing Engine"]
        B --> C["Processing Modules"]
        C --> D["Structured Data"]
        D --> E["Signature Engine"]
        E --> F["Signature Matches"]
        F --> G["Reporting Engine"]
        G --> H["Reports"]
    end

    subgraph "Processing Modules"
        C1["Static Analysis"]
        C2["Behavior Analysis"]
        C3["Network Analysis"]
        C4["Memory Analysis"]
        C5["...Other Modules"]
    end

    subgraph "Reports"
        H1["JSON Report"]
        H2["HTML Report"]
        H3["MAEC Report"]
        H4["...Other Formats"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    H --> H1
    H --> H2
    H --> H3
    H --> H4
```

Sources: [cuckoo/core/plugins.py:181-329](), [cuckoo/core/plugins.py:604-696]()

## Result Server

Before diving into processing, it's important to understand how the raw analysis data is collected. The Result Server is responsible for receiving data from the guest machine during analysis.

```mermaid
flowchart LR
    A["Guest VM"] -- "HTTP/File/Logs" --> B["ResultServer"]
    B -- "Writes data to" --> C["Analysis Directory"]
    C -- "Read by" --> D["Processing Engine"]

    subgraph "ResultServer Protocols"
        P1["FileUpload Handler"]
        P2["LogHandler"]
        P3["BsonStore Handler"]
    end

    B --- P1
    B --- P2
    B --- P3
```

The Result Server listens for connections from the guest machine and receives various types of data:

- **Files**: Dropped files, screenshots, etc.
- **Logs**: Analysis logs, debug information
- **BSON**: Behavioral data (API calls, process information)

All data is stored in the analysis directory for the current task, organized in specific subdirectories.

Sources: [cuckoo/core/resultserver.py:151-238](), [cuckoo/core/resultserver.py:366-425]()

## Processing System Architecture

The Processing System is built around three core components:

1. **Processing Engine**: Manages the execution of processing modules
2. **Processing Modules**: Individual components that process specific types of data
3. **Processing Results**: Standardized format for processed data

```mermaid
classDiagram
    class RunProcessing {
        +task
        +analysis_path
        +run()
        +process(module, results)
        +populate_machine_info()
    }
    
    class Processing {
        +file_path
        +analysis_path
        +logs_path
        +run()
        +set_options(options)
        +set_task(task)
        +set_path(analysis_path)
    }
    
    Processing <|-- Static
    Processing <|-- NetworkAnalysis
    Processing <|-- BehaviorAnalysis
    Processing <|-- Memory
    Processing <|-- TargetInfo
    
    RunProcessing --> Processing : executes
```

Sources: [cuckoo/common/abstracts.py:751-805](), [cuckoo/core/plugins.py:181-329]()

### Processing Engine

The Processing Engine (`RunProcessing`) is responsible for:

1. Loading and configuring all enabled processing modules
2. Executing them in the correct order based on module's `order` attribute
3. Collecting and consolidating results into a single data structure

```python
# Pseudocode of how RunProcessing works
def run():
    results = {}
    for module in sorted_processing_modules:
        if module.enabled:
            key, result = process(module, results)
            if key and result:
                results[key] = result
    return results
```

Sources: [cuckoo/core/plugins.py:289-328]()

### Processing Modules

Cuckoo includes several built-in processing modules, each focusing on a specific aspect of the analysis:

| Module | Key | Description | Order |
|--------|-----|-------------|-------|
| `TargetInfo` | `target` | Information about the analyzed sample | 1 |
| `Static` | `static` | Static analysis results (PE info, strings, etc.) | 2 |
| `Extracted` | `extracted` | Extracted artifacts (shellcode, scripts, etc.) | 3 |
| `Screenshots` | `screenshots` | Screenshots taken during analysis | 4 |
| `NetworkAnalysis` | `network` | Network traffic analysis | 5 |
| `BehaviorAnalysis` | `behavior` | Process, API calls, and system behavior | 6 |
| `Memory` | `memory` | Memory analysis using Volatility | 7 |
| `Strings` | `strings` | Strings extracted from the sample | 8 |
| `Debug` | `debug` | Debug information and errors | 999 |

Each module inherits from the `Processing` abstract class and must implement the `run()` method, which returns a dictionary of processed data.

Sources: [cuckoo/common/abstracts.py:751-805](), [cuckoo/processing/static.py:57-318](), [cuckoo/processing/memory.py:61-66](), [cuckoo/processing/network.py:40-142](), [cuckoo/processing/behavior.py:21-128]()

### Module Development

To create a custom processing module, you need to:

1. Create a new Python file in the `cuckoo/processing/` directory
2. Define a class that inherits from `Processing`
3. Implement the `run()` method
4. Set appropriate `order` and `enabled` class attributes

Example skeleton for a processing module:

```python
from cuckoo.common.abstracts import Processing

class MyModule(Processing):
    """Description of what this module does."""
    
    # Lower numbers run first
    order = 10
    # Whether this module is enabled by default
    enabled = True
    
    def run(self):
        """Process data and return results."""
        self.key = "mymodule"
        
        # Analysis paths are available as attributes
        # self.file_path - path to the analyzed file
        # self.analysis_path - path to the analysis directory
        # self.logs_path - path to the logs directory
        
        # Process data
        results = {}
        
        # Return processed data
        return results
```

Sources: [cuckoo/common/abstracts.py:751-805]()

## Data Flow Through Processing

The data processing workflow follows these steps:

1. Result Server collects raw data from the guest VM and stores it in the analysis directory
2. Processing Engine loads each enabled module in order
3. Each module processes specific types of data and returns structured results
4. Results are combined into a single unified data structure
5. Signature Engine analyzes the processed data for malicious patterns
6. Reporting Engine generates reports in various formats

```mermaid
sequenceDiagram
    participant G as Guest VM
    participant RS as ResultServer
    participant PE as Processing Engine
    participant P as Processing Modules
    participant S as Signature Engine
    participant R as Reporting Engine
    
    G->>RS: Send analysis data
    RS->>RS: Store data in analysis directory
    PE->>P: Load and execute modules
    loop For each module
        P->>P: Process specific data
        P->>PE: Return processed results
    end
    PE->>S: Pass processed data
    S->>PE: Return signature matches
    PE->>R: Pass processed data with signatures
    R->>R: Generate reports
```

Sources: [cuckoo/core/plugins.py:289-328](), [cuckoo/core/resultserver.py:239-365]()

## Signature System

After data processing, the Signature System analyzes the structured data to identify malicious patterns. Signatures are rules that match specific behaviors or characteristics.

```mermaid
flowchart TD
    A["Processed Data"] --> B["Signature Engine"]
    B --> C{"Match?"}
    C -- "Yes" --> D["Matched Signatures"]
    C -- "No" --> E["No Match"]
    
    subgraph "Signature Types"
        F["API Call Signatures"]
        G["Network Signatures"]
        H["File Signatures"]
        I["Behavior Signatures"]
    end
    
    B --- F
    B --- G
    B --- H
    B --- I
```

The Signature Engine iterates through enabled signatures and calls appropriate handlers based on event types. It provides access to the processed data through various methods:

- `on_call` - Called for API calls
- `on_process` - Called for new processes
- `on_complete` - Called after all data is processed
- `on_yara` - Called for YARA matches
- `on_extract` - Called for extracted artifacts

Signatures are scored based on severity, and the overall analysis score is calculated from all matched signatures.

Sources: [cuckoo/core/plugins.py:330-603](), [tests/test_signatures.py:21-69]()

## Reporting System

The Reporting System is the final stage in the analysis pipeline. It takes the processed data and signature matches and generates reports in various formats.

```mermaid
classDiagram
    class RunReporting {
        +task
        +results
        +analysis_path
        +process(module)
        +run()
    }
    
    class Report {
        +set_options(options)
        +set_path(analysis_path)
        +run()
    }
    
    Report <|-- JsonDump
    Report <|-- HtmlReport
    Report <|-- MaecReport
    Report <|-- MitreDump
    
    RunReporting --> Report : executes
```

The Reporting Engine (`RunReporting`) works similarly to the Processing Engine:

1. It loads all enabled reporting modules
2. Each module is given the processed data and generates a report
3. Reports are stored in the analysis directory

Sources: [cuckoo/core/plugins.py:604-696]()

### Reporting Modules

Cuckoo includes several built-in reporting modules:

| Module | Description | Default |
|--------|-------------|---------|
| `JsonDump` | Outputs all data as a JSON file | Enabled |
| `HtmlReport` | Generates an HTML report | Enabled |
| `MaecReport` | Outputs data in MAEC format | Disabled |
| `MitreDump` | Maps behaviors to MITRE ATT&CK | Disabled |
| `MongoDB` | Stores results in MongoDB | Disabled |
| `ElasticSearch` | Indexes results in ElasticSearch | Disabled |

Each reporting module inherits from the `Report` abstract class and must implement the `run()` method, which generates the report.

### Configuring Processing and Reporting

Processing and reporting modules can be configured through the `processing.conf` and `reporting.conf` files respectively. These allow you to:

1. Enable or disable specific modules
2. Set module-specific options
3. Configure global settings for processing and reporting

Example `processing.conf` snippet:

```ini
[memory]
enabled = yes
# Profile to be used by volatility
guest_profile = WinXPSP2x86

[network]
enabled = yes
# Additional options passed to tcpdump
tcpdump = yes
```

Example `reporting.conf` snippet:

```ini
[jsondump]
enabled = yes
indent = 4
encoding = latin-1

[mongodb]
enabled = no
host = 127.0.0.1
port = 27017
```

## Integration with Other Cuckoo Components

The Processing and Reporting System integrates with other Cuckoo components:

```mermaid
flowchart LR
    A["Analysis VM"] --> B["Result Server"]
    B --> C["Processing Engine"]
    C --> D["Signature Engine"]
    D --> E["Reporting Engine"]
    E --> F["Web Interface/API"]
    
    G["Database"] <--> C
    G <--> E
    H["Configuration"] --> C
    H --> E
```

- **Result Server**: Collects data from the analysis VM
- **Database**: Stores task information and analysis metadata
- **Configuration**: Controls module behavior and settings
- **Web Interface/API**: Displays and provides access to reports

This modular design allows Cuckoo to be extended with custom processing and reporting modules to meet specific analysis needs.

Sources: [cuckoo/core/resultserver.py:366-425](), [cuckoo/core/plugins.py:181-329](), [cuckoo/core/plugins.py:604-696]()

## Conclusion

The Processing and Reporting System is a critical component of Cuckoo Sandbox, transforming raw analysis data into structured, meaningful reports. It provides a flexible, modular architecture that can be extended with custom modules to support specific analysis requirements.

Key strengths of this system include:

1. **Modularity**: Each aspect of processing is handled by a specialized module
2. **Extensibility**: New modules can be added to support additional analysis techniques
3. **Configurability**: Module behavior can be customized through configuration files
4. **Integration**: Seamless integration with other Cuckoo components

Understanding this system is essential for both using Cuckoo effectively and extending it with custom functionality to meet specific analysis needs.

---


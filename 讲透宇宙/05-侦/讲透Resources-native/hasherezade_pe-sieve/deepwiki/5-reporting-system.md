<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 5 Reporting System · fetched 2026-11-16 -->

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/mapping_scanner.cpp](scanners/mapping_scanner.cpp)
- [scanners/mapping_scanner.h](scanners/mapping_scanner.h)
- [scanners/module_scan_report.h](scanners/module_scan_report.h)
- [scanners/scan_report.cpp](scanners/scan_report.cpp)
- [scanners/scan_report.h](scanners/scan_report.h)

</details>



The Reporting System aggregates and presents scan results from all PE-sieve scanners in a structured format. It collects individual module scan reports, classifies them by type, generates statistical summaries, and outputs structured JSON reports with configurable filtering.

For information about the individual scanners that generate these reports, see the Scanner System ([3](#3)). For details on how reports are processed and dumped to files, see Post-Processing ([6](#6)).

## Report Architecture

The reporting system uses a hierarchical structure where individual scanner results are aggregated into process-level reports.

### Report Class Hierarchy

```mermaid
graph TD
    ElementScanReport["ElementScanReport<br/>Base report class"]
    ModuleScanReport["ModuleScanReport<br/>Module-level reports"]
    ProcessScanReport["ProcessScanReport<br/>Process-level aggregator"]
    
    ElementScanReport --> ModuleScanReport
    ModuleScanReport --> HeadersScanReport["HeadersScanReport"]
    ModuleScanReport --> CodeScanReport["CodeScanReport"]
    ModuleScanReport --> IATScanReport["IATScanReport"]
    ModuleScanReport --> WorkingSetScanReport["WorkingSetScanReport"]
    ModuleScanReport --> ArtefactScanReport["ArtefactScanReport"]
    ModuleScanReport --> ThreadScanReport["ThreadScanReport"]
    ModuleScanReport --> MappingScanReport["MappingScanReport"]
    ModuleScanReport --> UnreachableModuleReport["UnreachableModuleReport"]
    ModuleScanReport --> SkippedModuleReport["SkippedModuleReport"]
    
    ProcessScanReport --> ModuleScanReport
```

Sources: [scanners/module_scan_report.h:25-182](), [scanners/scan_report.h:18-136](), [scanners/mapping_scanner.h:12-45]()

## Report Types and Classification

The system categorizes reports using the `t_report_type` enumeration to organize results by scanner type.

### Report Type Mapping

| Report Type | Enum Value | Scanner | Purpose |
|-------------|------------|---------|---------|
| Headers Scan | `REPORT_HEADERS_SCAN` | HeadersScanner | PE header validation |
| Code Scan | `REPORT_CODE_SCAN` | CodeScanner | Code modification detection |
| IAT Scan | `REPORT_IAT_SCAN` | IATScanner | Import table hook detection |
| Memory Page Scan | `REPORT_MEMPAGE_SCAN` | WorkingSetScanner | Shellcode detection |
| Artefact Scan | `REPORT_ARTEFACT_SCAN` | ArtefactScanner | PE fragment detection |
| Thread Scan | `REPORT_THREADS_SCAN` | ThreadScanner | Call stack analysis |
| Mapping Scan | `REPORT_MAPPING_SCAN` | MappingScanner | File mapping validation |
| Unreachable Scan | `REPORT_UNREACHABLE_SCAN` | - | Inaccessible modules |
| Skipped Scan | `REPORT_SKIPPED_SCAN` | - | Intentionally skipped modules |

The `getReportType()` function dynamically determines report types using `dynamic_cast` operations on report objects.

Sources: [scanners/scan_report.h:21-32](), [scanners/scan_report.cpp:53-86]()

## ProcessScanReport Structure

The `ProcessScanReport` class serves as the central aggregator that collects and organizes all module-level scan results.

### Core Components

```mermaid
graph TB
    ProcessScanReport["ProcessScanReport<br/>Main aggregator"]
    
    subgraph "Data Storage"
        moduleReports["moduleReports<br/>vector&lt;ModuleScanReport*&gt;"]
        reportsByType["reportsByType<br/>set&lt;ModuleScanReport*&gt;[REPORT_TYPES_COUNT]"]
        modulesInfo["modulesInfo<br/>ModulesInfo"]
    end
    
    subgraph "Metadata"
        pid["pid<br/>Process ID"]
        is64bit["is64bit<br/>Architecture flag"]
        isManaged["isManaged<br/>.NET detection"]
        usedParams["usedParams<br/>Scan configuration"]
    end
    
    ProcessScanReport --> moduleReports
    ProcessScanReport --> reportsByType
    ProcessScanReport --> modulesInfo
    ProcessScanReport --> pid
    ProcessScanReport --> is64bit
    ProcessScanReport --> isManaged
    ProcessScanReport --> usedParams
```

Sources: [scanners/scan_report.h:36-136]()

### Report Aggregation Process

```mermaid
graph TD
    Scanner["Individual Scanner"]
    ModuleReport["ModuleScanReport"]
    ProcessReport["ProcessScanReport"]
    
    Scanner --> ModuleReport
    ModuleReport --> appendReport["appendReport()"]
    appendReport --> moduleReports["Add to moduleReports vector"]
    appendReport --> appendToType["appendToType()"]
    appendToType --> reportsByType["Categorize by type"]
    appendReport --> modulesInfo["Update ModulesInfo"]
    
    moduleReports --> ProcessReport
    reportsByType --> ProcessReport
    modulesInfo --> ProcessReport
```

The `appendReport()` method handles the integration of individual scan results:
- Adds reports to the main collection
- Categorizes them by scanner type
- Updates error counters
- Maintains module information for cross-referencing

Sources: [scanners/scan_report.h:48-60](), [scanners/scan_report.cpp:104-113]()

## Summary Generation

The `generateSummary()` method produces statistical summaries of scan results using the `t_report` structure.

### Summary Statistics

```mermaid
graph LR
    subgraph "Input Data"
        reportsByType["reportsByType arrays"]
        moduleReports["moduleReports vector"]
    end
    
    subgraph "Counting Functions"
        countSuspiciousPerType["countSuspiciousPerType()"]
        countResultsPerType["countResultsPerType()"]
        countHdrsReplaced["countHdrsReplaced()"]
    end
    
    subgraph "Summary Fields"
        scanned["scanned<br/>Total modules"]
        suspicious["suspicious<br/>Detected threats"]
        patched["patched<br/>Code modifications"]
        replaced["replaced<br/>Header replacements"]
        iat_hooked["iat_hooked<br/>IAT hooks"]
        implanted["implanted<br/>Injected code/PE"]
    end
    
    reportsByType --> countSuspiciousPerType
    reportsByType --> countResultsPerType
    reportsByType --> countHdrsReplaced
    
    countSuspiciousPerType --> patched
    countSuspiciousPerType --> iat_hooked
    countHdrsReplaced --> replaced
    moduleReports --> suspicious
```

The summary calculation logic aggregates counts from different report types:
- `patched` = suspicious code scan reports
- `iat_hooked` = suspicious IAT scan reports  
- `implanted_shc` = suspicious memory page + thread scan reports
- `implanted_pe` = suspicious artefact scan reports
- `replaced` = headers scan reports with replacement detection

Sources: [scanners/scan_report.cpp:152-183]()

## JSON Output Format

The reporting system generates structured JSON output through the `toJSON()` method with configurable detail levels.

### JSON Structure

```json
{
  "pid": 1234,
  "is_64_bit": 1,
  "is_managed": 0,
  "main_image_path": "C:\\path\\to\\process.exe",
  "used_reflection": 0,
  "scanner_version": "0.3.9",
  "scanned": {
    "total": 45,
    "skipped": 2,
    "modified": {
      "total": 3,
      "patched": 1,
      "iat_hooked": 1,
      "replaced": 0,
      "hdr_modified": 1,
      "implanted_pe": 0,
      "implanted_shc": 0,
      "unreachable_file": 0,
      "other": 0
    },
    "errors": 0
  },
  "scans": [
    {
      "headers_scan": {
        "module": "400000",
        "status": 1
      }
    }
  ]
}
```

### JSON Detail Levels

The `t_json_level` parameter controls output verbosity:
- `JSON_BASIC` - Essential information only
- `JSON_DETAILED` - Additional technical details
- `JSON_DETAILS_WITH_STATS` - Full statistics and metrics

Sources: [scanners/scan_report.cpp:212-271]()

## Result Filtering

The filtering system uses `t_results_filter` flags to control which results are included in output.

### Filter Types

```mermaid
graph TD
    t_results_filter["t_results_filter"]
    
    SHOW_ALL["SHOW_ALL<br/>All results"]
    SHOW_SUSPICIOUS["SHOW_SUSPICIOUS<br/>Detected threats only"]
    SHOW_NOT_SUSPICIOUS["SHOW_NOT_SUSPICIOUS<br/>Clean results only"]
    SHOW_ERRORS["SHOW_ERRORS<br/>Scan errors only"]
    
    t_results_filter --> SHOW_ALL
    t_results_filter --> SHOW_SUSPICIOUS
    t_results_filter --> SHOW_NOT_SUSPICIOUS
    t_results_filter --> SHOW_ERRORS
```

The `is_shown_type()` function determines result visibility based on scan status and filter flags. This enables focused reporting on specific result categories.

Sources: [scanners/scan_report.cpp:19-36](), [scanners/scan_report.cpp:185-210]()

## Module Information Management

The `ModulesInfo` component within `ProcessScanReport` maintains cross-references between scanned modules for dependency analysis and validation.

Key functions include:
- `hasModule()` - Check if module exists at address
- `hasModuleContaining()` - Find modules containing specific memory ranges  
- `getModuleContaining()` - Retrieve module information for memory addresses
- `isModuleReplaced()` - Detect module replacement based on header analysis

This enables the reporting system to provide context about module relationships and detect complex injection techniques that span multiple modules.

Sources: [scanners/scan_report.h:67-88](), [scanners/scan_report.cpp:115-130]()

---


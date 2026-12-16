<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 9 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dll_main.cpp](dll_main.cpp)
- [include/pe_sieve_api.h](include/pe_sieve_api.h)
- [include/pe_sieve_return_codes.h](include/pe_sieve_return_codes.h)
- [main.def](main.def)
- [pe_sieve.h](pe_sieve.h)
- [pe_sieve_api.cpp](pe_sieve_api.cpp)
- [pe_sieve_report.h](pe_sieve_report.h)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the PE-sieve API, which enables developers to integrate PE-sieve's malware detection capabilities into their own applications. The API allows programmatic access to all PE-sieve scanning functionality without requiring command-line interaction.

For information about using PE-sieve from the command line, see [Command Line Usage](#10).

## API Overview

PE-sieve provides two API layers: a C-style DLL API for maximum compatibility and an internal C++ API for static linking scenarios.

### DLL API Architecture

```mermaid
flowchart TD
    Client["Client Application"] -->|"PESieve_scan()"| CAPI["C API Layer"]
    Client -->|"PESieve_scan_ex()"| CAPI
    CAPI -->|"pesieve::scan_and_dump()"| CPP_API["C++ API Layer"]
    CPP_API -->|"ReportEx*"| CAPI
    CAPI -->|"PEsieve_report"| Client
    
    subgraph "pe-sieve.dll"
        CAPI
        CPP_API
        PS["ProcessScanner"]
        Dumper["ResultsDumper"]
    end
    
    CPP_API --> PS
    PS --> Dumper
    Dumper --> CPP_API
```

### API Function Mapping

| C API Function | Internal C++ Function | Purpose |
|----------------|----------------------|---------|
| `PESieve_scan()` | `pesieve::scan_and_dump()` | Basic scan with summary report |
| `PESieve_scan_ex()` | `pesieve::scan_and_dump()` + `report_to_json()` | Extended scan with JSON output |
| `PESieve_help()` | `pesieve::info()` | Display version and help information |

Sources: [include/pe_sieve_api.h:1-52](), [pe_sieve_api.cpp:1-82](), [pe_sieve.h:19-32]()

## Library Integration

### Header Files

To use the PE-sieve API in your C/C++ project, include the main API header file:

```cpp
#include <pe_sieve_api.h>
```

### Linking

Link your application with the PE-sieve import library (`pe-sieve.lib`) or dynamically load the DLL (`pe-sieve.dll`) at runtime.

### DLL Exports

```mermaid
classDiagram
    class "PE-sieve DLL" {
        PESieve_version
        PESieve_help()
        PESieve_scan()
        PESieve_scan_ex()
    }
```

Sources: [main.def:1-6](), [include/pe_sieve_api.h:28-48]()

## API Data Types

### PEsieve_params (t_params)

This structure defines the parameters for a PE-sieve scan:

| Parameter | Type | Description |
|-----------|------|-------------|
| pid | DWORD | Process ID to scan |
| modules_filter | DWORD | Filter defining which modules to scan |
| imprec_mode | DWORD | Import reconstruction mode |
| out_filter | DWORD | Filter defining what to include in the output |
| quiet | BYTE | Suppress non-critical output |
| json_output | BYTE | Generate JSON output |
| minidump | BYTE | Create a minidump of the process |
| shellcode | BYTE | Detect shellcode |
| data | BYTE | Scan non-executable pages |
| dot_net_policy | DWORD | .NET handling policy |
| iat | BYTE | Scan for IAT hooks |
| threads | BYTE | If enabled, detect hooks in threads' start address and in return addresses on the stack |
| hooks | BYTE | Detect inline hooks |
| obfuscated | BYTE | If enabled, the scan attempts to unpack obfuscated PEs |
| reflection | BYTE | Create a process reflection rather than scanning directly |
| reflexive_scan | BYTE | If enabled, scan also the PE-sieve process (avoid infinite recursion) |
| no_chips | BYTE | Don't scan files with digital signatures |
| dump_mode | DWORD | Mode for dumping detected modules |
| results_filter | DWORD | Filter for results |
| json_lvl | DWORD | Details level of the JSON output |

Sources: [include/pe_sieve_api.h:35-42]()

### PEsieve_report (t_report)

This structure contains the scan results summary:

| Field | Type | Description |
|-------|------|-------------|
| pid | DWORD | Process ID that was scanned |
| is_managed | BOOL | If TRUE, the process is a .NET process |
| is_64bit | BOOL | If TRUE, the process is 64-bit |
| hdr_mod | DWORD | Count of modules with modified headers |
| implanted | DWORD | Count of implanted PE modules |
| detached | DWORD | Count of detected shellcode modules |
| hooked | DWORD | Count of modules with detected hooks |
| iat_hooked | DWORD | Count of modules with IAT hooks |
| unreachable | DWORD | Count of unreachable files |
| suspicious | DWORD | Count of suspicious (but not detected as malicious) modules |
| replaced | DWORD | Count of replaced modules |
| hdr_deprecated | DWORD | Count of modules with deprecated fields |
| other | DWORD | Count of other suspicious elements |
| skipped | DWORD | Count of modules that were skipped during the scan |
| errors | DWORD | Count of errors that occurred during the scan |

Sources: [include/pe_sieve_api.h:35-42]()

### PEsieve_rtype (t_report_type)

Enum defining the report type format:

| Value | Description |
|-------|-------------|
| REPORT_NONE | No additional report |
| REPORT_SUSPICIOUS | Report only suspicious findings |
| REPORT_SCANNED | Report all scanned modules |
| REPORT_ALL | Report everything, including system information |

Sources: [include/pe_sieve_api.h:35-42]()

## API Functions

### PESieve_version

```cpp
extern const DWORD PESIEVE_API PESieve_version;
```

A constant DWORD containing the PE-sieve version in DWORD form. Version components are packed as:

```
MAKELONG(MAKEWORD(PESIEVE_PATCH_VERSION, PESIEVE_MICRO_VERSION), 
         MAKEWORD(PESIEVE_MINOR_VERSION, PESIEVE_MAJOR_VERSION))
```

Sources: [include/pe_sieve_api.h:29](), [pe_sieve_api.cpp:82]()

### PESieve_help

```cpp
void PESIEVE_API_FUNC PESieve_help(void);
```

Displays a MessageBox with information about PE-sieve. This function prints the information to standard output and then displays it in a MessageBox.

Sources: [include/pe_sieve_api.h:32](), [pe_sieve_api.cpp:74-80]()

### PESieve_scan

```cpp
PEsieve_report PESIEVE_API_FUNC PESieve_scan(IN const PEsieve_params &args);
```

Performs a PE-sieve scan using the provided parameters and returns a scan report summary.

**Parameters:**
- `args`: A structure of type `PEsieve_params` containing the scan configuration.

**Returns:**
- A structure of type `PEsieve_report` containing the scan summary.

Sources: [include/pe_sieve_api.h:45](), [pe_sieve_api.cpp:69-72]()

### PESieve_scan_ex

```cpp
PEsieve_report PESIEVE_API_FUNC PESieve_scan_ex(
    IN const PEsieve_params &args, 
    IN const PEsieve_rtype rtype, 
    OUT char* json_buf, 
    IN size_t json_buf_size, 
    OUT size_t *buf_needed_size
);
```

Extended version of `PESieve_scan` that can also generate a detailed JSON report.

**Parameters:**
- `args`: A structure of type `PEsieve_params` containing the scan configuration.
- `rtype`: The report type, determining what data to include in the JSON report.
- `json_buf`: A buffer to store the JSON report (can be NULL if no JSON report is needed).
- `json_buf_size`: The size of the buffer provided for the JSON report.
- `buf_needed_size`: A pointer to a variable that will receive the actual size needed for the complete JSON report.

**Returns:**
- A structure of type `PEsieve_report` containing the scan summary.

**Implementation Details:**
The function performs input validation using `IsBadReadPtr()` and `IsBadWritePtr()`, calls the internal `pesieve::scan_and_dump()` function, and optionally formats the results as JSON using the `print_report()` helper function.

Sources: [include/pe_sieve_api.h:48](), [pe_sieve_api.cpp:30-67]()

## Internal C++ API

For applications that can link statically with PE-sieve, the internal C++ API provides direct access to the scanning engine without DLL overhead.

### Core Function: pesieve::scan_and_dump

```cpp
namespace pesieve {
    ReportEx* scan_and_dump(IN const pesieve::t_params args);
    std::string info();
}
```

This function is the core entry point that both the DLL API and command-line executable use internally. It returns a `ReportEx*` pointer containing detailed scan and dump results.

### Internal Scanning Process

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant PESieve_scan_ex as "PESieve_scan_ex()"
    participant scan_and_dump as "pesieve::scan_and_dump()"
    participant ProcessScanner as "ProcessScanner"
    participant Reporter as "print_report()"
    
    Client->>PESieve_scan_ex: "Call with t_params"
    PESieve_scan_ex->>PESieve_scan_ex: "IsBadReadPtr() validation"
    PESieve_scan_ex->>scan_and_dump: "Forward t_params"
    scan_and_dump->>ProcessScanner: "Initialize with args"
    ProcessScanner->>ProcessScanner: "Scan modules/working set/IATs/threads"
    ProcessScanner->>scan_and_dump: "Return ReportEx*"
    
    alt JSON report requested
        scan_and_dump->>Reporter: "report_to_json()"
        Reporter->>PESieve_scan_ex: "Return formatted JSON"
    end
    
    scan_and_dump->>PESieve_scan_ex: "ReportEx* with results"
    PESieve_scan_ex->>PESieve_scan_ex: "generateSummary()"
    PESieve_scan_ex->>Client: "Return t_report summary"
```

### Static Linking Benefits

- **No DLL Dependencies**: Embed PE-sieve directly into your application
- **Full Type Access**: Use internal types like `ReportEx`, `ProcessScanReport` directly
- **Performance**: Eliminate DLL call overhead
- **Advanced Integration**: Access intermediate scan results and customize processing

Sources: [pe_sieve_api.cpp:30-67](), [pe_sieve.h:26-31](), [pe_sieve_report.h:29-46]()

## Error Handling

The PE-sieve API communicates errors through the report structure. If the scan fails, the `errors` field in the returned `PEsieve_report` structure will be set to a non-zero value.

Common error cases:
- Invalid process ID
- Insufficient access rights to the target process
- Memory allocation failures
- I/O errors when dumping modules

### Return Codes (for PE-sieve.exe)

When using the command-line executable, the following return codes are used:

| Code | Name | Description |
|------|------|-------------|
| -1 | PESIEVE_ERROR | The scan has failed |
| 0 | PESIEVE_INFO | PE-sieve was deployed in info mode (displaying help) |
| 1 | PESIEVE_NOT_DETECTED | Scan successful, no suspicious indicators detected |
| 2 | PESIEVE_DETECTED | Scan successful, suspicious indicators detected |

Sources: [include/pe_sieve_return_codes.h:1-14]()

## Report Structure Hierarchy

### Internal Report Structure (C++)

```mermaid
classDiagram
    class ReportEx {
        +ProcessScanReport* scan_report
        +ProcessDumpReport* dump_report
        +ErrorReport* error_report
        +~ReportEx()
    }
    
    class ProcessScanReport {
        +vector~ModuleScanReport*~ moduleReports
        +t_report generateSummary()
    }
    
    class ProcessDumpReport {
        +vector~ModuleDumpReport*~ dumpedModules
    }
    
    class ErrorReport {
        +DWORD pid
        +string message
        +ErrorReport(DWORD _pid, string &_message)
    }
    
    ReportEx *-- ProcessScanReport
    ReportEx *-- ProcessDumpReport
    ReportEx *-- ErrorReport
```

### API Report Conversion

The internal `ReportEx` structure is converted to the API-compatible `PEsieve_report` (which is a typedef for `t_report`) through the `generateSummary()` method:

```mermaid
flowchart LR
    ReportEx["ReportEx*<br/>(Internal)"] -->|"scan_report->generateSummary()"| t_report["t_report<br/>(API Compatible)"]
    t_report -->|"typedef"| PEsieve_report["PEsieve_report<br/>(Exported Type)"]
```

The conversion process extracts summary statistics from the detailed scan results and populates the standardized report structure returned to API consumers.

Sources: [pe_sieve_report.h:16-46](), [pe_sieve_api.cpp:44-46]()

## Usage Examples

### Basic Scan Example

```cpp
#include <windows.h>
#include <pe_sieve_api.h>
#include <stdio.h>

int main()
{
    // Initialize parameters with default values
    PEsieve_params params = { 0 };
    
    // Set the process ID to scan
    params.pid = 1234;  // Replace with the actual PID
    
    // Enable detection of hooks and shellcode
    params.hooks = 1;
    params.shellcode = 1;
    
    // Set dump mode to dump all suspicious modules
    params.dump_mode = 1;
    
    // Perform the scan
    PEsieve_report report = PESieve_scan(params);
    
    // Process the results
    if (report.errors > 0) {
        printf("Scan failed with %d errors\n", report.errors);
        return 1;
    }
    
    printf("Scan results for process %d:\n", report.pid);
    printf("- Hooked modules: %d\n", report.hooked);
    printf("- Shellcode modules: %d\n", report.detached);
    printf("- Replaced modules: %d\n", report.replaced);
    printf("- Total suspicious: %d\n", 
           report.hooked + report.implanted + report.detached + 
           report.replaced + report.hdr_mod);
    
    return 0;
}
```

### Extended Scan with JSON Report

```cpp
#include <windows.h>
#include <pe_sieve_api.h>
#include <stdio.h>

int main()
{
    // Initialize parameters
    PEsieve_params params = { 0 };
    params.pid = 1234;  // Replace with the actual PID
    params.json_output = 1;
    
    // First call to determine needed buffer size
    size_t json_size = 0;
    PEsieve_report report = PESieve_scan_ex(
        params, 
        REPORT_SUSPICIOUS,  // Report only suspicious findings
        NULL,               // No buffer yet
        0,                  // Buffer size is 0
        &json_size          // Will receive the needed size
    );
    
    if (report.errors > 0) {
        printf("Scan failed with %d errors\n", report.errors);
        return 1;
    }
    
    // Allocate buffer of proper size
    char* json_buffer = (char*)malloc(json_size + 1);
    if (!json_buffer) {
        printf("Memory allocation failed\n");
        return 1;
    }
    
    // Second call to get the actual JSON data
    report = PESieve_scan_ex(
        params,
        REPORT_SUSPICIOUS,
        json_buffer,
        json_size + 1,
        NULL
    );
    
    // Process the JSON report
    printf("JSON Report:\n%s\n", json_buffer);
    
    // Clean up
    free(json_buffer);
    
    return 0;
}
```

## Integration Best Practices

1. **Error Handling**: Always check the `errors` field in the returned report to verify the scan completed successfully.

2. **Buffer Management**: When using `PESieve_scan_ex` to obtain a JSON report:
   - First call with a NULL buffer to determine the required size
   - Allocate sufficient memory
   - Call again with the allocated buffer

3. **Process Access**: Ensure your application has sufficient privileges to access the target process. PE-sieve requires:
   - `PROCESS_VM_READ` - To read the process memory
   - `PROCESS_QUERY_INFORMATION` - To query process information

4. **Asynchronous Operation**: For GUI applications, consider running PE-sieve scans in a separate thread to avoid blocking the UI.

5. **Version Checking**: Before using the PE-sieve API, verify the version to ensure compatibility:
   ```cpp
   if ((PESieve_version & 0xFFFF0000) != (DESIRED_VERSION & 0xFFFF0000)) {
       // Version mismatch, handle accordingly
   }
   ```

Sources: [pe_sieve_api.cpp:30-67](), [include/pe_sieve_api.h:29-48]()

---

